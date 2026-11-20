# Security and deployment

This project is a static HTML, CSS, JavaScript, and image site. It requires no PHP runtime, database, or server-side packages. Disable PHP handlers on any self-managed host serving this site; patch any separately installed runtime through the hosting provider.

The HTML enforces a restrictive Content Security Policy without inline scripts, inline styles, or eval. Google Analytics, Google Fonts, and the Spotify player are explicitly allowed. New external integrations require a policy review. Analytics executes in the main page, so it remains a trusted third party.

The `_headers` file supplies additional response headers for hosts that support that format. On other hosts, configure the equivalent headers in the hosting platform. In particular, `frame-ancestors`, X-Frame-Options, X-Content-Type-Options, and Permissions-Policy require actual HTTP response headers; the HTML meta policy cannot enforce those protections. Verify the live response headers after deployment. Enable HTTPS redirects and HSTS through the provider after confirming HTTPS works for the domain.

Build the static deployment directory with `python3 scripts/build.py`. This copies only the intended public assets and header file into `dist`, excluding repository metadata and configuration. Publish the resulting `dist` directory. A Git push alone does not verify deployment or hosting protections.

## Production hosting (November 20, 2026)

The public custom domain is served by Vercel, deployed from GitHub main. `vercel.json` now sets the build command, allowlisted `dist` output, and actual HTTP response headers. `_headers` remains for compatible hosts; it was not applied by Vercel. Both configurations must match. The CSP hash is computed from this site's JSON-LD, never copied from 58Nights. No inline executable JavaScript, inline styles, eval, or broad HTTPS allowances are enabled. Google Analytics, Google Fonts, and the Spotify iframe are the only external integrations allowed by the parent document. Spotify's internal resources are governed by Spotify's own iframe policy.

Permissions Policy explicitly delegates autoplay, encrypted media, fullscreen, and picture-in-picture to Spotify while blocking camera, microphone, geolocation, payment, and USB. Existing provider HSTS is retained.

The privacy page describes the inspected GA4 initialization, Google Fonts, Spotify embed, public Vercel hosting, restricted Sites preview, and external platform links. Provider retention settings are unverified. Email DNS security is coordinated in the Mattisco.com project; do not change SPF, DKIM, or DMARC independently here.
