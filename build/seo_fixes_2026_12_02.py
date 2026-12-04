#!/usr/bin/env python3
"""SEO & AEO Desk fix list, 2026-12-02 (items 1-13). Applied to the static site in public/.
Idempotent: safe to re-run. PREVIEW ONLY until Ackeme says yes to publishing in his own words.
Interior Designer page (/designer/): only the shared site chrome (header/footer/text widget/CTA label/Find Us/location wording) gets the
same fixes; its own content, Roger's phone link and its design-estimate form are left untouched."""
import re, os, sys, json, glob, html, subprocess, datetime
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = ROOT + '/public'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from project_scopes import apply_scope, SCOPE as PROJECT_SCOPES, dedupe_projects_index
from fix_images_2026_12_03 import apply_image_fixes, apply_all as apply_image_fixes_all
BASE = 'https://www.trimoco.com'
TODAY = '2026-12-02'
LOG = {}
def note(k, n=1): LOG[k] = LOG.get(k, 0) + n

SKIP_PREFIX = (PUB + '/design/',)  # redirect stub only
def pages(include_designer=False):
    return [f for f in sorted(glob.glob(PUB + '/**/*.html', recursive=True)) if include_designer or not f.startswith(SKIP_PREFIX)]
def rd(f): return open(f, encoding='utf-8').read()
def wr(f, t): open(f, 'w', encoding='utf-8').write(t)

def esc_amp(s): return s.replace('&', '&amp;')
def rep(t, old, new, key):
    """Plain replace; also the &amp; variant."""
    n = 0
    for o, w in {(old, new), (esc_amp(old), esc_amp(new))}:
        if o in t and o != w:
            n += t.count(o); t = t.replace(o, w)
    if n: note(key, n)
    return t
def rex(t, pat, repl, key, flags=re.S):
    t2, n = re.subn(pat, repl, t, flags=flags)
    if n: note(key, n)
    return t2

