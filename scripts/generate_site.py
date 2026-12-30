#!/usr/bin/env python3
"""Generate Qovanta's static marketing pages. Does not modify portfolio demo files.
All local links are relative, so the output works both on a static host and in
a file preview. The public directory is the deployable website.
"""
from pathlib import Path
from html import escape
import os

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / "public"
PUB.mkdir(parents=True, exist_ok=True)

PAGES = {
 "home": ("index.html", "Qovanta | Independent digital solutions for small businesses", "Professional websites, local search visibility and practical automation designed for small businesses."),
 "services": ("services/index.html", "Services | Qovanta", "Website design, local search and AI-search readiness, Google Business Profile optimization and small-business automation."),
 "portfolio": ("portfolio/index.html", "Industry concepts | Qovanta", "Explore functional fictional website concepts for small and medium businesses."),
 "about": ("about/index.html", "About Amit Chakraborty | Qovanta", "Independent technology and digital-services practitioner with 25 years of IT experience."),
 "contact": ("contact/index.html", "Request a concept | Qovanta", "Prepare a local enquiry draft about your business needs. No message is transmitted in this private preview."),
 "privacy": ("privacy/index.html", "Privacy notice | Qovanta", "Draft privacy notice for the static Qovanta review site."),
 "terms": ("terms/index.html", "Terms of use | Qovanta", "Draft website terms and concept demonstration notices.")
}
NAV=[("home","Home"),("services","Services"),("portfolio","Portfolio"),("about","About"),("contact","Contact")]
DEMO_DATA=[
 {"slug":"salon", "industry":"Salons & beauty studios", "concept":"Aurelle House", "description":"A premium mobile-first salon site with a service menu, real stock photography, three visual themes and an appointment enquiry draft.", "future":"A polished services and enquiry experience."},
 {"slug":"real-estate", "industry":"Real estate developers & brokers", "concept":"Real estate concept", "description":"A property discovery experience with listings, project detail and buyer enquiry flow.", "future":"Project showcases, buyer enquiries and site-visit requests."},
 {"slug":"interiors", "industry":"Interior designers", "concept":"Interior design concept", "description":"An inspirational project portfolio with service information and a structured design enquiry.", "future":"Project galleries, design services and consultation requests."},
 {"slug":"restaurants", "industry":"Restaurants & food chains", "concept":"Restaurant concept", "description":"A menu-led dining website with location information and a reservation or enquiry concept.", "future":"Menus, locations and reservation enquiries."},
 {"slug":"consultants", "industry":"Consultants & professional services", "concept":"Professional services concept", "description":"A concise professional-services site with offerings, credibility content and an enquiry experience.", "future":"Clear service offerings, credentials and consultation requests."},
 {"slug":"fitness", "industry":"Gyms & fitness studios", "concept":"Fitness studio concept", "description":"Programs, class schedules and membership enquiries.", "future":"A future concept for gyms and wellness studios."},
 {"slug":"home-services", "industry":"Home & commercial services", "concept":"Local service business concept", "description":"Service areas, job enquiries and quote requests.", "future":"A future concept for service-led small businesses."},
 {"slug":"financial", "industry":"Financial services technology", "concept":"Business operations concept", "description":"Credential-led professional websites and operational software, subject to the customer's compliance review. No investment or insurance advice.", "future":"Technology-only concept for regulated business owners."}
]
SERVICES=[
 {"id":"websites","icon":"web","title":"Professional websites","summary":"Mobile-first websites that make your business understandable, credible and easy to contact.","body":"Build a digital storefront around your actual services, identity, and customers' needs. Start with a focused site and expand when there is a clear reason.","deliverables":["Responsive service pages, gallery and clear enquiry/contact paths","Owner-approved brand wording, photographs and business details","Basic search-friendly structure, page titles and descriptions","A private design review, agreed revisions and source handover"]},
 {"id":"search","icon":"search","title":"SEO, AEO & GEO readiness","summary":"Improve the technical structure and clarity that search and answer engines can use. No ranking promises.","body":"A practical audit and improvement plan for search visibility, answers to common customer questions, and well-structured content. Start with technical and content issues we can verify.","deliverables":["Technical and on-page audit with prioritized findings","Search intent, headings, metadata and clear service information","Appropriate structured data based on verified business details","AEO/GEO content readiness and an evidence-based improvement plan"]},
 {"id":"local","icon":"pin","title":"Google Business Profile","summary":"Make local discovery information more useful with owner-authorized profile setup or optimization.","body":"A clear and accurate Google Business Profile can help eligible local customers find your business information. We assist the owner with setup, optimization and genuine review-request tooling.","deliverables":["Profile eligibility and owner-authorized setup or optimization support","Accurate address, hours, services and authorized photos","Genuine customer review link or QR code where applicable","Owner-controlled access and simple guidance for ongoing updates"]},
 {"id":"automation","icon":"flow","title":"SME software & AI automation","summary":"Simple lead management, appointment requests, reporting and business workflows designed around a real operational need.","body":"Start with a small workflow or business application rather than a large platform. Define what the customer needs to improve, verify requirements, then design the practical next step.","deliverables":["Enquiry or appointment intake, status tracking and reporting","Scope-led custom forms, lightweight business applications and AI-assisted workflows","Integration with approved tools and consent-based communication, where applicable","Private testing, documented handover and optional agreed support"]}
]

