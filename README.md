# Qovanta — complete static portfolio website

**Review/staging release. Planned production hostname: qovanta.online.** Qovanta is Amit Chakraborty's independent digital-services brand. This package contains a fresh, self-contained, desktop/mobile portfolio website; it does not configure the public domain, send customer messages, or accept payments.

## What is included

- Seven core pages: Home, Services, Portfolio, About, Contact, Privacy and Terms.
- Nine functional fictional concept demos: salon (Aurelle House, latest full-photo version with Editorial Ivory, Soft Rose and Light Mauve), real estate, interiors, restaurants, consultants, fitness, home and commercial services, financial services technology, and clinics/wellness.
- All nine tiles appear on Home, Services, and Portfolio as a symmetrical desktop 3×3 grid (2 columns at tablet width, 1 on mobile). Each entire tile opens its own sample website in the same tab, with an explicit root-relative URL.
- Original Qovanta logo mark, favicon, shared responsive CSS and lightweight navigation/enquiry-draft script.
- Qovanta salon brochure available at `public/downloads/qovanta-salon-brochure.pdf`.
- Local compressed stock images and source/credit manifests in `docs/`. Appearance in a concept is not client work or endorsement.
- Contact page creates a copyable plain-text draft in browser memory. No backend, transmission, saved data, live email/WhatsApp, calendar booking, analytics or payment is configured.
- Privacy and Terms are draft notices for that actual behavior. Review and update them before activating any public contact channel.

## Structure

```
qovanta-static-site/
  public/
    index.html
    services/index.html
    portfolio/index.html
    about/index.html
    contact/index.html
    privacy/index.html
    terms/index.html
    assets/{site.css,site.js,logo-mark.svg,favicon.svg}
    demos/{salon,real-estate,interiors,restaurants,consultants,fitness,home-services,financial-services,wellness}/
    downloads/qovanta-salon-brochure.pdf
    robots.txt
    404.html
  scripts/generate_site.py
  scripts/validate_site.py
  scripts/test_contact.js
  scripts/normalize_demo_navigation.py
  scripts/test_routes.py
  docs/{SALON_ASSET_CREDITS.json,PORTFOLIO_ASSET_CREDITS.json,NEW_DEMO_ASSET_CREDITS.json,PORTFOLIO_README.md,QA.md}
  vercel.json
  README.md
```

Serve the contents of `public/` as the website document root. For local review, run `python -m http.server 8000 --directory public` and open `http://localhost:8000`. The site deliberately uses explicit root-relative routes such as `/demos/real-estate/index.html` rather than depending on folder aliases or trailing slashes; avoid direct file:// opening. No package install, compiler or paid software is required.

**Salon campaign entry:** append `/demos/salon/index.html` to the approved staging or production hostname. This opens the full Aurelle House salon concept directly, not the general Qovanta home page. The top Qovanta navigation on all demos offers Home, Services, and All industry demos; the salon additionally links the brochure. The actual production homepage remains `/index.html`.

The prebuilt HTML is the deliverable. If editing the common navigation, content or portfolio list, update `scripts/generate_site.py` and rerun `python scripts/generate_site.py`; this regenerates the seven main pages only, leaving all demo files untouched. CSS and JavaScript are in `public/assets/`. Before publishing a demo change, run `python scripts/normalize_demo_navigation.py` to keep common navigation and local asset paths normalized, then `python scripts/generate_site.py`, `python scripts/validate_site.py`, `python scripts/test_routes.py` and `node scripts/test_contact.js` (if Node is installed). See `docs/QA.md` for completed and remaining tests.

## Staging → approved production release

1. **GitHub repository**: keep `develop` for ongoing work and `main` for approved stable releases. This repository may be readable by others; commit only shareable website code, approved concept assets, licensing records and deployment documentation. Never commit credentials, customer data, private plans or commercial records.
2. **Develop**: work on `develop` or a feature branch. Test local navigation, both mobile and desktop layouts, draft forms and demos. Use a private owner-only Sites preview or a password-protected Hostinger staging site if the existing plan permits it. `noindex` and `robots.txt` are crawl controls, not access controls.
3. **Review**: Amit reviews the private staging URL. Resolve contact, content, consent, legal and hosting dependencies. Confirm any demo is labeled fictional. Do not change the public domain's DNS or the live site in response to an unapproved staging change.
4. **Release**: merge the approved version into `main`, record a release tag/commit identifier and archive the previous live release. Deploy production only after approval; check HTTPS, routes, contact handling, search controls, domain ownership and authorized content.
5. **Rollback**: if something fails, restore the last approved complete `public/` release from its archive/commit (or redeploy its hosting version). Do not overwrite unrelated files, domain records or prior content. Verify the rollback before reporting success.