# =========================================================== 10a. rename drive_<ID> image files
RENAME = {  # id prefix -> descriptive kebab-case name (derived from each photo's existing alt text)
 '13-01QVh':'soho-bathroom-ceramic-tile-glass-shower','15WiTSjv':'90th-street-bathroom-glass-shower-linear-tile',
 '15qoLUq1':'soho-bathroom-walk-in-shower-white-tile','16Y3FJWC':'manhattan-blue-kitchen-marble-backsplash-wood-island',
 '17HzGk7U':'soho-kitchen-white-cabinets-waterfall-island','18JTgD1r':'chelsea-sage-green-kitchen-cabinets',
 '1BnAykyt':'soho-empty-room-white-walls-wood-floor','1C9TchIv':'west-village-kitchen-cream-walnut-cabinets',
 '1DR40u2M':'west-village-marble-bathroom-vanity','1G2iJqk5':'west-village-bedroom-blue-gray-walls',
 '1HmciklW':'chelsea-kitchen-wood-cabinets-stainless-counters','1IBBjOuq':'upper-west-side-kitchen-cream-cabinets-quartz',
 '1JhAHdVm':'soho-apartment-diagonal-wood-floor','1Jn0TXkF':'chelsea-kitchen-stained-glass-window',
 '1KIJgh03':'chelsea-bathroom-shower-cement-board-niche','1OFq1YJn':'upper-west-side-kitchen-white-cabinets-coffered-ceiling',
 '1PrZFeYD':'soho-hallway-built-in-shelving-closets','1QjV9bJ5':'west-village-kitchen-oak-cabinets-brick-backsplash',
 '1RZo4s6B':'chelsea-olive-green-kitchen-cabinets','1Tvm49WD':'90th-street-shower-gray-tile-dual-showerheads',
 '1UU3CSOs':'west-village-bathroom-marble-vanity-mirror','1W2epN3e':'soho-black-framed-window-wood-accent-wall',
 '1Wa1DLO0':'chelsea-suspended-ceiling-recessed-lights','1XHMw5nU':'west-village-living-room-hardwood-floor',
 '1Y2ZviC0':'chelsea-kitchen-recessed-lighting-wood-accent-wall','1b4fLfhe':'soho-built-in-shelving-fireplace-insert',
 '1bZB11YI':'west-village-kitchen-cream-dark-wood-cabinets','1cDKxWhD':'chelsea-drywall-metal-ceiling-framing',
 '1epzakXa':'manhattan-blue-kitchen-brass-hardware','1ibPxpJf':'west-village-kitchen-herringbone-floor',
 '1iv0mlgP':'lindenhurst-kitchen-white-cabinets-marble-island','1ivR2CkD':'chelsea-custom-radiator-cover-window-sill',
 '1jHDPGK6':'chelsea-kitchen-dark-cabinets-wood-accent-wall','1mrTmaC_':'chelsea-white-double-closet-doors',
 '1nCoMthS':'west-village-kitchen-white-cabinets-marble-backsplash','1o3uRRbf':'west-village-bedroom-dark-wood-cabinetry',
 '1onyu_fN':'upper-west-side-kitchen-gray-cabinets-wood-accent-wall','1pyEfOXs':'chelsea-kitchen-gray-cabinets-subway-tile',
 '1r4M5wd9':'soho-bathroom-large-tile-floating-vanity','1tH6ScSp':'astoria-bathroom-subway-tile-floor-wood-vanity',
 '1xU-S-fe':'90th-street-bathroom-hexagon-accent-wall','1xVDVHp6':'soho-drywall-outlet-thermostat-boxes',
 '1yEUylQH':'soho-bathroom-white-tile-glass-shower','1z1AK7IZ':'soho-bathroom-white-tile-floating-vanity',
}
assert len(set(RENAME.values())) == len(RENAME)
def do_renames():
    full = {}
    for d in (PUB + '/images/projects', PUB + '/images/projects/thumbs'):
        for fn in os.listdir(d):
            m = re.match(r'drive_(.+)\.webp$', fn)
            if m: full[m.group(1)] = full.get(m.group(1), m.group(1))
    idmap = {}
    for fid in full:
        hits = [p for p in RENAME if fid.startswith(p)]
        assert len(hits) == 1, (fid, hits)
        idmap[fid] = RENAME[hits[0]]
    for fid, new in idmap.items():
        for d in (PUB + '/images/projects', PUB + '/images/projects/thumbs'):
            a = f'{d}/drive_{fid}.webp'; b = f'{d}/{new}.webp'
            if os.path.exists(a):
                assert not os.path.exists(b), b
                os.rename(a, b); note('image files renamed')
    targets = [f for f in glob.glob(PUB + '/**/*', recursive=True) if f.endswith(('.html', '.json', '.xml', '.txt', '.js'))]
    targets += glob.glob(ROOT + '/build/*.py') + glob.glob(ROOT + '/build/*.json') + glob.glob(ROOT + '/scripts/*.py') + glob.glob(ROOT + '/*.md')
    for f in targets:
        if os.path.abspath(f) == os.path.abspath(__file__): continue
        t = rd(f)
        if 'drive_' not in t: continue
        t2 = t
        for fid, new in sorted(idmap.items(), key=lambda x: -len(x[0])):
            t2 = t2.replace('drive_' + fid, new)
        if t2 != t: wr(f, t2); note('files with drive_ references updated')
    left = [f for f in glob.glob(PUB + '/**/*', recursive=True) if os.path.isfile(f) and (b'drive_' in open(f, 'rb').read() if f.endswith(('.html','.json','.xml','.txt','.js')) else False)]
    assert not left, left[:5]
    return idmap

# =========================================================== text fixes
RESP = 'We respond within 1 hour, Monday to Saturday, 8:00 AM to 6:00 PM'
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

