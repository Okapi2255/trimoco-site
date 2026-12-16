#!/usr/bin/env python3
"""Tag projects with services and areas, show matching projects on service
and area pages, and swap AI marketing photos for real Trimoco project photos.

Idempotent. Reads and writes public HTML plus public/data/project-tags.json
and service/area fields on public/data/projects.json.

Areas are only ones the repo's own copy supports. Uncertain towns stay on
the broadest true area, or unset.
"""
import html as htmlmod
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = ROOT + '/public'
esc = lambda t: htmlmod.escape(t, quote=True)

# service key -> (label, path)
SVC = {
    'bathroom-renovation': ('Bathroom Renovation', '/services/general-contractor/bathroom-renovation/'),
    'kitchen-renovation': ('Kitchen Renovation', '/services/general-contractor/kitchen-renovation/'),
    'full-gut-renovation': ('Full Gut Renovation', '/services/general-contractor/full-gut-renovation/'),
    'tile-installation': ('Tile Installation', '/services/general-contractor/tile-installation/'),
    'flooring-installation': ('Flooring Installation', '/services/general-contractor/flooring-installation/'),
    'interior-painting': ('Interior Painting', '/services/general-contractor/interior-painting/'),
    'residential-remodeling': ('Residential Remodeling', '/services/general-contractor/residential-remodeling/'),
    'co-op-condo-renovation': ('Co-op & Condo Renovation', '/services/general-contractor/co-op-condo-renovation/'),
    'custom-cabinet-installation': ('Custom Cabinet Installation', '/services/carpenter/custom-cabinet-installation/'),
    'drywall-and-framing': ('Drywall & Framing', '/services/carpenter/drywall-and-framing/'),
    'interior-demolition': ('Interior Demolition', '/services/carpenter/interior-demolition/'),
    'trim-and-molding-installation': ('Trim & Molding', '/services/carpenter/trim-and-molding-installation/'),
    'built-in-shelving-installation': ('Built-in Shelving', '/services/carpenter/built-in-shelving-installation/'),
    'bathroom-lighting-installation': ('Bathroom Lighting', '/services/electrician/bathroom-lighting-installation/'),
    'kitchen-lighting-installation': ('Kitchen Lighting', '/services/electrician/kitchen-lighting-installation/'),
    'electrical-wiring-installation': ('Electrical Wiring', '/services/electrician/electrical-wiring-installation/'),
    'plumbing-installation': ('Plumbing Installation', '/services/plumber/plumbing-installation/'),
    'sink-and-faucet-installation': ('Sink & Faucet Installation', '/services/plumber/sink-and-faucet-installation/'),
    'fixture-replacement': ('Fixture Replacement', '/services/plumber/fixture-replacement/'),
    'drain-repair-and-cleaning': ('Drain Repair', '/services/plumber/drain-repair-and-cleaning/'),
}

