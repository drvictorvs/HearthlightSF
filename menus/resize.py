"""Every panel gets a picture cut for the size it is really drawn at. python3 resize.py inDir outDir core|full [files]
The size is the largest a placement reaches in its own timeline; panels a script grows are listed in GROWN. One picture per size, never one stretched over several."""
import sys,os,json,collections,math; sys.path[:0]=['/work/core','/work/core/hl','/work/hl','/work/core/s1']
import places as PL, pics, parts3 as P3, cv2, numpy as np, zlib
from movie import *
from hudbuild import lossless
from tint3 import pack
from build3 import image_fill
from lowids import ALL,bitmaps
GROWN={('systeminfopanel','SystemInfoPanelMini','Background_mc'):(361,190),('systeminfopanel','SystemInfoPanel','Background_mc'):(361,625),('systeminfopanel_lrg','SystemInfoPanelMini','Background_mc'):(501,240),('systeminfopanel_lrg','SystemInfoPanel','Background_mc'):(501,760),
 ('workshopsharedassets','OutpostItemCard','Background_mc'):(333,400),('workshopsharedassets_lrg','OutpostItemCard','Background_mc'):(480,560)}
KEEPTHUMB=('Fill_mc',)
def forced(stem,s,name,cls):
    """clips that borrowed the slider thumb's or the persuasion lamp's shape: what they should show instead"""
    if stem.startswith('chargenmenu') and name not in KEEPTHUMB and 'Catcher' not in str(name):return 'choice'
    if stem.startswith('shipdialoguemenu') and name=='Border_mc':return 'dark'
    if stem.startswith('spaceshipeditormenu_assetlibrary2') and s!=50000:return 'choice'