def text_fixes(t, f):
    rel = '/' + os.path.relpath(f, PUB)
    t = add_footer_contact(t)
    t = apply_image_fixes(t, rel)
    parts = rel.replace('\\','/').strip('/').split('/')
    if len(parts) >= 3 and parts[0] == 'projects' and parts[-1] == 'index.html' and parts[1] in PROJECT_SCOPES:
        t = apply_scope(t, parts[1])
    if rel.replace('\\','/').endswith('/projects/index.html') or rel.replace('\\','/') in ('/projects/index.html', 'projects/index.html'):
        t = dedupe_projects_index(t)
    # ---- 6. one CTA label
    t = rex(t, r'Schedule a Free Inspection(?: in [A-Za-z ,\.]+?)?(\s*</button>)', r'Get a Free Estimate\1', 'CTA: "Schedule a Free Inspection" -> "Get a Free Estimate"')
    t = rex(t, r'(>\s*)Free Inspection(\s*</button>)', r'\1Get a Free Estimate\2', 'CTA: "Free Inspection" -> "Get a Free Estimate"')
    t = rex(t, r'(>\s*)Free Assessment(\s*</button>)', r'\1Get a Free Estimate\2', 'CTA: floating widget "Free Assessment" -> "Get a Free Estimate"')
    t = rep(t, 'aria-label="Get a free assessment"', 'aria-label="Get a Free Estimate"', 'CTA: widget aria-label')
    t = rep(t, 'Request a Free Estimate', 'Get a Free Estimate', 'CTA: "Request a Free Estimate"')
    t = rep(t, '>request a free estimate<', '>Get a Free Estimate<', 'CTA: mid-copy contact links')
    t = rep(t, 'Request a free estimate or contact our team', 'Get a Free Estimate or contact our team', 'CTA: terms list item')
    t = rep(t, 'or request a free estimate, and we will set up a visit', 'or get a free estimate, and we will set up a visit', 'CTA: area page mid-sentence')
    t = rex(t, r'Get a Free Estimate in (?:East Hampton|Westhampton|the Hamptons)(\s*</button>)', r'Get a Free Estimate\1', 'CTA: area-suffixed buttons')
    t = rep(t, '>Contact Trimoco for an estimate<', '>Get a Free Estimate<', 'CTA: guide link text')
    t = rex(t, r'Free on-site estimate\. No commitment required\.(\s*</h2>\s*<p[^>]*>\s*)', r'Get a Free Estimate\1No commitment required. ', 'CTA headings: "Free on-site estimate. No commitment required."')
    t = rep(t, 'Get a clear assessment before you commit.', 'Get a clear estimate before you commit.', 'CTA: sidebar line')
    t = rep(t, '<title>Request an Estimate | Trimoco LLC</title>', '<title>Get a Free Estimate | Trimoco LLC</title>', 'CTA: stub page title')
    # ---- 2. response time
    t = rex(t, r'We respond within 1 hour(?=\s*</p>)', RESP, 'Response time: short line expanded')
    t = rep(t, 'Mon–Sat 8:00 AM - 6:00 PM · Responses within 1 hour', RESP, 'Response time: CTA banner line')
    t = rep(t, 'Request a free estimate. We typically respond within 1 hour.', 'Get a Free Estimate. ' + RESP + '.', 'Response time: guides CTA')
    t = rep(t, "This text goes straight to my personal phone. I will make sure to get back to you the second I'm free!",
            "This text goes straight to my personal phone. " + RESP + ".", 'Response time: text widget bubble')
    t = rep(t, "You'll hear back shortly. For urgent matters, call directly.", RESP + ". For urgent matters, call directly.", 'Response time: text widget success message')
    t = rep(t, "We&#39;ll be in touch shortly.", RESP + ".", 'Response time: form success message')
    t = rep(t, "We've received your request and will get back to you as soon as possible. Our team reviews every inquiry and you can expect to hear from us shortly.",
            "We've received your request. " + RESP + ".", 'Response time: thank-you page')
    t = rep(t, "If your matter is urgent, we're always reachable by phone or email. Don't hesitate to get in touch.",
            "If your matter is urgent, call or email us directly.", 'Thank-you page: removed "always reachable" wording')
    t = rep(t, "Send us your project details and we will get back to you shortly to talk through next steps.",
            "Send us your project details to talk through next steps. " + RESP + ".", 'Response time: contact page intro')
    # ---- 3. Find Us
    t = rep(t, "Stop by, call, or book online — we're always nearby when you need us.", "Call or request an estimate online", 'Find Us line')
    t = rex(t, r'Serving\s*<span class="capitalize">Long Island</span>\s*by appointment', 'Call or request an estimate online', 'Contact page: removed "by appointment" office wording')
    # ---- 4. phone links (Roger's tel:+19172397075 link is a different number and is not touched)
    t = rep(t, 'href="tel:(516) 787-1045"', 'href="tel:+15167871045"', 'Phone links normalised to tel:+15167871045')
    t = rep(t, '"telephone": "(516) 787-1045"', '"telephone": "+15167871045"', 'Schema telephone in E.164')
    # ---- 12. location wording (Manhattan first; Long Island + Hamptons stay as service areas)
    t = rep(t, 'Kitchen & Bathroom Renovation | Long Island & NYC | Trimoco', 'Kitchen & Bathroom Renovation | Manhattan, NYC & Long Island | Trimoco', 'Location: home title')
    t = rep(t, 'Residential and commercial renovations in NYC and Long Island: kitchens, baths and full guts.',
            'Residential and commercial renovations in Manhattan and across NYC, Long Island and the Hamptons: kitchens, baths and full guts.', 'Location: home meta description')
    t = rex(t, r'(<h1\b[^>]*>\s*)Kitchen &amp; Bathroom Renovation Contractor, Long Island &amp; NYC(\s*</h1>)', r'\1Kitchen &amp; Bathroom Renovation Contractor in Manhattan, NY\2', 'Location: home H1')
    t = rep(t, 'from framing to finish for homes and businesses in Manhattan, Brooklyn, Queens, and Long Island.',
            'from framing to finish for homes and businesses in Manhattan, with service across Brooklyn, Queens, Long Island and the Hamptons.', 'Location: home hero text')
    t = rep(t, '>Local to Long Island<', '>Serving Manhattan First<', 'Location: home trust chip')
    t = rep(t, 'Serving NYC & Long Island Since 2021', 'Serving Manhattan, NYC & Long Island Since 2021', 'Location: home trust chip 2')
    t = rex(t, r'Serving locally<br>Nassau County', 'Serving Manhattan<br>&amp; Long Island', 'Location: story badge')
    t = rex(t, r'Renovation Services Across<br>NYC &amp; Long Island', 'Manhattan Renovation Services,<br>Plus NYC &amp; Long Island', 'Location: home "Where We Work" heading')
    t = rep(t, 'projects across Long Island, Brooklyn, Queens, Manhattan, and the Hamptons.', 'projects across Manhattan, Brooklyn, Queens, Long Island, and the Hamptons.', 'Location: General Contractor blurb order')
    t = rep(t, 'homes and businesses in Brooklyn, Queens, Long Island, and Manhattan.', 'homes and businesses in Manhattan, Brooklyn, Queens, and Long Island.', 'Location: Carpenter blurb order')
    t = rep(t, 'homes and businesses across Long Island and New York City.', 'homes and businesses across Manhattan, New York City and Long Island.', 'Location: Electrician blurb order')
    t = rep(t, 'commercial properties in Long Island, Brooklyn, and Queens.', 'commercial properties in Manhattan, Brooklyn, Queens, and Long Island.', 'Location: Plumber blurb order')
    t = rep(t, '>Long Island and NYC Coverage<', '>Manhattan, NYC and Long Island Coverage<', 'Location: coverage badge (footer and trust rows)')
    t = rep(t, 'leading-[1.75] mb-6">Request a free estimate. We respond', 'leading-[1.75] mb-6">Get a Free Estimate. We respond', 'CTA: guides index sentence')
    t = rex(t, r'(>\s*)Long Island and NYC Coverage(\s*<)', r'\1Manhattan, NYC and Long Island Coverage\2', 'Location: coverage badge (CTA-box variant)')
    t = rex(t, r'(<span class="capitalize">Plumber</span>\s*)Services for NYC and Long Island', r'\1Services in Manhattan, NYC and Long Island', 'Location: plumber section heading')
    t = rep(t, 'gut renovations in NYC and Long Island, with a licensed electrician on staff.', 'gut renovations in Manhattan, NYC and Long Island, with a licensed electrician on staff.', 'Location: electrician meta description')
    t = rep(t, '>Plaster work in NYC and Long Island<', '>Plaster work in Manhattan, NYC and Long Island<', 'Location: plaster section label')
    t = rep(t, '>Painting in NYC and Long Island<', '>Painting in Manhattan, NYC and Long Island<', 'Location: painting section label')
    t = rep(t, '>Carpenter Services for NYC & Long Island<', '>Carpenter Services in Manhattan, NYC & Long Island<', 'Location: carpenter H1')
    for tr in ('Carpenter', 'Electrician', 'Plumber'):
        t = rex(t, rf'(<span class="capitalize">{tr}</span>\s*)Services for NYC &amp; Long Island', rf'\1Services in Manhattan, NYC &amp; Long Island', f'Location: {tr.lower()} H1')
    t = rep(t, 'General Contractor for NYC & Long Island | Trimoco LLC', 'General Contractor in Manhattan, NYC & Long Island | Trimoco LLC', 'Location: general contractor title')
    t = rep(t, 'Renovation Guides for NYC and Long Island', 'Renovation Guides for Manhattan, NYC and Long Island', 'Location: guides title')
    t = rep(t, 'Practical guides for NYC and Long Island renovations', 'Practical guides for Manhattan, NYC and Long Island renovations', 'Location: guides H1')
    t = rep(t, 'in NYC and Long Island. Free estimates: (516) 787-1045.', 'in Manhattan, NYC and Long Island. Free estimates: (516) 787-1045.', 'Location: plumber meta description')
    t = rep(t, 'across New York City and Long Island since 2021', 'across Manhattan, New York City and Long Island since 2021', 'Location: Chelsea page sentence')
    return t

