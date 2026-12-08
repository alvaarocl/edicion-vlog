#!/usr/bin/env python3
"""Gráficos animados del estilo (clips ProRes 4444 con alfa) sincronizados con la voz.

Se llama desde exportar.py cuando la EDL tiene "graficos": [...]. Cada gráfico se renderiza a
`rotulos/<id>.mov` (caché por contenido) y se coloca solo en V2. Estilos y medidas en
assets/preset.json; tipos de entrada y ejemplos en references/graficos.md.

Tiempos en segundos de la LÍNEA DE TIEMPO final (no del bruto). Los onsets se sacan de
transcripciones/*.json (palabra.s) trasladados con el reloj de la EDL.
"""
import hashlib, json, subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SKILL = Path(__file__).resolve().parents[1]
PRESET = json.loads((SKILL / 'assets' / 'preset.json').read_text())
MATTE = Path.home() / '.local/share/video-tools/matte'
FPS = 30
_fonts = {}


def fuente(spec, px):
    key = (spec, int(px))
    if key not in _fonts:
        fam, _, face = spec.partition(':')
        F = PRESET['fuentes']
        if fam == 'hn':
            _fonts[key] = ImageFont.truetype(F['hn'], int(px), index=F['hn_indices'][face])
        else:
            ruta = Path(F[fam])
            f = ImageFont.truetype(str(ruta if ruta.is_absolute() else SKILL / ruta), int(px))
            f.set_variation_by_name(face)
            _fonts[key] = f
    return _fonts[key]


def hexrgba(h, a=255):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


# ---------- tipografía con tracking y kerning por pares ----------
def ancho(txt, f, track):
    if not txt:
        return 0
    w = 0
    for i, ch in enumerate(txt):
        nxt = txt[i + 1] if i + 1 < len(txt) else ''
        w += (f.getlength(ch + nxt) - f.getlength(nxt)) if nxt else f.getlength(ch)
        if nxt:
            w += track * f.size
    return w


def dibuja(d, x, y, txt, f, track, fill, stroke=0):
    """x,y = origen izquierdo de la línea base ('ls')."""
    for i, ch in enumerate(txt):
        d.text((x, y), ch, font=f, fill=fill, anchor='ls', stroke_width=stroke, stroke_fill=fill if stroke else None)
        nxt = txt[i + 1] if i + 1 < len(txt) else ''
        x += ((f.getlength(ch + nxt) - f.getlength(nxt)) if nxt else f.getlength(ch)) + (track * f.size if nxt else 0)


def capa_texto(W, H, piezas, est, s):
    """piezas: [(texto, x_px, y_base_px, color_rgba)] → RGBA con trazo y sombra del estilo.
    est['barra'] (estilos firma_*): barra de color bajo la última pieza, como la marca de Álvaro."""
    f = fuente(est['fuente'], est['px'] * s)
    tr = est.get('track', 0)
    barra = None
    if est.get('barra') and piezas:
        b = est['barra']
        txt, x, y, _ = piezas[-1]
        w = ancho(txt, f, tr) * b.get('ancho', 1.0)
        g = max(int(round(f.size * b.get('grosor', 0.08))), 2)
        y0 = int(y + f.size * b.get('dy', 0.14))
        barra = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(barra).rectangle([int(x), y0, int(x + w), y0 + g], fill=hexrgba(b.get('color', '#2439FF')))
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    trazo = int(round(est.get('trazo', 0) * s))
    if trazo:  # trazo negro en una pasada previa para que no pise el relleno vecino
        st = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(st)
        for txt, x, y, _ in piezas:
            dibuja(d, x, y, txt, f, tr, (8, 6, 4, 255), stroke=trazo)
        img = st
    fill = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(fill)
    for txt, x, y, col in piezas:
        dibuja(d, x, y, txt, f, tr, col)
    if barra is not None:
        img.alpha_composite(barra)
    img.alpha_composite(fill)
    som = est.get('sombra', 'ninguna')
    if som != 'ninguna':
        p = PRESET['sombra_suave'] if som == 'suave' else {'blur': 2.5, 'alpha': 0.75, 'dy': 4}
        a = np.array(img)[:, :, 3]
        sh = Image.fromarray(a).filter(ImageFilter.GaussianBlur(p['blur'] * s))
        sh_rgba = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        sh_rgba.putalpha(Image.fromarray((np.array(sh) * p['alpha']).astype(np.uint8)))
        base = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        base.alpha_composite(sh_rgba, (0, int(p['dy'] * s)))
        base.alpha_composite(img)
        img = base
    return img


