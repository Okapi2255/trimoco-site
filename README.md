# trimoco.com — static site

Static rebuild of trimoco.com (Trimoco LLC, Farmingdale NY). Served by Cloudflare Workers (static assets, free plan) from `public/` since Dec 10, 2026 (moved off Render).

- `public/` — the deployed site (no build step).
- `build/build.py` + `build/content.py` — regenerate `public/` from the original-site mirror (`_orig/mirror`, kept off-repo).
- `build/forms.js` — quote form + chat widget send to info@trimoco.com via FormSubmit (first submission triggers a one-time activation email).
- `render.yaml` — still the source of truth for security headers, caching and redirects; `scripts/cloudflare_config.py` turns it into `public/_headers` and `cloudflare/redirects.json`.
- `wrangler.jsonc` + `cloudflare/worker.js` — Cloudflare Worker `trimoco-site` on www.trimoco.com. Deploy: `npx wrangler deploy` (or the Deploy to Cloudflare GitHub workflow).
- `README-TODO.md` — items only the owner can supply.