# =========================================================== 9. kitchen page
def kitchen_fix():
    f = PUB + '/services/general-contractor/kitchen-renovation/index.html'
    t = rd(f)
    n0 = len(re.findall(r"What(?:'|&#39;)s included", t))
    t = rex(t, r'<!-- All benefits -->\s*<div class="reveal"[^>]*>\s*<h3[^>]*>What(?:\'|&#39;)s included</h3>\s*<ul\b.*?</ul>\s*</div>', '', 'Kitchen page: duplicate "What\'s included" list removed')
    t = rex(t, r'<li\b[^>]*>(?:(?!</li>).)*?add measurable resale value(?:(?!</li>).)*?</li>', '', 'Kitchen page: "measurable resale value" claim removed')
    assert 'resale' not in t and "What's included" not in t
    wr(f, t)

# =========================================================== 13. plumbing pages
def plumber_fix(t, f):
    if not f.startswith(PUB + '/services/plumber/'): return t
    MP = 'Licensed Master Plumber on Staff'
    if MP in t: return t
    t = rex(t, r'(<div class="badge">Licensed Electrician on Staff</div>)', r'\1<div class="badge">' + MP + '</div>', 'Plumbing: master-plumber trust badge')
    t = rex(t, r'(<span class="badge bg-surface-footer[^>]*>)Licensed Electrician on Staff(</span>)', lambda m: m.group(0) + m.group(1) + MP + m.group(2), 'Plumbing: master-plumber footer badge')
    # category page uses cards
    def card(m):
        blk = m.group(0)
        return blk + blk.replace('Licensed Electrician on Staff', MP)
    t = rex(t, r'<div class="flex items-start gap-4 bg-surface-raised border border-border rounded-xl p-6">(?:(?!</p> </div>).)*?>Licensed Electrician on Staff</p> </div>', card, 'Plumbing: master-plumber card on category page')
    return t

