#!/usr/bin/env python3
"""EDL → timeline.fcpxml (DaVinci Resolve gratis: Archivo › Importar › Línea de tiempo) + borrador.mp4.

Uso:  PY exportar.py edl.json [--out DIR] [--sin-borrador] [--solo-validar] [--sin-resolve]
Rutas relativas de la EDL se resuelven respecto al JSON; `clip` se busca además en
inventario.json (por nombre) si no es una ruta existente. Ver references/montaje.md §3.
"""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path
from xml.etree import ElementTree as ET

FPS = 30


def fr(t):  # segundos → frames enteros
    return int(round(float(t) * FPS))


def rt(frames):  # frames → tiempo racional FCPXML
    return f'{frames}/{FPS}s' if frames else '0s'


PRESET = json.loads((Path(__file__).resolve().parents[1] / 'assets' / 'preset.json').read_text())


def expand_zoom(z, dur):
    """Preset o lista [[t_rel, escala], …] → lista de keyframes. Ver assets/preset.json › zoom."""
    if not z:
        return None
    if isinstance(z, list):
        return z
    if isinstance(z, (int, float)):
        return [[0, float(z)]]
    nombre, _, arg = str(z).partition(':')
    P = PRESET['zoom']
    f = 1 / FPS
    if nombre == 'corte':
        return [[0, float(arg or P['corte']['escala'])]]
    if nombre == 'golpe':
        r = P['golpe']['rampa']
        k = [[i * f, v] for i, v in enumerate(r)]
        return k + [[dur, r[-1] + P['golpe']['deriva_s'] * max(dur - len(r) * f, 0)]]
    if nombre == 'empuje':
        d = min(P['empuje']['dur'], dur)
        return [[0, 1.0], [d, P['empuje']['a']], [dur, P['empuje']['a']]]
    if nombre == 'acercamiento':
        return [[0, P['acercamiento']['de']], [dur, float(arg or P['acercamiento']['a'])]]
    if nombre == 'salida':
        r = P['salida']['rampa']
        n = len(r)
        return [[0, 1.0]] + [[dur - (n - i) * f, v] for i, v in enumerate(r)]
    raise ValueError(f'zoom desconocido: {z}')


def zoom_en(keys, t):
    """Escala interpolada linealmente en t (s desde el inicio del plano)."""
    if not keys:
        return 1.0
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, s0), (t1, s1) in zip(keys, keys[1:]):
        if t <= t1:
            return s0 + (s1 - s0) * (t - t0) / max(t1 - t0, 1e-9)
    return keys[-1][1]


def zoom_vf(keys, W, H):
    """Filtro zoompan equivalente a los keyframes (borrador); vacío si no hay zoom."""
    if not keys:
        return ''
    t = f'(in/{FPS})'
    expr = f'{keys[-1][1]}'
    for (t0, s0), (t1, s1) in reversed(list(zip(keys, keys[1:]))):
        expr = f'if(lt({t},{t1:.4f}),{s0}+({s1}-{s0})*({t}-{t0:.4f})/{max(t1 - t0, 1e-6):.4f},{expr})'
    if len(keys) == 1:
        expr = f'{keys[0][1]}'
    return (f",zoompan=z='{expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")


def ataque(src):
    """Segundos hasta el ataque perceptivo (máxima energía en ventana de 4 ms) de un SFX."""
    import numpy as np
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(src), '-ac', '1', '-ar', '48000', '-f', 'f32le', '-'],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    if not len(x):
        return 0.0
    w = 192
    e = np.convolve(x * x, np.ones(w) / w, 'same')
    pico = e.max()
    i = int(np.argmax(e > pico * 0.5))  # primer punto con la mitad de la energía máxima
    return i / 48000


def probe(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(p)],
                                  capture_output=True, text=True).stdout)
    vs = next((s for s in j['streams'] if s['codec_type'] == 'video'), {})
    v = bool(vs)
    a = next((s for s in j['streams'] if s['codec_type'] == 'audio'), None)
    img = p.suffix.lower() in ('.png', '.jpg', '.jpeg')
    num, _, den = vs.get('avg_frame_rate', '0/1').partition('/')
    fps = float(num) / float(den or 1) if float(den or 1) else 0
    return dict(dur=0 if img else float(j['format'].get('duration', 0)), video=v, audio=bool(a),
                ch=(a or {}).get('channels', 2), img=img, w=vs.get('width'), h=vs.get('height'), fps=fps or FPS)


