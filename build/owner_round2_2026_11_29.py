"""Owner follow-ups, 2026-11-29 evening (Ackeme, relayed 9:28-9:35 PM ET):
- residential-only descriptions -> residential and commercial ("make everywhere say residential and commercial")
- response time leftovers (2 business hours -> 1 hour)
- stray "General Contractor" labels (project-card chips, broken headings)
- circular "Communities we serve" lists (no self/borough items)
- FAQ cleanup: drop generic Brooklyn/Queens + Long Island/Manhattan questions, merge duplicates, page-specific sets, schema = visible
- Chelsea page: leaked research-note prose and stale "market averages" pointer
- noindexed plumber small-repair pages (drain, leak, fixture) out of nav menus
Idempotent: every edit is a literal replace or a rebuild from a fixed plan.
"""
import re, json, html

TEXT = [  # (old, new) literal, applied to every HTML page and llms.txt
    ('for residential projects across Long Island', 'for residential and commercial projects across Long Island'),
    ('upgrades for residential properties in', 'upgrades for residential and commercial properties in'),
    ('lighting installation for residential homes across', 'lighting installation for homes and businesses across'),
    ('interior finishing for homes in ', 'interior finishing for homes and businesses in '),
    ('Residential Renovation Specialist', 'Residential &amp; Commercial Renovation'),
    ('Trimoco LLC is a general contractor based in Farmingdale, NY, specializing', 'Trimoco LLC is a residential and commercial general contractor based in Farmingdale, NY, specializing'),
    ('with professional General Contractor services', 'with residential and commercial general contracting services'),
    ('Kitchen, bathroom, and whole-home renovations from framing to finish in Manhattan', 'Kitchen, bathroom, and whole-home renovations from framing to finish for homes and businesses in Manhattan'),
    ('serving New York homeowners and property managers from', 'serving New York homeowners, property managers and businesses from'),
    ('We serve homeowners and property managers across the Bronx', 'We serve homeowners, property managers and businesses across the Bronx'),
    ('We serve homeowners and landlords across Brooklyn', 'We serve homeowners, landlords and businesses across Brooklyn'),
    ('We serve homeowners and contractors across Long Island', 'We serve homeowners and businesses across Long Island'),
    ('We serve homeowners and property managers across the New York metro area', 'We serve homeowners, property managers and businesses across the New York metro area'),
    ('We serve homeowners and property owners across the metro area', 'We serve homeowners, property owners and businesses across the metro area'),
    # owner 2026-11-29 9:55 PM ET: Houzz username is now 'trimoco' (old webuser URL 404s)
    ('https://www.houzz.com/writeReview/cmd=r/n=' + 'webuser-' + '908850338', 'https://www.houzz.com/writeReview/cmd=r/n=trimoco'),
    ('https://www.houzz.com/pro/' + 'webuser-' + '908850338', 'https://www.houzz.com/pro/trimoco'),
    ('We respond within 2 business hours', 'We respond within 1 hour'),
    ('We typically respond within two business hours', 'We typically respond within 1 hour'),
    # stray "General Contractor" labels
    ('What sets us apart for <span class="capitalize">General Contractor</span> </h2>', 'What sets us apart </h2>'),
    ('Common Questions About General Contractor in Manhattan, NY</h2>', 'Common Questions</h2>'),
    ('<span class="capitalize">General Contractor</span> Services Across<br>Long Island </h2>', 'Renovation Services Across<br>NYC &amp; Long Island </h2>'),
]
JSON_TEXT = [(o, n.replace('&amp;', '&')) for o, n in TEXT if '<' not in o]  # same edits inside JSON-LD strings

HOME_META = ('Residential and commercial renovations in NYC and Long Island: kitchens, baths and full guts. '
             'NYC-licensed (#2114773-DCA), insured. (516) 756-9139.')

# Communities chips on area pages (own neighborhoods only; no self/borough item)
COMMUNITIES = {
    '/areas/bronx-ny/': ['Riverdale', 'Pelham Bay', 'Fordham'],
    '/areas/brooklyn-ny/': ['Williamsburg', 'Park Slope', 'Sunset Park', 'Bay Ridge'],
    '/areas/queens-ny/': ['Astoria', 'Long Island City', 'Forest Hills', 'Jamaica'],
    '/areas/manhattan-ny/': ['Upper West Side', 'Midtown', 'Chelsea', 'West Village', 'SoHo', "Hell's Kitchen"],
    '/areas/westhampton/': ['Quogue', 'Remsenburg', 'Speonk', 'East Quogue', 'Hampton Bays', 'Dune Road'],
}
HOME_CARD_SUB = {  # home "where we work" card subtitles
    'Bronx, Riverdale, Pelham Bay +1': 'Riverdale, Pelham Bay, Fordham',
    'Brooklyn, Williamsburg, Park Slope +1': 'Williamsburg, Park Slope, Sunset Park +1',
    'Queens, Long Island City, Forest Hills +1': 'Astoria, Long Island City, Forest Hills +1',
    'Westhampton Beach, Quogue, Remsenburg +2': 'Quogue, Remsenburg, Speonk +3',
}