# =========================================================== 1 + 5. forms
SMS_NOTE = 'Optional: text me about my estimate at the number above. Message and data rates may apply. Reply STOP to opt out.'
CHAT_CSS = ('<style id="chat-consent-css">.chat-consent{display:flex;flex-direction:column;gap:.5rem;margin:.125rem 0 .25rem}'
            '.chat-consent-row{display:grid;grid-template-columns:1rem 1fr;gap:.5rem;align-items:start;font-size:.6875rem;line-height:1.35;color:var(--color-text-secondary);cursor:pointer}'
            '.chat-consent-row input{margin:.1rem 0 0;width:1rem;height:1rem;accent-color:var(--color-accent);cursor:pointer}'
            '.chat-consent-row a{text-decoration:underline;color:inherit}'
            '.chat-consent-row.is-invalid{color:var(--color-error)}'
            '#chat-panel .chat-body{max-height:min(620px,calc(100dvh - 9rem))}</style>')
CHAT_BLOCK = ('<div class="chat-consent"><label class="chat-consent-row" data-chat-terms><input type="checkbox" name="consent" value="yes" id="chat-consent-terms" required> '
              '<span>I agree to the <a href="/terms/" target="_blank" rel="noopener noreferrer">Terms &amp; Conditions</a> provided by the company.</span></label>'
              '<label class="chat-consent-row" data-sms-consent><input type="checkbox" name="sms_consent" value="yes" id="chat-consent-sms"> '
              '<span>' + SMS_NOTE + ' See our <a href="/privacy/" target="_blank" rel="noopener noreferrer">Privacy Policy</a>.</span></label></div> ')