def rel(key, dest):
    current=PUB/PAGES[key][0]
    return os.path.relpath(PUB/dest, current.parent).replace(os.sep,"/")

def pageurl(key, dest):
    return rel(key,PAGES[dest][0])

def e(s):
    return escape(str(s),quote=True)

def icon(name):
    shapes={
      "web":'<rect x="3" y="5" width="26" height="22" rx="2"/><path d="M3 11h26M7 8h1m3 0h1M8 16h9m-9 5h15"/>',
      "search":'<circle cx="13" cy="13" r="8"/><path d="m19 19 8 8m-17-14 2 2 4-5"/>',
      "pin":'<path d="M24 13c0 6-8 14-8 14S8 19 8 13a8 8 0 1 1 16 0Z"/><circle cx="16" cy="13" r="3"/>',
      "flow":'<rect x="3" y="4" width="10" height="10" rx="2"/><rect x="19" y="18" width="10" height="10" rx="2"/><path d="M13 9h11v9M8 14v9h11"/>'
    }
    return f'<span class="icon"><svg viewBox="0 0 32 32" aria-hidden="true">{shapes[name]}</svg></span>'

def button(key,dest,label,kind="primary",extra=""):
    return f'<a class="button {kind}" href="{pageurl(key,dest)}" {extra}>{e(label)}</a>'

def logo(key):
    return f'<a class="logo" href="{pageurl(key,"home")}" aria-label="Qovanta home"><img src="{rel(key,"assets/logo-mark.svg")}" width="43" height="43" alt=""><span class="wordmark">Qovanta<span class="accent">.</span></span></a>'

def site_header(key):
    links=[]
    for k,label in NAV:
        active=' aria-current="page"' if key==k else ''
        links.append(f'<a href="{pageurl(key,k)}"{active}>{label}</a>')
    links.append(button(key,"contact","Request a concept","primary small"))
    return f'''
<a class="skip-link" href="#main">Skip to content</a>
<div class="review-bar">Private review • Planned domain: qovanta.online • Contact channels pending verification</div>
<header class="site-header"><div class="container header-inner">
{logo(key)}
<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="primary-nav">
<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg> Menu
</button>
<nav class="header-nav" id="primary-nav" aria-label="Main navigation">{''.join(links)}</nav></div></header>'''

def footer(key):
    links=''.join(f'<a href="{pageurl(key,k)}">{label}</a>' for k,label in NAV)
    return f'''
<footer class="site-footer"><div class="container">
<div class="footer-grid"><div>{logo(key)}<p>Independent digital services by Amit Chakraborty. Practical websites, discovery and business solutions.</p></div>
<div><div class="footer-heading">Explore</div><nav class="footer-links" aria-label="Footer navigation">{links}</nav></div>
<div><div class="footer-heading">Information</div><nav class="footer-links" aria-label="Policies"><a href="{pageurl(key,"privacy")}">Privacy notice (draft)</a><a href="{pageurl(key,"terms")}">Terms of use (draft)</a><a href="https://linkedin.com/in/amitchcal" target="_blank" rel="noopener noreferrer">Amit on LinkedIn (external)</a></nav><p>Verified email and WhatsApp will be connected before public launch.</p></div></div>
<div class="footer-small"><span>Qovanta • planned domain qovanta.online (not connected)</span><span>Private preview • Concept demonstrations only</span></div>
</div></footer>'''

