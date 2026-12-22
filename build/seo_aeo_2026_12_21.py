#!/usr/bin/env python3
"""Apply Dec 21, 2026 SEO & AEO ranking updates to the static site in public/."""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
TEMPLATE = PUBLIC / "areas" / "north-fork" / "index.html"
TODAY = "2026-12-21"

NEW_AREAS = [
    {
        "slug": "montauk-napeague-amagansett",
        "nav": "Montauk &amp; Napeague",
        "footer": "Montauk, Napeague &amp; Amagansett",
        "pill": "Montauk &amp; Napeague",
        "panel": "Montauk, Napeague &amp; Amagansett",
    },
    {
        "slug": "south-shore-nassau",
        "nav": "South Shore Nassau",
        "footer": "South Shore Nassau",
        "pill": "South Shore Nassau",
        "panel": "South Shore Nassau",
    },
    {
        "slug": "huntington-east-northport",
        "nav": "Huntington &amp; East Northport",
        "footer": "Huntington &amp; East Northport",
        "pill": "Huntington &amp; East Northport",
        "panel": "Huntington &amp; East Northport",
    },
]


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
</svg> <span aria-current="page" class="text-text-secondary" data-astro-cid-fb3qbcs3>{crumb_here}</span> </nav> <span class="section-label" data-astro-cid-fb3qbcs3>Service area</span> <h1 class="text-[clamp(2rem,_5vw,_3rem)] font-bold text-text mb-4 leading-[1.1]" data-astro-cid-fb3qbcs3>{h1}</h1> <p class="text-sm text-text-muted" data-astro-cid-fb3qbcs3>{published_note}</p> </div> </section> <section class="section-pad" aria-label="Guide content" data-astro-cid-fb3qbcs3> <div class="container-site max-w-[760px]" data-astro-cid-fb3qbcs3> <div class="prose-legal guide" data-astro-cid-fb3qbcs3>
{body}
</div> </div> </section> '''


def replace_meta(html: str, *, title: str, desc: str, url: str, og_image: str) -> str:
    html = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", html, count=1)
    html = re.sub(
        r'<meta name="description" content=".*?">',
        f'<meta name="description" content="{desc}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<link rel="canonical" href=".*?">',
        f'<link rel="canonical" href="{url}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta property="og:title" content=".*?">',
        f'<meta property="og:title" content="{title}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta property="og:description" content=".*?">',
        f'<meta property="og:description" content="{desc}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta property="og:url" content=".*?">',
        f'<meta property="og:url" content="{url}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta property="og:image" content=".*?">',
        f'<meta property="og:image" content="{og_image}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta name="twitter:title" content=".*?">',
        f'<meta name="twitter:title" content="{title}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta name="twitter:description" content=".*?">',
        f'<meta name="twitter:description" content="{desc}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta name="twitter:image" content=".*?">',
        f'<meta name="twitter:image" content="{og_image}">',
        html,
        count=1,
    )
    return html


def replace_jsonld(html: str, replacements: dict[str, dict]) -> str:
    def repl(match: re.Match[str]) -> str:
        raw = match.group(1)
        data = json.loads(raw)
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

    return re.sub(
        r'<script type="application/ld\+json">(.*?)</script>',
        repl,
        html,
        flags=re.S,
    )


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
    }


def faq_ld(items: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)},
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


MONTAUK_FAQ = [
    (
        "Do you handle bathroom remodeling in Napeague?",
        "Yes. Trimoco is a bathroom remodeler for Napeague houses between Amagansett and Montauk, including guest baths, primary baths and full bathroom remodeling in Napeague second homes. Napeague is in the Town of East Hampton, so permits, when required, go through the town building department.",
    ),
    (
        "Can you remodel a bathroom in Montauk while we are in the city?",
        "Yes. Many Montauk and Napeague projects are second homes. We confirm selections before demolition, plan access, and send photo updates while the work is underway. Off-season scheduling, from after Labor Day toward Memorial Day, is the usual window.",
    ),
    (
        "What materials hold up in salt air near the ocean?",
        "Coastal houses take salt air, humidity and winter vacancy. We specify moisture-resistant substrates, well-detailed waterproofing, and finishes that can be cleaned after a sandy weekend. Exact products are chosen with you after we walk the house.",
    ),
    (
        "Do you also remodel kitchens and whole houses in Amagansett?",
        "Yes. Besides bathroom remodeling in Amagansett, we take on kitchen renovations and whole-home renovations in Amagansett, Napeague and Montauk, plus nearby East Hampton. See our East Hampton and Hamptons pages for town-wide context.",
    ),
    (
        "Who issues building permits for Napeague, Montauk and Amagansett?",
        "Napeague, Montauk and Amagansett are hamlets in the Town of East Hampton, not separate villages. Kitchen and bath permits, when the scope requires them, are filed with the Town of East Hampton building department. We confirm the address before work is scheduled.",
    ),
]

SOUTH_FAQ = [
    (
        "Do you do kitchen remodeling in Lynbrook?",
        "Yes. Trimoco handles kitchen remodeling in Lynbrook, including cabinet, counter, tile, plumbing and electrical work, with a written estimate after we walk the house. Lynbrook is a short drive from our Farmingdale, NY 11735 base.",
    ),
    (
        "Are you a general contractor for Lynbrook and nearby South Shore towns?",
        "Yes. We work as a general contractor in Lynbrook, Rockville Centre, Oceanside, Valley Stream, East Rockaway, Baldwin, Hewlett and the Five Towns, covering kitchens, bathrooms and whole-home renovations.",
    ),
    (
        "How much does a Nassau County whole home renovation cost?",
        "Nassau County whole home renovation cost depends on how many rooms are opened, whether plumbing or electrical systems move, and the finish level. A kitchen-and-bath project is a different budget from opening walls through a whole house. Trimoco prices South Shore Nassau work after a site visit, in a written estimate. Manhattan apartment ranges on our cost guides do not apply to these houses.",
    ),
    (
        "Who issues permits in Lynbrook and Rockville Centre?",
        "The Village of Lynbrook and the Village of Rockville Centre each have their own building department. Nearby addresses may fall under another village or the Town of Hempstead. We confirm which office covers your house before work starts. See our Long Island kitchen and bath permits guide for town and village examples.",
    ),
    (
        "Do you remodel bathrooms as well as kitchens on the South Shore?",
        "Yes. Bathroom renovation, tile, flooring, trim and interior painting are part of the same general-contractor scope as kitchen remodeling. Licensed Master Plumber on Staff and Licensed Electrician on Staff cover the trade work those rooms need.",
    ),
]

HUNT_FAQ = [
    (
        "Do you do East Northport kitchen remodeling?",
        "Yes. Trimoco remodels kitchens in East Northport, including layout, cabinetry, counters, lighting and appliance connections, with a written estimate after a walkthrough.",
    ),
    (
        "Can you handle a bathroom renovation in East Northport?",
        "Yes. Bathroom renovation in East Northport covers demolition, waterproofing, tile, fixtures, plumbing and electrical. Licensed Master Plumber on Staff and Licensed Electrician on Staff are part of the crew.",
    ),
    (
        "Are you a Huntington NY kitchen and bath contractor?",
        "Yes. We work as a Huntington NY kitchen and bath contractor for houses in Huntington, Huntington Station, East Northport, Northport, Centerport, Greenlawn, Cold Spring Harbor and Dix Hills.",
    ),
    (
        "How long does a kitchen or bathroom remodel take in Huntington?",
        "Timing depends on scope, cabinet and stone lead times, and whether a town or village permit is required. We set the schedule after the walkthrough instead of promising a number up front. Selections are confirmed before demolition so the job does not stall.",
    ),
    (
        "Who issues permits in East Northport and Huntington?",
        "East Northport is in the Town of Huntington. Huntington village addresses and Northport village addresses can fall under village building departments. We confirm the office for your street before work is scheduled. See our Long Island permits guide for more.",
    ),
]


def montauk_body() -> str:
    faqs = MONTAUK_FAQ
    related = related_html(
        [
            ("/areas/east-hampton/", "Kitchen remodeling in East Hampton"),
            ("/areas/hamptons/", "General contractor in the Hamptons"),
            ("/services/general-contractor/bathroom-renovation/", "Bathroom renovation"),
            ("/services/general-contractor/kitchen-renovation/", "Kitchen renovation"),
            ("/services/general-contractor/full-gut-renovation/", "Full gut renovation"),
            ("/guides/long-island-kitchen-bathroom-remodel-permits/", "Long Island kitchen and bath permits"),
            ("/contact/", "Get a Free Estimate"),
        ]
    )
    return f'''
