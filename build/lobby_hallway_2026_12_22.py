#!/usr/bin/env python3
"""Add the NYC condo/co-op lobby and hallway renovation service page."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
TEMPLATE = PUBLIC / "services" / "general-contractor" / "kitchen-renovation" / "index.html"
OUT = PUBLIC / "services" / "general-contractor" / "lobby-hallway-renovation" / "index.html"
URL = "https://www.trimoco.com/services/general-contractor/lobby-hallway-renovation/"
SLUG_PATH = "/services/general-contractor/lobby-hallway-renovation/"
TODAY = "2026-12-22"

TITLE = "NYC Condo Lobby &amp; Hallway Renovation | Trimoco"
DESC = (
    "NYC condo and co-op lobby, hallway and common-area renovations with occupied-building "
    "phasing, board packages and COIs. Free estimate."
)
NAME = "Lobby and Hallway Renovation"
H1 = "Lobby &amp; Hallway Renovation"
LEAD = (
    "Trimoco Construction renovates lobbies, vestibules and corridors in occupied NYC condo "
    "and co-op buildings, with floor-by-floor phasing, protected egress and daily cleanup."
)
IMG = "/images/services/residential-remodeling.webp"
IMG_ALT = "Interior renovation workspace with tools, levels, and drawings on a work table"
SERVICE_DESC = (
    "Trimoco Construction renovates lobbies, vestibules, corridors and other common areas in "
    "occupied NYC condominium and co-op buildings. Work is phased by floor or elevator bank so "
    "residents keep a clear path through the building. Scopes include flooring, skim coat and "
    "painting, lighting, millwork, corridor doors, and electrical and plumbing coordination."
)

FAQS = [
    (
        "Can you renovate a condo or co-op lobby and hallways while residents live in the building?",
        "Yes. Common-area work is planned for an occupied building. We phase the job by floor or elevator bank, keep a clear egress path, protect elevators and floors, and use dust barriers so residents can still move through the building.",
    ),
    (
        "How do you phase hallway work and notify residents?",
        "After the walkthrough we write a phasing plan that matches the building's work hours and elevator rules. Managing agents and supers typically post or send resident notices before a floor or corridor is taken out of normal use. We confirm the notice process with the building before work starts.",
    ),
    (
        "What board approval, COI, and alteration paperwork do you handle for common-area work?",
        "Boards and managing agents usually ask for a written scope, schedule, contractor insurance certificates, and any alteration or vendor agreement the building uses. We prepare the contractor-side package and coordinate certificates of insurance to the building's requirements before work starts.",
    ),
    (
        "Does lobby or corridor renovation need a NYC Department of Buildings permit?",
        "Cosmetic painting, flooring replacement in kind, and similar finish work often do not need a DOB permit. Electrical upgrades, plumbing changes, fire-rated door replacements, and layout changes often do. We review the scope and coordinate required filings with the licensed professionals and design professionals the job needs.",
    ),
    (
        "Who handles electrical and plumbing work on a lobby or hallway renovation?",
        "Trimoco Construction coordinates electrical and plumbing as part of the general-contractor scope. A licensed electrician on staff handles electrical work that is in our scope, and plumbing filings are made by a licensed plumber when the job requires them. We do not start permit-required trade work without the filings the building and DOB require.",
    ),
    (
        "What are your work hours for lobby and hallway renovations?",
        "Trimoco Construction works Monday to Saturday, 8:00 AM to 6:00 PM, and is closed on Sunday. Building work-hour rules still apply, and we schedule occupied-building work inside both our hours and the hours the board or managing agent allows.",
    ),
    (
        "What common-area scopes do you cover?",
        "Typical scopes include lobbies, vestibules, corridors and hallways, flooring, skim coat and painting, LED and exit lighting upgrades, millwork and trim, unit entrance and fire-rated corridor doors, and electrical and plumbing coordination.",
    ),
    (
        "What moves the cost of a condo lobby and hallway renovation?",
        "Cost depends on the number of floors and linear feet of corridor, the finish tier, fire-rated doors and hardware, lighting and electrical upgrades, occupied-building phasing and work-hour rules, and any DOB filings or permits. We set the price in a written estimate after a walkthrough. We do not publish a standard price band for this work.",
    ),
    (
        "Do you work with managing agents, boards, supers, and building architects?",
        "Yes. Common-area jobs run through the managing agent, board, super, and often the building architect. We take direction on access, protection, notices, and inspections, and we keep those contacts updated as each phase opens and closes.",
    ),
    (
        "What warranty do you provide on lobby and hallway work?",
        "Completed work includes a 1-year workmanship warranty. After the final walkthrough we close punch-list items and leave the common areas ready for resident use.",
    ),
]


def esc(text: str) -> str:
    return html.escape(text, quote=True)


FAQ_ICON = (
    '<svg class="faq-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"> '
    '<line x1="12" y1="5" x2="12" y2="19"></line> <line x1="5" y1="12" x2="19" y2="12"></line> </svg>'
)
CHECK = (
    '<svg class="text-accent-light shrink-0 mt-[2px]" width="15" height="15" viewBox="0 0 24 24" '
    'fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true"> <polyline points="20 6 9 17 4 12"></polyline> </svg>'
)


def faq_items_html() -> str:
    parts = []
    for i, (q, a) in enumerate(FAQS):
        parts.append(
            f'<div class="faq-item"> <button class="faq-trigger" aria-expanded="false" aria-controls="faq-{i}"> '
            f"<span>{esc(q)}</span> {FAQ_ICON} </button> "
            f'<div class="faq-content" id="faq-{i}" role="region" aria-labelledby="faq-{i}"> '
            f"<p>{esc(a)}</p> </div> </div>"
        )
    return "".join(parts)


def extra_sections() -> str:
    return """
