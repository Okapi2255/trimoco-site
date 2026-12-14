#!/usr/bin/env python3
"""Fix brief 2026-11-29 (Claude audit) applied to the static site in public/.
Idempotent: safe to re-run (e.g. after rebasing onto newer daily review commits).
PREVIEW ONLY until Ackeme approves publishing in his own words."""
import re, json, glob, os, html, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import cost_guides_2026_11_29 as cost_guides
from project_scopes import apply_scope, SCOPE as PROJECT_SCOPES, dedupe_projects_index
import owner_round2_2026_11_29 as round2
PUB = ROOT + '/public'
BASE = 'https://www.trimoco.com'
GBP = 'https://www.google.com/maps/place/?q=place_id:ChIJ__8beJpkwokRkhfKdrDJYuM'
HOUZZ = 'https://www.houzz.com/pro/trimoco'
HOUZZ_REVIEW = 'https://www.houzz.com/writeReview/cmd=r/n=trimoco'
GOOGLE_REVIEW = 'https://search.google.com/local/writereview?placeid=ChIJ__8beJpkwokRkhfKdrDJYuM'
REVIEWS_URL = 'https://www.google.com/maps/place/?q=place_id:ChIJ__8beJpkwokRkhfKdrDJYuM'
LOG = {}
def note(page, what):
    LOG.setdefault(page, []).append(what)

def esc(s): return html.escape(s, quote=True).replace('&#x27;', '&#39;')
def rep(t, old, new, page=None, label=None, count=-1):
    """Replace raw, HTML-escaped and JSON-escaped variants."""
    n = 0
    variants = {(old, new), (esc(old), esc(new)), (json.dumps(old)[1:-1], json.dumps(new)[1:-1]),
                (old.replace("'", '&#39;'), new.replace("'", '&#39;'))}
    for o, w in variants:
        if o and o in t and o != w:
            n += t.count(o); t = t.replace(o, w) if count < 0 else t.replace(o, w, count)
    if n and page: note(page, label or f'replaced "{old[:50]}"')
    return t

def rel(f): return '/' + os.path.relpath(f, PUB).replace('index.html', '').replace('\\', '/')

# ---------------------------------------------------------------- projects data
PROJECT_LOC = {  # owner-confirmed Nov 2, 2026 (build/projects.py); street numbers never published
 'west-village-marble-kitchen-bathroom-renovation': 'West Village, Manhattan',
 'upper-west-side-west-end-avenue-kitchen-renovation': 'Upper West Side, Manhattan',
 'chelsea-manhattan-kitchen-cabinetry-backsplash': 'Chelsea, Manhattan',
 'chelsea-manhattan-green-kitchen-cabinetry': 'Chelsea, Manhattan',
 'manhattan-blue-kitchen-custom-cabinetry': 'Manhattan, NY',
 'soho-manhattan-bathroom-walk-in-shower': 'SoHo, Manhattan',
 '90th-street-manhattan-bathroom-tile-renovation': '90th Street, Manhattan',
 'astoria-queens-bathroom-renovation': 'Astoria, Queens',
 'chelsea-manhattan-bathroom-renovation': 'Chelsea, Manhattan',
 'chelsea-manhattan-radiator-cover': 'Chelsea, Manhattan',
 'chelsea-manhattan-double-closet-doors': 'Chelsea, Manhattan',
 'hells-kitchen-manhattan-modern-kitchen-renovation': "Hell's Kitchen, Manhattan",
 'upper-west-side-contemporary-kitchen-custom-cabinetry': 'Upper West Side, Manhattan',
 'lindenhurst-ny-modern-kitchen-custom-cabinetry': 'Lindenhurst, NY',
}
def build_projects():
    groups = json.load(open(ROOT + '/build/project-groups.json'))
    out = []
    for g in groups:
        slug = g['slug']; f = f'{PUB}/projects/{slug}/index.html'
        t = open(f).read()
        desc = None
        for m0 in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
            o0 = json.loads(m0.group(1))
            if o0.get('@type') == 'ImageGallery': desc = o0.get('description')
        desc = desc or html.unescape(re.search(r'<meta name="description" content="([^"]*)"', t).group(1))
        title = html.unescape(re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S).group(1))
        title = re.sub(r'<[^>]+>', '', title).strip()
        photos = []
        for p in g['photos']:
            m = re.search(r'<img [^>]*src="/images/projects/(?:thumbs/)?' + re.escape(p) + r'"[^>]*>', t)
            alt = html.unescape(re.search(r'alt="([^"]*)"', m.group(0)).group(1)) if m else ''
            photos.append({'file': '/images/projects/' + p, 'thumb': '/images/projects/thumbs/' + p, 'alt': alt})
        for extra in sorted(set(re.findall(r'/images/projects/(chelsea-bath-finished-0\d[^"\s]*?\.webp)', t))) if slug == 'chelsea-manhattan-bathroom-renovation' else []:
            m = re.search(r'<img [^>]*src="/images/projects/(?:thumbs/)?' + re.escape(extra) + r'"[^>]*>', t)
            alt = html.unescape(re.search(r'alt="([^"]*)"', m.group(0)).group(1)) if m else ''
            photos.append({'file': '/images/projects/' + extra, 'thumb': '/images/projects/thumbs/' + extra, 'alt': alt})
        out.append({'id': slug, 'title': title, 'neighborhood': PROJECT_LOC[slug],
                    'location_status': 'owner-confirmed 2026-11-02; reconfirm (fix brief 2026-11-29 OPEN QUESTION 1)',
                    'type': 'residential apartment' if 'Manhattan' in PROJECT_LOC[slug] else 'residential',
                    'url': f'/projects/{slug}/', 'description': desc, 'photos': photos})
    return out
ALT_FIX = {  # project-page alt text did not match the photo (checked visually 2026-11-29)
 'west-village-bedroom-blue-gray-walls.webp': 'Bedroom with blue-gray painted walls, a white ceiling and a ceiling fan above a patterned rug, West Village, Manhattan',
 'soho-empty-room-white-walls-wood-floor.webp': 'Empty apartment room with smooth white walls, light wood floors and a row of windows, SoHo, Manhattan',
}
PROJECTS = build_projects()
for _p in PROJECTS:
    for _ph in _p['photos']:
        _fn = os.path.basename(_ph['file'])
        if _fn in ALT_FIX: _ph['alt'] = ALT_FIX[_fn]
CANON_ALT = {}
for p in PROJECTS:
    for ph in p['photos']:
        if ph['alt']: CANON_ALT[os.path.basename(ph['file'])] = ph['alt']