<h2 data-astro-cid-fb3qbcs3>Bathroom and kitchen remodeling on the East End</h2>
<p class="lead" data-astro-cid-fb3qbcs3>Trimoco Construction remodels bathrooms and kitchens for East End coastal homeowners and second-home owners in Montauk, Napeague and Amagansett. If you are searching for bathroom remodeling in Napeague, a bathroom remodeler in Napeague, bathroom remodeling in Montauk, a general contractor in Napeague, or a bathroom remodeler in Amagansett, this page is the local starting point.</p>
<p data-astro-cid-fb3qbcs3>These hamlets sit in the Town of East Hampton, between the ocean and the bays, with houses that work hard in summer and sit quiet in winter. We handle the whole job: layout, demolition, waterproofing, tile, cabinetry, stone, plumbing, electrical and the permit questions that come with them. For town-wide East Hampton coverage, see our <a href="/areas/east-hampton/" data-astro-cid-fb3qbcs3>East Hampton kitchen and bath page</a>. For the wider East End, see <a href="/areas/hamptons/" data-astro-cid-fb3qbcs3>the Hamptons</a>.</p>
<h2 data-astro-cid-fb3qbcs3>Bathroom remodeling in Napeague, Montauk and Amagansett</h2>
<p data-astro-cid-fb3qbcs3>A Napeague bathroom often has to survive sandy weekends, humid August weeks and a closed-up winter. Bathroom remodeling in Napeague, bathroom remodeling in Montauk and bathroom work in Amagansett follow the same sequence: protect the house, open the room, fix what the walls reveal, waterproof, then tile and set fixtures. Licensed Master Plumber on Staff and Licensed Electrician on Staff cover the plumbing, lighting, fans and heated floors those rooms need.</p>
<ul data-astro-cid-fb3qbcs3>
<li data-astro-cid-fb3qbcs3>Guest baths that take heavy summer use</li>
<li data-astro-cid-fb3qbcs3>Primary baths rebuilt from the studs, including walk-in showers</li>
<li data-astro-cid-fb3qbcs3>Tile, waterproofing and fixture replacement</li>
<li data-astro-cid-fb3qbcs3>Plumbing and electrical rough-in when walls are already open</li>
</ul>
<p data-astro-cid-fb3qbcs3>More on the trade sequence is on our <a href="/services/general-contractor/bathroom-renovation/" data-astro-cid-fb3qbcs3>bathroom renovation service</a> page.</p>
<h2 data-astro-cid-fb3qbcs3>Kitchens and whole-home renovations</h2>
<p data-astro-cid-fb3qbcs3>Kitchen work here is planned around a full house of guests: durable surfaces, storage, and lighting where you actually cook. A general contractor in Napeague also has to coordinate deliveries down a longer East End drive and keep one schedule across trades. Whole-home renovations — kitchens, baths, flooring, trim and paint together — are scoped after a walkthrough, with a written estimate.</p>
<p data-astro-cid-fb3qbcs3>See our <a href="/services/general-contractor/kitchen-renovation/" data-astro-cid-fb3qbcs3>kitchen renovation</a> and <a href="/services/general-contractor/full-gut-renovation/" data-astro-cid-fb3qbcs3>full gut renovation</a> pages for how a larger project runs.</p>
<h2 data-astro-cid-fb3qbcs3>Coastal and salt-air durable materials</h2>
<p data-astro-cid-fb3qbcs3>Salt air, wind-driven rain and seasonal vacancy punish cheap finishes. We specify moisture-resistant substrates, careful waterproofing at showers and tubs, and surfaces that can be wiped down after a beach day. Hardware, lighting and exterior-adjacent trim near entries also take more weather than a city apartment. Exact products are chosen with you after we see the house, the exposure and how you use it.</p>
<h2 data-astro-cid-fb3qbcs3>Off-season scheduling for second homes</h2>
<p data-astro-cid-fb3qbcs3>Most owners want the house ready for Memorial Day. That means scoping in the fall, ordering cabinets, stone and tile early, and doing noisy work after Labor Day. We confirm selections before demolition, settle keys, alarm codes and parking before day one, and send photo updates if you are in the city during the week.</p>
<p data-astro-cid-fb3qbcs3>How long a project takes depends on scope, materials and whether a town permit is needed, so we set the schedule with you after the walkthrough.</p>
<h2 data-astro-cid-fb3qbcs3>Town of East Hampton permits</h2>
<p data-astro-cid-fb3qbcs3>Napeague, Montauk and Amagansett are not separate villages. Kitchen and bathroom permits, when the scope requires them, go through the Town of East Hampton building department. We confirm the address, the scope and whether coastal or flood rules apply before work is scheduled. For town and village examples across Long Island, see our <a href="/guides/long-island-kitchen-bathroom-remodel-permits/" data-astro-cid-fb3qbcs3>Long Island kitchen and bath permits guide</a>.</p>
<h2 data-astro-cid-fb3qbcs3>Why Trimoco</h2>
<ul data-astro-cid-fb3qbcs3>
<li data-astro-cid-fb3qbcs3>Kitchen, bathroom and whole-home renovations for coastal houses and second homes</li>
<li data-astro-cid-fb3qbcs3>Licensed Electrician on Staff and Licensed Master Plumber on Staff</li>
<li data-astro-cid-fb3qbcs3>1-year warranty</li>
<li data-astro-cid-fb3qbcs3>We respond within 1 hour, Monday to Saturday, 8 AM to 6 PM.</li>
</ul>
<p data-astro-cid-fb3qbcs3>Trimoco covers neighborhoods across Nassau County and Suffolk County, as well as Manhattan and the rest of New York City, the Hamptons and the North Fork. The company is based in Farmingdale, NY 11735.</p>
{faq_html(faqs)}
<h2 data-astro-cid-fb3qbcs3>Get an estimate</h2>
<p data-astro-cid-fb3qbcs3>Tell us about your bathroom, kitchen or whole-home project in Montauk, Napeague or Amagansett. We respond within 1 hour, Monday to Saturday, 8 AM to 6 PM. <a href="/contact/" data-astro-cid-fb3qbcs3>Contact Trimoco</a> or call (516) 756-9139.</p>
<p data-astro-cid-fb3qbcs3>Trimoco Construction, NYC DCWP HIC #2114773-DCA.</p>
{related}
<p data-astro-cid-fb3qbcs3>When you are ready to talk through the project, <a href="/contact/" data-astro-cid-fb3qbcs3>Get a Free Estimate</a> or call <a href="tel:+15167569139" data-astro-cid-fb3qbcs3>(516) 756-9139</a>.</p>
<p class="src" data-astro-cid-fb3qbcs3>Trimoco Construction, NYC DCWP HIC #2114773-DCA. Farmingdale, NY 11735.</p>
'''


def south_body() -> str:
    related = related_html(
        [
            ("/areas/long-island-ny/", "General contractor on Long Island"),
            ("/areas/huntington-east-northport/", "Huntington and East Northport"),
            ("/services/general-contractor/kitchen-renovation/", "Kitchen renovation"),
            ("/services/general-contractor/bathroom-renovation/", "Bathroom renovation"),
            ("/services/general-contractor/full-gut-renovation/", "Full gut renovation"),
            ("/guides/long-island-kitchen-bathroom-remodel-permits/", "Long Island kitchen and bath permits"),
            ("/contact/", "Get a Free Estimate"),
        ]
    )
    return f'''