<section class="section-pad bg-bg-warm" aria-labelledby="lobby-scopes-heading">
<div class="container-site" style="max-width:48rem">
<span class="section-label">Common-area scopes</span>
<h2 id="lobby-scopes-heading" class="text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-4">Lobbies, vestibules, corridors and related finishes</h2>
<div class="text-[1.0625rem] text-text-secondary leading-[1.65] flex flex-col gap-4">
<p class="m-0">This service is for shared building areas, not apartment interiors. Unit renovations are covered on our <a href="/services/general-contractor/co-op-condo-renovation/">co-op and condo renovation</a> page. Common-area work can be a single lobby refresh or a multi-floor corridor program.</p>
<p class="m-0"><strong>Lobbies and vestibules.</strong> Entry sequences, finishes, lighting and trim that residents and visitors see first.</p>
<p class="m-0"><strong>Corridors and hallways.</strong> Floor-by-floor corridor renovations, including transitions at elevator lobbies and unit doors.</p>
<p class="m-0"><strong>Flooring.</strong> Tile, luxury vinyl plank, commercial carpet, and stone or terrazzo preparation, with transitions and protection of adjacent finishes. See also <a href="/services/general-contractor/flooring-installation/">flooring installation</a> and <a href="/services/general-contractor/tile-installation/">tile installation</a>.</p>
<p class="m-0"><strong>Skim coat and painting.</strong> Wall and ceiling repair, skim coat where surfaces need it, and corridor painting. Related pages: <a href="/services/general-contractor/plaster-and-skim-coating/">plaster and skim coating</a> and <a href="/services/general-contractor/interior-painting/">interior painting</a>.</p>
<p class="m-0"><strong>LED and exit lighting.</strong> Common-area lighting upgrades, including exit and egress lighting, coordinated with the building's electrical requirements.</p>
<p class="m-0"><strong>Millwork, trim and wainscoting.</strong> Corridor trim, chair rail, wainscoting and related finish carpentry. See <a href="/services/carpenter/trim-and-molding-installation/">trim and molding installation</a>.</p>
<p class="m-0"><strong>Unit entrance and fire-rated corridor doors.</strong> Door and hardware replacements where the building specifies rated assemblies, closers and hardware.</p>
<p class="m-0"><strong>Electrical and plumbing coordination.</strong> Lighting, devices and any plumbing tied to common-area work, filed and inspected as the scope requires.</p>
</div>
</div>
</section>
<section class="section-pad" aria-labelledby="lobby-process-heading">
<div class="container-site" style="max-width:48rem">
<span class="section-label">Occupied buildings</span>
<h2 id="lobby-process-heading" class="text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-4">Board, COI and occupied-building process</h2>
<div class="text-[1.0625rem] text-text-secondary leading-[1.65] flex flex-col gap-4">
<p class="m-0">A lobby or hallway renovation in an occupied condo or co-op has two tracks: the construction work, and the building process that lets that work happen without closing the building.</p>
<p class="m-0"><strong>Walkthrough and written estimate.</strong> We walk the lobby, vestibules and corridors with the managing agent, super or board representative, note existing conditions, and issue a written estimate and scope.</p>
<p class="m-0"><strong>Board package, alteration agreement and COI coordination.</strong> We prepare the contractor-side package the building asks for, including insurance certificates issued to the building's requirements, and we work inside the alteration or vendor agreement the board uses.</p>
<p class="m-0"><strong>DOB permit coordination where required.</strong> When the scope needs a Department of Buildings filing, we coordinate that filing with the licensed professionals and design professionals involved. Board approval and a DOB permit are separate.</p>
<p class="m-0"><strong>Phasing plan.</strong> Work is sequenced by floor or elevator bank. Each phase keeps a clear egress path, elevator and floor protection, and dust barriers. Resident notices are coordinated with the managing agent.</p>
<p class="m-0"><strong>Daily cleanup.</strong> Common areas used by residents are cleaned at the end of each workday. Tools, debris and protection stay inside the active phase.</p>
<p class="m-0"><strong>Final walkthrough and 1-year workmanship warranty.</strong> We walk the finished areas with the building contact, close punch-list items, and back the workmanship for one year.</p>
</div>
</div>
</section>
<section class="section-pad bg-bg-warm" aria-labelledby="lobby-cost-heading">
<div class="container-site" style="max-width:48rem">
<span class="section-label">Cost drivers</span>
<h2 id="lobby-cost-heading" class="text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-4">What Moves the Cost</h2>
<div class="text-[1.0625rem] text-text-secondary leading-[1.65] flex flex-col gap-4">
<p class="m-0">Lobby and hallway pricing is set after a walkthrough. We do not publish a standard dollar range for this work, because two buildings with the same floor count can need very different scopes. These are the factors that move the estimate.</p>
<p class="m-0"><strong>Number of floors and linear feet of corridor.</strong> More floors, longer corridors and more elevator lobbies increase labor, protection and phasing time.</p>
<p class="m-0"><strong>Finish tier.</strong> Paint and carpet sit at a different level from stone, terrazzo restoration, custom millwork or a full lobby redesign.</p>
<p class="m-0"><strong>Fire-rated doors and hardware.</strong> Rated corridor or stair doors, closers and hardware add material cost and coordination with the building's life-safety requirements.</p>
<p class="m-0"><strong>Lighting and electrical upgrades.</strong> LED conversions, new fixtures, exit lighting and related electrical work change both labor and filing needs.</p>
<p class="m-0"><strong>Occupied phasing and building work-hour rules.</strong> Floor-by-floor sequencing, elevator reservations, after-hours limits set by the building, and protection of resident paths add time compared with an empty property.</p>
<p class="m-0"><strong>DOB filings and permits.</strong> When electrical, plumbing, rated doors or layout changes require filings, design, filing and inspection time become part of the job.</p>
<p class="m-0">The written estimate lists the scope, allowances and exclusions so the board can compare proposals on the same work.</p>
</div>
</div>
</section>
"""


def replace_jsonld(page: str) -> str:
    def upd(match: re.Match[str]) -> str:
        data = json.loads(match.group(1))
        kind = data.get("@type")
        if kind == "FAQPage":
            data["mainEntity"] = [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
                for q, a in FAQS
            ]
        elif kind == "Service":
            data["name"] = NAME
            data["description"] = SERVICE_DESC
            data["url"] = URL
        elif kind == "BreadcrumbList":
            data["itemListElement"][-1] = {
                "@type": "ListItem",
                "position": 3,
                "name": NAME,
                "item": URL,
            }
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"

    return re.sub(
        r'<script type="application/ld\+json">(.*?)</script>',
        upd,
        page,
        flags=re.S,
    )


def build_page() -> str:
    page = TEMPLATE.read_text()
    page = page.replace(
        "<title>NYC Kitchen Remodeling &amp; Renovation | Trimoco</title>",
        f"<title>{TITLE}</title>",
    )
    page = re.sub(
        r'<meta name="description" content="[^"]*">',
        f'<meta name="description" content="{esc(DESC)}">',
        page,
        count=1,
    )
    page = page.replace(
        'href="https://www.trimoco.com/services/general-contractor/kitchen-renovation/"',
        f'href="{URL}"',
    )
    page = page.replace(
        'content="https://www.trimoco.com/services/general-contractor/kitchen-renovation/"',
        f'content="{URL}"',
    )
    page = page.replace(
        'content="NYC Kitchen Remodeling &amp; Renovation | Trimoco"',
        f'content="{TITLE}"',
    )
    old_desc = (
        "NYC kitchen remodeling and renovation for Manhattan and Brooklyn apartments, "
        "co-ops and condos, including cost ranges, co-op rules, timelines and board-aware planning. Free estimate."
    )
    page = page.replace(old_desc, DESC)
    page = page.replace("/images/services/kitchen-renovation.webp", IMG)
    page = page.replace(
        "Renovated galley kitchen with new cabinets, countertops and recessed lighting",
        IMG_ALT,
    )
    page = page.replace(
        'aria-label="Kitchen Renovation service hero"',
        f'aria-label="{NAME} service hero"',
    )
    page = page.replace(
        '<span aria-current="page" class="text-text-on-dark-muted capitalize min-w-0 truncate">Kitchen Renovation</span>',
        f'<span aria-current="page" class="text-text-on-dark-muted capitalize min-w-0 truncate">{NAME}</span>',
    )
    page = page.replace(
        '<span class="capitalize">Kitchen Remodeling &amp; Renovation</span> in NYC',
        f'<span class="capitalize">{H1}</span> for NYC Condos and Co-ops',
    )
    page = page.replace(
        "Trimoco LLC provides full-scope kitchen remodeling and renovation services for apartments, co-ops, and condos across NYC, including Manhattan and Brooklyn.",
        LEAD,
    )

    benefits = [
        "Floor-by-floor and elevator-bank phasing that keeps a clear egress path",
        "Elevator, floor and wall protection, plus dust barriers in occupied corridors",
        "Resident-friendly scheduling inside building work-hour rules",
        "Board packages, alteration agreements and certificates of insurance coordinated with managing agents",
        "Daily cleanup so lobbies and hallways stay usable for residents",
    ]
    old_benefits = re.findall(
        r'(<li class="flex items-start gap-\[0\.625rem\] text-\[0\.9375rem\] text-text-on-dark-muted">\s*)(.*?)(\s*</li>)',
        page,
        flags=re.S,
    )
    # The first five hero benefit texts, after SVG removal in the regex above the SVG remains.
    hero_lis = list(
        re.finditer(
            r'<li class="flex items-start gap-\[0\.625rem\] text-\[0\.9375rem\] text-text-on-dark-muted">.*?</li>',
            page,
            flags=re.S,
        )
    )
    if len(hero_lis) < 5:
        raise SystemExit(f"expected hero benefits, found {len(hero_lis)}")
    new_lis = []
    for text in benefits:
        new_lis.append(
            '<li class="flex items-start gap-[0.625rem] text-[0.9375rem] text-text-on-dark-muted"> '
            f"{CHECK} {esc(text)} </li>"
        )
    start, end = hero_lis[0].start(), hero_lis[4].end()
    page = page[:start] + "".join(new_lis) + page[end:]

    body = (
        '<p class="text-[1.0625rem] text-text-secondary leading-[1.75]">'
        "Trimoco Construction is a hallway general contractor for condominium and co-op buildings in New York City. "
        "Boards, managing agents, property managers and supers hire us for lobby, vestibule and corridor renovations "
        "while residents continue to live in the building. The work is planned around occupied-building constraints: "
        "floor-by-floor or elevator-bank phasing, a clear egress path, elevator and floor protection, dust barriers, "
        "and schedules that respect building work hours.</p>"
        '<p class="text-[1.0625rem] text-text-secondary leading-[1.75]">'
        "We work primarily in Manhattan, and we also take common-area projects in Brooklyn, Queens, the Bronx, "
        "Staten Island, and Nassau and Suffolk County on Long Island. On each job we coordinate with the managing "
        "agent, board, super and building architect, and we keep the contractor-side paperwork moving so insurance "
        "and access do not stall the start date.</p>"
        '<p class="text-[1.0625rem] text-text-secondary leading-[1.75]">'
        'Apartment renovations inside a co-op or condo unit are a different scope. See our '
        '<a href="/services/general-contractor/co-op-condo-renovation/">co-op and condo renovation</a> page for '
        "alteration agreements, certificates of insurance and DOB permits on unit work. Call "
        '<a href="tel:+15167569139">(516) 756-9139</a> to schedule a common-area walkthrough.</p>'
    )
    page = re.sub(
        r'<div class="mt-6 mb-10 reveal" style="transition-delay: 120ms">.*?</div>  <!-- Trust row -->',
        f'<div class="mt-6 mb-10 reveal" style="transition-delay: 120ms"> {body} </div>  <!-- Trust row -->',
        page,
        count=1,
        flags=re.S,
    )
    page = page.replace(
        'Expert <span class="capitalize">Kitchen Remodeling &amp; Renovation</span> in NYC',
        f'Expert <span class="capitalize">{H1}</span> for NYC Condos and Co-ops',
    )

    # Drop kitchen-only SEO and price sections.
    page = re.sub(
        r'<section class="section-pad bg-bg-warm" aria-labelledby="kitchen-cost-ranges-heading">.*?</section>\s*'
        r'<section class="section-pad" aria-labelledby="kitchen-coop-rules-heading">.*?</section>\s*'
        r'<section class="section-pad bg-bg-warm" aria-labelledby="kitchen-timeline-heading">.*?</section>',
        extra_sections(),
        page,
        count=1,
        flags=re.S,
    )
    page = re.sub(
        r'<section class="section-pad" data-fix-brief="price-ranges" aria-labelledby="price-range-heading">.*?</section>',
        "",
        page,
        count=1,
        flags=re.S,
    )

    page = page.replace("Kitchen Renovation FAQ", "Lobby and Hallway Renovation FAQ")
    page = page.replace(
        "Common questions about kitchen renovation in Manhattan, NY.",
        "Common questions about lobby, hallway and common-area renovations in NYC condo and co-op buildings.",
    )
    faq_start = page.find('id="faq"')
    inner = page.find(
        '<div class="md:col-start-2 border-t border-border reveal" style="transition-delay: 100ms;">',
        faq_start,
    )
    if inner < 0:
        raise SystemExit("FAQ container not found")
    inner_start = inner + len(
        '<div class="md:col-start-2 border-t border-border reveal" style="transition-delay: 100ms;">'
    )
    still = page.find("<!-- Still have questions -->", inner_start)
    # Keep the closing wrappers that sit between the last FAQ item and the still-have-questions block.
    close = page.rfind("</div> </div>", inner_start, still)
    if close < 0:
        raise SystemExit("FAQ close not found")
    page = page[:inner_start] + " " + faq_items_html() + " " + page[close:]

    # Related services: add kitchen renovation, keep the rest, do not link to self.
    kitchen_li = (
        '<li> <a href="/services/general-contractor/kitchen-renovation/" '
        'class="flex items-center gap-2 text-sm font-medium text-text-secondary py-[0.375rem] '
        'transition-colors duration-150 no-underline hover:text-accent capitalize">  '
        '<span class="min-w-0">Kitchen Renovation</span> </a> </li>'
    )
    marker = "More General Contractor Services\n</p> <ul class=\"list-none m-0 p-0 flex flex-col gap-[0.25rem]\" role=\"list\">"
    if marker not in page:
        raise SystemExit("related services marker missing")
    page = page.replace(marker, marker + kitchen_li, 1)

    page = replace_jsonld(page)

    leftovers = [
        "kitchen-renovation.webp",
        "Kitchen Renovation FAQ",
        "kitchen-cost-ranges-heading",
        "$60,000",
        "wet-over-dry",
        "20 Concord",
        "Lynbrook",
        "master electrician",
        "Master Electrician",
        "24/7",
    ]
    found = [item for item in leftovers if item.lower() in page.lower() and item.lower() != "lynbrook"]
    # Lynbrook can appear in LocalBusiness areaServed on the shared schema; that is existing sitewide markup.
    if "kitchen renovation in manhattan" in page.lower():
        found.append("kitchen renovation in manhattan")
    if found:
        raise SystemExit("leftover template content: " + ", ".join(found))
    if TITLE.replace("&amp;", "&") not in html.unescape(page):
        raise SystemExit("title missing")
    if len(html.unescape(TITLE)) > 60:
        raise SystemExit("title too long")
    if len(DESC) > 155:
        raise SystemExit(f"description too long: {len(DESC)}")
    return page


LINK_LI = (
    '<li data-added-links> <a href="/services/general-contractor/lobby-hallway-renovation/" '
    'class="flex items-center gap-2 text-sm font-medium text-text-secondary py-[0.375rem] '
    'transition-colors duration-150 no-underline hover:text-accent"> '
    '<span class="min-w-0">Lobby &amp; Hallway Renovation</span> </a> </li>'
)
FOOTER_LINK = (
    '<a href="/services/general-contractor/lobby-hallway-renovation/" '
    'class="text-text-footer no-underline transition-colors duration-150 hover:text-accent-light">'
    "Lobby &amp; Hallway Renovation</a> · "
)
HUB_CARD = """<a href="/services/general-contractor/lobby-hallway-renovation/" class="card group flex flex-col no-underline overflow-hidden"> <div class="relative aspect-[16/9] overflow-hidden shrink-0"> <img src="/images/services/residential-remodeling.webp" alt="Interior renovation workspace with tools, levels, and drawings on a work table" title="Interior renovation workspace with tools, levels, and drawings on a work table" width="640" height="360" loading="lazy" decoding="async" class="h-full w-full object-cover transition-transform duration-500 group-hover:scale-[1.04]"> <div class="absolute inset-x-0 bottom-0 h-14 bg-[linear-gradient(to_top,oklch(from_var(--color-overlay)_l_c_h/0.10),transparent)]"></div> </div> <div class="p-7 flex flex-col gap-3 flex-1"> <h3 class="font-heading text-xl font-bold text-text leading-tight">Lobby &amp; Hallway Renovation</h3> <p class="text-[0.9rem] text-text-secondary leading-[1.6]">Trimoco Construction renovates lobbies, vestibules and corridors in occupied NYC condo and co-op buildings.</p> <ul class="list-none m-0 p-0 flex flex-col gap-2 flex-1"> <li class="flex items-start gap-2 text-[0.8125rem] text-text-secondary leading-[1.4]"> <svg class="shrink-0 mt-[3px] text-accent" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"></polyline></svg> Floor-by-floor phasing keeps a clear egress path for residents </li><li class="flex items-start gap-2 text-[0.8125rem] text-text-secondary leading-[1.4]"> <svg class="shrink-0 mt-[3px] text-accent" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"></polyline></svg> Board packages, certificates of insurance and building work-hour rules are handled before work starts </li><li class="flex items-start gap-2 text-[0.8125rem] text-text-secondary leading-[1.4]"> <svg class="shrink-0 mt-[3px] text-accent" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"></polyline></svg> Common-area scopes cover flooring, painting, lighting, millwork and corridor doors </li> </ul> <span class="flex items-center gap-1.5 text-sm font-semibold mt-2 transition-[gap] duration-150 group-hover:gap-2.5 text-accent">
Learn More
<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="12" x2="19" y2="12"></line><polyline points="12 5 19 12 12 19"></polyline></svg> </span> </div> </a>"""


def add_related_link(page: str) -> str:
    if SLUG_PATH in page and "Lobby &amp; Hallway Renovation" in page:
        # Still allow pages that mention the URL only after we add it.
        pass
    marker = (
        'More General Contractor Services\n</p> <ul class="list-none m-0 p-0 flex flex-col gap-[0.25rem]" role="list">'
    )
    if marker not in page:
        return page
    if SLUG_PATH in page[page.find(marker) : page.find(marker) + 2500]:
        return page
    return page.replace(marker, marker + LINK_LI, 1)


def add_footer_link(page: str) -> str:
    needle = (
        '<a href="/services/general-contractor/co-op-condo-renovation/" '
        'class="text-text-footer no-underline transition-colors duration-150 hover:text-accent-light">'
        "Co-op & Condo Renovation</a> · "
    )
    if needle not in page or SLUG_PATH in page[page.find("More services:") : page.find("More services:") + 1200]:
        return page
    return page.replace(needle, needle + FOOTER_LINK, 1)


def patch_hub() -> None:
    path = PUBLIC / "services" / "general-contractor" / "index.html"
    page = path.read_text()
    if SLUG_PATH in page[page.find('id="services"') : page.find('id="services"') + 25000]:
        return
    anchor = '<a href="/services/general-contractor/full-gut-renovation/" class="card group flex flex-col no-underline overflow-hidden">'
    if anchor not in page:
        raise SystemExit("hub card anchor missing")
    page = page.replace(anchor, HUB_CARD + anchor, 1)
    intro = (
        "We handle complete construction projects from start to finish. Our team manages kitchen and bathroom renovations, full gut renovations, and custom builds."
    )
    if intro in page:
        page = page.replace(
            intro,
            intro
            + " We also renovate condo and co-op lobbies and hallways as a common-area general contractor.",
            1,
        )
    path.write_text(page)


def patch_coop() -> None:
    path = PUBLIC / "services" / "general-contractor" / "co-op-condo-renovation" / "index.html"
    page = path.read_text()
    needle = "Call (516) 756-9139 to schedule a free estimate in your apartment."
    insert = (
        needle
        + " For shared lobbies, vestibules and corridors, see our "
        + '<a href="/services/general-contractor/lobby-hallway-renovation/">lobby and hallway renovation</a> service.'
    )
    if needle in page and "lobby-hallway-renovation" not in page[page.find(needle) : page.find(needle) + 400]:
        page = page.replace(needle, insert, 1)
    page = add_related_link(page)
    path.write_text(page)


def patch_sitemap() -> None:
    path = PUBLIC / "sitemap.xml"
    xml = path.read_text()
    loc = f"<loc>{URL}</loc>"
    if loc not in xml:
        entry = f"<url><loc>{URL}</loc><lastmod>{TODAY}</lastmod><priority>0.85</priority></url>"
        xml = xml.replace(
            "<url><loc>https://www.trimoco.com/services/general-contractor/plaster-and-skim-coating/</loc>",
            entry + "<url><loc>https://www.trimoco.com/services/general-contractor/plaster-and-skim-coating/</loc>",
            1,
        )
        path.write_text(xml)
    index = PUBLIC / "sitemap-index.xml"
    index.write_text(
        '<?xml version="1.0" encoding="UTF-8"?><sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"<sitemap><loc>https://www.trimoco.com/sitemap.xml</loc><lastmod>{TODAY}</lastmod></sitemap></sitemapindex>"
    )


def patch_llms() -> None:
    path = PUBLIC / "llms.txt"
    text = path.read_text()
    line = (
        "- [Lobby and hallway renovation](https://www.trimoco.com/services/general-contractor/lobby-hallway-renovation/): "
        "Lobby, vestibule and corridor renovations for occupied NYC condo and co-op buildings, including phasing, board packages and COIs.\n"
    )
    if "lobby-hallway-renovation" not in text:
        text = text.replace(
            "- [Co-op and condo renovation]",
            line + "- [Co-op and condo renovation]",
            1,
        )
        path.write_text(text)


def patch_sitewide() -> None:
    for path in PUBLIC.rglob("*.html"):
        page = path.read_text()
        original = page
        if path != OUT:
            page = add_related_link(page)
        page = add_footer_link(page)
        if page != original:
            path.write_text(page)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build_page())
    patch_hub()
    patch_coop()
    patch_sitemap()
    patch_llms()
    patch_sitewide()
    print("wrote", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