# ---------------------------------------------------------------- titles / descriptions
TITLES = {
 '/': ('Kitchen & Bathroom Renovation | Long Island & NYC | Trimoco',
       'Kitchen, bath and full-gut renovations for NYC apartments and Long Island homes. NYC-licensed (#2114773-DCA), insured. Free estimates: (516) 787-1045.'),
 '/services/general-contractor/': ('General Contractor for NYC & Long Island | Trimoco LLC',
       'Kitchen, bathroom, gut and co-op renovations in Manhattan, Brooklyn, Queens, Long Island and the Hamptons. NYC HIC #2114773-DCA. Call (516) 787-1045.'),
 '/services/electrician/': ('Electrical Work for Renovations | Trimoco LLC',
       'Wiring, panel upgrades and lighting for kitchen, bath and gut renovations in NYC and Long Island, with a licensed electrician on staff. (516) 787-1045.'),
 '/services/plumber/': ('Plumbing for Renovations | Trimoco LLC',
       'Plumbing installation, fixtures, sinks and faucets for kitchen, bathroom and gut renovations in NYC and Long Island. Free estimates: (516) 787-1045.'),
 '/services/carpenter/': ('Carpentry, Cabinets & Millwork | Trimoco LLC',
       'Custom cabinet installation, trim and molding, built-ins, framing and drywall for NYC apartments and Long Island homes. Free estimates: (516) 787-1045.'),
 '/services/general-contractor/custom-home-construction/': ('Custom Homes & Ground-Up Builds | Trimoco LLC',
       'Ground-up custom homes, additions and whole-home builds managed by Trimoco LLC of Farmingdale, NY, from permits to final inspection. Call (516) 787-1045.'),
 '/services/general-contractor/co-op-condo-renovation/': ('Co-op & Condo Renovation in Manhattan | Trimoco LLC', None),
 '/areas/east-hampton/': ('East Hampton Kitchen & Bath Renovation | Trimoco LLC', None),
 '/areas/chelsea-manhattan/': ('Chelsea, Manhattan Apartment Renovation | Trimoco LLC', None),
 '/about/': ('About Trimoco LLC | Farmingdale, NY Renovation Contractor',
       'Trimoco LLC was founded in 2021 by Ackeme Williams in Farmingdale, NY: a crew of 9 doing kitchens, bathrooms and gut renovations. NYC HIC #2114773-DCA.'),
 '/contact/': ('Contact Trimoco LLC | Free Renovation Estimates',
       'Call (516) 787-1045 or email info@trimoco.com for a free estimate. Trimoco LLC, Farmingdale, NY 11735. Mon to Sat 8 AM to 6 PM.'),
 '/services/plumber/drain-repair-and-cleaning/': ('Drain Repair & Cleaning | Trimoco LLC', None),
 '/services/plumber/leak-detection-and-repair/': ('Leak Detection & Repair | Trimoco LLC', None),
 '/services/plumber/fixture-replacement/': ('Plumbing Fixture Replacement | Trimoco LLC', None),
 '/services/plumber/sink-and-faucet-installation/': ('Sink & Faucet Installation | Trimoco LLC', None),
 '/services/general-contractor/roofing/': ('Roofing | Trimoco LLC', None),
 '/terms/': ('Terms and Conditions | Trimoco LLC', 'Terms and conditions for using trimoco.com and requesting estimates from Trimoco LLC, a home improvement contractor in Farmingdale, NY.'),
 '/privacy/': ('Privacy Policy | Trimoco LLC', 'How Trimoco LLC collects, uses and protects the information you share through trimoco.com, our estimate form and text messages.'),
}
H1 = {
 '/': ('Expert <span class="capitalize">General Contractor</span> Serving <span class="capitalize">NYC &amp; Long Island</span>',
       'Kitchen &amp; Bathroom Renovation Contractor, Long Island &amp; NYC'),
}
NOINDEX = {  # brief P1-4 (small-repair pages) + roofing not confirmed by owner
 '/services/plumber/drain-repair-and-cleaning/', '/services/plumber/leak-detection-and-repair/',
 '/services/plumber/fixture-replacement/', '/services/general-contractor/roofing/'}

AREA_SERVED = {  # Service schema areaServed per area page
 '/areas/manhattan-ny/': [('City', 'Manhattan, New York, NY')],
 '/areas/chelsea-manhattan/': [('Place', 'Chelsea, Manhattan, New York, NY')],
 '/areas/brooklyn-ny/': [('City', 'Brooklyn, NY')],
 '/areas/queens-ny/': [('City', 'Queens, NY')],
 '/areas/bronx-ny/': [('City', 'Bronx, NY')],
 '/areas/long-island-ny/': [('AdministrativeArea', 'Nassau County, NY'), ('AdministrativeArea', 'Suffolk County, NY')],
 '/areas/hamptons/': [('Place', 'The Hamptons, NY')],
 '/areas/east-hampton/': [('City', 'East Hampton, NY')],
 '/areas/westhampton/': [('City', 'Westhampton, NY'), ('City', 'Westhampton Beach, NY')],
}

OG = {  # page -> (photo, headline)
 '/': ('west-village-kitchen-herringbone-floor.webp', 'Kitchen & Bathroom Renovation, Long Island & NYC'),
 '/services/general-contractor/': ('upper-west-side-kitchen-cream-cabinets-quartz.webp', 'General Contractor for NYC & Long Island'),
 '/services/carpenter/': ('chelsea-sage-green-kitchen-cabinets.webp', 'Carpentry, Cabinets & Millwork'),
 '/services/electrician/': ('drive_1ljl2yzHiZW1qX4F5XD9Y--q_eGMN3jSq.webp', 'Electrical Work for Renovations'),
 '/services/plumber/': ('soho-bathroom-white-tile-glass-shower.webp', 'Plumbing for Renovations'),
 '/areas/manhattan-ny/': ('west-village-kitchen-herringbone-floor.webp', 'Manhattan Co-op & Condo Renovations'),
 '/areas/brooklyn-ny/': ('drive_1OuMNo5OrZjkSfPs9jxCa3vX2uHsYiez1.webp', 'Renovation Contractor for Brooklyn'),
 '/areas/queens-ny/': ('astoria-bathroom-subway-tile-floor-wood-vanity.webp', 'Renovation Contractor for Queens'),
 '/areas/bronx-ny/': ('90th-street-bathroom-hexagon-accent-wall.webp', 'Renovation Contractor for the Bronx'),
 '/areas/long-island-ny/': ('lindenhurst-kitchen-white-cabinets-marble-island.webp', 'Long Island & Nassau County Renovations'),
 '/areas/hamptons/': ('drive_1JjgHovbDou6afOqh8Ki9CRiOEZ1WLDE_.webp', 'Hamptons Second-Home Renovations'),
 '/areas/east-hampton/': ('chelsea-kitchen-gray-cabinets-subway-tile.webp', 'East Hampton Kitchen & Bath Renovation'),
 '/areas/westhampton/': ('manhattan-blue-kitchen-marble-backsplash-wood-island.webp', 'Westhampton & Westhampton Beach Renovations'),
 '/guides/': ('upper-west-side-kitchen-cream-cabinets-quartz.webp', 'Renovation Guides for NYC & Long Island'),
 '/guides/bathroom-remodel-cost-nyc/': ('soho-bathroom-white-tile-glass-shower.webp', 'Bathroom Remodel Cost in NYC'),
 '/guides/electrical-panel-upgrade-cost-manhattan/': ('drive_1OuMNo5OrZjkSfPs9jxCa3vX2uHsYiez1.webp', 'Electrical Panel Upgrade Cost in Manhattan'),
 '/guides/kitchen-remodel-cost-manhattan/': ('west-village-kitchen-herringbone-floor.webp', 'Kitchen Remodel Cost in Manhattan'),
 '/guides/manhattan-apartment-kitchen-2027/': ('drive_1ljl2yzHiZW1qX4F5XD9Y--q_eGMN3jSq.webp', '2027 Manhattan Apartment Kitchen Guide'),
 '/guides/nyc-bathroom-kitchen-remodel-permits/': ('90th-street-bathroom-hexagon-accent-wall.webp', 'NYC Kitchen & Bath Remodel Permits'),
 '/guides/nyc-gut-renovation-cost/': ('chelsea-drywall-metal-ceiling-framing.webp', 'NYC Gut Renovation Cost'),
}
def og_name(page): return 'og-' + (page.strip('/').replace('/', '-') or 'home') + '.jpg'

