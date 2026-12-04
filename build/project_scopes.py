# Scope of Work text for the 11 older project pages, written from the photos
# visible on each page (preview 2026-12-03). Noun-phrase bullets, matching the
# newer case-study cs-scope markup. Do not invent years, sizes, budgets, permits,
# hidden trades, client names or street addresses.
import html, re

SCOPE = {
    'west-village-marble-kitchen-bathroom-renovation': [
        'Two-tone kitchen cabinetry: white uppers and walnut bases and a tall pantry, with brass hardware',
        'Veined marble-look slab counters, backsplash and peninsula; stainless steel gas range and microwave; undermount sink with a brass faucet',
        'Wood parquet flooring and a drum-shade ceiling light',
        'Bathroom with marble-look wall slabs, a glass shower, a rain shower head and brass fixtures',
        'Walnut vanity with a marble-look top, copper penny tile on the floor and as a wall accent, and a three-light vanity fixture',
        'Painted walls in gray and blue-gray, white trim, and black interior doors',
    ],
    'upper-west-side-west-end-avenue-kitchen-renovation': [
        'White shaker cabinetry, including glass-front upper cabinets and a tall pantry cabinet',
        'Black counters and a white subway tile backsplash',
        'Stainless steel gas range and range hood',
        'Dark wood floors and glass globe ceiling lights',
    ],
    'chelsea-manhattan-kitchen-cabinetry-backsplash': [
        'Light blue-gray flat-panel cabinetry with brushed-metal bar pulls, including tall pantry cabinets',
        'Gray subway tile backsplash, with darker subway tile around the window',
        'Veined stone counters and an undermount sink with a brushed-metal faucet',
        'Stainless steel gas range and refrigerator; under-cabinet lighting and recessed ceiling lights',
        'Wood floors',
    ],
    'chelsea-manhattan-green-kitchen-cabinetry': [
        'Olive-green flat-panel cabinetry with metal bar pulls, including tall pantry cabinets',
        'White counters and a light mosaic tile backsplash',
        'Stainless steel gas range, microwave and dishwasher; undermount sink with a tall faucet',
        'Wood floors and recessed ceiling lights',
    ],
    'soho-manhattan-bathroom-walk-in-shower': [
        'White flat-panel kitchen cabinetry, stainless steel appliances and a veined stone waterfall island',
        'Light wood floors and white painted walls',
        'Bathroom with large-format beige tile, a glass shower, a rain shower head and a wall-hung sink',
        'Second bathroom with a freestanding tub in a glass wet room, a floating white vanity and a mirrored medicine cabinet',
        'White built-in shelving beside a fireplace, and a closet with built-in shelves, drawers and a mirrored panel',
        'Recessed lighting',
    ],
    '90th-street-manhattan-bathroom-tile-renovation': [
        'Gray stacked linear wall tile in the shower, with three recessed niches and a tiled window surround',
        'White marble-look hexagon floor tile; small white hexagon tile and a marble-look bench in the shower',
        'Chrome rain shower head and a handheld sprayer on a slide bar',
        'Light wood vanity with fluted drawer fronts, a white counter, an undermount sink and a chrome faucet',
        'Framed mirror with a wall sconce on each side; recessed ceiling lighting',
    ],
    'astoria-queens-bathroom-renovation': [
        'White subway tile around a bathtub, with a chrome shower head, handheld sprayer and tub filler',
        'Wood vanity with a marble-look top and an undermount sink; a mirrored medicine cabinet and a two-globe vanity light',
        'White hexagon floor tile and a white toilet',
        'Beige textured tile at a tub surround',
    ],
    'chelsea-manhattan-bathroom-renovation': [
        'White subway tile with a mosaic accent band, including a recessed shower niche and a recessed toilet-paper niche',
        'Glass shower door, a shower head and a handheld sprayer',
        'Vanity sink with a chrome faucet and a mirrored cabinet',
        'Chrome towel warmer, a white toilet, light stone-look floor tile, and painted walls above the tile',
        'Framing, drywall and cement board (shown in progress)',
    ],
    'chelsea-manhattan-radiator-cover': [
        'White custom radiator cover with a decorative grille',
        'Painted paneled window surround and sill',
    ],
    'chelsea-manhattan-double-closet-doors': [
        'White recessed-panel double closet doors',
        'Glass knobs on metal backplates, and painted door casing',
    ],
    'lindenhurst-ny-modern-kitchen-custom-cabinetry': [
        'White shaker cabinetry with black bar pulls',
        'White marble-look counters and a kitchen island with a light blue-gray base',
        'White subway tile backsplash',
        'Stainless steel refrigerator, range, range hood and dishwasher; a black faucet',
        'Glass pendant lights and recessed ceiling lights',
        'Light wood-look plank flooring',
    ],
}

