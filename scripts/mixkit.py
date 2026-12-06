"""Lista items de Mixkit: mixkit.py CATEGORIA [free-sound-effects|free-stock-music] -> id|titulo|url"""
import re,sys,html,urllib.request
cat=sys.argv[1]; kind=sys.argv[2] if len(sys.argv)>2 else 'free-sound-effects'
t=urllib.request.urlopen(urllib.request.Request(f'https://mixkit.co/{kind}/{cat}/',headers={'User-Agent':'Mozilla/5.0'})).read().decode()
ids=re.findall(r'data-audio-player-item-id-value="(\d+)"',t)
urls=re.findall(r'data-audio-player-preview-url-value="([^"]+)"',t)
titles=[html.unescape(x).strip() for x in re.findall(r'class="item-grid-card__title"[^>]*>\s*([^<]+)<',t)]
if not titles: titles=[html.unescape(x).strip() for x in re.findall(r'<h2[^>]*>\s*([^<]+?)\s*</h2>',t)]
for k,(i,u) in enumerate(zip(ids,urls)): print(i, titles[k] if k<len(titles) else '?', u, sep='|')
