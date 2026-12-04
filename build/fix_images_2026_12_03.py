#!/usr/bin/env python3
"""Remove the Chelsea radiator-cover photo (brown paper and blue painter's tape
on the window) from every page, and replace the co-op/condo section images with
a finished West Village kitchen already on the site.

Idempotent. Does not delete image files. Preview only until approved.
"""
import glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = ROOT + '/public'
BASE = 'https://www.trimoco.com'

# The only photo of the Chelsea radiator-cover project. Leave the file on disk.
HIDDEN_PHOTO = 'chelsea-custom-radiator-cover-window-sill.webp'
HIDDEN_SLUG = 'chelsea-manhattan-radiator-cover'

# Finished Manhattan apartment kitchen already on the site (West Village project).
COOP_FILE = 'west-village-kitchen-cream-walnut-cabinets.webp'
COOP_SRC = f'/images/projects/{COOP_FILE}'
COOP_THUMB = f'/images/projects/thumbs/{COOP_FILE}'
COOP_ALT = (
    'Finished West Village apartment kitchen with cream and walnut cabinets, '
    'veined marble counters and backsplash, a brass faucet, and a walnut peninsula, '
    'West Village, Manhattan'
)
COOP_HREF = '/projects/west-village-marble-kitchen-bathroom-renovation/'
COOP_ARIA = 'View project photos: West Village, Manhattan: Marble Kitchen and Bathroom Renovation'
COOP_COUNT = 12  # badge on the West Village project

RADIATOR_DESC = 'A custom radiator cover and a new window sill by Trimoco LLC in Chelsea, Manhattan.'
OG_HOME = f'{BASE}/images/og-home.jpg'

esc = lambda t: html.escape(t, quote=True)


def _tag_end(t, start):
    m = re.match(r'<(\w+)', t[start:])
    if not m:
        return -1
    tag = m.group(1)
    depth = 0
    for mm in re.compile(r'<(/?)' + tag + r'\b[^>]*?(/?)>').finditer(t, start):
        if mm.group(1):
            depth -= 1
        elif not mm.group(2):
            depth += 1
        if depth == 0:
            return mm.end()
    return -1


def _remove_hidden_cards(s):
    """Drop article/figure/card wrappers whose only job is to show the hidden photo."""
    needle = HIDDEN_PHOTO
    guard = 0
    pos = 0
    while guard < 80:
        guard += 1
        i = s.find(needle, pos)
        if i < 0:
            break
        abs0 = max(0, i - 3000)
        window = s[abs0:i]

        def last(pat):
            ms = list(re.finditer(pat, window))
            return (abs0 + ms[-1].start()) if ms else None

        start = last(r'<figure\b') or last(r'<article\b') or last(
            r'<a href="/projects/' + re.escape(HIDDEN_SLUG) + r'/"'
        )
        if start is None:
            pos = i + len(needle)
            continue
        end = _tag_end(s, start)
        if end < 0 or end <= i or needle not in s[start:end]:
            pos = i + len(needle)
            continue
        s = s[:start] + s[end:]
        pos = start
    return s


def _empty_pg_grid(s):
    """If the project-photos grid has no figures left, leave an empty grid
    so apply_scope can still find its insertion point."""
    def repl(m):
        inner = m.group(1)
        if '<figure' in inner or '<img' in inner:
            return m.group(0)
        return '<div class="pg-grid"></div>'
    return re.sub(r'<div class="pg-grid">(.*?)</div>', repl, s, count=1, flags=re.S)


def _strip_lightbox_if_empty(s):
    if re.search(r'<div class="pg-grid">\s*<figure', s):
        return s
    s = re.sub(r'<dialog id="lb"[^>]*>.*?</dialog>', '', s, count=1, flags=re.S)
    s = re.sub(r'<script type="application/json" id="lb-data">.*?</script>', '', s, count=1, flags=re.S)
    return s