BQ = 'What types of renovation projects do you handle in Brooklyn and Queens?'
LIM = 'Do you work on Long Island and Manhattan properties?'
SMALL = 'Can you handle both small repairs and large renovations?'
FAR = 'How far do you travel within %s?'
LOCAL = 'Are you a local general contractor company for %s?'
DROP_EVERYWHERE = {BQ, LIM}

def K(q): return ('keep', q)
def E(q, nq=None, na=None): return ('edit', q, nq, na)
def N(q, a): return ('new', q, a)

FAQ_PLAN = {
    '/': [K('Do you serve my area?'),
          N('Do you take on commercial projects?', 'Yes. We do residential and commercial work, from apartment and house renovations to commercial spaces and ground-up construction. Call (516) 756-9139 to talk through your project.'),
          E(SMALL, None, 'Yes. We take on projects of all sizes, from small repairs to full gut renovations and ground-up construction, for homes and businesses. Contact us to discuss your project.'),
          N('How fast will I hear back?', 'We respond within 1 hour, Monday to Saturday, 8:00 AM to 6:00 PM. Estimates are free and start with a visit to the site.')],
    '/services/general-contractor/': [
          N('Do you coordinate all the trades on a renovation?', 'Yes. Our crew handles demolition, framing, carpentry, tile, plaster, painting, electrical and plumbing, with a licensed electrician on staff, so you deal with one contractor from demolition to final finishes.'),
          K('Do you manage permits and inspections?'),
          N('Do you build new as well as renovate?', 'Yes. Along with renovations, we take on custom home construction and ground-up projects for residential and commercial clients, working with your architect and engineer on plans and permits.')],
    '/areas/bronx-ny/': [K('Do you renovate co-op apartments in Riverdale and the rest of the Bronx?'),
          E('Do you serve Bronx, NY?', 'Which parts of the Bronx do you work in?', 'All of the Bronx, including Riverdale, Pelham Bay and Fordham, in single-family homes, garden apartments, co-ops, condos and commercial spaces. Our crew is based in Farmingdale on Long Island, and there is no extra travel fee.')],
    '/areas/brooklyn-ny/': [K('Do you renovate brownstones in Brooklyn?'), K('Can you work in my Brooklyn co-op or condo?'),
          E('Do you serve Brooklyn, NY?', 'Which parts of Brooklyn do you work in?', 'All of Brooklyn, including Williamsburg, Park Slope, Sunset Park and Bay Ridge, for homeowners, landlords and businesses. Our crew is based in Farmingdale on Long Island, and there is no extra travel fee.')],
    '/areas/queens-ny/': [K('Do you work in Queens houses as well as apartments?'),
          E('Do you serve Queens, NY?', 'Which parts of Queens do you work in?', 'All of Queens, including Astoria, Long Island City, Forest Hills and Jamaica, for residential and commercial clients. Our crew is based in Farmingdale on Long Island, and there is no extra travel fee.')],
    '/areas/long-island-ny/': [K('Where is Trimoco based on Long Island?'), K('Who issues building permits for Long Island renovations?'),
          E('Do you serve Long Island, NY?', 'Which parts of Long Island do you cover?', 'All of Nassau and Suffolk Counties, including Garden City, Levittown and the towns around our Farmingdale base, for homes and businesses. There is no extra travel fee.')],
    '/areas/manhattan-ny/': [K("Can you help with my co-op board's alteration agreement?"), K('Do you provide a certificate of insurance for my building?'),
          K('Is Trimoco licensed to do home improvement work in New York City?'), K('Do I need a DOB permit for my Manhattan renovation?'),
          E('What types of renovation projects do you handle in Manhattan?', None, 'Kitchen renovations, bathroom remodels, full gut renovations, co-op and condo renovations and custom carpentry in Manhattan apartments, plus commercial spaces. We manage the job from demolition through final finishes.'),
          E('Do you serve Manhattan, NY?', 'Which parts of Manhattan do you work in?', "All of Manhattan, from the Financial District to Harlem, including Midtown, Chelsea, the West Village, SoHo, Hell's Kitchen and the Upper West Side. We work in co-ops, condos, brownstones and commercial spaces, and there is no extra travel fee.")],
    '/services/carpenter/': [K('What carpentry services do you offer?'), K('Can you build custom kitchen islands or cabinetry?'), K('Do you handle interior demolition and framing?')],
    '/services/plumber/': [K('What plumbing work do you do for kitchen and bathroom renovations?'),
          E('Do you handle plumbing during a renovation?', 'Do you repair leaks and clogs?', None),
          K('Can you handle rough-in plumbing for new construction?')],
}

