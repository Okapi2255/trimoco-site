"""Owner-approved pricing for the kitchen and bathroom cost guides (2026-11-29).

Ackeme Williams: "Use bathrooms $27,000 to $50,000 and kitchens $60,000 to $90,000",
"Let them know higher end jobs run higher", "add that board and architect fees are extra",
"Yes, update the cost guide pages". Third-party market figures are removed from these two
guides so no older, conflicting kitchen or bathroom price remains on the site.
Idempotent: every edit is an exact-string or marker-guarded replacement.
"""
import re, json, html

KG = '/guides/kitchen-remodel-cost-manhattan/'
BG = '/guides/bathroom-remodel-cost-nyc/'
FEES = 'Co-op or condo board fees and architect fees are extra.'
TAIL = 'Your price depends on the building, the scope and who supplies materials, and is set in a written estimate after a site visit.'
K_RANGE = 'In Manhattan, kitchens typically run $60,000 to $90,000. Higher-end jobs run higher.'
B_RANGE = 'In Manhattan, bathrooms typically run $27,000 to $50,000. Higher-end jobs run higher.'
K_ANSWER = f'{K_RANGE} {FEES} {TAIL}'
B_ANSWER = f'{B_RANGE} {FEES} {TAIL}'

META = {
    KG: ('Kitchen Remodel Cost in Manhattan (2026) | Trimoco',
         'Manhattan kitchens typically run $60,000 to $90,000; higher-end jobs run higher. Board and architect fees are extra. See what moves the cost.',
         'Kitchen Remodel Cost in Manhattan (2026): Refresh vs Gut'),
    BG: ('Bathroom Remodel Cost in Manhattan (2026) | Trimoco',
         'Manhattan bathrooms typically run $27,000 to $50,000; higher-end jobs run higher. Board and architect fees are extra. See what moves the cost.',
         'Bathroom Remodel Cost in NYC (2026): Scope Tiers That Matter'),
}
FAQ = {
    KG: [('How much does a kitchen remodel cost in Manhattan?', K_ANSWER),
         ('Are co-op board and architect fees included?', FEES.replace(' are extra.', ' are not included. They are extra.')),
         ('Do you remodel kitchens outside Manhattan?', 'Yes. We also remodel kitchens in Brooklyn, Queens, Long Island, and the Hamptons. We price those kitchens after a site visit, in a written estimate.')],
    BG: [('How much does a bathroom remodel cost in Manhattan?', B_ANSWER),
         ('How much does a bathroom remodel cost on Long Island?', 'We price Long Island bathrooms after a site visit, in a written estimate. The Manhattan range on this page is for Manhattan apartments.'),
         ('What is the biggest way to control bathroom renovation cost?', 'Keep fixtures on the existing wet wall. Moving fixtures to a new wall adds plumbing work and board review, and it usually costs more.')],
}

# link text used across the site for these two guides
LINK_TEXT = {
    'kitchen remodel cost in Manhattan, with cited market averages for Brooklyn, Long Island, and the Hamptons': 'kitchen remodel cost in Manhattan, with Trimoco&#39;s typical Manhattan range',
    'Manhattan kitchen remodel cost, with published market averages for Brooklyn, Long Island, and the Hamptons': 'Manhattan kitchen remodel cost, with Trimoco&#39;s typical Manhattan range',
    'Manhattan kitchen remodel cost: tiers plus Brooklyn, Long Island, and Hamptons averages': 'Manhattan kitchen remodel cost: tiers and typical Manhattan pricing',
    'bathroom remodel cost in NYC, with cited market averages by scope': 'bathroom remodel cost in NYC, with Trimoco&#39;s typical Manhattan range',
    'NYC bathroom remodel cost, with published market averages by scope': 'NYC bathroom remodel cost, with Trimoco&#39;s typical Manhattan range',
    'NYC bathroom remodel cost: scope tiers plus Manhattan and Long Island averages': 'NYC bathroom remodel cost: scope tiers and typical Manhattan pricing',
}
INDEX_CARD = {
    'Published market averages for Manhattan kitchen remodels, with comparisons for Brooklyn, Long Island, and the Hamptons.':
        'Typical Manhattan kitchen pricing from Trimoco, refresh vs gut, and what moves the cost.',
    'Public market averages for NYC and Long Island bathroom remodels by scope, plus Trimoco project examples.':
        'Typical Manhattan bathroom pricing from Trimoco, scope tiers, and what moves the cost.',
    'Figures are public market averages, not Trimoco quotes.':
        'The kitchen and bathroom guides show Trimoco&#39;s typical Manhattan pricing; the other guides cite public market averages, not Trimoco quotes.',
}
LLMS = {
    'Published market averages for Manhattan kitchen remodels, with comparisons for Brooklyn, Long Island, and the Hamptons.':
        'Trimoco\'s typical Manhattan kitchen pricing ($60,000 to $90,000; higher-end jobs run higher; co-op or condo board fees and architect fees are extra), refresh vs gut, and what moves the cost.',
    'Public market averages for NYC and Long Island bathroom remodels by scope, plus Trimoco project examples.':
        'Trimoco\'s typical Manhattan bathroom pricing ($27,000 to $50,000; higher-end jobs run higher; co-op or condo board fees and architect fees are extra), scope tiers, and what moves the cost.',
}


