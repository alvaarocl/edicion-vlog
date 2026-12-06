#!/usr/bin/env python3
"""Compara la timeline que entregó la skill con la que el editor pulió en DaVinci.

Uso: PY comparar.py salida/timeline.xml PULIDA.xml [--out aprendizaje/AAAA-MM-DD-diff.md]
PULIDA.xml = DaVinci › File › Export › Timeline… › «Final Cut Pro 7 XML» de la timeline retocada.

Informe (markdown) con lo que cambió, agregado para poder convertirlo en reglas:
- planos quitados / añadidos / reordenados; recortes de cabeza y cola (medias y casos);
- gráficos borrados, movidos (desfase en frames) o alargados, por estilo;
- volumen de diálogo, música y SFX; zooms cambiados; marcadores; duración total.
Lo interpreta Claude (SKILL.md › Aprender): no aplica reglas por sí mismo.
"""
import argparse, re, statistics as st
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path


def leer(path):
    root = ET.parse(path).getroot()
    seq = root.find('.//sequence')
    tb = int(seq.findtext('rate/timebase') or 30)
    files = {}
    for f in root.iter('file'):
        if f.get('id') and f.find('pathurl') is not None:
            files[f.get('id')] = f.findtext('pathurl')
    def clip(ci, kind, ti):
        f = ci.find('file')
        url = (f.findtext('pathurl') if f is not None and f.find('pathurl') is not None else files.get(f.get('id') if f is not None else '', ''))
        name = Path(url or ci.findtext('name') or '').name.replace('%20', ' ')
        lvl, scale = None, []
        for ef in ci.iter('effect'):
            eid = (ef.findtext('effectid') or '').lower()
            for p in ef.iter('parameter'):
                pid = (p.findtext('parameterid') or '').lower()
                if eid == 'audiolevels' and pid == 'level' and p.findtext('value'):
                    lvl = float(p.findtext('value'))
                if pid == 'scale':
                    ks = [(int(k.findtext('when')), float(k.findtext('value'))) for k in p.findall('keyframe')]
                    scale = ks or ([(0, float(p.findtext('value')))] if p.findtext('value') else [])
        g = lambda t: int(float(ci.findtext(t) or -1))
        return dict(name=name, kind=kind, track=ti, start=g('start'), end=g('end'), inp=g('in'), out=g('out'),
                    level=lvl, scale=scale)
    clips = []
    for kind in ('video', 'audio'):
        for ti, tr in enumerate(seq.findall(f'media/{kind}/track'), 1):
            for ci in tr.findall('clipitem'):
                c = clip(ci, kind, ti)
                if c['start'] >= 0:
                    clips.append(c)
    marks = [(m.findtext('name'), int(m.findtext('in') or 0)) for m in seq.findall('marker')]
    dur = int(seq.findtext('duration') or 0)
    return dict(tb=tb, clips=clips, marks=marks, dur=dur)


def es_grafico(c):
    return c['kind'] == 'video' and c['track'] > 1


def estilo(name):
    if '--' in name:
        return name.split('--')[0]
    m = re.match(r'([a-z]+)', name)
    return m.group(1) if m else '?'


