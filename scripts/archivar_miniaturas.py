from pathlib import Path
import json, csv, hashlib, io, time, urllib.request, concurrent.futures
from PIL import Image,ImageOps,ImageDraw,ImageFont
import numpy as np
import sys, subprocess, argparse
from datetime import date
parser=argparse.ArgumentParser(description="Archivar miniaturas públicas sin descargar vídeos")
parser.add_argument("--canal",required=True)
parser.add_argument("--out",required=True)
parser.add_argument("--nombre",required=True)
args=parser.parse_args()
ROOT=Path(args.out).expanduser().resolve();ROOT.mkdir(parents=True,exist_ok=True)
TABS=["videos","shorts","streams"]
if __name__=="__main__":
 for tab in TABS:
  dst=ROOT/f"{tab}.json"
  if dst.exists() and dst.stat().st_size: continue
  with dst.open("w") as f,(ROOT/f"{tab}.log").open("w") as log:
   proc=subprocess.run(["yt-dlp","--flat-playlist","--dump-single-json","--skip-download","--ignore-errors","--extractor-retries","2",args.canal.rstrip("/")+"/"+tab],stdout=f,stderr=log)
  print(tab,"catalogo",dst.stat().st_size,"bytes",flush=True)
FONT='/System/Library/Fonts/HelveticaNeue.ttc'

def fetch(item):
 i,tab,e=item;vid=e['id'];folder=ROOT/'miniaturas';folder.mkdir(exist_ok=True)
 dst=folder/f'{vid}.jpg'
 urls=[f'https://i.ytimg.com/vi/{vid}/maxresdefault.jpg']+[t['url'] for t in reversed(e.get('thumbnails',[]))]
 result={'indice':i,'tipo':tab,'id':vid,'titulo':e.get('title'),'url':e.get('url'),'duracion':e.get('duration'),'vistas_publicas':e.get('view_count'),'estado':'error'}
 for u in urls:
  try:
   req=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
   with urllib.request.urlopen(req,timeout=25) as r:raw=r.read()
   im=Image.open(io.BytesIO(raw));im.load()
   if im.width<250:continue
   dst.write_bytes(raw)
   ar=np.array(im.convert('RGB').resize((160,90)),dtype=float)/255
   lum=ar@np.array([.2126,.7152,.0722]);sat=(ar.max(2)-ar.min(2))/np.maximum(ar.max(2),.001)
   result.update(estado='ok',archivo=str(dst.relative_to(ROOT)),fuente_imagen=u,ancho=im.width,alto=im.height,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),luminancia_media=round(float(lum.mean()),4),fraccion_oscura=round(float((lum<.15).mean()),4),fraccion_clara=round(float((lum>.8).mean()),4),saturacion_media=round(float(sat.mean()),4))
   return result
  except Exception as ex: result['error']=str(ex)
 return result

def sheets(rows):
 out=ROOT/'paneles';out.mkdir(exist_ok=True)
 font=ImageFont.truetype(FONT,17);small=ImageFont.truetype(FONT,13)
 for start in range(0,len(rows),30):
  batch=rows[start:start+30];canvas=Image.new('RGB',(1800,1450),'#15171b');d=ImageDraw.Draw(canvas)
  for n,r in enumerate(batch):
   x=15+(n%5)*360;y=15+(n//5)*238
   if r['estado']=='ok':
    im=Image.open(ROOT/r['archivo']);im=ImageOps.contain(im,(345,194));canvas.paste(im,(x,y))
   d.text((x,y+196),f"{r['tipo']} {r['indice']:04d} · {r['id']}",font=font,fill='white')
   d.text((x,y+219),(r['titulo'] or '')[:49],font=small,fill='#bec3ce')
  fn=f'{start//30+1:03d}.jpg';canvas.save(out/fn,quality=91)
 rowsjs=json.dumps(rows,ensure_ascii=False).replace('</','<\\/')
 html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Archivo CANAL</title><style>body{background:#121417;color:white;font:16px system-ui;margin:28px}input,select{padding:10px;margin:6px}main{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:18px}article{background:#20242a;padding:12px;border-radius:8px}img{width:100%;aspect-ratio:16/9;object-fit:contain}h3{font-size:15px}a{color:#a7c7ff}small{color:#bcc3ce}</style><h1>CANAL · archivo de miniaturas</h1><p>Captura pública FECHA. Archivo de referencia y análisis. Las visitas no son CTR ni prueban causalidad.</p><input id="q" placeholder="Buscar título o ID"><select id="t"><option value="">Todos</option><option>videos</option><option>shorts</option></select><p id="count"></p><main></main><script>const rows=ROWS;function draw(){const q=document.querySelector('#q').value.toLowerCase(),t=document.querySelector('#t').value,sel=rows.filter(r=>(!t||r.tipo===t)&&((r.titulo||'')+' '+r.id).toLowerCase().includes(q));document.querySelector('#count').textContent=sel.length+' miniaturas';document.querySelector('main').replaceChildren(...sel.map(r=>{let a=document.createElement('article');let im=document.createElement('img');im.loading='lazy';im.src=r.archivo||'';let full=document.createElement('a');full.href=r.archivo||'';full.target='_blank';full.appendChild(im);a.appendChild(full);let h=document.createElement('h3');h.textContent=r.indice+' · '+r.titulo;a.appendChild(h);let l=document.createElement('a');l.href=r.url;l.textContent='Ver vídeo';a.appendChild(l);let p=document.createElement('p');p.textContent=r.ancho+'×'+r.alto+' · '+r.tipo+' · '+r.estado;a.appendChild(p);return a;}));}document.querySelector('#q').oninput=draw;document.querySelector('#t').onchange=draw;draw();</script>'''.replace('ROWS',rowsjs)
 html=html.replace('FECHA',date.today().isoformat()).replace('CANAL',args.nombre).replace('<option>shorts</option>','<option>shorts</option><option>streams</option>')
 (ROOT/'index.html').write_text(html)

if __name__=='__main__':
 work=[]
 for tab in TABS:
  f=ROOT/f'{tab}.json'
  if f.exists() and f.stat().st_size:
   entries=(json.loads(f.read_text()) or {}).get('entries',[])
   work.extend((i,tab,e) for i,e in enumerate(entries,1) if e and e.get('id'))
 rows=[]
 # Keep prior successful records rather than attributing a cached image to another URL.
 prior={}
 if (ROOT/'inventario.json').exists():
  prior={r['id']:r for r in json.loads((ROOT/'inventario.json').read_text()) if r.get('estado')=='ok'}
 work=[item for item in work if item[2]['id'] not in prior]
 rows.extend(prior.values())
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
  for r in pool.map(fetch,work):
   rows.append(r)
   if len(rows)%100==0:print(f'{len(rows)} archivadas',flush=True)
 rows.sort(key=lambda r:(TABS.index(r['tipo']),r['indice']))
 (ROOT/'inventario.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
 with (ROOT/'inventario.csv').open('w') as f:
  fields=list(dict.fromkeys(k for r in rows for k in r));w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 rows.sort(key=lambda r:(TABS.index(r['tipo']),r['indice']))
 sheets(rows)
 summary={'total':len(rows),'unicos':len(set(r['id'] for r in rows)),'ok':sum(r['estado']=='ok' for r in rows),'errores':[r['id'] for r in rows if r['estado']!='ok'],'por_tipo':{t:sum(r['tipo']==t for r in rows) for t in TABS},'paneles':(len(rows)+29)//30}
 (ROOT/'cobertura.json').write_text(json.dumps(summary,indent=2));print(summary,flush=True)
