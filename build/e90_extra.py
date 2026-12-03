# Extra stills for the existing 90th Street, Manhattan bathroom page (owner, 2026-12-02).
# Run from repo root: python3 build/e90_extra.py
# Does not invent a year. Location stays "90th Street, Manhattan" (no building number).
# Source JPEGs are read from STAGE; EXIF is dropped by re-encoding to WebP.
import os, re, json, html
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = ROOT + '/public'
STAGE = '/workspace/e90-add-dec2/new'  # 06 vanity-mirror source is t623u/8a19d554.jpg; do not re-run this script on an already-patched tree
SLUG = '90th-street-manhattan-bathroom-tile-renovation'
TITLE = '90th Street, Manhattan: Master Bathroom Tile Renovation'
BASE = 'https://www.trimoco.com'
esc = lambda t: html.escape(t, quote=True)

# Keepers after visual review + dHash against the 3 live photos (distance 40 threshold).
# Vanity source is cropped to remove open electrical boxes on the left wall.
PHOTOS = [
    dict(file='e90-extra-01-shower-fixtures.webp', src='754f4432.jpg', crop=None,
         alt='Chrome rain shower head, handheld sprayer and valve trim on ribbed gray wall tile, with marble-shelf niches, 90th Street, Manhattan',
         title='Master Bathroom Shower Fixtures'),
    dict(file='e90-extra-02-window-niches.webp', src='02088a24.jpg', crop=None,
         alt='Shower window and three built-in niches with marble shelves in ribbed gray tile, 90th Street, Manhattan',
         title='Master Bathroom Shower Niches and Window'),
    dict(file='e90-extra-03-marble-bench.webp', src='288b0a4b.jpg', crop=None,
         alt='Built-in shower bench with a marble slab top and hexagon marble tile face, 90th Street, Manhattan',
         title='Master Bathroom Shower Bench'),
    dict(file='e90-extra-04-oak-vanity.webp', src='36d75874.jpg', crop=(0.16, 0, 1, 1),
         alt='Oak fluted vanity with a white counter, sink and chrome faucet, 90th Street, Manhattan',
         title='Master Bathroom Oak Vanity'),
    dict(file='e90-extra-06-vanity-mirror.webp', src='8a19d554.jpg', crop=None,
         alt='Framed vanity mirror with two glass sconces over an oak vanity and chrome faucet, 90th Street, Manhattan',
         title='Master Bathroom Vanity Mirror and Sconces'),
    dict(file='e90-extra-05-niches-during.webp', src='7bfda6d6.jpg', crop=None,
         alt='Shower niches being tiled, with waterproofing still visible, during the bathroom renovation, 90th Street, Manhattan',
         title='Master Bathroom Niche Tiling in Progress'),
]

DESC = ('9 photos of a renovation on 90th Street, Manhattan by Trimoco LLC: '
        'ribbed green-gray wall tile, a shower with built-in niches and a marble bench, '
        'a hexagon marble floor, and an oak vanity with a framed mirror and sconces.')

# Skipped (not encoded): see module docstring in apply report.


def encode():
    imgdir = PUB + '/images/projects'
    thdir = imgdir + '/thumbs'
    os.makedirs(thdir, exist_ok=True)
    out = []
    for p in PHOTOS:
        im = Image.open(os.path.join(STAGE, p['src'])).convert('RGB')  # drops EXIF/GPS
        if p['crop']:
            l, t, r, b = p['crop']
            w, h = im.size
            im = im.crop((int(w * l), int(h * t), int(w * r), int(h * b)))
        full = im.copy()
        full.thumbnail((1400, 1400))
        dst = imgdir + '/' + p['file']
        full.save(dst, 'WEBP', quality=70, method=6)
        thumb = full.copy()
        thumb.thumbnail((800, 1067))
        thumb.save(thdir + '/' + p['file'], 'WEBP', quality=62, method=6)
        W, H = full.size
        tw, th = thumb.size
        # Confirm no exif left on the webp
        if Image.open(dst).info.get('exif'):
            raise SystemExit('EXIF still present on ' + dst)
        out.append(dict(file=p['file'], alt=p['alt'], title=p['title'], W=W, H=H, tw=tw, th=th))
        print('encoded', p['file'], W, H, 'thumb', tw, th, 'bytes', os.path.getsize(dst), os.path.getsize(thdir + '/' + p['file']))
    return out


