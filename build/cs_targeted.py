# Targeted case-study rebuild for specific slugs (does NOT rebuild /projects/index.html from _index_orig.html).
# Usage (repo root): python3 build/cs_targeted.py midtown-bathroom-and-kitchen-renovation 43rd-street-manhattan-kitchen-renovation
import os,re,sys
sys.path.insert(0,os.path.dirname(__file__))
import case_studies as cs
from case_studies_data import PROJECTS
slugs=sys.argv[1:]; N=len(PROJECTS); PUB=cs.PUB
from PIL import Image
def meta(p):
    d=cs.IMGDIR+'/'+p['slug']; out=[]
    for n,(i,alt) in enumerate(p['photos']):
        W,H=Image.open(f'{d}/{n+1:02d}.webp').size; w,h=Image.open(f'{d}/t/{n+1:02d}.webp').size
        out.append(dict(src=f"/images/projects/cs/{p['slug']}/{n+1:02d}.webp",thumb=f"/images/projects/cs/{p['slug']}/t/{n+1:02d}.webp",W=W,H=H,w=w,h=h,alt=alt))
    return out
enc={p['slug']:(cs.encode(p) if p['slug'] in slugs else meta(p)) if (p['slug'] in slugs or os.path.isdir(cs.IMGDIR+'/'+p['slug'])) else None for p in PROJECTS}
for sl in slugs:
    k=[p['slug'] for p in PROJECTS].index(sl); p=PROJECTS[k]
    others=[(PROJECTS[(k+d)%N],enc[PROJECTS[(k+d)%N]['slug']]) for d in (1,4,7)]
    cs.page(p,enc[sl],others)
    f=PUB+'/projects/'+sl+'/index.html'; s=open(f).read()
    if p['loc'] and re.search(r'\d(st|nd|rd|th) Street',p['loc']):  # street named (no number) like 90th Street: drop the "neighborhood shown" note
        s=s.replace('<p class="cs-note">Neighborhood shown instead of street address to protect client privacy.</p>','')
    if p.get('sect_at'):
        idx=[m.start() for m in re.finditer(r'<figure class="m-0">',s)][p['sect_at']]
        s=s[:idx].rstrip()+'</div><h2 class="text-[clamp(1.25rem,2.5vw,1.6rem)] font-bold mt-12 mb-2">'+cs.esc(p['sect_title'])+'</h2><p class="mb-6" style="color:var(--color-text-secondary,#444)">'+cs.esc(p['sect_text'])+'</p><div class="pg-grid">'+s[idx:]
    open(f,'w').write(s)
# index card + sitemap
ix=PUB+'/projects/index.html'; s=open(ix).read()
for sl in slugs:
    p=[q for q in PROJECTS if q['slug']==sl][0]; ph=enc[sl]
    arts=[m for m in re.finditer(r'<article class="project-card".*?</article>',s,re.S) if f'/projects/{sl}/' in m.group(0)]
    newcard=cs.card(p,ph)
    if arts:
        m=arts[0]; s=s[:m.start()]+newcard+s[m.end():]
    else:
        cm=[m for m in re.finditer(r'<article class="project-card"[^>]*data-cs="1".*?</article>',s,re.S)]
        pos=cm[-1].end(); s=s[:pos]+' '+newcard+s[pos:]
open(ix,'w').write(s)
sm=open(PUB+'/sitemap.xml').read()
for sl in slugs:
    loc=f'<loc>{cs.BASE}/projects/{sl}/</loc>'
    if loc not in sm: sm=sm.replace('</urlset>',f'<url>{loc}<priority>0.6</priority></url></urlset>')
open(PUB+'/sitemap.xml','w').write(sm)
print('built',slugs)
