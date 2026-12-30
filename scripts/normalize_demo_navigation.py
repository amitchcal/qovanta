#!/usr/bin/env python3
"""Add consistent Qovanta return links and root-safe local asset paths to every demo.
Does not edit stock-image bytes, fictional identity, internal interactions or theme definitions.
"""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
PUB=ROOT/'public'
SLUGS=('salon','real-estate','interiors','restaurants','consultants','fitness','home-services','financial-services','wellness')
CSS='''<style id="qv-crossnav-css">
.qv-crossnav{background:#142d30;color:#eef9f1;display:flex;align-items:center;justify-content:center;gap:13px 22px;flex-wrap:wrap;padding:12px 16px;font:600 14px/1.35 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;position:relative;z-index:10}
.qv-crossnav a{color:#eef9f1!important;text-decoration:none!important;border-bottom:1px solid #a7c8b8;padding:3px 0}
.qv-crossnav a:first-child{font-weight:800;color:#fff!important;border-bottom-color:#f1bd83}
.qv-crossnav a:hover{text-decoration:underline!important;color:#fff!important}
.qv-crossnav a:focus-visible{outline:3px solid #f1bd83;outline-offset:4px}
@media(max-width:560px){.qv-crossnav{justify-content:flex-start;gap:5px 15px;padding:10px 14px;font-size:13px}.qv-crossnav a{min-height:34px;display:inline-flex;align-items:center}}
</style>'''
for slug in SLUGS:
 p=PUB/'demos'/slug/'index.html'
 if not p.is_file():raise RuntimeError(f'Missing {slug} demo')
 source=p.read_text(encoding='utf-8')
 # Idempotent: replace previous injected navigation block, not original demo content.
 source=re.sub(r'<style id="qv-crossnav-css">[\s\S]*?</style>','',source,count=1)
 source=re.sub(r'<nav class="qv-crossnav" aria-label="Qovanta navigation">[\s\S]*?</nav>','',source,count=1)
 source=source.replace('../../portfolio/index.html','/portfolio/index.html').replace('../../index.html','/index.html').replace('../../services/index.html','/services/index.html')
 # Exact root-relative route for each existing local asset; bypass trailing slash ambiguity.
 for item in (p.parent/'assets').iterdir():
  if item.is_file():
   before=r'(?<![A-Za-z0-9_/-])assets/'+re.escape(item.name)+r'(?![A-Za-z0-9_.-])'
   source=re.sub(before,f'/demos/{slug}/assets/{item.name}',source)
 brochure='<a href="/downloads/qovanta-salon-brochure.pdf" target="_blank" rel="noopener noreferrer">Salon offer PDF</a>' if slug=='salon' else ''
 nav='<nav class="qv-crossnav" aria-label="Qovanta navigation"><a href="/index.html">Qovanta Home</a><a href="/services/index.html">Services</a><a href="/portfolio/index.html">All industry demos</a>'+brochure+'</nav>'
 if not re.search(r'</head\s*>',source,re.I) or not re.search(r'<body\b[^>]*>',source,re.I):raise RuntimeError('Missing document structure '+slug)
 source=re.sub(r'</head\s*>',lambda m:CSS+m.group(0),source,count=1,flags=re.I)
 source=re.sub(r'<body\b[^>]*>',lambda m:m.group(0)+nav,source,count=1,flags=re.I)
 p.write_text(source,encoding='utf-8')
 print('Normalized',slug)
