#!/usr/bin/env python3
"""Run HTTP source/path and media-container checks against a generated static release."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
from urllib.request import urlopen,Request
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
import argparse,re,json,threading,subprocess
class Scan(HTMLParser):
 def __init__(self):super().__init__();self.refs=[];self.ids=[]
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if a.get('id'):self.ids.append(a['id'])
  if t in ('a','link') and a.get('href'):self.refs.append(a['href'])
  if t in ('script','img') and a.get('src'):self.refs.append(a['src'])
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
def main():
 a=argparse.ArgumentParser();a.add_argument('output',type=Path);x=a.parse_args()
 root=x.output.resolve();srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=root));t=threading.Thread(target=srv.serve_forever,daemon=True);t.start()
 base=f'http://127.0.0.1:{srv.server_port}'
 try:
  refs=set();pages={}
  for p in root.rglob('*.html'):
   path='/'+p.relative_to(root).as_posix();s=Scan();s.feed(p.read_text());pages[path]=s;assert len(set(s.ids))==len(s.ids),path
   refs.add(path)
   for h in s.refs:
    u=urlsplit(urljoin(base+path,h))
    if u.netloc!=urlsplit(base).netloc:continue
    ref=u.path
    if not ref:ref=path
    refs.add(ref)
  m=json.loads((root/'assets/software-media.js').read_text().split(' = ',1)[1].strip().rstrip(';'));assert len(m)==10
  videos=[]
  for k,pair in m.items():
   assert not pair.get('reviewOnly')
   for kind,item in pair.items():
    assert item['approved'] and item['url']==f'/media/software/{k}-{kind}.mp4'
    refs.add(item['url']);refs.add(item['poster']);videos.append(item['url'])
  assert len(videos)==20
  for route in sorted(refs):
   with urlopen(Request(base+route,method='HEAD'),timeout=10) as res:assert res.status==200,route
  for route in videos:
   p=root/route.lstrip('/');meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(p)]))
   assert any(x['codec_name']=='h264' for x in meta['streams']) and any(x['codec_name']=='aac' for x in meta['streams'])
   with urlopen(Request(base+route,method='HEAD'),timeout=10) as res:
    assert res.headers.get_content_type()=='video/mp4' and int(res.headers['Content-Length'])==p.stat().st_size
   with urlopen(base+route,timeout=10) as res:
    head=res.read();assert len(head)==p.stat().st_size and b'ftyp' in head[:20] and b'moov' in head and b'mdat' in head and head.index(b'moov')<head.index(b'mdat'),route
  brochures=list((root/'downloads/software-brochures').glob('*.pdf'));assert len(brochures)==10
  body=(root/'software/index.html').read_text();assert body.count('data-media-kind=')==20 and body.count('View proposed features brochure (PDF)')==10
  assert 'Private review • Planned domain' not in (root/'index.html').read_text()
  assert not list(root.rglob('*.zip')) and not list(root.rglob('.git')) and len(list(root.rglob('*.mp4')))==20
  assert all('noindex' in p.read_text().lower() for p in (root/'demos').rglob('index.html'))
  print(f'PASS: {len(pages)} HTML pages, {len(refs)} distinct HTTP paths, 20 fast-start H264/AAC video files and posters, 10 feature brochures, gated demo indexing, no original archives. Hostinger HTTPS/range playback still requires post-upload testing.')
 finally:srv.shutdown()
if __name__=='__main__':main()