def _fix_radiator_project_page(s):
    """Project page keeps its title, Scope of Work and 'More projects', but no photo."""
    # Photo count in the hero line: "Chelsea, Manhattan · 1 photo"
    s = re.sub(
        r'(Chelsea, Manhattan)(?:</a>)?\s*·\s*\d+\s+photos?',
        r'\1',
        s,
    )
    s = s.replace(
        'Photos from this Trimoco LLC project. Tap any photo to enlarge it, then swipe or use the arrow keys to browse.',
        RADIATOR_DESC,
    )
    # Meta / social descriptions that still mention the photo count.
    s = re.sub(
        r'\d+ photos? of a renovation in Chelsea, Manhattan by Trimoco LLC: a custom radiator cover and a new window sill\.',
        RADIATOR_DESC,
        s,
    )
    s = re.sub(
        r'(<meta (?:property|name)="(?:og:image|twitter:image)" content=")[^"]*(' + re.escape(HIDDEN_PHOTO) + r')"',
        r'\1' + OG_HOME + '"',
        s,
    )
    # Schema ImageGallery: drop the hidden image object(s).
    def ld(m):
        try:
            d = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        changed = False
        if isinstance(d, dict) and 'image' in d:
            imgs = d['image']
            if isinstance(imgs, list):
                kept = [im for im in imgs if HIDDEN_PHOTO not in json.dumps(im)]
                if len(kept) != len(imgs):
                    d['image'] = kept
                    changed = True
            elif isinstance(imgs, (str, dict)) and HIDDEN_PHOTO in json.dumps(imgs):
                d['image'] = []
                changed = True
        if isinstance(d, dict) and isinstance(d.get('description'), str) and '1 photo' in d['description'] and 'radiator' in d['description']:
            d['description'] = RADIATOR_DESC
            changed = True
        if not changed:
            return m.group(0)
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'
    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, s, flags=re.S)
    s = _empty_pg_grid(s)
    s = _strip_lightbox_if_empty(s)
    return s


def _replace_coop_images(s, rel):
    """Swap the co-op/condo section photos for the finished West Village kitchen."""
    # 1) Co-op service page: hero background + the main content figure (SoHo tub).
    if 'co-op-condo-renovation' in rel.replace('\\', '/'):
        s = s.replace(
            "/images/projects/soho-extra-01-freestanding-tub.webp",
            COOP_SRC,
        )
        # The content figure: honest alt, dimensions, link to the West Village project.
        def fig(m):
            tag = m.group(0)
            tag = re.sub(r'alt="[^"]*"', f'alt="{esc(COOP_ALT)}"', tag, count=1)
            tag = re.sub(r'title="[^"]*"', f'title="{esc(COOP_ALT)}"', tag, count=1)
            tag = re.sub(r'width="\d+"', 'width="1003"', tag, count=1)
            tag = re.sub(r'height="\d+"', 'height="1200"', tag, count=1)
            tag = re.sub(
                r'<a href="/projects/soho-manhattan-bathroom-walk-in-shower/" class="proj-link" aria-label="[^"]*"></a>',
                f'<a href="{COOP_HREF}" class="proj-link" aria-label="{esc(COOP_ARIA)}"></a>',
                tag,
                count=1,
            )
            tag = re.sub(
                r'<span class="proj-badge">\d+ photos</span>',
                f'<span class="proj-badge">{COOP_COUNT} photos</span>',
                tag,
                count=1,
            )
            return tag
        s = re.sub(
            r'<figure class="relative mb-8 overflow-hidden rounded-xl[^"]*"[^>]*>.*?</figure>',
            fig,
            s,
            count=1,
            flags=re.S,
        )
        # If the figure regex missed, still fix a leftover SoHo proj-link next to the new img.
        s = re.sub(
            r'(<img [^>]*src="' + re.escape(COOP_SRC) + r'"[^>]*>)\s*'
            r'<a href="/projects/soho-manhattan-bathroom-walk-in-shower/" class="proj-link" aria-label="[^"]*"></a>',
            rf'\1<a href="{COOP_HREF}" class="proj-link" aria-label="{esc(COOP_ARIA)}"></a>',
            s,
            count=1,
        )

    # 2) Home page Manhattan card captioned "Co-ops, condos and pre-war apartments."
    if rel in ('/index.html', 'index.html', '/'):
        def home_img(m):
            return (
                f'<img src="{COOP_THUMB}" srcset="{COOP_THUMB} 800w, {COOP_SRC} 1003w" '
                f'sizes="(max-width: 640px) 92vw, 640px" '
                f'alt="{esc(COOP_ALT)}" title="{esc(COOP_ALT)}" '
                f'width="800" height="957" loading="lazy" decoding="async" '
                f'class="absolute inset-0 h-full w-full object-cover opacity-80">'
            )
        s = re.sub(
            r'<img src="/images/service-areas/manhattan-ny\.webp"[^>]*>',
            home_img,
            s,
            count=1,
        )
        # Idempotent re-run: if already swapped, refresh alt/title only (already correct).
        if COOP_THUMB in s or COOP_SRC in s:
            pass

    # 3) Manhattan area page hero (same stock photo, page is titled around co-op & condo work).
    if 'areas/manhattan-ny' in rel.replace('\\', '/'):
        s = s.replace(
            "url('/images/service-areas/manhattan-ny.webp')",
            f"url('{COOP_SRC}')",
        )
        # Don't touch manhattan-ny-secondary.webp (the brownstone exterior).
    return s