def linea_xy(txt, est, s, W, H, x_rel, y_base):
    f = fuente(est['fuente'], est['px'] * s)
    w = ancho(txt, f, est.get('track', 0))
    al = est.get('alinear', 'centro')
    x = W * x_rel - (w / 2 if al == 'centro' else (w if al == 'derecha' else 0))
    return x, y_base


def asc(est, s):
    f = fuente(est['fuente'], est['px'] * s)
    return f.getmetrics()[0]


# ---------- estados: lista de (t_inicio, capa) ----------
def estados(g, W, H):
    est = dict(PRESET['estilos'][g['estilo']]); est.update({k: v for k, v in g.items() if k in est or k in
                                                              ('x', 'y', 'px', 'track', 'detras', 'color', 'alinear', 'trazo', 'sombra', 'barra')})
    s = H / 1080
    tipo = est.get('tipo', g['estilo'])  # firma_* reutilizan la maquetación de un estilo base
    blanco = hexrgba(est.get('color', '#FFFFFC'))
    out = []
    if tipo in ('lista', 'nota', 'doc'):
        lineas = g.get('lineas') or [[l, g['t']] for l in g['texto'].split('\n')]  # [[texto, t], …]
        pitch = est['px'] * s * est.get('interlinea', 1.2)
        y0 = H * est['y'] + asc(est, s)
        if tipo == 'doc':
            filas, actual = [], []
            for item in lineas:
                if len(item) > 2 and item[2] and actual:
                    filas.append(actual); actual = []
                actual.append(item)
            filas.append(actual)
            orden = [(fi, wi) for fi, fila in enumerate(filas) for wi in range(len(fila))]
            for k, (fi, wi) in enumerate(orden):
                piezas = []
                visibles = orden[:k + 1]
                for r, fila in enumerate(filas):
                    words = [fila[j][0] for (ff, j) in visibles if ff == r]
                    if words:
                        txt = ' '.join(words)
                        x, y = linea_xy(txt, est, s, W, H, est['x'], y0 + r * pitch)
                        piezas.append((txt, x, y, blanco))
                out.append((filas[fi][wi][1], capa_texto(W, H, piezas, est, s)))
        else:
            if tipo == 'nota':
                lineas = [[l, g['t']] for l in g['texto'].split('\n')] if 'texto' in g else lineas
            for k in range(len(lineas)):
                piezas = []
                for i, (txt, _) in enumerate(lineas[:k + 1]):
                    x, y = linea_xy(txt, est, s, W, H, est['x'], y0 + i * pitch)
                    piezas.append((txt, x, y, blanco))
                out.append((lineas[k][1], capa_texto(W, H, piezas, est, s)))
    elif tipo in ('estado', 'golpe', 'cifra'):
        txt = g['texto'].upper() if est.get('mayus') else g['texto']
        lines = txt.split('\n')
        pitch = est['px'] * s * est.get('interlinea', 1.0)
        y0 = H * est['y'] + asc(est, s) if tipo == 'cifra' else H * est['y'] - pitch * (len(lines) - 1) / 2 + asc(est, s) * 0.35
        piezas = []
        for i, l in enumerate(lines):
            x, y = linea_xy(l, est, s, W, H, est['x'], y0 + i * pitch)
            piezas.append((l, x, y, blanco))
        out.append((g['t'], capa_texto(W, H, piezas, est, s)))
    elif tipo == 'cinetica':
        # palabras [[texto, t, x_rel?, y_rel?]] ; "limpia": true en una palabra borra las anteriores
        vis = []
        for p in g['palabras']:
            txt, t = p[0], p[1]
            x_rel = p[2] if len(p) > 2 else est['x']
            y_rel = p[3] if len(p) > 3 else est['y']
            if len(p) > 4 and p[4] == 'limpia':
                vis = []
            vis.append((txt, x_rel, y_rel))
            piezas = []
            for (w_, xr, yr) in vis:
                x, y = linea_xy(w_, est, s, W, H, xr, 0)
                piezas.append((w_, x, H * yr + asc(est, s) * 0.36, blanco))
            out.append((t, capa_texto(W, H, piezas, est, s)))
    elif tipo == 'sub':
        destaque = hexrgba(est['destaque'])
        for fr_ in g['frases']:  # [texto, t, palabra_destacada?]
            txt, t = fr_[0], fr_[1]
            hl = (fr_[2] if len(fr_) > 2 else '') or ''
            f = fuente(est['fuente'], est['px'] * s)
            tr = est.get('track', 0)
            total = ancho(txt, f, tr)
            x = W * est['x'] - total / 2
            y = H * est['y']
            piezas = []
            for i, w_ in enumerate(txt.split(' ')):
                pal = w_ + (' ' if i < len(txt.split(' ')) - 1 else '')
                col = destaque if hl and w_.strip('.,!?¿¡').lower() in hl.lower().split() else blanco
                piezas.append((pal, x, y, col))
                x += ancho(pal, f, tr) + (tr * f.size)
            out.append((t, capa_texto(W, H, piezas, est, s)))
    elif tipo == 'logos':
        # marcas: su logo, nunca el nombre escrito. logos: [[nombre_o_ruta, t], …] → fila que crece al decirlos
        alto = int(est['px'] * s)
        gap = int(alto * est.get('separacion', 0.45))
        ims = []
        for item in g['logos']:
            ruta = Path(item[0]) if str(item[0]).endswith('.png') else SKILL / 'assets' / 'logos' / f'{item[0]}.png'
            im = Image.open(ruta).convert('RGBA')
            im = im.crop(im.getbbox())
            ims.append((im.resize((max(int(im.width * alto / im.height), 1), alto), Image.LANCZOS), item[1]))
        for k in range(len(ims)):
            fila = ims[:k + 1]
            total = sum(i.width for i, _ in fila) + gap * k
            x = W * est['x'] - (total / 2 if est.get('alinear', 'centro') == 'centro' else (total if est.get('alinear') == 'derecha' else 0))
            y = int(H * est['y'])
            capa = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            for im, _ in fila:
                capa.alpha_composite(im, (int(x), y)); x += im.width + gap
            if est.get('sombra', 'ninguna') != 'ninguna':
                p = PRESET['sombra_suave']
                a = Image.fromarray((np.array(capa)[:, :, 3] * p['alpha']).astype(np.uint8)).filter(ImageFilter.GaussianBlur(p['blur'] * s))
                base = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, H), (0, 0, 0, 255)); sh.putalpha(a)
                base.alpha_composite(sh, (0, int(p['dy'] * s))); base.alpha_composite(capa); capa = base
            out.append((fila[-1][1], capa))
    else:
        raise ValueError(f'estilo desconocido {tipo}')
    return est, sorted(out, key=lambda e: e[0])


