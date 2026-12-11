// trimoco.com on Cloudflare Workers (static assets).
// Files in ./public are served directly by Cloudflare (this code does not run for them,
// and _headers adds the security/cache headers). This Worker only runs when no file
// matches: it applies the render.yaml redirects (like Render did: a rule never
// overrides an existing file), otherwise it serves public/404.html with status 404.
import CONFIG from './redirects.json';

function withHeaders(extra) {
  const h = new Headers(extra);
  for (const [n, v] of CONFIG.headers) h.set(n, v);
  return h;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;
    for (const r of CONFIG.redirects) {
      if (r.prefix ? path.startsWith(r.source) : path === r.source) {
        const location = new URL(r.destination, url.origin).toString();
        return new Response(null, { status: 301, headers: withHeaders({ Location: location }) });
      }
    }
    let page = await env.ASSETS.fetch(new URL('/404.html', url.origin), { redirect: 'manual' });
    if (page.status >= 300 && page.status < 400 && page.headers.get('Location')) {
      page = await env.ASSETS.fetch(new URL(page.headers.get('Location'), url.origin));
    }
    return new Response(request.method === 'HEAD' ? null : page.body, {
      status: 404,
      headers: withHeaders({ 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' }),
    });
  },
};