def render(key, content):
    path,title,desc=PAGES[key]
    body=f'''<!doctype html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow"><meta name="description" content="{e(desc)}">
<title>{e(title)}</title><link rel="icon" type="image/svg+xml" href="{rel(key,"assets/favicon.svg")}"><link rel="stylesheet" href="{rel(key,"assets/site.css")}">
<script src="{rel(key,"assets/site.js")}" defer></script></head><body>{site_header(key)}
<main id="main">{content}</main>{footer(key)}</body></html>'''
    p=PUB/path;p.parent.mkdir(parents=True, exist_ok=True);p.write_text(body,encoding="utf-8")
    return path

def page_hero(key,tag,title,copy):
    return f'''<section class="page-hero"><div class="container"><div class="breadcrumb"><a href="{pageurl(key,"home")}">Home</a> / {e(tag)}</div><span class="eyebrow">{e(tag)}</span><h1>{e(title)}</h1><p>{e(copy)}</p></div></section>'''

def cta(key,tag="Start with one useful step",title="Let’s plan a digital solution around your business.",copy="Tell us what you need. Begin with a focused website, a local visibility check, or a simple workflow."):
    return f'''<section class="cta-section"><div class="container cta-inner"><div><span class="eyebrow">{e(tag)}</span><h2>{e(title)}</h2><p>{e(copy)}</p></div>{button(key,"contact","Prepare an enquiry","on-dark")}</div></section>'''

def card(key,d,featured=False):
    demo=PUB/"demos"/d["slug"]/"index.html"
    exists=demo.is_file()
    cover_path=PUB/"demos"/d["slug"]/"assets"/"hero.webp"
    if exists and cover_path.is_file():
        cover=f'<div class="cover"><img src="{rel(key,str(cover_path.relative_to(PUB)))}" alt="Stock image used in the {e(d["industry"])} fictional website concept" loading="lazy" width="600" height="400"><span class="cover-badge">Working concept demo</span></div>'
    else:
        cover=f'<div class="cover"><div class="future-cover"><span class="eyebrow">Concept roadmap</span><strong>{e(d["industry"])}</strong><span>{e(d["future"])}</span></div></div>'
    tag="Available concept · not client work" if exists else "Planned concept"
    desc=d["description"] if exists else d["future"]
    if exists:
        action=f'<div class="card-actions"><a class="button primary" href="{rel(key,str(demo.relative_to(PUB)))}" target="_blank" rel="noopener noreferrer" aria-label="Open {e(d["industry"])} concept demo in a new tab">Open concept demo</a>'
        brochure=PUB/"downloads"/"qovanta-salon-brochure.pdf"
        if d["slug"]=="salon" and brochure.is_file():
            action+=f'<a class="inline-link" href="{rel(key,str(brochure.relative_to(PUB)))}" target="_blank" rel="noopener noreferrer">Salon offer PDF</a>'
        action+="</div>"
    else: action='<div class="card-status">Demo not yet available.</div>'
    cls='portfolio-card featured' if featured else 'portfolio-card'
    return f'<article class="{cls}">{cover}<div class="card-copy"><div class="tag">{tag}</div><h3>{e(d["industry"])}</h3><p>{e(desc)}</p>{action}</div></article>'

def service_card(key,d):
    return f'''<article class="service-card">{icon(d["icon"])}<div><h3>{e(d["title"])}</h3><p>{e(d["summary"])}</p><a class="inline-link" href="{pageurl(key,"services")}#{d["id"]}">Explore service</a></div></article>'''

