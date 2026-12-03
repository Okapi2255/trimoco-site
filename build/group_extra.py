# Adds extra stills to existing older-style gallery pages (project-groups.json galleries) with a chosen final order.
# Source JPEGs are re-encoded to WebP (EXIF/GPS dropped). Run from repo root: python3 build/group_extra.py
# NOT idempotent: do not re-run on an already-patched tree.
import os, re, json, html
from PIL import Image, ImageOps
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PUB=ROOT+'/public'; BASE='https://www.trimoco.com'
esc=lambda t: html.escape(t,quote=True)
M='/workspace/match-dec2/'
JOBS=[
 dict(slug='west-village-marble-kitchen-bathroom-renovation', loc='West Village, Manhattan',
  new=[dict(file='wv-extra-01-kitchen-peninsula.webp', src=M+'e/a010ed53.jpg', crop=None, title='Kitchen Peninsula and Walnut Cabinets',
            alt='Walnut base cabinets and a marble slab peninsula with two stools and a tall walnut pantry cabinet on a parquet floor, West Village, Manhattan'),
       dict(file='wv-extra-02-bath-vanity-floor.webp', src=M+'c/5f5965ed.jpg', crop=(0.165,0.12,1,1), title='Bathroom Walnut Vanity and Copper Penny Tile Floor',
            alt='Walnut vanity with a marble slab top and brass fixtures beside a toilet, on a copper penny-tile floor, West Village, Manhattan')],
  order=[('o',i) for i in range(6)]+[('n',0)]+[('o',i) for i in range(6,9)]+[('n',1)]+[('o',i) for i in range(9,13)]),
 dict(slug='soho-manhattan-bathroom-walk-in-shower', loc='SoHo, Manhattan',
  new=[dict(file='soho-extra-01-freestanding-tub.webp', src=M+'b/b5fc195f.jpg', crop=(0,0,0.80,1), title='Bathroom Freestanding Tub',
            alt='Freestanding oval tub with a wall-mounted faucet and a linear drain in large-format beige tile, SoHo, Manhattan'),
       dict(file='soho-extra-02-walk-in-shower.webp', src=M+'b/ea515e11.jpg', crop=None, title='Bathroom Glass Walk-In Shower',
            alt='Glass-panel walk-in shower with a handheld sprayer, a built-in niche and a linear drain in large-format beige tile, SoHo, Manhattan')],
  order=[('o',i) for i in range(5)]+[('n',0),('n',1)]+[('o',i) for i in range(5,12)]),
 dict(slug='chelsea-manhattan-kitchen-cabinetry-backsplash', loc='Chelsea, Manhattan',
  new=[dict(file='chelsea-kitchen-extra-01-counter-run.webp', src=M+'e/a29251bc.jpg', crop=None, title='Kitchen Counter Run and Backsplash',
            alt='Light blue-gray shaker cabinets with granite counters, a glazed gray subway tile backsplash and a wall oven, Chelsea, Manhattan'),
       dict(file='chelsea-kitchen-extra-02-sink-window.webp', src=M+'e/ba0a65d1.jpg', crop=None, title='Kitchen Sink and Stained Glass Window',
            alt='Undermount sink, gas range and a stained glass window above a granite counter and gray tile backsplash, Chelsea, Manhattan'),
       dict(file='chelsea-kitchen-extra-03-galley.webp', src=M+'e/d45d5074.jpg', crop=None, title='Galley Kitchen Overview',
            alt='Galley kitchen with a stainless steel refrigerator, light blue-gray cabinets and a stained glass window at the end, Chelsea, Manhattan')],
  order=[('o',i) for i in range(4)]+[('n',0),('n',1),('n',2)]),
 dict(slug='lindenhurst-ny-modern-kitchen-custom-cabinetry', loc='Lindenhurst, NY',
  new=[dict(file='lindenhurst-extra-01-island-kitchen.webp', src=M+'f/4066a5fe.jpg', crop=(0.17,0,0.955,1), title='Kitchen Island and Appliances',
            alt='White shaker kitchen with a quartz island, stainless steel appliances, black hardware, subway tile backsplash and a wood-look tile floor, Lindenhurst, NY')],
  order=[('o',0),('n',0)]),
]
def encode(job):
    imgdir=PUB+'/images/projects'; th=imgdir+'/thumbs'; out=[]
    for p in job['new']:
        im=ImageOps.exif_transpose(Image.open(p['src'])).convert('RGB')  # drops EXIF/GPS
        if p['crop']:
            l,t,r,b=p['crop']; w,h=im.size; im=im.crop((int(w*l),int(h*t),int(w*r),int(h*b)))
        full=im.copy(); full.thumbnail((1400,1400)); full.save(imgdir+'/'+p['file'],'WEBP',quality=70,method=6)
        t=full.copy(); t.thumbnail((800,1067)); t.save(th+'/'+p['file'],'WEBP',quality=62,method=6)
        assert not Image.open(imgdir+'/'+p['file']).info.get('exif')
        p.update(W=full.size[0],H=full.size[1],tw=t.size[0],th=t.size[1]); print('encoded',p['file'],full.size,t.size)
def figure(p):
    f,alt=p['file'],esc(p['alt'])
    return (f'<figure class="m-0"><button type="button" class="pg-item" data-lb-index="0" aria-label="Enlarge photo 1 of 1: {alt}"><img src="/images/projects/thumbs/{f}" srcset="/images/projects/thumbs/{f} {p["tw"]}w, /images/projects/{f} {p["W"]}w" sizes="(max-width: 640px) 92vw, 380px" alt="{alt}" width="{p["tw"]}" height="{p["th"]}" loading="lazy" decoding="async"></button><figcaption class="pg-cap">{alt}</figcaption></figure>')