<h2 data-astro-cid-fb3qbcs3>Kitchen remodeling and general contracting on the South Shore</h2>
<p class="lead" data-astro-cid-fb3qbcs3>Trimoco Construction is a Farmingdale-based general contractor for South Shore Nassau County homes. If you are looking for kitchen remodeling in Lynbrook, a general contractor in Lynbrook, or a realistic sense of Nassau County whole home renovation cost, this page covers Lynbrook, Rockville Centre, Oceanside, Valley Stream, East Rockaway, Baldwin, Hewlett and the Five Towns.</p>
<p data-astro-cid-fb3qbcs3>These villages and hamlets sit close to our Farmingdale, NY 11735 base. We remodel kitchens and bathrooms, open walls for whole-home renovations, and finish with flooring, tile, trim and paint. See our <a href="/areas/long-island-ny/" data-astro-cid-fb3qbcs3>Long Island</a> page for county-wide coverage, and our <a href="/areas/huntington-east-northport/" data-astro-cid-fb3qbcs3>Huntington and East Northport</a> page for North Shore Suffolk work.</p>
<h2 data-astro-cid-fb3qbcs3>Kitchen remodeling in Lynbrook and nearby villages</h2>
<p data-astro-cid-fb3qbcs3>Kitchen remodeling in Lynbrook usually means working in a lived-in house: keep a temporary setup if we can, protect floors and stairs, and sequence plumbing and electrical so the room comes back in order. The same kitchen scope applies in Rockville Centre, Oceanside, Valley Stream, East Rockaway, Baldwin, Hewlett and the Five Towns.</p>
<ul data-astro-cid-fb3qbcs3>
<li data-astro-cid-fb3qbcs3>Layout changes, including moving a sink, range or island when the house allows it</li>
<li data-astro-cid-fb3qbcs3>Custom and semi-custom cabinetry, counters, backsplash and lighting</li>
<li data-astro-cid-fb3qbcs3>Plumbing and electrical rough-in, with Licensed Master Plumber on Staff and Licensed Electrician on Staff</li>
</ul>
<p data-astro-cid-fb3qbcs3>See our <a href="/services/general-contractor/kitchen-renovation/" data-astro-cid-fb3qbcs3>kitchen renovation service</a> for how a project runs from design to walkthrough.</p>
<h2 data-astro-cid-fb3qbcs3>Bathroom remodeling</h2>
<p data-astro-cid-fb3qbcs3>South Shore bathrooms range from a hall bath refresh to a primary bath taken down to the studs. We handle demolition, waterproofing, tile, fixtures and the plumbing and electrical behind them. Older houses can hide framing or drain issues once walls are open; we look for those risks at the walkthrough and agree on any change before the work continues. More on our <a href="/services/general-contractor/bathroom-renovation/" data-astro-cid-fb3qbcs3>bathroom renovation service</a>.</p>
<h2 data-astro-cid-fb3qbcs3>Nassau County whole home renovation cost and scope</h2>
<p data-astro-cid-fb3qbcs3>Nassau County whole home renovation cost is driven by scope, not by a single county price list. A kitchen-and-bath renovation is a different job from opening walls through bedrooms, living areas and systems. Finish level, structural repairs, electrical capacity and whether plumbing stacks move all change the number.</p>
<p data-astro-cid-fb3qbcs3>Trimoco does not publish a one-size Nassau County whole-home price. Manhattan apartment ranges on our cost guides do not apply to these houses. After we walk the property we put the scope and price in a written estimate. For a larger gut, see our <a href="/services/general-contractor/full-gut-renovation/" data-astro-cid-fb3qbcs3>full gut renovation</a> page.</p>
<h2 data-astro-cid-fb3qbcs3>Villages, towns and permits</h2>
<p data-astro-cid-fb3qbcs3>The Village of Lynbrook and the Village of Rockville Centre each run their own building departments. Other South Shore addresses may fall under a neighboring village or the Town of Hempstead. A general contractor in Lynbrook has to confirm the office before filing. We check what your project needs before work starts. For town and village examples, see our <a href="/guides/long-island-kitchen-bathroom-remodel-permits/" data-astro-cid-fb3qbcs3>Long Island kitchen and bath permits guide</a>.</p>
<h2 data-astro-cid-fb3qbcs3>Why Trimoco</h2>
<ul data-astro-cid-fb3qbcs3>
<li data-astro-cid-fb3qbcs3>Kitchen, bathroom and whole-home renovations for South Shore Nassau houses</li>
<li data-astro-cid-fb3qbcs3>Licensed Electrician on Staff and Licensed Master Plumber on Staff</li>
<li data-astro-cid-fb3qbcs3>1-year warranty</li>
<li data-astro-cid-fb3qbcs3>We respond within 1 hour, Monday to Saturday, 8 AM to 6 PM.</li>
</ul>
<p data-astro-cid-fb3qbcs3>Trimoco serves neighborhoods across Nassau County and Suffolk County, as well as Manhattan and the rest of New York City, the Hamptons and the North Fork.</p>
{faq_html(SOUTH_FAQ)}
<h2 data-astro-cid-fb3qbcs3>Get an estimate</h2>
<p data-astro-cid-fb3qbcs3>Tell us about your kitchen, bathroom or whole-home project in Lynbrook, Rockville Centre or a nearby South Shore town. We respond within 1 hour, Monday to Saturday, 8 AM to 6 PM. <a href="/contact/" data-astro-cid-fb3qbcs3>Contact Trimoco</a> or call (516) 756-9139.</p>
<p data-astro-cid-fb3qbcs3>Trimoco Construction, NYC DCWP HIC #2114773-DCA.</p>
{related}
<p data-astro-cid-fb3qbcs3>When you are ready to talk through the project, <a href="/contact/" data-astro-cid-fb3qbcs3>Get a Free Estimate</a> or call <a href="tel:+15167569139" data-astro-cid-fb3qbcs3>(516) 756-9139</a>.</p>
<p class="src" data-astro-cid-fb3qbcs3>Trimoco Construction, NYC DCWP HIC #2114773-DCA. Farmingdale, NY 11735.</p>
'''


def hunt_body() -> str:
    related = related_html(
        [
            ("/areas/long-island-ny/", "General contractor on Long Island"),
            ("/areas/south-shore-nassau/", "South Shore Nassau County"),
            ("/services/general-contractor/kitchen-renovation/", "Kitchen renovation"),
            ("/services/general-contractor/bathroom-renovation/", "Bathroom renovation"),
            ("/services/general-contractor/residential-remodeling/", "Residential remodeling"),
            ("/guides/long-island-kitchen-bathroom-remodel-permits/", "Long Island kitchen and bath permits"),
            ("/contact/", "Get a Free Estimate"),
        ]
    )
    return f'''