def make_og():
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    os.makedirs(PUB + '/images/og', exist_ok=True)
    fb = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; fr = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    for page, (photo, head) in OG.items():
        out = PUB + '/images/og/' + og_name(page)
        im = Image.open(PUB + '/images/projects/' + photo).convert('RGB')
        W, H = 1200, 630; s = max(W / im.width, H / im.height)
        im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1))
        l = (im.width - W) // 2; tp = (im.height - H) // 2
        im = im.crop((l, tp, l + W, tp + H))
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        for y in range(H):
            a = int(215 * max(0, (y - H * 0.35) / (H * 0.65)) ** 1.1)
            d.line([(0, y), (W, y)], fill=(18, 16, 12, a))
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); d = ImageDraw.Draw(im)
        size = 64
        while True:
            f = ImageFont.truetype(fb, size)
            words = head.split(); lines = ['']
            for w in words:
                trial = (lines[-1] + ' ' + w).strip()
                if d.textlength(trial, font=f) > W - 120: lines.append(w)
                else: lines[-1] = trial
            if len(lines) <= 2 or size <= 44: break
            size -= 4
        y = H - 80 - len(lines) * (size + 10)
        for ln in lines:
            d.text((60, y), ln, font=f, fill=(255, 255, 255)); y += size + 10
        d.text((60, H - 62), 'Trimoco LLC  ·  Farmingdale, NY  ·  (516) 787-1045', font=ImageFont.truetype(fr, 28), fill=(230, 225, 215))
        im.save(out, quality=84, optimize=True)

NEUTRAL_ALT = {  # trade/service images: not confirmed as Trimoco jobs -> describe only what is visible
 'carpenter.webp': 'Wood kitchen cabinets and island with carpentry tools on the counter',
 'electrician.webp': 'Open electrical panel with circuit breakers recessed in a finished wall',
 'general-contractor.webp': 'Renovation crew working on a residential project',
 'plumber.webp': 'Copper water supply lines, shutoff valves and a black waste stack in an open wall',
 'bathroom-lighting-installation.webp': 'Open electrical boxes with wiring above a bathroom vanity, with tools on the counter',
 'bathroom-renovation.webp': 'Renovated bathroom with new tile, fixtures and a vanity',
 'built-in-shelving-installation.webp': 'Unfinished built-in wood shelving along a wall, with a ladder',
 'custom-cabinet-installation.webp': 'Base kitchen cabinets being installed, with tools and shims on the floor',
 'custom-home-construction.webp': 'Newly built home with a ground-floor entry, seen from the sidewalk',
 'drain-repair-and-cleaning.webp': 'Drain snake and plumbing tools beside an open cast iron drain line',
 'drywall-and-framing.webp': 'Metal stud framing with drywall sheets and joint compound in an open room',
 'electrical-panel-upgrade.webp': 'Electrical panel with labeled circuit breakers, a work lamp and a multimeter',
 'electrical-wiring-installation.webp': 'New electrical cables run through an opened wall, with wire strippers and a tester',
 'fixture-replacement.webp': 'Bathroom sink and faucet with plumbing fittings and tools on the counter',
 'full-gut-renovation.webp': 'Interior stripped to the framing with new electrical rough-in and a concrete subfloor',
 'interior-demolition.webp': 'Room stripped to the framing and brick during interior demolition, with debris bags',
 'kitchen-lighting-installation.webp': 'White kitchen with under-cabinet lights over the counters and an open electrical panel',
 'kitchen-renovation.webp': 'Renovated galley kitchen with new cabinets, countertops and recessed lighting',
 'leak-detection-and-repair.webp': 'Moisture meter and thermal camera on the floor beside a water-damaged wall',
 'outlet-and-switch-installation.webp': 'Wall outlet and light switch with an electrical tester and pliers',
 'plumbing-installation.webp': 'Copper supply lines and red tubing in an opened brick wall, with pipe wrenches',
 'residential-remodeling.webp': 'Open kitchen with updated cabinets, new flooring and a reconfigured layout',
 'sink-and-faucet-installation.webp': 'Stainless kitchen sink with a single-handle faucet under a tile backsplash',
 'trim-and-molding-installation.webp': 'New baseboard and molding along a wall, with carpentry tools on the floor',
}

# ---------------------------------------------------------------- shared snippets
BOILER_OLD = [
 'Trimoco LLC is a full-service general contractor based in Farmingdale, NY, specializing in kitchen and bathroom renovations, whole-home gut jobs, and all trades from electrical to roofing. A licensed electrician is on staff. We serve Manhattan, Brooklyn, Queens, the Bronx, Long Island, and the Hamptons.',
 'Trimoco LLC is a full-service general contractor based in Farmingdale, NY, specializing in kitchen and bathroom renovations, whole-home gut jobs, and all trades from electrical to roofing. A licensed electrician is on staff. We serve Manhattan, Brooklyn, Queens, Long Island, and the Hamptons.',
 'Trimoco LLC is a full-service general contractor based in Farmingdale, NY, specializing in kitchen and bathroom renovations, whole-home gut jobs, and all trades from electrical to roofing. We serve Manhattan, Brooklyn, Queens, Long Island, and the Hamptons.',
 'Trimoco LLC is a full-service general contractor based in Farmingdale, NY, specializing in kitchen and bathroom renovations, whole-home gut jobs, and all trades from electrical to roofing. We serve Manhattan, Brooklyn, Queens, the Bronx, Long Island, and the Hamptons.',
]
BOILER_NEW = 'Trimoco LLC is a general contractor based in Farmingdale, NY, specializing in kitchen and bathroom renovations and whole-home gut jobs across Manhattan, Brooklyn, Queens, Long Island, and the Hamptons.'
BOILER_NEW_E = BOILER_NEW + ' A licensed electrician is on staff.'

PERMITS_A = 'Yes. We file and manage permits and inspections. For co-ops and condos, we prepare the alteration agreement documents your board requires and provide a certificate of insurance.'
PROCESS_NOTE_OLD = 'We pull all required permits and handle site cleanup. You stay informed at every stage and approve the work before we move forward.'
PROCESS_NOTE_NEW = 'We file and manage permits and inspections, and for co-ops and condos we prepare the alteration agreement documents your board requires and provide a certificate of insurance. You stay informed at every stage and approve the work before we move forward.'

FAQ_SWAPS = {  # (page or None for all) -> list of (old Q, old A or None, new Q, new A)
 '/areas/manhattan-ny/': [
   ('What types of renovation projects do you handle in Brooklyn and Queens?', None,
    'What types of renovation projects do you handle in Manhattan?',
    'Kitchen renovations, bathroom remodels, full gut renovations, co-op and condo renovations and custom carpentry in Manhattan apartments. We manage the job from demolition through final finishes.'),
   ('Do you work on Long Island and Manhattan properties?', None,
    'Do you work in Manhattan co-ops and condos?', PERMITS_A),
 ],
 '/services/electrician/': [
   ('Do you upgrade electrical panels in Brooklyn and Queens homes?', None,
    'Do you upgrade electrical panels?', None),
 ],
 '/services/carpenter/': [
   ('What carpentry services do you offer in Brooklyn and Long Island?', None,
    'What carpentry services do you offer?', None),
 ],
 '/services/plumber/': [
   ('Do you repair leaks and fix plumbing problems in Long Island homes?', None,
    'Do you handle plumbing during a renovation?', None),
 ],
}

