# Final pass: business base is Farmingdale, NY 11735, shown CITY ONLY (Dec 14, 2026 owner decision).
# No street address is published. Lynbrook stays only as a served town (areaServed, town lists)
# and in permit examples ("Village of Lynbrook").
import sys, re, glob, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

GEO = {"@type": "GeoCoordinates", "latitude": 40.7326, "longitude": -73.4454}
OLD_GEO = {(40.66305, -73.68527), (40.654823, -73.671799), (40.66296, -73.68539)}

TXT = [
    ("based at 20 Concord St, Lynbrook, NY 11563", "based in Farmingdale, NY 11735"),
    ("Based at 20 Concord St, Lynbrook, NY 11563", "Based in Farmingdale, NY 11735"),
    ("The public office address is 20 Concord St, Lynbrook, NY 11563", "The business is based in Farmingdale, NY 11735"),
    ("20 Concord St, Lynbrook, NY 11563", "Farmingdale, NY 11735"),
    ("q=20+Concord+St,+Lynbrook,+NY+11563", "q=Farmingdale,+NY+11735"),
    ("location at 20 Concord St, Lynbrook, NY", "location in Farmingdale, NY"),
    ("our Lynbrook shop", "our Farmingdale base"),
    ("our Lynbrook base", "our Farmingdale base"),
    ("based in Lynbrook", "based in Farmingdale"),
    ("Based in Lynbrook", "Based in Farmingdale"),
    ("Lynbrook-based", "Farmingdale-based"),
    ("Lynbrook, NY general contractor", "Farmingdale, NY general contractor"),
    ("our base in Lynbrook", "our base in Farmingdale"),
    ("Trimoco LLC of Lynbrook, NY", "Trimoco LLC of Farmingdale, NY"),
    ("Ackeme Williams in Lynbrook, NY", "Ackeme Williams in Farmingdale, NY"),
    ("season. Lynbrook, NY. (516)", "season. Farmingdale, NY. (516)"),
    ("Long Island. Lynbrook, NY. (516)", "Long Island. Farmingdale, NY. (516)"),
    ("About Trimoco LLC | Lynbrook, NY Renovation Contractor", "About Trimoco LLC | Farmingdale, NY Renovation Contractor"),
    ("serving Lynbrook, NY since 2021", "serving Farmingdale, NY since 2021"),
    ("contractor in Lynbrook, NY", "contractor in Farmingdale, NY"),
    ("principal place of business is Lynbrook, NY", "principal place of business is Farmingdale, NY"),
    ("Trimoco LLC in Lynbrook, NY", "Trimoco LLC in Farmingdale, NY"),
]


def _is_old_business_address(a):
    if not isinstance(a, dict) or a.get("@type") != "PostalAddress":
        return False
    return (
        a.get("addressLocality") in ("Lynbrook", "Farmingdale")
        or a.get("postalCode") in ("11563", "11735")
        or "Concord" in str(a.get("streetAddress", ""))
    )


def _is_old_geo(g):
    if not isinstance(g, dict):
        return False
    try:
        return (float(g.get("latitude")), float(g.get("longitude"))) in OLD_GEO
    except (TypeError, ValueError):
        return False


def fix_json(m):
    d = json.loads(m.group(1))
    ch = False

    def walk(o):
        nonlocal ch
        if isinstance(o, dict):
            a = o.get("address")
            if _is_old_business_address(a):
                country = a.get("addressCountry", "US")
                new = {
                    "@type": "PostalAddress",
                    "addressLocality": "Farmingdale",
                    "addressRegion": "NY",
                    "postalCode": "11735",
                    "addressCountry": country,
                }
                if new != a:
                    o["address"] = new
                    ch = True
                if "geo" in o and o["geo"] != GEO:
                    o["geo"] = dict(GEO)
                    ch = True
            elif _is_old_geo(o.get("geo")):
                o["geo"] = dict(GEO)
                ch = True
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(d)
    return (
        '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"
        if ch
        else m.group(0)
    )


def apply_text(s):
    for a, b in TXT:
        s = s.replace(a, b)
    return s


root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = globals().get("OUT", os.path.join(root, "public"))

n = 0
for f in glob.glob(out + "/**/*", recursive=True):
    if not (f.endswith(".html") or f.endswith(".txt") or f.endswith(".xml") or f.endswith(".json")):
        continue
    try:
        s = open(f, encoding="utf-8").read()
    except (UnicodeDecodeError, OSError):
        continue
    o = s
    if f.endswith(".html"):
        s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix_json, s, flags=re.S)
    s = apply_text(s)
    if s != o:
        open(f, "w", encoding="utf-8").write(s)
        n += 1
print("farmingdale city-only pass: files changed", n)
