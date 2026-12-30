# Qovanta static release QA

Current checks completed:
- 13 HTML pages: seven core pages, five working concepts, one 404 page.
- 243 local references validated, including navigation, portfolio links, anchors, local photos, CSS/JS, logo/favicon and the salon brochure.
- No duplicate IDs or missing required image alt attributes detected.
- Six JavaScript syntax units checked with Node; all passed.
- Mock DOM unit check passed for shared menu open/close/Escape, required business/service on the local enquiry form, local draft generation, copy behavior, native-submit prevention and no network calls.
- The current salon HTML and all six approved local stock photo assets are byte-for-byte identical to the latest Qovanta-credited Aurelle concept.
- Four additional portfolio concept files and their underlying local stock photos integrated from the validated concept bundle. Credits and stock license records included.
- All 13 HTML pages have noindex; robots.txt blocks crawling for this review release.
- No contact endpoint, tracking code, credentials or payment flow configured.

Run checks again:
```bash
python scripts/validate_site.py
node scripts/test_contact.js
```

These are static/build and mock DOM checks, not a guarantee of visual layout or production browser behavior. Full desktop/mobile browser testing and owner acceptance remain launch gates. Never treat the preview or a mock form as a real customer intake route.