<h2 data-astro-cid-fb3qbcs3>Kitchen and bathroom remodeling on the North Shore</h2>
<p class="lead" data-astro-cid-fb3qbcs3>Trimoco Construction remodels kitchens and bathrooms for houses in Huntington, Huntington Station, East Northport, Northport, Centerport, Greenlawn, Cold Spring Harbor and Dix Hills. If you are searching for East Northport kitchen remodeling, a bathroom renovation in East Northport, or a Huntington NY kitchen and bath contractor, this page is the local starting point.</p>
<p data-astro-cid-fb3qbcs3>These North Shore Suffolk communities sit across the county line from our Farmingdale, NY 11735 base. We handle interior renovations as well as kitchens and baths: layout, cabinetry, tile, plumbing, electrical, flooring, trim and paint. See our <a href="/areas/long-island-ny/" data-astro-cid-fb3qbcs3>Long Island</a> page for county-wide coverage and our <a href="/areas/south-shore-nassau/" data-astro-cid-fb3qbcs3>South Shore Nassau</a> page for Lynbrook and nearby villages.</p>
<h2 data-astro-cid-fb3qbcs3>East Northport kitchen remodeling</h2>
<p data-astro-cid-fb3qbcs3>East Northport kitchen remodeling usually happens in a lived-in colonial, split or expanded ranch. We plan storage, lighting and appliance locations around how you cook, then run demolition, rough-in, cabinets, counters and finishes on one schedule. The same kitchen scope applies in Huntington, Huntington Station, Northport, Centerport, Greenlawn, Cold Spring Harbor and Dix Hills.</p>
<p data-astro-cid-fb3qbcs3>See our <a href="/services/general-contractor/kitchen-renovation/" data-astro-cid-fb3qbcs3>kitchen renovation service</a> for the full sequence.</p>
<h2 data-astro-cid-fb3qbcs3>Bathroom renovation in East Northport</h2>
<p data-astro-cid-fb3qbcs3>A bathroom renovation in East Northport covers demolition, waterproofing, tile, fixtures, plumbing and electrical. Licensed Master Plumber on Staff and Licensed Electrician on Staff handle the trade work. Older houses can reveal framing or drain issues once walls are open; we flag those risks at the walkthrough and agree on any change before work continues. More on our <a href="/services/general-contractor/bathroom-renovation/" data-astro-cid-fb3qbcs3>bathroom renovation service</a>.</p>
<h2 data-astro-cid-fb3qbcs3>Huntington NY kitchen and bath contractor</h2>
<p data-astro-cid-fb3qbcs3>As a Huntington NY kitchen and bath contractor, Trimoco also takes on interior renovations that sit next to those rooms: flooring, trim, drywall, painting and, when the house needs it, a larger remodel. One contractor runs the trades so you are not coordinating separate crews. See <a href="/services/general-contractor/residential-remodeling/" data-astro-cid-fb3qbcs3>residential remodeling</a> for the wider interior scope.</p>
<h2 data-astro-cid-fb3qbcs3>Planning and timelines</h2>
<p data-astro-cid-fb3qbcs3>A kitchen or bath timeline depends on cabinet and stone lead times, whether walls or plumbing move, and whether a town or village permit is required. We confirm selections before demolition, set a written schedule after the walkthrough, and keep you updated while the work is underway. We do not promise a fixed number of weeks before we have seen the house.</p>
<h2 data-astro-cid-fb3qbcs3>Town and village permits</h2>
<p data-astro-cid-fb3qbcs3>East Northport is in the Town of Huntington. Some Huntington and Northport addresses fall inside village lines with their own building departments. We confirm which office covers your street before work is scheduled. For more town and village examples, see our <a href="/guides/long-island-kitchen-bathroom-remodel-permits/" data-astro-cid-fb3qbcs3>Long Island kitchen and bath permits guide</a>.</p>
<h2 data-astro-cid-fb3qbcs3>Why Trimoco</h2>
<ul data-astro-cid-fb3qbcs3>
<li data-astro-cid-fb3qbcs3>Kitchen, bathroom and interior renovations for North Shore Suffolk houses</li>
<li data-astro-cid-fb3qbcs3>Licensed Electrician on Staff and Licensed Master Plumber on Staff</li>
<li data-astro-cid-fb3qbcs3>1-year warranty</li>
<li data-astro-cid-fb3qbcs3>We respond within 1 hour, Monday to Saturday, 8 AM to 6 PM.</li>
</ul>
<p data-astro-cid-fb3qbcs3>Trimoco serves neighborhoods across Nassau County and Suffolk County, as well as Manhattan and the rest of New York City, the Hamptons and the North Fork.</p>
{faq_html(HUNT_FAQ)}
<h2 data-astro-cid-fb3qbcs3>Get an estimate</h2>
<p data-astro-cid-fb3qbcs3>Tell us about your kitchen, bathroom or interior project in Huntington, East Northport or a nearby North Shore town. We respond within 1 hour, Monday to Saturday, 8 AM to 6 PM. <a href="/contact/" data-astro-cid-fb3qbcs3>Contact Trimoco</a> or call (516) 756-9139.</p>
<p data-astro-cid-fb3qbcs3>Trimoco Construction, NYC DCWP HIC #2114773-DCA.</p>
{related}
<p data-astro-cid-fb3qbcs3>When you are ready to talk through the project, <a href="/contact/" data-astro-cid-fb3qbcs3>Get a Free Estimate</a> or call <a href="tel:+15167569139" data-astro-cid-fb3qbcs3>(516) 756-9139</a>.</p>
<p class="src" data-astro-cid-fb3qbcs3>Trimoco Construction, NYC DCWP HIC #2114773-DCA. Farmingdale, NY 11735.</p>
'''


PAGES = [
    {
        "slug": "montauk-napeague-amagansett",
        "title": "Montauk, Napeague &amp; Amagansett Remodeling | Trimoco",
        "desc": "Bathroom remodeling in Napeague, Montauk and Amagansett, plus kitchens and whole-home renovations for East End coastal and second homes. Free estimate.",
        "og_src": PUBLIC / "images" / "og" / "og-areas-east-hampton.jpg",
        "og_name": "og-areas-montauk-napeague-amagansett.jpg",
        "crumb_parent_href": "/areas/east-hampton/",
        "crumb_parent": "East Hampton",
        "crumb_here": "Montauk, Napeague &amp; Amagansett",
        "h1": "Bathroom and Kitchen Remodeling in Montauk, Napeague &amp; Amagansett",
        "published": "Published December 21, 2026 · East End coastal and second-home renovations",
        "headline": "Bathroom and Kitchen Remodeling in Montauk, Napeague and Amagansett",
        "service_type": "Bathroom and kitchen remodeling",
        "parent_name": "East Hampton",
        "parent_url": "https://www.trimoco.com/areas/east-hampton/",
        "crumb_name": "Montauk, Napeague and Amagansett",
        "faqs": MONTAUK_FAQ,
        "body": montauk_body,
        "area_add": [
            {"@type": "Place", "name": "Montauk, NY"},
            {"@type": "Place", "name": "Napeague, NY"},
            {"@type": "Place", "name": "Amagansett, NY"},
        ],
    },
    {
        "slug": "south-shore-nassau",
        "title": "South Shore Nassau Kitchen Remodeling &amp; Contractor | Trimoco",
        "desc": "Kitchen remodeling in Lynbrook, general contracting for Rockville Centre and nearby South Shore towns, and Nassau County whole home renovation guidance. Free estimate.",
        "og_src": PUBLIC / "images" / "og" / "og-areas-long-island-ny.jpg",
        "og_name": "og-areas-south-shore-nassau.jpg",
        "crumb_parent_href": "/areas/long-island-ny/",
        "crumb_parent": "Long Island",
        "crumb_here": "South Shore Nassau",
        "h1": "Kitchen Remodeling and General Contracting in South Shore Nassau",
        "published": "Published December 21, 2026 · Lynbrook, Rockville Centre and nearby villages",
        "headline": "Kitchen Remodeling and General Contracting in South Shore Nassau County",
        "service_type": "Kitchen remodeling and general contracting",
        "parent_name": "Long Island",
        "parent_url": "https://www.trimoco.com/areas/long-island-ny/",
        "crumb_name": "South Shore Nassau",
        "faqs": SOUTH_FAQ,
        "body": south_body,
        "area_add": [
            {"@type": "Place", "name": "Lynbrook, NY"},
            {"@type": "Place", "name": "Rockville Centre, NY"},
            {"@type": "Place", "name": "Oceanside, NY"},
            {"@type": "Place", "name": "Valley Stream, NY"},
        ],
    },
    {
        "slug": "huntington-east-northport",
        "title": "Huntington &amp; East Northport Kitchen and Bath | Trimoco",
        "desc": "East Northport kitchen remodeling, bathroom renovation in East Northport, and Huntington NY kitchen and bath contracting for nearby North Shore towns. Free estimate.",
        "og_src": PUBLIC / "images" / "og" / "og-areas-long-island-ny.jpg",
        "og_name": "og-areas-huntington-east-northport.jpg",
        "crumb_parent_href": "/areas/long-island-ny/",
        "crumb_parent": "Long Island",
        "crumb_here": "Huntington &amp; East Northport",
        "h1": "Huntington and East Northport Kitchen and Bath Remodeling",
        "published": "Published December 21, 2026 · North Shore Suffolk kitchen and bath renovations",
        "headline": "Huntington and East Northport Kitchen and Bath Remodeling",
        "service_type": "Kitchen and bath remodeling",
        "parent_name": "Long Island",
        "parent_url": "https://www.trimoco.com/areas/long-island-ny/",
        "crumb_name": "Huntington and East Northport",
        "faqs": HUNT_FAQ,
        "body": hunt_body,
        "area_add": [
            {"@type": "Place", "name": "Huntington, NY"},
            {"@type": "Place", "name": "East Northport, NY"},
            {"@type": "Place", "name": "Northport, NY"},
            {"@type": "Place", "name": "Dix Hills, NY"},
        ],
    },
]


def write_area_pages() -> None:
    template = TEMPLATE.read_text()
    for page in PAGES:
        url = f"https://www.trimoco.com/areas/{page['slug']}/"
        og_url = f"https://www.trimoco.com/images/og/{page['og_name']}"
        dest_dir = PUBLIC / "areas" / page["slug"]
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(page["og_src"], PUBLIC / "images" / "og" / page["og_name"])
        html = template
        html = replace_meta(html, title=page["title"], desc=page["desc"], url=url, og_image=og_url)
        main = page_shell(
            crumb_parent_href=page["crumb_parent_href"],
            crumb_parent=page["crumb_parent"],
            crumb_here=page["crumb_here"],
            h1=page["h1"],
            published_note=page["published"],
            body=page["body"](),
        )
        html = re.sub(r"<main[^>]*>.*?</main>", f"<main>{main}</main>", html, count=1, flags=re.S)
        html = replace_jsonld(
            html,
            {
                "LocalBusiness": {"areaServed_add": page["area_add"]},
                "Article": article_ld(page["headline"], page["desc"], url, og_url),
                "Service": service_ld(page["headline"], page["desc"], url, page["service_type"]),
                "FAQPage": faq_ld(page["faqs"]),
                "BreadcrumbList": breadcrumb_ld(
                    page["parent_name"], page["parent_url"], page["crumb_name"], url
                ),
            },
        )
        (dest_dir / "index.html").write_text(html)
        print("wrote", dest_dir / "index.html")


def insert_once(html: str, needle: str, addition: str) -> str:
    if addition.strip() in html:
        return html
    if needle not in html:
        return html
    return html.replace(needle, needle + addition, 1)


def sitewide_nav(html: str) -> str:
    desktop_needle = 'Westhampton, NY </a>'
    # Desktop dropdown: first occurrence of this exact closer after westhampton href is handled below with fuller strings.
    desktop_full_end = None

    # Desktop dropdown link closer
    desk = (
        'hover:text-accent hover:bg-accent-light capitalize" data-astro-cid-3ef6ksr2> '
        '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="shrink-0 text-text-muted" aria-hidden="true" data-astro-cid-3ef6ksr2> '
        '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z" data-astro-cid-3ef6ksr2></path> '
        '<circle cx="12" cy="10" r="3" data-astro-cid-3ef6ksr2></circle> </svg> Westhampton, NY </a>'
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

    mobile_marker = '<span class="flex-1" data-astro-cid-3ef6ksr2>Westhampton, NY</span>'
    if mobile_marker in html and "/areas/south-shore-nassau/" not in html.split(mobile_marker, 1)[1][:2500]:
        # insert after the full mobile westhampton anchor by finding the closing </a> after the marker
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
        '<a href="/areas/westhampton/" class="text-[0.8125rem] text-text-secondary no-underline hover:text-accent transition-colors duration-150 capitalize" data-astro-cid-3ef6ksr2>Westhampton, NY</a>'
    )
    serving_add = ""
    for area in NEW_AREAS:
        serving_add += (
            ' <span class="text-text-muted select-none" aria-hidden="true" data-astro-cid-3ef6ksr2>·</span> '
            f'<a href="/areas/{area["slug"]}/" class="text-[0.8125rem] text-text-secondary no-underline hover:text-accent transition-colors duration-150 capitalize" data-astro-cid-3ef6ksr2>{area["pill"]}</a>'
        )
    html = insert_once(html, serving, serving_add)

    footer = (
        '<a href="/areas/westhampton/" class="text-[0.9rem] text-text-footer no-underline transition-colors duration-150 hover:text-accent-light">Westhampton &amp; Westhampton Beach</a> </li>'
    )
    footer_add = ""
    for area in NEW_AREAS:
        footer_add += (
            f' <li> <a href="/areas/{area["slug"]}/" class="text-[0.9rem] text-text-footer no-underline transition-colors duration-150 hover:text-accent-light">{area["footer"]}</a> </li>'
        )
    html = insert_once(html, footer, footer_add)

    panel = '<span class="min-w-0 capitalize">Westhampton, NY</span> </a> </li>'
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
        '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path> <circle cx="12" cy="10" r="3"></circle> </svg> Westhampton, NY </a> </li>'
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
    return html


def patch_all_html() -> None:
    for path in PUBLIC.rglob("*.html"):
        original = path.read_text()
        updated = sitewide_nav(original)
        if updated != original:
            path.write_text(updated)


def homepage_cards() -> None:
    path = PUBLIC / "index.html"
    html = path.read_text()
    if "/areas/south-shore-nassau/" in html and "South Shore Nassau" in html[html.find("Other areas grid") : html.find("Other areas grid") + 8000]:
        return
    html_now = path.read_text()
    # homepage may be minified; match the live Westhampton card.
    m = re.search(
        r'<a href="/areas/westhampton/" class="card px-5 py-4 flex items-center justify-between gap-3 no-underline group">.*?</a>',
        html_now,
        flags=re.S,
    )
    if not m:
        raise SystemExit("homepage westhampton card not found")
    card = m.group(0)
    html = html_now
    extra = ""
    cards = [
        ("/areas/montauk-napeague-amagansett/", "Montauk &amp; Napeague", "Amagansett, Napeague, Montauk"),
        ("/areas/south-shore-nassau/", "South Shore Nassau", "Lynbrook, Rockville Centre, Oceanside"),
        ("/areas/huntington-east-northport/", "Huntington &amp; East Northport", "Northport, Dix Hills, Greenlawn"),
    ]
    for href, title, sub in cards:
        extra += f'''<a href="{href}" class="card px-5 py-4 flex items-center justify-between gap-3 no-underline group"> <div class="flex items-center gap-2.5 min-w-0"> <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-secondary shrink-0" aria-hidden="true"> <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z">