def home():
    key="home"
    demo=PUB/"demos"/"salon"/"index.html"
    hero=PUB/"demos"/"salon"/"assets"/"hero.webp"
    if not demo.is_file() or not hero.is_file(): raise RuntimeError("Latest salon demo and hero photograph are required for the homepage")
    hero_img=rel(key,str(hero.relative_to(PUB)))
    demo_url=rel(key,str(demo.relative_to(PUB)))
    featured=[d for d in DEMO_DATA if (PUB/"demos"/d["slug"]/"index.html").is_file()][:3]
    content=f'''
<section class="hero"><div class="container hero-grid"><div class="hero-copy">
<span class="eyebrow">Digital services for independent &amp; growing businesses</span>
<h1>A stronger online presence. A simpler business.</h1>
<p>Professional websites, practical search visibility and useful automation. Designed around the way your business actually works.</p>
<div class="hero-actions">{button(key,"portfolio","Explore concept websites")}{button(key,"contact","Discuss your requirements","secondary")}</div>
<p class="hero-meta">An independent service by Amit Chakraborty, drawing on 25 years of IT experience.</p>
</div><div class="hero-board">
<span class="eyebrow">Design spotlight · Beauty &amp; wellness</span>
<div class="hero-browser"><div class="browser-bar"><span class="browser-dot"></span><span class="browser-dot"></span><span class="browser-dot"></span><span class="browser-label">Aurelle House — illustrative layout</span></div>
<div class="browser-screen"><div class="browser-copy"><span class="browser-brand">AURELLE HOUSE</span><strong>Beauty is personal.</strong><span>Request an appointment</span></div><img class="browser-image" src="{hero_img}" alt="Licensed stock photograph of a modern salon with illuminated mirrors and product shelves" width="620" height="520"></div></div>
<div class="hero-caption"><div><strong>A salon website concept</strong><br><span>Actual working demo · fictional identity, stock photos</span></div><a href="{demo_url}" target="_blank" rel="noopener noreferrer">Open full demo</a></div>
<div class="board-footer"><span><strong>Mobile-first</strong> Clear browsing experience</span><span><strong>Service-led</strong> Enquiry and location information</span></div>
</div></div></section>
<section class="proof-strip" aria-label="Our approach"><div class="container proof-grid">
<div class="proof"><strong>Be easier to understand</strong><p>Clear services, relevant content and your brand.</p></div>
<div class="proof"><strong>Be easier to find</strong><p>Search-friendly pages and accurate local information.</p></div>
<div class="proof"><strong>Be easier to contact</strong><p>Practical enquiry routes and approved workflows.</p></div></div></section>
<section class="section"><div class="container"><div class="section-head"><div><span class="eyebrow">Services</span><h2>Build what helps you move forward.</h2></div><p>Start with one useful improvement. Combine services when your business has a clear reason to do so.</p></div>
<div class="service-grid">{''.join(service_card(key,d) for d in SERVICES)}</div></div></section>
<section class="section light"><div class="container"><div class="section-head"><div><span class="eyebrow">Portfolio</span><h2>See the approach in action.</h2></div><p>Explore working fictional concepts built around familiar business needs. No concept is presented as a real client project or business result.</p></div>
<div class="cards-grid">{''.join(card(key,d,True) for d in featured)}</div>
<div style="margin-top:24px">{button(key,"portfolio","See all industry concepts","secondary")}</div>
</div></section>
<section class="section"><div class="container founder-panel"><div class="founder-mark" aria-label="Amit Chakraborty, independent technology practitioner"><span aria-hidden="true">AC.</span><div><strong>Amit Chakraborty</strong><p>Independent technology and digital-services practitioner</p></div></div>
<div class="body-copy"><span class="eyebrow">Meet the person behind Qovanta</span><h2>Technology experience, applied to practical needs.</h2><p>25 years of IT experience spanning enterprise technology, AI, analytics and program leadership. Qovanta brings that experience to digital projects sized for small and medium businesses.</p><p>One point of contact, a clear scope, and a reviewable concept before you commit.</p><a class="inline-link" href="{pageurl(key,"about")}">About Amit and Qovanta</a></div></div></section>
<section class="section white compact"><div class="container"><div class="section-head"><div><span class="eyebrow">A clear delivery process</span><h2>Review before you commit.</h2></div><p>We agree needs and scope first, then review the design and handover.</p></div>
<div class="process-grid"><article class="process"><strong>Discover</strong><h3>Define the business need</h3><p>Confirm your audience, services and what customers need to do.</p></article><article class="process"><strong>Design</strong><h3>Review a concept</h3><p>Agree a phased scope, pricing, milestones and content before customization.</p></article><article class="process"><strong>Deliver</strong><h3>Approve and launch</h3><p>Test the finished work, review it privately, and launch only after your approval.</p></article></div></div></section>{cta(key)}'''
    return render(key,content)