# First service is the primary one used to pick "More projects".
# areas[0] is the most specific area page the copy supports.
# cover is the existing gallery thumb. photos == 0 means no public photo.
PROJECTS = [
 dict(slug='west-village-marble-kitchen-bathroom-renovation',
  title='West Village, Manhattan: Marble Kitchen and Bathroom Renovation',
  loc='West Village, Manhattan', areas=['manhattan-ny'],
  services=['kitchen-renovation','bathroom-renovation','tile-installation','custom-cabinet-installation','flooring-installation','interior-painting','residential-remodeling','co-op-condo-renovation','sink-and-faucet-installation','bathroom-lighting-installation','kitchen-lighting-installation'],
  cover='/images/projects/thumbs/west-village-kitchen-herringbone-floor.webp',
  alt='Kitchen with cream and wood cabinets, marble counters, stainless steel range, and herringbone wood floor, West Village, Manhattan',
  w=800, h=600, photos=12),
 dict(slug='soho-manhattan-bathroom-walk-in-shower',
  title='SoHo, Manhattan: Apartment Renovation on Wooster Street',
  loc='SoHo, Manhattan', areas=['manhattan-ny'],
  services=['bathroom-renovation','kitchen-renovation','tile-installation','custom-cabinet-installation','built-in-shelving-installation','flooring-installation','drywall-and-framing','electrical-wiring-installation','residential-remodeling','co-op-condo-renovation','sink-and-faucet-installation'],
  cover='/images/projects/thumbs/soho-bathroom-white-tile-glass-shower.webp',
  alt='Modern bathroom with white tile walls, glass shower enclosure, and white vanity, SoHo, Manhattan',
  w=800, h=1067, photos=14),
 dict(slug='upper-west-side-west-end-avenue-kitchen-renovation',
  title='Upper West Side, Manhattan: White Kitchen Renovation on West End Avenue',
  loc='Upper West Side, Manhattan', areas=['manhattan-ny'],
  services=['kitchen-renovation','custom-cabinet-installation','co-op-condo-renovation','kitchen-lighting-installation'],
  cover='/images/projects/thumbs/upper-west-side-kitchen-cream-cabinets-quartz.webp',
  alt='Modern kitchen with cream cabinetry, quartz counters, and recessed lighting, Upper West Side, Manhattan',
  w=800, h=1067, photos=3),
 dict(slug='upper-west-side-contemporary-kitchen-custom-cabinetry',
  title='Upper West Side, Manhattan: Kitchen, Living Area and Staircase Renovation',
  loc='Upper West Side, Manhattan', areas=['manhattan-ny'],
  services=['kitchen-renovation','custom-cabinet-installation','flooring-installation','drywall-and-framing','interior-demolition','kitchen-lighting-installation','residential-remodeling','co-op-condo-renovation'],
  cover='/images/projects/cs/upper-west-side-contemporary-kitchen-custom-cabinetry/t/01.webp',
  alt='Cream shaker kitchen with range hood, brass hardware, gas range and brass pendant lights, Upper West Side, Manhattan',
  w=800, h=787, photos=8),
 dict(slug='90th-street-manhattan-bathroom-tile-renovation',
  title='90th Street, Manhattan: Master Bathroom Tile Renovation',
  loc='90th Street, Manhattan', areas=['manhattan-ny'],
  services=['bathroom-renovation','tile-installation','bathroom-lighting-installation','sink-and-faucet-installation','fixture-replacement','co-op-condo-renovation'],
  cover='/images/projects/thumbs/90th-street-bathroom-hexagon-accent-wall.webp',
  alt='Modern bathroom with gray linear tiles, marble hexagon accent wall, and recessed lighting, 90th Street, Manhattan',
  w=800, h=1067, photos=9,
  question='90th Street is Manhattan. The copy does not say Upper East Side or Upper West Side.'),
 dict(slug='chelsea-manhattan-kitchen-cabinetry-backsplash',
  title='Chelsea, Manhattan: Kitchen Cabinetry and Backsplash Installation',
  loc='Chelsea, Manhattan', areas=['chelsea-manhattan','manhattan-ny'],
  services=['kitchen-renovation','custom-cabinet-installation','tile-installation','co-op-condo-renovation','sink-and-faucet-installation','kitchen-lighting-installation'],
  cover='/images/projects/thumbs/chelsea-kitchen-gray-cabinets-subway-tile.webp',
  alt='Modern kitchen with gray cabinetry, granite counters, and subway tile backsplash, Chelsea, Manhattan',
  w=800, h=974, photos=6),
 dict(slug='chelsea-manhattan-green-kitchen-cabinetry',
  title='Chelsea, Manhattan: Custom Kitchen Cabinetry Installation (Green Cabinets)',
  loc='Chelsea, Manhattan', areas=['chelsea-manhattan','manhattan-ny'],
  services=['kitchen-renovation','custom-cabinet-installation','co-op-condo-renovation'],
  cover='/images/projects/thumbs/chelsea-sage-green-kitchen-cabinets.webp',
  alt='Sage green kitchen cabinets with chrome handles and recessed lighting installed in modern kitchen, Chelsea, Manhattan',
  w=800, h=1067, photos=4),
 dict(slug='manhattan-blue-kitchen-custom-cabinetry',
  title='Chelsea, Manhattan: Blue Flat-Panel Kitchen with Marble Counters',
  loc='Chelsea, Manhattan', areas=['chelsea-manhattan','manhattan-ny'],
  services=['kitchen-renovation','custom-cabinet-installation','tile-installation','co-op-condo-renovation'],
  cover='/images/projects/cs/manhattan-blue-kitchen-custom-cabinetry/t/01.webp',
  alt='Blue flat-panel kitchen with a curved tan island and purple-veined marble counters, Chelsea, Manhattan',
  w=800, h=996, photos=5,
  question='The live project page and case study place this kitchen in Chelsea. The older projects.json neighborhood still says Manhattan, NY.'),
 dict(slug='chelsea-flatiron-kitchen-and-bathroom-renovation',
  title='Chelsea / Flatiron, Manhattan: Kitchen and Bathroom Renovation',
  loc='Chelsea / Flatiron, Manhattan', areas=['chelsea-manhattan','manhattan-ny'],
  services=['kitchen-renovation','bathroom-renovation','tile-installation','custom-cabinet-installation','co-op-condo-renovation'],
  cover='/images/projects/cs/chelsea-flatiron-kitchen-and-bathroom-renovation/t/01.webp',
  alt='Kitchen with light-wood flat-panel cabinets, cooktop, wall oven and tile backsplash, Chelsea / Flatiron, Manhattan',
  w=800, h=589, photos=4),
 dict(slug='chelsea-two-tone-kitchen-marble-bath-skylight-room',
  title='Chelsea, Manhattan: Two-Tone Kitchen, Marble Bath and Skylight Room',
  loc='Chelsea, Manhattan', areas=['chelsea-manhattan','manhattan-ny'],
  services=['kitchen-renovation','bathroom-renovation','tile-installation','custom-cabinet-installation','built-in-shelving-installation','residential-remodeling','co-op-condo-renovation'],
  cover='/images/projects/cs/chelsea-two-tone-kitchen-marble-bath-skylight-room/t/01.webp',
  alt='Two-tone kitchen with dark lower cabinets, white uppers and a range, Chelsea, Manhattan',
  w=800, h=1067, photos=8),
 dict(slug='chelsea-manhattan-bathroom-renovation',
  title='Chelsea, Manhattan: Bathroom Renovation (Framing and Cement Board)',
  loc='Chelsea, Manhattan', areas=['chelsea-manhattan','manhattan-ny'],
  services=['bathroom-renovation','tile-installation','full-gut-renovation','drywall-and-framing','fixture-replacement','co-op-condo-renovation'],
  cover='/images/projects/thumbs/chelsea-bath-finished-01-shower-glass-tile.webp',
  alt='Finished Chelsea apartment bathroom with white subway tile, a glass shower door, a recessed niche, a mosaic accent band, a rain shower head and a handheld sprayer, Chelsea, Manhattan',
  w=540, h=960, photos=7),
 dict(slug='chelsea-bathroom-gut-renovation',
  title='Chelsea, Manhattan: Bathroom Gut Renovation with Basketweave Marble Floor',
  loc='Chelsea, Manhattan', areas=['chelsea-manhattan','manhattan-ny'],
  services=['bathroom-renovation','tile-installation','full-gut-renovation','interior-demolition','co-op-condo-renovation'],
  cover='/images/projects/cs/chelsea-bathroom-gut-renovation/t/01.webp',
  alt='Basketweave marble tile floor and a floating white vanity, Chelsea, Manhattan',
  w=800, h=1067, photos=4),
 dict(slug='chelsea-bathroom-and-terrace-renovation',
  title='Chelsea, Manhattan: Herringbone Bathroom, Steel Doors and Terrace Work',
  loc='Chelsea, Manhattan', areas=['chelsea-manhattan','manhattan-ny'],
  services=['bathroom-renovation','tile-installation','plumbing-installation','drain-repair-and-cleaning','full-gut-renovation','interior-demolition','drywall-and-framing','fixture-replacement','co-op-condo-renovation'],
  cover='/images/projects/cs/chelsea-bathroom-and-terrace-renovation/t/01.webp',
  alt='Glass shower enclosure with dual rain shower heads and a recessed niche, Chelsea, Manhattan',
  w=800, h=600, photos=12),
 dict(slug='chelsea-manhattan-double-closet-doors',
  title='Chelsea, Manhattan: Double Closet Door Installation',
  loc='Chelsea, Manhattan', areas=['chelsea-manhattan','manhattan-ny'],
  services=['trim-and-molding-installation'],
  cover='/images/projects/thumbs/chelsea-white-double-closet-doors.webp',
  alt='White double closet doors with recessed panels and chrome handles, Chelsea, Manhattan',
  w=800, h=1067, photos=1),
 dict(slug='chelsea-manhattan-radiator-cover',
  title='Chelsea, Manhattan: Custom Radiator Cover and New Window Sill',
  loc='Chelsea, Manhattan', areas=['chelsea-manhattan','manhattan-ny'],
  services=['trim-and-molding-installation'],
  cover=None, alt='', w=0, h=0, photos=0),
 dict(slug='midtown-bathroom-and-kitchen-renovation',
  title='Midtown, Manhattan: Marble-Look Shower with Blue Mosaic Floor and Kitchen',
  loc='Midtown, Manhattan', areas=['manhattan-ny'],
  services=['bathroom-renovation','kitchen-renovation','tile-installation','full-gut-renovation','interior-demolition','fixture-replacement','co-op-condo-renovation'],
  cover='/images/projects/cs/midtown-bathroom-and-kitchen-renovation/t/01.webp',
  alt='Nearly finished shower with a blue penny-tile accent panel and a blue penny-tile floor, Midtown, Manhattan',
  w=800, h=1067, photos=6),
 dict(slug='43rd-street-manhattan-kitchen-renovation',
  title='43rd Street, Manhattan: Kitchen Renovation',
  loc='43rd Street, Manhattan', areas=['manhattan-ny'],
  services=['kitchen-renovation','custom-cabinet-installation','tile-installation','plumbing-installation','sink-and-faucet-installation','kitchen-lighting-installation'],
  cover='/images/projects/cs/43rd-street-manhattan-kitchen-renovation/t/01.webp',
  alt='White kitchen with a marble-look quartz peninsula, stainless steel range and microwave, 43rd Street, Manhattan',
  w=800, h=774, photos=4,
  question='43rd Street is Manhattan. The copy does not name the neighborhood.'),
 dict(slug='manhattan-marble-look-bathroom-renovation',
  title='Manhattan: Marble-Look Bathroom Renovation',
  loc='Manhattan', areas=['manhattan-ny'],
  services=['bathroom-renovation','tile-installation','fixture-replacement'],
  cover='/images/projects/cs/manhattan-marble-look-bathroom-renovation/t/01.webp',
  alt='Shower in large-format marble-look tile with a rain shower head and handheld shower, Manhattan',
  w=800, h=1067, photos=4,
  question='The copy says Manhattan and does not name a neighborhood.'),
 dict(slug='astoria-queens-bathroom-renovation',
  title='Astoria, Queens: Complete Bathroom Renovation',
  loc='Astoria, Queens', areas=['queens-ny'],
  services=['bathroom-renovation','tile-installation','bathroom-lighting-installation','sink-and-faucet-installation','fixture-replacement'],
  cover='/images/projects/thumbs/astoria-bathroom-subway-tile-floor-wood-vanity.webp',
  alt='Newly renovated bathroom with white subway tile floor, chrome fixtures, and dark wood vanity, Astoria, Queens',
  w=800, h=1067, photos=3),
 dict(slug='lindenhurst-ny-modern-kitchen-custom-cabinetry',
  title='Lindenhurst, NY: Modern Kitchen Renovation with Custom Cabinetry',
  loc='Lindenhurst, NY', areas=['long-island-ny'],
  services=['kitchen-renovation','custom-cabinet-installation','tile-installation','flooring-installation','kitchen-lighting-installation','sink-and-faucet-installation'],
  cover='/images/projects/thumbs/lindenhurst-kitchen-white-cabinets-marble-island.webp',
  alt='Modern kitchen with white cabinets, marble island, stainless steel appliances, and pendant lights, Lindenhurst, NY',
  w=800, h=450, photos=2),
 dict(slug='long-island-white-kitchen-waterfall-island',
  title='Long Island, NY: White Kitchen with Waterfall Island',
  loc='Long Island, NY', areas=['long-island-ny'],
  services=['kitchen-renovation','custom-cabinet-installation','trim-and-molding-installation','kitchen-lighting-installation','flooring-installation'],
  cover='/images/projects/cs/long-island-white-kitchen-waterfall-island/t/01.webp',
  alt='White kitchen with a waterfall-edge island, glass-front cabinets and pendant lights, Long Island, NY',
  w=800, h=1067, photos=7,
  question='The copy says Long Island and does not name a town.'),
 dict(slug='long-island-interior-painting',
  title='Long Island, NY: Interior Painting and Trim',
  loc='Long Island, NY', areas=['long-island-ny'],
  services=['interior-painting','trim-and-molding-installation'],
  cover='/images/projects/cs/long-island-interior-painting/t/01.webp',
  alt='White wall with gold-colored panel molding and a painted door, Long Island, NY',
  w=800, h=1067, photos=3,
  question='The copy says Long Island and does not name a town.'),
 dict(slug='hamptons-basement-finish',
  title='Hamptons, NY: Full Basement Finish',
  loc='Hamptons, NY', areas=['hamptons'],
  services=['residential-remodeling','drywall-and-framing','flooring-installation'],
  cover='/images/projects/cs/hamptons-basement-finish/t/01.webp',
  alt='Finished basement with recessed lighting, carpet, double doors and a mirror wall with a ballet barre, Hamptons, NY',
  w=800, h=600, photos=8,
  question='The copy says Hamptons, NY and does not name East Hampton, Westhampton, or another town.'),
 dict(slug='kitchen-cabinet-painting-navy',
  title='Kitchen Cabinet Painting: Cream Cabinets to Deep Navy',
  loc=None, areas=[],
  services=['interior-painting'],
  cover='/images/projects/cs/kitchen-cabinet-painting-navy/t/01.webp',
  alt='Kitchen with cabinets and open shelving painted deep navy beside a brick pier and a stainless steel refrigerator',
  w=800, h=1067, photos=5,
  question='No town is given for the navy cabinet painting.'),
]

