#!/usr/bin/env python3
"""Estilo `pantalla` (firma de Álvaro): una grabación de pantalla dentro de una tarjeta
redondeada con sombra, sobre fondo navy con halo cobalto y grano, y un acercamiento suave
al trozo de pantalla del que se está hablando. A pantalla completa el texto de una web o de
un chat no se lee en el móvil; así sí.

En la EDL (dentro de "graficos", se coloca en V2 encima del plano que habla):
  {"estilo": "pantalla", "id": "grok-pide", "clip": "../brutos/demo.mp4", "in": 6.0,
   "t": [plano, s_del_bruto], "fin": {"fin": plano}, "velocidad": 1.0,
   "etiqueta": "Grok",
   "foco": [[0, 0.5, 0.5, 1.0], [1.2, 0.5, 0.35, 1.8]]}
`in`: segundo de la grabación que se ve en `t`. `velocidad`: 2 = la grabación va al doble.
`foco`: [[t_rel, cx, cy, zoom]] con cx, cy relativos a la grabación (0–1) y zoom 1 = se ve
entera; entre claves se interpola con suavizado (smoothstep). Medidas en preset.json › pantalla.
"""
import hashlib, json, subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import graficos as G

FPS = G.FPS


def _suave(a):
    return a * a * (3 - 2 * a)


def foco_en(keys, t):
    if t <= keys[0][0]:
        return keys[0][1:]
    for (t0, *a), (t1, *b) in zip(keys, keys[1:]):
        if t0 <= t <= t1:
            k = _suave((t - t0) / max(t1 - t0, 1e-6))
            return [x + (y - x) * k for x, y in zip(a, b)]
    return keys[-1][1:]


def fondo(W, H, P):
    """Navy con halo cobalto arriba a la izquierda (como el banner del canal)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array(G.hexrgba(P['fondo'])[:3], np.float32)
    halo = np.array(G.hexrgba(P['halo'])[:3], np.float32)
    d = np.sqrt(((xx - W * P['halo_xy'][0]) / W) ** 2 + ((yy - H * P['halo_xy'][1]) / H) ** 2)
    k = np.clip(1 - d / P['halo_radio'], 0, 1) ** 2 * P['halo_fuerza']
    img = base * (1 - k[..., None]) + halo * k[..., None]
    return img


def render(g, edl, outdir, W, H):
    P = dict(G.PRESET['pantalla']); P.update({k: v for k, v in g.items() if k in P})
    s = H / 1080
    src = edl.media(g['clip'])
    n0, n1 = int(round(g['t'] * FPS)), int(round(g['fin'] * FPS))
    vel = g.get('velocidad', 1.0)
    foco = g.get('foco') or [[0, 0.5, 0.5, 1.0]]
    key = hashlib.sha1(json.dumps(['pantalla-v3-vel', g, W, H, P, str(src)], sort_keys=True, default=str).encode()).hexdigest()[:10]
    out = Path(outdir) / f"pantalla--{g['id']}-{key}.mov"
    if out.exists():
        return out, n0, n1 - n0, 0
    info = G_probe(src)
    sw, sh = info
    # tarjeta: ancho relativo, con la proporción de la grabación
    cw = int(W * P['ancho']); ch = int(cw * sh / sw)
    if ch > H * P['alto_max']:
        ch = int(H * P['alto_max']); cw = int(ch * sw / sh)
    cx0, cy0 = (W - cw) // 2, int((H - ch) // 2 + H * P.get('dy', 0))
    r = int(P['radio'] * s)
    mask = Image.new('L', (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw - 1, ch - 1], r, fill=255)
    mask_np = np.array(mask, np.float32)[..., None] / 255
    # sombra precomputada
    sh_img = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sh_img).rounded_rectangle([cx0, cy0 + int(P['sombra_dy'] * s), cx0 + cw, cy0 + ch + int(P['sombra_dy'] * s)], r, fill=255)
    sh_np = np.array(sh_img.filter(ImageFilter.GaussianBlur(P['sombra_blur'] * s)), np.float32)[..., None] / 255 * P['sombra_alpha']
    bg = fondo(W, H, P) * (1 - sh_np)
    fuera = np.ones((H, W, 1), np.float32)  # el grano va solo en el fondo: sobre la captura parecía ruido de cámara
    fuera[cy0:cy0 + ch, cx0:cx0 + cw] = 1 - mask_np
    # etiqueta (píldora) encima de la tarjeta
    etiqueta = None
    if g.get('etiqueta'):
        est = dict(G.PRESET['estilos']['firma_etiqueta'])
        f = G.fuente(est['fuente'], est['px'] * s)
        tw = G.ancho(g['etiqueta'], f, est['track'])
        pad = est['px'] * s * 0.55
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        y_base = cy0 - int(18 * s)
        d.rounded_rectangle([cx0, y_base - est['px'] * s - pad * 0.6, cx0 + tw + 2 * pad, y_base + pad * 0.6],
                            int(est['px'] * s), fill=G.hexrgba(P['halo'], 255))
        G.dibuja(d, cx0 + pad, y_base - est['px'] * s * 0.12, g['etiqueta'], f, est['track'], G.hexrgba('#FFFFFF'))
        etiqueta = np.array(lay, np.float32) / 255
    rng = np.random.default_rng(7)
    granos = [rng.normal(0, P['grano'] * 255, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
    n_src = (n1 - n0) + 2  # decodificar a FPS/vel: cada fotograma de salida avanza vel/FPS s de la grabación
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f"{g.get('in', 0):.3f}", '-i', str(src), '-vf',
                            f'fps={FPS / vel:.4f}', '-frames:v', str(n_src), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-c:v', 'prores_ks', '-profile:v', '3', '-pix_fmt',
                            'yuv422p10le', '-vendor', 'apl0', str(out)], stdin=subprocess.PIPE)
    last = None
    for n in range(n1 - n0):
        buf = dec.stdout.read(sw * sh * 3)
        if len(buf) == sw * sh * 3:
            last = Image.frombytes('RGB', (sw, sh), buf)
        frame_src = last
        cx, cy, z = foco_en(foco, n / FPS)
        vw, vh = sw / z, sh / z
        x0 = min(max(cx * sw - vw / 2, 0), sw - vw); y0 = min(max(cy * sh - vh / 2, 0), sh - vh)
        card = np.array(frame_src.resize((cw, ch), Image.LANCZOS, box=(x0, y0, x0 + vw, y0 + vh)), np.float32)
        fr = bg.copy()
        reg = fr[cy0:cy0 + ch, cx0:cx0 + cw]
        fr[cy0:cy0 + ch, cx0:cx0 + cw] = reg * (1 - mask_np) + card * mask_np
        if etiqueta is not None:
            a = etiqueta[..., 3:4]
            fr = fr * (1 - a) + etiqueta[..., :3] * 255 * a
        gr = np.repeat(np.repeat(granos[n % len(granos)], 2, 0), 2, 1)[:H, :W]
        fr = fr + gr[..., None] * fuera
        enc.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    dec.stdout.close(); dec.kill()
    return out, n0, n1 - n0, 0


def G_probe(src):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height', '-of', 'json', str(src)], capture_output=True, text=True).stdout)
    s = j['streams'][0]
    return s['width'], s['height']