def extend(m,N,ax,a=120,ov=200):
    """a longer master: copies overlap where the material is plain, both ends stay the real ones"""
    if ax:return extend(m.transpose(1,0,2),N,0,a,ov).transpose(1,0,2)
    L=m.shape[0];src=m
    if N<=L:return m
    a=min(a,L//5);ov=min(ov,(L-2*a)//2);n=math.ceil((N-L)/(L-2*a-ov))+1;pos=[round(i*(N-L)/(n-1)) for i in range(n)]
    o=np.zeros((N,)+m.shape[1:],np.float32);o[:L]=m
    Wd=m.shape[1];c=min(60,Wd//6);x=np.arange(Wd,dtype=np.float32);w=np.clip(np.minimum(x-c,Wd-1-c-x)/min(40,Wd//6),0,1)[None,:,None]
    def other(z):
        """the same rim with a different piece of the sheet inside, so nothing repeats"""
        q=src[:,::-1] if z%2==0 else src
        if Wd>400:
            k=int(Wd*(.31+.23*z))%Wd;r=np.roll(q,k,1);d=np.abs(((x-k+Wd/2)%Wd)-Wd/2);t=np.clip((d-c)/60,0,1)[None,:,None];q=r*t+q*(1-t)
        return src*(1-w)+q*w
    for z,(p0,p1) in enumerate(zip(pos,pos[1:])):
        m=other(z)
        if p1==pos[-1]:e=np.clip((np.arange(L,dtype=np.float32)-(L-a))/40,0,1)[:,None,None];m=m*(1-e)+src*e
        mid=(p1+a+p0+L-a)/2;y=np.arange(p1,p1+L,dtype=np.float32);t=np.clip((y-mid)/ov+.5,0,1);t=(t*t*(3-2*t))[:,None,None];o[p1:p1+L]=o[p1:p1+L]*(1-t)+m*t
    return o
def cut(fam,w,h):
    sc=2 if w*h<=40000 else 1.5 if w*h<=110000 else 1.3334 if w*h<1.5e6 else 1.0417      # whole-screen shades stay at 2000 px
    if (fam,sc) not in P3.MASTER:P3.cut(fam,20,20) if sc==2 else P3.cut(fam,250,200) if sc==1.5 else P3.cut(fam,400,300)
    if sc<1.3:
        k=(fam,1.3334);m=P3.MASTER[k];P3.MASTER[k]=cv2.resize(m,None,fx=sc/1.3334,fy=sc/1.3334,interpolation=cv2.INTER_AREA);keep=P3.MASTER[k];W,H=int(round(w*1.3334)),int(round(h*1.3334))
        q=cut_full(fam,w*sc/1.3334,h*sc/1.3334);P3.MASTER[k]=m;return q
    k=(fam,sc);m=P3.MASTER[k];W,H=int(round(w*sc)),int(round(h*sc))
    if W>m.shape[1] or H>m.shape[0]:
        P3.MASTER[k]=extend(extend(m,W+8,1),H+8,0)
        try:return P3.cut(fam,w,h)
        finally:P3.MASTER[k]=m
    return P3.cut(fam,w,h)
def cut_full(fam,w,h):
    k=(fam,1.3334);m=P3.MASTER[k];W,H=int(round(w*1.3334)),int(round(h*1.3334));P3.MASTER[k]=extend(extend(m,max(W+8,m.shape[1]),1),max(H+8,m.shape[0]),0)
    try:return P3.cut(fam,w,h)
    finally:P3.MASTER[k]=m
def pixels(b):
    w,h=u16(b,3),u16(b,5);d=np.frombuffer(zlib.decompress(b[7:]),np.uint8).reshape(h,w,4)[:,:,[3,2,1,0]].astype(np.float32);a=d[...,3:];o=d.copy();o[...,:3]=np.where(a>0,d[...,:3]*255/np.maximum(a,1),0);return np.clip(o,0,255)
def rod(p,W,H,capk=1.):
    """a rod or strip at a new length: the ends keep their shape, only the middle gives"""
    q=np.dstack([p[...,:3]*p[...,3:]/255,p[...,3]]).astype(np.float32);h,w=q.shape[:2];s=H/h;c=int(round(min(h*1.6*capk,w*.3)));C=max(2,int(round(c*s)));C=min(C,W//2-1)
    f=lambda a,x:cv2.resize(a,(x,H),interpolation=cv2.INTER_AREA if x<a.shape[1] or H<a.shape[0] else cv2.INTER_CUBIC)
    o=np.hstack([f(q[:,:c],C),f(q[:,c:w-c],W-2*C),f(q[:,w-c:],C)]);a=np.clip(o[...,3:],0,255);o[...,:3]=np.where(a>.5,o[...,:3]*255/np.maximum(a,.5),0);o[...,3:]=a;return np.clip(o,0,255)
def leaf(p,W,H):
    """a sheet of paper at a new shape, both side edges at true scale, the middle blended"""
    k=H/p.shape[0];q=cv2.resize(p.astype(np.float32),None,fx=k,fy=k,interpolation=cv2.INTER_AREA)[:H];w=q.shape[1]
    if w<=W:return rod(p,W,H)
    t=np.clip((np.arange(W,dtype=np.float32)-W/2)/(W*.35)+.5,0,1);t=(t*t*(3-2*t))[None,:,None];return q[:,:W]*(1-t)+q[:,w-W:]*t
def grain(p,W,H):
    return extend(extend(p.astype(np.float32),H,0,14,24),W,1)[:H,:W]
def plan(D,f,ed):
    """[(kind, shape, wrapper, [(host, row index)], fam, w, h)]"""
    raw=open(D+f,'rb').read();M=pics.Movie(D+f);P=pics.picshapes(M);B=bitmaps(raw);sz={u16(b):(u16(b,3),u16(b,5)) for t,b,_ in M.ts if t in(20,36)};T=PL.timeline(M);inv={}
    for k,v in M.cls.items():inv[v if isinstance(v,int) else k]=k if isinstance(v,int) else v
    stem=f.rsplit('.',1)[0];par=collections.defaultdict(list)
    for k,rows in T.items():
        for i,r in enumerate(rows):par[r['char']].append((k,i,r))
    memo={}
    def up(k,d=0,seen=()):
        if k==0 or d>9 or k in seen:return 1,1
        if k not in memo:
            c=[(1,1)] if not par.get(k) else []
            for q,i,r in par.get(k,[]):
                ux,uy=up(q,d+1,seen+(k,));bx,by=PL.big(r['ms']);c.append((ux*bx,uy*by))
            memo[k]=max(c,key=lambda z:z[0]*z[1])
        return memo[k]
    jobs=[]
    for s,(ids,fl,box,t) in P.items():
        if len(ids)!=1 or len(fl)!=1 or ids[0] not in sz or B.get(ids[0]) in ALL:continue
        fam0=PL.fam(ed,f,s);a,j,e,c=[x for x in shape(t,M.db[s][1])[1] if x[0]>=64][0];(sx,sy,*_r),_m=matrix(M.db[s][1],j+3);pw,ph=sz[ids[0]];aw,ah=pw*abs(sx)/20,ph*abs(sy)/20;W,H=box[1]-box[0],box[3]-box[2]
        G=collections.OrderedDict()
        for q,i,r in par.get(s,[]):
            n=sum(x['char']==s for x in T[q])
            if q!=0 and n==1 and not inv.get(q) and par.get(q):
                bx,by=PL.big(r['ms'])
                for q2,i2,r2 in par[q]:G.setdefault((q,q2,r2['depth'],r2['name']),[]).append((i2,r2,bx,by))
            else:G.setdefault((None,q,r['depth'],r['name']),[]).append((i,r,1,1))
        for (w,q,dep,name),L in G.items():
            ux,uy=up(q);X=max(PL.big(r['ms'])[0]*bx for i,r,bx,by in L)*ux;Y=max(PL.big(r['ms'])[1]*by for i,r,bx,by in L)*uy
            DW,DH=W*X,H*Y;g=GROWN.get((stem,inv.get(q),name));force=forced(stem,s,name,inv.get(q)) if fam0 is None and (stem[:9] in('chargenme','shipdialo','spaceship')) and (pw,ph) in((160,64),(64,14),(242,72)) else None;fam=force or fam0
            if g:DW,DH=g
            if DW*DH<900 or max(DW,DH)<40:continue
            dx,dy=pw/(DW*aw/W),ph/(DH*ah/H)
            if not(g or force and force!='choice' or force and stem[:9]=='chargenme' or max(dx/dy,dy/dx)>1.12 or min(dx,dy)<1.2):continue
            kind=None
            if fam:kind='cut'
            elif 9000<=s<=9100 and pw>100 and pw/ph>5 and max(dx/dy,dy/dx)>1.12 or 9000<=s<=9100 and pw/ph>5 and pw>100 and min(dx,dy)<1.:kind='rod'
            elif stem.startswith('dataslatemenu') and s==34:kind='leaf'
            elif stem=='fanfaremenu_lrg' and (pw,ph)==(1000,80) and DH>80:kind='grain'
            if kind:jobs.append((kind,s,w,[(q,i) for i,*_ in L],fam,DW,DH,name,inv.get(q)))
    return raw,M,T,P,jobs,inv
def setchar(a,v,new):
    if a==26:return v[:3]+w16(new)+v[5:]
    i=4
    if v[1]&8 or(v[1]&16 and v[0]&2):i=v.index(b'\0',i)+1
    return v[:i]+w16(new)+v[i+2:]
def run(D,f,ed,log=None):
    raw,M,T,P,jobs,inv=plan(D,f,ed)
    if not jobs:return raw,0
    hd,ts=unpack(raw);used=set(M.db)|{u16(b) for t,b,_ in ts if len(b)>1}|{x[0] for t,b,_ in ts if t in(57,71) for x in []};ids=(i for i in range(30100,65000) if i not in used and not 9000<=i<=9100)
    after=collections.defaultdict(list);swapc={};made={};bm={u16(b):b for t,b,_ in ts if t==36}
    groups=[]
    for job in sorted(jobs,key=lambda j:-j[5]*j[6]):       # close sizes share the larger picture
        kind,s,w,L,fam,DW,DH,name,cls=job
        for g in groups:
            if g['key']==(kind,s,w,fam) and .93<DW/g['w']<=1.001 and .93<DH/g['h']<=1.001:g['L']+=L;break
        else:groups.append(dict(key=(kind,s,w,fam),w=DW,h=DH,L=list(L),who=(cls,name)))
    for g in groups:
        kind,s,w,fam=g['key'];DW,DH=g['w'],g['h'];t,b=M.db[s];box,fs,_=shape(t,b);a,j,e,_c=fs[0]
        if kind=='cut':
            key=next((q for q in made if q[0]==fam and .97<DW/q[1]<1.03 and abs(DH-q[2])<=max(1,.03*q[2])),(fam,round(DW),round(DH)))
            if key not in made:r=lossless(next(ids),arr=np.clip(cut(fam,max(4,round(DW)),max(4,round(DH))),0,255).round().astype(np.uint8));made[key]=r[0];pre=[r[1]]
            else:pre=[]
            ref=made[key]
        else:
            p=pixels(bm[u16(b,j+1)]);d=2 if kind in('rod','grain') else 1.5;arr=(rod if kind=='rod' else grain if kind=='grain' else leaf)(p,round(DW*d),round(DH*d));r=lossless(next(ids),arr=arr.round().astype(np.uint8));pre=[r[1]];ref=r[0]
        ns=next(ids);nb=w16(ns)+b[2:j]+image_fill(None,ref,box)+b[e:];new=[tag(t,nb)]
        g['pre']=pre;g['new']=new;target=ns
        if w is not None:
            nw=next(ids);body=M.db[w][1];q=[w16(nw)+body[2:4]]
            for a_,v,h in tags(body,4):q.append(tag(a_,setchar(a_,v,ns)) if a_ in(26,70) and obj(a_,v)[0]==s else h+v)
            new.append(tag(39,b''.join(q)));target=nw
        g['new']=list(new)
        after[w if w is not None else s]+=new;g['src']=w if w is not None else s
        for q,i in g['L']:swapc[q,i]=target
        if log is not None:log.append((f,s,g['who'],kind,fam,round(DW),round(DH),len(g['L'])))
    # where every use of a piece gets a new picture, the largest use keeps the piece's own number
    rows=collections.Counter((k,i) and r['char'] for k,rs in T.items() for i,r in enumerate(rs));inplace={}
    for src in {g['src'] for g in groups}:
        mine=[g for g in groups if g['src']==src]
        if sum(len(set(g['L'])) for g in mine)!=rows[src]:continue
        g=mine[0];L=after[src];new=g['new'] if g['new'][0] in L else None
        if new is None:continue
        for x in new:L.remove(x)
        for q in g['L']:swapc.pop(q,None)
        last=new[-1];n=u16(last)&63;h=6 if n==63 else 2;t0=u16(last)>>6
        inplace[src]=[*new[:-1],tag(t0,w16(src)+last[h+2:])]
    bits=[x for g in groups for x in g['pre']];out=[];seen=False
    def edit(k,start,seq):
        n=0;q=[]
        for a,v,h in seq:
            if a in(26,70) and obj(a,v)[0] is not None:
                if (k,n) in swapc:h,v=b'',tag(a,setchar(a,v,swapc[k,n]))
                n+=1
            q.append(h+v)
        return q
    rootn=0
    for t,b,h in ts:
        k=u16(b) if t in(2,22,32,83,39) else None
        if bits and k in {g['src'] for g in groups}:out+=bits;bits=[]          # the pictures, before the first shape that needs them
        if k in inplace:
            assert not any(q==k for q,i in swapc);out+=inplace.pop(k)
        elif t==39 and any(q==k for q,i in swapc):out.append(tag(39,b[:4]+b''.join(edit(k,4,tags(b,4)))))
        elif t in(26,70) and obj(t,b)[0] is not None:
            out.append(tag(t,setchar(t,b,swapc[0,rootn])) if (0,rootn) in swapc else h+b);rootn+=1
        else:out.append(h+b)
        if k in after:out+=after.pop(k)
    assert not after and not bits and not inplace
    r=pack(raw,hd,out)
    return prune(r),len(groups)
def prune(raw):
    """drop shapes, wrappers and pictures of ours that nothing uses any more"""
    while True:
        hd,ts=unpack(raw);cls=set();ref=collections.Counter()
        for t,b,_ in ts:
            if t in(76,56):
                n=u16(b);i=2
                for _ in range(n):c=u16(b,i);e=b.index(b'\0',i+2);cls.add(c);i=e+1
            if t==39:
                for a,v,_h in tags(b,4):
                    if a in(26,70):
                        o=obj(a,v)
                        if o[0] is not None:ref[o[0]]+=1
            elif t in(26,70):
                o=obj(t,b)
                if o[0] is not None:ref[o[0]]+=1
            elif t in(2,22,32,83):
                for a,j,e,c in shape(t,b)[1]:
                    if a>=64:ref[u16(b,j+1)]+=1
        B=bitmaps(raw);mine={i for i,q in B.items() if q not in ALL};dead=set()
        for t,b,_ in ts:
            k=u16(b) if len(b)>1 else None
            if t==36 and k in mine and not ref[k] and k not in cls:dead.add(k)
            if t in(2,22,32,83) and not ref[k] and k not in cls and any(a>=64 and u16(b,j+1) in mine for a,j,e,c in shape(t,b)[1]):dead.add(k)
        if not dead:return raw
        raw=pack(raw,hd,[h+b for t,b,h in ts if not(t in(2,22,32,83,36,39) and u16(b) in dead)])
def MINESHAPE(ts,mine):
    return {u16(b) for t,b,_ in ts if t in(2,22,32,83) and any(a>=64 and u16(b,j+1) in mine for a,j,e,c in shape(t,b)[1])}
if __name__=='__main__':
    A,O,ed=sys.argv[1:4];A=A.rstrip('/')+'/';os.makedirs(O,exist_ok=True);log=[];tot=0;d0=d1=0
    for f in sys.argv[4:] or sorted(x for x in os.listdir(A) if x.endswith(('.swf','.gfx'))):
        if f.startswith('fonts'):r,n=open(A+f,'rb').read(),0
        else:r,n=run(A,f,ed,log)
        open(O+'/'+f,'wb').write(r);tot+=bool(n);d0+=os.path.getsize(A+f);d1+=len(r)
    json.dump(log,open(f'/work/core/resize_{ed}.json','w'));print(tot,'files changed,',len(log),'new panels, size %.1f -> %.1f MB'%(d0/1e6,d1/1e6))
