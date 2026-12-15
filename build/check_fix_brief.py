#!/usr/bin/env python3
"""Acceptance checks for the 2026-11-29 fix brief. Prints a report; exit 0 always."""
import re, glob, json, os, html, collections, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PUB = ROOT + '/public'
files = sorted(glob.glob(PUB + '/**/*.html', recursive=True))
def rel(f): return '/' + os.path.relpath(f, PUB).replace('index.html', '')
R = {}
# 1 Florida / panhandle
hits = []
for f in glob.glob(PUB + '/**/*', recursive=True):
    if os.path.isfile(f) and f.endswith(('.html', '.txt', '.xml', '.json', '.js')):
        for m in re.finditer(r'(?i)florida|panhandle', open(f, errors='ignore').read()): hits.append(rel(f))
R['florida_panhandle_hits'] = hits
# 2 internal links
redir = {}
for m in re.finditer(r'source: (\S+), destination: (\S+)\}', open(ROOT + '/render.yaml').read()):
    redir[m.group(1)] = m.group(2)
def resolve(path):
    path = path.split('#')[0].split('?')[0]
    if not path or path == '/': return PUB + '/index.html'
    p = PUB + path
    if os.path.isfile(p): return p
    if os.path.isfile(p.rstrip('/') + '/index.html'): return p.rstrip('/') + '/index.html'
    return None
broken = collections.defaultdict(set); redirected = collections.defaultdict(set); noslash = collections.defaultdict(set)
for f in files:
    t = open(f).read()
    for m in re.finditer(r'(?:href|src)="(/[^"/][^"]*|/)"', t):
        u = html.unescape(m.group(1))
        if u.startswith('//'): continue
        base = u.split('#')[0].split('?')[0]
        if base in redir or any(k.endswith('/*') and base.startswith(k[:-1]) for k in redir): redirected[base].add(rel(f)); continue
        if not resolve(u): broken[base].add(rel(f))
        elif not os.path.splitext(base)[1] and not base.endswith('/'): noslash[base].add(rel(f))
    for m in re.finditer(r'srcset="([^"]+)"', t):
        for part in m.group(1).split(','):
            u = part.strip().split(' ')[0]
            if u.startswith('/') and not resolve(u): broken[u].add(rel(f))
R['broken_internal_links'] = {k: sorted(v)[:5] for k, v in broken.items()}
R['links_hitting_redirects'] = {k: sorted(v)[:5] for k, v in redirected.items()}
R['links_without_trailing_slash'] = {k: sorted(v)[:5] for k, v in noslash.items()}
# canonical
canon_bad = []
for f in files:
    t = open(f).read(); m = re.search(r'rel="canonical" href="([^"]+)"', t)
    if m and 'noindex' not in t[:5000]:
        want = 'https://www.trimoco.com' + rel(f)
        if m.group(1) != want and rel(f) not in ('/404.html',): canon_bad.append((rel(f), m.group(1)))
R['canonical_mismatch'] = canon_bad
# 3 titles / meta
titles = collections.defaultdict(list); descs = collections.defaultdict(list); long_t = []; long_d = []; missing = []
for f in files:
    t = open(f).read()
    if re.search(r'name="robots" content="noindex', t) or f.endswith('404.html'): continue
    ti = html.unescape(re.search(r'<title>(.*?)</title>', t, re.S).group(1).strip())
    dm = re.search(r'<meta name="description" content="([^"]*)"', t)
    titles[ti].append(rel(f))
    if not dm: missing.append(rel(f)); continue
    d = html.unescape(dm.group(1)); descs[d].append(rel(f))
    if len(ti) > 60: long_t.append((rel(f), len(ti), ti))
    if len(d) > 155: long_d.append((rel(f), len(d)))
R['duplicate_titles'] = {k: v for k, v in titles.items() if len(v) > 1}
R['duplicate_descriptions'] = {k[:60]: v for k, v in descs.items() if len(v) > 1}
R['titles_over_60'] = long_t; R['descriptions_over_155'] = long_d; R['missing_description'] = missing
R['indexable_pages'] = sum(len(v) for v in titles.values())
# 4 JSON-LD
bad = []; types = collections.Counter(); agg = 0
for f in files:
    t = open(f).read()
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        try: o = json.loads(m.group(1))
        except Exception as e: bad.append((rel(f), str(e))); continue
        for x in (o.get('@graph') or [o]):
            ty = x.get('@type'); types[str(ty)] += 1
            if 'aggregateRating' in x: agg += 1
            if 'LocalBusiness' in str(ty):
                for k in ('name', 'telephone', 'address', 'url'):
                    if k not in x: bad.append((rel(f), 'LocalBusiness missing ' + k))
                if x['telephone'] != '(516) 756-9139' or 'streetAddress' in x['address'] or x['address'].get('addressLocality') != 'Farmingdale' or x['address'].get('postalCode') != '11735': bad.append((rel(f), 'NAP mismatch'))
                if x.get('foundingDate') != '2021' or x.get('founder', {}).get('name') != 'Ackeme Williams': bad.append((rel(f), 'founder/foundingDate'))
