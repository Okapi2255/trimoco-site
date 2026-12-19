#!/usr/bin/env python3
"""Apply Dec 16 SEO fixes #3-#9 to the static site in public/."""
from __future__ import annotations

import html as htmlmod
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
NEW_SLUG = "chelsea-apartment-carpentry-radiator-cover-closet-doors"
NEW_URL = f"/projects/{NEW_SLUG}/"
OLD_URLS = [
    "/projects/chelsea-manhattan-radiator-cover/",
    "/projects/chelsea-manhattan-double-closet-doors/",
]

# title is the full <title>, h1 is the on-page heading.
PROJECTS = {
    "west-village-marble-kitchen-bathroom-renovation": {
        "title": "West Village Kitchen & Bathroom Renovation | Trimoco",
        "h1": "West Village Kitchen & Bathroom Renovation",
        "desc": "West Village kitchen and bathroom renovation with walnut cabinets, marble counters, a marble bath and herringbone floors. 12 photos. Free estimate.",
        "photos": 12,
        "group": "full",
    },
    "upper-west-side-west-end-avenue-kitchen-renovation": {
        "title": "Upper West Side Kitchen Renovation, Glass Fronts | Trimoco",
        "h1": "Upper West Side Kitchen Renovation, Glass-Front Cabinets",
        "desc": "Upper West Side kitchen renovation on West End Avenue with white cabinets, glass-front uppers, black counters and pendant lights. 3 photos. Free estimate.",
        "photos": 3,
        "group": "kitchens",
    },
    "chelsea-manhattan-kitchen-cabinetry-backsplash": {
        "title": "Chelsea Kitchen Renovation, Subway Tile | Trimoco",
        "h1": "Chelsea Kitchen Renovation, Subway Tile Backsplash",
        "desc": "Chelsea kitchen renovation with gray cabinets, granite counters, subway tile backsplash and a stained-glass window. 6 photos. Free estimate.",
        "photos": 6,
        "group": "kitchens",
    },
    "chelsea-manhattan-green-kitchen-cabinetry": {
        "title": "Chelsea Kitchen Renovation, Green Cabinets | Trimoco",
        "h1": "Chelsea Kitchen Renovation, Green Cabinets",
        "desc": "Chelsea kitchen renovation with sage and olive-green cabinets, a gas range, recessed lighting and city-view windows. 4 photos. Free estimate.",
        "photos": 4,
        "group": "kitchens",
    },
    "manhattan-blue-kitchen-custom-cabinetry": {
        "title": "Chelsea Kitchen Renovation, Blue Cabinets | Trimoco",
        "h1": "Chelsea Kitchen Renovation, Blue Flat-Panel Cabinets",
        "desc": "Chelsea kitchen renovation with blue flat-panel cabinets, purple-veined marble counters, a curved tan island and brass hardware. 5 photos. Free estimate.",
        "photos": 5,
        "group": "kitchens",
    },
    "soho-manhattan-bathroom-walk-in-shower": {
        "title": "SoHo Apartment Renovation, Walk-In Shower | Trimoco",
        "h1": "SoHo Apartment Renovation, Walk-In Shower",
        "desc": "SoHo apartment renovation with a glass walk-in shower, freestanding tub, marble waterfall island and built-in shelving. 14 photos. Free estimate.",
        "photos": 14,
        "group": "full",
    },
    "90th-street-manhattan-bathroom-tile-renovation": {
        "title": "90th Street Bathroom Renovation, Hexagon Floor | Trimoco",
        "h1": "90th Street Bathroom Renovation, Hexagon Marble Floor",
        "desc": "90th Street bathroom renovation with ribbed gray tile, a hexagon marble floor, shower niches, a marble bench and an oak vanity. 9 photos. Free estimate.",
        "photos": 9,
        "group": "bathrooms",
    },
    "astoria-queens-bathroom-renovation": {
        "title": "Astoria Bathroom Renovation, Penny-Tile Floor | Trimoco",
        "h1": "Astoria Bathroom Renovation, Penny-Tile Floor",
        "desc": "Astoria bathroom renovation with white subway tile, a penny-tile floor, walnut vanities and a beige linear-tile tub surround. 3 photos. Free estimate.",
        "photos": 3,
        "group": "bathrooms",
    },
    "chelsea-manhattan-bathroom-renovation": {
        "title": "Chelsea Bathroom Renovation, Subway Tile | Trimoco",
        "h1": "Chelsea Bathroom Renovation, Subway Tile Shower",
        "desc": "Chelsea bathroom renovation with white subway tile, a glass shower, mosaic accents, a heated towel warmer and a finished vanity. 7 photos. Free estimate.",
        "photos": 7,
        "group": "bathrooms",
    },
    NEW_SLUG: {
        "title": "Chelsea Carpentry: Radiator Cover & Closet Doors | Trimoco",
        "h1": "Chelsea Apartment Carpentry: Radiator Cover, Window Sill & Closet Doors",
        "desc": "Chelsea apartment carpentry with a custom radiator cover, a new window sill and surround, and white double closet doors. 2 photos. Free estimate.",
        "photos": 2,
        "group": "carpentry",
    },
    "upper-west-side-contemporary-kitchen-custom-cabinetry": {
        "title": "Upper West Side Kitchen Renovation, Cream Shakers | Trimoco",
        "h1": "Upper West Side Kitchen Renovation, Cream Shaker Cabinets",
        "desc": "Upper West Side kitchen renovation with cream shaker cabinets, brass hardware, oak floors and a new stair with black balusters. 8 photos. Free estimate.",
        "photos": 8,
        "group": "kitchens",
    },
    "lindenhurst-ny-modern-kitchen-custom-cabinetry": {
        "title": "Lindenhurst Kitchen Renovation, Marble Island | Trimoco",
        "h1": "Lindenhurst Kitchen Renovation, Marble Island",
        "desc": "Lindenhurst kitchen renovation with white cabinets, a marble island, stainless appliances, pendant lights and subway tile. 2 photos. Free estimate.",
        "photos": 2,
        "group": "kitchens",
    },
    "chelsea-flatiron-kitchen-and-bathroom-renovation": {
        "title": "Chelsea Kitchen & Bathroom Renovation | Trimoco",
        "h1": "Chelsea / Flatiron Kitchen & Bathroom Renovation",
        "desc": "Chelsea / Flatiron kitchen and bathroom renovation with light-wood cabinets, a tile backsplash and a mosaic-tile bath. 4 photos. Free estimate.",
        "photos": 4,
        "group": "full",
    },
    "chelsea-bathroom-and-terrace-renovation": {
        "title": "Chelsea Bathroom Renovation, Herringbone Tile | Trimoco",
        "h1": "Chelsea Bathroom Renovation, Herringbone Tile",
        "desc": "Chelsea bathroom renovation with herringbone tile, a penny-tile shower and linear drain, plus steel glass doors and a terrace. 12 photos. Free estimate.",
        "photos": 12,
        "group": "bathrooms",
    },
    "midtown-bathroom-and-kitchen-renovation": {
        "title": "Midtown Bathroom & Kitchen Renovation | Trimoco",
        "h1": "Midtown Bathroom & Kitchen Renovation",
        "desc": "Midtown bathroom and kitchen renovation with a marble-look shower, blue penny-tile floor and accent panel, plus a white kitchen. 6 photos. Free estimate.",
        "photos": 6,
        "group": "full",
    },
    "manhattan-marble-look-bathroom-renovation": {
        "title": "Manhattan Bathroom Renovation, Marble-Look Tile | Trimoco",
        "h1": "Manhattan Bathroom Renovation, Marble-Look Tile",
        "desc": "Manhattan bathroom renovation with floor-to-ceiling marble-look tile, a rain shower head and a mosaic shower floor. 4 photos. Free estimate.",
        "photos": 4,
        "group": "bathrooms",
    },
    "chelsea-bathroom-gut-renovation": {
        "title": "Chelsea Bathroom Renovation, Basketweave Floor | Trimoco",
        "h1": "Chelsea Bathroom Renovation, Basketweave Marble Floor",
        "desc": "Chelsea bathroom renovation taken to the studs and rebuilt with a basketweave marble floor, floating vanity and new fixtures. 4 photos. Free estimate.",
        "photos": 4,
        "group": "bathrooms",
    },
    "hamptons-basement-finish": {
        "title": "Hamptons Basement Renovation, Mirror Wall | Trimoco",
        "h1": "Hamptons Basement Renovation, Mirror Wall",
        "desc": "Hamptons basement renovation with a carpeted living area, a full mirror wall, barn doors and a cedar closet finish. 8 photos. Free estimate.",
        "photos": 8,
        "group": "full",
    },
    "long-island-white-kitchen-waterfall-island": {
        "title": "Long Island Kitchen Renovation, Waterfall Island | Trimoco",
        "h1": "Long Island Kitchen Renovation, Waterfall Island",
        "desc": "Long Island kitchen renovation with white shaker cabinets, a veined waterfall island, pendant lights and paneled walls. 7 photos. Free estimate.",
        "photos": 7,
        "group": "kitchens",
    },
    "long-island-interior-painting": {
        "title": "Long Island Interior Painting, Gold Trim | Trimoco",
        "h1": "Long Island Interior Painting, Gold Panel Molding",
        "desc": "Long Island interior painting renovation with white walls, gold-colored trim, panel molding and freshly painted doors. 3 photos. Free estimate.",
        "photos": 3,
        "group": "carpentry",
    },
    "chelsea-two-tone-kitchen-marble-bath-skylight-room": {
        "title": "Chelsea Kitchen & Bath Renovation, Skylight | Trimoco",
        "h1": "Chelsea Kitchen & Bathroom Renovation, Skylight Room",
        "desc": "Chelsea kitchen and bathroom renovation with a two-tone kitchen, marble bath, glass shower and a skylit room with a chandelier. 8 photos. Free estimate.",
        "photos": 8,
        "group": "full",
    },
    "kitchen-cabinet-painting-navy": {
        "title": "Kitchen Cabinet Painting, Deep Navy Finish | Trimoco",
        "h1": "Kitchen Cabinet Painting, Cream Cabinets to Deep Navy",
        "desc": "Kitchen cabinet painting renovation from cream to deep navy, including the range hood, open shelving and the island. 5 photos. Free estimate.",
        "photos": 5,
        "group": "carpentry",
    },
    "43rd-street-manhattan-kitchen-renovation": {
        "title": "43rd Street Kitchen Renovation, Flat-Panel | Trimoco",
        "h1": "43rd Street Kitchen Renovation, Flat-Panel Cabinets",
        "desc": "43rd Street kitchen renovation with white flat-panel cabinets, marble-look quartz counters, a peninsula and subway tile. 4 photos. Free estimate.",
        "photos": 4,
        "group": "kitchens",
    },
}

