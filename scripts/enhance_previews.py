"""Apply shared preview controls to the existing, approved fictional websites."""
from pathlib import Path
import re
p=Path(__file__).resolve().parents[1]/'public'
palettes={
'salon':[('ivory','Ivory & Gold','#f7ebd5','#7f5d40',''),('rose','Soft Rose','#f8d4e2','#9b4662',''),('mauve','Light Mauve','#e3d4f6','#75578b','')],
'interiors':[('sand','Natural Sand','#e9dfcb','#a15235','Natural sand'),('terracotta','Terracotta','#efc4a7','#8b452c','Terracotta warmth'),('sage','Muted Sage','#d5dfc9','#41634c','Muted sage')],
'real-estate':[('forest','Forest Green','#e6eee3','#366c55',''),('navy','Urban Navy','#dfe9fa','#305b9a',''),('bronze','Warm Bronze','#f0d8bc','#8b5430','')]}
styles={
'interiors':[
('sand','#2f2b26','#f6f2ea','#fbf8f2','#e7e1d7','#a15235','#6d6257','#d9d0c3'),
('terracotta','#492b22','#f8ede5','#fff7ef','#efc4a7','#8b452c','#6f5146','#dcb59e'),
('sage','#243b2a','#f0f5ed','#fbfdf7','#d5dfc9','#41634c','#4e6451','#b9cbb6')],
'real-estate':[
('forest','#162f29','#f7f8f3','#ffffff','#e6eee3','#366c55','#52655c','#d5ded3'),
('navy','#172d51','#f1f5fc','#ffffff','#dce7f9','#305b9a','#485d7b','#bacce3'),
('bronze','#442d1c','#faf4e9','#fffcf5','#f0d8bc','#8b5430','#73533c','#d8b99a')]}
icons={'desktop':'<rect x="2" y="3" width="20" height="14" rx="1"/><path d="M8 21h8m-4-4v4"/>','mobile':'<rect x="6" y="2" width="12" height="20" rx="2"/><path d="M10 18h4"/>'}
for d in sorted((p/'demos').iterdir()):
 f=d/'index.html';slug=d.name
 if not f.is_file():continue
 s=f.read_text()
 if 'class="qv-preview"' in s:continue
 if slug=='salon':
  s=re.sub(r'<div class="owner-controls" id="preview-settings">.*?</div></div></div>','',s,flags=re.S)
  # Keep configurable theme initialization and choice handlers.
 if slug=='interiors':
  s=s.replace('Four sample swatches help begin a conversation about texture and tone.','Choose a material preference for your design brief. The first three also match the full-site palettes above.')
 if slug in styles:
  css='\n'.join(f'html[data-qv-palette="{row[0]}"]{{'+''.join(f'--{k}:{v};' for k,v in zip(('ink','bg','card','quiet','accent','muted','line'),row[1:]))+'}' for row in styles[slug])
  s=s.replace('</head>',f'<style id="qv-palette-variables">{css}</style></head>',1)
 if slug=='salon':
  # Existing salon theme API and variables already implement the three colors.
  pass
 opts=''
 if slug in palettes:
  for i,(id,name,a,b,mood) in enumerate(palettes[slug]):
   old=f' data-theme-choice="{id}"' if slug=='salon' else ''
   opts+=f'<button type="button" class="qv-swatch" data-qv-palette-choice="{id}"{old} data-brief-mood="{mood}" aria-label="{name} color palette" aria-pressed="{str(i==0).lower()}" style="--chip-a:{a};--chip-b:{b}"><span class="qv-circle" aria-hidden="true"></span>{name}</button>'
  opts='<div class="qv-palette" role="group" aria-label="Choose a design mood">'+opts+'</div>'
 toolbar='<section class="qv-preview" aria-label="Interactive design preview"><div class="qv-preview-inner"><div><span class="qv-preview-title">Design preview</span><span class="qv-preview-caption">'+('Choose a color mood and screen size' if opts else 'See how this design adapts to different screens')+'</span></div>'+opts+'<div class="qv-device" role="group" aria-label="Screen preview"><button type="button" class="qv-control" data-qv-desktop aria-pressed="true"><svg viewBox="0 0 24 24" aria-hidden="true">'+icons['desktop']+'</svg>Website</button><button type="button" class="qv-control" data-qv-mobile aria-pressed="false" aria-haspopup="dialog"><svg viewBox="0 0 24 24" aria-hidden="true">'+icons['mobile']+'</svg>Mobile</button></div></div></section>'
 dialog='<dialog class="qv-phone-dialog" aria-label="Mobile website preview"><div class="qv-phone-header"><div><strong>Mobile view</strong><small>Responsive website at phone width · interactive</small></div><button class="qv-control" type="button" data-qv-close>Back to website</button></div><div class="qv-phone-shell"><iframe class="qv-phone-frame" title="Interactive mobile website preview" referrerpolicy="same-origin"></iframe></div></dialog>'
 s=s.replace('</head>','<link rel="stylesheet" href="/assets/demo-preview.css"></head>',1)
 # Qovanta bar immediately precedes brand header or concept strip.
 pos=s.index('</nav>',s.index('<nav class="qv-crossnav"'))+len('</nav>')
 s=s[:pos]+toolbar+s[pos:]
 s=s.replace('</body>',dialog+'<script src="/assets/demo-preview.js" defer></script></body>',1)
 f.write_text(s)
