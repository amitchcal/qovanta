#!/usr/bin/env python3
"""Assemble a Hostinger static release from code and two authorized user media archives.

The source checkout remains code-only and gated. Copies are made outside public/.
Use original supplied ZIPs privately, never commit ZIPs, MP4s or deploy artifacts.
"""
import argparse, hashlib, json, re, shutil, stat, subprocess, tempfile, zipfile
from pathlib import Path, PurePosixPath
from concurrent.futures import ThreadPoolExecutor
from qovanta_contacts import apply_contacts

SOURCE=Path(__file__).resolve().parents[1]
SLUGS={'Consulting':'consultants','Financial-advisor':'financial-services','Interior-decoration':'interiors','Medicine':'medicine','Restaurant':'restaurants','Salon':'salon','Gym':'fitness','Home-and-commercial-services':'home-services','Real-estate':'real-estate','Wellness-clinic':'wellness'}
LINKEDIN='https://linkedin.com/in/amitchcal'
COMMON={
'Private review • Planned domain: qovanta.online • Contact channels pending verification':'Independent digital services • Illustrative concepts • No online transactions',
'Private review • Planned domain: qovanta.online • Approved business contact details':'Independent digital services • Illustrative concepts • No online transactions',
'Privacy notice (draft)':'Privacy notice','Terms of use (draft)':'Terms of use',
'Verified email and WhatsApp will be connected before public launch.':'Contact Amit via the LinkedIn profile above. No online enquiry is submitted here.',
'Qovanta • planned domain qovanta.online (not connected)':'Qovanta • qovanta.online',
'Private preview • Concept demonstrations only':'Portfolio concepts • Independent digital services',
}
CONTACT={
'No message is transmitted in this private preview.':'No message is transmitted by this site.',
'This review version prepares an enquiry draft only; verified contact channels will be connected before public launch.':'Prepare a local enquiry draft and copy it into a message to Amit on LinkedIn. This website does not send messages.',
'For now, use this draft to describe your requirement and share it through a contact channel you already have permission to use.':'Use this page to prepare a draft, then contact Amit directly through his LinkedIn profile.',
'<strong>Contact details pending.</strong> No permanent business email, WhatsApp number or address has been configured. The planned domain is qovanta.online; this is not a public live website.':'<strong>Contact route:</strong> LinkedIn is the available external contact route. No business email, WhatsApp or postal address is listed on this site.',
'Preview only. Nothing is sent, no booking is made, and fields are not saved on a server or in browser storage.':'Draft only. Nothing is sent, no booking is made, and fields are not saved on a server or in browser storage.',
'No information can be submitted through this preview.':'No information can be submitted through this site.',
}
PRIVACY={
'Privacy notice — review draft.':'Privacy notice.',
'This describes the current non-transmitting static demo. Before a public launch with a live contact channel, the notice must be reviewed and updated to reflect actual data handling.':'This notice describes the public, non-transactional portfolio and its local enquiry-draft feature.',
'Private review version. Do not enter sensitive or confidential information into any demo.':'Do not enter sensitive or confidential information into any demo.',
'The planned domain is qovanta.online. No verified public contact address or permanent business contact channel is configured in this preview.':'The website is qovanta.online. Contact Amit through the LinkedIn profile linked on the contact page.',
'Permanent contact details are pending. Review this document alongside the actual site and service arrangements before its public launch.':'Use the LinkedIn link on the contact page for questions about this site or your information. If you send a message there, LinkedIn and the recipient will process it independently of this website.',
'Read the draft terms of use':'Read the terms of use',
'The planned domain is qovanta.online. Public business contact:':'The website is qovanta.online. Public business contact:',
'Before any public contact channel is enabled':'Before any website submission feature is enabled',
}
TERMS={
'Website terms — review draft.':'Website terms of use.',
'This is a working notice for the current static review version. Final contract terms and any legal disclosure requirements should be confirmed before public launch.':'These terms describe this informational portfolio. Specific service agreements and applicable legal disclosures require separate confirmation.',
'This private preview is provided for review and discussion.':'This informational portfolio is provided for review and discussion.',
'The planned public domain is qovanta.online; the review site is not the production website.':'The website is qovanta.online.',
'licensed for website preview use':'licensed for website use',
'Verified public contact information is pending. No offer, contract or purchase is accepted through this demonstration site. The final production site and any specific commercial agreement must be reviewed before launch.':'Contact Amit via the LinkedIn link on the contact page. No offer, contract or purchase is accepted through this site. Any service requires a separate written agreement.',
'Read the draft privacy notice':'Read the privacy notice',
}
SOFTWARE={
'Video playback requires approved hosting.':'Watch the short owner overview or detailed recorded UI walkthrough below. The original sample recordings are credited to AccelSMB from Vividha Enterprise.',
'This code-only preview does not include the recordings. The approved media host will enable playback.':'Recorded UI concept using fictional sample data. Actual functionality requires a separate implementation agreement.',
'this public concept preview':'this portfolio',
}
def replace(s, replacements):
 for a,b in replacements.items():s=s.replace(a,b)
 return s
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
def streams(p):
 return subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:v','-map','0:a','-c','copy','-f','streamhash','-hash','sha256','-'])