BY = {p['slug']: p for p in PROJECTS}

# AI file -> replacement. alt None means a CSS background only.
# Applied on every HTML page unless a page is listed in KEEP_ON.
SWAP = {
 '/images/services/bathroom-renovation.webp': (
    '/images/projects/chelsea-bath-finished-01-shower-glass-tile.webp',
    'Finished Chelsea apartment bathroom with white subway tile, a glass shower door, a recessed niche, a mosaic accent band, a rain shower head and a handheld sprayer, Chelsea, Manhattan'),
 '/images/services/kitchen-renovation.webp': (
    '/images/projects/west-village-kitchen-herringbone-floor.webp',
    'Kitchen with cream and wood cabinets, marble counters, stainless steel range, and herringbone wood floor, West Village, Manhattan'),
 '/images/services/full-gut-renovation.webp': (
    '/images/projects/cs/chelsea-bathroom-gut-renovation/02.webp',
    'Bathroom walls stripped back to the studs during demolition, Chelsea, Manhattan'),
 '/images/services/residential-remodeling.webp': (
    '/images/projects/west-village-living-room-hardwood-floor.webp',
    'Renovated living room with painted walls, hardwood flooring, mounted TV, and window blinds, West Village, Manhattan'),
 '/images/services/custom-cabinet-installation.webp': (
    '/images/projects/chelsea-sage-green-kitchen-cabinets.webp',
    'Sage green kitchen cabinets with chrome handles and recessed lighting installed in modern kitchen, Chelsea, Manhattan'),
 '/images/services/drywall-and-framing.webp': (
    '/images/projects/chelsea-drywall-metal-ceiling-framing.webp',
    'Drywall installation in progress with metal ceiling framing and window openings, Chelsea, Manhattan'),
 '/images/services/interior-demolition.webp': (
    '/images/projects/cs/chelsea-bathroom-gut-renovation/03.webp',
    'Shower area stripped to the studs and old tile during demolition, Chelsea, Manhattan'),
 '/images/services/trim-and-molding-installation.webp': (
    '/images/projects/cs/long-island-interior-painting/01.webp',
    'White wall with gold-colored panel molding and a painted door, Long Island, NY'),
 '/images/services/built-in-shelving-installation.webp': (
    '/images/projects/soho-built-in-shelving-fireplace-insert.webp',
    'White built-in shelving unit with fireplace insert in modern interior, SoHo, Manhattan'),
 '/images/services/bathroom-lighting-installation.webp': (
    '/images/projects/west-village-bathroom-marble-vanity-mirror.webp',
    'Bathroom vanity with marble countertop, three-bulb lighting fixture, and framed mirror, West Village, Manhattan'),
 '/images/services/plumbing-installation.webp': (
    '/images/projects/cs/43rd-street-manhattan-kitchen-renovation/04.webp',
    'New copper water supply with shutoff valves and pressure-reducing valves beside an old cast iron stack, 43rd Street, Manhattan'),
 '/images/services/sink-and-faucet-installation.webp': (
    '/images/projects/chelsea-kitchen-extra-02-sink-window.webp',
    'Undermount sink, gas range and a stained glass window above a granite counter and gray tile backsplash, Chelsea, Manhattan'),
 '/images/services/fixture-replacement.webp': (
    '/images/projects/chelsea-bath-finished-02-vanity-mirror-faucet.webp',
    'Finished Chelsea apartment bathroom vanity with a chrome faucet, a marble-look mosaic band and a frameless mirror reflecting the glass shower, Chelsea, Manhattan'),
 '/images/services/drain-repair-and-cleaning.webp': (
    '/images/projects/cs/chelsea-bathroom-and-terrace-renovation/10.webp',
    'New black no-hub drain and vent lines with copper supply lines roughed in inside a wood-framed wall, Chelsea, Manhattan'),
 '/images/service-areas/long-island-ny.webp': (
    '/images/projects/lindenhurst-kitchen-white-cabinets-marble-island.webp',
    'Modern kitchen with white cabinets, marble island, stainless steel appliances, and pendant lights, Lindenhurst, NY'),
 '/images/service-areas/long-island-ny-secondary.webp': (
    '/images/projects/cs/long-island-white-kitchen-waterfall-island/01.webp',
    'White kitchen with a waterfall-edge island, glass-front cabinets and pendant lights, Long Island, NY'),
 '/images/service-areas/queens-ny.webp': (
    '/images/projects/astoria-bathroom-subway-tile-floor-wood-vanity.webp',
    'Newly renovated bathroom with white subway tile floor, chrome fixtures, and dark wood vanity, Astoria, Queens'),
 '/images/service-areas/queens-ny-secondary.webp': (
    '/images/projects/ast-extra-02-subway-vanity.webp',
    'Walnut vanity with a marble-look counter, medicine cabinet and globe lights in a white subway-tile bathroom with a penny-tile floor, Astoria, Queens'),
 '/images/service-areas/manhattan-ny-secondary.webp': (
    '/images/projects/90th-street-bathroom-glass-shower-linear-tile.webp',
    'Modern bathroom with frameless glass shower, linear tile walls, and marble accents, 90th Street, Manhattan'),
 '/images/categories/general-contractor.webp': (
    '/images/projects/west-village-kitchen-herringbone-floor.webp',
    'Kitchen with cream and wood cabinets, marble counters, stainless steel range, and herringbone wood floor, West Village, Manhattan'),
 '/images/categories/plumber.webp': (
    '/images/projects/cs/43rd-street-manhattan-kitchen-renovation/04.webp',
    'New copper water supply with shutoff valves and pressure-reducing valves beside an old cast iron stack, 43rd Street, Manhattan'),
 '/images/hero-bg.webp': (
    '/images/hero-kitchen.webp',
    None),
}