PAGE_TITLES = {
    "index.html": "Kitchen & Bath Renovation, Manhattan & Long Island | Trimoco",
    "guides/index.html": "Renovation Guides, Manhattan & Long Island | Trimoco",
    "services/general-contractor/index.html": "General Contractor, Manhattan & Long Island | Trimoco",
    "services/carpenter/index.html": "Carpentry, Cabinets & Millwork in Manhattan, NY | Trimoco",
    "services/electrician/index.html": "Electrical Work for Renovations in Manhattan, NY | Trimoco",
    "services/plumber/index.html": "Plumbing for Renovations in Manhattan, NY | Trimoco",
    "services/general-contractor/custom-home-construction/index.html": "Custom Home Construction in Manhattan, NY | Trimoco",
    "services/plumber/sink-and-faucet-installation/index.html": "Sink & Faucet Installation in Manhattan, NY | Trimoco",
    "projects/index.html": "Kitchen & Bath Projects, Manhattan & Long Island | Trimoco",
    "about/index.html": "About Trimoco LLC, Farmingdale NY Contractor | Trimoco",
    "contact/index.html": "Contact Trimoco for Free Renovation Estimates | Trimoco",
    "guides/electrical-panel-upgrade-cost-manhattan/index.html": "Manhattan Electrical Panel Upgrade Cost (2026) | Trimoco",
    "areas/hamptons/home-additions/index.html": "Hamptons Home Additions & Attic Conversions | Trimoco",
    "areas/north-fork/index.html": "North Fork Kitchen & Bath Remodeling | Trimoco",
    "guides/long-island-kitchen-bathroom-remodel-permits/index.html": "Long Island Kitchen & Bath Remodel Permits | Trimoco",
    "guides/nyc-natural-gas-alarm-law-2027/index.html": "NYC Gas Alarm Law Deadline, Jan 1 2027 | Trimoco",
    "guides/quartz-vs-quartzite-vs-marble-countertops-manhattan/index.html": "Quartz vs Quartzite vs Marble for Manhattan | Trimoco",
    "404.html": "Page Not Found | Trimoco",
}