R['jsonld_errors'] = bad; R['jsonld_types'] = dict(types); R['blocks_with_aggregateRating'] = agg
# 5 claims
claims = collections.defaultdict(list)
pats = {'5-year warranty': r'5-Year Warranty|5 year warranty|five-year warranty', '2 hrs': r'within 2 hrs', 'roofing in boilerplate': r'electrical to roofing',
        'Farmingdale address': r'based in Farmingdale|Farmingdale, NY 11735', 'built by our crew': r'built by our crew', 'coming soon': r'Project photos coming soon',
        'Years Local bug': r'Since 2021 Years Local', 'master electrician/plumber': r'(?i)master (electrician|plumber)', '24/7': r'24/7', 'emergency': r'(?i)\bemergency\b',
        'Hausen': r'Hausen', 'East Hamptons typo': r'East Hamptons\b', '11 years': r'(?i)11 years', 'Licensed General Contractor': r'Licensed General Contractor'}
for f in files:
    t = re.sub(r'<style.*?</style>', '', open(f).read(), flags=re.S)
    for k, p in pats.items():
        if re.search(p, t): claims[k].append(rel(f))
R['claim_hits'] = {k: v[:8] + (['...%d total' % len(v)] if len(v) > 8 else []) for k, v in claims.items()}
# 6 owner-approved pricing: no kitchen/bath price other than the owner's Manhattan ranges
ALLOWED_PRICE = {'$60,000 to $90,000', '$27,000 to $50,000'}
PRICE_OK_PAGES = {'/guides/nyc-gut-renovation-cost/', '/guides/electrical-panel-upgrade-cost-manhattan/', '/guides/nyc-bathroom-kitchen-remodel-permits/'}  # fees, fines, gut and panel figures only
pc = []
for f in files:
    if rel(f) in PRICE_OK_PAGES: continue
    t = html.unescape(open(f).read())
    for h in set(re.findall(r'\$\s?\d[\d,]*(?:\.\d+)?\+?(?:\s?(?:to|–|-)\s?\$?\d[\d,]*\+?)?', t)):
        if h not in ALLOWED_PRICE: pc.append((rel(f), h))
for lf in (PUB + '/llms.txt',):
    for h in set(re.findall(r'\$\d[\d,]*(?:\s?to\s?\$\d[\d,]*)?', open(lf).read())):
        if h not in ALLOWED_PRICE: pc.append(('/llms.txt', h))
R['price_conflicts'] = pc
# 7 trade/service photos: neutral alt/title only (owner: some are not Trimoco jobs)
tc = []
for f in files:
    for tag in re.findall(r'<img [^>]*src="/images/(?:services|categories)/[^"]+"[^>]*>', open(f).read()):
        for a in re.findall(r'(?:alt|title)="([^"]*)"', tag):
            if re.search(r'(?i)manhattan|trimoco|\bour\b|licensed|co-op|brooklyn|queens|long island|hampton|pre-war|new york|nyc', html.unescape(a)): tc.append((rel(f), a[:80]))
R['trade_photo_claims'] = tc
# 8 roofing page gone and not referenced; 301 in render.yaml
rr = [rel(f) for f in glob.glob(PUB + '/**/*', recursive=True) if os.path.isfile(f) and f.endswith(('.html', '.txt', '.xml', '.json')) and '/roofing' in open(f, errors='ignore').read()]
ry = open(ROOT + '/render.yaml').read()
if any(f'source: {x}, destination: /services/general-contractor/}}' not in ry for x in ('/services/general-contractor/roofing', '/services/general-contractor/roofing/*', '/roofing', '/roofing/*')): rr.append('render.yaml: roofing 301 to /services/general-contractor/ missing')
if os.path.exists(PUB + '/services/general-contractor/roofing'): rr.append('roofing page still exists')
R['roofing_refs'] = rr
# 9 Terms: New York law, Nassau County venue
tt = open(PUB + '/terms/index.html').read()
R['terms_not_ny'] = [] if ('laws of the State of New York' in tt and 'Nassau County, New York' in tt and 'Florida' not in tt) else ['/terms/']
# 10 owner-rejected trade photos (contact sheet 1, 2, 9, 10, 13, 14): no page may reference them
UNOWNED = ['categories/carpenter.webp', 'categories/electrician.webp', 'services/electrical-panel-upgrade.webp',
           'services/electrical-wiring-installation.webp', 'services/kitchen-lighting-installation.webp', 'services/leak-detection-and-repair.webp']
ur = []
for f in glob.glob(PUB + '/**/*', recursive=True):
    if os.path.isfile(f) and f.endswith(('.html', '.txt', '.xml', '.json', '.css', '.js', '.webmanifest')):
        c = open(f, errors='ignore').read()
        for u in UNOWNED:
            if '/images/' + u in c: ur.append((rel(f), u))
