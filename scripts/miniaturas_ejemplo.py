"""3 miniaturas para la prueba A/B/C de YouTube (Probar y comparar). Fotogramas reales, sin IA."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
M = Path(__file__).parent; SK = Path.home() / '.claude/skills/edicion-vlog/assets'
W, H = 1280, 720; COB = (36, 57, 255); ELEC = (133, 147, 255); NAVY = (14, 26, 59)
def f(px, peso='Black'):
    x = ImageFont.truetype(str(SK / 'fonts/archivo/Archivo.ttf'), px); x.set_variation_by_name(peso); return x
def fondo(cara, cx, cy, zoom=1.0, lado='der'):
    im = Image.open(M / cara).convert('RGB')
    cw = int(im.width / 1.5 / zoom); ch = int(cw * 9 / 16)
    x0 = int(cx * im.width - cw * (0.70 if lado == 'der' else 0.30)); y0 = int(cy * im.height - ch * 0.40)
    x0 = max(0, min(x0, im.width - cw)); y0 = max(0, min(y0, im.height - ch))
    im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Brightness(im).enhance(1.25); im = ImageEnhance.Contrast(im).enhance(1.12); im = ImageEnhance.Color(im).enhance(1.1)
    # oscurecer el lado del texto (degradado) para que se lea
    import numpy as np
    xs = np.linspace(0, 1, W)[None, :].repeat(H, 0)
    k = np.clip((0.62 - xs) / 0.32, 0, 1) if lado == 'der' else np.clip((xs - 0.38) / 0.32, 0, 1)
    g = Image.fromarray((k ** 1.2 * 235).astype('uint8'))
    return Image.composite(Image.new('RGB', (W, H), NAVY), im, g)
def texto(d, xy, t, px, color=(255, 255, 255), peso='Black', sombra=True, ancla='ls'):
    fo = f(px, peso)
    if sombra:
        d.text((xy[0] + 4, xy[1] + 6), t, font=fo, fill=(0, 0, 0, 160), anchor=ancla)
    d.text(xy, t, font=fo, fill=color, anchor=ancla); return d.textbbox(xy, t, font=fo, anchor=ancla)
def barra(d, bb, grosor=14, dy=18):
    d.rectangle([bb[0], bb[3] + dy, bb[2], bb[3] + dy + grosor], fill=COB)

# A · la cifra: «39 %» + «te echan»
a = fondo('cara-a.png', 0.48, 0.44, 1.35); d = ImageDraw.Draw(a, 'RGBA')
bb = texto(d, (60, 330), '39 %', 250); barra(d, bb)
texto(d, (66, 470), 'de las tiendas', 58, peso='ExtraBold')
texto(d, (66, 540), 'echan a la IA', 58, ELEC, 'ExtraBold')
a.save(M / 'A-cifra.jpg', quality=92)

# B · la demo: la pregunta real de Grok, citada en grande, + «¿le dejas comprar?»
b = fondo('cara-b.png', 0.50, 0.44, 1.35); d = ImageDraw.Draw(b, 'RGBA')
lg = Image.open(SK / 'logos/grok.png').convert('RGBA'); lg = lg.crop(lg.getbbox()); lg = lg.resize((96, int(96 * lg.height / lg.width)), Image.LANCZOS)
b.paste(lg, (60, 70), lg)
d.rounded_rectangle([60, 190, 640, 300], 30, fill=(28, 28, 30, 235))
texto(d, (88, 262), '¿Me das permiso para comprarlo?', 34, peso='SemiBold', sombra=False)
texto(d, (52, 520), '¿le dejas', 112); bb = texto(d, (52, 640), 'comprar?', 112, ELEC)
b.save(M / 'B-grok.jpg', quality=92)

# C · las marcas: logos + «compran por ti»
c = fondo('cara-c.png', 0.50, 0.44, 1.35); d = ImageDraw.Draw(c, 'RGBA')
x = 64
for n in ('openai', 'claude', 'grok'):
    lg = Image.open(SK / f'logos/{n}.png').convert('RGBA'); lg = lg.crop(lg.getbbox()); lg = lg.resize((int(lg.width * 130 / lg.height), 130), Image.LANCZOS)
    c.paste(lg, (x, 120), lg); x += lg.width + 54
bb = texto(d, (60, 460), 'ya compran', 120); texto(d, (60, 590), 'por ti', 120, ELEC); barra(d, d.textbbox((60, 590), 'por ti', font=f(120), anchor='ls'))
c.save(M / 'C-marcas.jpg', quality=92)

tri = Image.new('RGB', (W * 3 + 40, H), (20, 20, 20))
for i, n in enumerate(('A-cifra.jpg', 'B-grok.jpg', 'C-marcas.jpg')):
    tri.paste(Image.open(M / n), (i * (W + 20), 0))
tri.resize((tri.width // 2, H // 2)).save(M / 'comparativa.jpg', quality=88)
print('ok')