SMS_BOX = ('<label class="grid grid-cols-[1.125rem_1fr] gap-3 items-start cursor-pointer select-none" data-sms-consent data-astro-cid-5cazves2>'
           '<span class="consent-box relative inline-flex items-center justify-center mt-0.5" data-astro-cid-5cazves2>'
           '<input type="checkbox" name="sms_consent" value="yes" class="consent-checkbox appearance-none w-[1.125rem] h-[1.125rem] rounded-[4px] border border-border-strong cursor-pointer" data-astro-cid-5cazves2>'
           '<svg aria-hidden="true" class="consent-check pointer-events-none absolute w-3 h-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg></span>'
           '<span class="text-xs leading-snug {muted}" data-astro-cid-5cazves2>Optional: text me about my estimate at the number above. Message and data rates may apply. Reply STOP to opt out. See our <a href="/privacy/" target="_blank" rel="noopener noreferrer" class="underline" data-astro-cid-5cazves2>Privacy Policy</a>.</span></label>')

def extra_fields(prefix, dark):
    cls = 'form-input form-input-dark' if dark else 'form-input'
    lab = 'form-label text-text-on-dark' if dark else 'form-label'
    def sel(name, label, opts):
        o = ''.join(f'<option value="{esc(x)}">{esc(x)}</option>' for x in opts)
        return (f'<div class="flex flex-col" data-astro-cid-5cazves2> <label class="{lab}" for="{prefix}-{name}" data-astro-cid-5cazves2>{label}</label>'
                f'<select class="{cls}" id="{prefix}-{name}" name="{name}" data-astro-cid-5cazves2><option value="">Choose one</option>{o}</select></div>')
    return ('<div class="flex flex-col" data-extra-fields data-astro-cid-5cazves2> <label class="' + lab + f'" for="{prefix}-email" data-astro-cid-5cazves2>Email <span class="text-xs opacity-70">(optional)</span></label>'
            f'<input class="{cls}" type="email" id="{prefix}-email" name="email" autocomplete="email" placeholder="you@example.com" data-astro-cid-5cazves2></div>'
            '<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(7.5rem,1fr));gap:0.75rem" data-astro-cid-5cazves2>'
            + sel('project_type', 'Project type', ['Kitchen', 'Bathroom', 'Full gut renovation', 'Other'])
            + sel('building_type', 'Building type', ['Co-op', 'Condo', 'House', 'Other'])
            + sel('timeline', 'Timeline', ['As soon as possible', '1 to 3 months', '3 to 6 months', 'Just planning'])
            + '</div>')

NAV_COOP_DESK = '<li data-astro-cid-3ef6ksr2> <a href="/services/general-contractor/co-op-condo-renovation/" style="white-space:nowrap" class="flex items-center gap-1 px-4 py-2 text-base font-[900] rounded-md transition-colors duration-150 no-underline hover:text-accent hover:bg-accent-light text-text-secondary" data-astro-cid-3ef6ksr2>\nCo-op &amp; Condo\n</a> </li>'

TAIL = ('Your price depends on the building, the scope and who supplies materials, and is set in a written estimate after a site visit.')
PRICE_BLOCK = {  # owner's own words: "bathrooms start at 27000 and kitchen start at $60000"
 '/services/general-contractor/kitchen-renovation/': ('kitchen',
   '<p class="m-0">In Manhattan, kitchens typically run <strong>$60,000 to $90,000</strong>. Higher-end jobs run higher. Co-op or condo board fees and architect fees are extra. ' + TAIL + '</p>'),
 '/services/general-contractor/bathroom-renovation/': ('bathroom',
   '<p class="m-0">In Manhattan, bathrooms typically run <strong>$27,000 to $50,000</strong>. Higher-end jobs run higher. Co-op or condo board fees and architect fees are extra. ' + TAIL + '</p>'),
 # full gut: no price block (hidden)
}
def price_html(body):
    return ('<section class="section-pad" data-fix-brief="price-ranges" aria-labelledby="price-range-heading"><div class="container-site" style="max-width:48rem">'
            '<span class="section-label">Pricing</span><h2 id="price-range-heading" class="text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-4">Typical Manhattan pricing</h2>'
            f'<div class="text-[1.0625rem] text-text-secondary leading-[1.65]">{body}</div></div></section>')

LICENSE_BLOCK = ('<section class="section-pad bg-bg-warm" data-fix-brief="licensed-insured" aria-labelledby="licensed-heading"><div class="container-site" style="max-width:48rem">'
  '<span class="section-label">Licensed and insured</span><h2 id="licensed-heading" class="text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-4">Licensed and insured</h2>'
  '<ul class="text-[1.0625rem] text-text-secondary leading-[1.65] flex flex-col gap-2" style="list-style:disc;padding-left:1.25rem">'
  '<li>NYC Department of Consumer and Worker Protection Home Improvement Contractor License #2114773-DCA</li>'
  '<li>Workers&#39; compensation insurance for our crew of 9</li>'
  '<li>A licensed electrician on staff</li>'
  '<li>Trimoco&#39;s contracts include a 1-year warranty.</li>'
  '<li>Certificate of insurance available on request.</li></ul></div></section>')

def fix_jsonld(t, page):
    def fix(m):
        raw = m.group(1)
        try: o = json.loads(raw)
        except Exception: return m.group(0)
        ch = False
        def walk(x):
            nonlocal ch
            if isinstance(x, dict):
                ty = str(x.get('@type'))
                if 'LocalBusiness' in ty:
                    if x.get('description') != (BOILER_NEW_E):
                        x['description'] = BOILER_NEW_E; ch = True
                    a = x.get('areaServed', [])
                    a2 = [z for z in a if not (isinstance(z, dict) and z.get('name') == 'Farmingdale, NY')]
                    if a2 != a: x['areaServed'] = a2; ch = True
                    if x.get('foundingDate') != '2021': x['foundingDate'] = '2021'; ch = True
                    fd = {'@type': 'Person', 'name': 'Ackeme Williams'}
                    if x.get('founder') != fd: x['founder'] = fd; ch = True
                    sa = x.get('sameAs', [])
                    for u in [GBP]:
                        if u not in sa: sa.append(u); ch = True
                    x['sameAs'] = sa
                    cat = x.get('hasOfferCatalog', {})
                    items = cat.get('itemListElement') if isinstance(cat, dict) else None
                    if items:
                        keep = [i for i in items if 'roof' not in json.dumps(i).lower()]
                        if len(keep) != len(items): cat['itemListElement'] = keep; ch = True
                if ty == 'Service':
                    if page in AREA_SERVED:
                        want = [{'@type': a, 'name': n} for a, n in AREA_SERVED[page]]
                        if x.get('areaServed') != want: x['areaServed'] = want; ch = True
                    pv = {'@id': BASE + '/#business'}
                    if x.get('provider') != pv: x['provider'] = pv; ch = True
                if ty == 'ListItem' and isinstance(x.get('item'), str):
                    u = x['item']
                    if u.startswith(BASE) and not u.endswith('/') and '#' not in u and not re.search(r'\.\w+$', u):
                        x['item'] = u + '/'; ch = True
                if ty == 'FAQPage':
                    for q in x.get('mainEntity', []):
                        if q.get('name') == 'Do you manage permits and inspections?' and q['acceptedAnswer']['text'] != PERMITS_A:
                            q['acceptedAnswer']['text'] = PERMITS_A; ch = True
                for v in x.values(): walk(v)
            elif isinstance(x, list):
                for v in x: walk(v)
        walk(o)
        if not ch: return m.group(0)
        return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>'
    t2 = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix, t, flags=re.S)
    if t2 != t: note(page, 'JSON-LD: one boilerplate, founder/foundingDate, GBP sameAs, no Farmingdale/roofing, Service provider/areaServed, breadcrumb slashes')
    return t2