def _cid(t):
    m = re.search(r'<div class="prose-legal guide"( data-astro-cid-\w+)>', t)
    return m.group(1) if m else ''


def _p(c, body, cls=None):
    return f'<p{" class=%s" % chr(34) + cls + chr(34) if cls else ""}{c}>{body}</p>'


def _sub_once(t, pattern, repl, label, log):
    t2, n = re.subn(pattern, lambda m: repl, t, count=1, flags=re.S)
    if n: log.append(label)
    return t2


def _faq_html(c, items):
    out = [f'<h2{c}>FAQ</h2>']
    for q, a in items:
        a_html = html.escape(a, quote=False).replace('$60,000 to $90,000', f'<strong{c}>$60,000 to $90,000</strong>').replace('$27,000 to $50,000', f'<strong{c}>$27,000 to $50,000</strong>')
        out.append(f'<h3{c}>{html.escape(q, quote=False)}</h3>')
        out.append(f'<p{c}>{a_html}</p>')
    return '\n'.join(out) + '\n\n'


def _jsonld(t, page, log):
    title, desc, headline = META[page]
    def fix(m):
        try: o = json.loads(m.group(1))
        except Exception: return m.group(0)
        ch = False
        if o.get('@type') == 'Article':
            if o.get('headline') != headline: o['headline'] = headline; ch = True
            if o.get('description') != desc: o['description'] = desc; ch = True
            if o.get('dateModified') != '2026-11-29': o['dateModified'] = '2026-11-29'; ch = True
        if o.get('@type') == 'FAQPage':
            want = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ[page]]
            if o.get('mainEntity') != want: o['mainEntity'] = want; ch = True
        if not ch: return m.group(0)
        log.append('JSON-LD Article/FAQ updated to owner pricing')
        return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>'
    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix, t, flags=re.S)


def _common(t, page, c, rng, noun, log):
    # byline
    t = _sub_once(t, r'<p class="text-sm text-text-muted"( data-astro-cid-\w+)>Published November 12, 2026 · Market averages from public sources, not Trimoco quotes</p>',
                  f'<p class="text-sm text-text-muted"{c}>Published November 12, 2026 · Updated November 29, 2026 · Typical Manhattan pricing from Trimoco</p>', 'byline', log)
    # lead + note
    lead_new = (f'<p class="lead"{c} data-fix-brief="owner-pricing">{rng.replace(rng[rng.index("$"):rng.index(". ")], "<strong" + c + ">" + rng[rng.index("$"):rng.index(". ")] + "</strong>")} '
                f'{FEES} {TAIL} ' + ('This guide breaks kitchens into three practical tiers and shows what typically moves a project up or down the range before you book an onsite estimate.'
                                     if noun == 'kitchens' else
                                     'This guide starts with scope—refresh, update, gut, or relocate—and explains why keeping the wet wall is usually the biggest way to control the number.') + '</p>')
    if 'data-fix-brief="owner-pricing"' not in t:
        t = _sub_once(t, r'<p class="lead"( data-astro-cid-\w+)>.*?</p>', lead_new, 'lead -> owner pricing', log)
    note_new = (f'<div class="note"{c}><strong{c}>About this range.</strong> It is Trimoco&#39;s typical pricing for {noun} in Manhattan apartments. '
                f'Outside Manhattan, we price {noun} after a site visit, in a written estimate.</div>')
    t = _sub_once(t, r'<div class="note"( data-astro-cid-\w+)><strong( data-astro-cid-\w+)>How to read the numbers on this page\.</strong>.*?</div>', note_new, 'note', log)
    # closing line + source line
    t = t.replace('We give a number after an onsite walkthrough, not from the averages on this page.', 'We confirm your price in a written estimate after a site visit.')
    t = _sub_once(t, r'<p class="src"( data-astro-cid-\w+)>Prices and ranges on this page come from the public sources linked above.*?</p>',
                  f'<p class="src"{c}>The price range on this page is Trimoco&#39;s typical Manhattan pricing as of November 2026. It is not a quote or an offer; your price is set in a written estimate after a site visit.</p>', 'source line', log)
    # FAQ (visible)
    i = t.find(f'<h2{c}>FAQ</h2>'); j = t.find(f'<h2{c}>Related Trimoco pages</h2>')
    if i > 0 and j > i:
        new = _faq_html(c, FAQ[page])
        if t[i:j] != new: t = t[:i] + new + t[j:]; log.append('visible FAQ')
    return t