def main():
 arg=argparse.ArgumentParser();arg.add_argument('--media-archive',action='append',required=True,type=Path);arg.add_argument('--output',required=True,type=Path);arg.add_argument('--metadata',required=True,type=Path);a=arg.parse_args()
 out=a.output.resolve();assert not out.exists(),f'Output must be a new directory: {out}'
 shutil.copytree(SOURCE/'public',out)
 for p in out.rglob('*.html'):
  if 'demos' in p.relative_to(out).parts:continue
  s=replace(p.read_text(),COMMON)
  if p.name=='index.html' and p.parent==out:s=s.replace('Actual working demo · fictional identity, stock photos','Interactive website concept · fictional identity, stock photos')
  if p.parent.name=='contact':s=replace(s,CONTACT)
  if p.parent.name=='privacy':s=replace(s,PRIVACY)
  if p.parent.name=='terms':s=replace(s,TERMS)
  if p.parent.name=='software':s=replace(s,SOFTWARE)
  if p.name!='404.html':s=s.replace('<meta name="robots" content="noindex,nofollow">','<meta name="robots" content="index,follow">')
  if p.parent.name=='terms':s=s.replace('Any live data-handling arrangements must be agreed','Photo credits: <a href="/asset-credits.json">stock photography sources</a>. Recorded UI concepts are credited to AccelSMB from Vividha Enterprise. Any live data-handling arrangements must be agreed')
  p.write_text(s)
 credits=[]
 for name in ['NEW_DEMO_ASSET_CREDITS.json','PORTFOLIO_ASSET_CREDITS.json']:
  for x in json.loads((SOURCE/'docs'/name).read_text()):credits.append({'photographer':x['photographer'],'source':x.get('source',x.get('photo')),'license':x['license']})
 salon=json.loads((SOURCE/'docs/SALON_ASSET_CREDITS.json').read_text())
 for x in salon['photos']:credits.append({'photographer':x['credit'],'source':x['page'],'license':salon['license']})
 (out/'asset-credits.json').write_text(json.dumps(credits,indent=2)+'\n')
 (out/'robots.txt').write_text('User-agent: *\nAllow: /\nDisallow: /demos/\n')
 manifest_path=out/'assets/software-media.js';m=json.loads(manifest_path.read_text().split(' = ',1)[1].strip().rstrip(';'))
 assert len(m)==10
 media=out/'media/software';media.mkdir(parents=True)
 with tempfile.TemporaryDirectory() as tmp:
  tmp=Path(tmp);jobs=[];seen=set()
  for zpath in a.media_archive:
   with zipfile.ZipFile(zpath) as z:
    for f in z.infolist():
     n=PurePosixPath(f.filename);mode=stat.S_IFMT(f.external_attr>>16)
     if f.is_dir():continue
     assert n.suffix.lower()=='.mp4' and not n.is_absolute() and '..' not in n.parts and mode in (0,stat.S_IFREG) and f.file_size<30_000_000,f.filename
     key=SLUGS[n.parent.name];kind='owner' if '-owner-' in n.name else 'detailed' if '-detailed-' in n.name else None
     assert kind and (key,kind) not in seen;seen.add((key,kind))
     src=tmp/n.name
     with z.open(f) as i,src.open('xb') as o:shutil.copyfileobj(i,o)
     jobs.append((key,kind,src))
  assert len(jobs)==20
  def make(job):
   key,kind,src=job;dst=media/f'{key}-{kind}.mp4'
   # Remux without altering audio or video. Strip original metadata and use early MP4 index for streaming.
   subprocess.run(['ffmpeg','-v','error','-i',str(src),'-map','0:v:0','-map','0:a:0','-map_metadata','-1','-map_chapters','-1','-c','copy','-movflags','+faststart','-y',str(dst)],check=True)
   assert streams(src)==streams(dst),dst
   payload=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(dst)]));sec=float(payload['format']['duration'])
   assert abs(sec-m[key][kind]['seconds'])<.1
   return dict(slug=key,kind=kind,seconds=sec,bytes=dst.stat().st_size,sha256=digest(dst),source_archive_name=src.name)
  with ThreadPoolExecutor(max_workers=3) as pool:metadata=list(pool.map(make,jobs))
 for k,pair in m.items():
  pair.pop('reviewOnly',None)
  for kind,item in pair.items():
   u=f'/media/software/{k}-{kind}.mp4';p=f'/assets/software-thumbnails/{k}-{kind}.webp'
   assert (out/u.lstrip('/')).exists() and (out/p.lstrip('/')).exists()
   item.update(approved=True,url=u,poster=p)
 manifest_path.write_text('// Customer-facing illustrative UI concept recordings; same-origin static media.\nwindow.QOVANTA_SOFTWARE_MEDIA = '+json.dumps(m,indent=2)+';\n')
 apply_contacts(out)
 a.metadata.write_text(json.dumps(metadata,indent=2))
 print('Built 20 same-origin, lossless remux playback assets and 10 qualified brochures. No private source archive was copied.')
if __name__=='__main__':main()