## Hosting instructions (production only after approved launch)

### Hostinger — preferred if an existing eligible website slot is available

- Confirm the current Hostinger plan allows another commercial website, the domain is owned/controlled by Amit, and the chosen web-root is correct.
- Back up the current document root and preserve any existing production data.
- Create a password-protected staging site (if supported) or use the owner-private Sites staging preview. Upload the **contents of `public/`**, not the parent project folder, to the staging document root, preserving folders and filenames. Verify `index.html` and all demo/asset paths.
- When Amit approves the stable release, connect/configure qovanta.online in Hostinger as needed, enable HTTPS, and upload the same approved `public/` contents to the actual production document root. Follow the host's current DNS instructions; DNS and production changes require explicit approval.
- Keep a previous static release ZIP for rollback. Restore its full public contents if necessary. Avoid deleting or modifying unrelated website files.

### Vercel — only if an eligible commercial plan is available

- The Vercel Hobby plan is restricted to personal, noncommercial use. Qovanta is intended to sell services, even as an individual business; do not rely on Hobby for its commercial website or commercial staging without a plan permitting that use. See [Vercel Fair Use Guidelines](https://vercel.com/docs/limits/fair-use-guidelines) and [Vercel pricing](https://vercel.com/pricing).
- On an eligible plan, import the authorized GitHub repository, select a static/Other framework, leave build/install commands empty, and set Output Directory to `public` (the supplied `vercel.json` does this). No environment variables are required.
- Restrict staging access to authorized reviewers. Do not publish or attach production custom domains until the stable version is approved. Redeploy the previously approved version if rollback is needed.
- No new hosting subscription is assumed or recommended by this package.

## Launch gate — do not publish yet

- Confirm legal seller identity, domain ownership, actual verified business contact information, required address/disclosures, tax/invoicing/payment arrangements, and customer terms. No address or phone number has been invented.
- Decide whether to keep an enquiry-draft/contact-links workflow or activate a real form. A live form needs the approved contact route, backend if applicable, validation, consent, privacy notice, data retention and handling expectations.
- Verify logo, copy, scope, brochure pricing and any social links. Add real customer portfolio materials or videos only when supplied/approved; do not imply that the fictional demos are actual client work.
- Keep private staging access controlled. All review pages use `noindex,nofollow` and robots.txt blocks crawling. After production approval, update robots.txt and page robots/meta/canonical details, and generate a sitemap for the verified actual production hostname. Do not remove those controls merely to preview.
- Test every page, primary navigation, draft interaction, mobile and desktop layout, demo links, brochure link and loading speed on the target hosting. No automated unsolicited contact is enabled.
- For real client deployments, replace illustrative stock imagery with authorized business-owned photos where it describes the client’s premises, team or portfolio; preserve license records for any stock used.

## Asset rights and provenance

- Qovanta logo/favicon are original geometric design assets.
- Salon source/asset metadata is in `docs/SALON_ASSET_CREDITS.json`. All six files are unchanged from the approved photo selection; the Aurelle media, theme definitions, service menu and draft interaction are preserved. The current index adds Qovanta cross-navigation and root-relative local asset paths.
- The eight additional demos' source metadata is in `docs/PORTFOLIO_ASSET_CREDITS.json` and `docs/NEW_DEMO_ASSET_CREDITS.json`. Stock photos are from Pexels and use the [Pexels License](https://www.pexels.com/license/). Do not claim depicted premises, people, products or brands are actual clients or endorse services.
- LinkedIn link is to Amit's provided profile; no contact messaging or tracking is sent by this site.

### Interactive review controls

All nine fictional demos now include a top Website/Mobile switch. The mobile option opens the actual same-origin responsive page in a phone-width frame, not a zoomed screenshot. Closing the frame returns to the full website. Salon, interior and property concepts have three top palette buttons; the selected design updates the actual CSS theme and carries into the mobile view. These preview-only controls should be removed from a commissioned client site's launch build. The custom software portfolio at /software/index.html documents example workflow scopes and supplied recording durations; approved media URLs are configured separately.

Validation: python scripts/validate_site.py, python scripts/test_routes.py, node scripts/test_contact.js, node scripts/test_demo_preview.js. The last two test JavaScript behavior through mock DOMs, not a real browser.

### Software portfolio media delivery

The code-only build contains ten categories, ten provided video pairs, with exact recorded durations. Video files are deliberately excluded from Git history. The public manifest at `public/assets/software-media.js` has disabled entries with `url: null` until content clearance and hosting are complete. For the owner-approved release, upload each approved MP4 to an eligible same-origin Hostinger document root (e.g. `/media/software/salon-owner.mp4`), or use another approved HTTPS video host. Set the corresponding `approved: true` and `url` only after verifying the asset; optionally set an authorized poster. Keep the original recordings backed up, publish only privacy-cleared and branding-approved versions, and verify byte-range playback and seek before public launch. Video playback is on demand with no autoplay or preloading. Owner-private review manifests are separate and must never be copied into a public repository.

Run `node scripts/test_software_portfolio.js` for availability gating and player-control mock-DOM tests.

Software services use a white-label design and implementation model: reusable UI concepts provide a starting point, and the functioning application is designed and implemented after scope agreement with the customer’s approved name, logo, colours and requirements. Supplied recordings show AccelSMB from Vividha Enterprise UI concepts with synthetic dummy data, not functioning products, customer deployments or Qovanta-branded applications. Public media hosting remains separate from the code repository.

The twenty software thumbnail images are editorial crops of user-supplied synthetic UI concept recordings. Identifiable-looking screen fields are omitted or obscured. They represent visual design concepts, not functional software, verified customer data, clinical guidance or investment recommendations. All ten sector pairs have recorded concepts and qualified feature brochures. Public media hosting remains gated.

The ten supplied feature brochures are available as PDF copies under public/downloads/software-brochures. Every page has a prominent proposed-concept notice, and originals remain private. Brochures describe intended scope, not live functionality.

### Hostinger public static release

The public repo stays code-only and never includes private ZIPs, original MP4s, authentication data or signed URLs. Assemble a static public_html tree from the two authorized original media ZIPs using FFmpeg/FFprobe and Python:

```sh
python scripts/build_hostinger_release.py --media-archive /private/AccelSMB-demo-videos.zip --media-archive /private/AccelSMB-demo-videos-new-four.zip --output /private/qovanta-public_html --metadata /private/media-integrity.json
```

Upload only the generated output tree, not the source checkout or original ZIPs. The script makes metadata-stripped fast-start copies and confirms that encoded video/audio stream hashes remain equal, then enables each same-origin recording in the generated manifest. The customer-facing recording is an illustrative, synthetic dummy UI concept rather than a functioning application. All 10 brochures have the proposed-feature caveat, and all demonstrations retain fictional-business labels. The public homepage and portfolio can be indexed; fictional demo pages are noindex and excluded from crawling. The contact form prepares drafts locally only. Owner-approved direct contacts are hello@qovanta.online, +91 93303 52283, +91 90739 47919 and LinkedIn. Calls and email links are direct; no WhatsApp claim or server submission is enabled. Obtain owner approval of notices and confirm Hostinger HTTPS, static routes and MP4 byte ranges (HTTP 206) before outreach. Do not point DNS or upload an archive without the owner's deployment authorization.

The founder portrait in public/assets/amit-chakraborty.webp is the owner's specifically approved portrait, resized without aesthetic changes and stripped of image metadata. The listed business correspondence address is Vividha Enterprise Pvt Ltd, 390 S N Roy Road, Kolkata 700038. It is a correspondence address; Qovanta remains Amit Chakraborty's independent digital-services brand, not a separately incorporated entity.

The marketing pages are industry-neutral: home hero samples four sectors evenly, the nine website concepts remain accessible on home/services/portfolio, and no general page promotes only the salon offer. The salon-specific demo and PDF remain on the salon sector page. Founder credibility is plain text on home with About and LinkedIn links; the owner-approved compact portrait appears on About only. The Neutral-v4 deploy patch updates index.html, services/index.html, portfolio/index.html, about/index.html and assets/site.css in the Hostinger document root; no audio/video, brochure or sector demo replacement is required.

Hostinger enquiry delivery: see [docs/ENQUIRY_FORM.md](docs/ENQUIRY_FORM.md). Static preview does not send.
