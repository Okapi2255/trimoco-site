#!/usr/bin/env python3
"""Add four Dec 30, 2026 SEO/AEO pages and wire them into hubs, nav, sitemaps and llms.txt."""
from __future__ import annotations

import html as html_lib
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
AREA_TEMPLATE = PUBLIC / "areas" / "montauk-napeague-amagansett" / "index.html"
GUIDE_TEMPLATE = PUBLIC / "guides" / "nyc-bathroom-kitchen-remodel-permits" / "index.html"
SERVICE_TEMPLATE = PUBLIC / "services" / "plumber" / "sink-and-faucet-installation" / "index.html"
TODAY = "2026-12-30"
PHONE = "(516) 756-9139"
TEL = "tel:+15167569139"

QUOGUE_SLUG = "quogue-east-quogue-hampton-bays"
NW_SLUG = "northwest-harbor-wainscott"
GUIDE_SLUG = "move-kitchen-bathroom-plumbing-manhattan"
BK_SLUG = "brooklyn-sink-and-faucet-installation"

QUOGUE_URL = f"https://www.trimoco.com/areas/{QUOGUE_SLUG}/"
NW_URL = f"https://www.trimoco.com/areas/{NW_SLUG}/"
GUIDE_URL = f"https://www.trimoco.com/guides/{GUIDE_SLUG}/"
BK_URL = f"https://www.trimoco.com/services/plumber/{BK_SLUG}/"
BK_PATH = f"/services/plumber/{BK_SLUG}/"


def faq_html(items: list[tuple[str, str]]) -> str:
    parts = ['<h2 data-astro-cid-fb3qbcs3>FAQ</h2>']
    for q, a in items:
        parts.append(f'<h3 data-astro-cid-fb3qbcs3>{q}</h3>')
        parts.append(f'<p data-astro-cid-fb3qbcs3>{a}</p>')
    return "\n".join(parts)


def related_html(links: list[tuple[str, str]]) -> str:
    lis = "\n".join(
        f'<li data-astro-cid-fb3qbcs3>\n<a href="{href}" data-astro-cid-fb3qbcs3>{label}</a>\n</li>'
        for href, label in links
    )
    return f'<h2 data-astro-cid-fb3qbcs3>Related Trimoco pages</h2>\n<ul data-astro-cid-fb3qbcs3>\n{lis}\n</ul>'


def page_shell(
    *,
    crumb_parent_href: str,
    crumb_parent: str,
    crumb_here: str,
    label: str,
    h1: str,
    published_note: str,
    body: str,
) -> str:
    return f''' <section class="bg-surface border-b border-border pt-[max(6rem,_clamp(3rem,_6vw,_5rem))] pb-[clamp(3rem,_6vw,_5rem)]" aria-label="Guide header" data-astro-cid-fb3qbcs3> <div class="container-site max-w-[760px]" data-astro-cid-fb3qbcs3> <nav aria-label="Breadcrumb" class="flex items-center gap-2 text-[0.8125rem] text-text-muted mb-5" data-astro-cid-fb3qbcs3> <a href="/" class="text-text-muted hover:text-accent transition-colors duration-150 no-underline" data-astro-cid-fb3qbcs3>Home</a> <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" data-astro-cid-fb3qbcs3>
<polyline points="9 18 15 12 9 6" data-astro-cid-fb3qbcs3>
</polyline>
</svg> <a href="{crumb_parent_href}" class="text-text-muted hover:text-accent transition-colors duration-150 no-underline" data-astro-cid-fb3qbcs3>{crumb_parent}</a> <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" data-astro-cid-fb3qbcs3>
<polyline points="9 18 15 12 9 6" data-astro-cid-fb3qbcs3>
</polyline>
</svg> <span aria-current="page" class="text-text-secondary" data-astro-cid-fb3qbcs3>{crumb_here}</span> </nav> <span class="section-label" data-astro-cid-fb3qbcs3>{label}</span> <h1 class="text-[clamp(2rem,_5vw,_3rem)] font-bold text-text mb-4 leading-[1.1]" data-astro-cid-fb3qbcs3>{h1}</h1> <p class="text-sm text-text-muted" data-astro-cid-fb3qbcs3>{published_note}</p> </div> </section> <section class="section-pad" aria-label="Guide content" data-astro-cid-fb3qbcs3> <div class="container-site max-w-[760px]" data-astro-cid-fb3qbcs3> <div class="prose-legal guide" data-astro-cid-fb3qbcs3>
{body}
</div> </div> </section> '''


def replace_meta(html: str, *, title: str, desc: str, url: str, og_image: str, og_type: str | None = None) -> str:
    html = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", html, count=1)
    html = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{desc}">', html, count=1)
    html = re.sub(r'<link rel="canonical" href=".*?">', f'<link rel="canonical" href="{url}">', html, count=1)
    html = re.sub(r'<meta property="og:title" content=".*?">', f'<meta property="og:title" content="{title}">', html, count=1)
    html = re.sub(r'<meta property="og:description" content=".*?">', f'<meta property="og:description" content="{desc}">', html, count=1)
    html = re.sub(r'<meta property="og:url" content=".*?">', f'<meta property="og:url" content="{url}">', html, count=1)
    html = re.sub(r'<meta property="og:image" content=".*?">', f'<meta property="og:image" content="{og_image}">', html, count=1)
    html = re.sub(r'<meta name="twitter:title" content=".*?">', f'<meta name="twitter:title" content="{title}">', html, count=1)
    html = re.sub(r'<meta name="twitter:description" content=".*?">', f'<meta name="twitter:description" content="{desc}">', html, count=1)
    html = re.sub(r'<meta name="twitter:image" content=".*?">', f'<meta name="twitter:image" content="{og_image}">', html, count=1)
    if og_type:
        html = re.sub(r'<meta property="og:type" content=".*?">', f'<meta property="og:type" content="{og_type}">', html, count=1)
    return html


def article_ld(headline: str, desc: str, url: str, image: str) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": headline,
        "description": desc,
        "datePublished": TODAY,
        "dateModified": TODAY,
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "image": image,
        "inLanguage": "en-US",
        "author": {"@type": "Organization", "name": "Trimoco LLC", "url": "https://www.trimoco.com/"},
        "publisher": {
            "@type": "Organization",
            "name": "Trimoco LLC",
            "url": "https://www.trimoco.com/",
            "logo": {"@type": "ImageObject", "url": "https://www.trimoco.com/images/logo.png"},
        },
    }


def service_ld(name: str, desc: str, url: str, service_type: str) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": name,
        "description": desc,
        "provider": {"@id": "https://www.trimoco.com/#business"},
        "url": url,
        "serviceType": service_type,
        "areaServed": name,
    }


def faq_ld(items: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": html_lib.unescape(q),
                "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", html_lib.unescape(a))},
            }
            for q, a in items
        ],
    }


def breadcrumb_ld(parent_name: str, parent_url: str, name: str, url: str) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.trimoco.com/"},
            {"@type": "ListItem", "position": 2, "name": parent_name, "item": parent_url},
            {"@type": "ListItem", "position": 3, "name": name, "item": url},
        ],
    }


def replace_jsonld(html: str, replacements: dict[str, dict]) -> str:
    def repl(match: re.Match[str]) -> str:
        data = json.loads(match.group(1))
        t = data.get("@type")
        key = t if isinstance(t, str) else None
        if key in replacements:
            return '<script type="application/ld+json">' + json.dumps(replacements[key], ensure_ascii=False) + "</script>"
        if isinstance(t, list) and "LocalBusiness" in t and "LocalBusiness" in replacements:
            merged = data
            extra = replacements["LocalBusiness"]
            names = {item.get("name") for item in merged.get("areaServed", [])}
            for item in extra.get("areaServed_add", []):
                if item["name"] not in names:
                    merged.setdefault("areaServed", []).append(item)
            return '<script type="application/ld+json">' + json.dumps(merged, ensure_ascii=False) + "</script>"
        return match.group(0)

    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', repl, html, flags=re.S)


QUOGUE_FAQ = [
    (
        "Do you work as a general contractor in Quiogue?",
        "Yes. Trimoco is a general contractor for Quiogue houses, including kitchen and bathroom remodels, tile, flooring, trim and painting. Quiogue is a Town of Southampton hamlet between Westhampton and Quogue, not Quogue Village, so permits, when required, go through the town.",
    ),
    (
        "Can you remodel a bathroom in Hampton Bays or East Quogue?",
        "Yes. Bathroom remodeling in Hampton Bays and East Quogue covers demolition, waterproofing, tile, fixtures, plumbing and electrical. Licensed Master Plumber on Staff and Licensed Electrician on Staff handle the trade work those rooms need.",
    ),
    (
        "Do you remodel kitchens in East Quogue?",
        "Yes. Kitchen remodeling in East Quogue includes layout, cabinetry, counters, lighting and appliance connections, with a written estimate after a walkthrough. The same kitchen scope applies in Quogue, Quiogue, Hampton Bays, Remsenburg-Speonk and West Tiana.",
    ),
    (
        "Is Quogue Village different from Quiogue and East Quogue for permits?",
        "Yes. Quogue is an incorporated village with its own building department. Quiogue, East Quogue, Hampton Bays, Remsenburg-Speonk and West Tiana are hamlets in the Town of Southampton. We confirm which office covers your address before work is scheduled.",
    ),
    (
        "Do you also serve Remsenburg-Speonk and West Tiana?",
        "Yes. Remsenburg-Speonk sits west of Westhampton, and West Tiana is the hamlet beside Hampton Bays. Both are in the Town of Southampton. Kitchen and bath work is planned the same way as in Quiogue and East Quogue, with the address confirmed before any filing.",
    ),
    (
        "How do I get an estimate for a Quogue or Hampton Bays project?",
        "Call (516) 756-9139 or use the free estimate form. We respond within 1 hour, Monday to Saturday, 8:00 AM to 6:00 PM. Sunday is closed. After a visit we put the scope in a written estimate.",
    ),
]

NW_FAQ = [
    (
        "Do you remodel kitchens in Northwest Harbor?",
        "Yes. Trimoco remodels kitchens in Northwest Harbor, including cabinetry, counters, lighting, appliance connections and layout changes when the house allows them. Northwest Harbor is a hamlet in the Town of East Hampton.",
    ),
    (
        "Can you handle bathroom remodeling in Northwest Harbor?",
        "Yes. Bathroom remodeling in Northwest Harbor covers demolition, waterproofing, tile, fixtures, plumbing and electrical. Licensed Master Plumber on Staff and Licensed Electrician on Staff cover the trade work.",
    ),
    (
        "Are you a kitchen remodeler in Wainscott?",
        "Yes. We remodel kitchens in Wainscott houses on the western edge of East Hampton Town, between East Hampton Village and Bridgehampton. We confirm the address is outside village limits before anything is filed.",
    ),
    (
        "Who issues permits for Northwest Harbor and Wainscott?",
        "Northwest Harbor and Wainscott are hamlets in the Town of East Hampton, not separate villages. Kitchen and bath permits, when the scope requires them, go through the Town of East Hampton building department. East Hampton Village is a separate office.",
    ),
    (
        "Do you also work in nearby East Hampton, Amagansett and Montauk?",
        "Yes. See our East Hampton page for town-wide coverage, and our Montauk, Napeague and Amagansett page for East End coastal houses.",
    ),
    (
        "How do I get an estimate for a Northwest Harbor or Wainscott kitchen or bath?",
        "Call (516) 756-9139 or use the free estimate form. We respond within 1 hour, Monday to Saturday, 8:00 AM to 6:00 PM. Sunday is closed.",
    ),
]