def figure(item, index, total):
    f, alt = item['file'], esc(item['alt'])
    return (
        f'<figure class="m-0"><button type="button" class="pg-item" data-lb-index="{index}" '
        f'aria-label="Enlarge photo {index+1} of {total}: {alt}">'
        f'<img src="/images/projects/thumbs/{f}" '
        f'srcset="/images/projects/thumbs/{f} {item["tw"]}w, /images/projects/{f} {item["W"]}w" '
        f'sizes="(max-width: 640px) 92vw, 380px" alt="{alt}" width="{item["tw"]}" height="{item["th"]}" '
        f'loading="lazy" decoding="async"></button>'
        f'<figcaption class="pg-cap">{alt}</figcaption></figure>'
    )


def bump_badges(s):
    def maybe(m):
        a, b = max(0, m.start() - 900), min(len(s), m.end() + 900)
        window = s[a:b]
        if (SLUG in window or TITLE in window or 'drive_1xU-S-feI2FXxSj' in window
                or '90th-street-shower-gray-tile-dual-showerheads' in window):
            return m.group(0).replace('3 photos', '8 photos', 1)
        return m.group(0)
    s2 = re.sub(r'<span class="proj-badge">3 photos</span>', maybe, s)
    s2 = s2.replace('90th Street, Manhattan · 3 photos', '90th Street, Manhattan · 8 photos')
    s2 = s2.replace(
        '3 photos of a renovation on 90th Street, Manhattan by Trimoco LLC: ribbed green-gray wall tile and a shower with built-in niches.',
        DESC,
    )
    return s2


def apply_page(items):
    path = f'{PUB}/projects/{SLUG}/index.html'
    s = open(path).read()
    total = 3 + len(items)
    # Fix existing "of 3" labels
    s = s.replace(' of 3: ', f' of {total}: ')
    s = bump_badges(s)
    for prop in ['description', 'og:description', 'twitter:description']:
        s = re.sub(
            rf'<meta (property|name)="{prop}" content="[^"]*">',
            rf'<meta \1="{prop}" content="{esc(DESC)}">',
            s,
        )
    # Append figures before </div> that closes pg-grid
    figs = ''.join(figure(it, 3 + i, total) for i, it in enumerate(items))
    if '</div>' not in s[s.index('<div class="pg-grid">'):s.index('<div class="pg-grid">') + 8000]:
        raise SystemExit('could not find pg-grid close')
    s = s.replace('</figcaption></figure></div>', '</figcaption></figure>' + figs + '</div>', 1)
    # Lightbox
    m = re.search(r'(<script type="application/json" id="lb-data">)(.*?)(</script>)', s, re.S)
    if not m:
        raise SystemExit('missing lb-data')
    lb = json.loads(m.group(2))
    for it in items:
        lb.append({'src': '/images/projects/' + it['file'], 'alt': it['alt']})
    s = s[:m.start()] + m.group(1) + json.dumps(lb, ensure_ascii=False) + m.group(3) + s[m.end():]
    # ImageGallery JSON-LD: find the block whose @type is ImageGallery
    def patch_ld(m):
        d = json.loads(m.group(1))
        types = d.get('@type')
        if types == 'ImageGallery' or (isinstance(types, list) and 'ImageGallery' in types):
            d['description'] = DESC
            for it in items:
                d.setdefault('image', []).append({
                    '@type': 'ImageObject',
                    'contentUrl': BASE + '/images/projects/' + it['file'],
                    'caption': it['alt'],
                })
            return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'
        # other ld that may copy the old 3-photo description
        blob = json.dumps(d, ensure_ascii=False)
        if '3 photos of a renovation on 90th Street' in blob:
            d['description'] = DESC if d.get('description', '').startswith('3 photos of a renovation on 90th Street') else d.get('description')
            return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'
        return m.group(0)
    s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', patch_ld, s, flags=re.S)
    open(path, 'w').write(s)
    print('updated', path)


