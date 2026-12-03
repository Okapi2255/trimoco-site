# Replaces repeated/non-local photo cards on Hamptons-area pages and de-duplicates Manhattan's bottom strip. NOT idempotent.
import re,sys,os,html
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__))
import case_studies_data as d
PUB=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/public'
P={q['key']:q for q in d.PROJECTS}
esc=lambda t: html.escape(t,quote=True)
CS='/images/projects/cs/'
def cs(key,n,title,loc):
    q=P[key]; sl=q['slug']; return dict(href=f'/projects/{sl}/',thumb=f'{CS}{sl}/t/{n:02d}.webp',full=f'{CS}{sl}/{n:02d}.webp',alt=q['photos'][n-1][1],title=title,loc=loc,count=len(q['photos']),aria=q['title'])
LIND='/projects/lindenhurst-ny-modern-kitchen-custom-cabinetry/'
LA='Modern kitchen with white cabinets, marble island, stainless steel appliances, and pendant lights, Lindenhurst, NY'
LB='White shaker kitchen with a quartz island, stainless steel appliances, black hardware, subway tile backsplash and a wood-look tile floor, Lindenhurst, NY'
lind1=dict(href=LIND,thumb='/images/projects/thumbs/lindenhurst-kitchen-white-cabinets-marble-island.webp',full='/images/projects/lindenhurst-kitchen-white-cabinets-marble-island.webp',alt=LA,title='Kitchen with marble island',loc='Lindenhurst, NY',count=2,aria='Lindenhurst, NY: Modern Kitchen Renovation with Custom Cabinetry')
lind2=dict(lind1,thumb='/images/projects/thumbs/lindenhurst-extra-01-island-kitchen.webp',full='/images/projects/lindenhurst-extra-01-island-kitchen.webp',alt=LB,title='Kitchen island and appliances')
HB=lambda n:cs('p7',n,'Full basement finish','Hamptons, NY')
LK=lambda n:cs('p9',n,'White kitchen with waterfall island','Long Island, NY')
LP=lambda n:cs('p10',n,'Interior painting and trim','Long Island, NY')
def dims(p): return Image.open(PUB+p).size
def card_a(c):  # "our work" grid card (4:5)
    w,h=dims(c['thumb'])
    return (f'<a href="{c["href"]}" class="flex flex-col no-underline group"><div class="relative rounded-xl overflow-hidden aspect-[4/5]"><img src="{c["thumb"]}" alt="{esc(c["alt"])}" width="{w}" height="{h}" loading="lazy" decoding="async" class="w-full h-full object-cover"><span class="proj-badge">{c["count"]} photos</span></div>'
            f'<h3 class="text-[0.9375rem] font-bold text-text mt-3 mb-0 group-hover:text-accent">{esc(c["title"])}</h3><p class="text-xs text-text-muted m-0 mt-0.5">{esc(c["loc"])}</p></a>')
def card_b(c,k):  # recent projects article
    w,h=dims(c['thumb']); W,_=dims(c['full']); col='bg-accent-light text-accent' if k%2==0 else 'bg-secondary-light text-secondary'
    return (f'<article class="flex flex-col"> <div class="relative aspect-[3/4] rounded-xl overflow-hidden"> <img src="{c["thumb"]}" srcset="{c["thumb"]} {w}w, {c["full"]} {W}w" sizes="(max-width: 640px) 92vw, 400px" alt="{esc(c["alt"])}" width="{w}" height="{h}" loading="lazy" decoding="async" class="w-full h-full object-cover object-center">'
            f'<a href="{c["href"]}" class="proj-link" aria-label="View project photos: {esc(c["aria"])}"></a><span class="proj-badge">{c["count"]} photos</span> '
            f'<span class="absolute top-3 left-3 max-w-[calc(100%-1.5rem)] truncate py-1 px-2.5 text-[0.6875rem] font-semibold rounded-full pointer-events-none {col}"> {esc(c["loc"])} </span> </div> </article>')
def section(s,hid):
    a=s.index(f'id="{hid}"'); a=s.rindex('<section',0,a); b=s.index('</section>',a)+10; return a,b
def swap_grid(s,hid,cards,kind,cols=None):
    a,b=section(s,hid); sec=s[a:b]
    gi=sec.index('<div class="grid'); ge=sec.index('>',gi)+1
    # grid end: for kind a: grid is followed by '<div class="mt-' (kitchen) or '</div></div></section>'
    items=re.compile(r'<a href="/projects/.*?</a>' if kind=='a' else r'<article.*?</article>',re.S)
    ms=list(items.finditer(sec,ge)); start=ms[0].start(); end=ms[-1].end()
    inner=''.join(card_a(c) for c in cards) if kind=='a' else ''.join(card_b(c,k) for k,c in enumerate(cards))
    sec=sec[:start]+inner+sec[end:]
    if cols:
        sec=re.sub(r'(<div class="grid )grid-cols-2 lg:grid-cols-\d',rf'\1{cols}',sec,1)
    return s[:a]+sec+s[b:]
PLAN={
 'hamptons':dict(hw=[HB(1),LK(1),LP(1)],recent=[lind1,HB(4),LK(4)]),
 'east-hampton':dict(kitchen=[LK(2),LK(5),lind2],hw=[HB(6),HB(7)],recent=[LK(3),HB(5)]),
 'westhampton':dict(hw=[HB(5),LK(6),LP(1)],recent=[LK(3),HB(7),lind2]),
}
if __name__=='__main__':
    for u,pl in PLAN.items():
        p=f'{PUB}/areas/{u}/index.html'; s=open(p).read()
        if 'kitchen' in pl: s=swap_grid(s,'eh-kitchen-heading',pl['kitchen'],'a','grid-cols-2 lg:grid-cols-3')
        s=swap_grid(s,'hw-heading',pl['hw'],'a','grid-cols-2 lg:grid-cols-3' if len(pl['hw'])==3 else 'grid-cols-2')
        s=swap_grid(s,'area-projects-heading',pl['recent'],'b')
        open(p,'w').write(s)
    # Manhattan bottom strip: new, non-repeating Manhattan jobs
    p=f'{PUB}/areas/manhattan-ny/index.html'; s=open(p).read()
    cards=[cs('p14',1,'','43rd Street, Manhattan'),cs('p4',1,'','Midtown, Manhattan'),cs('p3',1,'','Chelsea, Manhattan')]
    s=swap_grid(s,'area-projects-heading',cards,'b'); open(p,'w').write(s)
