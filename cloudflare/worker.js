// trimoco.com on Cloudflare Workers (static assets).
// The Worker runs first so trailing-slash canonicalization and legacy URL
// redirects can return a permanent 301. Cloudflare's default HTML handling
// issues a temporary 307 for the same slash change; this Worker replaces that.
import CONFIG from './redirects.json';

function withHeaders(extra) {
  const h = new Headers(extra);
  for (const [n, v] of CONFIG.headers) h.set(n, v);
  return h;
}

function redirect301(location, url) {
  const dest = new URL(location, url.origin);
  dest.search = url.search;
  return new Response(null, { status: 301, headers: withHeaders({ Location: dest.toString() }) });
}

function matchRedirect(path) {
  for (const r of CONFIG.redirects) {
    if (r.prefix ? path.startsWith(r.source) : path === r.source) return r.destination;
  }
  return null;
}

function looksLikeFile(path) {
  const last = path.split('/').pop() || '';
  return last.includes('.');
}

async function assetExists(env, url, path) {
  const probe = new URL(path, url.origin);
  const res = await env.ASSETS.fetch(new Request(probe, { method: 'HEAD', redirect: 'manual' }));
  return res.status === 200 || res.status === 304;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;

    const mapped = matchRedirect(path);
    if (mapped) return redirect301(mapped, url);

    // Canonical URLs use a trailing slash. Convert /about -> /about/ with 301
    // when the slashed folder index exists.
    if (path !== '/' && !path.endsWith('/') && !looksLikeFile(path)) {
      const slashed = path + '/';
      const slashedMapped = matchRedirect(slashed) || matchRedirect(path);
      if (slashedMapped) return redirect301(slashedMapped, url);
      if (await assetExists(env, url, slashed) || await assetExists(env, url, slashed + 'index.html')) {
        return redirect301(slashed, url);
      }
    }

    const assetRes = await env.ASSETS.fetch(request, { redirect: 'manual' });
    if (assetRes.status === 307 || assetRes.status === 308 || assetRes.status === 302) {
      const location = assetRes.headers.get('Location');
      if (location) return redirect301(location, url);
    }
    if (assetRes.status !== 404) return assetRes;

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
