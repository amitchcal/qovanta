"""Apply owner-approved public business contacts without activating WhatsApp or server submission."""
from pathlib import Path
import re
EMAIL='hello@qovanta.online'
PHONE1='+91 93303 52283'
PHONE2='+91 90739 47919'
ADDRESS='Vividha Enterprise Pvt Ltd, 390 S N Roy Road, Kolkata 700038'
ADDRESS_HTML='<p class="business-correspondence"><strong>Business correspondence address:</strong> '+ADDRESS+'</p>'
CHANNELS='<a href="mailto:hello@qovanta.online">hello@qovanta.online</a> · <a href="tel:+919330352283">+91 93303 52283</a> · <a href="tel:+919073947919">+91 90739 47919</a>'
FOOTER='<p class="business-contact-links">'+CHANNELS+'</p>'
CARD='<div id="approved-contact-channels"><p><strong>Email:</strong> <a href="mailto:hello@qovanta.online">hello@qovanta.online</a></p><p><strong>Call:</strong> <a href="tel:+919330352283">+91 93303 52283</a><br><a href="tel:+919073947919">+91 90739 47919</a></p><p>Contact Amit directly. This site does not send messages or accept bookings automatically.</p></div>'
def apply_contacts(root):
 root=Path(root)
 for p in root.rglob('*.html'):
  if 'demos' in p.relative_to(root).parts:continue
  s=p.read_text()
  s=s.replace('Contact channels pending verification','Approved business contact details')
  for old in ['<p>Verified email and WhatsApp will be connected before public launch.</p>','<p>Contact Amit via the LinkedIn profile above. No online enquiry is submitted here.</p>']:
   s=s.replace(old,FOOTER)
  if p.parent.name=='contact':
   s=s.replace('Describe your business and what you want to improve. This review version prepares an enquiry draft only; verified contact channels will be connected before public launch.','Describe your business and what you want to improve. Contact Amit by email, phone or LinkedIn; the optional enquiry draft stays in your browser.')
   s=s.replace('Describe your business and what you want to improve. Prepare a local enquiry draft and copy it into a message to Amit on LinkedIn. This website does not send messages.','Describe your business and what you want to improve. Contact Amit by email, phone or LinkedIn; the optional enquiry draft stays in your browser.')
   s=s.replace('For now, use this draft to describe your requirement and share it through a contact channel you already have permission to use.','Reach Amit directly using these approved contact details; you may prepare a draft first.')
   s=s.replace('Use this page to prepare a draft, then contact Amit directly through his LinkedIn profile.','Reach Amit directly using these approved contact details; you may prepare a draft first.')
   s=re.sub(r'<p class="notice"><strong>(?:Contact details pending\.|Contact route:)</strong>.*?</p>',CARD,s,flags=re.S)
  if p.parent.name=='privacy':
   s=s.replace('No verified public contact address or permanent business contact channel is configured in this preview.','Public business contact: '+CHANNELS+'. No postal address is listed.')
   s=s.replace('Contact Amit through the LinkedIn profile linked on the contact page.','Public business contact: '+CHANNELS+'.')
   s=s.replace('Permanent contact details are pending. Review this document alongside the actual site and service arrangements before its public launch.','For privacy or information questions, email <a href="mailto:hello@qovanta.online">hello@qovanta.online</a>.')
   s=s.replace('Use the LinkedIn link on the contact page for questions about this site or your information. If you send a message there, LinkedIn and the recipient will process it independently of this website.','For privacy or information questions, email <a href="mailto:hello@qovanta.online">hello@qovanta.online</a>. If you contact Amit directly by email, phone or LinkedIn, your communication is processed outside the local draft form. Information you choose to share is used to respond to your enquiry and agree requested services; do not send sensitive information unless an appropriate secure arrangement has been agreed.')
   s=s.replace('Before any public contact channel is enabled','Before any website submission feature is enabled')
   if 'your communication is processed outside the local draft form' not in s:s=s.replace('For privacy or information questions, email <a href="mailto:hello@qovanta.online">hello@qovanta.online</a>.','For privacy or information questions, email <a href="mailto:hello@qovanta.online">hello@qovanta.online</a>. If you contact Amit directly by email, phone or LinkedIn, your communication is processed outside the local draft form. Information you choose to share is used to respond to your enquiry and agree requested services; do not send sensitive information unless an appropriate secure arrangement has been agreed.')
   s=s.replace('Qovanta will need verified business contact details, a clear description','Qovanta will need a clear description')
  if p.parent.name=='terms':
   s=s.replace('Verified public contact information is pending. No offer, contract or purchase is accepted through this demonstration site. The final production site and any specific commercial agreement must be reviewed before launch.','For enquiries, contact Amit via '+CHANNELS+'. No offer, contract or purchase is accepted through this site. Any service requires a separate written agreement.')
   s=s.replace('Contact Amit via the LinkedIn link on the contact page. No offer, contract or purchase is accepted through this site. Any service requires a separate written agreement.','For enquiries, contact Amit via '+CHANNELS+'. No offer, contract or purchase is accepted through this site. Any service requires a separate written agreement.')
  if 'business-correspondence' not in s and FOOTER in s:s=s.replace(FOOTER,FOOTER+ADDRESS_HTML)
  if p.parent.name=='contact' and 'approved-correspondence-address' not in s:s=s.replace('<div id="approved-contact-channels">','<div id="approved-contact-channels"><p id="approved-correspondence-address"><strong>Business correspondence address:</strong> '+ADDRESS+'</p>')
  if p.parent.name=='privacy':s=s.replace('No postal address is listed.','Business correspondence address: '+ADDRESS+'.').replace('Public business contact: '+CHANNELS+'.</p>','Public business contact: '+CHANNELS+'. Business correspondence address: '+ADDRESS+'.</p>')
  if p.parent.name=='terms':s=s.replace('No offer, contract or purchase is accepted through this site.','Business correspondence address: '+ADDRESS+'. No offer, contract or purchase is accepted through this site.') if ('Business correspondence address: '+ADDRESS+'. No offer') not in s else s
  p.write_text(s)
if __name__=='__main__':
 import sys
 apply_contacts(sys.argv[1])