PAGE_DESCS = {
    "projects/index.html": "Kitchen, bathroom and full apartment renovations in Manhattan, Queens and Long Island. Real Trimoco project photos. Free estimates: (516) 756-9139.",
    "guides/index.html": "Renovation guides for Manhattan and Long Island: kitchen and bath costs, NYC permits, gut budgets, gas alarms and countertops. Free estimate.",
    "guides/manhattan-apartment-kitchen-2027/index.html": "Plan a 2027 Manhattan apartment kitchen with hidden appliances, pantry walls and pocket doors, plus board and electrical notes. Free estimate.",
    "guides/nyc-gut-renovation-cost/index.html": "NYC apartment gut renovation costs, including typical per-square-foot ranges, soft costs and co-op board factors for Manhattan. Free estimate.",
    "designer/index.html": "Roger Bailey Interiors designs kitchens, baths and full remodels in Manhattan, with Trimoco as the construction partner on site. Free estimate.",
    "services/carpenter/built-in-shelving-installation/index.html": "Custom built-in shelving for Manhattan apartments, co-ops and condos, fitted to alcoves, fireplaces, home offices and hallways. Free estimate.",
    "services/carpenter/interior-demolition/index.html": "Interior demolition for Manhattan apartments and renovations, with dust control and protection for halls, elevators and neighbors. Free estimate.",
    "services/carpenter/trim-and-molding-installation/index.html": "Trim and molding installation for Manhattan apartments, co-ops and brownstones, including baseboard, casing and panel molding. Free estimate.",
    "services/electrician/bathroom-lighting-installation/index.html": "Bathroom lighting installation for Manhattan apartments, including vanity lights, recessed cans and code-compliant wiring work. Free estimate.",
    "services/electrician/electrical-panel-upgrade/index.html": "Electrical panel upgrades for Manhattan homes and buildings that need more capacity for kitchens, baths and full gut renovations. Free estimate.",
    "services/electrician/electrical-wiring-installation/index.html": "Electrical wiring installation for Manhattan apartments and renovations, including new circuits for kitchens, baths and lighting. Free estimate.",
    "services/electrician/kitchen-lighting-installation/index.html": "Kitchen lighting installation for Manhattan apartments, including recessed lights, under-cabinet lighting and pendant fixtures. Free estimate.",
    "services/electrician/outlet-and-switch-installation/index.html": "Outlet and switch installation for Manhattan homes and renovations, including GFCI outlets in kitchens, baths and laundry areas. Free estimate.",
    "services/general-contractor/bathroom-renovation/index.html": "Bathroom renovation for Manhattan apartments, co-ops and condos, from demolition and waterproofing through tile and fixtures. Free estimate.",
    "services/general-contractor/kitchen-renovation/index.html": "Kitchen renovation for Manhattan apartments, co-ops and condos, including cabinets, counters, lighting and board-aware planning. Free estimate.",
    "services/general-contractor/residential-remodeling/index.html": "Residential remodeling for Manhattan apartments, co-ops, condos and brownstones, from single rooms to full apartment interiors. Free estimate.",
    "services/plumber/fixture-replacement/index.html": "Plumbing fixture replacement for Manhattan apartments, co-ops and brownstones, including faucets, shutoff valves and toilets. Free estimate.",
    "services/plumber/leak-detection-and-repair/index.html": "Leak detection and repair for Manhattan homes and buildings, locating the source before walls or floors are opened for repair. Free estimate.",
    "services/plumber/sink-and-faucet-installation/index.html": "Sink and faucet installation for Manhattan homes and apartments, including kitchen sinks, bath vanities and new shutoff valves. Free estimate.",
    "services/general-contractor/full-gut-renovation/index.html": "Full gut renovation for Manhattan apartments, co-ops and condos, from demolition through finishes, with board-aware scheduling. Free estimate.",
}

