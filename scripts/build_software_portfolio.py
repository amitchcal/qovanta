"""Render the Qovanta media portfolio with explicit release gating."""
from pathlib import Path
from html import escape
import json,re
root=Path(__file__).resolve().parents[1];p=root/'public'
info=[
('salon','Salon & beauty','Appointment requests, service selection, daily calendar and customer follow-up.',241.3,834.71),
('interiors','Interior design','Project briefs, material choices, quote tracking and approvals.',227.5,722),
('restaurants','Restaurants & food chains','Menu, reservation and order workflows, and operating reports.',228.6,1134.2),
('consultants','Consultants & professional services','Client intake, engagement status, document requests and scheduling.',235.3,706.53),
('financial-services','Financial services technology','Administrative onboarding, documentation and business workflow. No regulated advice.',235.1,783.7),
('medicine','Medicine shops & pharmacy operations','Retail inventory, customer-service and administrative operations. Not medication guidance.',226.5,847.5),
('real-estate','Real estate','Property enquiry intake, lead status, viewing requests and follow-up reminders.',None,None),
('fitness','Fitness','Membership information, class enquiries and attendance records.',None,None),
('home-services','Home & commercial services','Service requests, job allocation, quotations and progress tracking.',None,None),
('wellness','Clinics & wellness','Appointment intake and administrative scheduling. No diagnosis or treatment.',None,None),
]
def timestamp(sec):
 t=round(sec);return f'{t//60}:{t%60:02d}'
f=p/'software/index.html';src=f.read_text()
if 'id="software-player"' in src: raise SystemExit('Software portfolio already rendered; edit the existing page and media manifest directly.')
start=src.index('<section class="section light">');end=src.index('<section class="section"><div class="container">',start)
new='''<section class="section light" id="software-demos"><div class="container"><div class="section-head"><div><span class="eyebrow">Industry software portfolio</span><h2>Explore the workflow demonstrations.</h2></div><p>Six industry pairs have been supplied. Choose a short owner overview or a detailed walkthrough where the recording is approved and hosted. Four other sectors are listed as upcoming.</p></div><div class="software-grid">'''
manifest={}
for key,title,scope,owner,long in info:
 image=f'<img src="/demos/{key}/assets/hero.webp" alt="" loading="lazy">' if key!='medicine' else ''
 new+=f'<article class="software-card" id="{key}" data-software-card="{key}"><div class="software-card-head">{image}<h3>{escape(title)}</h3></div><div class="software-card-body">'
 if owner:
  new+='<span class="software-state" data-media-status data-state="pending">Recordings supplied · not released</span>'
 else:new+='<span class="software-state" data-media-status data-state="pending">Videos not yet supplied</span>'
 new+=f'<p>{escape(scope)}</p>'
 if owner:
  manifest[key]={"owner":{"seconds":owner,"approved":False,"url":None,"poster":None},"detailed":{"seconds":long,"approved":False,"url":None,"poster":None}}
  new+='<div class="software-options">'
  for kind,label,duration in [('owner','Owner overview',owner),('detailed','Detailed walkthrough',long)]:
   new+=f'<button type="button" class="software-option" data-media-kind="{kind}" disabled><span data-media-action>{label}</span><span>{timestamp(duration)}</span></button>'
  new+='</div><p class="software-note" data-media-note>Supplied recordings are pending content review and approved hosting. Playback is unavailable in this build.</p>'
 else:new+='<p class="software-note" data-media-note>Video pair to be added after the recordings are supplied and approved.</p>'
 if key!='medicine':new+=f'<a class="inline-link" href="/demos/{key}/index.html">View sample website</a>'
 else:new+='<p class="software-note">Software only. No pharmacy website sample yet.</p>'
 new+='</div></article>'
new+='</div></div></section>'
src=src[:start]+new+src[end:]
dialog='''<dialog class="software-player" id="software-player" aria-labelledby="software-player-title"><div class="software-player-head"><h2 id="software-player-title" data-player-title>Software recording</h2><button class="button secondary small" type="button" data-player-close>Close</button></div><video controls playsinline preload="none" controlslist="nodownload" aria-label="Software demonstration recording"></video><p data-player-note class="software-player-note">Recorded demonstration only.</p></dialog>'''
src=src.replace('</head>','<link rel="stylesheet" href="/assets/software-portfolio.css"><script src="/assets/software-media.js" defer></script><script src="/assets/software-portfolio.js" defer></script></head>',1)
src=src.replace('</body>',dialog+'</body>',1);f.write_text(src)
(p/'assets/software-media.js').write_text('// Approved media configuration; public code-only builds intentionally contain no recording URLs.\nwindow.QOVANTA_SOFTWARE_MEDIA = '+json.dumps(manifest,indent=2)+';\n')
for d in (p/'demos').iterdir():
 f=d/'index.html';slug=d.name
 if not f.exists():continue
 s=f.read_text();idx=s.index('</nav>',s.index('<nav class="qv-crossnav"'))
 s=s[:idx]+f'<a href="/software/index.html#{slug}">Software demo</a>'+s[idx:]
 f.write_text(s)
