#!/usr/bin/env python3
"""Descarga (o completa) la biblioteca de audio desde assets/biblioteca.json.

Uso: PY biblioteca.py [--añadir CATEGORIA [free-sound-effects|free-stock-music] N]
- Sin argumentos: baja lo que falte del manifiesto a ~/.local/share/video-tools/biblioteca.
- --añadir: lista la categoría en Mixkit, baja N items nuevos y los añade al manifiesto
  (assets/biblioteca.json, versionado en git para que el otro Mac los reciba).
Solo Mixkit (licencia gratuita, uso en YouTube/TikTok monetizado, sin atribución).
"""
import json, re, subprocess, sys, urllib.request
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
MAN = SKILL / 'assets' / 'biblioteca.json'
BIB = Path.home() / '.local/share/video-tools/biblioteca'


def bajar(entry):
    f = BIB / entry['archivo']
    if f.exists() and f.stat().st_size > 1000:
        return False
    f.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(entry['fuente'], headers={'User-Agent': 'Mozilla/5.0'})
    f.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    return True


def main():
    reg = json.loads(MAN.read_text())
    if len(sys.argv) > 1 and sys.argv[1] == '--añadir':
        cat, kind, n = sys.argv[2], sys.argv[3], int(sys.argv[4])
        dest = 'sfx' if kind == 'free-sound-effects' else 'musica'
        out = subprocess.run([sys.executable, str(SKILL / 'scripts/mixkit.py'), cat, kind], capture_output=True, text=True).stdout
        tengo = {e['fuente'] for e in reg}
        nuevos = 0
        for line in out.strip().split('\n'):
            if line.count('|') != 2 or nuevos >= n:
                continue
            i, titulo, url = line.split('|')
            if url in tengo:
                continue
            slug = re.sub(r'[^a-z0-9]+', '-', titulo.lower()).strip('-')
            reg.append(dict(archivo=f'{dest}/{cat}/{i}-{slug}.mp3', titulo=titulo, fuente=url,
                            pagina=f'https://mixkit.co/{kind}/{cat}/',
                            licencia='Mixkit ' + ('Sound Effects' if dest == 'sfx' else 'Stock Music') + ' Free License'))
            nuevos += 1
        MAN.write_text(json.dumps(reg, ensure_ascii=False, indent=1))
        print(f'{nuevos} nuevos en el manifiesto ({cat})')
    bajados = sum(bajar(e) for e in reg)
    (BIB / 'licencias.json').write_text(json.dumps(reg, ensure_ascii=False, indent=1))
    print(f'biblioteca: {len(reg)} audios ({bajados} descargados ahora) en {BIB}')


if __name__ == '__main__':
    main()
