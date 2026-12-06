#!/usr/bin/env python3
"""Gráficos del estilo (PNG transparentes, 3840x2160 por defecto).

Uso:  PY rotulos.py SPEC.json OUTDIR   (o un solo gráfico: PY rotulos.py --tipo golpe --texto "SIN HOTEL" out.png)
SPEC = lista de {"id", "tipo", ...}. Tipos:
  golpe     texto grande mayúsculas centrado            {texto, y?}
  estado    cursiva negrita lateral ("7 días restantes") {texto, pos?: centro|derecha|izquierda}
  hora      reloj tipo Villegas ("sáb 09:12")          {texto}
  lista     apilada arriba-derecha, un PNG por estado  {lineas:[...]}  → id-a.png, id-b.png… (letras: Resolve toma un número final como secuencia de imágenes)
  cifra     número gigante con brillo                  {texto}
  tarjeta   fondo blanco, texto negro centrado (opaco) {texto, sub?}
  subtitulo pequeño abajo centro, minúscula            {texto, destaca?: palabra en amarillo}
  doc       minúscula arriba-izquierda (documental)    {lineas:[...]} → un PNG por estado (id-a.png, id-b.png…)
"""
import argparse, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HN = '/System/Library/Fonts/HelveticaNeue.ttc'
FACE = dict(bold=1, bolditalic=3, medium=10, mediumitalic=11, regular=0, condblack=9)
BLANCO, NEGRO, AMARILLO = (255, 255, 252, 255), (12, 12, 12, 255), (251, 221, 72, 255)


def font(face, px):
    return ImageFont.truetype(HN, int(px), index=FACE[face])


def lienzo(W, H, fondo=(0, 0, 0, 0)):
    return Image.new('RGBA', (W, H), fondo)


def texto_con_sombra(img, xy, txt, f, fill=BLANCO, anchor='la', sombra=0.45, blur=None, brillo=None):
    W, H = img.size
    s = W / 3840
    capa = lienzo(W, H)
    d = ImageDraw.Draw(capa)
    if brillo:
        g = lienzo(W, H)
        ImageDraw.Draw(g).text(xy, txt, font=f, fill=brillo, anchor=anchor)
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(28 * s)))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(10 * s)))
    sh = lienzo(W, H)
    ImageDraw.Draw(sh).text((xy[0], xy[1] + 6 * s), txt, font=f, fill=(0, 0, 0, int(255 * sombra)), anchor=anchor)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur((blur or 14) * s)))
    d.text(xy, txt, font=f, fill=fill, anchor=anchor)
    img.alpha_composite(capa)


def golpe(W, H, texto, y=0.5, **_):
    img = lienzo(W, H)
    f = font('bold', H * 0.16)
    while f.getlength(texto.upper()) > W * 0.9:
        f = font('bold', f.size * 0.92)
    texto_con_sombra(img, (W / 2, H * y), texto.upper(), f, anchor='mm', sombra=0.5)
    return [img]


def estado(W, H, texto, pos='derecha', **_):
    img = lienzo(W, H)
    f = font('bolditalic', H * 0.065)
    x, anc = {'derecha': (W * 0.93, 'rm'), 'izquierda': (W * 0.07, 'lm'), 'centro': (W / 2, 'mm')}[pos]
    lineas = texto.split('\n')
    lh = f.size * 1.0
    y0 = H * 0.5 - lh * (len(lineas) - 1) / 2
    for i, l in enumerate(lineas):
        texto_con_sombra(img, (x, y0 + i * lh), l, f, anchor=anc)
    return [img]


def hora(W, H, texto, **_):
    img = lienzo(W, H)
    f = font('medium', H * 0.05)
    texto_con_sombra(img, (W * 0.06, H * 0.09), texto, f, anchor='lm', sombra=0.55)
    return [img]


def lista(W, H, lineas, **_):
    f = font('bold', H * 0.042)
    out = []
    for n in range(1, len(lineas) + 1):
        img = lienzo(W, H)
        for i, l in enumerate(lineas[:n]):
            texto_con_sombra(img, (W * 0.955, H * 0.07 + i * f.size * 1.12), l, f, anchor='ra', sombra=0.5)
        out.append(img)
    return out


def cifra(W, H, texto, **_):
    img = lienzo(W, H)
    f = font('bold', H * 0.13)
    while f.getlength(texto) > W * 0.9:
        f = font('bold', f.size * 0.92)
    texto_con_sombra(img, (W / 2, H * 0.14), texto, f, anchor='mt', brillo=(255, 255, 255, 170))
    return [img]


def tarjeta(W, H, texto, sub=None, **_):
    img = lienzo(W, H, (255, 255, 255, 255))
    d = ImageDraw.Draw(img)
    f = font('bold', H * 0.075)
    while f.getlength(texto) > W * 0.8:
        f = font('bold', f.size * 0.92)
    d.text((W / 2, H * (0.47 if sub else 0.5)), texto, font=f, fill=NEGRO, anchor='mm')
    if sub:
        d.text((W / 2, H * 0.56), sub, font=font('regular', H * 0.032), fill=(90, 90, 90, 255), anchor='mm')
    return [img]


def subtitulo(W, H, texto, destaca=None, **_):
    img = lienzo(W, H)
    f = font('medium', H * 0.034)
    t = texto.lower()
    x = W / 2 - f.getlength(t) / 2
    y = H * 0.905
    for i, w in enumerate(t.split(' ')):
        pal = w + (' ' if i < len(t.split(' ')) - 1 else '')
        col = AMARILLO if destaca and w.strip('.,!?¿¡') == destaca.lower() else BLANCO
        texto_con_sombra(img, (x, y), pal, f, fill=col, anchor='ls', sombra=0.7, blur=8)
        x += f.getlength(pal)
    return [img]


def doc(W, H, lineas, **_):
    f = font('regular', H * 0.028)
    out = []
    for n in range(1, len(lineas) + 1):
        img = lienzo(W, H)
        for i, l in enumerate(lineas[:n]):
            texto_con_sombra(img, (W * 0.08, H * 0.12 + i * f.size * 1.15), l.lower(), f, anchor='la', sombra=0.3, blur=6)
        out.append(img)
    return out


TIPOS = dict(golpe=golpe, estado=estado, hora=hora, lista=lista, cifra=cifra, tarjeta=tarjeta, subtitulo=subtitulo, doc=doc)


def render(spec, outdir, W=3840, H=2160):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    hechos = []
    for g in spec:
        imgs = TIPOS[g['tipo']](W, H, **{k: v for k, v in g.items() if k not in ('id', 'tipo')})
        for i, im in enumerate(imgs, 1):
            p = outdir / (f"{g['id']}.png" if len(imgs) == 1 else f"{g['id']}-{chr(96 + i)}.png")
            im.save(p, optimize=True)
            hechos.append(str(p))
    return hechos


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('spec', nargs='?')
    ap.add_argument('out')
    ap.add_argument('--tipo')
    ap.add_argument('--texto')
    ap.add_argument('--res', default='3840x2160')
    a = ap.parse_args()
    W, H = map(int, a.res.split('x'))
    if a.tipo:
        key = 'lineas' if a.tipo in ('lista', 'doc') else 'texto'
        val = a.texto.split('|') if key == 'lineas' else a.texto
        p = Path(a.out)
        print(render([{'id': p.stem, 'tipo': a.tipo, key: val}], p.parent, W, H))
    else:
        print('\n'.join(render(json.loads(Path(a.spec).read_text()), a.out, W, H)))