def forms_fix(t, f):
    # 5. new options
    def add_opt(sel_name, new_opt):
        nonlocal t
        idpart = r'[^>]*id="modal-lead-[^"]*"' if f.startswith(PUB + '/designer/') else ''
        pat = rf'(<select\b{idpart}[^>]*name="{sel_name}"[^>]*>(?:(?!</select>).)*?)(<option value="Other">Other</option>)(</select>)'
        def r(m):
            if new_opt in m.group(1): return m.group(0)
            return m.group(1) + f'<option value="{new_opt}">{new_opt}</option>' + m.group(2) + m.group(3)
        t2, n = re.subn(pat, r, t, flags=re.S)
        if t2 != t: note(f'Forms: "{new_opt}" added', n); t = t2
    add_opt('project_type', 'Commercial build-out')
    add_opt('building_type', 'Commercial / Office / Retail')
    # 1. chat widget: two separate checkboxes + CSS + JS
    t = re.sub(r'<style id="chat-consent-css">.*?</style>', lambda m: CHAT_CSS, t, flags=re.S)
    if 'id="chat-form"' in t and 'chat-consent-terms' not in t:
        t = rex(t, r'(<button type="submit" class="chat-send-btn")', lambda m: CHAT_BLOCK + m.group(1), 'Chat form: Terms (required) + SMS opt-in (unchecked) checkboxes added')
        t = rex(t, r'(</head>)', lambda m: CHAT_CSS + m.group(1), 'Chat form: consent CSS added', flags=0)
        old = "    if (!valid) return;\n\n    // Hide form, show success"
        new = ("    const termsInput = form.querySelector('#chat-consent-terms');\n"
               "    const termsRow = form.querySelector('[data-chat-terms]');\n"
               "    if (termsInput && !termsInput.checked) { termsRow?.classList.add('is-invalid'); if (valid) termsInput.focus(); valid = false; }\n"
               "    else termsRow?.classList.remove('is-invalid');\n\n"
               "    if (!valid) return;\n\n    // Hide form, show success")
        assert old in t, f
        t = t.replace(old, new); note('Chat form: Terms checkbox validation added')
        old = 'await window.trimocoSubmit({name,phone,message},"Chat widget");'
        new = 'await window.trimocoSubmit({name,phone,message,consent:String(data.get(\'consent\') ?? \'\'),sms_consent:String(data.get(\'sms_consent\') ?? \'\')},"Chat widget");'
        assert old in t, f
        t = t.replace(old, new); note('Chat form: consent values passed to submit')
        old = "  form?.querySelectorAll('.chat-input').forEach((input) => {"
        new = ("  form?.querySelector('#chat-consent-terms')?.addEventListener('change', () => form.querySelector('[data-chat-terms]')?.classList.remove('is-invalid'));\n" + old)
        assert old in t, f
        t = t.replace(old, new)
    return t