class EDL:
    def __init__(self, path):
        self.path = Path(path).resolve()
        self.base = self.path.parent
        self.d = json.loads(self.path.read_text())
        self.res = self.d.get('resolucion', [3840, 2160])
        inv = self.base / 'inventario.json'
        self.inv = {Path(c['ruta']).name: c['ruta'] for c in json.loads(inv.read_text())['clips']} if inv.exists() else {}
        self.errores = []
        self.v1, self.over, self.audio = [], [], []
        t = 0
        for i, c in enumerate(self.d['pistas'].get('v1', [])):
            src = self.media(c['clip'])
            n_in, n_out = fr(c['in']), fr(c['out'])
            if n_out <= n_in:
                self.errores.append(f'v1[{i}] out <= in')
            self.v1.append(dict(src=src, n_in=n_in, n_dur=n_out - n_in, n_off=t, nota=c.get('nota', ''),
                                gain=c.get('gain_db', 0), zoom=expand_zoom(c.get('zoom'), (n_out - n_in) / FPS)))
            t += n_out - n_in
        self.total = t
        self._post_init()

    def T(self, x):
        """Tiempo de línea de tiempo en s. Acepta s absolutos, [plano, s_del_bruto] o {"fin": plano}.
        Así un texto o SFX se ancla a la palabra del bruto y sigue cuadrando al recortar."""
        if isinstance(x, (int, float)):
            return float(x)
        if isinstance(x, dict) and 'fin' in x:
            c = self.v1[x['fin']]
            return (c['n_off'] + c['n_dur']) / FPS
        if isinstance(x, dict) and 'ini' in x:
            return self.v1[x['ini']]['n_off'] / FPS
        i, src = x
        c = self.v1[i]
        return (c['n_off'] + fr(src) - c['n_in']) / FPS

    def _post_init(self):
        for lane_name, lane in (('v2', 1), ('v3', 2)):
            for g in self.d['pistas'].get(lane_name, []):
                key = 'grafico' if 'grafico' in g else 'clip'
                at = self.T(g['at'])
                dur = self.T(g['hasta']) - at if 'hasta' in g else g['dur']
                self.over.append(dict(src=self.media(g[key]), n_at=fr(at), n_dur=fr(dur), lane=g.get('pista', lane),
                                      n_in=fr(g.get('in', 0)), kind=key))
        for lane_name, lane in (('a2', -1), ('a3', -2), ('a4', -3), ('a5', -4)):  # a5: alternativas desactivadas
            for s in self.d['pistas'].get(lane_name, []):
                key = 'musica' if 'musica' in s else ('sfx' if 'sfx' in s else 'voz')
                src = self.media(s[key])
                info = probe(src) if src.exists() else dict(dur=0)
                dur = (self.T(s['hasta']) - self.T(s['at'])) if 'hasta' in s else s.get('dur', info['dur'] - s.get('in', 0))
                at = self.T(s['at']) - (ataque(src) if key == 'sfx' and src.exists() and s.get('ataque', True) else 0)
                self.audio.append(dict(src=src, n_at=max(fr(at), 0), n_in=fr(s.get('in', 0)), n_dur=max(fr(dur), 1),
                                       lane=lane, gain=s.get('gain_db', 0), fade=s.get('fade', 0), activo=s.get('activo', True)))
        for item in self.over + self.audio:
            if item['n_at'] + item['n_dur'] > self.total:
                item['n_dur'] = max(self.total - item['n_at'], 0)
            if item['n_at'] >= self.total:
                self.errores.append(f'{item["src"].name} empieza después del final')
        for m in self.d.get('marcadores', []):
            if fr(self.T(m['at'])) > self.total:
                self.errores.append(f'marcador {m["nombre"]} fuera de la línea de tiempo')
        for c in self.v1:
            if not c['src'].exists():
                self.errores.append(f'no existe {c["src"]}')
            else:
                c['info'] = probe(c['src'])
                if fr(c['info']['dur']) < c['n_in'] + c['n_dur']:
                    self.errores.append(f'{c["src"].name}: out pasa del final del clip')

    def resolver_tiempos(self, g):
        """Copia del gráfico con t/fin/onsets convertidos a s de línea de tiempo (ver T)."""
        g = json.loads(json.dumps(g))
        for k in ('t', 'fin'):
            if k in g:
                g[k] = self.T(g[k])
        for k in ('palabras', 'lineas', 'frases', 'logos'):
            for item in g.get(k, []):
                item[1] = self.T(item[1])
        if 'fin' not in g:
            raise ValueError(f'gráfico {g["id"]} sin "fin"')
        return g

    def render_graficos(self, W=None, H=None):
        """Renderiza "graficos" de la EDL (graficos.py) y los añade a V2 antes de exportar."""
        gs = self.d.get('graficos', [])
        if not gs:
            return
        import graficos
        W, H = W or self.res[0], H or self.res[1]
        outdir = self.base / 'rotulos'
        outdir.mkdir(exist_ok=True)
        for g in gs:
            g = self.resolver_tiempos(g)
            mov, n_at, n_dur, cab = graficos.render(g, self, outdir, W, H)
            self.over.append(dict(src=mov, n_at=n_at, n_dur=min(n_dur, self.total - n_at), lane=g.get('pista', 1),
                                  n_in=cab, kind='grafico'))
            print(f'  gráfico {g["id"]} ({g["estilo"]}) {n_at / FPS:.2f}s +{n_dur / FPS:.2f}s → {mov.name}')

    def media(self, ref):
        p = Path(ref).expanduser()
        if not p.is_absolute():
            p = self.base / p
        if not p.exists() and Path(ref).name in self.inv:
            p = Path(self.inv[Path(ref).name])
        return p.resolve()

    # ---------- FCPXML ----------
    def fcpxml(self):
        W, H = self.res
        root = ET.Element('fcpxml', version='1.9')
        res = ET.SubElement(root, 'resources')
        ET.SubElement(res, 'format', id='r0', name=f'FFVideoFormat{H}p{FPS}', frameDuration=f'1/{FPS}s',
                      width=str(W), height=str(H))
        ids = {}

        def asset(src):
            if src in ids:
                return ids[src]
            info = probe(src)
            aid = f'a{len(ids) + 1}'
            dur = rt(fr(info['dur'])) if info['dur'] else rt(self.total)
            el = ET.SubElement(res, 'asset', id=aid, name=src.name, start='0s', duration=dur,
                               hasVideo='1' if info['video'] else '0', hasAudio='1' if info['audio'] else '0')
            if info['img']:  # las imágenes llevan formato propio sin frameDuration
                from PIL import Image
                w, h = Image.open(src).size
                fid = f'fi{len(ids) + 1}'
                ET.SubElement(res, 'format', id=fid, name='FFVideoFormatRateUndefined', width=str(w), height=str(h))
                el.set('format', fid)
            elif info['video']:
                el.set('format', 'r0')
            if info['audio']:
                el.set('audioSources', '1')
                el.set('audioChannels', str(info['ch']))
                el.set('audioRate', '48000')
            ET.SubElement(el, 'media-rep', kind='original-media', src=src.as_uri())
            ids[src] = aid
            return aid

        lib = ET.SubElement(root, 'library')
        ev = ET.SubElement(lib, 'event', name=self.d.get('titulo', 'vlog'))
        pj = ET.SubElement(ev, 'project', name=self.d.get('titulo', 'vlog'))
        seq = ET.SubElement(pj, 'sequence', format='r0', duration=rt(self.total), tcStart='0s', tcFormat='NDF',
                            audioLayout='stereo', audioRate='48k')
        spine = ET.SubElement(seq, 'spine')
        parents = []
        for c in self.v1:
            el = ET.SubElement(spine, 'asset-clip', ref=asset(c['src']), name=c['src'].name, offset=rt(c['n_off']),
                               start=rt(c['n_in']), duration=rt(c['n_dur']), format='r0', tcFormat='NDF')
            if c['gain']:
                ET.SubElement(el, 'adjust-volume', amount=f'{c["gain"]}dB')
            parents.append((c, el))

        def padre(n_at):
            for c, el in parents:
                if c['n_off'] <= n_at < c['n_off'] + c['n_dur']:
                    return c, el
            return parents[-1]

        def conecta(item, name):
            c, el = padre(item['n_at'])
            local = c['n_in'] + item['n_at'] - c['n_off']  # tiempo local del padre
            sub = ET.SubElement(el, 'asset-clip', ref=asset(item['src']), name=name, lane=str(item['lane']),
                                offset=rt(local), start=rt(item.get('n_in', 0)), duration=rt(item['n_dur']))
            if item.get('gain'):
                ET.SubElement(sub, 'adjust-volume', amount=f'{item["gain"]}dB')
            return sub

        for g in self.over:
            if g['n_dur'] > 0:
                conecta(g, g['src'].name)
        for a in self.audio:
            if a['n_dur'] > 0:
                conecta(a, a['src'].name)
        for m in self.d.get('marcadores', []):
            c, el = padre(fr(self.T(m['at'])))
            ET.SubElement(el, 'marker', start=rt(c['n_in'] + fr(self.T(m['at'])) - c['n_off']), duration=f'1/{FPS}s',
                          value=m['nombre'])
        ET.indent(root)
        return '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n' + ET.tostring(root, encoding='unicode')

    # ---------- borrador ----------
    def borrador(self, out, W=1920, H=1080):
        tmp = Path(tempfile.mkdtemp(prefix='borrador-'))
        lista = tmp / 'lista.txt'
        with lista.open('w') as fh:
            for i, c in enumerate(self.v1):
                seg = tmp / f'{i:04d}.mp4'
                ss, dur = c['n_in'] / FPS, c['n_dur'] / FPS
                cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{ss:.4f}', '-t', f'{dur:.4f}', '-i', str(c['src'])]
                if not c['info']['audio']:
                    cmd += ['-f', 'lavfi', '-t', f'{dur:.4f}', '-i', 'anullsrc=r=48000:cl=stereo']
                cmd += ['-map', '0:v:0', '-map', '0:a:0' if c['info']['audio'] else '1:a:0',
                        '-vf', f'scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,fps={FPS}'
                               + zoom_vf(c.get('zoom'), W, H) + ',format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv',
                        '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
                        '-af', f'aresample=48000,volume={c["gain"]}dB', '-ac', '2',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-c:a', 'aac', '-b:a', '192k',
                        '-frames:v', str(c['n_dur']), str(seg)]
                subprocess.run(cmd, check=True)
                fh.write(f"file '{seg}'\n")
        base = tmp / 'base.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lista), '-c', 'copy', str(base)], check=True)
        ins, fc, v, amix = ['-i', str(base)], [], '[0:v]', ['[0:a]']
        k = 1
        for g in self.over:
            if g['n_dur'] <= 0:
                continue
            a0, a1 = g['n_at'] / FPS, (g['n_at'] + g['n_dur']) / FPS
            if g['src'].suffix.lower() in ('.png', '.jpg', '.jpeg'):
                ins += ['-loop', '1', '-t', f'{a1:.3f}', '-i', str(g['src'])]
            else:
                ins += ['-ss', f'{g["n_in"] / FPS:.3f}', '-i', str(g['src'])]
            fc.append(f'[{k}:v]scale={W}:{H},fps={FPS},tpad=stop_mode=clone:stop=3,setpts=PTS-STARTPTS+{g["n_at"]}/({FPS}*TB)[g{k}]')
            fc.append(f"{v}[g{k}]overlay=enable='between(n,{g['n_at']},{g['n_at'] + g['n_dur'] - 1})':eof_action=pass:format=auto[v{k}]")
            v = f'[v{k}]'
            k += 1
        for a in self.audio:
            if a['n_dur'] <= 0 or not a.get('activo', True):
                continue
            at, dur = a['n_at'] / FPS, a['n_dur'] / FPS
            ins += ['-ss', f'{a["n_in"] / FPS:.3f}', '-t', f'{dur:.3f}', '-i', str(a['src'])]
            fade = f',afade=t=in:d={a["fade"]},afade=t=out:st={max(dur - a["fade"], 0):.3f}:d={a["fade"]}' if a['fade'] else ''
            ms = int(at * 1000)
            fc.append(f'[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={a["gain"]}dB{fade},adelay={ms}|{ms}[a{k}]')
            amix.append(f'[a{k}]')
            k += 1
        fc.append(f'{"".join(amix)}amix=inputs={len(amix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[aout]')
        # salida 4:2:0 etiquetada Rec.709: sin esto el overlay de ProRes 4444 dejaba yuv444p10le sin etiquetas
        # y cada reproductor pintaba otro color (corregido el 08-12-2026)
        fc.append(f'{v}format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv[vfin]')
        vout = '[vfin]'
        cmd = ['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', vout, '-map', '[aout]',
               '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv',
               '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-c:a', 'aac', '-b:a', '192k',
               '-t', f'{self.total / FPS:.3f}', '-movflags', '+faststart', str(out)]
        subprocess.run(cmd, check=True)

    # ---------- OTIO / FCP7 XML (alternativas si Resolve no acepta el FCPXML) ----------
    def otio(self):
        import opentimelineio as otio
        R = lambda n: otio.opentime.RationalTime(n, FPS)
        TR = lambda a, d: otio.opentime.TimeRange(R(a), R(d))
        refs = {}

        def ref(src):
            if src not in refs:
                info = probe(src)
                dur = fr(info['dur']) if info['dur'] else self.total
                refs[src] = otio.schema.ExternalReference(target_url=src.as_uri(), available_range=TR(0, dur))
            return refs[src].clone()

        tl = otio.schema.Timeline(name=self.d.get('titulo', 'vlog'))
        tl.global_start_time = R(0)
        v1 = otio.schema.Track(name='V1', kind=otio.schema.TrackKind.Video)
        a1 = otio.schema.Track(name='A1', kind=otio.schema.TrackKind.Audio)
        for c in self.v1:
            for tr in (v1, a1):
                tr.append(otio.schema.Clip(name=c['src'].name, media_reference=ref(c['src']),
                                           source_range=TR(c['n_in'], c['n_dur']),
                                           metadata={'vlog': {'gain': c['gain']}}))
        for m in self.d.get('marcadores', []):
            v1.markers.append(otio.schema.Marker(name=m['nombre'], marked_range=TR(fr(self.T(m['at'])), 1),
                                                 color=otio.schema.MarkerColor.RED))

        def pistas(items, kind, prefijo):
            """Reparte items {n_at, n_dur, src, n_in} en pistas sin solapes, rellenando con huecos."""
            tracks = []  # [(track, fin)]
            for it in sorted(items, key=lambda x: x['n_at']):
                if it['n_dur'] <= 0:
                    continue
                dest = next((t for t in tracks if t[1] <= it['n_at']), None)
                if dest is None:
                    dest = [otio.schema.Track(name=f'{prefijo}{len(tracks) + 2}', kind=kind), 0]
                    tracks.append(dest)
                if it['n_at'] > dest[1]:
                    dest[0].append(otio.schema.Gap(source_range=TR(0, it['n_at'] - dest[1])))
                dest[0].append(otio.schema.Clip(name=it['src'].name, media_reference=ref(it['src']),
                                                source_range=TR(it.get('n_in', 0), it['n_dur']),
                                                metadata={'vlog': {'gain': it.get('gain', 0)}}))
                dest[1] = it['n_at'] + it['n_dur']
            return [t[0] for t in tracks]

        tl.tracks.append(v1)
        for t in pistas(self.over, otio.schema.TrackKind.Video, 'V'):
            tl.tracks.append(t)
        tl.tracks.append(a1)
        for lane in sorted({a['lane'] for a in self.audio}, reverse=True):  # a2 música, a3 sfx, a4…
            for t in pistas([a for a in self.audio if a['lane'] == lane], otio.schema.TrackKind.Audio, 'A'):
                tl.tracks.append(t)
        return tl

    def xmeml(self):
        """XML de Final Cut 7 escrito a mano (Resolve lo importa con pistas, audio, niveles,
        zooms con keyframes y marcadores). Zoom por plano en la EDL:
          "zoom": [[t_rel, escala], ...]   t_rel en s desde el inicio del plano, escala 1.0 = 100 %
        """
        W, H = self.res
        E = ET.Element
        def sub(p, tag, text=None, **kw):
            el = ET.SubElement(p, tag, **kw)
            if text is not None:
                el.text = str(text)
            return el
        def rate(p, fps=FPS):
            # fps del propio archivo en <file>: con 30 fijo, Resolve no encontraba un bruto de 25 fps (08-12-2026)
            ntsc = abs(fps - round(fps)) > 0.01
            r = sub(p, 'rate'); sub(r, 'timebase', round(fps * 1.001) if ntsc else round(fps)); sub(r, 'ntsc', 'TRUE' if ntsc else 'FALSE')
        files, nfile = {}, [0]
        def file_el(p, src):
            # definición completa en cada uso: con referencias solo por id, Resolve 21 asignaba a algunos clips
            # el archivo de otro (comprobado el 11 nov reexportando la timeline importada)
            if src not in files:
                nfile[0] += 1
                files[src] = (f'file-{nfile[0]}', probe(src))
            fid, info = files[src]
            f = sub(p, 'file', id=fid)
            ffps = info['fps'] if info['video'] and not info['img'] and info.get('fps') else FPS
            sub(f, 'name', src.name); sub(f, 'pathurl', src.as_uri()); rate(f, ffps)
            sub(f, 'duration', round(info['dur'] * ffps) if info['dur'] else self.total)
            tc = sub(f, 'timecode'); rate(tc, ffps); sub(tc, 'string', '00:00:00:00'); sub(tc, 'frame', 0)
            sub(tc, 'displayformat', 'NDF')
            m = sub(f, 'media')
            if info['video']:
                v = sub(m, 'video'); sc = sub(v, 'samplecharacteristics')
                if info['img']:
                    from PIL import Image
                    w, h = Image.open(src).size
                else:
                    w, h = info['w'], info['h']
                sub(sc, 'width', w); sub(sc, 'height', h)
            if info['audio']:
                a = sub(m, 'audio'); sc = sub(a, 'samplecharacteristics')
                sub(sc, 'depth', 16); sub(sc, 'samplerate', 48000)
                sub(a, 'channelcount', info['ch'])
        def item(track, cid, src, start, dur, n_in, kind, links=(), gain=0, zoom=None, activo=True):
            ci = sub(track, 'clipitem', id=cid)
            sub(ci, 'name', src.name); rate(ci)
            if not activo:
                sub(ci, 'enabled', 'FALSE')  # alternativa: en la línea de tiempo pero sin sonar
            sub(ci, 'duration', dur); sub(ci, 'start', start); sub(ci, 'end', start + dur)
            sub(ci, 'in', n_in); sub(ci, 'out', n_in + dur)
            file_el(ci, src)
            if kind == 'audio':
                st = sub(ci, 'sourcetrack'); sub(st, 'mediatype', 'audio'); sub(st, 'trackindex', 1)
            if gain:
                ef = sub(sub(ci, 'filter'), 'effect')
                for k, v in (('name', 'Audio Levels'), ('effectid', 'audiolevels'), ('effectcategory', 'audiolevels'),
                             ('effecttype', 'audiolevels'), ('mediatype', 'audio')):
                    sub(ef, k, v)
                pa = sub(ef, 'parameter'); sub(pa, 'parameterid', 'level'); sub(pa, 'name', 'Level')
                sub(pa, 'valuemin', 0); sub(pa, 'valuemax', 3.98109); sub(pa, 'value', f'{10 ** (gain / 20):.5f}')
            if zoom:
                ef = sub(sub(ci, 'filter'), 'effect')
                for k, v in (('name', 'Basic Motion'), ('effectid', 'basic'), ('effectcategory', 'motion'),
                             ('effecttype', 'motion'), ('mediatype', 'video')):
                    sub(ef, k, v)
                pa = sub(ef, 'parameter'); sub(pa, 'parameterid', 'scale'); sub(pa, 'name', 'Scale')
                sub(pa, 'valuemin', 0); sub(pa, 'valuemax', 1000)
                if len(zoom) == 1:
                    sub(pa, 'value', round(zoom[0][1] * 100, 2))
                else:
                    sub(pa, 'value', round(zoom[0][1] * 100, 2))
                    for t_rel, sc in zoom:
                        k = sub(pa, 'keyframe'); sub(k, 'when', n_in + min(fr(t_rel), dur - 1)); sub(k, 'value', round(sc * 100, 2))
            for (lid, mt, ti, cx) in links:
                l = sub(ci, 'link'); sub(l, 'linkclipref', lid); sub(l, 'mediatype', mt)
                sub(l, 'trackindex', ti); sub(l, 'clipindex', cx)
            return ci

        root = E('xmeml', version='4')
        seq = sub(root, 'sequence', id='sequence-1')
        sub(seq, 'name', self.d.get('titulo', 'vlog')); sub(seq, 'duration', self.total); rate(seq)
        media = sub(seq, 'media')
        vid = sub(media, 'video')
        sc = sub(sub(sub(vid, 'format'), 'samplecharacteristics'), 'width', W)
        sub(vid.find('format/samplecharacteristics'), 'height', H)
        aud = sub(media, 'audio')
        v1, a1 = sub(vid, 'track'), sub(aud, 'track')
        for i, c in enumerate(self.v1, 1):
            vid_id, aud_id = f'v1-{i}', f'a1-{i}'
            has_a = c['info']['audio']
            links = [(vid_id, 'video', 1, i)] + ([(aud_id, 'audio', 1, i)] if has_a else [])
            item(v1, vid_id, c['src'], c['n_off'], c['n_dur'], c['n_in'], 'video', links, zoom=c.get('zoom'))
            if has_a:
                item(a1, aud_id, c['src'], c['n_off'], c['n_dur'], c['n_in'], 'audio', links, gain=c['gain'])
        def pistas(items, parent, prefix, kind, first_index):
            tracks = []
            for it in sorted(items, key=lambda x: x['n_at']):
                if it['n_dur'] <= 0:
                    continue
                dest = next((t for t in tracks if t[1] <= it['n_at']), None)
                if dest is None:
                    dest = [sub(parent, 'track'), 0, 0]; tracks.append(dest)
                dest[2] += 1
                item(dest[0], f'{prefix}{tracks.index(dest) + first_index}-{dest[2]}', it['src'], it['n_at'], it['n_dur'],  # id único por pista real (antes se repetían ids y Resolve cambiaba clips)
                     it.get('n_in', 0), kind, gain=it.get('gain', 0), activo=it.get('activo', True))
                dest[1] = it['n_at'] + it['n_dur']
            return len(tracks)
        nv = 2
        for lane in sorted({g['lane'] for g in self.over}):
            nv += pistas([g for g in self.over if g['lane'] == lane], vid, 'v', 'video', nv)
        na = 2
        for lane in sorted({a['lane'] for a in self.audio}, reverse=True):
            na += pistas([a for a in self.audio if a['lane'] == lane], aud, 'a', 'audio', na)
        for m in self.d.get('marcadores', []):
            mk = sub(seq, 'marker'); sub(mk, 'name', m['nombre']); sub(mk, 'comment', m.get('nota', ''))
            sub(mk, 'in', fr(self.T(m['at']))); sub(mk, 'out', -1)
        ET.indent(root)
        return '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n' + ET.tostring(root, encoding='unicode')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('edl')
    ap.add_argument('--out')
    ap.add_argument('--sin-borrador', action='store_true')
    ap.add_argument('--solo-validar', action='store_true')
    ap.add_argument('--sin-resolve', action='store_true', help='no importar en DaVinci al terminar')
    a = ap.parse_args()
    e = EDL(a.edl)
    print(f'{len(e.v1)} planos, {len(e.over)} gráficos, {len(e.audio)} audios, {e.total / FPS / 60:.1f} min')
    if e.errores:
        print('ERRORES:\n- ' + '\n- '.join(e.errores))
        sys.exit(1)
    if not a.solo_validar:
        e.render_graficos()
    xml = e.fcpxml()
    ET.fromstring(xml.split('\n', 2)[2])  # vuelve a parsear: XML bien formado
    if a.solo_validar:
        print('EDL y FCPXML válidos')
        return
    out = Path(a.out or e.base / 'salida')
    out.mkdir(parents=True, exist_ok=True)
    (out / 'timeline-fcpx.fcpxml').write_text(xml)
    try:
        import opentimelineio as otio
        tl = e.otio()
        (out / 'timeline.xml').write_text(e.xmeml())  # formato por defecto para Resolve
        otio.adapters.write_to_file(tl, str(out / 'timeline.otio'))
        print('→', out / 'timeline.xml', '(importar este en Resolve) + timeline-fcpx.fcpxml + timeline.otio')
    except ImportError:
        print('(sin opentimelineio: solo timeline-fcpx.fcpxml; el audio del último plano puede caer en otra pista)')
    if not a.sin_borrador:
        e.borrador(out / 'borrador.mp4')
        print('→', out / 'borrador.mp4')
    if not a.sin_resolve and (out / 'timeline.xml').exists():
        # siempre se entrega dentro de Resolve (petición de Álvaro, 08-12-2026): ver resolve_importar.py
        subprocess.run([sys.executable, str(Path(__file__).with_name('resolve_importar.py')), str(out / 'timeline.xml')])


if __name__ == '__main__':
    main()
