#!/usr/bin/env python3
"""Inventario + transcripción + hojas de una carpeta de brutos.

Uso:  PY ingesta.py CARPETA_BRUTOS --proyecto DIR [--sin-transcribir] [--modelo M]
PY = ~/.local/share/video-tools/.venv/bin/python (mlx-whisper, numpy).
No copia ni modifica los originales. Reanudable: salta lo ya hecho.
"""
import argparse, json, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

EXT = {'.mov', '.mp4', '.m4v', '.mts', '.mkv'}
MODELO = 'mlx-community/whisper-large-v3-turbo'


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(p):
    j = json.loads(sh(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(p)]).stdout)
    v = next((s for s in j['streams'] if s['codec_type'] == 'video'), None)
    a = next((s for s in j['streams'] if s['codec_type'] == 'audio'), None)
    tags = {k.lower(): val for k, val in j['format'].get('tags', {}).items()}
    fecha = tags.get('com.apple.quicktime.creationdate') or tags.get('creation_time')
    try:
        fecha = datetime.fromisoformat(fecha.replace('Z', '+00:00')).isoformat()
    except Exception:
        fecha = datetime.fromtimestamp(p.stat().st_mtime, timezone.utc).astimezone().isoformat()
    rot = 0
    for sd in (v or {}).get('side_data_list', []):
        rot = int(sd.get('rotation', rot))
    num, den = (v or {}).get('avg_frame_rate', '0/1').split('/')
    return dict(
        duracion=float(j['format'].get('duration', 0)), fecha=fecha,
        ancho=v and v.get('width'), alto=v and v.get('height'), rotacion=rot,
        fps=round(float(num) / float(den), 3) if float(den) else None,
        vfr=(v or {}).get('r_frame_rate') != (v or {}).get('avg_frame_rate'),
        hdr=(v or {}).get('color_transfer') in ('arib-std-b67', 'smpte2084'),
        audio=bool(a), canales=a and a.get('channels'))


def niveles(p):
    """Volumen medio/pico y % de tramos con señal (aprox. de habla)."""
    r = sh(['ffmpeg', '-hide_banner', '-i', str(p), '-vn', '-af',
            'astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level', '-f', 'null', '-'])
    rms = [float(x) for x in re.findall(r'RMS_level=(-?[\d.]+)', r.stderr) if x not in ('-inf',)]
    vol = sh(['ffmpeg', '-hide_banner', '-i', str(p), '-vn', '-af', 'volumedetect', '-f', 'null', '-']).stderr
    mean = re.search(r'mean_volume: (-?[\d.]+)', vol)
    peak = re.search(r'max_volume: (-?[\d.]+)', vol)
    return dict(vol_medio_db=float(mean.group(1)) if mean else None,
                pico_db=float(peak.group(1)) if peak else None,
                clipping=bool(peak and float(peak.group(1)) >= -0.1),
                pct_con_senal=round(100 * sum(1 for x in rms if x > -45) / len(rms)) if rms else 0)


def hoja(p, dur, out):
    if out.exists():
        return
    fps = max(12 / max(dur, 0.5), 0.01)  # 12 fotogramas repartidos
    sh(['ffmpeg', '-v', 'error', '-y', '-i', str(p), '-vf',
        f'fps={fps:.5f},scale=320:-2,pad=iw+2:ih+2:1:1:white,tile=4x3', '-frames:v', '1', str(out)])


def transcribir(p, out, modelo):
    if out.exists():
        return json.loads(out.read_text())
    import mlx_whisper
    r = mlx_whisper.transcribe(str(p), path_or_hf_repo=modelo, language='es', word_timestamps=True,
                               condition_on_previous_text=False)
    palabras = [dict(w=w['word'].strip(), s=round(w['start'], 3), e=round(w['end'], 3), p=round(w.get('probability', 0), 2))
                for seg in r['segments'] for w in seg.get('words', [])]
    segs = [dict(s=round(s['start'], 2), e=round(s['end'], 2), t=s['text'].strip()) for s in r['segments']]
    data = dict(texto=r['text'].strip(), segmentos=segs, palabras=palabras)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1))
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('brutos')
    ap.add_argument('--proyecto', required=True)
    ap.add_argument('--sin-transcribir', action='store_true')
    ap.add_argument('--modelo', default=MODELO)
    a = ap.parse_args()
    src = Path(a.brutos).expanduser().resolve()
    proj = Path(a.proyecto).expanduser().resolve()
    for d in ('transcripciones', 'hojas', 'rotulos', 'musica', 'sfx', 'salida'):
        (proj / d).mkdir(parents=True, exist_ok=True)
    clips = sorted(p for p in src.rglob('*') if p.suffix.lower() in EXT and not p.name.startswith('.'))
    if not clips:
        sys.exit(f'No hay vídeos en {src}')
    inv_path = proj / 'inventario.json'
    inv = {c['ruta']: c for c in json.loads(inv_path.read_text())['clips']} if inv_path.exists() else {}
    for i, p in enumerate(clips, 1):
        key = str(p)
        c = inv.get(key) or dict(ruta=key, nombre=p.name, **probe(p))
        if 'vol_medio_db' not in c and c['audio']:
            c.update(niveles(p))
        hoja(p, c['duracion'], proj / 'hojas' / f'{p.stem}.jpg')
        if not a.sin_transcribir and c['audio'] and 'palabras' not in c:
            t = transcribir(p, proj / 'transcripciones' / f'{p.stem}.json', a.modelo)
            c['palabras'] = len(t['palabras'])
            habla = sum(w['e'] - w['s'] for w in t['palabras'])
            c['pct_habla'] = round(100 * habla / max(c['duracion'], 0.1))
            c['tipo'] = 'habla' if c['pct_habla'] >= 25 else ('recurso' if c['pct_habla'] < 5 else 'mixto')
            c['resumen'] = t['texto'][:200]
        inv[key] = c
        print(f'[{i}/{len(clips)}] {p.name} {c["duracion"]:.0f}s {c.get("tipo", "")}', flush=True)
        inv_path.write_text(json.dumps(dict(brutos=str(src), clips=sorted(inv.values(), key=lambda x: x['fecha'])),
                                       ensure_ascii=False, indent=1))
    tot = sum(c['duracion'] for c in inv.values())
    print(f'OK {len(inv)} clips, {tot / 60:.1f} min de bruto → {inv_path}')


if __name__ == '__main__':
    main()