ALT_MAP = {
    "Modern kitchen with white cabinets, marble waterfall island, and stainless steel refrigerator, SoHo, Manhattan":
        "Kitchen with white cabinets and a marble waterfall island, SoHo, Manhattan",
    "Modern bathroom with gray linear tiles, marble hexagon accent wall, and recessed lighting, 90th Street, Manhattan":
        "Bathroom with a marble hexagon tile floor, ribbed gray wall tile and a marble shower bench, 90th Street, Manhattan",
    "Renovation crew working on a residential project":
        "Kitchen remodel in progress with wood cabinets, a granite island and protective floor covering",
    "Construction crew and tools on a residential job site, ready for renovation work.":
        "Lumber, plumbing fittings, a workbench and tools staged in a residential driveway",
    "Finished Chelsea apartment bathroom with white subway tile, a glass shower door, a recessed niche, a mosaic accent band, a rain shower head and a handheld sprayer":
        "Glass shower with white subway tile, a recessed niche and mosaic accent band, Chelsea, Manhattan",
}

GROUP_HEADINGS = [
    ("kitchens", "Kitchens"),
    ("bathrooms", "Bathrooms"),
    ("full", "Full apartment renovations"),
    ("carpentry", "Carpentry & painting"),
]


def esc(text: str) -> str:
    return htmlmod.escape(text, quote=True)


def unescape(text: str) -> str:
    return htmlmod.unescape(text)


def set_title(html: str, title: str) -> str:
    e = esc(title)
    html = re.sub(r"<title>.*?</title>", lambda _m: f"<title>{e}</title>", html, count=1, flags=re.S)
    html = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + e + m.group(2), html, count=1)
    html = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + e + m.group(2), html, count=1)
    return html


def set_desc(html: str, desc: str) -> str:
    e = esc(desc)
    html = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + e + m.group(2), html, count=1)
    html = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + e + m.group(2), html, count=1)
    html = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', lambda m: m.group(1) + e + m.group(2), html, count=1)
    return html


def set_h1(html: str, h1: str) -> str:
    e = esc(h1)
    return re.sub(r"(<h1\b[^>]*>).*?(</h1>)", lambda m: m.group(1) + e + m.group(2), html, count=1, flags=re.S)


def replace_all(html: str, old: str, new: str) -> str:
    if not old or old == new:
        return html
    html = html.replace(old, new)
    html = html.replace(esc(old), esc(new))
    return html


def webp_size(path: Path):
    data = path.read_bytes()
    if len(data) < 30 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        return None
    kind = data[12:16]
    if kind == b"VP8X":
        w = 1 + int.from_bytes(data[24:27], "little")
        h = 1 + int.from_bytes(data[27:30], "little")
        return w, h
    if kind == b"VP8 " and data[23:26] == b"\x9d\x01\x2a":
        w = int.from_bytes(data[26:28], "little") & 0x3FFF
        h = int.from_bytes(data[28:30], "little") & 0x3FFF
        return w, h
    if kind == b"VP8L":
        bits = int.from_bytes(data[21:25], "little")
        w = (bits & 0x3FFF) + 1
        h = ((bits >> 14) & 0x3FFF) + 1
        return w, h
    return None


def jpeg_size(path: Path):
    data = path.read_bytes()
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i < len(data) - 8:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h = int.from_bytes(data[i + 5 : i + 7], "big")
            w = int.from_bytes(data[i + 7 : i + 9], "big")
            return w, h
        length = int.from_bytes(data[i + 2 : i + 4], "big")
        i += 2 + length
    return None


def png_size(path: Path):
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w = int.from_bytes(data[16:20], "big")
    h = int.from_bytes(data[20:24], "big")
    return w, h


def image_size(path: Path):
    suf = path.suffix.lower()
    if suf == ".webp":
        return webp_size(path)
    if suf in {".jpg", ".jpeg"}:
        return jpeg_size(path)
    if suf == ".png":
        return png_size(path)
    return None