def _end(t, start):
    depth = 0
    for m in re.compile(r'<(/?)div\b[^>]*>').finditer(t, start):
        depth += -1 if m.group(1) else 1
        if depth == 0: return m.end()
    raise ValueError('unbalanced')

def _items(t):
    out = []; i = t.find('<div class="faq-item">')
    while i >= 0:
        e = _end(t, i); blk = t[i:e]
        q = html.unescape(re.search(r'<button[^>]*>\s*<span>(.*?)</span>', blk, re.S).group(1)).strip()
        out.append((i, e, q, blk)); i = t.find('<div class="faq-item">', e)
        if i >= 0 and t[out[-1][1]:i].strip(): break  # only the contiguous run
    return out

def _set_item(blk, q=None, a=None, idx=None):
    if q is not None: blk = re.sub(r'(<button[^>]*>\s*<span>).*?(</span>)', lambda m: m.group(1) + html.escape(q, quote=False) + m.group(2), blk, count=1, flags=re.S)
    if a is not None: blk = re.sub(r'(<div class="faq-content"[^>]*>\s*)<p>.*?</p>', lambda m: m.group(1) + '<p>' + html.escape(a, quote=False) + '</p>', blk, count=1, flags=re.S)
    if idx is not None:
        old = re.search(r'aria-controls="([^"]+)"', blk).group(1); base = re.sub(r'\d+$', '', old)
        blk = blk.replace('"' + old + '"', '"%s%d"' % (base, idx))
    return blk

def _faq_schema(t, fn):
    def sub(m):
        body = m.group(2)
        if '"FAQPage"' not in body: return m.group(0)
        d = json.loads(body); nodes = d if isinstance(d, list) else d.get('@graph', [d])
        for x in nodes:
            if isinstance(x, dict) and x.get('@type') == 'FAQPage': x['mainEntity'] = fn(x['mainEntity'])
        return m.group(1) + json.dumps(d, ensure_ascii=False) + m.group(3)
    return re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', sub, t, flags=re.S)