FORMS_JS_OLD = '''          consent: a.consent || "", sms_consent: a.sms_consent || "no", page: location.href, source: source'''
FORMS_JS_NEW = '''          terms_consent: a.consent === "yes" ? "yes" : "no",
          sms_consent: a.sms_consent === "yes" ? "yes" : "no",
          sms_consent_timestamp: new Date().toISOString(),
          sms_consent_disclosure: SMS_DISCLOSURE,
          page: location.href, source: source'''
def forms_js():
    for f in (PUB + '/js/forms.js', ROOT + '/build/forms.js'):
        t = rd(f)
        if 'sms_consent_timestamp' in t: continue
        assert FORMS_JS_OLD in t
        t = t.replace(FORMS_JS_OLD, FORMS_JS_NEW)
        t = t.replace('  var ENDPOINT =', '  // Exact opt-in wording shown next to the SMS checkbox; stored with every submission as the consent record.\n'
                      '  var SMS_DISCLOSURE = "' + SMS_NOTE + ' See our Privacy Policy (https://www.trimoco.com/privacy/).";\n  var ENDPOINT =', 1)
        wr(f, t); note('forms.js updated: sms_consent yes/no + sms_consent_timestamp + disclosure wording on every submission')

# =========================================================== 10b. project-card thumbnails
FINISHED = {  # unfinished (new name) -> (finished image base name, new card title)
 'chelsea-drywall-metal-ceiling-framing': ('chelsea-bath-finished-01-shower-glass-tile', 'Finished Bathroom Renovation with Glass Shower', 'Drywall Installation and Ceiling Framing'),
 'chelsea-bathroom-shower-cement-board-niche': ('chelsea-bath-finished-02-vanity-mirror-faucet', 'Finished Bathroom Vanity and Tile Work', 'Drywall Installation and Finishing'),
 'soho-black-framed-window-wood-accent-wall': ('soho-extra-01-freestanding-tub', 'Freestanding Tub Bathroom Renovation', 'Modern Window Installation with Trim'),
 'soho-drywall-outlet-thermostat-boxes': ('soho-extra-02-walk-in-shower', 'Walk-In Shower Bathroom Renovation', 'Drywall Installation and Electrical Rough-In'),
}
def alt_for(base):
    for f in (PUB + '/projects/chelsea-manhattan-bathroom-renovation/index.html', PUB + '/projects/soho-manhattan-bathroom-walk-in-shower/index.html'):
        t = rd(f)
        for m in re.finditer(r'<img\b[^>]*>', t):
            if f'thumbs/{base}.webp' in m.group(0):
                a = re.search(r'alt="([^"]*)"', m.group(0)); return a.group(1)
    raise SystemExit('no alt for ' + base)
def thumbs_fix(t, f):
    rel = os.path.relpath(f, PUB)
    if rel.startswith('projects/') and rel != 'projects/index.html': return t       # a project's own page keeps its in-progress gallery
    if rel == 'services/carpenter/drywall-and-framing/index.html': return t        # drywall service page: process photo is on-topic
    def card(m):
        blk = m.group(0)
        for old, (new, title, oldtitle) in FINISHED.items():
            if f'thumbs/{old}.webp' not in blk: continue
            alt = alt_for(new)
            def img(mi):
                tag = mi.group(0)
                if f'thumbs/{old}.webp' not in tag: return tag
                tag = re.sub(r'src="/images/projects/thumbs/' + old + r'\.webp"', f'src="/images/projects/thumbs/{new}.webp"', tag)
                tag = re.sub(r'srcset="[^"]*"', f'srcset="/images/projects/thumbs/{new}.webp 540w, /images/projects/{new}.webp 540w"' if new.startswith('chelsea') else
                             f'srcset="/images/projects/thumbs/{new}.webp 800w, /images/projects/{new}.webp {"1400" if "tub" in new else "1050"}w"', tag)
                tag = re.sub(r'alt="[^"]*"', 'alt="' + alt + '"', tag)
                return tag
            blk = re.sub(r'<img\b[^>]*>', img, blk)
            blk = blk.replace(f'aria-label="{oldtitle}"', f'aria-label="{title}"')
            note('Project cards: unfinished thumbnail swapped for finished photo')
        return blk
    return re.sub(r'<article\b.*?</article>', card, t, flags=re.S)