def create_merged_page():
    src = PUBLIC / "projects/chelsea-manhattan-double-closet-doors/index.html"
    dest_dir = PUBLIC / "projects" / NEW_SLUG
    dest_dir.mkdir(parents=True, exist_ok=True)
    html = src.read_text()
    html = html.replace("/projects/chelsea-manhattan-double-closet-doors/", NEW_URL)
    html = html.replace("chelsea-manhattan-double-closet-doors", NEW_SLUG)
    html = html.replace(
        "Chelsea, Manhattan: Double Closet Door Installation",
        PROJECTS[NEW_SLUG]["h1"],
    )
    html = html.replace(" · 1 photo", " · 2 photos")
    html = html.replace(
        "Photos from this Trimoco LLC project. Tap any photo to enlarge it, then swipe or use the arrow keys to browse.",
        "Chelsea apartment carpentry: a custom radiator cover, a new window sill and surround, and white double closet doors.",
    )
    html = html.replace(
        "<ul><li>White recessed-panel double closet doors</li><li>Glass knobs on metal backplates, and painted door casing</li></ul>",
        "<ul><li>White custom radiator cover with a decorative grille</li><li>Painted paneled window surround and sill</li><li>White recessed-panel double closet doors</li><li>Glass knobs on metal backplates, and painted door casing</li></ul>",
    )
    radiator_fig = (
        '<figure class="m-0"><button type="button" class="pg-item" data-lb-index="0" '
        'aria-label="Enlarge photo 1 of 2: White radiator cover with a decorative grille under a new window sill, Chelsea, Manhattan">'
        '<img src="/images/projects/thumbs/chelsea-custom-radiator-cover-window-sill.webp" '
        'srcset="/images/projects/thumbs/chelsea-custom-radiator-cover-window-sill.webp 800w, /images/projects/chelsea-custom-radiator-cover-window-sill.webp 1200w" '
        'sizes="(max-width: 640px) 92vw, 380px" alt="White radiator cover with a decorative grille under a new window sill, Chelsea, Manhattan" '
        'width="800" height="600" loading="eager" decoding="async"></button>'
        '<figcaption class="pg-cap">White radiator cover with a decorative grille under a new window sill, Chelsea, Manhattan</figcaption></figure>'
    )
    html = html.replace(
        'data-lb-index="0" aria-label="Enlarge photo 1 of 1:',
        'data-lb-index="1" aria-label="Enlarge photo 2 of 2:',
    )
    html = html.replace('<div class="pg-grid">', '<div class="pg-grid">' + radiator_fig, 1)
    html = html.replace(
        '[{"src": "/images/projects/chelsea-white-double-closet-doors.webp", "alt": "White double closet doors with recessed panels and chrome handles, Chelsea, Manhattan"}]',
        '[{"src": "/images/projects/chelsea-custom-radiator-cover-window-sill.webp", "alt": "White radiator cover with a decorative grille under a new window sill, Chelsea, Manhattan"}, {"src": "/images/projects/chelsea-white-double-closet-doors.webp", "alt": "White double closet doors with recessed panels and chrome handles, Chelsea, Manhattan"}]',
    )
    html = html.replace(
        '<meta property="og:image" content="https://www.trimoco.com/images/projects/chelsea-white-double-closet-doors.webp">',
        '<meta property="og:image" content="https://www.trimoco.com/images/projects/chelsea-custom-radiator-cover-window-sill.webp">',
    )
    dest_dir.joinpath("index.html").write_text(html)
    for old in ("chelsea-manhattan-radiator-cover", "chelsea-manhattan-double-closet-doors"):
        old_dir = PUBLIC / "projects" / old
        if old_dir.exists():
            shutil.rmtree(old_dir)


def update_project_pages():
    # Capture old titles/h1s/descs before rewrite so internal cards can be updated.
    replacements = []
    for slug, meta in PROJECTS.items():
        path = PUBLIC / "projects" / slug / "index.html"
        if not path.exists():
            raise SystemExit(f"missing project page {slug}")
        html = path.read_text()
        old_title = unescape(re.search(r"<title>(.*?)</title>", html, re.S).group(1))
        old_h1 = unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1\b[^>]*>(.*?)</h1>", html, re.S).group(1))).strip()
        old_desc_m = re.search(r'<meta name="description" content="(.*?)"', html)
        old_desc = unescape(old_desc_m.group(1)) if old_desc_m else ""
        html = set_title(html, meta["title"])
        html = set_desc(html, meta["desc"])
        html = set_h1(html, meta["h1"])
        html = html.replace(f'"name": "{old_h1}"', f'"name": {json.dumps(meta["h1"])[1:-1]}')
        if old_desc:
            html = html.replace(old_desc, meta["desc"])
            html = html.replace(esc(old_desc), esc(meta["desc"]))
        html = html.replace("(Framing and Cement Board)", "")
        html = html.replace("(Green Cabinets)", "")
        path.write_text(html)
        replacements.append((old_title, meta["title"]))
        replacements.append((old_h1, meta["h1"]))
        if old_desc:
            replacements.append((old_desc, meta["desc"]))
    return replacements


def apply_sitewide_replacements(replacements):
    # Longest first so partial overlaps do not clobber.
    replacements = sorted({(a, b) for a, b in replacements if a and a != b}, key=lambda x: len(x[0]), reverse=True)
    for path in list(PUBLIC.rglob("*.html")) + [PUBLIC / "llms.txt", PUBLIC / "data/projects.json"]:
        if not path.exists():
            continue
        text = path.read_text()
        orig = text
        for old, new in replacements:
            text = replace_all(text, old, new)
        for old, new in ALT_MAP.items():
            text = replace_all(text, old, new)
        for old in OLD_URLS:
            text = text.replace(old, NEW_URL)
            text = text.replace(old.rstrip("/"), NEW_URL.rstrip("/"))
            text = text.replace("https://www.trimoco.com" + old, "https://www.trimoco.com" + NEW_URL)
        if text != orig:
            path.write_text(text)