def apply_sitewide():
    n = 0
    for dirpath, _, files in os.walk(PUB):
        for fn in files:
            if not fn.endswith(('.html', '.json', '.txt')):
                continue
            path = os.path.join(dirpath, fn)
            if path.endswith(f'/projects/{SLUG}/index.html'):
                continue  # already applied
            s = open(path).read()
            if SLUG not in s and 'drive_1xU-S-feI2FXxSj' not in s and TITLE not in s:
                continue
            s2 = bump_badges(s)
            if s2 != s:
                open(path, 'w').write(s2)
                n += 1
                print('badge/desc updated', os.path.relpath(path, PUB))
    print('sitewide files patched:', n)


def apply_projects_json(items):
    path = PUB + '/data/projects.json'
    data = json.load(open(path))
    hit = False
    for rec in data:
        if rec.get('id') == SLUG:
            rec['description'] = DESC
            for it in items:
                rec['photos'].append({
                    'file': '/images/projects/' + it['file'],
                    'thumb': '/images/projects/thumbs/' + it['file'],
                    'alt': it['alt'],
                })
            hit = True
    if not hit:
        raise SystemExit('E90 missing from projects.json')
    json.dump(data, open(path, 'w'), indent=2, ensure_ascii=False)
    open(path, 'a').write('\n')
    print('updated', path)


def apply_groups(items):
    path = ROOT + '/build/project-groups.json'
    data = json.load(open(path))
    hit = False
    for rec in data:
        if rec.get('slug') == SLUG:
            for it in items:
                if it['file'] not in rec['photos']:
                    rec['photos'].append(it['file'])
                    rec.setdefault('orig_titles', []).append(it['title'])
            hit = True
    if not hit:
        raise SystemExit('E90 missing from project-groups.json')
    json.dump(data, open(path, 'w'), indent=2, ensure_ascii=False)
    open(path, 'a').write('\n')
    print('updated', path)


def patch_projects_py_desc():
    """Keep DESC in projects.py in step with the published copy."""
    path = ROOT + '/build/projects.py'
    s = open(path).read()
    old = "E90:'ribbed green-gray wall tile and a shower with built-in niches'"
    new = ("E90:'ribbed green-gray wall tile, a shower with built-in niches and a marble bench, "
           "a hexagon marble floor, and an oak vanity'")
    if old in s:
        s = s.replace(old, new, 1)
        open(path, 'w').write(s)
        print('updated DESC in build/projects.py')
    elif new in s:
        print('DESC already updated in build/projects.py')
    else:
        print('WARN: could not find E90 DESC to patch in projects.py')


def main():
    items = encode()
    apply_page(items)
    apply_sitewide()
    apply_projects_json(items)
    apply_groups(items)
    patch_projects_py_desc()
    # sanity
    page = open(f'{PUB}/projects/{SLUG}/index.html').read()
    assert 'e90-extra-01-shower-fixtures.webp' in page
    assert 'e90-extra-05-niches-during.webp' in page
    assert '8 photos' in page
    assert '3 photos of a renovation on 90th Street' not in page
    assert 'East 90th' not in page  # keep existing location wording
    lb = json.loads(re.search(r'<script type="application/json" id="lb-data">(.*?)</script>', page, re.S).group(1))
    assert len(lb) == 8, len(lb)
    print('OK: gallery now has', len(lb), 'photos')


if __name__ == '__main__':
    main()