</path> <circle cx="12" cy="10" r="3">
</circle> </svg> <div class="min-w-0"> <h3 class="font-heading text-[0.9375rem] font-semibold text-text truncate">{title}</h3> <p class="hidden md:block text-[0.72rem] text-text-muted m-0 mt-0.5 truncate"> {sub} </p> </div> </div> <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-accent shrink-0 transition-transform duration-150 group-hover:translate-x-0.5" aria-hidden="true"> <line x1="5" y1="12" x2="19" y2="12">
</line> <polyline points="12 5 19 12 12 19">
</polyline> </svg> </a>'''
    if card not in html:
        raise SystemExit("homepage westhampton card not found")
    html = html.replace(card, card + extra, 1)
    # Hamptons spotlight: add Montauk page button
    html = html.replace(
        '<a href="/areas/westhampton/" class="btn-ghost">Westhampton</a>',
        '<a href="/areas/westhampton/" class="btn-ghost">Westhampton</a>\n<a href="/areas/montauk-napeague-amagansett/" class="btn-ghost">Montauk &amp; Napeague</a>',
        1,
    )
    path.write_text(html)


def section_block(label: str, heading_id: str, heading: str, inner: str) -> str:
    return f'''<section class="section-pad" aria-labelledby="{heading_id}">
<div class="container-site">
<div class="max-w-[720px] reveal">
<span class="section-label">{label}</span>
<h2 id="{heading_id}" class="font-heading text-[clamp(1.75rem,_4vw,_2.5rem)] font-bold mb-3">{heading}</h2>
<span class="accent-bar">
</span>
<div class="mt-6 flex flex-col gap-4">
{inner}
</div>
</div>
</div>
</section>
'''


def patch_east_hampton() -> None:
    path = PUBLIC / "areas" / "east-hampton" / "index.html"
    html = path.read_text()
    if "Nearby Hamlets We Serve" in html:
        return
    inner = '''<p class="text-base text-text-secondary leading-[1.75]">East Hampton work often continues into the nearby hamlets. Napeague, Northwest Harbor and Wainscott are all in the Town of East Hampton, so kitchen and bath permits, when they are required, go through the town building department unless we confirm a village address.</p>
<p class="text-base text-text-secondary leading-[1.75]"><strong>Napeague</strong> is the coastal stretch between Amagansett and Montauk. Many houses are seasonal, access can be tighter than in the villages, and bathroom remodeling in Napeague has to account for salt air and a closed-up winter. For a dedicated East End page covering Napeague with Montauk and Amagansett, see <a href="/areas/montauk-napeague-amagansett/" class="text-accent underline underline-offset-2">Montauk, Napeague and Amagansett</a>.</p>
<p class="text-base text-text-secondary leading-[1.75]"><strong>Northwest Harbor</strong> covers houses around the harbor and nearby Northwest Woods lots. Kitchens and baths here follow the same full-room scope as the rest of town, scheduled around the season when the house is a second home.</p>
<p class="text-base text-text-secondary leading-[1.75]"><strong>Wainscott</strong> sits on the western edge of town, between East Hampton Village and Bridgehampton. We confirm the address is outside village limits before anything is filed, then plan cabinetry, stone and tile so the house can be ready for the season.</p>'''
    block = section_block("Nearby", "eh-nearby-hamlets-heading", "Nearby Hamlets We Serve", inner)
    marker = '<section class="section-pad bg-bg-warm" aria-labelledby="hw-heading">'
    if marker not in html:
        # fallback: insert before FAQ
        marker = 'East Hampton renovation FAQ'
        raise SystemExit("east hampton insert marker missing")
    html = html.replace(marker, block + marker, 1)
    path.write_text(html)


def patch_westhampton() -> None:
    path = PUBLIC / "areas" / "westhampton" / "index.html"
    html = path.read_text()
    if "Nearby Hamlets &amp; Exterior Care" in html or "Nearby Hamlets & Exterior Care" in html:
        return
    inner = '''<p class="text-base text-text-secondary leading-[1.75]">Westhampton work often continues into Quiogue, Remsenburg and West Hampton Dunes. These nearby hamlets and the barrier-island village take more weather than an inland street, so kitchens and baths are only part of the conversation.</p>
