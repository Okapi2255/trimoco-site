# Builds the 12 case-study pages + new "Case studies" cards on /projects/ (PREVIEW). Run from repo root: python3 build/case_studies.py
# Source photos: STAGE (normalized, EXIF-free JPEGs made from /workspace/project-upload-dec2/*). Originals are never touched.
import os,re,json,html,sys
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__))
from case_studies_data import PROJECTS
from project_scopes import dedupe_projects_index
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PUB=ROOT+'/public'; STAGE='/workspace/projects-preview-build/stage'
BASE='https://www.trimoco.com'; esc=lambda t: html.escape(t,quote=True)
TEMPLATE=open(PUB+'/projects/chelsea-manhattan-radiator-cover/index.html').read() if not os.path.exists(ROOT+'/build/_tpl.html') else open(ROOT+'/build/_tpl.html').read()
IMGDIR=PUB+'/images/projects/cs'
def encode(p):
    d=IMGDIR+'/'+p['slug']; os.makedirs(d+'/t',exist_ok=True); out=[]
    for n,(i,alt) in enumerate(p['photos']):
        src=f"{STAGE}/{p['key']}/{i:02d}.jpg"
        dst=f'{d}/{n+1:02d}.webp'
        if os.path.exists(src):
            im=Image.open(src).convert('RGB'); im.thumbnail((1400,1400)); im.save(dst,'WEBP',quality=70,method=6)  # no exif
            t=im.copy(); t.thumbnail((800,1067)); t.save(f'{d}/t/{n+1:02d}.webp','WEBP',quality=62,method=6)
        W,H=Image.open(dst).size; w,h=Image.open(f'{d}/t/{n+1:02d}.webp').size
        out.append(dict(src=f"/images/projects/cs/{p['slug']}/{n+1:02d}.webp",thumb=f"/images/projects/cs/{p['slug']}/t/{n+1:02d}.webp",W=W,H=H,w=w,h=h,alt=alt))
    return out
