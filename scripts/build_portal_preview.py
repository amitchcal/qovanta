#!/usr/bin/env python3
"""Produce a separate Hostinger preview bundle; never modify public/ or deploy."""
from pathlib import Path
import argparse,shutil,re,os
ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('output',type=Path,help='New empty output directory outside repository')
args=parser.parse_args();out=args.output.resolve()
if out==ROOT or ROOT in out.parents or out.exists():
 raise SystemExit('Choose a new non-existing path outside this repository.')
out.mkdir(mode=0o700,parents=True)
web=out/'public_html';priv=out/'qovanta-private'
# Public source remains exactly unchanged; build output is separate.
shutil.copytree(ROOT/'public',web,ignore=shutil.ignore_patterns('__pycache__','*.php','*.phps'))
shutil.copytree(ROOT/'portal/web',web/'portal')
# This isolated preview must never send the production enquiry email. The
# existing frontend's fallback remains usable and receives a clear JSON failure.
(web/'contact/send.php').write_text("<?php\nhttp_response_code(503); header('Content-Type: application/json; charset=UTF-8'); header('Cache-Control: no-store'); echo json_encode(['ok'=>false,'message'=>'Email sending is disabled in this portal preview. Use the local draft instead.']);\n",encoding='utf-8')
shutil.copytree(ROOT/'portal/private',priv,ignore=shutil.ignore_patterns('config.php','storage','.gitignore','__pycache__'))
os.chmod(priv,0o700)
for f in web.rglob('*.html'):
 text=f.read_text(encoding='utf-8')
 if 'class="header-nav"' not in text:continue
 # Add both destinations to existing public site nav in this preview artifact only.
 links='<a class="portal-login-link" href="/portal/index.php?route=login&amp;role=client">Client Login</a><a class="portal-login-link" href="/portal/index.php?route=login&amp;role=admin">Admin Login</a>'
 text,count=re.subn(r'(<nav class="header-nav"[^>]*>.*?)(</nav>)',lambda m:m.group(1)+links+m.group(2),text,count=1,flags=re.S)
 assert count==1,f
 f.write_text(text,encoding='utf-8')
css=web/'assets/site.css'
css.write_text(css.read_text(encoding='utf-8')+'\n.header-nav .portal-login-link{white-space:nowrap;font-weight:700;color:var(--accent,#245d50)}\n@media(min-width:900px){.header-inner{flex-wrap:wrap}.header-nav{flex-wrap:wrap;justify-content:flex-end;gap:10px 15px}}\n',encoding='utf-8')
# A separate preview package must not contain runtime credentials or storage.
assert not (priv/'config.php').exists() and not (priv/'storage').exists()
assert not any(p.name=='config.php' for p in web.rglob('*'))
assert (web/'portal/index.php').exists()
print('Preview bundle generated:',out)
print('Upload public_html contents to a dedicated HTTPS staging document root only; place qovanta-private outside it.')