def standardize_titles_and_descs():
    for path in list(PUBLIC.rglob("*.html")):
        rel = str(path.relative_to(PUBLIC))
        html = path.read_text()
        title_m = re.search(r"<title>(.*?)</title>", html, re.S)
        if not title_m:
            continue
        title = unescape(title_m.group(1))
        if rel in PAGE_TITLES:
            title = PAGE_TITLES[rel]
        else:
            title = title.replace(" | Trimoco LLC LLC", " | Trimoco")
            title = title.replace(" | Trimoco LLC", " | Trimoco")
            if title.endswith(" | Trimoco") is False and "Trimoco" in title:
                # Keep branded meaning, force the standard suffix.
                title = re.sub(r"\s*\|\s*Trimoco.*$", "", title).strip() + " | Trimoco"
            elif not title.endswith(" | Trimoco"):
                title = title + " | Trimoco"
        html = set_title(html, title)
        if rel in PAGE_DESCS:
            html = set_desc(html, PAGE_DESCS[rel])
        path.write_text(html)


def add_image_dimensions():
    img_re = re.compile(r"<img\b[^>]*>", re.I)
    for path in PUBLIC.rglob("*.html"):
        html = path.read_text()

        def repl(m):
            tag = m.group(0)
            if re.search(r"\bwidth=", tag, re.I) and re.search(r"\bheight=", tag, re.I):
                return tag
            src_m = re.search(r'\bsrc="([^"]+)"', tag)
            w = h = None
            if src_m and src_m.group(1).startswith("/"):
                f = PUBLIC / src_m.group(1).lstrip("/")
                if f.exists():
                    size = image_size(f)
                    if size:
                        w, h = size
            if not w:
                # Lightbox placeholder has no src until JS fills it.
                w, h = 1200, 1600
            if not re.search(r"\bwidth=", tag, re.I):
                tag = tag[:-1] + f' width="{w}"' + tag[-1]
            if not re.search(r"\bheight=", tag, re.I):
                tag = tag[:-1] + f' height="{h}"' + tag[-1]
            return tag

        new = img_re.sub(repl, html)
        if new != html:
            path.write_text(new)


def card_html(slug: str, href: str, img: str, srcset: str, alt: str, w: int, h: int, photos: int, location: str) -> str:
    meta = PROJECTS[slug]
    title = meta["h1"]
    photo_label = "1 photo" if photos == 1 else f"{photos} photos"
    return (
        f'<article class="project-card" data-cat="general-contractor" aria-label="{esc(title)}">'
        f' <div class="relative rounded-xl overflow-hidden aspect-[3/4]"> '
        f'<img src="{img}" srcset="{srcset}" sizes="(max-width: 640px) 92vw, 400px" alt="{esc(alt)}" '
        f'width="{w}" height="{h}" loading="lazy" decoding="async" class="w-full h-full object-cover object-center">'
        f'<a href="{href}" class="proj-link" aria-label="View project: {esc(title)}"></a>'
        f'<span class="proj-badge">{photo_label}</span> '
        f'<div class="absolute bottom-0 left-0 right-0 px-6 pt-8 pb-5 bg-[linear-gradient(to_top,oklch(from_var(--color-overlay)_l_c_h/0.92)_0%,oklch(from_var(--color-overlay)_l_c_h/0.6)_60%,transparent_100%)]"> '
        f'<h3 style="color:#fff;font-weight:600;font-size:.9375rem;line-height:1.3;margin-bottom:.3rem">{esc(title)}</h3>'
        f'<div class="flex items-center gap-1.5 text-xs text-secondary-muted"> '
        f'<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">'
        f'<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path><circle cx="12" cy="10" r="3"></circle></svg> '
        f"{esc(location)} · {photo_label} </div> </div> </div> </article>"
    )