# Per-page swaps where the same AI file must stay on a page we cannot honestly retitle.
PAGE_SWAP = {
 '/areas/hamptons/index.html': {
    '/images/service-areas/east-hamptons-ny.webp': (
        '/images/projects/cs/hamptons-basement-finish/01.webp',
        'Finished basement with recessed lighting, carpet, double doors and a mirror wall with a ballet barre, Hamptons, NY'),
    '/images/service-areas/west-hamptons-ny-secondary.webp': (
        '/images/projects/cs/hamptons-basement-finish/02.webp',
        'Mirror wall with a ballet barre in the finished basement, Hamptons, NY'),
 },
 '/index.html': {
    '/images/service-areas/west-hamptons-ny.webp': (
        '/images/projects/cs/hamptons-basement-finish/01.webp',
        'Finished basement with recessed lighting, carpet, double doors and a mirror wall with a ballet barre, Hamptons, NY'),
 },
}

# AI files that stay, with a TODO, because no fitting real photo exists.
KEEP_TODO = [
 '/images/services/custom-home-construction.webp',
 '/images/services/outlet-and-switch-installation.webp',
 '/images/about-team.webp',
 '/images/service-areas/bronx-ny.webp',
 '/images/service-areas/bronx-ny-secondary.webp',
 '/images/service-areas/brooklyn-ny.webp',
 '/images/service-areas/brooklyn-ny-secondary.webp',
 '/images/service-areas/east-hamptons-ny.webp',
 '/images/service-areas/east-hamptons-ny-secondary.webp',
 '/images/service-areas/west-hamptons-ny.webp',
 '/images/service-areas/west-hamptons-ny-secondary.webp',
]
TODO = '<!-- TODO: needs real Trimoco photo -->'

# The 29 audit images: 16 service heroes + 13 area photos.
AUDIT_29 = [
 '/images/services/bathroom-renovation.webp',
 '/images/services/kitchen-renovation.webp',
 '/images/services/full-gut-renovation.webp',
 '/images/services/custom-home-construction.webp',
 '/images/services/residential-remodeling.webp',
 '/images/services/custom-cabinet-installation.webp',
 '/images/services/drywall-and-framing.webp',
 '/images/services/interior-demolition.webp',
 '/images/services/trim-and-molding-installation.webp',
 '/images/services/built-in-shelving-installation.webp',
 '/images/services/bathroom-lighting-installation.webp',
 '/images/services/outlet-and-switch-installation.webp',
 '/images/services/plumbing-installation.webp',
 '/images/services/sink-and-faucet-installation.webp',
 '/images/services/fixture-replacement.webp',
 '/images/services/drain-repair-and-cleaning.webp',
 '/images/service-areas/bronx-ny.webp',
 '/images/service-areas/bronx-ny-secondary.webp',
 '/images/service-areas/brooklyn-ny.webp',
 '/images/service-areas/brooklyn-ny-secondary.webp',
 '/images/service-areas/east-hamptons-ny.webp',
 '/images/service-areas/east-hamptons-ny-secondary.webp',
 '/images/service-areas/long-island-ny.webp',
 '/images/service-areas/long-island-ny-secondary.webp',
 '/images/service-areas/manhattan-ny-secondary.webp',
 '/images/service-areas/queens-ny.webp',
 '/images/service-areas/queens-ny-secondary.webp',
 '/images/service-areas/west-hamptons-ny.webp',
 '/images/service-areas/west-hamptons-ny-secondary.webp',
]

CAT_SERVICES = {
 'electrician': ['bathroom-lighting-installation','kitchen-lighting-installation','electrical-wiring-installation'],
 'carpenter': ['custom-cabinet-installation','drywall-and-framing','interior-demolition','trim-and-molding-installation','built-in-shelving-installation'],
 'plumber': ['plumbing-installation','sink-and-faucet-installation','fixture-replacement','drain-repair-and-cleaning'],
}

