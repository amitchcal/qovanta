#!/usr/bin/env python3
"""Serve the actual static output over loopback and verify every industry tile's
real response, route, distinct page title, and Qovanta cross-navigation.
This is an HTTP/HTML test, not a browser viewport screenshot test.
"""
from pathlib import Path
from html.parser import HTMLParser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from urllib.parse import urljoin,urlparse
from urllib.request import build_opener,ProxyHandler
import re,json
ROOT=Path(__file__).resolve().parents[1]
PUB=ROOT/'public'
EXPECTED={
 'salon':'Aurelle House — Fictional luxury salon concept',
 'real-estate':'Verdant Homes | Qovanta concept',
 'interiors':'Materra | Qovanta concept',
 'restaurants':'Tava & Tale | Qovanta concept',
 'consultants':'Northline Advisory | Qovanta concept',
 'fitness':'IRON / PULSE | Qovanta design concept',
 'home-services':'Fieldcraft | Qovanta design concept',
 'financial-services':'Morrow Finance | Qovanta design concept',
 'wellness':'Stillwater Wellness | Qovanta design concept',
}
CHANNELS={'Qovanta Home':'/index.html','Services':'/services/index.html','All industry demos':'/portfolio/index.html'}
class Scan(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=True);self.title='';self.in_title=False;self.tiles=[];self.crossnav=False;self.crosslinks=[];self.in_crosslink=False;self.crosslabel='';self.crosshref='';self.sources=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='title':self.in_title=True
  if tag=='a' and a.get('data-industry-demo'):self.tiles.append((a['data-industry-demo'],a.get('href',''),a.get('target','')))
  if tag=='nav' and a.get('aria-label')=='Qovanta navigation':self.crossnav=True
  if self.crossnav and tag=='a':self.in_crosslink=True;self.crosslabel='';self.crosshref=a.get('href','')
  if tag=='img' and a.get('src'):self.sources.append(a['src'])
 def handle_endtag(self,tag):
  if tag=='title':self.in_title=False
  if tag=='a' and self.in_crosslink:self.crosslinks.append((self.crosslabel.strip(),self.crosshref));self.in_crosslink=False
  if tag=='nav' and self.crossnav:self.crossnav=False
 def handle_data(self,data):
  if self.in_title:self.title+=data
  if self.in_crosslink:self.crosslabel+=data
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(PUB)))
thread=Thread(target=server.serve_forever,daemon=True);thread.start()
base=f'http://127.0.0.1:{server.server_port}'
opener=build_opener(ProxyHandler({}))
def get(path):
 url=urljoin(base+'/',path)
 with opener.open(url,timeout=6) as r:
  assert r.status==200,(url,r.status)
  return r.geturl(),r.read(),r.headers.get('Content-type','')
def html(path):
 final,data,typ=get(path)
 assert 'text/html' in typ,(path,typ)
 s=data.decode('utf-8')
 scan=Scan();scan.feed(s)
 assert scan.title,path
 return final,s,scan
try:
 # Explicit index routes and directory aliases demonstrate route independence.
 entries=['/','/index.html','/services/index.html','/services/','/portfolio/index.html','/portfolio/']
 counts=0
 for entry in entries:
  source_url,src,scan=html(entry)
  assert len(scan.tiles)==9,(entry,len(scan.tiles))
  assert set(k for k,_,_ in scan.tiles)==set(EXPECTED)
  print(entry,'→ 9 independent same-tab tile URLs')
  for slug,href,target in scan.tiles:
   expected_path='/demos/'+slug+'/index.html'
   assert href==expected_path,(entry,slug,href)
   assert target in ('','_self'),(entry,slug,target)
   # Resolve URL precisely as a browser would, then validate actual response and title.
   actual=urljoin(source_url,href)
   final,content,received=html(actual)
   assert urlparse(final).path==expected_path,(entry,slug,'redirect',final)
   assert received.title==EXPECTED[slug],(entry,slug,received.title)
   assert not re.search(r'<meta[^>]+http-equiv=["\']?refresh',content,re.I),slug
   assert set(CHANNELS.items()).issubset(set(received.crosslinks)),(slug,received.crosslinks)
   counts+=1
 # All nine actual demo pages and their image assets/check return destinations.
 for slug,title in EXPECTED.items():
  path='/demos/'+slug+'/index.html'
  _,content,scan=html(path)
  for label,href in CHANNELS.items():
   return_url,_,target=html(urljoin(base+path,href))
   assert urlparse(return_url).path==href
   assert 'Qovanta' in target.title
  hero='/demos/'+slug+'/assets/hero.webp'
  _,photo,mime=get(hero)
  assert 'image/' in mime and len(photo)>1000,(slug,mime,len(photo))
  assert title in content and '<nav class="qv-crossnav"' in content
  print('PASS',slug,'→',title,'plus three working Qovanta return routes and hero image')
 # Campaign entry always lands on the latest salon, with all three themes and brochure.
 _,salon,scan=html('/demos/salon/index.html')
 assert all('data-theme-choice="'+t+'"' in salon for t in ('ivory','rose','mauve'))
 assert ('Salon offer PDF','/downloads/qovanta-salon-brochure.pdf') in scan.crosslinks
 _,pdf,mime=get('/downloads/qovanta-salon-brochure.pdf');assert pdf.startswith(b'%PDF')
 # Verify all six exact approved salon assets from the retained manifest.
 m=json.loads((ROOT/'docs/SALON_ASSET_CREDITS.json').read_text())
 for asset in m['photos']:
  href='/demos/salon/'+asset['localPath']
  _,data,mime=get(href)
  assert len(data)==asset['sizeBytes'] and href in salon
 print(f'PASS: {counts} tile navigations, 9 unique actual demo titles, 27 return routes, 9 hero images, salon’s 3 themes, 6 photo files and brochure.')
finally:
 server.shutdown();server.server_close()
