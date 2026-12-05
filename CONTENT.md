# Episode content

The homepage features the latest verified full interview alongside an evergreen short Car Talk and three archive picks. It is curated, not a live feed. Dates and approximate durations are shown explicitly. Verified against Spotify, Apple’s catalog API, and the Riverside publisher feed on November 20, 2026.

- Latest interview: 01: Giuseppe Minichino, November 19, 2026, 50:05 (displayed as about 50 minutes). Spotify: 2NmkF8ReBg0dxeW8yOKRNs. Apple: 1000802945239.
- All five selections have verified direct Spotify and Apple links. CT04 Spotify: 7C8WrOem7ywtt6L7F2OS8i; CT03: 7h3wPNNzDCQ4xvNuZHZFAL; CT02: 1TCNLQDdxSEvnCNa9fYrcu.

- Show: https://podcasts.apple.com/us/podcast/the-adam-mattis-show/id1870415107
- Featured: CT05: Self-Limiting Belief, March 16, 2026, about four minutes. Spotify episode ID: 1YqYza4L6XXbCLCMe2fXyf. Apple episode ID: 1000755574478.
- CT04: Stop Blaming Leadership, March 9, 2026, about four minutes. Apple episode ID: 1000754067605.
- CT03: Find Your Creative Outlet, February 23, 2026, about three minutes. Apple episode ID: 1000751041247.
- CT02: Give Before You Need, February 18, 2026, about three minutes. Apple episode ID: 1000750332904.
- Introduction: 00: The Trailer, about one minute. Apple episode ID: 1000745836500.

Host background is grounded in the CT03 and CT04 episode descriptions. The candid brand voice is also reflected in Adam’s own writing at https://www.adammattis.com/.

Edit `episodes.json` to update the homepage episode cards and podcast structured data. Use ISO dates, approximate minutes, stable anchor IDs, and verified direct Spotify and Apple links. Conversations sort newest first. Give each conversation a cover and a summary based on the recording. Leave the guest's exact turning point out unless the recording confirms it.

Run `python3 scripts/build.py && python3 scripts/check-seo.py` from the repository root. Serve `dist` for local preview.

Email signup is omitted by default. To enable it, choose a provider that accepts an HTML POST with an `email` field. Add its HTTPS origin to `form-action` in both `_headers` and `vercel.json`, set `PODCAST_SIGNUP_ENDPOINT` to the form URL, update the privacy policy, and verify a test signup before publishing.