AREA_H2 = {
 'manhattan-ny': 'More Manhattan projects',
 'chelsea-manhattan': 'Chelsea projects',
 'queens-ny': 'Queens projects',
 'brooklyn-ny': 'Brooklyn projects',
 'bronx-ny': 'Bronx projects',
 'long-island-ny': 'Recent projects on Long Island',
 'hamptons': 'Recent Hamptons projects',
 'east-hampton': 'East Hampton projects',
 'westhampton': 'Westhampton projects',
}
AREA_EMPTY = {
 'brooklyn-ny': 'Brooklyn',
 'bronx-ny': 'the Bronx',
 'east-hampton': 'East Hampton',
 'westhampton': 'Westhampton',
}
# Keep jobs that were already on the Manhattan page, then add ones that were missing.
MANHATTAN_NEXT = [
 '43rd-street-manhattan-kitchen-renovation',
 'midtown-bathroom-and-kitchen-renovation',
 'chelsea-bathroom-and-terrace-renovation',
 'manhattan-marble-look-bathroom-renovation',
 'upper-west-side-contemporary-kitchen-custom-cabinetry',
 'chelsea-manhattan-kitchen-cabinetry-backsplash',
 'chelsea-manhattan-bathroom-renovation',
 'chelsea-flatiron-kitchen-and-bathroom-renovation',
 'chelsea-bathroom-gut-renovation',
 'chelsea-two-tone-kitchen-marble-bath-skylight-room',
 'chelsea-manhattan-double-closet-doors',
]


def short_title(p):
    t = p['title']
    return t.split(': ', 1)[1] if ': ' in t else t


def full_of(thumb):
    if not thumb:
        return None
    if '/thumbs/' in thumb:
        return thumb.replace('/thumbs/', '/')
    if '/t/' in thumb:
        return thumb.replace('/t/', '/')
    return thumb


# Card photo when the project's cover is a different room than the service.
PHOTO = {
 ('soho-manhattan-bathroom-walk-in-shower', 'kitchen-renovation'): (
    '/images/projects/thumbs/soho-kitchen-white-cabinets-waterfall-island.webp',
    'Modern kitchen with white cabinets, marble waterfall island, and stainless steel refrigerator, SoHo, Manhattan'),
 ('west-village-marble-kitchen-bathroom-renovation', 'bathroom-renovation'): (
    '/images/projects/thumbs/west-village-marble-bathroom-vanity.webp',
    'Marble bathroom with veined tile walls, vanity, mirror, and modern fixtures, West Village, Manhattan'),
 ('chelsea-two-tone-kitchen-marble-bath-skylight-room', 'bathroom-renovation'): (
    '/images/projects/cs/chelsea-two-tone-kitchen-marble-bath-skylight-room/t/03.webp',
    'Marble bathroom with a glass shower, rain head and handheld shower, Chelsea, Manhattan'),
 ('midtown-bathroom-and-kitchen-renovation', 'kitchen-renovation'): (
    '/images/projects/cs/midtown-bathroom-and-kitchen-renovation/t/04.webp',
    'Kitchen with white cabinets and a peninsula with a stone-look countertop, Midtown, Manhattan'),
 ('chelsea-flatiron-kitchen-and-bathroom-renovation', 'bathroom-renovation'): (
    '/images/projects/cs/chelsea-flatiron-kitchen-and-bathroom-renovation/t/03.webp',
    'Bathroom with a walk-in shower in small mosaic tile and mirrored cabinets, Chelsea / Flatiron, Manhattan'),
}


def service_card(p, service=None):
    src, alt, w, h = p['cover'], p['alt'], p['w'], p['h']
    override = PHOTO.get((p['slug'], service)) if service else None
    if override and os.path.exists(PUB + override[0]):
        src, alt = override
        try:
            from PIL import Image
            w, h = Image.open(PUB + src).size
        except Exception:
            pass
    loc = f'<span class="text-xs text-text-muted">{esc(p["loc"])}</span>' if p['loc'] else ''
    badge = f'<span class="proj-badge">{p["photos"]} photo{"s" if p["photos"]!=1 else ""}</span>' if p['photos'] else ''
    return (
      f'<a href="/projects/{p["slug"]}/" class="card group flex flex-col no-underline overflow-hidden">'
      f'<div class="relative aspect-[4/3] overflow-hidden">'
      f'<img src="{src}" alt="{esc(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async" class="h-full w-full object-cover transition-transform duration-500 group-hover:scale-[1.04]">'
      f'{badge}</div>'
      f'<div class="px-4 py-3 flex flex-col gap-1">{loc}'
      f'<span class="text-[0.9375rem] font-semibold text-text leading-snug group-hover:text-accent">{esc(short_title(p))}</span>'
      f'</div></a>'
    )


def area_article(p):
    loc = p['loc'] or 'Trimoco project'
    n = p['photos']
    badge = f'{n} photo{"s" if n!=1 else ""}'
    full = full_of(p['cover'])
    srcset = ''
    if full and full != p['cover'] and os.path.exists(PUB + full):
        srcset = f' srcset="{p["cover"]} {p["w"]}w, {full} {p["w"]}w" sizes="(max-width: 640px) 92vw, 400px"'
    return (
      f'<article class="flex flex-col"> <div class="relative aspect-[3/4] rounded-xl overflow-hidden"> '
      f'<img src="{p["cover"]}"{srcset} alt="{esc(p["alt"])}" width="{p["w"]}" height="{p["h"]}" loading="lazy" decoding="async" class="w-full h-full object-cover object-center">'
      f'<a href="/projects/{p["slug"]}/" class="proj-link" aria-label="View project photos: {esc(p["title"])}"></a>'
      f'<span class="proj-badge">{badge}</span> '
      f'<span class="absolute top-3 left-3 max-w-[calc(100%-1.5rem)] truncate py-1 px-2.5 text-[0.6875rem] font-semibold rounded-full pointer-events-none bg-accent-light text-accent"> {esc(loc)} </span> '
      f'</div> </article>'
    )


def more_card(p):
    n = p['photos']
    return (
      f'<a href="/projects/{p["slug"]}/" class="block no-underline group">'
      f'<div class="relative rounded-xl overflow-hidden aspect-[4/3]">'
      f'<img class="w-full h-full object-cover" src="{p["cover"]}" alt="{esc(p["alt"])}" width="{p["w"]}" height="{p["h"]}" loading="lazy" decoding="async">'
      f'<span class="proj-badge">{n} photo{"s" if n!=1 else ""}</span></div>'
      f'<p class="mt-2 font-semibold text-text group-hover:text-accent">{esc(p["title"])}</p></a>'
    )


def with_cover(projects):
    return [p for p in projects if p.get('cover') and os.path.exists(PUB + p['cover'])]


def pick_service(key, n=6):
    hits = with_cover([p for p in PROJECTS if key in p['services']])
    hits.sort(key=lambda p: (-p['photos'], p['slug']))
    if len(hits) <= n:
        return hits
    picked, seen = [], set()
    for p in hits:
        a = p['areas'][0] if p['areas'] else ''
        if a in seen:
            continue
        picked.append(p)
        seen.add(a)
        if len(picked) == n:
            return picked
    for p in hits:
        if p not in picked:
            picked.append(p)
        if len(picked) == n:
            break
    return picked