def apply_image_fixes(s, rel=''):
    """Idempotent HTML transform."""
    rel = rel.replace('\\', '/')
    if HIDDEN_PHOTO in s or HIDDEN_SLUG in rel:
        s = _remove_hidden_cards(s)
        if HIDDEN_SLUG in rel:
            s = _fix_radiator_project_page(s)
        # Leftover og/twitter tags that still point at the hidden photo.
        if HIDDEN_PHOTO in s and HIDDEN_SLUG in rel:
            s = re.sub(
                r'<meta (?:property|name)="(?:og:image|twitter:image)" content="[^"]*' + re.escape(HIDDEN_PHOTO) + r'"[^>]*>',
                f'<meta property="og:image" content="{OG_HOME}">',
                s,
            )
            s = re.sub(
                r'<meta (?:property|name)="twitter:image" content="{OG_HOME}">',
                f'<meta name="twitter:image" content="{OG_HOME}">',
                s,
            )
    s = _replace_coop_images(s, rel)
    return s


def _patch_projects_json():
    path = PUB + '/data/projects.json'
    if not os.path.exists(path):
        return False
    data = json.load(open(path))
    changed = False
    if isinstance(data, list):
        for rec in data:
            photos = rec.get('photos') or []
            kept = [p for p in photos if HIDDEN_PHOTO not in json.dumps(p)]
            if len(kept) != len(photos):
                rec['photos'] = kept
                changed = True
            desc = rec.get('description') or ''
            if rec.get('id') == HIDDEN_SLUG and ('1 photo' in desc or 'photo of a renovation' in desc):
                rec['description'] = RADIATOR_DESC
                changed = True
    if changed:
        json.dump(data, open(path, 'w'), indent=1, ensure_ascii=False)
        open(path, 'a').write('\n')
    return changed


def _patch_project_groups():
    path = ROOT + '/build/project-groups.json'
    if not os.path.exists(path):
        return False
    data = json.load(open(path))
    changed = False
    items = data if isinstance(data, list) else data.values()
    for g in items:
        if not isinstance(g, dict):
            continue
        if g.get('slug') == HIDDEN_SLUG or (g.get('photos') and any(HIDDEN_PHOTO in str(p) for p in g['photos'])):
            photos = [p for p in g.get('photos', []) if HIDDEN_PHOTO not in str(p)]
            if photos != g.get('photos'):
                g['photos'] = photos
                changed = True
            # orig_titles can stay; they are not rendered.
    if changed:
        json.dump(data, open(path, 'w'), indent=1)
        open(path, 'a').write('\n')
    return changed


def apply_all():
    """Patch every public HTML file plus the two project data JSON files."""
    n_html = 0
    for f in sorted(glob.glob(PUB + '/**/*.html', recursive=True)):
        rel = '/' + os.path.relpath(f, PUB).replace('\\', '/')
        t0 = open(f).read()
        t = apply_image_fixes(t0, rel)
        if t != t0:
            open(f, 'w').write(t)
            n_html += 1
    n_json = int(_patch_projects_json()) + int(_patch_project_groups())
    return n_html, n_json


if __name__ == '__main__':
    n_html, n_json = apply_all()
    # Verify
    left = []
    for f in glob.glob(PUB + '/**/*', recursive=True):
        if not os.path.isfile(f):
            continue
        if f.endswith(('.webp', '.jpg', '.jpeg', '.png', '.mp4')):
            continue  # files themselves stay on disk
        # the rename map in build scripts is outside public/
        try:
            if HIDDEN_PHOTO in open(f, errors='replace').read():
                left.append(os.path.relpath(f, PUB))
        except Exception:
            pass
    print(json.dumps({'html_changed': n_html, 'json_changed': n_json, 'hidden_photo_left_in_public_text': left}, indent=2))