def services():
    key="services"
    sections=[]
    for d in SERVICES:
        extra=""
        if d["id"]=="search": extra='<p><strong>SEO</strong> means helping search engines understand a website. <strong>AEO</strong> means improving content readiness for direct answers, and <strong>GEO</strong> means readiness for generative-search experiences. Visibility and citation outcomes are not guaranteed.</p>'
        if d["id"]=="local": extra='<p>Google Business Profile is free from Google; any fee is for agreed professional assistance. The owner remains in control of the profile, and eligibility and verification are governed by Google.</p>'
        if d["id"]=="automation": extra='<p>No unsolicited bulk messaging, invented business data, or automated decisions without the agreed safeguards.</p>'
        sections.append(f'<article class="service-detail" id="{d["id"]}"><div>{icon(d["icon"])}<h3>{e(d["title"])}</h3><p>{e(d["summary"])}</p></div><div><p>{e(d["body"])}</p>{extra}<h4 style="margin:17px 0 9px">Typical agreed scope</h4><ul>{"".join(f"<li>{e(x)}</li>" for x in d["deliverables"])}</ul></div></article>')
    content=page_hero(key,"Services","Practical digital solutions at the right scale.","From getting online to improving how your business handles enquiries, Qovanta focuses on small, clearly defined projects with transparent delivery.")+f'''
<section class="section compact"><div class="container">{''.join(sections)}</div></section>
<section class="section light"><div class="container"><div class="section-head"><div><span class="eyebrow">Project choices</span><h2>What is included?</h2></div><p>Every project begins with an agreed scope, not a generic bundle.</p></div><div class="feature-list">
<div class="feature"><h3>Clear quotation</h3><p>Specify deliverables, client inputs, revision limits, payment milestones and acceptance criteria before work.</p></div>
<div class="feature"><h3>Owner-controlled assets</h3><p>Use your authorized domain, business profile, photographs and contact information. Access and handover are agreed.</p></div>
<div class="feature"><h3>Privacy and testing</h3><p>Keep concepts private until approval. Test agreed flows and protect business and customer information.</p></div>
<div class="feature"><h3>Optional ongoing support</h3><p>Maintenance, content updates, advanced integrations and paid third-party tools are separately scoped.</p></div></div></div></section>{cta(key)}'''
    return render(key,content)

def portfolio():
    key="portfolio"
    working=[d for d in DEMO_DATA if (PUB/"demos"/d["slug"]/"index.html").is_file()]
    planned=[d for d in DEMO_DATA if d not in working]
    content=page_hero(key,"Portfolio","Ideas you can actually explore.","These are fictional website concepts, built to demonstrate useful layouts and features. They are not claimed client projects, customer testimonials or performance results.")+f'''<section class="section compact"><div class="container"><div class="section-head"><div><span class="eyebrow">Available now</span><h2>Working industry demos.</h2></div><p>Open a demo in a separate tab. Each uses illustrative data and any stock imagery is identified; no demo sends a request to a real business.</p></div><div class="cards-grid">{''.join(card(key,d,True) for d in working)}</div>'''
    if planned: content+=f'''<div class="section-head" style="margin-top:48px"><div><span class="eyebrow">Roadmap</span><h2>Additional industry concepts.</h2></div><p>Future concepts appear here without a demo button until a working preview exists.</p></div><div class="cards-grid">{''.join(card(key,d) for d in planned)}</div>'''
    content+='</div></section>'+cta(key,"Make it yours","Like the direction? Let’s discuss your own version.","We customize the concept using your name, approved photos, services and verified business information. No two businesses need exactly the same site.")
    return render(key,content)

