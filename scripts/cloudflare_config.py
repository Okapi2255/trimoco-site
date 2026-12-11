"""Generate Cloudflare Workers config from render.yaml (the single source of truth).

Writes:
  public/_headers           security + cache headers for static asset responses
  cloudflare/redirects.json redirect rules, applied by cloudflare/worker.js only when
                            no file exists at the requested path (same as Render).
Run: python3 scripts/cloudflare_config.py
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, 'render.yaml'), encoding='utf-8').read()

def flow_map(line):
    m = re.search(r'\{(.*)\}', line)
    out = {}
    if not m:
        return out
    # split on commas that are outside quotes
    parts = re.findall(r'(\w+):\s*("[^"]*"|[^,]+)', m.group(1))
    for k, v in parts:
        v = v.strip()
        if v.startswith('"') and v.endswith('"'):
            v = v[1:-1]
        out[k] = v
    return out

headers, redirects = [], []
section = None
for line in src.splitlines():
    s = line.strip()
    if s.startswith('headers:'):
        section = 'h'; continue
    if s.startswith('routes:'):
        section = 'r'; continue
    if not s.startswith('- {'):
        continue
    d = flow_map(s)
    if section == 'h' and 'path' in d:
        headers.append(d)
    elif section == 'r' and d.get('type') == 'redirect':
        source = d['source']
        prefix = source.endswith('*')
        redirects.append({'source': source[:-1] if prefix else source,
                          'prefix': prefix, 'destination': d['destination']})

# _headers: group by path, keep render.yaml order
groups = {}
for h in headers:
    groups.setdefault(h['path'], []).append((h['name'], h['value']))
lines = ['# Generated from render.yaml by scripts/cloudflare_config.py - do not edit by hand.']
for path, hs in groups.items():
    lines.append(path)
    lines += [f'  {n}: {v}' for n, v in hs]
open(os.path.join(ROOT, 'public', '_headers'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

os.makedirs(os.path.join(ROOT, 'cloudflare'), exist_ok=True)
json.dump({'headers': groups.get('/*', []), 'redirects': redirects},
          open(os.path.join(ROOT, 'cloudflare', 'redirects.json'), 'w', encoding='utf-8'), indent=1)
print(f'{sum(len(v) for v in groups.values())} headers, {len(redirects)} redirects')