R['unowned_photo_refs'] = ur
# 11 owner round 2 (2026-11-29 evening): communities, FAQs, residential+commercial, response time, nav vs noindex, stray labels
import html as _h, difflib as _dl
def _faq_schema(t):
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
        if '"FAQPage"' in m.group(1):
            d = json.loads(m.group(1)); ns = d if isinstance(d, list) else d.get('@graph', [d])
            for x in ns:
                if isinstance(x, dict) and x.get('@type') == 'FAQPage': return [q['name'].strip() for q in x['mainEntity']]
    return []
SELF = {'/areas/bronx-ny/': ['Bronx'], '/areas/brooklyn-ny/': ['Brooklyn'], '/areas/queens-ny/': ['Queens'], '/areas/manhattan-ny/': ['Manhattan', 'New York'],
        '/areas/long-island-ny/': ['Long Island'], '/areas/westhampton/': ['Westhampton', 'Westhampton Beach'], '/areas/hamptons/': ['The Hamptons', 'Hamptons'], '/areas/east-hampton/': ['East Hampton']}
comm, faq, resi, nav = [], [], [], []
for f in sorted(glob.glob(PUB + '/**/*.html', recursive=True)):
    t = open(f).read(); pg = '/' + rel(f).replace('index.html', '') if not rel(f).startswith('/') else rel(f).replace('index.html', '')
    if pg in SELF and 'Communities we serve' in t:
        i = t.find('Communities we serve'); chips = [x.strip() for x in re.findall(r'rounded-full[^"]*">\s*([^<]+?)\s*</span>', t[i:i + 3000])]
        for c in chips:
            if c in SELF[pg] or any(c.startswith(x + ' ') and c != 'East Hampton Village' for x in SELF[pg] if x not in ('East Hampton',)): comm.append((pg, c))
        if re.search(r'Communities we serve.{0,3000}?href="' + re.escape(pg) + '"', t[i:i + 3000], re.S): comm.append((pg, 'self link'))
    vis = [_h.unescape(re.sub(r'\s+', ' ', x)).strip() for x in re.findall(r'<div class="faq-item">\s*<button[^>]*>\s*<span>(.*?)</span>', t, re.S)]
    sch = _faq_schema(t)
    if vis and vis != sch: faq.append((pg, 'visible != schema'))
    for q in sch:
        if re.search(r'Brooklyn and Queens\?|Long Island and Manhattan properties|How far do you travel within|Are you a local general contractor company', q): faq.append((pg, q))
    for i in range(len(sch)):
        for j in range(i + 1, len(sch)):
            if sch[i] == sch[j] or _dl.SequenceMatcher(None, sch[i].lower(), sch[j].lower()).ratio() > 0.9: faq.append((pg, 'near-duplicate: ' + sch[j]))
    if pg.startswith('/services/') and pg.count('/') == 3:
        faq += [(pg, q) for q in sch if re.match(r'What areas do you serv', q)]
    for pat in ('Residential Renovation Specialist', 'for residential homes', 'for residential projects across', 'for residential properties in', 'a residential general contractor', 'business hours', 'professional General Contractor services', 'Common Questions About General Contractor'):
        if pat in t: resi.append((pg, pat))
    for slug in ('drain-repair-and-cleaning', 'leak-detection-and-repair', 'fixture-replacement'):
        if re.search(r'<a href="/services/plumber/' + slug + r'/" class="(?:block px-2 py-2|flex items-center justify-between|group/row flex)', t): nav.append((pg, slug))
    if pg in ('/', '/projects/') and re.search(r'rounded-full[^"]*">\s*General Contractor\s*</span>', t): resi.append((pg, 'General Contractor chip on project cards'))
lt = open(PUB + '/llms.txt').read()
for pat in ('a residential general contractor', 'business hours', 'plumber/drain-repair', 'plumber/leak-detection', 'plumber/fixture-replacement'):
    if pat in lt: resi.append(('/llms.txt', pat))
R['communities_circular'] = comm; R['faq_issues'] = faq; R['residential_only_or_stale_copy'] = resi; R['noindexed_in_nav'] = nav
# 12 Houzz username changed to 'trimoco': nothing may reference the old webuser URL (repo-wide, outside .git)
_OLD_HZ = 'webuser-' + '908850338'
R['old_houzz_url'] = [os.path.relpath(os.path.join(r, f), ROOT) for r, ds, fs in os.walk(ROOT) if '/.git' not in r for f in fs if f.endswith(('.html', '.txt', '.xml', '.json', '.py', '.js', '.mjs', '.yaml', '.md')) and _OLD_HZ in open(os.path.join(r, f), errors='ignore').read()]
json.dump(R, open(ROOT + '/reports/fix-brief-2026-11-29-checks.json', 'w'), indent=1)
for k, v in R.items():
    n = len(v) if isinstance(v, (list, dict)) else v
    print(f'{k}: {n}')