def set_meta(t, page, title, desc):
    if title:
        t2 = re.sub(r'<title>.*?</title>', '<title>' + esc(title) + '</title>', t, count=1)
        t2 = re.sub(r'(<meta (?:property="og:title"|name="twitter:title") content=")[^"]*(")', lambda m: m.group(1) + esc(title) + m.group(2), t2)
        if t2 != t: note(page, f'title -> {title}'); t = t2
    if desc:
        t2 = re.sub(r'(<meta (?:name="description"|property="og:description"|name="twitter:description") content=")[^"]*(")', lambda m: m.group(1) + esc(desc) + m.group(2), t)
        if t2 != t: note(page, 'meta description rewritten'); t = t2
    return t

def length_fix(t, page):
    m = re.search(r'<title>(.*?)</title>', t, re.S)
    if m:
        ti = html.unescape(m.group(1))
        if len(ti) > 60 and ti.endswith(' | Trimoco LLC'):
            t = set_meta(t, page, ti[:-len(' | Trimoco LLC')] + ' | Trimoco', None)
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    if m and 'noindex' not in t[:6000]:
        d = html.unescape(m.group(1))
        if len(d) > 155:
            cut = d[:155]; i = max(cut.rfind('. '), len(cut) - 1 if cut.endswith('.') else -1)
            if i < 80:
                i = cut.rfind(', '); nd = d[:i] + '.'
            else: nd = d[:i + 1]
            t = set_meta(t, page, None, nd.strip())
    return t

def remove_section_containing(t, marker, page, label):
    i = t.find(marker)
    if i < 0: return t
    s = t.rfind('<section', 0, i); e = t.find('</section>', i)
    if s < 0 or e < 0: return t
    note(page, label)
    return t[:s] + t[e + len('</section>'):]

# ---------------------------------------------------------------- per-file pass

# Owner (2026-11-29, 6:39 PM / 6:40 PM ET): trade photos 1, 2, 9, 10, 13, 14 on the contact sheet are not his jobs.
# Remove every reference (img, CSS background, figure, card media box); no replacement photos.
UNOWNED_PHOTOS = ['categories/carpenter.webp', 'categories/electrician.webp',
                  'services/electrical-panel-upgrade.webp', 'services/electrical-wiring-installation.webp',
                  'services/kitchen-lighting-installation.webp', 'services/leak-detection-and-repair.webp']
UNOWNED_RE = r'/images/(?:' + '|'.join(re.escape(x) for x in UNOWNED_PHOTOS) + r')'

def _elem_bounds(t, start):
    """Return end index of the balanced element whose opening tag starts at `start`."""
    tag = re.match(r'<(\w+)', t[start:]).group(1)
    depth = 0
    for m in re.compile(r'<(/?)' + tag + r'\b[^>]*?(/?)>').finditer(t, start):
        if m.group(1): depth -= 1
        elif not m.group(2): depth += 1
        if depth == 0: return m.end()
    return -1

def drop_unowned_photos(t, page):
    n = 0
    while True:
        m = re.search(r'<img [^>]*src="' + UNOWNED_RE + r'"[^>]*>', t)
        b = re.search(r'<div [^>]*style="background-image: url\(\'' + UNOWNED_RE + r'\'\)"[^>]*></div>', t)
        if b:  # page-header background photo: drop the layer, the dark header stays
            t = t[:b.start()] + t[b.end():]; n += 1; continue
        if not m: break
        i = m.start()
        # pick the smallest wrapper that exists only to hold this photo
        cands = []
        for pat in (r'<a href="/services/[a-z-]+/" class="relative block aspect-\[4/3\]', r'<div class="hidden lg:block relative overflow-hidden rounded-xl aspect-\[3/4\]',
                    r'<div class="relative aspect-\[16/9\] overflow-hidden shrink-0">', r'<figure class="mb-8 overflow-hidden rounded-xl'):
            for w in re.finditer(pat, t[max(0, i - 600):i]):
                cands.append(max(0, i - 600) + w.start())
        start = max(cands) if cands else None
        if start is not None:
            end = _elem_bounds(t, start)
            if end > i:
                wrapper = t[start:end]
                if 'aspect-[3/4]' in wrapper[:200]:  # desktop hero column: make the header single-column
                    hs = t.rfind('<div class="container-site relative z-10 grid grid-cols-1 lg:grid-cols-[1fr_380px]', 0, start)
                    t = t[:start] + t[end:]
                    if hs >= 0: t = t[:hs] + t[hs:].replace('grid grid-cols-1 lg:grid-cols-[1fr_380px] gap-10 lg:gap-14 items-center', 'grid grid-cols-1 gap-10 items-center', 1)
                else:
                    t = t[:start] + t[end:]
                n += 1; continue
        t = t[:i] + t[m.end():]; n += 1  # bare <img>: drop the tag
    t2 = re.sub(r'<meta (?:property="og:image"|name="twitter:image") content="[^"]*' + UNOWNED_RE + r'"[^>]*>', '', t)
    if t2 != t: n += 1; t = t2
    if n: note(page, f'removed {n} reference(s) to owner-rejected trade photos (no replacement)')
    return t

def add_footer_contact(s):
    """Idempotent: add a Contact link beside Guides in the site footer."""
    guides = '<li> <a href="/guides/" class="text-[0.9rem] text-text-footer no-underline transition-colors duration-150 hover:text-accent-light">Guides</a> </li>'
    contact = '<li> <a href="/contact/" class="text-[0.9rem] text-text-footer no-underline transition-colors duration-150 hover:text-accent-light">Contact</a> </li>'
    old = guides + ' </ul>'
    new = guides + ' ' + contact + ' </ul>'
    if 'role="contentinfo"' not in s or old not in s:
        return s
    # Only insert when the footer does not already have this Contact link
    if contact in s:
        return s
    return s.replace(old, new, 1)