<p class="text-base text-text-secondary leading-[1.75]"><strong>Quiogue</strong> is a Town of Southampton hamlet between Westhampton and Quogue, not Quogue Village. Kitchen and bath permits, when required, are town permits. We confirm the address before anything is filed.</p>
<p class="text-base text-text-secondary leading-[1.75]"><strong>Remsenburg</strong> sits just west of Westhampton, also in the Town of Southampton, with a mix of year-round houses and summer homes. Interior renovations are planned around the season when that is how you use the house.</p>
<p class="text-base text-text-secondary leading-[1.75]"><strong>West Hampton Dunes</strong> is its own village on Dune Road, with its own building inspector and coastal-erosion and flood rules. Access, inspections and seasonal parking are confirmed before trades are booked.</p>
<p class="text-base text-text-secondary leading-[1.75]">Coastal houses also need exterior care: coastal exterior remodeling, fascia and trim repair after winter storms, and patio or outdoor work that has to stand up to salt air. We scope that work with the interior job when both are on the list, and we plan any extra village or flood review with your architect or engineer before scheduling.</p>'''
    block = section_block("Nearby", "wh-nearby-exterior-heading", "Nearby Hamlets &amp; Exterior Care", inner)
    marker = '<section class="section-pad bg-bg-warm" aria-labelledby="hw-heading">'
    if marker not in html:
        raise SystemExit("westhampton insert marker missing")
    html = html.replace(marker, block + marker, 1)
    path.write_text(html)


def patch_hamptons() -> None:
    path = PUBLIC / "areas" / "hamptons" / "index.html"
    html = path.read_text()
    already = "Hamptons Gut Renovations" in html
    if already:
        old_card_end = '<span class="text-[0.8125rem] text-text-secondary">East Hampton Village, Amagansett, Springs, Wainscott and Montauk.</span></a><a href="/areas/westhampton/" class="card px-5 py-4 flex flex-col gap-1 no-underline group">'
        new_card = (
            '<span class="text-[0.8125rem] text-text-secondary">East Hampton Village, Amagansett, Springs, Wainscott and Montauk.</span></a>'
            '<a href="/areas/montauk-napeague-amagansett/" class="card px-5 py-4 flex flex-col gap-1 no-underline group">'
            '<span class="flex items-center gap-2">'
            '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-accent shrink-0" aria-hidden="true">'
            '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path><circle cx="12" cy="10" r="3"></circle></svg>'
            '<span class="font-heading text-[0.9375rem] font-semibold text-text group-hover:text-accent">Montauk, Napeague &amp; Amagansett</span></span>'
            '<span class="text-[0.8125rem] text-text-secondary">Coastal bathrooms, kitchens and second-home renovations on the East End.</span></a>'
            '<a href="/areas/westhampton/" class="card px-5 py-4 flex flex-col gap-1 no-underline group">'
        )
        if old_card_end in html and 'Montauk, Napeague &amp; Amagansett</span></span>' not in html:
            html = html.replace(old_card_end, new_card, 1)
            path.write_text(html)
        return
    inner = '''<p class="text-base text-text-secondary leading-[1.75]">Hamptons gut renovations take a second home or estate down past finishes: kitchens, baths, flooring, trim and often the systems behind the walls. The work is planned for the off-season, with selections confirmed before demolition and photo updates while you are in the city.</p>
<p class="text-base text-text-secondary leading-[1.75]">A Hamptons gut renovation is a different scope from a single-room refresh. We walk the house, write the scope, and coordinate plumbing, electrical, framing, tile and finish work under one schedule. For how a full gut runs from demolition through final finish, see our <a href="/services/general-contractor/full-gut-renovation/" class="text-accent underline underline-offset-2">full gut renovation</a> service. East End coastal houses toward Montauk, Napeague and Amagansett are covered on our <a href="/areas/montauk-napeague-amagansett/" class="text-accent underline underline-offset-2">Montauk, Napeague and Amagansett</a> page.</p>'''
    block = section_block("Whole-house work", "hamptons-gut-heading", "Hamptons Gut Renovations", inner)
    marker = '<div class="reveal" id="towns">'
    if marker not in html:
        raise SystemExit("hamptons towns marker missing")
    html = html.replace(marker, block + marker, 1)
    # add a town card link
    old_card_end = '<span class="text-[0.8125rem] text-text-secondary">East Hampton Village, Amagansett, Springs, Wainscott and Montauk.</span></a><a href="/areas/westhampton/" class="card px-5 py-4 flex flex-col gap-1 no-underline group">'
    new_card = (
        '<span class="text-[0.8125rem] text-text-secondary">East Hampton Village, Amagansett, Springs, Wainscott and Montauk.</span></a>'
        '<a href="/areas/montauk-napeague-amagansett/" class="card px-5 py-4 flex flex-col gap-1 no-underline group">'
        '<span class="flex items-center gap-2">'
        '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-accent shrink-0" aria-hidden="true">'
        '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path><circle cx="12" cy="10" r="3"></circle></svg>'
        '<span class="font-heading text-[0.9375rem] font-semibold text-text group-hover:text-accent">Montauk, Napeague &amp; Amagansett</span></span>'
        '<span class="text-[0.8125rem] text-text-secondary">Coastal bathrooms, kitchens and second-home renovations on the East End.</span></a>'
        '<a href="/areas/westhampton/" class="card px-5 py-4 flex flex-col gap-1 no-underline group">'
    )
    if old_card_end in html:
        html = html.replace(old_card_end, new_card, 1)
    path.write_text(html)


def patch_long_island() -> None:
    path = PUBLIC / "areas" / "long-island-ny" / "index.html"
    html = path.read_text()
    if "/areas/south-shore-nassau/" in html:
        return
    extra = ''' <a href="/areas/south-shore-nassau/" class="card px-6 py-5 no-underline group">
<span class="block font-heading text-lg font-bold text-text group-hover:text-accent">South Shore Nassau</span>
<span class="block text-sm text-text-secondary mt-1">Lynbrook, Rockville Centre, Oceanside and nearby villages</span>
</a> <a href="/areas/huntington-east-northport/" class="card px-6 py-5 no-underline group">
<span class="block font-heading text-lg font-bold text-text group-hover:text-accent">Huntington &amp; East Northport</span>
<span class="block text-sm text-text-secondary mt-1">Northport, Centerport, Greenlawn and Dix Hills</span>
</a>'''
    needle = '<span class="block text-sm text-text-secondary mt-1">East Marion, Cutchogue, Southold and Greenport</span></a> </div> </div> </section>'
    if needle not in html:
        raise SystemExit("long island north fork card missing")
    html = html.replace(
        needle,
        '<span class="block text-sm text-text-secondary mt-1">East Marion, Cutchogue, Southold and Greenport</span></a>'
        + extra
        + " </div> </div> </section>",
        1,
    )
    path.write_text(html)


KITCHEN_FAQS_NEW = [
    (
        "How much does a Manhattan kitchen renovation cost?",
        "In Manhattan, kitchens typically run $60,000 to $90,000. Higher-end jobs run higher. Co-op or condo board fees and architect fees are extra. Your price depends on the building, the scope and who supplies materials, and is set in a written estimate after a site visit.",
    ),
    (
        "What NYC co-op and condo rules affect a Manhattan kitchen renovation?",
        "Most buildings require a board package and alteration agreement, certificates of insurance, work-hour limits, and coordination with management. Plumbing or layout changes can also need DOB filings. Board approval and a DOB permit are separate, and either one can stop the job.",
    ),
    (
        "How long does a typical Manhattan kitchen remodel take?",
        "The calendar has three parts: design and board approval, then demolition and rough-in, then finishes and a walkthrough. Board review can take weeks to a few months, and cabinetry lead times often sit on the critical path. We set the schedule after we see the apartment and the building rules.",
    ),
]


def patch_kitchen() -> None:
    path = PUBLIC / "services" / "general-contractor" / "kitchen-renovation" / "index.html"
    html = path.read_text()
    if "Manhattan kitchen renovation cost ranges" in html:
        return
    desc = "NYC kitchen remodeling and renovation for Manhattan and Brooklyn apartments, co-ops and condos, including cost ranges, co-op rules, timelines and board-aware planning. Free estimate."
    html = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{desc}">', html, count=1)
    html = re.sub(r'<meta property="og:description" content=".*?">', f'<meta property="og:description" content="{desc}">', html, count=1)
    html = re.sub(r'<meta name="twitter:description" content=".*?">', f'<meta name="twitter:description" content="{desc}">', html, count=1)

    extra = '''