def pick_category(keys, n=6):
    hits = with_cover([p for p in PROJECTS if set(keys) & set(p['services'])])
    hits.sort(key=lambda p: (-len(set(keys) & set(p['services'])), -p['photos'], p['slug']))
    # diversify by primary service
    picked, seen = [], set()
    for p in hits:
        prim = next((s for s in p['services'] if s in keys), '')
        if prim in seen:
            continue
        picked.append(p)
        seen.add(prim)
        if len(picked) == n:
            return picked
    for p in hits:
        if p not in picked:
            picked.append(p)
        if len(picked) == n:
            break
    return picked


def related(slug, n=6):
    """Same primary service first. Remaining slots rotate so one set of jobs is not on every page."""
    me = BY[slug]
    primary = me['services'][0] if me['services'] else None
    mine = set(me['services'])
    my_areas = set(me['areas'])
    pool = with_cover([p for p in PROJECTS if p['slug'] != slug])
    same = [p for p in pool if primary and primary in p['services']]
    same.sort(key=lambda p: (-len(mine & set(p['services'])), -p['photos'], p['slug']))
    rest = [p for p in pool if p not in same]
    rest.sort(key=lambda p: (0 if my_areas & set(p['areas']) else 1, p['slug']))
    if rest:
        idx = 0
        for i, p in enumerate(rest):
            if p['slug'] > slug:
                idx = i
                break
        rest = rest[idx:] + rest[:idx]
    return (same + rest)[:n]


def for_area(area, n=6, exclude=()):
    hits = with_cover([p for p in PROJECTS if area in p['areas'] and p['slug'] not in exclude])
    if area == 'manhattan-ny':
        order = {s: i for i, s in enumerate(MANHATTAN_NEXT)}
        hits.sort(key=lambda p: (order.get(p['slug'], 100), p['slug']))
    return hits[:n]


def replace_div_inner(html, open_at, inner):
    """open_at points at the '<' of a <div. Replace that div's children."""
    gt = html.find('>', open_at)
    if gt < 0 or not html.startswith('<div', open_at):
        raise ValueError('not a div')
    depth, i = 1, gt + 1
    while i < len(html) and depth:
        if html.startswith('<div', i):
            depth += 1
        elif html.startswith('</div>', i):
            depth -= 1
            if depth == 0:
                return html[:gt+1] + inner + html[i:]
        i += 1
    raise ValueError('unbalanced div')


def services_line(p):
    links = ' · '.join(
        f'<a href="{SVC[s][1]}" class="underline underline-offset-2 hover:text-accent-light">{esc(SVC[s][0])}</a>'
        for s in p['services']
    )
    return f'<p class="text-sm text-text-on-dark-muted mb-4 max-w-[65ch]" data-project-services="1">Services on this project: {links}</p>'


def link_location(block, p):
    if not p['loc'] or not p['areas'] or 'href="/areas/' in block:
        return block
    if p['loc'] not in block:
        return block
    href = '/areas/%s/' % p['areas'][0]
    link = f'<a href="{href}" class="text-text-on-dark-muted hover:text-accent-light no-underline">{esc(p["loc"])}</a>'
    return block.replace(p['loc'], link, 1)


def patch_project_page(slug):
    path = f'{PUB}/projects/{slug}/index.html'
    s = open(path).read()
    p = BY[slug]
    # location line: first hero meta paragraph
    m = re.search(r'<p class="flex items-center gap-1\.5 text-sm text-text-on-dark-muted mb-4">.*?</p>', s, re.S)
    if not m:
        raise SystemExit('no location line on ' + slug)
    new_p = link_location(m.group(0), p)
    s = s[:m.start()] + new_p + s[m.end():]
    line = services_line(p)
    if 'data-project-services="1"' in s:
        s = re.sub(r'<p class="text-sm text-text-on-dark-muted mb-4 max-w-\[65ch\]" data-project-services="1">.*?</p>',
                   line, s, count=1, flags=re.S)
    else:
        m = re.search(r'<p class="flex items-center gap-1\.5 text-sm text-text-on-dark-muted mb-4">.*?</p>', s, re.S)
        s = s[:m.end()] + line + s[m.end():]
    # More projects
    h = s.find('>More projects</h2>')
    if h < 0:
        raise SystemExit('no More projects on ' + slug)
    g = s.find('<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">', h)
    if g < 0:
        raise SystemExit('no more grid on ' + slug)
    cards = ''.join(more_card(o) for o in related(slug))
    s = replace_div_inner(s, g, cards)
    open(path, 'w').write(s)


def svc_section(label, projects, service=None, heading_id='svc-projects-heading'):
    cards = ''.join(service_card(p, service) for p in projects)
    return (
      f'<section class="section-pad bg-surface" data-svc-projects="1" aria-labelledby="{heading_id}">'
      f'<div class="container-site"><span class="section-label">Our work</span>'
      f'<h2 id="{heading_id}" class="font-heading text-[clamp(1.75rem,_4vw,_2.5rem)] font-bold mb-3">{esc(label)}</h2>'
      f'<span class="accent-bar"></span>'
      f'<p class="text-sm text-text-muted mt-6 mb-4">Photos from our project gallery. '
      f'<a href="/projects/" class="text-accent underline underline-offset-2">See all projects</a></p>'
      f'<div class="grid grid-cols-2 lg:grid-cols-3 gap-4" data-svc-projects="1">{cards}</div>'
      f'</div></section>'
    )


def upsert_service_block(s, label, projects, service=None):
    if not projects:
        return s
    block = svc_section(label, projects, service)
    if 'data-svc-projects="1"' in s:
        # replace the marked grid's parent section by rewriting the grid only
        g = s.find('<div class="grid grid-cols-2 lg:grid-cols-3 gap-4" data-svc-projects="1">')
        if g < 0:
            # older marked grid class
            g = s.find('data-svc-projects="1"')
            g = s.rfind('<div', 0, g)
        cards = ''.join(service_card(p, service) for p in projects)
        return replace_div_inner(s, g, cards)
    # existing guide block titled Recent projects
    marker = '>Recent projects</h3>'
    if marker in s:
        h = s.find(marker)
        g = s.find('<div class="grid', h)
        cards = ''.join(service_card(p, service) for p in projects)
        # retag the opening div
        gt = s.find('>', g)
        s = s[:g] + '<div class="grid grid-cols-2 lg:grid-cols-3 gap-4" data-svc-projects="1">' + s[gt+1:]
        g = s.find('<div class="grid grid-cols-2 lg:grid-cols-3 gap-4" data-svc-projects="1">', h)
        return replace_div_inner(s, g, cards)
    faq = s.find('<!-- FAQ for this service -->')
    if faq < 0:
        faq = s.find('<section class="section-pad" id="faq"')
    if faq < 0:
        raise SystemExit('no faq anchor')
    return s[:faq] + block + s[faq:]