CSS = (
    '<style id="cs-scope-css">.cs-scope{background:var(--color-secondary-light,#f6f1e7);'
    'border:1px solid var(--color-card-warm-border,#e6dcc7);border-radius:.75rem;'
    'padding:1.25rem 1.5rem;margin-bottom:2.5rem}'
    '.cs-scope h2{font-size:1.5rem;font-weight:700;margin:0 0 .75rem}'
    '.cs-scope ul{margin:0;padding-left:1.15rem}'
    '.cs-scope li{margin:.35rem 0;line-height:1.5}</style>'
)

STANDARD_START = '<section class="section-pad" aria-label="Project photos"><div class="container-site"><div class="pg-grid">'
FINISHED_START = '<section class="section-pad" aria-label="Finished result"><div class="container-site"><h2 class="text-[clamp(1.5rem,3vw,2rem)] font-bold mb-6">Finished result</h2>'

def box_html(slug):
    items = SCOPE[slug]
    lis = ''.join(f'<li>{html.escape(x, quote=True)}</li>' for x in items)
    return f'<div class="cs-scope" data-scope-slug="{html.escape(slug, quote=True)}"><h2>Scope of Work</h2><ul>{lis}</ul></div>'

def _strip_existing(s):
    return re.sub(
        r'<div class="cs-scope" data-scope-slug="[^"]*">.*?</div>',
        '',
        s,
        count=1,
        flags=re.S,
    )

def apply_scope(s, slug):
    """Idempotent: add or refresh the Scope of Work box and its CSS on a project page."""
    if slug not in SCOPE:
        return s
    box = box_html(slug)
    if 'id="cs-scope-css"' not in s:
        if '</head>' not in s:
            raise ValueError(f'no </head> on page for {slug}')
        s = s.replace('</head>', CSS + '</head>', 1)
    s = _strip_existing(s)
    if slug == 'chelsea-manhattan-bathroom-renovation':
        if FINISHED_START not in s:
            raise ValueError('Finished result section missing')
        s = s.replace(
            FINISHED_START,
            '<section class="section-pad" aria-label="Finished result"><div class="container-site">'
            + box
            + '<h2 class="text-[clamp(1.5rem,3vw,2rem)] font-bold mb-6">Finished result</h2>',
            1,
        )
    else:
        if STANDARD_START not in s:
            raise ValueError(f'Project photos grid start missing on {slug}')
        s = s.replace(
            STANDARD_START,
            '<section class="section-pad" aria-label="Project photos"><div class="container-site">'
            + box
            + '<div class="pg-grid">',
            1,
        )
    return s


# Best cover photo (filename only) for the /projects/ index tile — one per older project.
COVER = {
    'west-village-marble-kitchen-bathroom-renovation': 'west-village-kitchen-herringbone-floor.webp',
    'upper-west-side-west-end-avenue-kitchen-renovation': 'upper-west-side-kitchen-cream-cabinets-quartz.webp',
    'chelsea-manhattan-kitchen-cabinetry-backsplash': 'chelsea-kitchen-gray-cabinets-subway-tile.webp',
    'chelsea-manhattan-green-kitchen-cabinetry': 'chelsea-olive-green-kitchen-cabinets.webp',
    'soho-manhattan-bathroom-walk-in-shower': 'soho-kitchen-white-cabinets-waterfall-island.webp',
    '90th-street-manhattan-bathroom-tile-renovation': '90th-street-bathroom-glass-shower-linear-tile.webp',
    'astoria-queens-bathroom-renovation': 'astoria-bathroom-subway-tile-floor-wood-vanity.webp',
    'chelsea-manhattan-bathroom-renovation': 'chelsea-bath-finished-01-shower-glass-tile.webp',
    # chelsea-manhattan-radiator-cover: only photo removed (taped window); no cover, no grid tile
    'chelsea-manhattan-double-closet-doors': 'chelsea-white-double-closet-doors.webp',
    'lindenhurst-ny-modern-kitchen-custom-cabinetry': 'lindenhurst-kitchen-white-cabinets-marble-island.webp',
}

