#!/usr/bin/env python3
"""Check local routes, anchors, image alt text, and inline/external JS syntax.
Optional Node is used only for JavaScript syntax checks, not for site generation.
"""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import subprocess,shutil
ROOT=Path(__file__).resolve().parents[1]
PUB=ROOT/"public"
class Scan(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=True);self.ids=[];self.refs=[];self.missing_alt=[];self.scripts=[];self.in_script=False;self.current=""
 def handle_starttag(self,tag,attrs):
  a=dict(attrs);i=a.get("id")
  if i:self.ids.append(i)
  if tag=="img" and "alt" not in a:self.missing_alt.append(a.get("src","?"))
  if tag=="a" and a.get("href"):self.refs.append(("a",a["href"]))
  for attr in ("src",):
   if tag in ("img","script") and a.get(attr):self.refs.append((tag,a[attr]))
  if tag=="link" and a.get("href"):self.refs.append(("link",a["href"]))
  if tag=="script" and not a.get("src"):self.in_script=True;self.current=""
 def handle_endtag(self,tag):
  if tag=="script" and self.in_script:self.scripts.append(self.current);self.in_script=False
 def handle_data(self,data):
  if self.in_script:self.current+=data
pages={p.resolve():p for p in PUB.rglob("*.html")}
scans={}
errors=[];refs_count=0;js_count=0
for p in pages.values():
 s=Scan();s.feed(p.read_text(encoding="utf-8"));scans[p.resolve()]=s
 duplicate=sorted({x for x in s.ids if s.ids.count(x)>1})
 if duplicate:errors.append(f"{p.relative_to(PUB)} duplicate IDs {duplicate}")
 if s.missing_alt:errors.append(f"{p.relative_to(PUB)} missing alt on {s.missing_alt}")
 for script in s.scripts:
  if script.strip() and shutil.which("node"):
   q=subprocess.run(["node","--check","-"],input=script,text=True,capture_output=True)
   js_count+=1
   if q.returncode:errors.append(f"{p.relative_to(PUB)} JS syntax: {q.stderr}")
for p,s in scans.items():
 for tag,url in s.refs:
  u=urlsplit(url)
  if u.scheme or u.netloc:continue
  refs_count+=1
  if not u.path:target=p
  elif u.path.startswith("/"):target=(PUB/unquote(u.path).lstrip("/")).resolve()
  else:target=(p.parent/unquote(u.path)).resolve()
  if target.is_dir():target=target/"index.html"
  if not target.exists():errors.append(f"{p.relative_to(PUB)} broken {tag}: {url}");continue
  if u.fragment and target.resolve() in scans and unquote(u.fragment) not in scans[target.resolve()].ids:
   errors.append(f"{p.relative_to(PUB)} missing target anchor: {url}")
for p in PUB.rglob("*.js"):
 if shutil.which("node"):
  q=subprocess.run(["node","--check",str(p)],capture_output=True,text=True);js_count+=1
  if q.returncode:errors.append(f"{p.relative_to(PUB)} JS: {q.stderr}")
required=["index.html","services/index.html","portfolio/index.html","about/index.html","contact/index.html","privacy/index.html","terms/index.html","demos/salon/index.html","demos/real-estate/index.html","demos/interiors/index.html","demos/restaurants/index.html","demos/consultants/index.html","demos/fitness/index.html","demos/home-services/index.html","demos/financial-services/index.html","demos/wellness/index.html","downloads/qovanta-salon-brochure.pdf","assets/logo-mark.svg","assets/favicon.svg"]
for f in required:
 if not (PUB/f).is_file():errors.append("missing required "+f)
contact=(PUB/"contact/index.html").read_text()
assert 'id="prepare-draft"' in contact and 'Draft' in (PUB/"assets/site.js").read_text()
assert "noindex,nofollow" in contact and "Disallow: /" in (PUB/"robots.txt").read_text()
assert 'name="business"' not in contact and 'name="details"' not in contact
assert 'method="post"' not in contact.lower()
print(f"Checked {len(pages)} HTML pages, {refs_count} local references, {js_count} JavaScript syntax units.")
if errors:
 for error in errors:print("FAIL",error)
 raise SystemExit(1)
print("PASS: required pages, all local assets/links/anchors, alt text, JS syntax and contact draft guards.")
