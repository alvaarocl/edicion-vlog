#!/usr/bin/env python3
"""Busca y descarga audio con licencia abierta de Openverse (api.openverse.org, sin clave).

Uso:
  PY openverse.py buscar "whoosh" [--n 20] [--duracion corta|media|larga] [--categoria sound_effect|music]
  PY openverse.py bajar ID CATEGORIA TIPO        # p. ej. bajar 1a2b… sfx whoosh  ·  bajar … musica epico
Solo licencias que permiten uso comercial y modificación: CC0, PDM y CC BY (BY exige crédito en la descripción).
Nunca NC ni ND (no valen para YouTube monetizado). Cada descarga queda en biblioteca/<cat>/<tipo>/ y en
biblioteca/licencias.json con autor, licencia, URL y la línea de crédito lista para pegar.
"""
import argparse, json, re, sys, urllib.parse, urllib.request
from pathlib import Path

API = 'https://api.openverse.org/v1/audio/'
BIB = Path.home() / '.local/share/video-tools/biblioteca'
UA = {'User-Agent': 'edicion-vlog/1.0'}
LIC = 'cc0,pdm,by'


def get(url):
    return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read())


def buscar(q, n, duracion=None, categoria=None):
    p = {'q': q, 'license': LIC, 'page_size': n, 'mature': 'false'}
    if duracion:
        p['length'] = {'corta': 'short', 'media': 'medium', 'larga': 'long'}[duracion]
    if categoria:
        p['category'] = categoria
    r = get(API + '?' + urllib.parse.urlencode(p))
    for a in r.get('results', []):
        dur = (a.get('duration') or 0) / 1000
        print(f"{a['id']}  {a['license']:<4} {dur:6.1f}s  {a.get('source', ''):<10} {a['title'][:60]}  · {a.get('creator', '')}")
    print(f"({r.get('result_count', 0)} resultados)")


def credito(a):
    lic = a['license'].upper()
    url = a.get('license_url', '')
    return f"«{a['title']}» de {a.get('creator', 'desconocido')} ({a.get('foreign_landing_url', '')}), {('CC ' + lic) if lic not in ('CC0', 'PDM') else lic} {url}".strip()


def bajar(i, cat, tipo):
    a = get(f'{API}{i}/')
    if a['license'] not in ('cc0', 'pdm', 'by'):
        sys.exit(f"licencia {a['license']} no permitida (solo CC0, PDM, CC BY)")
    url = a.get('url')
    ext = (a.get('filetype') or Path(urllib.parse.urlparse(url).path).suffix.lstrip('.') or 'mp3').lower()
    slug = re.sub(r'[^a-z0-9]+', '-', a['title'].lower()).strip('-')[:50]
    dest = BIB / ('sfx' if cat == 'sfx' else 'musica') / tipo / f'ov-{i[:8]}-{slug}.{ext}'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())
    lj = BIB / 'licencias.json'
    reg = json.loads(lj.read_text()) if lj.exists() else []
    reg.append(dict(archivo=str(dest.relative_to(BIB)), titulo=a['title'], autor=a.get('creator'), fuente=url,
                    pagina=a.get('foreign_landing_url'), licencia=f"Openverse · {a['license'].upper()} {a.get('license_version') or ''}".strip(),
                    atribucion=a['license'] == 'by', credito=credito(a)))
    lj.write_text(json.dumps(reg, ensure_ascii=False, indent=1))
    print(dest)
    if a['license'] == 'by':
        print('CRÉDITO (va a la descripción del vídeo):', credito(a))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    b = sp.add_parser('buscar')
    b.add_argument('q')
    b.add_argument('--n', type=int, default=20)
    b.add_argument('--duracion', choices=['corta', 'media', 'larga'])
    b.add_argument('--categoria', choices=['sound_effect', 'music', 'podcast', 'audiobook', 'pronunciation'])
    d = sp.add_parser('bajar')
    d.add_argument('id')
    d.add_argument('cat', choices=['sfx', 'musica'])
    d.add_argument('tipo')
    x = ap.parse_args()
    buscar(x.q, x.n, x.duracion, x.categoria) if x.cmd == 'buscar' else bajar(x.id, x.cat, x.tipo)