def apply_page(job,old_n):
    sl=job['slug']; path=f'{PUB}/projects/{sl}/index.html'; s=open(path).read(); new_n=old_n+len(job['new'])
    a=s.index('<div class="pg-grid">'); e=s.index('</div>',a)  # grid has no nested div
    grid=s[a:e]; figs=re.findall(r'<figure class="m-0">.*?</figure>',grid,re.S); assert len(figs)==old_n,(sl,len(figs),old_n)
    newfigs=[figure(p) for p in job['new']]
    ordered=[figs[i] if k=='o' else newfigs[i] for k,i in job['order']]
    fixed=[]
    for k,f in enumerate(ordered):
        f=re.sub(r'data-lb-index="\d+"',f'data-lb-index="{k}"',f,1)
        f=re.sub(r'aria-label="Enlarge photo \d+ of \d+:',f'aria-label="Enlarge photo {k+1} of {new_n}:',f,1)
        fixed.append(f)
    s=s[:a]+'<div class="pg-grid">'+''.join(fixed)+s[e:]
    m=re.search(r'(<script type="application/json" id="lb-data">)(.*?)(</script>)',s,re.S); lb=json.loads(m.group(2))
    newlb=[{'src':'/images/projects/'+p['file'],'alt':p['alt']} for p in job['new']]
    lb2=[lb[i] if k=='o' else newlb[i] for k,i in job['order']]
    s=s[:m.start()]+m.group(1)+json.dumps(lb2,ensure_ascii=False)+m.group(3)+s[m.end():]
    def ld(m):
        d=json.loads(m.group(1))
        if d.get('@type')=='ImageGallery':
            imgs=d['image']; ni=[{'@type':'ImageObject','contentUrl':BASE+'/images/projects/'+p['file'],'caption':p['alt']} for p in job['new']]
            d['image']=[imgs[i] if k=='o' else ni[i] for k,i in job['order']]
        return '<script type="application/ld+json">'+json.dumps(d,ensure_ascii=False)+'</script>'
    s=re.sub(r'<script type="application/ld\+json">(.*?)</script>',ld,s,flags=re.S)
    # counts in description / header
    old_txt=f'{old_n} photo{"s" if old_n!=1 else ""} of a renovation'; new_txt=f'{new_n} photos of a renovation'
    assert old_txt in s,(sl,old_txt); s=s.replace(old_txt,new_txt)
    s,n=re.subn(r'(· )\d+ photos?(</p>)',rf'\g<1>{new_n} photos\2',s,count=1); assert n==1,sl
    open(path,'w').write(s)
def badges(sl,old_n,new_n):
    cnt=0
    for dp,_,fs in os.walk(PUB):
        for fn in fs:
            if not fn.endswith('.html'): continue
            path=os.path.join(dp,fn)
            if path.endswith(f'/projects/{sl}/index.html'): continue
            s=open(path).read()
            if f'/projects/{sl}/' not in s: continue
            # A: article card, link then badge
            pA=re.compile(r'(<a href="/projects/'+sl+r'/" class="proj-link"[^>]*></a>)(<span class="proj-badge">\d+ photos?</span>)?')
            s2=pA.sub(lambda m:m.group(1)+f'<span class="proj-badge">{new_n} photos</span>',s)
            # B: "more projects" anchor with badge inside
            pB=re.compile(r'(<a href="/projects/'+sl+r'/"(?:(?!</a>).)*?<span class="proj-badge">)\d+ photos?(</span>)',re.S)
            s2=pB.sub(rf'\g<1>{new_n} photos\2',s2)
            if s2!=s: open(path,'w').write(s2); cnt+=1; print('  badge',os.path.relpath(path,PUB))
    return cnt
def apply_json(job,old_n):
    sl=job['slug']; path=PUB+'/data/projects.json'; data=json.load(open(path)); rec=[r for r in data if r['id']==sl][0]; assert len(rec['photos'])==old_n
    new=[{'file':'/images/projects/'+p['file'],'thumb':'/images/projects/thumbs/'+p['file'],'alt':p['alt']} for p in job['new']]
    rec['photos']=[rec['photos'][i] if k=='o' else new[i] for k,i in job['order']]
    new_n=len(rec['photos'])
    rec['description']=re.sub(r'^\d+ photos? of a renovation',f'{new_n} photos of a renovation',rec['description'])
    json.dump(data,open(path,'w'),indent=1,ensure_ascii=False); open(path,'a').write('\n')
    path=ROOT+'/build/project-groups.json'; data=json.load(open(path)); rec=[r for r in data if r['slug']==sl][0]; assert len(rec['photos'])==old_n
    rec['photos']=[rec['photos'][i] if k=='o' else job['new'][i]['file'] for k,i in job['order']]
    ot=rec.get('orig_titles') or []
    if len(ot)==old_n: rec['orig_titles']=[ot[i] if k=='o' else job['new'][i]['title'] for k,i in job['order']]
    json.dump(data,open(path,'w'),indent=1,ensure_ascii=False); open(path,'a').write('\n')
if __name__=='__main__':
    cur={r['id']:len(r['photos']) for r in json.load(open(PUB+'/data/projects.json'))}
    for job in JOBS:
        old_n=cur[job['slug']]; encode(job); apply_page(job,old_n); apply_json(job,old_n)
        print(job['slug'],old_n,'->',old_n+len(job['new']),'files:',badges(job['slug'],old_n,old_n+len(job['new'])))