def _remove_section(t, start_h2, end_h2, c, log):
    i = t.find(f'<h2{c}>{start_h2}</h2>'); j = t.find(f'<h2{c}>{end_h2}</h2>')
    if i > 0 and j > i: t = t[:i] + t[j:]; log.append('removed section: ' + start_h2)
    return t


def _replace_p(t, h3, body, c, log):
    pat = re.compile(r'(<h3' + re.escape(c) + '>' + re.escape(h3) + r'</h3>\s*)<p' + re.escape(c) + r'>(.*?)</p>', re.S)
    m = pat.search(t)
    if m and m.group(2) != body:
        t = t[:m.start()] + m.group(1) + f'<p{c}>{body}</p>' + t[m.end():]; log.append('tier: ' + h3)
    return t


def kitchen(t, c, log):
    t = _common(t, KG, c, K_RANGE, 'kitchens', log)
    t = t.replace('Most of the public guides we reviewed sort kitchen work into a refresh, a mid-range remodel, and a gut that moves plumbing or gas.',
                  'Kitchen work usually falls into a refresh, a mid-range remodel, or a gut that moves plumbing or gas.')
    t = _replace_p(t, 'Same-layout refresh', 'A same-layout refresh keeps the kitchen in its current footprint and leaves the wet wall alone. Cabinets, doors, counters, appliances, lighting, and backsplash can all change; gas lines, drains, and stack locations generally stay put. Because the plumbing does not move, board review and Department of Buildings filings are often simpler than they are for a layout change.', c, log)
    t = _replace_p(t, 'Mid remodel', 'A mid remodel still keeps the kitchen where it is, but it goes further than a cosmetic update. New cabinetry, stone counters, appliances, and lighting are typical, and electrical or plumbing work at the existing fixtures is common. It is not a full gut, and it is not a like-for-like appliance swap.', c, log)
    t = _replace_p(t, 'Gut with plumbing or gas moves', f'A gut kitchen takes the room down to the studs and may relocate plumbing, gas, or electrical lines. Custom cabinetry, a new layout, and high-end finishes are what push a kitchen toward the top of the range, and higher-end jobs run higher. Moving lines usually adds board scrutiny, a Department of Buildings filing, and longer lead times on cabinetry before demolition can start. If you are opening walls throughout the apartment, not only the kitchen, see our separate guide to <a href="/guides/nyc-gut-renovation-cost/"{c}>NYC gut renovation cost</a>.', c, log)
    t = t.replace('The next section shows how published averages differ by location; it does not assign a Trimoco price to any tier.',
                  'We confirm the scope on a site visit and put the price in a written estimate.')
    t = _remove_section(t, 'Market averages by location', 'What actually drives the number', c, log)
    t = re.sub(r'<p' + re.escape(c) + r'>The published bands above are wide because.*?</p>',
               lambda m: f'<p{c}>The range is wide because the work inside a “kitchen remodel” can be very different. These are the items that most often move a Manhattan kitchen up or down the range.</p>', t, count=1, flags=re.S)
    t = t.replace('This is the line competing kitchen guides most often treat as the largest cost.', 'Cabinetry is often the largest single cost.')
    t = t.replace('can land at opposite ends of a published band.', 'can land at opposite ends of the range.')
    return t