<section class="section-pad bg-bg-warm" aria-labelledby="kitchen-cost-ranges-heading">
<div class="container-site" style="max-width:48rem">
<span class="section-label">Cost ranges</span>
<h2 id="kitchen-cost-ranges-heading" class="text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-4">Manhattan kitchen renovation cost ranges</h2>
<div class="text-[1.0625rem] text-text-secondary leading-[1.65] flex flex-col gap-4">
<p class="m-0">In Manhattan, kitchens typically run <strong>$60,000 to $90,000</strong>. Higher-end jobs run higher. Co-op or condo board fees and architect fees are extra. Your price depends on the building, the scope and who supplies materials, and is set in a written estimate after a site visit. The ranges below follow the same three scopes as our <a href="/guides/kitchen-remodel-cost-manhattan/">Manhattan kitchen remodel cost guide</a>.</p>
<p class="m-0"><strong>Same-layout refresh.</strong> The kitchen stays in its current footprint and the wet wall stays put. Cabinets, counters, appliances, lighting and backsplash can change. Board review and DOB filings are often simpler than they are for a layout change.</p>
<p class="m-0"><strong>Mid-range remodel.</strong> The kitchen stays where it is, but the work goes further than a cosmetic update: new cabinetry, stone counters, appliances and lighting, with electrical or plumbing work at the existing fixtures. This is the band most Manhattan kitchens land in, typically $60,000 to $90,000, with higher-end jobs running higher.</p>
<p class="m-0"><strong>Full gut or layout change.</strong> The room comes down to the studs and may relocate plumbing, gas or electrical lines. Custom cabinetry, a new layout and high-end finishes push a kitchen toward the top of the range. Moving lines usually adds board scrutiny, a DOB filing and longer cabinet lead times.</p>
</div>
</div>
</section>
<section class="section-pad" aria-labelledby="kitchen-coop-rules-heading">
<div class="container-site" style="max-width:48rem">
<span class="section-label">Building rules</span>
<h2 id="kitchen-coop-rules-heading" class="text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-4">NYC co-op and condo renovation rules</h2>
<div class="text-[1.0625rem] text-text-secondary leading-[1.65] flex flex-col gap-4">
<p class="m-0">A Manhattan kitchen renovation usually needs two approvals: the building and, when the scope requires it, the Department of Buildings. Board approval is not a DOB permit, and a DOB permit is not board approval.</p>
<p class="m-0">Boards typically ask for a board package: scope, drawings, contractor insurance certificates, and a signed alteration agreement. Work hours, hallway and elevator protection, and wet-over-dry limits are set by the building. We prepare the contractor-side paperwork and coordinate certificates of insurance before demolition. See our <a href="/services/general-contractor/co-op-condo-renovation/">co-op and condo renovation</a> page for how that process runs.</p>
<p class="m-0">When plumbing, gas, electrical or layout changes are part of the job, DOB filings are usually required, often as an Alteration Type 2. Plumbing filings are made by a licensed plumber, and electrical filings by a licensed electrician. For when a filing is required and how cosmetic work differs, see our <a href="/guides/nyc-bathroom-kitchen-remodel-permits/">NYC kitchen and bath permits guide</a>.</p>
</div>
</div>
</section>
<section class="section-pad bg-bg-warm" aria-labelledby="kitchen-timeline-heading">
<div class="container-site" style="max-width:48rem">
<span class="section-label">Timeline</span>
<h2 id="kitchen-timeline-heading" class="text-[clamp(1.5rem,_3vw,_2rem)] font-bold mb-4">Typical Manhattan kitchen remodel timeline</h2>
<div class="text-[1.0625rem] text-text-secondary leading-[1.65] flex flex-col gap-4">
<p class="m-0">A typical Manhattan kitchen remodel has three phases. The construction weeks are only part of the calendar.</p>
<p class="m-0"><strong>Design and board approval.</strong> We confirm what the building will allow, lock selections, and submit the board package. Incomplete packages and monthly board meetings are the usual reasons a start date slips. Cabinet orders often start in this phase so boxes arrive when the room is ready.</p>
<p class="m-0"><strong>Demo and rough-in.</strong> After board approval and any required DOB filings, demolition opens the room. Plumbing and electrical rough-in follow, then inspections where the filing requires them. Building work hours and freight-elevator rules shape this phase as much as the kitchen itself.</p>
<p class="m-0"><strong>Finishes and walkthrough.</strong> Cabinets, counters, tile, fixtures, lighting and paint go in, then a walkthrough and punch list. We set the actual schedule after a site visit, because board timing, filings and cabinet lead times vary by building.</p>
</div>
</div>
</section>
'''
    marker = '<!-- FAQ for this service -->'
    if marker not in html:
        raise SystemExit("kitchen FAQ marker missing")
    html = html.replace(marker, extra + marker, 1)

    faq_items = ""
    start_id = 6
    for i, (q, a) in enumerate(KITCHEN_FAQS_NEW):
        fid = start_id + i
        faq_items += f'''<div class="faq-item"> <button class="faq-trigger" aria-expanded="false" aria-controls="faq-{fid}"> <span>{q}</span> <svg class="faq-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"> <line x1="12" y1="5" x2="12" y2="19">
</line> <line x1="5" y1="12" x2="19" y2="12">
</line> </svg> </button> <div class="faq-content" id="faq-{fid}" role="region" aria-labelledby="faq-{fid}"> <p>{a}</p> </div> </div>
'''
    needle = 'How do I get started with a kitchen renovation through Trimoco LLC in Manhattan?</span>'
    # insert new FAQ items after the last existing faq item block: after faq-5 content
    last = 'We review your building&#39;s requirements and your existing layout before outlining a scope of work.</p> </div> </div> </div> <!-- Still have questions -->'
    if last not in html:
        raise SystemExit("kitchen last FAQ missing")
    html = html.replace(
        last,
        'We review your building&#39;s requirements and your existing layout before outlining a scope of work.</p> </div> </div>'
        + faq_items
        + '</div> <!-- Still have questions -->',
        1,
    )

    def add_faq(match: re.Match[str]) -> str:
        data = json.loads(match.group(1))
        if data.get("@type") != "FAQPage":
            return match.group(0)
        existing = {q["name"] for q in data["mainEntity"]}
        for q, a in KITCHEN_FAQS_NEW:
            if q not in existing:
                data["mainEntity"].append(
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                )
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"

    html = re.sub(r'<script type="application/ld\+json">(.*?)</script>', add_faq, html, flags=re.S)
    path.write_text(html)


PERMIT_FAQS_NEW = [
    (
        "How much does a bathroom remodel permit cost in NYC?",
        "NYC bathroom remodel permit cost depends on building type and the cost of the work. Under Administrative Code section 28-112.2, an Alteration Type 2 filing has a minimum fee of $130 in a one- to three-family house and $225 in most other buildings, including many co-ops and condos, plus a cost-based amount. Electrical permits are separate. Architect, expeditor and licensed-trade filing costs are extra when layout or plumbing moves. Cosmetic work that does not need a DOB work permit does not carry those filing fees.",
    ),
    (
        "Are plumber and electrician filings included in the DOB alteration fee?",
        "Not always as one bill. Plumbing work that needs a permit is filed under the alteration fee schedule. Electrical permits use a separate DOB fee schedule, with a $40 filing fee plus per-item amounts, and half the total, at least $130 or the full fee if it is under $130, due at filing. Confirm the current figures with DOB before you budget.",
    ),
    (
        "Does cosmetic bathroom work still have a permit cost?",
        "If the work is cosmetic and does not need a DOB work permit, there is no alteration filing fee for that scope. Painting, cabinets, and replacing a fixture in the same location may fall in that group. Your co-op or condo can still require board approval, and a licensed contractor is still required for home improvement work in NYC.",
    ),
]


def patch_permits() -> None:
    path = PUBLIC / "guides" / "nyc-bathroom-kitchen-remodel-permits" / "index.html"
    html = path.read_text()
    title = "NYC Bathroom Remodel Permit Cost &amp; Kitchen Permits | Trimoco"
    desc = "NYC bathroom remodel permit cost, DOB filing fees, plumber and electrician filings, and when kitchen or bath work is cosmetic versus permit-required."
    html = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", html, count=1)
    html = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{desc}">', html, count=1)
    html = re.sub(r'<meta property="og:title" content=".*?">', f'<meta property="og:title" content="{title}">', html, count=1)
    html = re.sub(r'<meta property="og:description" content=".*?">', f'<meta property="og:description" content="{desc}">', html, count=1)
    html = re.sub(r'<meta name="twitter:title" content=".*?">', f'<meta name="twitter:title" content="{title}">', html, count=1)
    html = re.sub(r'<meta name="twitter:description" content=".*?">', f'<meta name="twitter:description" content="{desc}">', html, count=1)

    if "NYC Bathroom &amp; Kitchen Remodel Permit Cost" not in html and "NYC Bathroom & Kitchen Remodel Permit Cost" not in html:
        section = '''