def about():
    key="about"
    content=page_hero(key,"About","Independent expertise. Straightforward delivery.","Qovanta is Amit Chakraborty’s independent digital-services brand. It is not presented as a large agency or a separate incorporated business.")+f'''<section class="section compact"><div class="container founder-panel"><div class="founder-mark"><span aria-hidden="true">AC.</span><div><strong>Amit Chakraborty</strong><p>Independent technology and digital-services practitioner</p></div></div><div class="body-copy"><span class="eyebrow">Professional background</span><h2>25 years in IT.</h2><p>Amit brings experience in enterprise technology, artificial intelligence, data analytics, product and program leadership. This background shapes a practical approach to websites, search readiness and business automation.</p><p>The focus is simple: understand the business problem, build an appropriately sized solution, and agree the handover clearly.</p><a class="inline-link" href="https://linkedin.com/in/amitchcal" target="_blank" rel="noopener noreferrer">View Amit’s LinkedIn profile (external)</a></div></div></section>
<section class="section light"><div class="container"><div class="section-head"><div><span class="eyebrow">Working principles</span><h2>Focused, honest and useful.</h2></div><p>We do not claim fictional demos as client work or promise results beyond the agreed technical delivery.</p></div><div class="feature-list"><article class="feature"><h3>Begin with the need</h3><p>Choose an achievable project that addresses a specific business issue.</p></article><article class="feature"><h3>Show the concept</h3><p>Review the design privately before custom implementation.</p></article><article class="feature"><h3>Agree what's included</h3><p>Written scope, reasonable milestones and transparent exclusions.</p></article><article class="feature"><h3>Keep the owner in control</h3><p>Use authorized business assets and give the customer appropriate ownership and handover.</p></article></div></div></section>{cta(key)}'''
    return render(key,content)

def contact():
    key="contact"
    content=page_hero(key,"Contact","Tell us your next digital step.","Describe your business and what you want to improve. This review version prepares an enquiry draft only; verified contact channels will be connected before public launch.")+f'''<section class="section compact"><div class="container contact-layout">
<div class="contact-card"><span class="eyebrow">Independent service</span><h2>Speak to Amit.</h2><p>Qovanta focuses on websites, search readiness, local visibility and smaller software and automation projects.</p><p>For now, use this draft to describe your requirement and share it through a contact channel you already have permission to use.</p><a class="inline-link" href="https://linkedin.com/in/amitchcal" target="_blank" rel="noopener noreferrer">Amit’s LinkedIn profile (external)</a>
<p class="notice"><strong>Contact details pending.</strong> No permanent business email, WhatsApp number or address has been configured. The planned domain is qovanta.online; this is not a public live website.</p></div>
<div class="contact-form"><h2>Prepare an enquiry</h2><p>All fields stay in your browser unless you copy the text yourself.</p>
<form id="enquiry-form" action="#" autocomplete="off" novalidate><div class="fields">
<div class="field full"><label for="business">Business name (required)</label><input type="text" id="business" required maxlength="120" placeholder="Your business name"></div>
<div class="field"><label for="service">What are you interested in? (required)</label><select id="service" required><option value="">Choose a service</option><option>Professional website</option><option>SEO, AEO or GEO readiness</option><option>Google Business Profile</option><option>SME app or automation</option><option>A combined website and local visibility package</option><option>Not sure yet</option></select></div>
<div class="field"><label for="city">Location (optional)</label><input type="text" id="city" maxlength="100" placeholder="City or region"></div>
<div class="field full"><label for="current-site">Existing website (optional)</label><input type="text" id="current-site" maxlength="240" placeholder="Your current website URL, if any"></div>
<div class="field full"><label for="details">What would you like to improve?</label><textarea id="details" maxlength="800" placeholder="Tell us the result you want."></textarea><small>Do not include private credentials, payment information, medical or sensitive personal data.</small></div>
</div><p class="form-note">Preview only. Nothing is sent, no booking is made, and fields are not saved on a server or in browser storage.</p>
<div class="form-buttons"><button type="button" class="button primary" id="prepare-draft">Prepare enquiry draft</button><button type="button" class="button secondary" id="copy-draft" hidden>Copy draft</button></div>
<div class="draft-result" id="draft-result" role="status" tabindex="-1" hidden></div><p id="form-feedback" class="feedback" role="status"></p>
<noscript><p class="form-note">Enable JavaScript to prepare a local draft. No information can be submitted through this preview.</p></noscript></form>
</div></div></section>'''
    return render(key,content)