def process(f):
    page = rel(f)
    t0 = t = open(f).read()
    # P0-1 template leaks (terms page legal boilerplate)
    t = rep(t, 'governed by the laws of the State of Florida, with venue in Nassau County, Florida', 'governed by the laws of the State of New York, with venue in Nassau County, New York', page, 'Florida -> New York (governing law/venue)')
    t = rep(t, 'permitted under Florida law', 'permitted under New York law', page, 'Florida law -> New York law')
    t = re.sub(r'(?i)recent projects across the panhandle', 'Recent projects', t)
    t = re.sub(r'(?i)Serving Manhattan,? NY and the Florida Panhandle', 'Serving Manhattan and Long Island', t)
    # P0-3 warranty (owner: 1 year, on the contract)
    if '5-Year Warranty' in t: t = t.replace('5-Year Warranty', '1-Year Warranty'); note(page, '5-Year Warranty badge -> 1-Year Warranty')
    t = rep(t, 'Warranty terms for materials and craftsmanship', "Warranty terms (Trimoco's contracts include a 1-year warranty)", page, 'terms: warranty list item')
    m = re.search(r'(<h2 data-astro-cid-y5py4vqc>6\. Warranties</h2>)(.*?)(<h2 )', t, re.S)
    if m and "contracts include a 1-year warranty" not in m.group(2):
        t = t[:m.start(2)] + " <p data-astro-cid-y5py4vqc>Trimoco&#39;s contracts include a 1-year warranty.</p> " + t[m.end(2):]
        note(page, 'terms section 6 Warranties -> one sentence (1-year warranty)')
    # P2-4 response time (owner: 1 hour)
    t = rep(t, 'Responses within 2 hrs', 'Responses within 1 hour', page, 'Responses within 2 hrs -> 1 hour')
    # P0-3 license wording
    t = rep(t, '>Licensed General Contractor<', '>NYC-Licensed Home Improvement Contractor (#2114773-DCA)<', page, 'trust badge -> NYC-licensed HIC #2114773-DCA')
    t = rep(t, 'NYC licensed general contractor.', 'NYC-licensed home improvement contractor (#2114773-DCA).', page)
    t = rep(t, 'handled by a licensed general contractor', 'handled by an NYC-licensed home improvement contractor', page)
    # P0-2 crew sentence (trade photos unconfirmed; owner: "most" are real)
    for s in [' <p class="text-[1.0625rem] text-text-secondary leading-[1.65]">\nEvery project in this gallery was built by our crew. Real work, real clients, real results.\n</p>',
              'Every project in this gallery was built by our crew. Real work, real clients, real results.']:
        if s in t: t = t.replace(s, ''); note(page, 'removed "Every project in this gallery was built by our crew"')
    if 'Project photos coming soon.' in t:
        t = remove_section_containing(t, 'Project photos coming soon.', page, 'hid empty project gallery section')
    # P0-4 one boilerplate
    for b in BOILER_OLD:
        nb = BOILER_NEW_E if 'licensed electrician is on staff' in b else BOILER_NEW
        t = rep(t, b, nb, page, 'one boilerplate sentence (no roofing)')
    # roofing not confirmed: unlink from footer + menus
    t2 = re.sub(r' · <a href="/services/general-contractor/roofing/"[^>]*>Roofing</a>', '', t)
    t2 = re.sub(r'<li data-added-links> <a href="/services/general-contractor/roofing/".*?</li>', '', t2, flags=re.S)
    t2 = re.sub(r'<li>\s*<a href="/services/general-contractor/roofing/".*?</li>', '', t2, flags=re.S)
    if t2 != t: note(page, 'unlinked Roofing (not owner-confirmed)'); t = t2
    t = rep(t, ' Roofing, framing and exterior work alongside interior renovations', ' Framing and exterior work alongside interior renovations', page)
    t = rep(t, 'framing, roofing and electrical work', 'framing and electrical work', page)
    t = rep(t, 'carpentry, roofing, and general contracting', 'carpentry, and general contracting', page)
    t = rep(t, 'kitchens, bathrooms, gut renovations, roofing.', 'kitchens, bathrooms and gut renovations.', page)
    # P2-4 trade-page bugs
    t = rep(t, 'Since 2021 Years Local', 'Since 2021', page, 'stat "Since 2021 Years Local" -> "Since 2021"')
    if page in ('/services/electrician/', '/services/plumber/', '/services/carpenter/'):
        t2 = t.replace('section-label-dark hero-fade-up" style="animation-delay: 80ms">General Contractor</span>', 'section-label-dark hero-fade-up" style="animation-delay: 80ms">Services</span>')
        if t2 != t: note(page, 'stray "General Contractor" label above H1 -> "Services"'); t = t2
        t = rep(t, 'Serving Manhattan, NY and Long Island', 'Serving Manhattan and Long Island', page)
        t2 = t.replace('</span> Services in Manhattan, NY </h2>', '</span> Services for NYC and Long Island </h2>')
        t2 = re.sub(r'Common Questions About (Electrician|Plumber|Carpenter) in Manhattan, NY</h2>', r'Common Questions About \1 Work</h2>', t2)
        if t2 != t: note(page, 'hub H2s: dropped "in Manhattan, NY"'); t = t2
        t2 = re.sub(r'(<h1[^>]*>\s*<span class="capitalize">(?:Electrician|Plumber|Carpenter)</span>) in Manhattan, NY', r'\1 Services for NYC &amp; Long Island', t)
        if t2 != t: note(page, 'H1: dropped "in Manhattan, NY"'); t = t2
    # P0-2 neutral trade-page alt text (photos not confirmed as Trimoco work)
    def neutral(m2):
        tag = m2.group(0); fn = m2.group(1)
        if fn in NEUTRAL_ALT and 'alt="' + esc(NEUTRAL_ALT[fn]) + '"' not in tag:
            note(page, 'trade/service image alt neutralized: ' + fn)
            tag = re.sub(r'alt="[^"]*"', 'alt="' + esc(NEUTRAL_ALT[fn]) + '"', tag, count=1)
        if fn in NEUTRAL_ALT and re.search(r'\stitle="', tag) and ' title="' + esc(NEUTRAL_ALT[fn]) + '"' not in tag:
            note(page, 'trade/service image title neutralized (no location/ownership claim): ' + fn)
            tag = re.sub(r'\stitle="[^"]*"', ' title="' + esc(NEUTRAL_ALT[fn]) + '"', tag, count=1)
        return tag
    t = re.sub(r'<img [^>]*src="/images/(?:services|categories)/([^"]+)"[^>]*>', neutral, t)
    # P0-2 one alt text per project photo sitewide
    def canon(m):
        tag = m.group(0); fn = m.group(1)
        if fn in CANON_ALT:
            new = 'alt="' + esc(CANON_ALT[fn]) + '"'
            return re.sub(r'alt="[^"]*"', new, tag, count=1)
        return tag
    t2 = re.sub(r'<img [^>]*src="/images/projects/(?:thumbs/)?([^"/]+\.webp)"[^>]*>', canon, t)
    if t2 != t: note(page, 'project photo alt text made identical to the project page'); t = t2
    # P1-4 circular copy
    t2 = re.sub(r'We cover all of ([A-Z][a-z]+), NY, including \1, ', r'We work throughout \1, including ', t)
    if t2 != t: note(page, 'circular "We cover all of X, NY, including X" copy fixed'); t = t2
    t = rep(t, 'We serve residential and commercial clients across all five boroughs', 'We serve residential and commercial clients across Manhattan, Brooklyn, Queens and the Bronx', page)
    t2 = t.replace('<span class="inline-flex px-3 py-1 bg-surface border border-border rounded-full text-[0.8125rem] text-text-secondary">New York</span><span class="inline-flex px-3 py-1 bg-surface border border-border rounded-full text-[0.8125rem] text-text-secondary">Manhattan</span>', '')
    t2 = t2.replace('Cities &amp; Communities We Serve:</p> <div class="flex flex-wrap gap-2"> <span class="inline-flex px-3 py-1 bg-surface border border-border rounded-full text-[0.8125rem] text-text-secondary">Midtown</span><span class="inline-flex px-3 py-1 bg-surface border border-border rounded-full text-[0.8125rem] text-text-secondary">Upper West Side</span>',
                    'Neighborhoods we work in:</p> <div class="flex flex-wrap gap-2"> ' + ''.join(f'<span class="inline-flex px-3 py-1 bg-surface border border-border rounded-full text-[0.8125rem] text-text-secondary">{n}</span>' for n in ['Upper West Side', 'West Village', 'Chelsea', 'SoHo', "Hell&#39;s Kitchen", 'Midtown']))
    t2 = t2.replace('Manhattan, NY serving new york metro wide.', 'Co-ops, condos and pre-war apartments.')
    if t2 != t: note(page, 'Manhattan card: neighborhoods only, no circular copy'); t = t2
    # FAQ fixes
    t = rep(t, "Yes, we handle all project coordination and work with local requirements. We'll guide you through the process.", PERMITS_A, page, 'permits FAQ answer made specific')
    if PROCESS_NOTE_OLD in t: t = t.replace(PROCESS_NOTE_OLD, PROCESS_NOTE_NEW); note(page, 'process section matches permits FAQ')
    for oq, oa, nq, na in FAQ_SWAPS.get(page, []):
        if oq in t or esc(oq) in t:
            if na:
                # find old answer from JSON-LD
                m3 = re.search(re.escape(json.dumps(oq)) + r', "acceptedAnswer": \{"@type": "Answer", "text": (".*?(?<!\\)")', t)
                if m3:
                    old_a = json.loads(m3.group(1)); t = rep(t, old_a, na)
            t = rep(t, oq, nq, page, f'FAQ matched to page area: "{nq}"')
    if page == '/':
        t = t.replace('Common Questions About <span class="capitalize">General Contractor</span> in <span class="capitalize">Manhattan, NY</span>', 'Common Questions About Working With Trimoco')
        t = re.sub(r'(<h2[^>]*>\s*)Recent Projects in <span class="capitalize">Manhattan, NY</span>', r'\1Recent Projects', t)
    # P1-1 titles/descriptions + H1
    if page in TITLES: t = set_meta(t, page, *TITLES[page])
    if page in H1:
        o, n = H1[page]
        if o in t: t = t.replace(o, n); note(page, 'H1 -> ' + html.unescape(n))
    t, glog = cost_guides.apply(t, page, set_meta)
    for g in glog: note(page, 'owner pricing (cost guides): ' + g)
    t = length_fix(t, page)
    if page in NOINDEX and 'name="robots"' not in t:
        t = t.replace('<link rel="canonical"', '<meta name="robots" content="noindex, follow"><link rel="canonical"', 1); note(page, 'noindex, follow')
    # P1-5 page-specific OG image
    if page in OG:
        url = BASE + '/images/og/' + og_name(page)
        t2 = re.sub(r'(<meta (?:property="og:image"|name="twitter:image") content=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), t)
        t2 = re.sub(r'<meta property="og:image:(?:width|height)" content="[^"]*">', '', t2)
        t2 = t2.replace('<meta property="og:image" content="' + url + '">', '<meta property="og:image" content="' + url + '"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">', 1)
        if t2 != t: note(page, 'page-specific OG image ' + og_name(page)); t = t2
    # P1-2 schema
    t = fix_jsonld(t, page)
    # P2-1 hero
    if page == '/':
        t2 = t.replace("url('/images/hero-bg.webp')", "url('/images/hero-kitchen.webp')")
        if t2 != t: note(page, 'hero background -> real finished kitchen photo (West Village)'); t = t2
        if 'data-proof-line' not in t:
            anchor = '<!-- Google verified badge + social links -->'
            ar = re.search(r'"aggregateRating": \{[^}]*"ratingValue": "([\d.]+)"[^}]*"reviewCount": "(\d+)"', t)
            rv, rc = (ar.group(1), ar.group(2)) if ar else ('5.0', '14')  # live values from the daily Google-reviews workflow
            proof = ('<p class="text-[0.9375rem] font-semibold text-text-on-dark m-0 hero-fade-up" data-proof-line style="animation-delay: 300ms">'
                     f'{rv} on Google · <a href="{REVIEWS_URL}" class="text-text-on-dark underline" target="_blank" rel="noopener">{rc} Google reviews</a> · NYC-licensed (#2114773-DCA)</p> ')
            t = t.replace(anchor, proof + anchor, 1); note(page, 'proof line next to CTA')
        # one card per project in the home grid
        t = dedupe_home_grid(t, page)
    # P2-2 lead forms: separate, unchecked SMS consent + extra fields
    if 'data-sms-consent' not in t and 'data-lead-form' in t:
        cnt = 0
        def addsms(m):
            nonlocal cnt; cnt += 1
            dark = 'text-text-on-dark-muted' in m.group(0)
            new_txt = m.group(0).replace(' By providing my phone number, I agree to receive text messages from the business.', '')
            return new_txt + ' ' + SMS_BOX.format(muted='text-text-on-dark-muted' if dark else 'text-text-secondary')
        t = re.sub(r'<label class="grid grid-cols-\[1\.125rem_1fr\][^>]*>\s*<span class="consent-box.*?</label>', addsms, t, flags=re.S)
        def addfields(m):
            prefix = m.group(1); dark = 'form-input-dark' in m.group(0)
            return extra_fields(prefix, dark) + m.group(0)
        t = re.sub(r'<div class="flex flex-col"[^>]*> <label class="form-label[^"]*" for="([a-z-]+)-lead-message"', lambda m: extra_fields(m.group(1) + '-lead', 'text-text-on-dark' in m.group(0)) + m.group(0), t)
        if cnt: note(page, f'lead form: optional email/project/building/timeline fields + separate unchecked SMS consent checkbox ({cnt} form(s))')
    # P2-3 nav: Co-op & Condo first, Interior Designer moved under About in the menu order
    t = fix_nav(t, page)
    t = drop_unowned_photos(t, page)
    # P2-5 review-request links in footer
    if 'data-review-links' not in t and 'aria-label="Legal navigation"' in t:
        links = (f'<p class="text-[0.8125rem] text-text-footer m-0" data-review-links>Worked with us? Review Trimoco on '
                 f'<a href="{GOOGLE_REVIEW}" class="text-text-footer underline" target="_blank" rel="noopener">Google</a> or '
                 f'<a href="{HOUZZ_REVIEW}" class="text-text-footer underline" target="_blank" rel="noopener">Houzz</a>.</p> ')
        t = t.replace('<nav aria-label="Legal navigation"', links + '<nav aria-label="Legal navigation"', 1); note(page, 'footer review-request links (Google, Houzz)')
    # About: licensed and insured block
    if page == '/about/' and 'data-fix-brief="licensed-insured"' not in t:
        i = t.rfind('</main>')
        if i > 0: t = t[:i] + LICENSE_BLOCK + t[i:]; note(page, 'Licensed and insured block')
    # P2-5 price ranges from real Trimoco estimates
    t2 = re.sub(r'<section class="section-pad" data-fix-brief="price-ranges".*?</section> ?', '', t, flags=re.S)
    if t2 != t and (page not in PRICE_BLOCK or price_html(PRICE_BLOCK[page][1]) not in t): t = t2
    if page in PRICE_BLOCK and 'data-fix-brief="price-ranges"' not in t:
        anchor = '<!-- Mid-page CTA -->'
        if anchor in t: t = t.replace(anchor, price_html(PRICE_BLOCK[page][1]) + ' ' + anchor, 1)
        else:
            i = t.rfind('</main>'); t = t[:i] + price_html(PRICE_BLOCK[page][1]) + t[i:]
        note(page, 'Manhattan starting price (owner-provided)')
    t, r2 = round2.apply(t, page)
    for g in r2: note(page, g)
    t2 = add_footer_contact(t)
    if t2 != t:
        t = t2; note(page, 'footer: Contact link added beside Guides')
    t2 = apply_image_fixes(t, page)
    if t2 != t:
        t = t2; note(page, 'image fixes: taped-window photo removed and/or co-op image updated')
    if page.startswith('/projects/') and page != '/projects/':
        slug = page.strip('/').split('/')[-1]
        if slug in PROJECT_SCOPES:
            t2 = apply_scope(t, slug)
            if t2 != t:
                t = t2; note(page, 'Scope of Work section from project photos')
    if page in ('/projects/', '/projects/index.html'):
        t2 = dedupe_projects_index(t)
        if t2 != t:
            t = t2; note(page, 'projects index: one tile per older project')
    if t != t0:
        open(f, 'w').write(t)

def fix_nav(t, page):
    if 'href="/services/general-contractor/co-op-condo-renovation/" style="white-space:nowrap"' in t or '>Co-op &amp; Condo Renovation</a>' in t: return t
    desk = re.search(r'<li data-astro-cid-3ef6ksr2> <a href="/designer/" class="flex items-center gap-1 px-4[^"]*" data-astro-cid-3ef6ksr2>\s*Interior Designer\s*</a> </li>', t)
    if desk:
        t = t.replace(desk.group(0), NAV_COOP_DESK, 1)
        note(page, 'nav: "Co-op & Condo" added in first position; "Interior Designer" moved to the mobile menu end and footer')
    mob = re.search(r'<a href="/designer/" class="block px-4 py-2\.5[^"]*" data-astro-cid-3ef6ksr2>Interior Designer</a>', t)
    if mob:
        coop = mob.group(0).replace('/designer/', '/services/general-contractor/co-op-condo-renovation/').replace('Interior Designer', 'Co-op &amp; Condo Renovation')
        t = t.replace(mob.group(0), coop, 1)
        c = re.search(r'<a href="/contact/" class="block px-4 py-2\.5[^"]*" data-astro-cid-3ef6ksr2>Contact</a>', t)
        if c: t = t.replace(c.group(0), c.group(0) + ' ' + mob.group(0), 1)
    # footer quick links: keep Interior Designer (already there) - nothing to do
    return t

def dedupe_home_grid(t, page):
    i = t.find('id="portfolio-heading"') if 'id="portfolio-heading"' in t else t.find('Recent Projects')
    gs = t.find('<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mb-12 reveal-stagger">', i)
    if gs < 0: return t
    ge = t.find('</div> <div class="flex justify-center', gs)
    block = t[gs:ge]
    arts = re.findall(r'<article class="relative rounded-xl overflow-hidden">.*?</article>', block, re.S)
    seen = []; out = []
    swap = ['soho-manhattan-bathroom-walk-in-shower', 'astoria-queens-bathroom-renovation', 'lindenhurst-ny-modern-kitchen-custom-cabinetry',
            'hells-kitchen-manhattan-modern-kitchen-renovation', '90th-street-manhattan-bathroom-tile-renovation']
    byid = {p['id']: p for p in PROJECTS}
    changed = False
    for a in arts:
        slug = re.search(r'href="/projects/([^/]+)/"', a).group(1)
        if slug in seen:
            new = next(s for s in swap if s not in seen); seen.append(new); p = byid[new]; ph = p['photos'][0]
            fn = os.path.basename(ph['file'])
            from PIL import Image
            w, h = Image.open(PUB + ph['file']).size
            a2 = re.sub(r'<img [^>]*>', f'<img src="{ph["thumb"]}" srcset="{ph["thumb"]} 800w, {ph["file"]} {w}w" sizes="(max-width: 640px) 92vw, 400px" alt="{esc(ph["alt"])}" width="{w}" height="{h}" loading="lazy" decoding="async" class="w-full h-full object-cover object-center">', a, count=1)
            a2 = re.sub(r'href="/projects/[^"]+"', f'href="{p["url"]}"', a2)
            a2 = re.sub(r'aria-label="View project photos: [^"]*"', f'aria-label="View project photos: {esc(p["title"])}"', a2)
            n = len(p['photos']); a2 = re.sub(r'<span class="proj-badge">[^<]*</span>', f'<span class="proj-badge">{n} photo{"s" if n != 1 else ""}</span>', a2)
            a2 = re.sub(r'(</svg>)\s*[^<]+?\s*(</div> </div> </div> </article>)$', lambda m: m.group(1) + ' ' + esc(p['neighborhood']) + ' ' + m.group(2), a2)
            out.append(a2); changed = True
        else:
            seen.append(slug); out.append(a)
    if changed:
        nb = block
        for a, b in zip(arts, out): nb = nb.replace(a, b, 1)
        t = t[:gs] + nb + t[ge:]; note(page, 'home project grid: one card per project (' + ', '.join(seen) + ')')
    return t

ROOF = '/services/general-contractor/roofing'
def delete_roofing():
    import shutil
    d = PUB + ROOF
    if os.path.isdir(d): shutil.rmtree(d); note(ROOF + '/', 'roofing page deleted (owner: "Deleted")')
    # owner 2026-11-29 9:35 PM ET: roofing URLs 301 to the general contractor page (live mechanism: Cloudflare redirect rule)
    GC = '/services/general-contractor/'
    ry = ROOT + '/render.yaml'; s = open(ry).read(); s0 = s
    s = re.sub(r'      - \{type: redirect, source: (?:/roofing|' + re.escape(ROOF) + r')(?:/\*)?, destination: [^}]*\}\n', '', s)
    add = ''.join(f'      - {{type: redirect, source: {src}, destination: {GC}}}\n'
                  for src in (ROOF + '/*', ROOF, '/roofing/*', '/roofing'))
    anchor = '      - {type: redirect, source: /areas/east-hamptons-ny/*'
    s = s.replace(anchor, add + anchor, 1)
    if s != s0: open(ry, 'w').write(s); note('/render.yaml', '301 roofing -> ' + GC)

def main():
    delete_roofing()
    make_og()
    from PIL import Image
    im = Image.open(PUB + '/images/projects/west-village-kitchen-herringbone-floor.webp'); im.save(PUB + '/images/hero-kitchen.webp', quality=82)
    for f in sorted(glob.glob(PUB + '/**/*.html', recursive=True)):
        process(f)
    # forms.js: send all fields (still FormSubmit -> info@trimoco.com)
    for js in [PUB + '/js/forms.js', ROOT + '/build/forms.js']:
        s = open(js).read()
        old = 'name: a.name || "", phone: a.phone || "", message: a.message || "",\n          consent: a.consent || "", page: location.href, source: source'
        new = ('name: a.name || "", phone: a.phone || "", email: a.email || "", message: a.message || "",\n'
               '          project_type: a.project_type || "", building_type: a.building_type || "", timeline: a.timeline || "",\n'
               '          consent: a.consent || "", sms_consent: a.sms_consent || "no", page: location.href, source: source')
        if old in s: open(js, 'w').write(s.replace(old, new)); note('/js/forms.js', 'send optional fields + sms_consent (same FormSubmit endpoint)')
    # sitemap: drop noindexed pages
    sm = PUB + '/sitemap.xml'; s = open(sm).read(); s0 = s
    for p in NOINDEX:
        s = re.sub(r'\s*<url>\s*<loc>' + re.escape(BASE + p) + r'</loc>.*?</url>', '', s, flags=re.S)
    if s != s0: open(sm, 'w').write(s); note('/sitemap.xml', 'removed noindexed pages')
    # llms.txt
    lt = PUB + '/llms.txt'; s = open(lt).read(); s0 = s
    s = s.replace('all trades from electrical to roofing', 'whole-home gut jobs').replace('gut renovations, and roofing', 'and gut renovations').replace('Responses within 2 hrs', 'Responses within 1 hour')
    s = re.sub(r'\n[^\n]*/services/general-contractor/roofing/[^\n]*', '', s)
    s = cost_guides.fix_llms(s)
    s = round2.fix_llms(s)
    if s != s0: open(lt, 'w').write(s); note('/llms.txt', 'roofing removed / response time / owner pricing for cost guides')
    json.dump(PROJECTS, open(PUB + '/data/projects.json', 'w'), indent=1, ensure_ascii=False)
    apply_image_fixes_all()
    json.dump(LOG, open(ROOT + '/reports/fix-brief-2026-11-29-changes.json', 'w'), indent=1)
    print('pages changed:', len([k for k in LOG if k.endswith('/')]))

if __name__ == '__main__':
    main()