# ---------- máscara del sujeto en la línea de tiempo ----------
def guiado(I, p, r, eps):
    """Filtro guiado (He et al.): bordes de la máscara p ajustados a la imagen I (0..1)."""
    import cv2
    box = lambda x: cv2.boxFilter(x, -1, (r, r))
    mI, mp = box(I), box(p)
    a = (box(I * p) - mI * mp) / (box(I * I) - mI * mI + eps)
    b = mp - a * mI
    return np.clip(box(a) * I + box(b), 0, 1)


def mascaras(edl, n0, n1, W, H):
    """Matte (H×W float 0..1) por frame de la línea de tiempo [n0,n1), con el zoom del plano aplicado.
    Cada frame toma la máscara del INSTANTE real del bruto (sirve con brutos a 25/29,97/30/60 fps)
    y se refina con filtro guiado sobre la imagen a resolución de salida."""
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from exportar import zoom_en
    res = np.zeros((n1 - n0, H, W), np.float32)
    for c in edl.v1:
        a, b = max(n0, c['n_off']), min(n1, c['n_off'] + c['n_dur'])
        if a >= b:
            continue
        t0 = (c['n_in'] + a - c['n_off']) / FPS
        dur = (b - a) / FPS + 0.2
        sfps = c['info'].get('fps') or FPS
        iw, ih = c['info']['w'], c['info']['h']
        k = min(W / iw, H / ih)  # Resolve encaja el clip en el lienzo
        mw, mh = int(round(iw * k)) // 2 * 2, int(round(ih * k)) // 2 * 2
        raw = subprocess.run([str(MATTE), str(c['src']), f'{t0:.4f}', f'{dur:.4f}', str(mw), str(mh)],
                             capture_output=True).stdout
        M = np.frombuffer(raw, np.uint8).reshape(-1, mh, mw)
        gray = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0:.4f}', '-i', str(c['src']), '-t', f'{dur:.4f}',
                               '-vf', f'scale={mw}:{mh}', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'],
                              capture_output=True).stdout
        G = np.frombuffer(gray, np.uint8).reshape(-1, mh, mw)
        r = max(int(8 * H / 1080), 3) | 1
        for j in range(b - a):
            i = min(int(round(j / FPS * sfps)), len(M) - 1, len(G) - 1)  # instante real del bruto
            m = M[i].astype(np.float32) / 255
            m = guiado(G[i].astype(np.float32) / 255, m, r, 1e-3)
            m = np.clip((m - 0.12) / 0.76, 0, 1)  # borde más definido sin escalonar
            z = zoom_en(c.get('zoom'), (a + j - c['n_off']) / FPS)
            zw, zh = int(round(mw * z)), int(round(mh * z))
            mz = np.array(Image.fromarray((m * 255).astype(np.uint8)).resize((zw, zh), Image.BILINEAR), np.float32) / 255
            canvas = np.zeros((H, W), np.float32)
            ox, oy = (W - zw) // 2, (H - zh) // 2  # zoom alrededor del centro, como Basic Motion
            sx0, sy0 = max(-ox, 0), max(-oy, 0)
            dx0, dy0 = max(ox, 0), max(oy, 0)
            ww, hh = min(zw - sx0, W - dx0), min(zh - sy0, H - dy0)
            canvas[dy0:dy0 + hh, dx0:dx0 + ww] = mz[sy0:sy0 + hh, sx0:sx0 + ww]
            res[a + j - n0] = canvas
    return res