GUIDE_FAQ = [
    (
        "Can you move a kitchen or bathroom to a new location in a Manhattan apartment?",
        "Sometimes. A layout change is possible only when the building's wet-over-dry rules, the nearest waste and vent risers, and the co-op or condo alteration agreement all allow it. Many boards refuse a kitchen or bath over a neighbor's living room or bedroom. A licensed plumber consultation is the practical way to see whether the stacks can serve the new location.",
    ),
    (
        "What are wet-over-dry rules in a Manhattan co-op or condo?",
        "Wet-over-dry rules limit putting a kitchen, bathroom, laundry or other wet room over a dry room below, such as a living room or bedroom. Buildings use these rules to reduce leak damage. The alteration agreement, house rules or architect review usually state what the board will allow. Board approval is separate from a DOB permit.",
    ),
    (
        "Do I need a DOB permit to move kitchen or bathroom plumbing in Manhattan?",
        "Yes, when the work alters, rearranges or relocates piping. NYC Department of Buildings plumbing permits are obtained by a Licensed Master Plumber. Replacing a faucet or sink in the same location, without changing shutoff valves or the trap, is often treated as fixture work rather than a relocation. Confirm the scope before demolition.",
    ),
    (
        "Why do risers and venting limit a Manhattan kitchen or bath move?",
        "Apartment kitchens and baths drain and vent through building risers. Moving a fixture far from those stacks can mean long horizontal runs, insufficient slope, or a vent that cannot reach the stack. Those limits often decide whether a new island sink, relocated toilet or moved shower is realistic.",
    ),
    (
        "When does a licensed plumber consultation help?",
        "A consultation helps before you lock a layout, order custom cabinets, or submit a board package. The plumber can locate the waste, water and vent risers, say how far fixtures can move, and flag work that will need a DOB filing. Trimoco has a Licensed Master Plumber on Staff for that review.",
    ),
    (
        "Is board approval the same as a DOB permit?",
        "No. The co-op or condo alteration agreement is the building's approval. A DOB permit is the city's approval when the scope requires one. Either one can stop the job. See our NYC kitchen and bath permits guide for how those two tracks differ.",
    ),
]

BK_FAQ = [
    (
        "Do you install sinks and faucets in Brooklyn homes and apartments?",
        "Yes. Trimoco installs kitchen sinks, bathroom vanities and faucets in Brooklyn brownstones, row houses, co-ops and condos. The work includes shutting off water, setting the fixture, connecting supply lines and the drain, and checking for leaks before we leave.",
    ),
    (
        "Can you replace a Brooklyn faucet without replacing the sink?",
        "Yes. A faucet swap is common when the sink is still sound. We check the deck holes, the existing shutoffs and the supply connections. If a shutoff valve does not close, we flag it before the new faucet goes on.",
    ),
    (
        "Do older Brooklyn buildings need new shutoff valves during a sink install?",
        "Often the existing valves are stiff, corroded or no longer close fully. We inspect them when the old sink or faucet comes out. If a valve cannot isolate the fixture, replacing it is part of a reliable installation rather than an extra surprise later.",
    ),
    (
        "Is sink or faucet installation in Brooklyn the same as a full kitchen remodel?",
        "No. This page is for fixture installation: sinks, faucets, supply lines and drain connections. A full kitchen or bathroom renovation is a larger scope. See our kitchen renovation and bathroom renovation pages for that work.",
    ),
    (
        "Do you also install sinks and faucets outside Brooklyn?",
        "Yes. Our general sink and faucet installation page covers NYC, including Manhattan. We also work in Queens and on Long Island. Call with the address and the fixture you want installed.",
    ),
    (
        "How do I book sink or faucet installation in Brooklyn?",
        "Call (516) 756-9139 or use the free estimate form. We respond within 1 hour, Monday to Saturday, 8:00 AM to 6:00 PM. Sunday is closed.",
    ),
]


def quogue_body() -> str:
    related = related_html(
        [
            ("/areas/westhampton/", "Westhampton and Westhampton Beach contractor"),
            ("/areas/hamptons/", "General contractor in the Hamptons"),
            ("/services/general-contractor/kitchen-renovation/", "Kitchen renovation"),
            ("/services/general-contractor/bathroom-renovation/", "Bathroom renovation"),
            ("/guides/long-island-kitchen-bathroom-remodel-permits/", "Long Island kitchen and bath permits"),
            ("/contact/", "Get a Free Estimate"),
        ]
    )
    return f'''
<p class="lead" data-astro-cid-fb3qbcs3>Trimoco Construction is a general contractor for kitchens and bathrooms in Quogue, Quiogue, East Quogue and Hampton Bays, and we also work in Remsenburg-Speonk and West Tiana. If you are searching for a general contractor in Quiogue, a bathroom remodeler in Quiogue, a kitchen remodeler in East Quogue, a bathroom remodeler in Hampton Bays, a bathroom remodeler in East Quogue, or a general contractor in West Tiana, this page is the local starting point.</p>
<p data-astro-cid-fb3qbcs3>These communities sit just east of Westhampton, on the western edge of the Hamptons. We handle the whole job: layout, demolition, waterproofing, tile, cabinetry, stone, plumbing and electrical. For Westhampton and Westhampton Beach, see our <a href="/areas/westhampton/" data-astro-cid-fb3qbcs3>Westhampton contractor page</a>. For the wider East End, see <a href="/areas/hamptons/" data-astro-cid-fb3qbcs3>the Hamptons</a>.</p>
<h2 data-astro-cid-fb3qbcs3>Are you a general contractor in Quiogue?</h2>
<p data-astro-cid-fb3qbcs3>Yes. Quiogue is a Town of Southampton hamlet between Westhampton and Quogue. It is easy to confuse with Quogue Village, but they are not the same place and they do not use the same building department. A general contractor in Quiogue has to confirm the address before any permit is filed. Kitchen and bath work here is a standard remodel: protect the house, open the room, fix what the walls reveal, then finish cabinetry, tile, plumbing and electrical.</p>
<h2 data-astro-cid-fb3qbcs3>Who is a bathroom remodeler in Quiogue, East Quogue and Hampton Bays?</h2>
<p data-astro-cid-fb3qbcs3>Trimoco remodels bathrooms in Quiogue, East Quogue and Hampton Bays, from a hall bath refresh to a primary bath taken down to the studs. Bathroom remodeling in these houses has to handle summer humidity, sandy weekends and, in many cases, a closed-up winter. Licensed Master Plumber on Staff and Licensed Electrician on Staff cover the plumbing, lighting, fans and heated floors those rooms need.</p>
<ul data-astro-cid-fb3qbcs3>
<li data-astro-cid-fb3qbcs3>Guest baths and pool baths that take heavy summer use</li>
<li data-astro-cid-fb3qbcs3>Primary baths rebuilt from the studs, including walk-in showers</li>
<li data-astro-cid-fb3qbcs3>Tile, waterproofing and fixture replacement</li>
<li data-astro-cid-fb3qbcs3>Plumbing and electrical rough-in when walls are already open</li>
</ul>
<p data-astro-cid-fb3qbcs3>More on the trade sequence is on our <a href="/services/general-contractor/bathroom-renovation/" data-astro-cid-fb3qbcs3>bathroom renovation service</a> page.</p>
<h2 data-astro-cid-fb3qbcs3>Do you remodel kitchens in East Quogue?</h2>
<p data-astro-cid-fb3qbcs3>Yes. Kitchen remodeling in East Quogue usually means working in a lived-in or seasonal house: keep a temporary setup if we can, protect floors, and sequence plumbing and electrical so the room comes back in order. The same kitchen scope applies in Quogue, Quiogue, Hampton Bays, Remsenburg-Speonk and West Tiana. See our <a href="/services/general-contractor/kitchen-renovation/" data-astro-cid-fb3qbcs3>kitchen renovation service</a> for how a project runs from walkthrough to final finish.</p>
<h2 data-astro-cid-fb3qbcs3>What should a general contractor in West Tiana know about the house?</h2>
<p data-astro-cid-fb3qbcs3>West Tiana is the hamlet beside Hampton Bays, in the Town of Southampton. Houses here include year-round homes and summer places closer to the bay. A general contractor in West Tiana still confirms the address, the building department and whether the house sits in a flood-prone area before exterior or structural work is planned. Interior kitchen and bath work follows the same written scope as Hampton Bays.</p>
<h2 data-astro-cid-fb3qbcs3>How do Quogue Village and Town of Southampton permits differ?</h2>
<p data-astro-cid-fb3qbcs3>Quogue is an incorporated village with its own building department. Quiogue, East Quogue, Hampton Bays, Remsenburg-Speonk and West Tiana are hamlets in the Town of Southampton. Kitchen and bathroom permits, when the scope requires them, go to the office that covers the street. We confirm that before work is scheduled. For town and village examples across Long Island, see our <a href="/guides/long-island-kitchen-bathroom-remodel-permits/" data-astro-cid-fb3qbcs3>Long Island kitchen and bath permits guide</a>.</p>
<h2 data-astro-cid-fb3qbcs3>Do you also serve Remsenburg-Speonk?</h2>
<p data-astro-cid-fb3qbcs3>Yes. Remsenburg and Speonk are neighboring hamlets west of Westhampton, both in the Town of Southampton. Neither is its own village. These streets have a mix of year-round houses and summer homes. We plan kitchens and baths around the season when that is how you use the house, with a written scope after a visit and photo updates if you are not on site every day.</p>
<h2 data-astro-cid-fb3qbcs3>How is this page different from the Westhampton page?</h2>
<p data-astro-cid-fb3qbcs3>Our <a href="/areas/westhampton/" data-astro-cid-fb3qbcs3>Westhampton and Westhampton Beach</a> page covers the villages and hamlets around Westhampton, including notes on Quiogue, Quogue and Hampton Bays. This page is the dedicated starting point for Quogue, Quiogue, East Quogue, Hampton Bays, Remsenburg-Speonk and West Tiana. Use whichever page matches the town you typed, then call us with the address so we can confirm the building department.</p>
<h2 data-astro-cid-fb3qbcs3>Why Trimoco</h2>
<ul data-astro-cid-fb3qbcs3>
<li data-astro-cid-fb3qbcs3>Kitchen, bathroom and interior renovations for Quogue, Quiogue, East Quogue, Hampton Bays, Remsenburg-Speonk and West Tiana</li>
<li data-astro-cid-fb3qbcs3>Licensed Electrician on Staff and Licensed Master Plumber on Staff</li>
<li data-astro-cid-fb3qbcs3>1-year warranty</li>
<li data-astro-cid-fb3qbcs3>We respond within 1 hour, Monday to Saturday, 8 AM to 6 PM. Sunday is closed.</li>
</ul>
<p data-astro-cid-fb3qbcs3>Trimoco covers neighborhoods across Nassau County and Suffolk County, as well as Manhattan, Brooklyn and Queens. The company is based in Farmingdale, NY 11735.</p>
{faq_html(QUOGUE_FAQ)}
<h2 data-astro-cid-fb3qbcs3>Get an estimate</h2>
<p data-astro-cid-fb3qbcs3>Tell us about your kitchen, bathroom or whole-home project in Quogue, Quiogue, East Quogue, Hampton Bays, Remsenburg-Speonk or West Tiana. We respond within 1 hour, Monday to Saturday, 8 AM to 6 PM. <a href="/contact/" data-astro-cid-fb3qbcs3>Contact Trimoco</a> or call {PHONE}.</p>
{related}
<p data-astro-cid-fb3qbcs3>When you are ready to talk through the project, <a href="/contact/" data-astro-cid-fb3qbcs3>Get a Free Estimate</a> or call <a href="{TEL}" data-astro-cid-fb3qbcs3>{PHONE}</a>.</p>
<p class="src" data-astro-cid-fb3qbcs3>Trimoco Construction. Farmingdale, NY 11735.</p>
'''