<h2 data-astro-cid-fb3qbcs3>NYC Bathroom &amp; Kitchen Remodel Permit Cost</h2>
<p data-astro-cid-fb3qbcs3>Bathroom remodel permit cost in NYC is not one flat city fee. It is a stack: the Department of Buildings alteration filing, any separate electrical permit, and the professional fees for the people who file when layout or plumbing moves. The figures below come from the city fee schedule and published guidance. They are not a Trimoco quote.</p>
<h3 data-astro-cid-fb3qbcs3>DOB filing fees</h3>
<p data-astro-cid-fb3qbcs3>Most kitchen and bathroom renovations that need plans use an Alteration Type 2 application. Under <a href="https://codelibrary.amlegal.com/codes/newyorkcity/latest/NYCadmin/0-0-0-156650" rel="noopener" target="_blank" data-astro-cid-fb3qbcs3>NYC Administrative Code § 28-112.2</a>, the ALT2 minimum filing fee is $130 in a one-, two- or three-family dwelling and $225 in most other buildings, including many co-ops and condos. On top of that minimum, the schedule adds a cost-based amount: $2.60 for each $1,000 of alteration cost above the first $5,000 in a one- to three-family house, and $10.30 for each $1,000 above the first $3,000 in other buildings. Half of the total, but not less than $130, is due at filing when the fee is $130 or more.</p>
<p data-astro-cid-fb3qbcs3>Example using that schedule: an $80,000 ALT2 in a co-op is about $225 plus $10.30 times 77, or roughly $1,020 in alteration fees. The same job in a brownstone is about $130 plus $2.60 times 75, or roughly $325. Building type changes the number. Confirm the current fee with DOB before you budget.</p>
<h3 data-astro-cid-fb3qbcs3>Licensed plumber and electrician filings</h3>
<p data-astro-cid-fb3qbcs3>Work that alters, rearranges or relocates piping must be supervised by a Licensed Master Plumber, who obtains the plumbing permits. Plumbing permits use the same alteration fee schedule; there is no separate per-fixture plumbing fee in that table. Electrical permits are separate. DOB’s electrical fee rule starts with a $40 filing fee plus per-item amounts, and half the total (at least $130, or the full fee if it is under $130) is due at filing. See the November 2026 electrical notes above for renewal changes. Trimoco has a Licensed Master Plumber on Staff and a Licensed Electrician on Staff; filings still follow the license DOB requires for that trade.</p>
<h3 data-astro-cid-fb3qbcs3>Expeditor and architect costs when layout or plumbing moves</h3>
<p data-astro-cid-fb3qbcs3>When plans are required, a New York State PE or RA files the ALT2. Architect or engineer fees, and any expeditor who helps move the filing, sit outside the DOB fee itself. Published contractor guidance has cited roughly $2,500 to $5,000 for typical bathroom remodel permitting and professional filing costs in New York City, with higher costs possible when a registered architect is required for load-bearing work. That is a market estimate, not a Trimoco fee.</p>
<h3 data-astro-cid-fb3qbcs3>Cosmetic vs permit-required work</h3>
<p data-astro-cid-fb3qbcs3>Cosmetic work that does not need a DOB work permit — painting, plastering, installing cabinets, resurfacing floors, or replacing a fixture in the same location without changing shutoff valves or the trap — does not carry an alteration filing fee for that scope. Permit-required work, such as moving plumbing, adding circuits, or changing layout, does. Board approval can still apply to cosmetic work. For the construction budget itself, see our guides to <a href="/guides/bathroom-remodel-cost-nyc/" data-astro-cid-fb3qbcs3>bathroom remodel cost in NYC</a> and <a href="/guides/kitchen-remodel-cost-manhattan/" data-astro-cid-fb3qbcs3>kitchen remodel cost in Manhattan</a>.</p>
'''
        marker = '<h2 data-astro-cid-fb3qbcs3>Who files what</h2>'
        if marker not in html:
            raise SystemExit("permits who-files marker missing")
        html = html.replace(marker, section + marker, 1)

        faq_html_extra = ""
        for q, a in PERMIT_FAQS_NEW:
            faq_html_extra += f'<h3 data-astro-cid-fb3qbcs3>{q}</h3>\n<p data-astro-cid-fb3qbcs3>{a}</p>\n'
        faq_marker = '<h2 data-astro-cid-fb3qbcs3>Related Trimoco pages</h2>'
        html = html.replace(faq_marker, faq_html_extra + faq_marker, 1)

    def upd(match: re.Match[str]) -> str:
        data = json.loads(match.group(1))
        t = data.get("@type")
        if t == "Article":
            data["headline"] = "NYC Bathroom Remodel Permit Cost and Kitchen & Bath Permits"
            data["description"] = desc
            data["dateModified"] = TODAY
            return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"
        if t == "FAQPage":
            existing = {q["name"] for q in data["mainEntity"]}
            for q, a in PERMIT_FAQS_NEW:
                if q not in existing:
                    data["mainEntity"].append(
                        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                    )
            return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"
        return match.group(0)

    html = re.sub(r'<script type="application/ld\+json">(.*?)</script>', upd, html, flags=re.S)
    path.write_text(html)


def patch_sitemap_and_llms() -> None:
    sm = (PUBLIC / "sitemap.xml").read_text()
    entries = [
        ("https://www.trimoco.com/areas/montauk-napeague-amagansett/", "0.85"),
        ("https://www.trimoco.com/areas/south-shore-nassau/", "0.85"),
        ("https://www.trimoco.com/areas/huntington-east-northport/", "0.85"),
    ]
    for loc, pri in entries:
        if loc not in sm:
            sm = sm.replace(
                "</urlset>",
                f"<url><loc>{loc}</loc><lastmod>{TODAY}</lastmod><priority>{pri}</priority></url></urlset>",
            )
    for loc in [
        "https://www.trimoco.com/areas/east-hampton/",
        "https://www.trimoco.com/areas/westhampton/",
        "https://www.trimoco.com/areas/hamptons/",
        "https://www.trimoco.com/areas/long-island-ny/",
        "https://www.trimoco.com/services/general-contractor/kitchen-renovation/",
        "https://www.trimoco.com/guides/nyc-bathroom-kitchen-remodel-permits/",
        "https://www.trimoco.com/",
    ]:
        sm = re.sub(
            rf"(<loc>{re.escape(loc)}</loc><lastmod>)[^<]+",
            rf"\g<1>{TODAY}",
            sm,
        )
    (PUBLIC / "sitemap.xml").write_text(sm)
    idx = (PUBLIC / "sitemap-index.xml").read_text()
    idx = re.sub(r"<lastmod>[^<]+</lastmod>", f"<lastmod>{TODAY}</lastmod>", idx)
    (PUBLIC / "sitemap-index.xml").write_text(idx)

    llms = (PUBLIC / "llms.txt").read_text()
    block = """- [Montauk, Napeague and Amagansett](https://www.trimoco.com/areas/montauk-napeague-amagansett/): Bathroom and kitchen remodeling for East End coastal homes and second homes in Montauk, Napeague and Amagansett.
- [South Shore Nassau County](https://www.trimoco.com/areas/south-shore-nassau/): Kitchen remodeling in Lynbrook and general contracting for Rockville Centre, Oceanside, Valley Stream and nearby South Shore Nassau villages.
- [Huntington and East Northport](https://www.trimoco.com/areas/huntington-east-northport/): Kitchen and bathroom remodeling for Huntington, East Northport, Northport, Centerport, Greenlawn, Cold Spring Harbor and Dix Hills.
"""
    if "montauk-napeague-amagansett" not in llms:
        llms = llms.replace(
            "- [Westhampton and Westhampton Beach](https://www.trimoco.com/areas/westhampton/): Kitchen remodels, bathrooms, tile, trim, flooring, and painting in Westhampton, Westhampton Beach, Quogue, and Remsenburg.\n",
            "- [Westhampton and Westhampton Beach](https://www.trimoco.com/areas/westhampton/): Kitchen remodels, bathrooms, tile, trim, flooring, and painting in Westhampton, Westhampton Beach, Quogue, and Remsenburg.\n"
            + block,
        )
    llms = llms.replace(
        "- [NYC kitchen and bath permits](https://www.trimoco.com/guides/nyc-bathroom-kitchen-remodel-permits/): When NYC DOB permits are required for kitchen and bath remodels, what counts as cosmetic, and how board approval is separate.",
        "- [NYC kitchen and bath permits](https://www.trimoco.com/guides/nyc-bathroom-kitchen-remodel-permits/): NYC bathroom remodel permit cost, when DOB permits are required for kitchen and bath remodels, what counts as cosmetic, and how board approval is separate.",
    )
    (PUBLIC / "llms.txt").write_text(llms)


def patch_guides_hub() -> None:
    path = PUBLIC / "guides" / "index.html"
    html = path.read_text()
    html = html.replace(
        "NYC Kitchen &amp; Bath Permits",
        "NYC Kitchen &amp; Bath Permits and Permit Cost",
    )
    path.write_text(html)


def main() -> None:
    write_area_pages()
    patch_east_hampton()
    patch_westhampton()
    patch_hamptons()
    patch_long_island()
    patch_kitchen()
    patch_permits()
    homepage_cards()
    patch_all_html()
    patch_sitemap_and_llms()
    patch_guides_hub()
    print("done")


if __name__ == "__main__":
    main()