BATH_LI = {
    'Keeping the wet wall—or not.': 'This is the biggest lever. A same-layout gut and a relocate can look similar on a mood board and land at very different prices, before the extra board work that comes with moving fixtures. See our <a href="/services/plumber/plumbing-installation/"{c}>plumbing installation</a> page for the trade scope.',
    'Waterproofing and a flood test.': 'A new shower or a gutted bath needs a proper waterproofing system and a flood test before tile goes down. Skipping this line is one of the more expensive ways to save money on paper. Failed waterproofing is also the kind of problem boards remember when the apartment below takes on water.',
    'Tile pattern and labor.': 'Material cost is only part of the tile line; the pattern, not just the material, is what usually moves it. Small mosaics, herringbone, niches, and schluter details take more labor than a straightforward field tile. For the trade itself, see our <a href="/services/general-contractor/tile-installation/"{c}>tile installation</a> page.',
    'Vanity and glass.': 'A stock vanity and a standard shower door are not the same bid as a custom vanity, stone top, and frameless glass. These finishes are a common reason two “mid-range” baths sit at opposite ends of the range.',
    'Electrical: GFCI and exhaust.': 'A modern bath needs GFCI protection and a working exhaust fan, and older apartments often need both brought up to current practice when the room is opened. That work is easy to overlook in a finish-only budget.',
}


def bathroom(t, c, log):
    t = _common(t, BG, c, B_RANGE, 'bathrooms', log)
    t = t.replace('you are in relocate territory, with a different cost band and a harder board conversation.', 'you are in relocate territory, which usually costs more and means a harder board conversation.')
    t = _replace_p(t, 'Cosmetic refresh', 'A refresh updates visible finishes and fixtures without opening the room to the studs or moving drains.', c, log)
    t = _replace_p(t, 'Full update, fixtures in place', 'An update goes further than a refresh—new fixtures, tile, and often a vanity or glass—while leaving the toilet, shower, and sink where they are.', c, log)
    t = _replace_p(t, 'Full gut, same layout', 'A same-layout gut takes the bathroom down to the substrate, replaces waterproofing, and rebuilds finishes on the existing wet wall.', c, log)
    t = _replace_p(t, 'Gut with fixture relocation', f'Moving a drain, shower, or toilet off the existing wet wall is its own tier, and it adds plumbing work and board review. In a co-op or condo, a relocate also runs into wet-over-dry rules: many buildings will not allow a bathroom, or a relocated shower or toilet, over a dry room in the apartment below. If you are opening the entire apartment, not just the bath, see our guide to <a href="/guides/nyc-gut-renovation-cost/"{c}>NYC gut renovation cost</a>.', c, log)
    t = _remove_section(t, 'Market average costs by location', 'Line items that move the number', c, log)
    t = re.sub(r'<p' + re.escape(c) + r'>Inside any of those bands, a handful of line items.*?</p>',
               lambda m: f'<p{c}>Inside the range, a handful of line items tend to move a bid more than the rest.</p>', t, count=1, flags=re.S)
    for head, body in BATH_LI.items():
        pat = re.compile(r'<li' + re.escape(c) + r'><strong' + re.escape(c) + '>' + re.escape(head) + r'</strong>(.*?)</li>', re.S)
        m = pat.search(t); want = ' ' + body.format(c=c)
        if m and m.group(1) != want:
            t = t[:m.start()] + f'<li{c}><strong{c}>{head}</strong>{want}</li>' + t[m.end():]; log.append('line item: ' + head)
    return t


def apply(t, page, set_meta):
    log = []
    if page in (KG, BG):
        c = _cid(t)
        t = (kitchen if page == KG else bathroom)(t, c, log)
        title, desc, _ = META[page]
        t = set_meta(t, page, title, desc)
        t = _jsonld(t, page, log)
    for o, n in LINK_TEXT.items():
        if o in t: t = t.replace(o, n); log.append('guide link text')
    if page == '/guides/':
        for o, n in INDEX_CARD.items():
            if o in t: t = t.replace(o, n); log.append('guides index card text')
    return t, log


def fix_llms(s):
    for o, n in LLMS.items(): s = s.replace(o, n)
    return s