PIN='<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path><circle cx="12" cy="10" r="3"></circle></svg>'
CHEV='<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true" class="text-text-on-dark-dim"><polyline points="9 18 15 12 9 6"></polyline></svg>'
CSS='<style>.cs-about{display:grid;gap:2rem;grid-template-columns:1fr;margin-bottom:2.5rem}@media(min-width:900px){.cs-about{grid-template-columns:1.4fr 1fr}}.cs-about h2{font-size:1.5rem;font-weight:700;margin:0 0 .75rem}.cs-about p{line-height:1.7;margin:0 0 .9rem;color:var(--color-text-secondary,#444);max-width:62ch}.cs-scope{background:var(--color-secondary-light,#f6f1e7);border:1px solid var(--color-card-warm-border,#e6dcc7);border-radius:.75rem;padding:1.25rem 1.5rem}.cs-scope ul{margin:0;padding-left:1.15rem}.cs-scope li{margin:.35rem 0;line-height:1.5}.cs-year{display:inline-block;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.3);color:#fff;border-radius:999px;padding:.1rem .6rem;font-size:.8125rem;font-weight:600;margin-left:.4rem}.cs-note{font-size:.8125rem;color:#666;margin-top:1.5rem}</style>'
def page(p,ph,others):
    s=TEMPLATE; url=f"{BASE}/projects/{p['slug']}/"
    n=len(ph); cnt=f"{n} photo{'s' if n>1 else ''}"
    ttl=f"{p['short']} | Trimoco"; yr=f" in {p['year']}" if p['year'] else ''
    desc=f"{cnt} of a Trimoco LLC project{' in '+p['loc'] if p['loc'] else ''}{yr}: {p['summary'][0].lower()+p['summary'][1:]}"
    og=BASE+ph[0]['src']
    head=(f'<title>{esc(ttl)}</title><meta name="description" content="{esc(desc)}"><link rel="canonical" href="{url}"><!-- Open Graph --><meta property="og:type" content="website"><meta property="og:title" content="{esc(ttl)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{og}"><meta property="og:site_name" content="Trimoco LLC"><meta property="og:locale" content="en_US"><!-- Twitter Card --><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(ttl)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{og}">')
    i=s.index('<title>'); j=s.index('<!-- Favicon'); s=s[:i]+head+s[j:]
    gal={"@context":"https://schema.org","@type":"ImageGallery","name":p['title'],"url":url,"description":desc,"author":{"@id":BASE+"/#business"},
         "_cl":{"@type":"Place","name":p['loc'],"address":{"@type":"PostalAddress","addressLocality":"New York" if 'Manhattan' in (p['loc'] or '') else 'Long Island' if 'Long Island' in (p['loc'] or '') else 'The Hamptons',"addressRegion":"NY","addressCountry":"US"}},
         "image":[{"@type":"ImageObject","contentUrl":BASE+x['src'],"caption":x['alt']} for x in ph]}
    if p['year']: gal["dateCreated"]=p['year']
    if p['loc']: gal['contentLocation']=gal['_cl']
    del gal['_cl']
    bc={"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":BASE+"/"},{"@type":"ListItem","position":2,"name":"Projects","item":BASE+"/projects/"},{"@type":"ListItem","position":3,"name":p['title'],"item":url}]}
    ld=[m for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>',s,re.S)]
    assert len(ld)==3
    for m,obj in ((ld[2],bc),(ld[1],gal)):
        s=s[:m.start(1)]+json.dumps(obj,ensure_ascii=False)+s[m.end(1):]
    a=s.index('<main id="main-content"'); b=s.index('<dialog id="lb"')
    loc_html=(f'<a href="{p["area"]}" class="text-text-on-dark-muted hover:text-accent-light no-underline">{esc(p["loc"])}</a>' if p['loc'] else '')
    year_html=f'<span class="cs-year">{p["year"]}</span>' if p['year'] else ''
    hdr=(f'<main id="main-content" data-astro-cid-aid3sr62> <section class="bg-dark-bg relative overflow-hidden py-[clamp(3.5rem,_7vw,_6rem)]" aria-label="Project header"><div class="container-site relative z-10"><nav aria-label="Breadcrumb" class="flex items-center flex-wrap gap-x-2 gap-y-1 text-[0.8125rem] mb-6"><a href="/" class="text-text-on-dark-dim hover:text-accent-light no-underline">Home</a> {CHEV} <a href="/projects/" class="text-text-on-dark-dim hover:text-accent-light no-underline">Projects</a> {CHEV} <span aria-current="page" class="text-text-on-dark-muted">{esc(p["short"])}</span></nav>'
         f'<span class="section-label section-label-dark">Project case study</span><h1 class="text-[clamp(1.75rem,_4vw,_2.75rem)] font-bold text-text-on-dark leading-[1.15] mb-3">{esc(p["title"])}</h1>'
         f'<p class="flex items-center gap-1.5 text-sm text-text-on-dark-muted mb-4">{(PIN+" "+loc_html+" "+year_html+" · ") if p["loc"] else ""}{cnt}</p>'
         f'<p class="text-[1.0625rem] text-text-on-dark leading-[1.65] max-w-[60ch] mb-6">{esc(p["summary"])}</p><div class="flex gap-3 flex-wrap"><button type="button" data-open-quote-modal class="btn-primary py-3 px-6 text-sm">Get a Free Estimate</button><a href="tel:+15167871045" class="btn-ghost py-3 px-5 text-sm">(516) 787-1045</a></div></div></section>')
    about=('<div class="cs-about"><div><h2>About this project</h2>'+''.join(f'<p>{esc(t)}</p>' for t in p['text'])+'</div><div class="cs-scope"><h2>Scope of Work</h2><ul>'+''.join(f'<li>{esc(x)}</li>' for x in p['scope'])+'</ul></div></div>')
    figs=''
    for k,x in enumerate(ph):
        figs+=(f'<figure class="m-0"><button type="button" class="pg-item" data-lb-index="{k}" aria-label="Enlarge photo {k+1} of {n}: {esc(x["alt"])}"><img src="{x["thumb"]}" srcset="{x["thumb"]} {x["w"]}w, {x["src"]} {x["W"]}w" sizes="(max-width: 640px) 92vw, 380px" alt="{esc(x["alt"])}" width="{x["w"]}" height="{x["h"]}" loading="{"eager" if k==0 else "lazy"}" decoding="async"></button><figcaption class="pg-cap">{esc(x["alt"])}</figcaption></figure>')
    more=''
    for o,oph in others:
        more+=(f'<a href="/projects/{o["slug"]}/" class="block no-underline group"><div class="relative rounded-xl overflow-hidden aspect-[4/3]"><img class="w-full h-full object-cover" src="{oph[0]["thumb"]}" alt="{esc(oph[0]["alt"])}" width="{oph[0]["w"]}" height="{oph[0]["h"]}" loading="lazy" decoding="async"><span class="proj-badge">{len(oph)} photos</span></div><p class="mt-2 font-semibold text-text group-hover:text-accent">{esc(o["title"])}</p></a>')
    gal_html=(f'<section class="section-pad" aria-label="Project photos"><div class="container-site">{CSS}{about}<div class="pg-grid">{figs}</div>'
              +('<p class="cs-note">Neighborhood shown instead of street address to protect client privacy.</p>' if p['loc'] else '') +
              '<div class="mt-10 flex gap-3 flex-wrap items-center"><button type="button" data-open-quote-modal class="btn-primary">Get a Free Estimate</button><a href="/projects/" class="btn-ghost">All projects</a></div>'
              f'<h2 class="text-[clamp(1.5rem,3vw,2rem)] font-bold mt-16 mb-6">More projects</h2><div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">{more}</div></div></section>')
    s=s[:a]+hdr+gal_html+s[b:]
    lb=json.dumps([{"src":x['src'],"alt":x['alt']} for x in ph],ensure_ascii=False)
    s=re.sub(r'(<script type="application/json" id="lb-data">).*?(</script>)',lambda m:m.group(1)+lb+m.group(2),s,count=1,flags=re.S)
    os.makedirs(PUB+'/projects/'+p['slug'],exist_ok=True); open(PUB+'/projects/'+p['slug']+'/index.html','w').write(s)
def card(p,ph):
    return (f'<article class="project-card" data-cat="general-contractor" aria-label="{esc(p["title"])}" data-cs="1"> <div class="relative rounded-xl overflow-hidden aspect-[3/4]"> <img src="{ph[0]["thumb"]}" srcset="{ph[0]["thumb"]} {ph[0]["w"]}w, {ph[0]["src"]} {ph[0]["W"]}w" sizes="(max-width: 640px) 92vw, 400px" alt="{esc(ph[0]["alt"])}" width="{ph[0]["w"]}" height="{ph[0]["h"]}" loading="lazy" decoding="async" class="w-full h-full object-cover object-center">'
            f'<a href="/projects/{p["slug"]}/" class="proj-link" aria-label="View project: {esc(p["title"])}"></a><span class="proj-badge">{len(ph)} photos</span>'
            f' <div class="absolute bottom-0 left-0 right-0 px-6 pt-8 pb-5 bg-[linear-gradient(to_top,oklch(from_var(--color-overlay)_l_c_h/0.92)_0%,oklch(from_var(--color-overlay)_l_c_h/0.6)_60%,transparent_100%)]"> <div style="color:#fff;font-weight:600;font-size:.9375rem;line-height:1.3;margin-bottom:.3rem">{esc(p["short"])}</div><div class="flex items-center gap-1.5 text-xs text-secondary-muted"> {PIN+' '+esc(p['loc'])+(' · '+p['year'] if p['year'] else '') if p['loc'] else 'Kitchen cabinet painting'} </div> </div> </div> </article>')
if __name__=='__main__':
    if not os.path.exists(ROOT+'/build/_tpl.html'): open(ROOT+'/build/_tpl.html','w').write(TEMPLATE)
    enc={p['slug']:encode(p) for p in PROJECTS}
    for k,p in enumerate(PROJECTS):
        N=len(PROJECTS); others=[(PROJECTS[(k+d)%N],enc[PROJECTS[(k+d)%N]['slug']]) for d in (1,4,7)]
        page(p,enc[p['slug']],others)
    # index
    ix=PUB+'/projects/index.html'; s=open(ROOT+'/build/_index_orig.html').read() if os.path.exists(ROOT+'/build/_index_orig.html') else open(ix).read()
    if not os.path.exists(ROOT+'/build/_index_orig.html'): open(ROOT+'/build/_index_orig.html','w').write(s)
    drop=[p['slug'] for p in PROJECTS if p.get('existing')]
    arts=list(re.finditer(r'<article class="project-card".*?</article>',s,re.S))
    for m in reversed(arts):
        if any(f'/projects/{sl}/' in m.group(0) for sl in drop): s=s[:m.start()]+s[m.end():]
    ga=s.index('<div id="projects-grid"'); ge=s.index('>',ga)+1
    s=s[:ge]+' '+''.join(card(p,enc[p['slug']]) for p in PROJECTS)+s[ge:]
    s=dedupe_projects_index(s)
    open(ix,'w').write(s)
    # sitemap
    sm=open(PUB+'/sitemap.xml').read()
    for p in PROJECTS:
        loc=f'<loc>{BASE}/projects/{p["slug"]}/</loc>'
        if loc not in sm: sm=sm.replace('</urlset>',f'<url>{loc}<priority>0.6</priority></url></urlset>')
    open(PUB+'/sitemap.xml','w').write(sm)
    print('built',len(PROJECTS))