def db(x):
    import math
    return 20 * math.log10(x) if x and x > 0 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('entregada'); ap.add_argument('pulida'); ap.add_argument('--out')
    a = ap.parse_args()
    A, B = leer(a.entregada), leer(a.pulida)
    fps = A['tb']
    s = lambda n: f'{n / fps:.2f}s'
    L = [f'# Diferencias: entregada vs pulida', '', f'- Entregada: `{a.entregada}`', f'- Pulida: `{a.pulida}`',
         f'- Duración: {s(A["dur"])} → {s(B["dur"])} ({(B["dur"] - A["dur"]) / fps:+.2f}s)', '']

    # ---- planos (V1) emparejados por archivo y solape de rango de origen
    va = [c for c in A['clips'] if c['kind'] == 'video' and c['track'] == 1]
    vb = [c for c in B['clips'] if c['kind'] == 'video' and c['track'] == 1]
    usados, pares, quitados = set(), [], []
    for c in va:
        best, bo = None, 0
        for j, d in enumerate(vb):
            if j in usados or d['name'] != c['name']:
                continue
            ov = min(c['out'], d['out']) - max(c['inp'], d['inp'])
            if ov > bo:
                best, bo = j, ov
        if best is None:
            quitados.append(c)
        else:
            usados.add(best); pares.append((c, vb[best]))
    nuevos = [d for j, d in enumerate(vb) if j not in usados]
    L += ['## Planos (V1)', f'- Emparejados {len(pares)}, quitados {len(quitados)}, añadidos {len(nuevos)}']
    cab = [(d['inp'] - c['inp']) for c, d in pares]
    col = [(c['out'] - d['out']) for c, d in pares]
    if pares:
        L.append(f'- Recorte de cabeza (frames, + = recortó más): media {st.mean(cab):+.1f}, mediana {st.median(cab):+.0f}')
        L.append(f'- Recorte de cola  (frames, + = recortó más): media {st.mean(col):+.1f}, mediana {st.median(col):+.0f}')
        cambios = [(c, d, h, t) for (c, d), h, t in zip(pares, cab, col) if abs(h) > 1 or abs(t) > 1]
        for c, d, h, t in cambios[:25]:
            L.append(f'  - `{c["name"]}` @{s(c["start"])}: cabeza {h:+d} f, cola {t:+d} f')
        orden_a = [id(c) for c, _ in sorted(pares, key=lambda p: p[0]['start'])]
        orden_b = [id(c) for c, _ in sorted(pares, key=lambda p: p[1]['start'])]
        if orden_a != orden_b:
            L.append('- ⚠️ Han cambiado el ORDEN de algunos planos (revisar estructura/escaleta).')
        norm = lambda sc: [round(v, 1) for _, v in sc] if any(abs(v - 100) > 0.05 for _, v in sc) else []
        zc = [(c, d) for c, d in pares if norm(c['scale']) != norm(d['scale'])]
        for c, d in zc[:15]:
            L.append(f'  - zoom `{c["name"]}` @{s(c["start"])}: {[v for _, v in c["scale"]] or "100"} → {[v for _, v in d["scale"]] or "100"}')
    for c in quitados[:25]:
        L.append(f'  - QUITADO `{c["name"]}` @{s(c["start"])} (origen {s(c["inp"])}–{s(c["out"])}, {s(c["out"] - c["inp"])})')
    for d in nuevos[:25]:
        L.append(f'  - AÑADIDO `{d["name"]}` @{s(d["start"])} (origen {s(d["inp"])}–{s(d["out"])})')

    # ---- gráficos
    ga = [c for c in A['clips'] if es_grafico(c)]
    gb = {c['name']: c for c in B['clips'] if es_grafico(c)}
    L += ['', '## Gráficos (V2+)']
    por_estilo = defaultdict(lambda: dict(total=0, borrados=0, movidos=[], alargados=[]))
    for c in ga:
        e = por_estilo[estilo(c['name'])]; e['total'] += 1
        d = gb.get(c['name'])
        if not d:
            e['borrados'] += 1; L.append(f'  - BORRADO `{c["name"]}` @{s(c["start"])}')
            continue
        if d['start'] != c['start']:
            e['movidos'].append(d['start'] - c['start'])
        if (d['end'] - d['start']) != (c['end'] - c['start']):
            e['alargados'].append((d['end'] - d['start']) - (c['end'] - c['start']))
    for k, e in por_estilo.items():
        mv = f", movidos {len(e['movidos'])} (media {st.mean(e['movidos']):+.1f} f)" if e['movidos'] else ''
        al = f", duración cambiada {len(e['alargados'])} (media {st.mean(e['alargados']):+.1f} f)" if e['alargados'] else ''
        L.append(f'- `{k}`: {e["total"]} entregados, {e["borrados"]} borrados{mv}{al}')
    extra = [n for n in gb if n not in {c['name'] for c in ga}]
    if extra:
        L.append(f'- Añadidos por el editor en V2+: {", ".join(extra[:15])}')

    # ---- audio
    L += ['', '## Audio']
    def niveles(D, pista):
        return [c for c in D['clips'] if c['kind'] == 'audio' and c['track'] == pista]
    for pista, nombre in ((1, 'diálogo (A1)'), (2, 'música (A2)'), (3, 'SFX (A3)'), (4, 'SFX (A4)')):
        xa, xb = niveles(A, pista), niveles(B, pista)
        if not xa and not xb:
            continue
        la = [db(c['level']) or 0 for c in xa]; lb = [db(c['level']) or 0 for c in xb]
        L.append(f'- {nombre}: {len(xa)} → {len(xb)} clips; nivel medio {st.mean(la) if la else 0:+.1f} dB → '
                 f'{st.mean(lb) if lb else 0:+.1f} dB')

    # ---- marcadores
    if B['marks'] and A['marks'] != B['marks']:  # Resolve no exporta marcadores en FCP7 XML
        L += ['', '## Marcadores', f'- {A["marks"]} → {B["marks"]}']

    L += ['', '## Qué hacer con esto (Claude)',
          '1. Separar ajustes propios de este vídeo de patrones (se repiten o el editor los confirma).',
          '2. Por cada patrón: regla concreta y medible en el archivo que toca (preset.json, graficos.md, montaje.md…).',
          '3. Registrar en references/aprendizajes.md (fecha, quién, evidencia, regla, archivo cambiado).']
    txt = '\n'.join(L)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(txt)
    print(txt)


if __name__ == '__main__':
    main()
