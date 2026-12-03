# Removes near-duplicate photos from older-style gallery pages (page index == order in projects.json / project-groups.json).
# NOT idempotent. Run from repo root: python3 build/group_remove.py
import os,re,json,sys
sys.path.insert(0,os.path.dirname(__file__))
import group_extra as ge
PUB=ge.PUB; ROOT=ge.ROOT; BASE=ge.BASE
JOBS=[('west-village-marble-kitchen-bathroom-renovation',[5,8,12]),('chelsea-manhattan-kitchen-cabinetry-backsplash',[6])]
def run(sl,drop):
    pj=PUB+'/data/projects.json'; data=json.load(open(pj)); rec=[r for r in data if r['id']==sl][0]; old_n=len(rec['photos'])
    dropped=[rec['photos'][i]['file'] for i in drop]; keep=[i for i in range(old_n) if i not in drop]; new_n=len(keep)
    path=f'{PUB}/projects/{sl}/index.html'; s=open(path).read()
    a=s.index('<div class="pg-grid">'); e=s.index('</div>',a); figs=re.findall(r'<figure class="m-0">.*?</figure>',s[a:e],re.S); assert len(figs)==old_n
    fixed=[]
    for k,i in enumerate(keep):
        f=re.sub(r'data-lb-index="\d+"',f'data-lb-index="{k}"',figs[i],1)
        f=re.sub(r'aria-label="Enlarge photo \d+ of \d+:',f'aria-label="Enlarge photo {k+1} of {new_n}:',f,1); fixed.append(f)
    s=s[:a]+'<div class="pg-grid">'+''.join(fixed)+s[e:]
    m=re.search(r'(<script type="application/json" id="lb-data">)(.*?)(</script>)',s,re.S); lb=json.loads(m.group(2)); assert len(lb)==old_n
    s=s[:m.start()]+m.group(1)+json.dumps([lb[i] for i in keep],ensure_ascii=False)+m.group(3)+s[m.end():]
    def ld(m):
        d=json.loads(m.group(1))
        if d.get('@type')=='ImageGallery': assert len(d['image'])==old_n; d['image']=[d['image'][i] for i in keep]
        return '<script type="application/ld+json">'+json.dumps(d,ensure_ascii=False)+'</script>'
    s=re.sub(r'<script type="application/ld\+json">(.*?)</script>',ld,s,flags=re.S)
    ot=f'{old_n} photos of a renovation'; assert ot in s; s=s.replace(ot,f'{new_n} photos of a renovation')
    s,n=re.subn(r'(· )\d+ photos?(</p>)',rf'\g<1>{new_n} photos\2',s,count=1); assert n==1
    open(path,'w').write(s)
    rec['photos']=[rec['photos'][i] for i in keep]; rec['description']=re.sub(r'^\d+ photos? of a renovation',f'{new_n} photos of a renovation',rec['description'])
    json.dump(data,open(pj,'w'),indent=1,ensure_ascii=False); open(pj,'a').write('\n')
    gp=ROOT+'/build/project-groups.json'; g=json.load(open(gp)); r2=[r for r in g if r['slug']==sl][0]; assert len(r2['photos'])==old_n
    ot_=r2.get('orig_titles') or []; r2['photos']=[r2['photos'][i] for i in keep]
    if len(ot_)==old_n: r2['orig_titles']=[ot_[i] for i in keep]
    json.dump(g,open(gp,'w'),indent=1,ensure_ascii=False); open(gp,'a').write('\n')
    # per-photo cards on other pages
    for dp,_,fs in os.walk(PUB):
        for fn in fs:
            if not fn.endswith('.html'): continue
            p=os.path.join(dp,fn)
            if p==path: continue
            t=open(p).read(); t0=t
            for f in dropped:
                base=os.path.basename(f)
                for m in list(re.finditer(r'<article[^>]*>(?:(?!</article>).)*?</article>',t,re.S))[::-1]:
                    if base in m.group(0): t=t[:m.start()]+t[m.end():]; print('  card removed',os.path.relpath(p,PUB),base)
            if t!=t0: open(p,'w').write(t)
    print(sl,old_n,'->',new_n,'dropped',dropped,'badges',ge.badges(sl,old_n,new_n))
    return dropped
if __name__=='__main__':
    allr=[]
    for sl,d in JOBS: allr+=run(sl,d)
    json.dump(allr,open('/workspace/match-dec2/dropped_files.json','w'))