def reorganize_projects_page():
    path = PUBLIC / "projects/index.html"
    html = path.read_text()
    cards = re.findall(r'<article class="project-card"[\s\S]*?</article>', html)
    by_slug = {}
    for card in cards:
        href = re.search(r'href="(/projects/[^"]+/)"', card).group(1)
        slug = href.strip("/").split("/")[-1]
        # Convert existing overlay title div to h3 and refresh title text.
        meta = PROJECTS.get(slug)
        if not meta:
            continue
        card = re.sub(
            r'<div style="color:#fff;font-weight:600;font-size:\.9375rem;line-height:1.3;margin-bottom:\.3rem">.*?</div>',
            f'<h3 style="color:#fff;font-weight:600;font-size:.9375rem;line-height:1.3;margin-bottom:.3rem">{esc(meta["h1"])}</h3>',
            card,
            count=1,
            flags=re.S,
        )
        card = re.sub(r'aria-label="[^"]*"', f'aria-label="{esc(meta["h1"])}"', card, count=1)
        card = re.sub(
            r'aria-label="View project(?: photos)?: [^"]*"',
            f'aria-label="View project: {esc(meta["h1"])}"',
            card,
            count=1,
        )
        by_slug[slug] = card

    # Add merged carpentry card if missing.
    if NEW_SLUG not in by_slug:
        by_slug[NEW_SLUG] = card_html(
            NEW_SLUG,
            NEW_URL,
            "/images/projects/thumbs/chelsea-custom-radiator-cover-window-sill.webp",
            "/images/projects/thumbs/chelsea-custom-radiator-cover-window-sill.webp 800w, /images/projects/chelsea-custom-radiator-cover-window-sill.webp 1200w",
            "White radiator cover with a decorative grille under a new window sill, Chelsea, Manhattan",
            800,
            600,
            2,
            "Chelsea, Manhattan",
        )

    missing = [slug for slug in PROJECTS if slug not in by_slug]
    if missing:
        raise SystemExit(f"projects page missing cards: {missing}")

    sections = []
    for key, heading in GROUP_HEADINGS:
        group_cards = [by_slug[slug] for slug, meta in PROJECTS.items() if meta["group"] == key]
        sections.append(
            f'<section class="mb-12" aria-labelledby="projects-{key}">'
            f'<h2 id="projects-{key}" class="font-heading text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-5">{heading}</h2>'
            f'<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">{"".join(group_cards)}</div>'
            f"</section>"
        )
    new_grid_inner = "".join(sections)
    html = re.sub(
        r'(<div id="projects-grid"[^>]*>).*?(</div>\s*<!-- Empty state)',
        rf"\1{new_grid_inner}\2",
        html,
        count=1,
        flags=re.S,
    )
    # The grid container is no longer a single CSS grid; keep the id for the filter script.
    html = html.replace(
        'id="projects-grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5"',
        'id="projects-grid"',
    )
    path.write_text(html)


def update_projects_json():
    path = PUBLIC / "data/projects.json"
    data = json.loads(path.read_text())
    kept = []
    radiator = closet = None
    for item in data:
        if item["id"] == "chelsea-manhattan-radiator-cover":
            radiator = item
        elif item["id"] == "chelsea-manhattan-double-closet-doors":
            closet = item
        else:
            if item["id"] in PROJECTS:
                item["title"] = PROJECTS[item["id"]]["h1"]
                item["description"] = PROJECTS[item["id"]]["desc"]
            kept.append(item)
    merged = {
        "id": NEW_SLUG,
        "title": PROJECTS[NEW_SLUG]["h1"],
        "neighborhood": "Chelsea, Manhattan",
        "location_status": (closet or radiator or {}).get("location_status", "owner-confirmed"),
        "type": "residential apartment",
        "url": NEW_URL,
        "description": PROJECTS[NEW_SLUG]["desc"],
        "photos": [
            {
                "file": "/images/projects/chelsea-custom-radiator-cover-window-sill.webp",
                "thumb": "/images/projects/thumbs/chelsea-custom-radiator-cover-window-sill.webp",
                "alt": "White radiator cover with a decorative grille under a new window sill, Chelsea, Manhattan",
            },
            {
                "file": "/images/projects/chelsea-white-double-closet-doors.webp",
                "thumb": "/images/projects/thumbs/chelsea-white-double-closet-doors.webp",
                "alt": "White double closet doors with recessed panels and chrome handles, Chelsea, Manhattan",
            },
        ],
    }
    kept.append(merged)
    path.write_text(json.dumps(kept, indent=1) + "\n")


def update_sitemap():
    path = PUBLIC / "sitemap.xml"
    text = path.read_text()
    for old in OLD_URLS:
        text = text.replace(f"https://www.trimoco.com{old}", f"https://www.trimoco.com{NEW_URL}")
    # Deduplicate the merged URL if both old URLs were replaced.
    seen = set()
    def keep(m):
        loc = m.group(1)
        if loc in seen:
            return ""
        seen.add(loc)
        return m.group(0)
    text = re.sub(r"<url><loc>(.*?)</loc>.*?</url>", keep, text)
    path.write_text(text)


def update_render_redirects():
    path = ROOT / "render.yaml"
    text = path.read_text()
    text = text.replace("/projects/chelsea-manhattan-radiator-cover/", NEW_URL)
    text = text.replace("/projects/chelsea-manhattan-double-closet-doors/", NEW_URL)
    additions = [
        f"      - {{type: redirect, source: /projects/chelsea-manhattan-radiator-cover/, destination: {NEW_URL}}}",
        f"      - {{type: redirect, source: /projects/chelsea-manhattan-radiator-cover, destination: {NEW_URL}}}",
        f"      - {{type: redirect, source: /projects/chelsea-manhattan-radiator-cover/*, destination: {NEW_URL}}}",
        f"      - {{type: redirect, source: /projects/chelsea-manhattan-double-closet-doors/, destination: {NEW_URL}}}",
        f"      - {{type: redirect, source: /projects/chelsea-manhattan-double-closet-doors, destination: {NEW_URL}}}",
        f"      - {{type: redirect, source: /projects/chelsea-manhattan-double-closet-doors/*, destination: {NEW_URL}}}",
    ]
    if "chelsea-manhattan-radiator-cover/, destination: /projects/chelsea-apartment-carpentry" not in text:
        text = text.rstrip() + "\n" + "\n".join(additions) + "\n"
    path.write_text(text)