# ---------- render ----------
CAB, COLA = 30, 60  # frames de margen (1 s antes, 2 s después) para poder alargar el texto en Resolve


def render(g, edl, outdir, W, H):
    if g['estilo'] == 'pantalla':  # grabación de pantalla en tarjeta (scripts/pantalla.py)
        import pantalla
        return pantalla.render(g, edl, outdir, W, H)
    est, sts = estados(g, W, H)
    n0 = int(round(sts[0][0] * FPS))
    n1 = int(round(g['fin'] * FPS))
    detras = est.get('detras', False) and g.get('detras', True)
    key = hashlib.sha1(json.dumps(['mascara-v3-margen-709', g, W, H, PRESET['estilos'][g['estilo']], [c.get('zoom') for c in edl.v1] if detras else 0,
                                   [(str(c['src']), c['n_in'], c['n_off']) for c in edl.v1] if detras else 0],
                                  sort_keys=True, default=str).encode()).hexdigest()[:10]
    # margen para alargar en el editor: CAB frames antes (primer estado) y COLA después (último estado)
    cab = min(CAB, n0)
    if g.get('estable'):
        # nombre fijo por id: al corregir un texto se sobrescribe el mismo archivo y Resolve lo actualiza
        # en la timeline ya montada (sin reimportar ni perder los cambios del editor)
        out = Path(g['archivo_fijo']) if g.get('archivo_fijo') else Path(outdir) / f"{g['estilo']}--{g['id']}.mov"
        huella = out.with_suffix('.huella')
        if out.exists() and huella.exists() and huella.read_text() == key:
            return out, n0, n1 - n0, cab
        huella.write_text(key)
    else:
        out = Path(outdir) / f"{g['estilo']}--{g['id']}-{key}.mov"
        if out.exists():
            return out, n0, n1 - n0, cab
    mats = mascaras(edl, n0, n1, W, H) if detras else None
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}',
                           '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt',
                           'yuva444p10le', '-vendor', 'apl0', str(out)], stdin=subprocess.PIPE)
    arrs = [(int(round(t * FPS)), np.array(im)) for t, im in sts]
    for n in range(n0 - cab, n1 + COLA):
        nm = min(max(n, n0), n1 - 1)  # fuera del rango útil se congela el primer/último estado
        cur = None
        idx = -1
        for i, (nt, arr) in enumerate(arrs):
            if nt <= nm:
                cur, idx = arr, i
        if cur is None:
            frame = np.zeros((H, W, 4), np.uint8)
        else:
            frame = cur.copy()
            if est.get('entrada') == 'nil4':  # 4 frames: opacidad y escala
                k = nm - arrs[idx][0]
                if n >= n0 and k < 4:
                    op = [0.35, 0.6, 0.85, 1][k]; sc = [1.06, 1.04, 1.02, 1][k]
                    im = Image.fromarray(frame)
                    zw, zh = int(W * sc), int(H * sc)
                    im = im.resize((zw, zh), Image.BICUBIC).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
                    frame = np.array(im); frame[:, :, 3] = (frame[:, :, 3] * op).astype(np.uint8)
            if mats is not None:
                frame[:, :, 3] = (frame[:, :, 3] * (1 - mats[nm - n0])).astype(np.uint8)
        ff.stdin.write(frame.tobytes())
    ff.stdin.close(); ff.wait()
    return out, n0, n1 - n0, cab