def patch_service_pages():
    for key, (label, path) in SVC.items():
        fn = PUB + path + 'index.html'
        s = open(fn).read()
        s = upsert_service_block(s, f'Recent {label} projects', pick_service(key), key)
        open(fn, 'w').write(s)
    for cat, keys in CAT_SERVICES.items():
        fn = f'{PUB}/services/{cat}/index.html'
        s = open(fn).read()
        label = {'electrician': 'Electrician', 'carpenter': 'Carpenter', 'plumber': 'Plumber'}[cat]
        s = upsert_service_block(s, f'Recent {label} projects', pick_category(keys))
        open(fn, 'w').write(s)


def section_bounds(s, heading_id):
    i = s.find(f'id="{heading_id}"')
    if i < 0:
        return None
    a = s.rfind('<section', 0, i)
    b = s.find('</section>', i)
    return a, b + len('</section>')


def strip_disallowed_cards(section, allowed):
    def article_repl(m):
        slug = re.search(r'/projects/([^"/]+)/', m.group(0))
        if slug and slug.group(1) not in allowed:
            return ''
        return m.group(0)
    section = re.sub(r'<article\b.*?</article>', article_repl, section, flags=re.S)
    def a_repl(m):
        tag = m.group(0)
        if 'class="flex flex-col' not in tag and 'class="card ' not in tag:
            return tag
        slug = re.search(r'/projects/([^"/]+)/', tag)
        if slug and slug.group(1) not in allowed:
            return ''
        return tag
    section = re.sub(r'<a\b[^>]*href="/projects/[^"]+"[^>]*>.*?</a>', a_repl, section, flags=re.S)
    return section


def empty_note(place):
    return (f'<p class="text-base text-text-secondary m-0 max-w-[62ch]">Project photos from {esc(place)} are not in the gallery yet. '
            f'<a href="/projects/" class="text-accent underline underline-offset-2">See all projects</a>.</p>')


def replace_area_bottom(s, area):
    bounds = section_bounds(s, 'area-projects-heading')
    if not bounds:
        return s
    a, b = bounds
    sec = s[a:b]
    # local section slugs, so the bottom strip does not repeat them
    local = ''
    lb = section_bounds(s, 'local-projects-heading')
    if lb:
        local = s[lb[0]:lb[1]]
    exclude = set(re.findall(r'/projects/([^"/]+)/', local))
    projects = for_area(area, 6, exclude)
    # retitle
    sec = re.sub(
        r'(<h2 id="area-projects-heading"[^>]*>)\s*.*?\s*(</h2>)',
        lambda m: m.group(1) + AREA_H2[area] + m.group(2),
        sec, count=1, flags=re.S)
    g = sec.find('<div class="grid')
    if g < 0:
        raise SystemExit('no grid on ' + area)
    if projects:
        inner = ''.join(area_article(p) for p in projects)
    else:
        inner = empty_note(AREA_EMPTY.get(area, area))
    sec = replace_div_inner(sec, g, inner)
    return s[:a] + sec + s[b:]


def filter_heading(s, heading_id, allowed, place=None):
    bounds = section_bounds(s, heading_id)
    if not bounds:
        return s
    a, b = bounds
    sec = strip_disallowed_cards(s[a:b], allowed)
    if place and not re.search(r'href="/projects/[^"]+/"', sec):
        g = sec.find('<div class="grid')
        if g >= 0 and '<img' not in sec[g:sec.find('</div>', g)+6]:
            # grid may contain nested divs; only fill it when no photo remains
            if '<img' not in sec[g:]:
                sec = replace_div_inner(sec, g, empty_note(place))
    return s[:a] + sec + s[b:]


def patch_area_pages():
    for area in AREA_H2:
        fn = f'{PUB}/areas/{area}/index.html'
        if not os.path.exists(fn):
            continue
        s = open(fn).read()
        if 'id="area-projects-heading"' in s:
            s = replace_area_bottom(s, area)
        open(fn, 'w').write(s)
    # Hamptons hub: photo grids may only show the Hamptons basement.
    # East Hampton and Westhampton: no project is confirmed in those towns.
    for area, allowed in (
        ('hamptons', {'hamptons-basement-finish'}),
        ('east-hampton', set()),
        ('westhampton', set()),
    ):
        fn = f'{PUB}/areas/{area}/index.html'
        s = open(fn).read()
        place = {'east-hampton': 'East Hampton', 'westhampton': 'Westhampton'}.get(area)
        for hid in ('hw-heading', 'eh-kitchen-heading', 'area-projects-heading'):
            s = filter_heading(s, hid, allowed, place if hid != 'area-projects-heading' else None)
        if area == 'east-hampton':
            s = s.replace(
                'These are real Trimoco projects, labeled with where they were done. Browse the galleries to see the kitchens, baths, tile and millwork we build, then call us about your East Hampton home.',
                'Project photos from East Hampton are not in the gallery yet. Browse the full project gallery to see the kitchens, baths, tile and millwork we build, then call us about your East Hampton home.',
            )
        if area == 'westhampton':
            s = s.replace(
                'These are real Trimoco projects, labeled with where they were done. Browse the galleries to see the kitchens, baths, tile and millwork we build, then call us about your Westhampton home.',
                'Project photos from Westhampton are not in the gallery yet. Browse the full project gallery to see the kitchens, baths, tile and millwork we build, then call us about your Westhampton home.',
            )
            s = s.replace(
                'These are real Trimoco projects, labeled with where they were done.',
                'Project photos from Westhampton are not in the gallery yet.',
            )
        open(fn, 'w').write(s)
    # Chelsea editorial page: add the Chelsea jobs it does not already show.
    fn = f'{PUB}/areas/chelsea-manhattan/index.html'
    s = open(fn).read()
    shown = set(re.findall(r'/projects/([^"/]+)/', s))
    extra = with_cover([p for p in PROJECTS if 'chelsea-manhattan' in p['areas'] and p['slug'] not in shown])[:6]
    block = (
      '<section class="section-pad bg-surface" data-chelsea-more="1" aria-labelledby="chelsea-more-heading">'
      '<div class="container-site"><span class="section-label">More from Chelsea</span>'
      '<h2 id="chelsea-more-heading" class="font-heading text-[clamp(1.75rem,_4vw,_2.5rem)] font-bold mb-3">More Chelsea projects</h2>'
      '<span class="accent-bar"></span>'
      '<p class="text-sm text-text-muted mt-6 mb-4">More apartment work in Chelsea. '
      '<a href="/projects/" class="text-accent underline underline-offset-2">See all projects</a></p>'
      f'<div class="grid grid-cols-2 lg:grid-cols-3 gap-4">{"".join(service_card(p) for p in extra)}</div>'
      '</div></section>'
    )
    if 'data-chelsea-more="1"' in s:
        pass
    else:
        i = s.find('id="faq-heading"')
        a = s.rfind('<section', 0, i)
        s = s[:a] + block + s[a:]
    open(fn, 'w').write(s)