def fix_faq(t, page, log):
    items = _items(t)
    plan = FAQ_PLAN.get(page)
    if plan is None:
        loc = re.search(r'aria-current="page"[^>]*>([^<]+)<', t)
        drop = set(DROP_EVERYWHERE)
        if page.startswith('/services/') and page.count('/') == 3:  # trade hub: drop off-topic area question
            drop |= {q for _, _, q, _ in items if re.match(r'What areas do you serv', q)}
        if not any(q in drop for _, _, q, _ in items): return t
        plan = [K(q) for _, _, q, _ in items if q not in drop]
    have = {q: blk for _, _, q, blk in items}
    sch = {}
    def grab(me):
        for x in me: sch[x['name'].strip()] = x
        return me
    _faq_schema(t, grab)
    if not items:  # nothing visible to rebuild
        return t
    new_blks, new_sch = [], []
    tmpl = items[0][3]
    for n, step in enumerate(plan):
        if step[0] == 'keep':
            q = step[1]
            if q not in have and q not in sch: continue
            blk = have.get(q) or tmpl; a = sch[q]['acceptedAnswer']['text'] if q in sch else None
            new_blks.append(_set_item(blk, q if q not in have else None, a if q not in have else None, n)); new_sch.append({'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}})
        elif step[0] == 'edit':
            _, q, nq, na = step
            src = have.get(q) or have.get(nq or q)
            if src is None: continue
            qq = nq or q; a = na or (sch.get(q) or sch.get(qq))['acceptedAnswer']['text']
            new_blks.append(_set_item(src, qq, a, n)); new_sch.append({'@type': 'Question', 'name': qq, 'acceptedAnswer': {'@type': 'Answer', 'text': a}})
        else:
            _, q, a = step
            new_blks.append(_set_item(have.get(q, tmpl), q, a, n)); new_sch.append({'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}})
    s, e = items[0][0], items[-1][1]
    t2 = t[:s] + ' '.join(new_blks) + t[e:]
    t2 = _faq_schema(t2, lambda me: new_sch)
    if t2 != t: log.append('FAQ %d -> %d' % (len(items), len(new_blks)))
    return t2

def fix_communities(t, page, log):
    if page not in COMMUNITIES: return t
    i = t.find('Communities we serve')
    if i < 0: return t
    s = t.find('<div class="flex flex-wrap gap-2">', i); e = _end(t, s)
    chip = re.search(r'<span class="[^"]*rounded-full[^"]*">', t[s:e]).group(0)
    new = '<div class="flex flex-wrap gap-2"> ' + ''.join(f'{chip} {html.escape(x, quote=False)} </span>' for x in COMMUNITIES[page]) + ' </div>'
    if t[s:e] != new: t = t[:s] + new + t[e:]; log.append('communities: ' + ', '.join(COMMUNITIES[page]))
    return t

CHELSEA = [
    ('Trimoco LLC is based in Farmingdale, NY 11735, and travels to Chelsea and the rest of Manhattan. The Manhattan area page states that travel does not affect pricing for that area (“No extra travel fees for this area”). The live site describes 5 years of trusted local general contractor experience, and 5 years of local experience across Long Island.',
     'Trimoco LLC is based in Farmingdale, NY, and works in Chelsea and the rest of Manhattan with no extra travel fee. We have been renovating homes and commercial spaces across New York City and Long Island since 2021.'),
    (', and this page does not invent a neighborhood multiplier', ''),
    ('For public market averages — not Trimoco quotes — see the guides to',
     'In Manhattan, kitchens typically run $60,000 to $90,000 and bathrooms $27,000 to $50,000; higher-end jobs run higher, and co-op or condo board fees and architect fees are extra. See the guides to'),
]
NOINDEX_PLUMB = ('drain-repair-and-cleaning', 'leak-detection-and-repair', 'fixture-replacement')

def fix_nav(t, page, log):
    n0 = len(t)
    for slug in NOINDEX_PLUMB:
        href = f'/services/plumber/{slug}/'
        # header mega menu, mobile menu, and the category cards' service lists: <li> wrapping the link
        t = re.sub(r'<li\b[^>]*>\s*<a href="' + re.escape(href) + r'" class="(?:block px-2 py-2|flex items-center justify-between px-3|group/row flex)[^"]*"[^>]*>.*?</a>\s*</li>', '', t, flags=re.S)
        t = re.sub(r'<a href="' + re.escape(href) + r'" class="flex items-center justify-between px-3 py-1\.5[^"]*"[^>]*>.*?</a>', '', t, flags=re.S)  # mobile accordion (no <li>)
    if len(t) != n0: log.append('nav: removed links to noindexed plumber pages (drain, leak, fixture)')
    return t

def apply(t, page):
    log = []; t0 = t
    for o, n in TEXT:
        if o in t: t = t.replace(o, n)
    def js(m):
        b = m.group(2)
        for o, n in JSON_TEXT: b = b.replace(o, n)
        return m.group(1) + b + m.group(3)
    t = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', js, t, flags=re.S)
    if t != t0: log.append('copy: residential and commercial / 1-hour response / label fixes')
    if page == '/':
        t1 = re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*(")', lambda m: m.group(1) + HOME_META + m.group(2), t)
        for o, n in HOME_CARD_SUB.items(): t1 = t1.replace('truncate"> ' + o + ' </p>', 'truncate"> ' + n + ' </p>')
        if t1 != t: log.append('home meta + area card subtitles'); t = t1
    if page in ('/', '/projects/'):  # identical "General Contractor" chip on every project card
        t1 = re.sub(r'\s*<!-- Category chip -->\s*<span class="absolute top-3 left-3[^"]*"[^>]*>\s*General Contractor\s*</span>', '', t)
        t1 = re.sub(r'<span class="inline-flex self-start mb-auto max-w-full truncate[^"]*">\s*General Contractor\s*</span>', '', t1)
        if t1 != t: log.append('removed repeated "General Contractor" chip from project cards'); t = t1
    if page == '/areas/chelsea-manhattan/':
        t1 = t
        for o, n in CHELSEA: t1 = t1.replace(o, n)
        if t1 != t: log.append('Chelsea: removed research-note prose; owner Manhattan ranges instead of market-average pointer'); t = t1
    t = fix_communities(t, page, log)
    t = fix_faq(t, page, log)
    t = fix_nav(t, page, log)
    return t, log

def fix_llms(s):
    s = s.replace('is a residential general contractor', 'is a residential and commercial general contractor')
    s = s.replace('typically gets a response within two business hours', 'typically gets a response within 1 hour')
    for o, n in TEXT:
        if '<' not in o: s = s.replace(o, n.replace('&amp;', '&'))
    s = re.sub(r'\n[^\n]*/services/plumber/(?:drain-repair-and-cleaning|leak-detection-and-repair|fixture-replacement)/[^\n]*', '', s)
    return s