# Photo counts on each project page (for the tile badge).
PHOTO_COUNT = {
    'west-village-marble-kitchen-bathroom-renovation': 12,
    'upper-west-side-west-end-avenue-kitchen-renovation': 3,
    'chelsea-manhattan-kitchen-cabinetry-backsplash': 6,
    'chelsea-manhattan-green-kitchen-cabinetry': 4,
    'soho-manhattan-bathroom-walk-in-shower': 14,
    '90th-street-manhattan-bathroom-tile-renovation': 9,
    'astoria-queens-bathroom-renovation': 3,
    'chelsea-manhattan-bathroom-renovation': 7,
    'chelsea-manhattan-radiator-cover': 0,
    'chelsea-manhattan-double-closet-doors': 1,
    'lindenhurst-ny-modern-kitchen-custom-cabinetry': 2,
}

def _older_slug(article):
    if 'data-cs="1"' in article:
        return None
    m = re.search(r'href="/projects/([^/"]+)/"', article)
    return m.group(1) if m else None

def _set_badge(article, n):
    article = re.sub(r'<span class="proj-badge">[^<]*</span>', '', article)
    if n > 1:
        badge = f'<span class="proj-badge">{n} photo{"s" if n != 1 else ""}</span>'
        # insert after the proj-link, matching existing markup
        article = re.sub(
            r'(<a href="/projects/[^"]+" class="proj-link"[^>]*></a>)',
            r'\1' + badge,
            article,
            count=1,
        )
    return article

def _use_cover_image(keep, parts, slug):
    cover = COVER.get(slug)
    if not cover:
        return keep
    # Prefer the existing card that already uses this cover, so srcset/alt/width stay correct.
    cover_card = None
    for a in parts:
        if cover in a:
            cover_card = a
            break
    if not cover_card:
        return keep
    keep_img = re.search(r'<img\b[^>]*>', keep)
    cover_img = re.search(r'<img\b[^>]*>', cover_card)
    if keep_img and cover_img and keep_img.group(0) != cover_img.group(0):
        img = cover_img.group(0)
        # first kept tile may have been loading=eager; preserve that if present
        if 'loading="eager"' in keep and 'loading="lazy"' in img:
            img = img.replace('loading="lazy"', 'loading="eager"', 1)
        keep = keep[:keep_img.start()] + img + keep[keep_img.end():]
    return keep

def dedupe_projects_index(s):
    """One tile per older project on /projects/; leave case-study tiles unchanged."""
    if 'id="projects-grid"' not in s:
        return s
    arts = list(re.finditer(r'<article class="project-card".*?</article>', s, re.S))
    if not arts:
        return s
    kept = []
    seen = set()
    # Gather older articles by slug so we can steal a cover <img> from a later duplicate.
    older_by_slug = {}
    for m in arts:
        slug = _older_slug(m.group(0))
        if slug:
            older_by_slug.setdefault(slug, []).append(m.group(0))
    for m in arts:
        a = m.group(0)
        slug = _older_slug(a)
        if slug is None:
            kept.append(a)
            continue
        if slug in seen:
            continue
        seen.add(slug)
        # Skip older projects that no longer have a public photo (e.g. the
        # Chelsea radiator-cover shot with paper and tape on the window).
        if PHOTO_COUNT.get(slug) == 0 or (slug in COVER and not COVER.get(slug)):
            continue
        if 'chelsea-custom-radiator-cover-window-sill.webp' in a:
            continue
        a = _use_cover_image(a, older_by_slug.get(slug, [a]), slug)
        if slug in PHOTO_COUNT:
            a = _set_badge(a, PHOTO_COUNT[slug])
        kept.append(a)
    # Replace the whole run of cards (first through last article) with the kept list.
    start = arts[0].start()
    end = arts[-1].end()
    return s[:start] + ' '.join(kept) + s[end:]
