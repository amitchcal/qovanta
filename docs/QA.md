# Qovanta nine-industry staging QA

Current checks completed:
- 17 HTML pages: seven core pages, nine working concepts, one 404 page.
- 341 local references validated, including navigation, portfolio links, anchors, local photos, CSS/JS, logo/favicon and salon brochure.
- No duplicate HTML IDs or missing image alt attributes detected. Ten JavaScript syntax units passed Node checks.
- Mock DOM unit check passed for shared menu open/close/Escape, required-field guards, local enquiry draft generation, copy, native-submit prevention and no network calls. Four new fictional demos passed independent mock interaction checks (filter, choice, draft, reset, images and backlinks).
- HTTP route test served the actual static output over loopback. All 54 tile navigations (nine tiles from six explicit/directory entry URLs: Home, Services, Portfolio) responded HTTP 200, with exact industry-specific URLs and nine distinct titles, no salon fallback or meta refresh. All 27 Qovanta return routes, nine hero images, six salon image assets and salon brochure passed HTTP checks.
- All nine tile anchors are same-tab explicit document-root URLs. Vercel configuration explicitly disables cleanUrls. Each demo exposes Qovanta Home, Services, and All industry demos; salon also exposes brochure.
- Salon's approved six stock photo bytes and brochure PDF are unchanged. After removing only the new navigation and root-relative local asset paths, its HTML matches the original approved salon source exactly. Three themes preserved.
- All 17 HTML pages have noindex; robots.txt blocks crawling for this review release. No contact endpoint, credentials or live payment flow configured. Stock images remain licensed illustrative concepts; source credits included.

Run checks again:
```bash
python scripts/normalize_demo_navigation.py
python scripts/generate_site.py
python scripts/validate_site.py
python scripts/test_routes.py
node scripts/test_contact.js
```

These are static, local HTTP route and mock DOM checks. Browser viewport/rendered-click QA on the actual Vercel Preview and final Hostinger production deployment, owner review, and verified contact details are still launch gates. No deployed-site screenshot, live form or customer outcome is asserted.