def validate():
    errors = []
    for slug, meta in PROJECTS.items():
        if len(meta["title"]) > 60:
            errors.append(f"title too long {slug}: {len(meta['title'])} {meta['title']}")
        if not meta["title"].endswith(" | Trimoco"):
            errors.append(f"title suffix {slug}")
        if not (140 <= len(meta["desc"]) <= 155):
            errors.append(f"desc length {slug}: {len(meta['desc'])} {meta['desc']}")
        if "Free estimate." not in meta["desc"]:
            errors.append(f"desc cta {slug}")
        page = PUBLIC / "projects" / slug / "index.html"
        html = page.read_text()
        title = unescape(re.search(r"<title>(.*?)</title>", html, re.S).group(1))
        desc = unescape(re.search(r'<meta name="description" content="(.*?)"', html).group(1))
        h1 = unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1\b[^>]*>(.*?)</h1>", html, re.S).group(1))).strip()
        if title != meta["title"]:
            errors.append(f"page title mismatch {slug}: {title}")
        if desc != meta["desc"]:
            errors.append(f"page desc mismatch {slug}: {desc}")
        if h1 != meta["h1"]:
            errors.append(f"page h1 mismatch {slug}: {h1}")
        if "(Framing and Cement Board)" in html or "(Green Cabinets)" in html:
            errors.append(f"note h1 remains {slug}")

    for path in PUBLIC.rglob("*.html"):
        html = path.read_text()
        title_m = re.search(r"<title>(.*?)</title>", html, re.S)
        if title_m:
            title = unescape(title_m.group(1))
            if len(title) > 60:
                errors.append(f"long title {path.relative_to(PUBLIC)} ({len(title)}): {title}")
            if "| Trimoco LLC" in title:
                errors.append(f"LLC suffix {path.relative_to(PUBLIC)}: {title}")
        desc_m = re.search(r'<meta name="description" content="(.*?)"', html)
        if desc_m:
            desc = unescape(desc_m.group(1))
            rel = str(path.relative_to(PUBLIC))
            if rel in PAGE_DESCS or rel.startswith("projects/"):
                if desc and len(desc) < 120 and rel not in {"404.html"}:
                    # project pages and named short pages must be expanded
                    if rel in PAGE_DESCS or rel.startswith("projects/") and rel != "projects/index.html":
                        errors.append(f"short desc {rel} ({len(desc)})")
        if "hexagon accent wall" in html:
            errors.append(f"old 90th alt remains in {path.relative_to(PUBLIC)}")
        if "(516) 787-1045" in html:
            errors.append(f"wrong phone in {path.relative_to(PUBLIC)}")
        for old in OLD_URLS:
            if old in html:
                errors.append(f"old url {old} in {path.relative_to(PUBLIC)}")

    projects = (PUBLIC / "projects/index.html").read_text()
    for _, heading in GROUP_HEADINGS:
        if f">{heading}</h2>" not in projects:
            errors.append(f"missing h2 {heading}")
    if projects.count("<h3 ") < 23:
        errors.append(f"expected 23 h3 card titles, found {projects.count('<h3 ')}")
    if NEW_URL not in projects:
        errors.append("merged project missing from projects page")
    if "Long Island. Free estimates" in projects:
        errors.append("projects meta still Long Island only")

    sitemap = (PUBLIC / "sitemap.xml").read_text()
    if NEW_URL not in sitemap:
        errors.append("merged url missing from sitemap")
    for old in OLD_URLS:
        if old in sitemap:
            errors.append(f"old url still in sitemap: {old}")

    # image dimensions
    missing_wh = 0
    for path in PUBLIC.rglob("*.html"):
        for tag in re.findall(r"<img\b[^>]*>", path.read_text(), re.I):
            if not (re.search(r"\bwidth=", tag) and re.search(r"\bheight=", tag)):
                missing_wh += 1
    if missing_wh:
        errors.append(f"{missing_wh} images still missing width/height")

    if errors:
        print("VALIDATION ERRORS:")
        for e in errors:
            print(" -", e)
        raise SystemExit(1)
    print("validation ok")


def main():
    # Length checks before writing.
    for slug, meta in PROJECTS.items():
        print(f"{len(meta['title']):2} {meta['title']}")
        print(f"  {len(meta['desc']):3} {meta['desc']}")
        if len(meta["title"]) > 60 or not (140 <= len(meta["desc"]) <= 155):
            raise SystemExit(f"copy length failed for {slug}")
    for rel, title in PAGE_TITLES.items():
        if len(title) > 60:
            raise SystemExit(f"page title too long {rel}: {len(title)} {title}")
    for rel, desc in PAGE_DESCS.items():
        if rel == "projects/index.html":
            if not (140 <= len(desc) <= 160):
                raise SystemExit(f"page desc length {rel}: {len(desc)} {desc}")
        elif not (140 <= len(desc) <= 155):
            raise SystemExit(f"page desc length {rel}: {len(desc)} {desc}")

    create_merged_page()
    replacements = update_project_pages()
    apply_sitewide_replacements(replacements)
    standardize_titles_and_descs()
    reorganize_projects_page()
    update_projects_json()
    update_sitemap()
    update_render_redirects()
    add_image_dimensions()
    validate()


if __name__ == "__main__":
    main()