def privacy():
    key="privacy"
    content=page_hero(key,"Privacy notice","Privacy notice — review draft.","This describes the current non-transmitting static demo. Before a public launch with a live contact channel, the notice must be reviewed and updated to reflect actual data handling.")+f'''<section class="section compact"><div class="container legal-layout"><p class="legal-warning">Private review version. Do not enter sensitive or confidential information into any demo. The Qovanta site does not currently offer a live submission or account system.</p>
<h2>Who is this site for?</h2><p>Qovanta is Amit Chakraborty’s independent digital-services brand. The planned domain is qovanta.online. No verified public contact address or permanent business contact channel is configured in this preview.</p>
<h2>Information entered into the demo</h2><p>The contact page prepares plain text in browser memory. It does not send form data to a server, store it in browser local storage, or make an appointment. The salon and other concept demos are fictional examples and do not communicate with the businesses they depict. You may copy a draft if you choose; that is under your control.</p>
<h2>Site storage and hosting</h2><p>The Qovanta source does not include tracking pixels, analytics scripts, advertising cookies, or server-side form handling. The hosting platform and browser may process ordinary technical information, such as IP addresses, requests and caching, to deliver and secure static pages. The applicable hosting provider’s own policies may govern that technical processing.</p>
<h2>Photographs and external links</h2><p>The templates use licensed stock imagery or original design elements; the individual source and license details are supplied with the source package. Some links point to external sites such as LinkedIn or image-source pages. External websites have their own privacy practices.</p>
<h2>Before any public contact channel is enabled</h2><p>Qovanta will need verified business contact details, a clear description of any data collected, why it is used, how it is retained and whom it may be shared with, and the appropriate way to request corrections or deletion. Any live forms, consent flows and analytics will be separately reviewed before activation.</p>
<h2>Questions or changes</h2><p>Permanent contact details are pending. Review this document alongside the actual site and service arrangements before its public launch.</p><p><a class="inline-link" href="{pageurl(key,"terms")}">Read the draft terms of use</a></p></div></section>'''
    return render(key,content)

def terms():
    key="terms"
    content=page_hero(key,"Terms of use","Website terms — review draft.","This is a working notice for the current static review version. Final contract terms and any legal disclosure requirements should be confirmed before public launch.")+f'''<section class="section compact"><div class="container legal-layout"><p class="legal-warning">This private preview is provided for review and discussion. It does not accept payments, transmit enquiries or confirm appointments.</p>
<h2>About Qovanta</h2><p>Qovanta is Amit Chakraborty’s independent digital-services brand. It is not represented as a separate incorporated company. The planned public domain is qovanta.online; the review site is not the production website.</p>
<h2>Concept demonstrations</h2><p>Portfolio examples use fictional brands, sample content, licensed stock photography or original concept visuals. They do not represent completed client engagements, real business premises or endorsements. Service details, rates, dates, locations, availability and contact actions in a demonstration are illustrative.</p>
<h2>Service quotations and delivery</h2><p>Proposals require an agreed written scope, client-provided content and authorized access, payment milestones, revision limits, acceptance criteria and handover terms. Indicative brochure pricing is not a fixed quote for every business. Domain, hosting, paid services, custom integrations, ongoing maintenance and other third-party costs are separately scoped where necessary.</p>
<h2>Results and third-party services</h2><p>Qovanta does not guarantee search positions, AI-search citations, profile verification, enquiries, sales or business outcomes. Google Business Profile eligibility and verification, search visibility and other third-party systems are subject to those providers’ own policies. Profile management assistance requires owner authorization.</p>
<h2>Business technology only</h2><p>Any website or workflow concept for financial services or another regulated field is technology assistance, not financial, insurance, legal or other regulated advice. The business owner is responsible for verifying professional disclosures, qualifications, factual claims and applicable compliance requirements.</p>
<h2>Content rights and privacy</h2><p>Clients must provide approved information, images and materials they have appropriate rights to use. The demonstration stock photos are licensed for website preview use and should not be represented as actual client assets. Any live data-handling arrangements must be agreed and reflected in the privacy notice.</p>
<h2>Contact and acceptance</h2><p>Verified public contact information is pending. No offer, contract or purchase is accepted through this demonstration site. The final production site and any specific commercial agreement must be reviewed before launch.</p><p><a class="inline-link" href="{pageurl(key,"privacy")}">Read the draft privacy notice</a></p></div></section>'''
    return render(key,content)

if __name__=="__main__":
    for fn in (home,services,portfolio,about,contact,privacy,terms):print("Generated",fn())