def retag_imgs(s, src, alt):
    if not alt:
        return s
    def repl(m):
        tag = m.group(0)
        if f'src="{src}"' not in tag:
            return tag
        if 'alt="' in tag:
            tag = re.sub(r'alt="[^"]*"', f'alt="{esc(alt)}"', tag, count=1)
        else:
            tag = tag[:-1] + f' alt="{esc(alt)}">'
        if 'title="' in tag:
            tag = re.sub(r'title="[^"]*"', f'title="{esc(alt)}"', tag, count=1)
        return tag
    return re.sub(r'<img\b[^>]*>', repl, s)


def apply_swaps_to(s, mapping):
    for old, (new, alt) in mapping.items():
        if old not in s:
            continue
        if not os.path.exists(PUB + new):
            raise SystemExit('missing replacement ' + new)
        s = s.replace(old, new)
        s = retag_imgs(s, new, alt)
    return s


def mark_todo(s, path):
    """Put the TODO comment before the element that still uses this image, never inside an attribute."""
    if path not in s:
        return s
    def img_repl(m):
        tag = m.group(0)
        if path not in tag:
            return tag
        before = s[max(0, m.start()-len(TODO)-5):m.start()]
        if TODO in before:
            return tag
        return TODO + tag
    s = re.sub(r'<img\b[^>]*>', img_repl, s)
    start = 0
    while True:
        j = s.find(path, start)
        if j < 0:
            break
        tag_start = s.rfind('<', 0, j)
        if tag_start < 0:
            break
        tag_end = s.find('>', tag_start)
        tag = s[tag_start:tag_end+1] if tag_end > 0 else ''
        if tag.startswith('<img') or tag.startswith('<!--'):
            start = j + len(path)
            continue
        if TODO in s[max(0, tag_start-len(TODO)-2):tag_start]:
            start = j + len(path)
            continue
        s = s[:tag_start] + TODO + s[tag_start:]
        start = tag_start + len(TODO) + len(path)
    return s


def patch_images():
    files = []
    for dp, ds, fs in os.walk(PUB):
        for f in fs:
            if f.endswith(('.html', '.xml', '.txt', '.webmanifest')):
                files.append(os.path.join(dp, f))
    for fn in files:
        rel = '/' + os.path.relpath(fn, PUB)
        s = open(fn).read()
        orig = s
        s = apply_swaps_to(s, SWAP)
        if rel in PAGE_SWAP:
            s = apply_swaps_to(s, PAGE_SWAP[rel])
        for path in KEEP_TODO:
            if path in s:
                s = mark_todo(s, path)
        if s != orig:
            open(fn, 'w').write(s)


def write_data():
    tags = []
    for p in PROJECTS:
        tags.append({
            'slug': p['slug'],
            'title': p['title'],
            'location': p['loc'],
            'areas': p['areas'],
            'services': [SVC[s][0] for s in p['services']],
            'service_paths': [SVC[s][1] for s in p['services']],
            'question_for_ackeme': p.get('question'),
        })
    json.dump(tags, open(PUB + '/data/project-tags.json', 'w'), indent=1, ensure_ascii=False)
    open(PUB + '/data/project-tags.json', 'a').write('\n')
    # fold area + services into projects.json without rewriting photo records' other fields
    text = open(PUB + '/data/projects.json').read()
    for p in PROJECTS:
        needle = '"id": "%s"' % p['slug']
        area = json.dumps(p['areas'][0] if p['areas'] else None)
        areas = json.dumps(p['areas'])
        services = json.dumps(p['services'])
        if needle in text:
            i = text.find(needle)
            # skip if this object already has services
            nxt = text.find('\n {', i + 1)
            chunk = text[i:nxt if nxt > 0 else i+800]
            if '"services"' in chunk[:600]:
                continue
            j = text.find('"neighborhood":', i)
            line_end = text.find('\n', j)
            addition = '\n  "area": %s,\n  "areas": %s,\n  "services": %s,' % (area, areas, services)
            text = text[:line_end] + addition + text[line_end:]
        else:
            rec = {
                'id': p['slug'],
                'title': p['title'],
                'neighborhood': p['loc'],
                'area': p['areas'][0] if p['areas'] else None,
                'areas': p['areas'],
                'services': p['services'],
                'url': '/projects/%s/' % p['slug'],
                'question_for_ackeme': p.get('question'),
            }
            # insert before closing bracket
            k = text.rfind(']')
            # file ends with }\n]
            comma = ',' if text[:k].rstrip().endswith('}') else ''
            text = text[:k].rstrip() + comma + '\n ' + json.dumps(rec, indent=1, ensure_ascii=False).replace('\n', '\n ') + '\n]\n'
    open(PUB + '/data/projects.json', 'w').write(text if text.endswith('\n') else text + '\n')


def audit_report():
    used = {}
    for dp, ds, fs in os.walk(PUB):
        for f in fs:
            if not f.endswith('.html'):
                continue
            rel = '/' + os.path.relpath(os.path.join(dp, f), PUB).replace('index.html', '')
            t = open(os.path.join(dp, f)).read()
            for img in AUDIT_29:
                if img in t:
                    used.setdefault(img, []).append(rel)
    swapped, kept, partial = [], [], []
    for img in AUDIT_29:
        pages = used.get(img, [])
        if not pages:
            swapped.append(img)
        elif all(TODO in open(PUB + (p if p != '/' else '/index.html') + ('index.html' if not p.endswith('.html') else '')).read()
                  if False else True for _ in [0]):
            # classify: if every remaining reference sits next to a TODO, it is kept
            todo_pages, live_pages = [], []
            for p in pages:
                fn = PUB + ('/index.html' if p == '/' else p.rstrip('/') + '/index.html')
                if p.endswith('.html'):
                    fn = PUB + p
                body = open(fn).read()
                # count refs whose preceding 80 chars include TODO
                idx = 0
                while True:
                    j = body.find(img, idx)
                    if j < 0:
                        break
                    if TODO in body[max(0, j-90):j]:
                        todo_pages.append(p)
                    else:
                        live_pages.append(p)
                    idx = j + len(img)
            if live_pages and todo_pages:
                partial.append((img, sorted(set(live_pages)), sorted(set(todo_pages))))
            elif live_pages:
                partial.append((img, sorted(set(live_pages)), []))
            else:
                kept.append((img, sorted(set(pages))))
    print('SWAPPED_OFF_SITE', len(swapped))
    for x in swapped:
        print('  ', x)
    print('KEPT_WITH_TODO', len(kept))
    for img, pages in kept:
        print('  ', img, '->', ', '.join(pages))
    print('STILL_LIVE', len(partial))
    for img, live, todo in partial:
        print('  ', img, 'LIVE', live, 'TODO', todo)


def main():
    for p in PROJECTS:
        for s in p['services']:
            if s not in SVC:
                raise SystemExit('bad service ' + s)
        if p['cover'] and not os.path.exists(PUB + p['cover']):
            raise SystemExit('missing cover ' + p['cover'])
    for slug in BY:
        patch_project_page(slug)
    patch_service_pages()
    patch_area_pages()
    patch_images()
    write_data()
    audit_report()
    print('projects', len(PROJECTS))

if __name__ == '__main__':
    main()