def nw_body() -> str:
    related = related_html(
        [
            ("/areas/east-hampton/", "East Hampton kitchen and bath remodeling"),
            ("/areas/montauk-napeague-amagansett/", "Montauk, Napeague and Amagansett"),
            ("/areas/hamptons/", "General contractor in the Hamptons"),
            ("/services/general-contractor/kitchen-renovation/", "Kitchen renovation"),
            ("/services/general-contractor/bathroom-renovation/", "Bathroom renovation"),
            ("/guides/long-island-kitchen-bathroom-remodel-permits/", "Long Island kitchen and bath permits"),
            ("/contact/", "Get a Free Estimate"),
        ]
    )
    return f'''
<p class="lead" data-astro-cid-fb3qbcs3>Trimoco Construction remodels kitchens and bathrooms in Northwest Harbor and Wainscott, two hamlets in the Town of East Hampton. If you are searching for a kitchen remodeler in Northwest Harbor, bathroom remodeling in Northwest Harbor, kitchen remodeling in Northwest Harbor, or a kitchen remodeler in Wainscott, this page is the local starting point.</p>
<p data-astro-cid-fb3qbcs3>Northwest Harbor covers houses around the harbor and nearby Northwest Woods lots. Wainscott sits on the western edge of town, between East Hampton Village and Bridgehampton. We handle layout, demolition, waterproofing, tile, cabinetry, stone, plumbing and electrical. For town-wide coverage, see our <a href="/areas/east-hampton/" data-astro-cid-fb3qbcs3>East Hampton kitchen and bath page</a>. For coastal houses farther east, see <a href="/areas/montauk-napeague-amagansett/" data-astro-cid-fb3qbcs3>Montauk, Napeague and Amagansett</a>.</p>
<h2 data-astro-cid-fb3qbcs3>Do you remodel kitchens in Northwest Harbor?</h2>
<p data-astro-cid-fb3qbcs3>Yes. Kitchen remodeling in Northwest Harbor is planned around how the house is used: a full summer household, a quieter off-season, and deliveries that have to reach a residential street rather than a village storefront. We confirm cabinetry, stone and appliance locations before demolition, then run plumbing and electrical so the kitchen comes back in order. The same kitchen scope applies in Wainscott.</p>
<p data-astro-cid-fb3qbcs3>See our <a href="/services/general-contractor/kitchen-renovation/" data-astro-cid-fb3qbcs3>kitchen renovation service</a> for the full sequence from walkthrough to final finish.</p>
<h2 data-astro-cid-fb3qbcs3>Can you handle bathroom remodeling in Northwest Harbor?</h2>
<p data-astro-cid-fb3qbcs3>Yes. Bathroom remodeling in Northwest Harbor covers guest baths, primary baths and full rebuilds. The sequence is protect the house, open the room, waterproof, then tile and set fixtures. Licensed Master Plumber on Staff and Licensed Electrician on Staff cover the plumbing, lighting, fans and heated floors those rooms need. More on our <a href="/services/general-contractor/bathroom-renovation/" data-astro-cid-fb3qbcs3>bathroom renovation service</a>.</p>
<h2 data-astro-cid-fb3qbcs3>Are you a kitchen remodeler in Wainscott?</h2>
<p data-astro-cid-fb3qbcs3>Yes. Wainscott kitchens often sit in houses that work as second homes, with owners in the city during the week. We confirm selections before demolition, settle access with you or a caretaker, and send photo updates while the work is underway. We also confirm the address is outside East Hampton Village limits before anything is filed, because village and town building departments are not the same office.</p>
<h2 data-astro-cid-fb3qbcs3>Who issues permits for Northwest Harbor and Wainscott?</h2>
<p data-astro-cid-fb3qbcs3>Northwest Harbor and Wainscott are not separate villages. Kitchen and bathroom permits, when the scope requires them, go through the Town of East Hampton building department. East Hampton Village has its own rules. We confirm the address before work is scheduled. For town and village examples across Long Island, see our <a href="/guides/long-island-kitchen-bathroom-remodel-permits/" data-astro-cid-fb3qbcs3>Long Island kitchen and bath permits guide</a>.</p>
<h2 data-astro-cid-fb3qbcs3>How should a second-home kitchen or bath be scheduled?</h2>
<p data-astro-cid-fb3qbcs3>Many owners want the house ready for the season. That means scoping early, ordering cabinets, stone and tile ahead of demolition, and doing noisy work when the house is empty. How long a project takes depends on scope, materials and whether a town permit is needed, so we set the schedule after the walkthrough instead of promising a number up front.</p>
<h2 data-astro-cid-fb3qbcs3>How is this page different from the East Hampton page?</h2>
<p data-astro-cid-fb3qbcs3>Our <a href="/areas/east-hampton/" data-astro-cid-fb3qbcs3>East Hampton</a> page covers the town as a whole, including East Hampton Village, Amagansett, Springs, Wainscott and Montauk. This page is the dedicated starting point for Northwest Harbor and Wainscott kitchen and bath searches. Nearby coastal work in Montauk, Napeague and Amagansett is on our <a href="/areas/montauk-napeague-amagansett/" data-astro-cid-fb3qbcs3>Montauk, Napeague and Amagansett</a> page.</p>
<h2 data-astro-cid-fb3qbcs3>Why Trimoco</h2>
<ul data-astro-cid-fb3qbcs3>
<li data-astro-cid-fb3qbcs3>Kitchen and bathroom remodeling for Northwest Harbor and Wainscott houses</li>
<li data-astro-cid-fb3qbcs3>Licensed Electrician on Staff and Licensed Master Plumber on Staff</li>
<li data-astro-cid-fb3qbcs3>1-year warranty</li>
<li data-astro-cid-fb3qbcs3>We respond within 1 hour, Monday to Saturday, 8 AM to 6 PM. Sunday is closed.</li>
</ul>
<p data-astro-cid-fb3qbcs3>Trimoco covers neighborhoods across Nassau County and Suffolk County, as well as Manhattan, Brooklyn and Queens. The company is based in Farmingdale, NY 11735.</p>
{faq_html(NW_FAQ)}
<h2 data-astro-cid-fb3qbcs3>Get an estimate</h2>
<p data-astro-cid-fb3qbcs3>Tell us about your kitchen or bathroom project in Northwest Harbor or Wainscott. We respond within 1 hour, Monday to Saturday, 8 AM to 6 PM. <a href="/contact/" data-astro-cid-fb3qbcs3>Contact Trimoco</a> or call {PHONE}.</p>
{related}
<p data-astro-cid-fb3qbcs3>When you are ready to talk through the project, <a href="/contact/" data-astro-cid-fb3qbcs3>Get a Free Estimate</a> or call <a href="{TEL}" data-astro-cid-fb3qbcs3>{PHONE}</a>.</p>
<p class="src" data-astro-cid-fb3qbcs3>Trimoco Construction. Farmingdale, NY 11735.</p>
'''


def guide_body() -> str:
    related = related_html(
        [
            ("/guides/nyc-bathroom-kitchen-remodel-permits/", "NYC kitchen and bath permits"),
            ("/services/general-contractor/kitchen-renovation/", "Kitchen renovation"),
            ("/services/general-contractor/bathroom-renovation/", "Bathroom renovation"),
            ("/services/plumber/", "Plumbing for renovations"),
            ("/services/general-contractor/co-op-condo-renovation/", "Co-op and condo renovation"),
            ("/contact/", "Get a Free Estimate"),
        ]
    )
    return f'''
<p class="lead" data-astro-cid-fb3qbcs3>Yes, you can sometimes move kitchen or bathroom plumbing in a Manhattan apartment, but only when the building allows a wet room in the new location, the waste and vent risers can serve it, and the co-op or condo board signs off. A layout that looks simple on a floor plan can still fail because of wet-over-dry rules, stack distance, or a missing alteration agreement. This guide is for co-op and condo owners planning that change. It is not legal advice, and building rules vary.</p>
<p data-astro-cid-fb3qbcs3>For when a NYC permit is required, see our <a href="/guides/nyc-bathroom-kitchen-remodel-permits/" data-astro-cid-fb3qbcs3>NYC kitchen and bath permits guide</a>. For the rooms themselves, see <a href="/services/general-contractor/kitchen-renovation/" data-astro-cid-fb3qbcs3>kitchen renovation</a> and <a href="/services/general-contractor/bathroom-renovation/" data-astro-cid-fb3qbcs3>bathroom renovation</a>.</p>
<h2 data-astro-cid-fb3qbcs3>What kitchen remodel plumbing limitations apply in NYC apartments?</h2>
<p data-astro-cid-fb3qbcs3>Kitchen remodel plumbing limitations in NYC apartments usually come from four places: the building's wet-over-dry rules, the location of waste and vent risers, the alteration agreement, and DOB filing rules when piping moves. Keeping the sink, dishwasher and gas or electric range on the existing wet wall is the simpler path. Moving the sink to an island, shifting the kitchen into a dining room, or opening a wall into a living room is a different job, and it needs a plumber to look at the stacks before anyone draws a final plan.</p>
<h2 data-astro-cid-fb3qbcs3>What bathroom remodel plumbing restrictions apply in Manhattan?</h2>
<p data-astro-cid-fb3qbcs3>Bathroom remodel plumbing restrictions in Manhattan are often stricter than kitchen rules because a toilet, shower and tub all need drain slope and venting. Moving a bathroom across the apartment, stacking a new bath over a neighbor's bedroom, or adding a powder room where no waste line exists can be refused by the board even if a plumber could physically run pipe. Waterproofing, inspections and shutoffs for the work also have to fit the building's work hours and protection rules.</p>
<h2 data-astro-cid-fb3qbcs3>What are wet-over-dry rules in a co-op or condo?</h2>
<p data-astro-cid-fb3qbcs3>Wet-over-dry rules limit placing a kitchen, bathroom, laundry or other wet room over a dry room below, such as a living room, dining room or bedroom. Buildings use the rule to reduce leak damage to the apartment underneath. Some buildings allow a wet room only over another wet room. Others review each request with the building architect. The rule lives in the alteration agreement, house rules or board policy, not in a single citywide sentence that fits every building. Ask for the written rule before you pay for drawings.</p>
<h2 data-astro-cid-fb3qbcs3>How do co-op and condo alteration agreements affect a plumbing move?</h2>
<p data-astro-cid-fb3qbcs3>Most Manhattan co-ops and many condos require an alteration agreement before demolition. The package usually includes a scope, drawings, contractor insurance certificates, and a signed agreement that sets work hours, protection and what the building will not allow. A plumbing relocation almost always triggers that review. Board approval is not a DOB permit, and a DOB permit is not board approval. Either one can stop the job. See our <a href="/services/general-contractor/co-op-condo-renovation/" data-astro-cid-fb3qbcs3>co-op and condo renovation</a> page for how the contractor-side package is prepared.</p>
<h2 data-astro-cid-fb3qbcs3>Why do risers and venting decide whether a fixture can move?</h2>
<p data-astro-cid-fb3qbcs3>Apartment kitchens and baths drain into vertical waste risers and breathe through vent piping tied to those stacks. A toilet or shower that sits close to the stack is a shorter, more reliable connection. A fixture moved far across the apartment needs enough slope on the drain, a vent that can still reach the stack, and a path through floors or ceilings that the building will allow. Cast-iron stacks in older buildings, limited ceiling height, and neighboring apartments all affect that path. This is why a pretty plan can still be a plumbing no.</p>
<h2 data-astro-cid-fb3qbcs3>When do DOB permits apply to a Manhattan plumbing relocation?</h2>
<p data-astro-cid-fb3qbcs3>NYC Department of Buildings rules require a plumbing permit when work alters, rearranges, relocates or permanently removes piping. That filing is obtained by a Licensed Master Plumber. Replacing a faucet or a sink in the same location, without changing shutoff valves or the trap, is often treated as fixture work rather than a relocation. Moving a drain, adding a fixture, or opening a wall to reroute supply lines is usually permit work. Confirm the current DOB guidance for your scope, and see our <a href="/guides/nyc-bathroom-kitchen-remodel-permits/" data-astro-cid-fb3qbcs3>permits guide</a> for cosmetic versus permit-required examples.</p>
<h2 data-astro-cid-fb3qbcs3>When does a Manhattan kitchen remodel plumber consultation help?</h2>
<p data-astro-cid-fb3qbcs3>A Manhattan kitchen remodel plumber consultation helps before you lock a layout, order custom cabinets, or submit the board package. The plumber can locate the waste, water and vent risers, say how far a sink or dishwasher can move, and flag work that will need a DOB filing. The same visit helps a bathroom plan: toilet flange location, shower drain, and whether a new powder room has a legal path to a stack. Trimoco has a Licensed Master Plumber on Staff. See our <a href="/services/plumber/" data-astro-cid-fb3qbcs3>plumbing service</a> page for renovation plumbing.</p>
<h2 data-astro-cid-fb3qbcs3>What should you do before you commit to a new layout?</h2>
<ul data-astro-cid-fb3qbcs3>
<li data-astro-cid-fb3qbcs3>Ask the managing agent for the alteration agreement and any wet-over-dry rule in writing.</li>
<li data-astro-cid-fb3qbcs3>Have a licensed plumber look at the existing risers before drawings are treated as final.</li>
<li data-astro-cid-fb3qbcs3>Keep board approval and DOB filing as two separate tracks.</li>
<li data-astro-cid-fb3qbcs3>Do not order cabinets or stone for a moved sink until the plumbing path is confirmed.</li>
</ul>
<p data-astro-cid-fb3qbcs3>Trimoco Construction walks Manhattan apartments, coordinates the contractor-side board paperwork, and works with the licensed trades the filing requires. We respond within 1 hour, Monday to Saturday, 8:00 AM to 6:00 PM. Sunday is closed.</p>
{faq_html(GUIDE_FAQ)}
<h2 data-astro-cid-fb3qbcs3>Get an estimate</h2>
<p data-astro-cid-fb3qbcs3>If you are planning a Manhattan kitchen or bathroom layout change, tell us the building type and what you want to move. <a href="/contact/" data-astro-cid-fb3qbcs3>Contact Trimoco</a> or call {PHONE}.</p>
{related}
<p data-astro-cid-fb3qbcs3>When you are ready to talk through the project, <a href="/contact/" data-astro-cid-fb3qbcs3>Get a Free Estimate</a> or call <a href="{TEL}" data-astro-cid-fb3qbcs3>{PHONE}</a>.</p>
<p class="src" data-astro-cid-fb3qbcs3>Trimoco Construction. Farmingdale, NY 11735. This guide is general information, not a substitute for your building's rules or DOB requirements.</p>
'''


