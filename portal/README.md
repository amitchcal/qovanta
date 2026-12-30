# Qovanta Phase 1 authenticated portal preview

**Preview only. No deployment, production change, external integration or outreach send is included.** This branch deliberately leaves the existing static Vercel `public/` tree unchanged. New portal PHP source is not shipped through Vercel's static deployment. Instead, the separate Hostinger preview generator adds both public navigation login links and the PHP frontend to a staging document root.

## Layout and permissions

- `public/`: unchanged anonymous website and concept portfolio; no login needed. Existing review-only robots controls remain until an approved production release.
- `portal/web/`: publicly accessible PHP entry point and portal styling only.
- `portal/private/`: PHP app and CLI account provisioning. Never put this directory inside any document root.
- The generated preview disables the existing production contact-mail endpoint with a clear 503 JSON response, preserving local draft fallback; no test or visitor mail can be sent. Generated `public_html/portal/index.php?route=login&role=client` and `...role=admin`: separate entry points, fixed role checks.
- Admin can create fictional CRM notes and draft-only outreach text stored outside the web root. No sending, recipients, background workers, API keys, scraping, n8n, SiteAudit or website-builder integration. The latter modules explicitly say not connected.
- Client dashboard is read-only and has no access to administrator routes, records or tools. Project assignment/storage is not yet implemented; do not enter actual customer data.

## Set up a private Hostinger staging instance

1. Verify the staging plan supports PHP 8.1+ (prefer a currently supported PHP version), HTTPS, a dedicated staging document root and access to a sibling private directory. Do not replace the live domain's files. Protect the *staging* domain additionally through Hostinger access controls where available.
2. Run locally: `python3 scripts/build_portal_preview.py /absolute/new/qovanta-portal-stage`. The output contains two directories. Upload the contents of `public_html/` to the **staging** document root; upload `qovanta-private/` to its sibling directory outside every public document root. Default location assumes `/home/account/staging-root/portal/index.php` and `/home/account/qovanta-private/`. If the server has a different layout, explicitly configure the PHP environment variable `QOVANTA_PRIVATE_DIR` to the absolute private directory path. The entry point rejects a location inside the active document root.
3. Keep `qovanta-private` accessible only to the PHP/SSH account; set directories to 0700 and files/config/JSON to 0600 where the hosting model allows. Check PHP's `open_basedir`, ownership and allowed private paths; do not weaken isolation to get it working. Use the hosting provider's supported secret/config process if separate PHP and SSH service identities require it.
4. From a private SSH terminal, `cd /absolute/path/qovanta-private`; run `php bin/account.php init`. This creates random private configuration and storage. It creates no initial accounts.
5. Run `php bin/account.php add admin YOUR_ADMIN_USERNAME`. Enter a strong unique password privately using the hidden terminal prompt, twice. Then run `php bin/account.php add client YOUR_SEPARATE_CLIENT_USERNAME`. Password length is 14–72 UTF-8 bytes (bcrypt-compatible), use a password manager. Do not paste credentials in chat, source, shell command arguments or Git. If the PHP CLI cannot securely hide echo, use the documented Bash fallback below. Do not reuse the admin login as a client account.
6. Open the staging website. Select Client Login or Admin Login. The portal uses real PHP sessions, verified hashes and role checks. Non-HTTPS requests are refused; reverse proxy termination must present HTTPS correctly to PHP. No insecure forwarded-header workaround.
7. Verify using fictional inputs only. Run the test checklist below. If a portal request returns 503, verify configuration and private folder permissions through the host logs; no secret or stack trace is returned in the response.
8. Account management: `php bin/account.php reset USERNAME` sets a new password and invalidates prior sessions; `php bin/account.php disable USERNAME` revokes account access and invalidates prior sessions. No public signup, role-changing UI, default password or recovery endpoint exists.

### Bash hidden-input fallback

Use a private terminal, **not chat**. Replace ROLE and USERNAME with the intended values; these identify the account, not the password.

```bash
read -r -s -p 'Password: ' QV_PW; printf '\n'
read -r -s -p 'Confirm: ' QV_CONFIRM; printf '\n'
printf '%s\n%s\n' "$QV_PW" "$QV_CONFIRM" | php bin/account.php add ROLE USERNAME
unset QV_PW QV_CONFIRM
```

The password is not placed in command arguments or history. Disable shell tracing and avoid shared terminal/session logging.

## Security and behavior

Server-side denial by default, fixed route allowlist, explicit role authorization for both GET and POST, escaped dynamic HTML, no redirect target taken from a request, same-origin CSP/form action, private/no-store headers, no index/follow. Passwords use password_hash/password_verify; unknown account uses a dummy hash; no default accounts. Login throttles five attempts per 15 minutes by source IP and account (including successful attempts); remove stale entries automatically. Shared IPs can temporarily be throttled, so plan a more robust policy for real users. Session ID regenerated at login; expiry at 30 minutes idle / 8 hours absolute; account disable/reset checked on each authenticated route. Host-only Secure/HttpOnly/SameSite=Lax cookie under /portal/, strict cookie-only sessions, CSRF login/draft/logout checks, POST logout, private storage with lock + atomic writes. A loopback-only HTTP exception is available solely to the PHP CLI development server via QOVANTA_ALLOW_HTTP_LOCAL=1; never use on hosting. No external data or network client is implemented.

## Verification

Run `python3 portal/tests/test_portal.py` on a machine with PHP CLI installed. The test creates a disposable preview bundle and random temporary accounts, starts a loopback PHP server, performs actual HTTP checks, then removes temporary data. For Hostinger, use separate browsers/private windows and verify anonymous public pages, both logins, mismatched-role denial, direct admin URL from client (403), direct client URL from admin (403), logout CSRF and GET logout refusal, invalid/expired account sessions, private directory non-accessibility and secure cookie flags. Test HTTPS on the actual staging host before any production consideration.

## Remaining phase gates

MFA for administrator login, account recovery, durable backups and retention policy, security/penetration review, database-backed per-client ownership, consent and audit logging, actual CRM and integrations, n8n safeguards, and HTTPS live host validation are later phases. Nothing here is authorized to send outreach or deploy production. Retain current public marketing site until the staging review and explicit release approval.

## Verified in the isolated build environment

PHP 8.4.29 CLI linted all PHP files and the regression suite passed 43 actual HTTP and security assertions using disposable accounts. Covered anonymous marketing routes, account initialization with no defaults, hashed credentials, strict-session fixation rejection, role mismatch and direct cross-role denial, authenticated CRM draft persistence, CSRF login/write/logout, HTML escaping, session rotation, idle expiry, logout, account disable, throttle responses and private storage isolation. The base develop validation script still contains a stale assertion forbidding the already-existing contact POST flow; the branch preserves all public source files unchanged. Public routes and contact JS regressions pass. The test ran on the loopback-only HTTP development server exception; the real HTTPS host's Secure-cookie behavior, Hostinger permissions, TLS, and visual/mobile review remain release gates. No production or staging host was changed by these tests.