# =========================================================== 8. OG images
def og_fix(t, f):
    m = re.search(r'<meta property="og:image" content="([^"]+)">', t)
    if not m:
        url = BASE + '/images/og-home.jpg'
        if '<meta charset="utf-8">' in t and 'noindex' in t:
            t = t.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta property="og:image" content="%s">' % url, 1)
            m = re.search(r'<meta property="og:image" content="([^"]+)">', t); note('OG: image added to redirect stub')
        else:
            raise SystemExit('no og:image and not a stub: ' + f)
    url = m.group(1)
    assert url.startswith(BASE + '/'), url
    p = PUB + url[len(BASE):]
    assert os.path.exists(p), ('og:image file missing', f, url)
    w, h = Image.open(p).size
    if 'og:image:width' not in t:
        t = t.replace(m.group(0), m.group(0) + f'<meta property="og:image:width" content="{w}"><meta property="og:image:height" content="{h}">', 1)
        note('OG: width/height added')
    return t

# =========================================================== 11. sitemap lastmod
def head_text(rel):
    r = subprocess.run(['git', 'show', 'HEAD:public/' + rel], cwd=ROOT, capture_output=True)
    return r.stdout.decode('utf-8', 'replace') if r.returncode == 0 else None
def git_date(rel):
    r = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', 'public/' + rel], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip()
def sitemap_fix():
    f = PUB + '/sitemap.xml'; t = rd(f)
    def one(m):
        loc = m.group(1)
        path = loc[len(BASE):] if loc.startswith(BASE) else loc
        rel = path.lstrip('/') + ('index.html' if path.endswith('/') else '')
        cur = rd(PUB + '/' + rel) if os.path.exists(PUB + '/' + rel) else None
        old = head_text(rel)
        d = TODAY if (cur is not None and cur != old) else (git_date(rel) or TODAY)
        return m.group(0).replace('</loc>', f'</loc><lastmod>{d}</lastmod>', 1)
    t = re.sub(r'<url><loc>([^<]+)</loc>(?!<lastmod>)(?:(?!</url>).)*</url>', lambda m: one(m) if '<lastmod>' not in m.group(0) else m.group(0), t)
    wr(f, t)
    n = len(re.findall('<lastmod>', t)); note('sitemap.xml: lastmod entries', n)
    f2 = PUB + '/sitemap-index.xml'; t2 = rd(f2)
    if '<lastmod>' not in t2:
        wr(f2, t2.replace('sitemap.xml</loc>', f'sitemap.xml</loc><lastmod>{TODAY}</lastmod>'))

# =========================================================== llms.txt
def llms_fix():
    f = PUB + '/llms.txt'; t = rd(f)
    t = rep(t, 'and the contact form typically gets a response within 1 hour.', 'and we respond within 1 hour, Monday to Saturday, 8:00 AM to 6:00 PM.', 'llms.txt: response time')
    t = rep(t, 'general contractor projects in NYC and Long Island.', 'general contractor projects in Manhattan, NYC and Long Island.', 'llms.txt: projects line')
    t = rep(t, 'homes and businesses across Long Island and New York City.', 'homes and businesses across Manhattan, New York City and Long Island.', 'llms.txt: electrician line')
    wr(f, t)

def main():
    do_renames()
    forms_js()
    kitchen_fix()
    for f in pages(include_designer=True):
        t = rd(f); o = t
        t = text_fixes(t, f)
        t = plumber_fix(t, f)
        t = forms_fix(t, f)
        t = thumbs_fix(t, f)
        if t != o: wr(f, t)
    # OG on every page (designer pages get width/height too; that is metadata only)
    for f in sorted(glob.glob(PUB + '/**/*.html', recursive=True)):
        t = rd(f); o = t
        t = og_fix(t, f)
        if t != o: wr(f, t)
    llms_fix()
    sitemap_fix()
    apply_image_fixes_all()
    print(json.dumps(LOG, indent=1))
if __name__ == '__main__':
    main()