def write_guide_style_page(
    *,
    template: Path,
    dest: Path,
    title: str,
    desc: str,
    url: str,
    og_src: Path,
    og_name: str,
    crumb_parent_href: str,
    crumb_parent: str,
    crumb_here: str,
    label: str,
    h1: str,
    published: str,
    headline: str,
    faqs: list[tuple[str, str]],
    body: str,
    parent_name: str,
    parent_url: str,
    crumb_name: str,
    area_add: list[dict] | None = None,
    service_type: str | None = None,
    og_type: str | None = None,
) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(og_src, PUBLIC / "images" / "og" / og_name)
    og_url = f"https://www.trimoco.com/images/og/{og_name}"
    html = template.read_text()
    html = replace_meta(html, title=title, desc=desc, url=url, og_image=og_url, og_type=og_type)
    main = page_shell(
        crumb_parent_href=crumb_parent_href,
        crumb_parent=crumb_parent,
        crumb_here=crumb_here,
        label=label,
        h1=h1,
        published_note=published,
        body=body,
    )
    html = re.sub(r"<main[^>]*>.*?</main>", f"<main>{main}</main>", html, count=1, flags=re.S)
    replacements: dict[str, dict] = {
        "Article": article_ld(headline, desc, url, og_url),
        "FAQPage": faq_ld(faqs),
        "BreadcrumbList": breadcrumb_ld(parent_name, parent_url, crumb_name, url),
    }
    if area_add:
        replacements["LocalBusiness"] = {"areaServed_add": area_add}
    if service_type:
        replacements["Service"] = service_ld(headline, desc, url, service_type)
    html = replace_jsonld(html, replacements)
    dest.write_text(html)
    print("wrote", dest.relative_to(ROOT))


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
CHECK_BODY = (
    '<svg class="text-accent shrink-0 mt-[2px]" width="16" height="16" viewBox="0 0 24 24" '
    'fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" '
    'stroke-linejoin="round" aria-hidden="true"> <polyline points="20 6 9 17 4 12"></polyline> </svg>'
)


def brooklyn_faq_html() -> str:
    parts = []
    for i, (q, a) in enumerate(BK_FAQ):
        parts.append(
            f'<div class="faq-item"> <button class="faq-trigger" aria-expanded="false" aria-controls="faq-{i}"> '
            f"<span>{html_lib.escape(q)}</span> {FAQ_ICON} </button> "
            f'<div class="faq-content" id="faq-{i}" role="region" aria-labelledby="faq-{i}"> '
            f"<p>{html_lib.escape(a)}</p> </div> </div>"
        )
    return "".join(parts)


def brooklyn_extra_sections() -> str:
    return """
<section class="section-pad bg-bg-warm" aria-labelledby="bk-sink-answer-heading">
<div class="container-site" style="max-width:48rem">
<span class="section-label">Direct answer</span>
<h2 id="bk-sink-answer-heading" class="text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-4">Who handles faucet installation in Brooklyn, NY?</h2>
<div class="text-[1.0625rem] text-text-secondary leading-[1.65] flex flex-col gap-4">
<p class="m-0">Trimoco Construction installs sinks and faucets in Brooklyn homes, brownstones, row houses, co-ops and condos. A typical visit covers shutting off water, removing the old fixture, setting the new sink or faucet, connecting supply lines and the drain, and checking for leaks. For NYC-wide fixture work, including Manhattan, see our <a href="/services/plumber/sink-and-faucet-installation/">sink and faucet installation</a> page. For broader plumbing, see <a href="/services/plumber/">plumbing for renovations</a>. For Brooklyn remodeling beyond a fixture swap, see our <a href="/areas/brooklyn-ny/">Brooklyn contractor</a> page.</p>
</div>
</div>
</section>
<section class="section-pad" aria-labelledby="bk-sink-scope-heading">
<div class="container-site" style="max-width:48rem">
<span class="section-label">What we install</span>
<h2 id="bk-sink-scope-heading" class="text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-4">What does sink installation in Brooklyn include?</h2>
<div class="text-[1.0625rem] text-text-secondary leading-[1.65] flex flex-col gap-4">
<p class="m-0"><strong>Kitchen sinks.</strong> Drop-in, undermount and farmhouse sinks, including the drain assembly, disposer connection when one is already in place, and supply lines to the faucet.</p>
<p class="m-0"><strong>Bathroom sinks and vanities.</strong> Vessel, undermount and drop-in lavatories, with the faucet, drain and trap aligned so the vanity can close and the sink drains.</p>
<p class="m-0"><strong>Faucets.</strong> Kitchen and bath faucet replacement, including deck-mount and widespread layouts when the existing holes match. If the new faucet needs a different hole pattern, that is a countertop question as well as a plumbing question, and we say so before work starts.</p>
<p class="m-0"><strong>Shutoffs, supplies and traps.</strong> Older Brooklyn buildings often have stiff valves, corroded supplies or a trap that no longer lines up. We inspect those parts when the old fixture comes out and include replacement in the written scope when the existing parts cannot isolate or drain the fixture reliably.</p>
</div>
</div>
</section>
<section class="section-pad bg-bg-warm" aria-labelledby="bk-sink-buildings-heading">
<div class="container-site" style="max-width:48rem">
<span class="section-label">Brooklyn buildings</span>
<h2 id="bk-sink-buildings-heading" class="text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-4">How is sink work different in Brooklyn brownstones and apartments?</h2>
<div class="text-[1.0625rem] text-text-secondary leading-[1.65] flex flex-col gap-4">
<p class="m-0">A Brooklyn brownstone or row house often has a dedicated shutoff at the fixture, but the valves may be old. Access is usually simpler than a high-rise, and the work can often be done without a building-wide water shutdown if the local valves close.</p>
<p class="m-0">A Brooklyn co-op or condo may require notice to the super, protection of halls, and work inside building hours. If the fixture shutoffs fail, the repair can involve a riser shutdown that only the building can authorize. We confirm access and any building rules before the appointment.</p>
<p class="m-0">This page is for fixture installation. Moving a sink to a new wall, relocating drains, or opening a kitchen for a full remodel is a different scope. See <a href="/services/general-contractor/kitchen-renovation/">kitchen renovation</a> and <a href="/services/general-contractor/bathroom-renovation/">bathroom renovation</a>.</p>
</div>
</div>
</section>
<section class="section-pad" aria-labelledby="bk-sink-permit-heading">
<div class="container-site" style="max-width:48rem">
<span class="section-label">Permits and licensed work</span>
<h2 id="bk-sink-permit-heading" class="text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-4">Does faucet installation in Brooklyn need a permit?</h2>
<div class="text-[1.0625rem] text-text-secondary leading-[1.65] flex flex-col gap-4">
<p class="m-0">NYC Department of Buildings guidance treats simple replacement of an existing faucet or sink as work that often does not need a permit when shutoff valves and the trap stay the same. Changing shutoffs, relocating the fixture, or altering piping is a different scope and can require a plumbing filing by a Licensed Master Plumber. Building rules can still apply in a co-op or condo even when DOB does not require a permit. Trimoco has a Licensed Master Plumber on Staff. For the citywide permit picture, see our <a href="/guides/nyc-bathroom-kitchen-remodel-permits/">NYC kitchen and bath permits guide</a>.</p>
</div>
</div>
</section>
"""


def build_brooklyn_page() -> str:
    title = "Brooklyn Sink &amp; Faucet Installation | Trimoco"
    desc = (
        "Sink and faucet installation in Brooklyn homes, brownstones and apartments, "
        "including shutoff valves, supply lines and drain connections. Free estimate."
    )
    page = SERVICE_TEMPLATE.read_text()
    page = replace_meta(
        page,
        title=title,
        desc=desc,
        url=BK_URL,
        og_image="https://www.trimoco.com/images/og/og-services-plumber.jpg",
    )
    page = page.replace(
        'aria-label="Sink and Faucet Installation service hero"',
        'aria-label="Brooklyn sink and faucet installation service hero"',
    )
    page = page.replace(
        '<span aria-current="page" class="text-text-on-dark-muted capitalize min-w-0 truncate">Sink and Faucet Installation</span>',
        '<span aria-current="page" class="text-text-on-dark-muted capitalize min-w-0 truncate">Brooklyn Sink and Faucet Installation</span>',
    )
    page = page.replace(
        '<span class="capitalize">Sink and Faucet Installation</span> in NYC &amp; Brooklyn',
        '<span class="capitalize">Sink and Faucet Installation</span> in Brooklyn, NY',
    )
    page = page.replace(
        "Trimoco LLC provides professional sink and faucet installation for homes and apartments across NYC, including Manhattan and Brooklyn.",
        "Trimoco Construction installs kitchen sinks, bathroom vanities and faucets in Brooklyn brownstones, row houses, co-ops and condos.",
    )
    old_lead = (
        "Trimoco LLC handles sink and faucet installation across NYC, including Manhattan and Brooklyn, "
        "from pre-war walk-ups to modern high-rise apartments. We replace worn kitchen and bathroom sinks, "
        "install new faucets, and connect supply lines and drain assemblies correctly. Manhattan buildings "
        "present real access constraints. Older shutoffs, tight under-sink spaces, and aging supply lines "
        "often need attention before a new fixture can seat properly. We assess existing conditions before "
        "any work begins, so there are no surprises once the old unit comes out. Whether you are upgrading "
        "a kitchen sink in a co-op or replacing a dripping bathroom faucet in a rental unit, we work cleanly "
        "and leave the space ready to use. Our plumbers are licensed and familiar with NYC Plumbing Code "
        "requirements for fixture fittings and supply connections. Call Trimoco LLC to schedule your sink "
        "or faucet installation in NYC or Brooklyn."
    )
    new_lead = (
        "Trimoco Construction installs sinks and faucets in Brooklyn, NY. If you are searching for faucet "
        "installation in Brooklyn or sink installation in Brooklyn, this page covers fixture work in "
        "brownstones, row houses, co-ops and condos: shutoffs, supply lines, drains and a leak check before "
        "we leave. Older valves and tight under-sink spaces are common, so we inspect existing conditions "
        "before the new fixture goes on. Licensed Master Plumber on Staff handles the plumbing. For NYC-wide "
        'sink and faucet work, see our <a href="/services/plumber/sink-and-faucet-installation/">sink and faucet installation</a> page. '
        "Call (516) 756-9139 to schedule a Brooklyn visit."
    )
    if old_lead not in page:
        raise SystemExit("brooklyn lead paragraph missing")
    page = page.replace(old_lead, new_lead, 1)

    benefits = [
        "Kitchen and bathroom faucet installation in Brooklyn homes and apartments",
        "Sink replacement with supply lines, traps and drain connections checked",
        "Shutoff valves inspected and flagged when they no longer close",
        "Work planned around brownstone access and co-op or condo building rules",
        "Licensed Master Plumber on Staff for fixture and piping work",
    ]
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
            f"{CHECK} {html_lib.escape(text)} </li>"
        )
    page = page[: hero_lis[0].start()] + "".join(new_lis) + page[hero_lis[4].end() :]

    included = [
        "Kitchen sink installation with drain, trap and supply connections",
        "Bathroom vanity sink and faucet installation",
        "Faucet replacement when the existing deck holes match",
        "Shutoff valve inspection before the new fixture is set",
        "Leak check at supplies, valves and the drain after installation",
        "Clear guidance when the job is a remodel rather than a fixture swap",
    ]
    included_html = "".join(
        '<li class="flex items-start gap-[0.625rem] text-[0.9375rem] text-text-secondary leading-[1.45]"> '
        f"{CHECK_BODY} {html_lib.escape(text)} </li>"
        for text in included
    )
    page = re.sub(
        r'(<h3 class="text-\[1\.0625rem\] font-bold mb-4">What\'s included</h3> <ul class="list-none m-0 mb-10 p-0 grid grid-cols-1 sm:grid-cols-2 gap-3">).*?(</ul>)',
        rf"\1 {included_html} \2",
        page,
        count=1,
        flags=re.S,
    )

    page = page.replace("Sink and Faucet Installation FAQ", "Brooklyn Sink and Faucet Installation FAQ")
    page = page.replace(
        "Common questions about sink and faucet installation in Manhattan, NY.",
        "Common questions about sink and faucet installation in Brooklyn, NY.",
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
    close = page.rfind("</div> </div>", inner_start, still)
    if close < 0:
        raise SystemExit("FAQ close not found")
    page = page[:inner_start] + " " + brooklyn_faq_html() + " " + page[close:]

    marker = "<!-- FAQ for this service -->"
    if marker not in page:
        raise SystemExit("FAQ marker missing")
    page = page.replace(marker, brooklyn_extra_sections() + marker, 1)

    def upd(match: re.Match[str]) -> str:
        data = json.loads(match.group(1))
        kind = data.get("@type")
        if kind == "FAQPage":
            data["mainEntity"] = [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in BK_FAQ
            ]
        elif kind == "Service":
            data["name"] = "Sink and Faucet Installation in Brooklyn, NY"
            data["description"] = desc
            data["url"] = BK_URL
            data["serviceType"] = "Sink and faucet installation"
            data["areaServed"] = {"@type": "AdministrativeArea", "name": "Brooklyn, NY"}
        elif kind == "BreadcrumbList":
            data["itemListElement"][-1] = {
                "@type": "ListItem",
                "position": 3,
                "name": "Brooklyn Sink and Faucet Installation",
                "item": BK_URL,
            }
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"

    page = re.sub(r'<script type="application/ld\+json">(.*?)</script>', upd, page, flags=re.S)
    leftovers = [
        "Can Trimoco LLC install a new kitchen sink in my Manhattan apartment?",
        "Common questions about sink and faucet installation in Manhattan, NY.",
        "master electrician",
        "24/7",
    ]
    found = [item for item in leftovers if item.lower() in page.lower()]
    if found:
        raise SystemExit("leftover template content: " + ", ".join(found))
    if "Brooklyn Sink" not in html_lib.unescape(page):
        raise SystemExit("brooklyn title missing")
    return page


def insert_once(html: str, needle: str, addition: str) -> str:
    if addition.strip() in html:
        return html
    if needle not in html:
        return html
    return html.replace(needle, needle + addition, 1)


NEW_AREAS = [
    {
        "slug": QUOGUE_SLUG,
        "nav": "Quogue &amp; Hampton Bays",
        "footer": "Quogue, East Quogue &amp; Hampton Bays",
        "pill": "Quogue &amp; Hampton Bays",
        "panel": "Quogue &amp; Hampton Bays",
    },
    {
        "slug": NW_SLUG,
        "nav": "Northwest Harbor &amp; Wainscott",
        "footer": "Northwest Harbor &amp; Wainscott",
        "pill": "Northwest Harbor",
        "panel": "Northwest Harbor &amp; Wainscott",
    },
]


def sitewide_nav(html: str) -> str:
    desk = (
        'hover:text-accent hover:bg-accent-light capitalize" data-astro-cid-3ef6ksr2> '
        '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="shrink-0 text-text-muted" aria-hidden="true" data-astro-cid-3ef6ksr2> '
        '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z" data-astro-cid-3ef6ksr2></path> '
        '<circle cx="12" cy="10" r="3" data-astro-cid-3ef6ksr2></circle> </svg> Huntington &amp; East Northport </a>'
    )
    desk_add = ""
    for area in NEW_AREAS:
        desk_add += (
            f'<a href="/areas/{area["slug"]}/" class="flex items-center gap-2.5 px-4 py-2 text-[0.9375rem] font-medium text-text-secondary rounded-md no-underline transition-colors duration-150 hover:text-accent hover:bg-accent-light capitalize" data-astro-cid-3ef6ksr2> '
            '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="shrink-0 text-text-muted" aria-hidden="true" data-astro-cid-3ef6ksr2> '
            '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z" data-astro-cid-3ef6ksr2></path> '
            f'<circle cx="12" cy="10" r="3" data-astro-cid-3ef6ksr2></circle> </svg> {area["nav"]} </a>'
        )
    html = insert_once(html, desk, desk_add)

    mobile_marker = '<span class="flex-1" data-astro-cid-3ef6ksr2>Huntington &amp; East Northport</span>'
    if mobile_marker in html and f"/areas/{QUOGUE_SLUG}/" not in html.split(mobile_marker, 1)[1][:2500]:
        i = html.find(mobile_marker)
        j = html.find("</a>", i)
        mobile_add = ""
        for area in NEW_AREAS:
            mobile_add += (
                f'<a href="/areas/{area["slug"]}/" class="flex items-center gap-2.5 px-4 py-2.5 text-[0.9375rem] font-medium text-text-secondary rounded-md no-underline transition-colors duration-150 hover:bg-accent-light hover:text-accent capitalize" data-astro-cid-3ef6ksr2> '
                '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="shrink-0 text-text-muted" aria-hidden="true" data-astro-cid-3ef6ksr2> '
                '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z" data-astro-cid-3ef6ksr2></path> '
                f'<circle cx="12" cy="10" r="3" data-astro-cid-3ef6ksr2></circle> </svg> <span class="flex-1" data-astro-cid-3ef6ksr2>{area["nav"]}</span> '
                '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" class="shrink-0 opacity-40" aria-hidden="true" data-astro-cid-3ef6ksr2> '
                '<line x1="5" y1="12" x2="19" y2="12" data-astro-cid-3ef6ksr2></line><polyline points="12 5 19 12 12 19" data-astro-cid-3ef6ksr2></polyline> </svg> </a>'
            )
        html = html[: j + 4] + mobile_add + html[j + 4 :]

    serving = (
        '<a href="/areas/huntington-east-northport/" class="text-[0.8125rem] text-text-secondary no-underline hover:text-accent transition-colors duration-150 capitalize" data-astro-cid-3ef6ksr2>Huntington &amp; East Northport</a>'
    )
    serving_add = ""
    for area in NEW_AREAS:
        serving_add += (
            ' <span class="text-text-muted select-none" aria-hidden="true" data-astro-cid-3ef6ksr2>·</span> '
            f'<a href="/areas/{area["slug"]}/" class="text-[0.8125rem] text-text-secondary no-underline hover:text-accent transition-colors duration-150 capitalize" data-astro-cid-3ef6ksr2>{area["pill"]}</a>'
        )
    html = insert_once(html, serving, serving_add)

    footer = (
        '<a href="/areas/huntington-east-northport/" class="text-[0.9rem] text-text-footer no-underline transition-colors duration-150 hover:text-accent-light">Huntington &amp; East Northport</a> </li>'
    )
    footer_add = ""
    for area in NEW_AREAS:
        footer_add += (
            f' <li> <a href="/areas/{area["slug"]}/" class="text-[0.9rem] text-text-footer no-underline transition-colors duration-150 hover:text-accent-light">{area["footer"]}</a> </li>'
        )
    html = insert_once(html, footer, footer_add)

    panel = '<span class="min-w-0 capitalize">Huntington &amp; East Northport</span> </a> </li>'
    if panel in html:
        panel_add = ""
        for area in NEW_AREAS:
            panel_add += (
                f'<li> <a href="/areas/{area["slug"]}/" class="flex items-center gap-2 text-sm font-medium text-text-secondary py-[0.375rem] transition-colors duration-150 no-underline hover:text-accent"> '
                '<svg class="text-text-muted shrink-0" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"> '
                '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path> <circle cx="12" cy="10" r="3"></circle> </svg> '
                f'<span class="min-w-0 capitalize">{area["panel"]}</span> </a> </li>'
            )
        html = insert_once(html, panel, panel_add)

    pill = (
        'hover:border-accent hover:text-accent transition-colors duration-150 capitalize"> '
        '<svg class="text-text-muted shrink-0" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"> '
        '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path> <circle cx="12" cy="10" r="3"></circle> </svg> Huntington &amp; East Northport </a> </li>'
    )
    pill_add = ""
    for area in NEW_AREAS:
        pill_add += (
            f'<li> <a href="/areas/{area["slug"]}/" class="inline-flex items-center gap-1.5 py-[0.35rem] px-3 text-[0.8125rem] font-medium text-text-secondary bg-surface border border-border rounded-full no-underline hover:border-accent hover:text-accent transition-colors duration-150 capitalize"> '
            '<svg class="text-text-muted shrink-0" width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"> '
            '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path> <circle cx="12" cy="10" r="3"></circle> </svg> '
            f'{area["pill"]} </a> </li>'
        )
    html = insert_once(html, pill, pill_add)

    desk_sink = (
        'href="/services/plumber/sink-and-faucet-installation/" class="block px-2 py-2 text-[0.9375rem] font-medium text-text-secondary rounded-md no-underline transition-colors duration-150 hover:text-accent hover:bg-accent-light leading-snug capitalize" data-astro-cid-3ef6ksr2> Sink and Faucet Installation </a> </li>'
    )
    desk_sink_add = (
        f'<li data-astro-cid-3ef6ksr2> <a href="{BK_PATH}" class="block px-2 py-2 text-[0.9375rem] font-medium text-text-secondary rounded-md no-underline transition-colors duration-150 hover:text-accent hover:bg-accent-light leading-snug capitalize" data-astro-cid-3ef6ksr2> Brooklyn Sink and Faucet Installation </a> </li>'
    )
    html = insert_once(html, desk_sink, desk_sink_add)

    mobile_sink = 'href="/services/plumber/sink-and-faucet-installation/" class="flex items-center justify-between px-3 py-1.5 text-[0.875rem] text-text-secondary rounded-md no-underline transition-colors duration-150 hover:bg-accent-light hover:text-accent capitalize"'
    if mobile_sink in html and BK_PATH not in html[html.find(mobile_sink) : html.find(mobile_sink) + 1800]:
        i = html.find(mobile_sink)
        j = html.find("</a>", i)
        mobile_sink_add = (
            f'<a href="{BK_PATH}" class="flex items-center justify-between px-3 py-1.5 text-[0.875rem] text-text-secondary rounded-md no-underline transition-colors duration-150 hover:bg-accent-light hover:text-accent capitalize" data-astro-cid-3ef6ksr2> '
            '<span data-astro-cid-3ef6ksr2>Brooklyn Sink and Faucet Installation</span> '
            '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" class="shrink-0 opacity-40" aria-hidden="true" data-astro-cid-3ef6ksr2> '
            '<line x1="5" y1="12" x2="19" y2="12" data-astro-cid-3ef6ksr2></line><polyline points="12 5 19 12 12 19" data-astro-cid-3ef6ksr2></polyline> </svg> </a>'
        )
        html = html[: j + 4] + mobile_sink_add + html[j + 4 :]

    home_sink = 'Sink and Faucet Installation </span> <svg class="shrink-0 text-accent opacity-0 group-hover/row:opacity-100 transition-opacity duration-150"'
    if home_sink in html and BK_PATH not in html[html.find(home_sink) : html.find(home_sink) + 1500]:
        i = html.find(home_sink)
        j = html.find("</li>", i)
        home_add = (
            f'<li class="m-0 p-0"> <a href="{BK_PATH}" class="group/row flex items-center gap-2.5 rounded-md px-2.5 py-[7px] -mx-0.5 no-underline border border-transparent transition-all duration-150 hover:bg-accent-light hover:border-accent-border-medium focus-visible:outline focus-visible:rounded-md"> '
            '<span class="size-[5px] rounded-full shrink-0 bg-accent opacity-70 group-hover/row:opacity-100" aria-hidden="true"></span> '
            '<span class="flex-1 min-w-0 text-[0.9rem] font-medium text-text-secondary group-hover/row:text-text leading-snug transition-colors duration-150"> Brooklyn Sink and Faucet Installation </span> '
            '<svg class="shrink-0 text-accent opacity-0 group-hover/row:opacity-100 transition-opacity duration-150" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"> '
            '<line x1="5" y1="12" x2="19" y2="12"></line> <polyline points="12 5 19 12 12 19"></polyline> </svg> </a> </li>'
        )
        html = html[: j + 5] + home_add + html[j + 5 :]
    return html


def homepage_cards() -> None:
    path = PUBLIC / "index.html"
    html = path.read_text()
    if f"/areas/{QUOGUE_SLUG}/" in html and "Other areas grid" in html:
        # still add cards if missing from the grid
        pass
    m = re.search(
        r'<a href="/areas/huntington-east-northport/" class="card px-5 py-4 flex items-center justify-between gap-3 no-underline group">.*?</a>',
        html,
        flags=re.S,
    )
    if not m:
        raise SystemExit("homepage huntington card not found")
    if f'href="/areas/{QUOGUE_SLUG}/" class="card px-5 py-4' in html:
        return
    extra = ""
    cards = [
        (f"/areas/{QUOGUE_SLUG}/", "Quogue &amp; Hampton Bays", "Quiogue, East Quogue, West Tiana"),
        (f"/areas/{NW_SLUG}/", "Northwest Harbor", "Wainscott, East Hampton Town"),
    ]
    for href, title, sub in cards:
        extra += f'''<a href="{href}" class="card px-5 py-4 flex items-center justify-between gap-3 no-underline group"> <div class="flex items-center gap-2.5 min-w-0"> <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-secondary shrink-0" aria-hidden="true"> <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z">
</path> <circle cx="12" cy="10" r="3">
</circle> </svg> <div class="min-w-0"> <h3 class="font-heading text-[0.9375rem] font-semibold text-text truncate">{title}</h3> <p class="hidden md:block text-[0.72rem] text-text-muted m-0 mt-0.5 truncate"> {sub} </p> </div> </div> <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-accent shrink-0 transition-transform duration-150 group-hover:translate-x-0.5" aria-hidden="true"> <line x1="5" y1="12" x2="19" y2="12">
</line> <polyline points="12 5 19 12 12 19">
</polyline> </svg> </a>'''
    html = html.replace(m.group(0), m.group(0) + extra, 1)
    path.write_text(html)


def hamptons_card(href: str, title: str, blurb: str) -> str:
    return (
        f'<a href="{href}" class="card px-5 py-4 flex flex-col gap-1 no-underline group">'
        '<span class="flex items-center gap-2">'
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-accent shrink-0" aria-hidden="true">'
        '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path><circle cx="12" cy="10" r="3"></circle></svg>'
        f'<span class="font-heading text-[0.9375rem] font-semibold text-text group-hover:text-accent">{title}</span></span>'
        f'<span class="text-[0.8125rem] text-text-secondary">{blurb}</span></a>'
    )


def patch_hamptons() -> None:
    path = PUBLIC / "areas" / "hamptons" / "index.html"
    html = path.read_text()
    if f"/areas/{QUOGUE_SLUG}/" in html:
        return
    needle = '<a href="/areas/westhampton/" class="card px-5 py-4 flex flex-col gap-1 no-underline group">'
    if needle not in html:
        raise SystemExit("hamptons westhampton card missing")
    cards = hamptons_card(
        f"/areas/{QUOGUE_SLUG}/",
        "Quogue, East Quogue &amp; Hampton Bays",
        "Quiogue, Remsenburg-Speonk and West Tiana kitchens and baths.",
    ) + hamptons_card(
        f"/areas/{NW_SLUG}/",
        "Northwest Harbor &amp; Wainscott",
        "Kitchen and bathroom remodeling in these East Hampton Town hamlets.",
    )
    html = html.replace(needle, cards + needle, 1)
    path.write_text(html)


def patch_long_island() -> None:
    path = PUBLIC / "areas" / "long-island-ny" / "index.html"
    html = path.read_text()
    if f"/areas/{QUOGUE_SLUG}/" in html:
        return
    extra = f''' <a href="/areas/{QUOGUE_SLUG}/" class="card px-6 py-5 no-underline group">
<span class="block font-heading text-lg font-bold text-text group-hover:text-accent">Quogue, East Quogue &amp; Hampton Bays</span>
<span class="block text-sm text-text-secondary mt-1">Quiogue, Remsenburg-Speonk and West Tiana</span>
</a> <a href="/areas/{NW_SLUG}/" class="card px-6 py-5 no-underline group">
<span class="block font-heading text-lg font-bold text-text group-hover:text-accent">Northwest Harbor &amp; Wainscott</span>
<span class="block text-sm text-text-secondary mt-1">Kitchen and bath remodeling in East Hampton Town</span>
</a>'''
    needle = '<span class="block text-sm text-text-secondary mt-1">Northport, Centerport, Greenlawn and Dix Hills</span>\n</a> </div> </div> </section>'
    if needle not in html:
        raise SystemExit("long island huntington card missing")
    html = html.replace(
        needle,
        '<span class="block text-sm text-text-secondary mt-1">Northport, Centerport, Greenlawn and Dix Hills</span>\n</a>'
        + extra
        + " </div> </div> </section>",
        1,
    )
    path.write_text(html)


def patch_westhampton() -> None:
    path = PUBLIC / "areas" / "westhampton" / "index.html"
    html = path.read_text()
    if f"/areas/{QUOGUE_SLUG}/" in html:
        return
    needle = "Nearby Hamlets &amp; Exterior Care"
    if needle not in html and "Nearby Hamlets & Exterior Care" not in html:
        raise SystemExit("westhampton nearby heading missing")
    insert = (
        f'<p class="text-base text-text-secondary leading-[1.75]">For a dedicated page covering Quogue, Quiogue, East Quogue, Hampton Bays, Remsenburg-Speonk and West Tiana, see <a href="/areas/{QUOGUE_SLUG}/" class="text-accent underline underline-offset-2">Quogue, East Quogue and Hampton Bays</a>.</p>'
    )
    marker = '<h2 id="wh-nearby-exterior-heading"'
    i = html.find(marker)
    if i < 0:
        raise SystemExit("westhampton nearby h2 missing")
    # insert after the nearby intro paragraph block's first paragraph if possible
    p = html.find("</p>", html.find("Westhampton work often continues", i))
    if p < 0:
        raise SystemExit("westhampton nearby paragraph missing")
    html = html[: p + 4] + insert + html[p + 4 :]
    path.write_text(html)


def patch_east_hampton() -> None:
    path = PUBLIC / "areas" / "east-hampton" / "index.html"
    html = path.read_text()
    if f"/areas/{NW_SLUG}/" in html:
        return
    insert = (
        f'<p class="text-base text-text-secondary leading-[1.75]">For a dedicated kitchen and bath page covering Northwest Harbor and Wainscott, see <a href="/areas/{NW_SLUG}/" class="text-accent underline underline-offset-2">Northwest Harbor and Wainscott</a>.</p>'
    )
    marker = "Nearby Hamlets We Serve"
    i = html.find(marker)
    if i < 0:
        raise SystemExit("east hampton nearby heading missing")
    p = html.find("</p>", html.find("East Hampton work often continues", i))
    if p < 0:
        raise SystemExit("east hampton nearby paragraph missing")
    html = html[: p + 4] + insert + html[p + 4 :]
    path.write_text(html)


def patch_montauk() -> None:
    path = PUBLIC / "areas" / "montauk-napeague-amagansett" / "index.html"
    html = path.read_text()
    if f"/areas/{NW_SLUG}/" in html:
        return
    needle = '<a href="/areas/east-hampton/" data-astro-cid-fb3qbcs3>Kitchen remodeling in East Hampton</a>'
    addition = (
        f'\n<li data-astro-cid-fb3qbcs3>\n<a href="/areas/{NW_SLUG}/" data-astro-cid-fb3qbcs3>Northwest Harbor and Wainscott kitchen and bath</a>\n</li>'
    )
    if needle not in html:
        raise SystemExit("montauk related east hampton link missing")
    html = html.replace(needle, needle + addition, 1)
    path.write_text(html)


def patch_guides_hub() -> None:
    path = PUBLIC / "guides" / "index.html"
    html = path.read_text()
    html = html.replace("All nine guides", "All ten guides")
    card = f'''<article class="card flex flex-col no-underline overflow-hidden p-6 bg-surface-raised border border-border rounded-xl reveal">
  <span class="section-label mb-3">Renovation guide</span>
  <h2 class="text-[1.25rem] font-bold text-text leading-snug mb-3 m-0">
    <a href="/guides/{GUIDE_SLUG}/" class="text-text no-underline hover:text-accent transition-colors duration-150">Moving Kitchen or Bathroom Plumbing in Manhattan</a>
  </h2>
  <p class="text-base text-text-secondary leading-[1.75] mb-5 flex-1">Wet-over-dry rules, risers, vents, co-op and condo alteration agreements, and when a plumber consultation helps before a layout change.</p>
  <a href="/guides/{GUIDE_SLUG}/" class="text-accent font-semibold no-underline hover:underline underline-offset-2">Read the guide →</a>
</article>
'''
    marker = '<a href="/guides/long-island-kitchen-bathroom-remodel-permits/" class="text-accent font-semibold no-underline hover:underline underline-offset-2">Read the guide →</a>\n</article>'
    if f"/guides/{GUIDE_SLUG}/" not in html:
        if marker not in html:
            raise SystemExit("guides hub last card missing")
        html = html.replace(marker, marker + "\n" + card, 1)

    def upd(match: re.Match[str]) -> str:
        data = json.loads(match.group(1))
        if data.get("@type") != "CollectionPage":
            return match.group(0)
        items = data.get("mainEntity", {}).get("itemListElement", [])
        urls = {item.get("url") for item in items}
        if GUIDE_URL not in urls:
            items.append(
                {
                    "@type": "ListItem",
                    "position": len(items) + 1,
                    "url": GUIDE_URL,
                    "name": "Moving Kitchen or Bathroom Plumbing in Manhattan",
                }
            )
        data["mainEntity"]["itemListElement"] = items
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"

    html = re.sub(r'<script type="application/ld\+json">(.*?)</script>', upd, html, flags=re.S)
    path.write_text(html)


def patch_related_pages() -> None:
    # Permits guide
    path = PUBLIC / "guides" / "nyc-bathroom-kitchen-remodel-permits" / "index.html"
    html = path.read_text()
    if GUIDE_SLUG not in html:
        needle = '<h2 data-astro-cid-fb3qbcs3>Related Trimoco pages</h2>'
        addition = (
            f'<p data-astro-cid-fb3qbcs3>If you are planning to move a kitchen or bathroom rather than remodel in place, see our guide to <a href="/guides/{GUIDE_SLUG}/" data-astro-cid-fb3qbcs3>moving kitchen or bathroom plumbing in a Manhattan apartment</a>.</p>\n'
        )
        if needle not in html:
            raise SystemExit("permits related heading missing")
        html = html.replace(needle, addition + needle, 1)
        path.write_text(html)

    # Kitchen renovation
    path = PUBLIC / "services" / "general-contractor" / "kitchen-renovation" / "index.html"
    html = path.read_text()
    if GUIDE_SLUG not in html:
        needle = "Moving lines usually adds board scrutiny, a DOB filing and longer cabinet lead times."
        addition = (
            needle
            + f' For wet-over-dry rules, risers and when a plumber consultation helps, see our guide to <a href="/guides/{GUIDE_SLUG}/">moving kitchen or bathroom plumbing in a Manhattan apartment</a>.'
        )
        if needle not in html:
            raise SystemExit("kitchen moving-lines sentence missing")
        html = html.replace(needle, addition, 1)
        path.write_text(html)

    # Bathroom renovation
    path = PUBLIC / "services" / "general-contractor" / "bathroom-renovation" / "index.html"
    html = path.read_text()
    if GUIDE_SLUG not in html:
        needle = 'href="/guides/nyc-bathroom-kitchen-remodel-permits/"'
        if needle not in html:
            # add a short related sentence near FAQ
            marker = "<!-- FAQ for this service -->"
            addition = (
                f'<section class="section-pad bg-bg-warm"><div class="container-site" style="max-width:48rem"><p class="text-[1.0625rem] text-text-secondary leading-[1.65] m-0">Planning to move the bathroom, not just remodel it in place? See our guide to <a href="/guides/{GUIDE_SLUG}/">moving kitchen or bathroom plumbing in a Manhattan apartment</a>.</p></div></section>\n'
            )
            if marker not in html:
                raise SystemExit("bathroom FAQ marker missing")
            html = html.replace(marker, addition + marker, 1)
        else:
            html = html.replace(
                needle,
                needle,
                1,
            )
            marker = "<!-- FAQ for this service -->"
            addition = (
                f'<section class="section-pad bg-bg-warm"><div class="container-site" style="max-width:48rem"><p class="text-[1.0625rem] text-text-secondary leading-[1.65] m-0">Planning to move the bathroom, not just remodel it in place? See our guide to <a href="/guides/{GUIDE_SLUG}/">moving kitchen or bathroom plumbing in a Manhattan apartment</a>.</p></div></section>\n'
            )
            html = html.replace(marker, addition + marker, 1)
        path.write_text(html)

    # Plumber hub
    path = PUBLIC / "services" / "plumber" / "index.html"
    html = path.read_text()
    if GUIDE_SLUG not in html or BK_SLUG not in html:
        marker = "<!-- FAQ for this service -->"
        if marker not in html:
            marker = 'id="faq"'
        addition = (
            f'<section class="section-pad bg-bg-warm"><div class="container-site" style="max-width:48rem"><p class="text-[1.0625rem] text-text-secondary leading-[1.65] m-0">For Brooklyn fixture work, see <a href="{BK_PATH}">sink and faucet installation in Brooklyn</a>. If you are moving a Manhattan kitchen or bath, see <a href="/guides/{GUIDE_SLUG}/">moving kitchen or bathroom plumbing in a Manhattan apartment</a>.</p></div></section>\n'
        )
        if 'id="faq"' in html and GUIDE_SLUG not in html:
            html = html.replace('<section class="section-pad" id="faq"', addition + '<section class="section-pad" id="faq"', 1)
        # hub card
        card_anchor = '<a href="/services/plumber/drain-repair-and-cleaning/" class="card group flex flex-col no-underline overflow-hidden">'
        card = f'''<a href="{BK_PATH}" class="card group flex flex-col no-underline overflow-hidden"> <div class="relative aspect-[16/9] overflow-hidden shrink-0"> <img src="/images/services/sink-and-faucet-installation.webp" alt="Stainless kitchen sink with a single-handle faucet under a tile backsplash" title="Stainless kitchen sink with a single-handle faucet under a tile backsplash" width="640" height="360" loading="lazy" decoding="async" class="h-full w-full object-cover transition-transform duration-500 group-hover:scale-[1.04]"> <div class="absolute inset-x-0 bottom-0 h-14 bg-[linear-gradient(to_top,oklch(from_var(--color-overlay)_l_c_h/0.10),transparent)]"></div> </div> <div class="p-7 flex flex-col gap-3 flex-1"> <h3 class="font-heading text-xl font-bold text-text leading-tight capitalize">Brooklyn Sink and Faucet Installation</h3> <p class="text-[0.9rem] text-text-secondary leading-[1.6]">Sink and faucet installation for Brooklyn brownstones, row houses, co-ops and condos.</p> <ul class="list-none m-0 p-0 flex flex-col gap-2 flex-1"> <li class="flex items-start gap-2 text-[0.8125rem] text-text-secondary leading-[1.4]"> <svg class="shrink-0 mt-[3px] text-accent" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"></polyline></svg> Kitchen and bath faucet replacement in Brooklyn homes </li><li class="flex items-start gap-2 text-[0.8125rem] text-text-secondary leading-[1.4]"> <svg class="shrink-0 mt-[3px] text-accent" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"></polyline></svg> Shutoff valves, supply lines and drain connections checked during the install </li><li class="flex items-start gap-2 text-[0.8125rem] text-text-secondary leading-[1.4]"> <svg class="shrink-0 mt-[3px] text-accent" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="20 6 9 17 4 12"></polyline></svg> Licensed Master Plumber on Staff for fixture and piping work </li> </ul> <span class="flex items-center gap-1.5 text-sm font-semibold mt-2 transition-[gap] duration-150 group-hover:gap-2.5 text-accent">
Learn More
<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="5" y1="12" x2="19" y2="12"></line><polyline points="12 5 19 12 12 19"></polyline></svg> </span> </div> </a>'''
        if card_anchor in html and BK_PATH not in html[html.find("Sink and Faucet Installation") : html.find("Sink and Faucet Installation") + 8000]:
            html = html.replace(card_anchor, card + card_anchor, 1)
        path.write_text(html)

    # General sink page
    path = PUBLIC / "services" / "plumber" / "sink-and-faucet-installation" / "index.html"
    html = path.read_text()
    if BK_SLUG not in html:
        needle = "Call Trimoco LLC to schedule your sink or faucet installation in NYC or Brooklyn.</p>"
        addition = needle[:-4] + f' For a Brooklyn-focused page, see <a href="{BK_PATH}">sink and faucet installation in Brooklyn</a>.</p>'
        if needle not in html:
            raise SystemExit("sink page CTA sentence missing")
        html = html.replace(needle, addition, 1)
        path.write_text(html)

    # Brooklyn area page
    path = PUBLIC / "areas" / "brooklyn-ny" / "index.html"
    html = path.read_text()
    if BK_SLUG not in html:
        marker = "<!-- FAQ"
        addition = (
            f'<section class="section-pad bg-bg-warm"><div class="container-site" style="max-width:48rem"><p class="text-[1.0625rem] text-text-secondary leading-[1.65] m-0">Need a sink or faucet installed in a Brooklyn brownstone, row house or apartment? See <a href="{BK_PATH}">sink and faucet installation in Brooklyn</a>.</p></div></section>\n'
        )
        if 'id="faq"' in html:
            html = html.replace('<section class="section-pad" id="faq"', addition + '<section class="section-pad" id="faq"', 1)
        elif marker in html:
            html = html.replace(marker, addition + marker, 1)
        else:
            raise SystemExit("brooklyn FAQ marker missing")
        path.write_text(html)


def patch_sitemap_and_llms() -> None:
    sm = (PUBLIC / "sitemap.xml").read_text()
    entries = [
        (QUOGUE_URL, "0.85"),
        (NW_URL, "0.85"),
        (GUIDE_URL, "0.7"),
        (BK_URL, "0.8"),
    ]
    for loc, pri in entries:
        if loc not in sm:
            sm = sm.replace(
                "</urlset>",
                f"<url><loc>{loc}</loc><lastmod>{TODAY}</lastmod><priority>{pri}</priority></url></urlset>",
            )
    for loc in [
        "https://www.trimoco.com/",
        "https://www.trimoco.com/guides/",
        "https://www.trimoco.com/areas/westhampton/",
        "https://www.trimoco.com/areas/east-hampton/",
        "https://www.trimoco.com/areas/hamptons/",
        "https://www.trimoco.com/areas/long-island-ny/",
        "https://www.trimoco.com/areas/brooklyn-ny/",
        "https://www.trimoco.com/areas/montauk-napeague-amagansett/",
        "https://www.trimoco.com/services/plumber/",
        "https://www.trimoco.com/services/plumber/sink-and-faucet-installation/",
        "https://www.trimoco.com/services/general-contractor/kitchen-renovation/",
        "https://www.trimoco.com/services/general-contractor/bathroom-renovation/",
        "https://www.trimoco.com/guides/nyc-bathroom-kitchen-remodel-permits/",
    ]:
        sm = re.sub(rf"(<loc>{re.escape(loc)}</loc><lastmod>)[^<]+", rf"\g<1>{TODAY}", sm)
    (PUBLIC / "sitemap.xml").write_text(sm)
    idx = (PUBLIC / "sitemap-index.xml").read_text()
    idx = re.sub(r"<lastmod>[^<]+</lastmod>", f"<lastmod>{TODAY}</lastmod>", idx)
    (PUBLIC / "sitemap-index.xml").write_text(idx)

    llms = (PUBLIC / "llms.txt").read_text()
    area_block = (
        f"- [Quogue, East Quogue and Hampton Bays]({QUOGUE_URL}): General contracting, kitchen remodeling and bathroom remodeling in Quogue, Quiogue, East Quogue, Hampton Bays, Remsenburg-Speonk and West Tiana.\n"
        f"- [Northwest Harbor and Wainscott]({NW_URL}): Kitchen and bathroom remodeling in Northwest Harbor and Wainscott, hamlets in the Town of East Hampton.\n"
    )
    if QUOGUE_SLUG not in llms:
        llms = llms.replace(
            "- [Huntington and East Northport](https://www.trimoco.com/areas/huntington-east-northport/): Kitchen and bathroom remodeling for Huntington, East Northport, Northport, Centerport, Greenlawn, Cold Spring Harbor and Dix Hills.\n",
            "- [Huntington and East Northport](https://www.trimoco.com/areas/huntington-east-northport/): Kitchen and bathroom remodeling for Huntington, East Northport, Northport, Centerport, Greenlawn, Cold Spring Harbor and Dix Hills.\n"
            + area_block,
        )
    service_line = (
        f"- [Brooklyn sink and faucet installation]({BK_URL}): Sink and faucet installation for Brooklyn brownstones, row houses, co-ops and condos.\n"
    )
    if BK_SLUG not in llms:
        llms = llms.replace(
            "- [Sink and faucet installation](https://www.trimoco.com/services/plumber/sink-and-faucet-installation/): Sink and faucet installation for Manhattan homes and apartments.\n",
            "- [Sink and faucet installation](https://www.trimoco.com/services/plumber/sink-and-faucet-installation/): Sink and faucet installation for Manhattan homes and apartments.\n"
            + service_line,
        )
    guide_line = (
        f"- [Moving kitchen or bathroom plumbing in a Manhattan apartment]({GUIDE_URL}): Wet-over-dry rules, co-op and condo alteration agreements, risers, venting, DOB permits, and when a licensed plumber consultation helps.\n"
    )
    if GUIDE_SLUG not in llms:
        llms = llms.replace(
            "- [NYC kitchen and bath permits](https://www.trimoco.com/guides/nyc-bathroom-kitchen-remodel-permits/): NYC bathroom remodel permit cost, when DOB permits are required for kitchen and bath remodels, what counts as cosmetic, and how board approval is separate.\n",
            "- [NYC kitchen and bath permits](https://www.trimoco.com/guides/nyc-bathroom-kitchen-remodel-permits/): NYC bathroom remodel permit cost, when DOB permits are required for kitchen and bath remodels, what counts as cosmetic, and how board approval is separate.\n"
            + guide_line,
        )
    (PUBLIC / "llms.txt").write_text(llms)


def patch_all_html() -> None:
    for path in PUBLIC.rglob("*.html"):
        original = path.read_text()
        updated = sitewide_nav(original)
        if updated != original:
            path.write_text(updated)


def assert_titles() -> None:
    pages = [
        (PUBLIC / "areas" / QUOGUE_SLUG / "index.html", "Quogue, Quiogue &amp; Hampton Bays Remodeling | Trimoco"),
        (PUBLIC / "areas" / NW_SLUG / "index.html", "Northwest Harbor and Wainscott Kitchen &amp; Bath | Trimoco"),
        (PUBLIC / "guides" / GUIDE_SLUG / "index.html", "Can You Move Plumbing in a Manhattan Apartment? | Trimoco"),
        (PUBLIC / "services" / "plumber" / BK_SLUG / "index.html", "Brooklyn Sink &amp; Faucet Installation | Trimoco"),
    ]
    for path, title in pages:
        html = path.read_text()
        if f"<title>{title}</title>" not in html:
            raise SystemExit(f"title mismatch in {path}")
        plain = html_lib.unescape(title)
        if len(plain) > 60:
            raise SystemExit(f"title too long: {plain} ({len(plain)})")
        if "787-1045" in html:
            raise SystemExit("unexpected phone")
        if "master electrician" in html.lower():
            raise SystemExit("master electrician claim")
        if "24/7" in html:
            raise SystemExit("24/7 claim")


def main() -> None:
    write_guide_style_page(
        template=AREA_TEMPLATE,
        dest=PUBLIC / "areas" / QUOGUE_SLUG / "index.html",
        title="Quogue, Quiogue &amp; Hampton Bays Remodeling | Trimoco",
        desc="General contractor for Quogue, Quiogue, East Quogue and Hampton Bays kitchens and baths, plus Remsenburg-Speonk and West Tiana. Free estimate.",
        url=QUOGUE_URL,
        og_src=PUBLIC / "images" / "og" / "og-areas-westhampton.jpg",
        og_name=f"og-areas-{QUOGUE_SLUG}.jpg",
        crumb_parent_href="/areas/westhampton/",
        crumb_parent="Westhampton",
        crumb_here="Quogue, Quiogue &amp; Hampton Bays",
        label="Service area",
        h1="General Contractor in Quogue, Quiogue, East Quogue &amp; Hampton Bays",
        published="Published December 30, 2026 · Kitchen and bathroom remodeling west of Southampton",
        headline="General Contractor in Quogue, Quiogue, East Quogue and Hampton Bays",
        faqs=QUOGUE_FAQ,
        body=quogue_body(),
        parent_name="Westhampton",
        parent_url="https://www.trimoco.com/areas/westhampton/",
        crumb_name="Quogue, Quiogue, East Quogue and Hampton Bays",
        area_add=[
            {"@type": "Place", "name": "Quogue, NY"},
            {"@type": "Place", "name": "Quiogue, NY"},
            {"@type": "Place", "name": "East Quogue, NY"},
            {"@type": "Place", "name": "Hampton Bays, NY"},
            {"@type": "Place", "name": "Remsenburg-Speonk, NY"},
            {"@type": "Place", "name": "West Tiana, NY"},
        ],
        service_type="General contracting, kitchen remodeling and bathroom remodeling",
        og_type="website",
    )
    write_guide_style_page(
        template=AREA_TEMPLATE,
        dest=PUBLIC / "areas" / NW_SLUG / "index.html",
        title="Northwest Harbor and Wainscott Kitchen &amp; Bath | Trimoco",
        desc="Kitchen and bathroom remodeling in Northwest Harbor and Wainscott, East Hampton Town hamlets. Cabinets, tile, plumbing and permits. Free estimate.",
        url=NW_URL,
        og_src=PUBLIC / "images" / "og" / "og-areas-east-hampton.jpg",
        og_name=f"og-areas-{NW_SLUG}.jpg",
        crumb_parent_href="/areas/east-hampton/",
        crumb_parent="East Hampton",
        crumb_here="Northwest Harbor &amp; Wainscott",
        label="Service area",
        h1="Kitchen and Bath Remodeling in Northwest Harbor &amp; Wainscott",
        published="Published December 30, 2026 · East Hampton Town kitchen and bath renovations",
        headline="Kitchen and Bath Remodeling in Northwest Harbor and Wainscott",
        faqs=NW_FAQ,
        body=nw_body(),
        parent_name="East Hampton",
        parent_url="https://www.trimoco.com/areas/east-hampton/",
        crumb_name="Northwest Harbor and Wainscott",
        area_add=[
            {"@type": "Place", "name": "Northwest Harbor, NY"},
            {"@type": "Place", "name": "Wainscott, NY"},
        ],
        service_type="Kitchen and bathroom remodeling",
        og_type="website",
    )
    write_guide_style_page(
        template=GUIDE_TEMPLATE,
        dest=PUBLIC / "guides" / GUIDE_SLUG / "index.html",
        title="Can You Move Plumbing in a Manhattan Apartment? | Trimoco",
        desc="Can you move kitchen or bathroom plumbing in a Manhattan co-op or condo? Wet-over-dry rules, risers, vents, board agreements and DOB permits.",
        url=GUIDE_URL,
        og_src=PUBLIC / "images" / "og" / "og-guides-nyc-bathroom-kitchen-remodel-permits.jpg",
        og_name=f"og-guides-{GUIDE_SLUG}.jpg",
        crumb_parent_href="/guides/",
        crumb_parent="Guides",
        crumb_here="Manhattan apartment plumbing",
        label="Renovation guide",
        h1="Can You Move Kitchen or Bathroom Plumbing in a Manhattan Apartment?",
        published="Published December 30, 2026 · Co-op and condo layout changes, not legal advice",
        headline="Can You Move Kitchen or Bathroom Plumbing in a Manhattan Apartment?",
        faqs=GUIDE_FAQ,
        body=guide_body(),
        parent_name="Guides",
        parent_url="https://www.trimoco.com/guides/",
        crumb_name="Moving kitchen or bathroom plumbing in a Manhattan apartment",
        og_type="article",
    )
    bk_out = PUBLIC / "services" / "plumber" / BK_SLUG / "index.html"
    bk_out.parent.mkdir(parents=True, exist_ok=True)
    bk_out.write_text(build_brooklyn_page())
    print("wrote", bk_out.relative_to(ROOT))

    patch_westhampton()
    patch_east_hampton()
    patch_montauk()
    patch_hamptons()
    patch_long_island()
    homepage_cards()
    patch_guides_hub()
    patch_related_pages()
    patch_all_html()
    patch_sitemap_and_llms()
    assert_titles()
    print("done")


if __name__ == "__main__":
    main()
