"""Flat blocks of colour become materials: python3 dress.py dir [files] [--list] (in place)
RULES says which: movie, clip or path, the block's colour on screen, its size, and what it is made of. Each block is drawn for the size it is really shown at and for the colour it had,
so letters keep their contrast. Works on finished movies, after room.py and clear.py; run clear.py and safe.py again afterwards.
Materials: panel, plain (panel without the tooled line), plate, choice, dark, sign (painted board), hide (dyed leather), sheet (paper), press0/press1, slot0/slot1, gilt, clear (nothing).
gone hides a piece, tone:c gives a line or a thin frame another colour; both leave the vector shape as it is.
sign, hide and sheet take the block's own colour, aged a little, or the one after the colon."""
import sys,os,re,json,collections;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font']
import numpy as np,cv2,cairocffi as cairo
from movie import *
from rack import Mov,rect_shape,SAFE
from meters3 import with_cx,cxform,mat
from resize import prune
import swfdraw as SD,places as PL,parts3 as P3,resize as RS
import dressrules
ART='/work/art/out/';hx=lambda c:'%02x%02x%02x'%tuple(int(max(0,min(255,round(v)))) for v in c[:3]);unhx=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],np.float32)
def aged(c):
    """the same colour as old paint: a little darker, a little browner; light ones only warmer"""
    c=np.array(c[:3],np.float32);l=c@np.array([.3,.59,.11])/255;k=.80 if l<.5 else .80+(l-.5)*.5;w=np.array([122,88,56],np.float32)/255;o=c*min(k,.96);return o*.86+o.mean()*w*.24*1.15
# ---- pictures
_t={}
VEIL=dict(sign=.55,hide=.9,sheet=1.)
RIM=dict(sign=12,hide=16,sheet=24)
CALM=dict(sign=.8,hide=.42,sheet=.75)                                         # how much of the broad light and dark patches stays
def twin(name,c,scale):
    """the photographed pair in one colour, at one of the three scales the panels use: fine detail, and the broad patches apart, so that a cut leaves no seam"""
    k=(name,hx(c),scale)
    if k not in _t:
        if len(_t)>24:_t.clear()
        if name not in _t:z=np.load(ART+'t_%s.npz'%name);_t[name]=(z['b'].astype(np.float32),z['m'].astype(np.float32)/255*1.25,z['al'].astype(np.float32))
        b,m,al=_t[name];q=np.clip(b[...,::-1]*VEIL[name]+np.array(c[:3],np.float32)[::-1]*m[...,None],0,255);H,W=al.shape;r=RIM[name]*2
        f=8;w=np.zeros((H,W),np.float32);w[r:H-r,r:W-r]=1;lo=lambda x:cv2.GaussianBlur(cv2.resize(x,(W//f,H//f),interpolation=cv2.INTER_AREA),(0,0),22/f)
        L=lo(q*w[...,None])/np.maximum(lo(w),1e-3)[...,None];mean=q[r:H-r,r:W-r].mean((0,1));L=mean*(np.maximum(L,1)/mean)**CALM[name];true=cv2.resize(lo(q*w[...,None])/np.maximum(lo(w),1e-3)[...,None],(W,H),interpolation=cv2.INTER_CUBIC)
        q=np.dstack([np.clip(q/np.maximum(true,2),0,6),al])
        if scale!=2:q=cv2.resize(q,None,fx=scale/2,fy=scale/2,interpolation=cv2.INTER_AREA)
        _t[k]=(q,L)
    return _t[k]
def cutidx(m,w,h,c,bead=0):
    """corners true, edges and field taken from the middle, longer if need be; with a bead the field runs on under the rim and the two melt together behind it"""
    H,W=m.shape[:2]
    if w>W or h>H:m=RS.extend(RS.extend(m,max(w+8,W),1) if w>W else m,h+8,0) if h>H else RS.extend(m,w+8,1);H,W=m.shape[:2]
    cx=min(c,w//2);cy=min(c,h//2);r=np.random.default_rng(w*7919+h);iw,ih=w-2*cx,h-2*cy;X=cx+int(r.integers(0,max(1,W-2*cx-iw+1)));Y=cy+int(r.integers(0,max(1,H-2*cy-ih+1)))
    if bead:                                                                    # where the cut shows least
        g=m[...,1]
        def best(g,c,n):
            N=g.shape[1];k=N-2*c-n+1
            if k<2 or n<2:return c
            e=np.abs(g[:,c:c+k]-g[:,c:c+1]).mean(0)+np.abs(g[:,c+n-1:c+n-1+k]-g[:,N-c-1:N-c]).mean(0);q=np.argsort(e)[:max(1,min(6,k//40))];return c+int(q[int(r.integers(0,len(q)))])
        X=best(np.vstack([g[:cy],g[-cy:]]),cx,iw);Y=best(np.vstack([g[:,:cx].T,g[:,-cx:].T]),cy,ih)
    xs=np.r_[np.arange(cx),np.arange(X,X+iw),np.arange(W-cx,W)];ys=np.r_[np.arange(cy),np.arange(Y,Y+ih),np.arange(H-cy,H)];o=m[np.ix_(ys,xs)].copy()
    if bead and min(w,h)>4*bead:
        fx=np.abs(np.arange(X-cx,X-cx+w)-c)+c;fy=np.abs(np.arange(Y-cy,Y-cy+h)-c)+c;fx=np.where(fx>W-1-c,2*(W-1-c)-fx,fx).clip(c,W-1-c);fy=np.where(fy>H-1-c,2*(H-1-c)-fy,fy).clip(c,H-1-c);f=m[np.ix_(fy,fx)]
        y,x=np.mgrid[0:h,0:w].astype(np.float32);d=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y));t=np.clip((d-bead)/max(1,min(cx,cy)-bead),0,1)[...,None];t=t*t*(3-2*t);o[...,:3]=o[...,:3]*(1-t)+f[...,:3]*t
    return o
BEAD=dict(sign=4,hide=6,sheet=9)
def nine(m,w,h,c,sc=1,bead=0):
    """a piece at another size"""
    w=max(4,int(round(w)));h=max(4,int(round(h)))
    if not isinstance(m,tuple):return cutidx(m,w,h,c)
    d,L=m;o=cutidx(d,w,h,c,bead);lh,lw=L.shape[:2];r=np.random.default_rng(w*31+h);a,b=min(lw,max(3,round(w/8*2/sc))),min(lh,max(3,round(h/8*2/sc)));x,y=int(r.integers(0,lw-a+1)),int(r.integers(0,lh-b+1))
    o[...,:3]=np.clip(o[...,:3]*cv2.resize(L[y:y+b,x:x+a],(w,h),interpolation=cv2.INTER_CUBIC),0,255);return o
def scale_of(w,h):return 2 if w*h<=40000 else 1.5 if w*h<=110000 else 1.3334 if w*h<1.5e6 else 1.0417
def lamp(o,a=1.10,b=.22):
    h,w=o.shape[:2];y,x=np.mgrid[0:h,0:w].astype(np.float32);o[...,:3]*=(a-b*np.clip(np.hypot((x-w*.36)/w*1.05,(y-h*.22)/h*.95),0,1))[...,None];return o
def material(spec,w,h,col,sc):
    """BGRA float picture of w x h units"""
    if '~' in spec:
        z=spec.replace('~','');q=material(z,w+60,h+60,col,sc);d=round(30*sc);return q[d:d+max(2,round(h*sc)),d:d+max(2,round(w*sc))]
    n,_,c=spec.partition(':');n,_,tw=n.partition('/');turn='v' in tw;fine=float(re.sub('[^0-9.]','',tw) or 1);W,H=(h,w) if turn else(w,h);c=unhx(c) if c else aged(col)
    if n in('panel','plain','plate','choice','dark'):
        fam='panel' if n=='plain' else n;q=lambda W,H:np.clip(RS.cut(fam,W,H),0,255)
        if n=='plain':
            old=P3.cut;P3.cut=lambda *a,**k:old(*a,**dict(k,plain=True))
            try:o=q(W/fine,H/fine)
            finally:P3.cut=old
        else:o=q(W/fine,H/fine)
    elif n in('sign','hide','sheet'):
        o=nine(twin(n,c,sc),W*sc/fine,H*sc/fine,int(RIM[n]*sc),sc,int(BEAD[n]*sc));o=lamp(o,*((1.06,.16) if n!='hide' else (1.10,.24)))
    elif n[:5]=='press':
        o=cv2.imread(ART+'c_%s.png'%n,-1).astype(np.float32);o=o if sc==2 else cv2.resize(o,None,fx=sc/2,fy=sc/2,interpolation=cv2.INTER_AREA);o=nine(o,W*sc,H*sc,int(26*sc/2*2))
    elif n[:4]=='slot':
        o=cv2.imread(ART+'c_%s.png'%n,-1).astype(np.float32);k=4 if max(W,H)<=100 else 2;o=o if k==4 else cv2.resize(o,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);o=nine(o,W*k,H*k,int(9*k)) if abs(W-80)>3 or abs(H-80)>3 else o
    elif n=='gilt':o=np.dstack([gold(max(2,round(H*sc)),max(2,round(W*sc))),np.full((max(2,round(H*sc)),max(2,round(W*sc))),255,np.float32)])
    elif n=='flat':o=np.zeros((max(1,round(H*sc)),max(1,round(W*sc)),4),np.float32);o[...,:3]=np.array(col[:3])[::-1];o[...,3]=255
    elif n=='clear':o=np.zeros((max(1,round(H*sc)),max(1,round(W*sc)),4),np.float32)
    else:raise ValueError(spec)
    if turn:o=np.rot90(o)[:,:].copy()
    return o
def over(dst,src,x,y):
    h,w=src.shape[:2];H,W=dst.shape[:2];x=max(0,min(x,W-1));y=max(0,min(y,H-1));w=min(w,W-x);h=min(h,H-y);s=src[:h,:w];d=dst[y:y+h,x:x+w];a=s[...,3:]/255;b=d[...,3:]/255;o=a+b*(1-a);d[...,:3]=(s[...,:3]*a+d[...,:3]*b*(1-a))/np.maximum(o,1e-5);d[...,3:]=o*255
def trace(edges,x0,y0,kx,ky,W,H,line=0):
    s=cairo.ImageSurface(cairo.FORMAT_A8,W,H);g=cairo.Context(s);g.scale(kx,ky);g.translate(-x0,-y0);SD.path(g,edges)
    if line:g.set_line_width(line);g.set_line_join(cairo.LINE_JOIN_MITER);g.stroke()
    else:g.set_fill_rule(cairo.FILL_RULE_EVEN_ODD);g.fill()
    return np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,s.get_stride())[:,:W].astype(np.float32)/255
def size(im,w,h):
    """to exact pixels, colours weighted by cover"""
    if im.shape[1]==w and im.shape[0]==h:return im
    a=im[...,3:]/255;q=cv2.resize(np.dstack([im[...,:3]*a,im[...,3]]),(w,h),interpolation=cv2.INTER_AREA if w<=im.shape[1] else cv2.INTER_CUBIC);q=np.clip(q,0,255);a=q[...,3:]/255;q[...,:3]=np.where(a>.004,q[...,:3]/np.maximum(a,.004),0);return np.clip(q,0,255)
_gold={}
def gold(h,w):
    if 'g' not in _gold:g=cv2.imread(ART+'m_gilt.png',-1)[34:132,110:600,:3].astype(np.float32);_gold['g']=g*np.array([.62,.72,.80])
    g=_gold['g'];return np.tile(g,(h//g.shape[0]+1,w//g.shape[1]+1,1))[:h,:w]
# ---- reading a movie
class Look:
    def __init__(s,p):
        s.M=Mov(p);s.S_=lambda w:[obj(a,v)[0] for a,v,_ in tags(s.M.db[next(obj(a2,v2)[0] for a2,v2,_ in tags(s.M.db[w][1],4) if a2 in(26,70))][1],4) if a in(26,70) and s.M.db.get(obj(a,v)[0],[0])[0] in(2,22,32,83)] if s.M.db[next(obj(a2,v2)[0] for a2,v2,_ in tags(s.M.db[w][1],4) if a2 in(26,70))][0]==39 else [];s.M.cls_=lambda n:next((k for c,k in s.M.cls.items() if c.split('.')[-1]==n),None);s.D=SD.Movie(p);s.T={};s.grid={u16(b) for t,b,_ in s.M.ts if t==78};s.inv={v:k.split('.')[-1] for k,v in s.M.cls.items()};s.T=PL.timeline(s.D);s.par=collections.defaultdict(list)
        for k,R in s.T.items():
            for r in R:s.par[r['char']].append((k,r))
        s.memo={}
    def up(s,k,d=0,seen=()):
        """largest scale a clip reaches through the clips around it"""
        if k==0 or d>9 or k in seen:return 1,1
        if k not in s.memo:
            c=[(1,1)] if not s.par.get(k) else []
            for q,r in s.par.get(k,[]):ux,uy=s.up(q,d+1,seen+(k,));bx,by=PL.big(r['ms']);c.append((ux*bx,uy*by))
            s.memo[k]=max(c,key=lambda z:z[0]*z[1])
        return s.memo[k]
    def tint(s,k,d=0,seen=()):
        """does a clip around it recolour everything?"""
        if k==0 or d>9 or k in seen:return False
        for q,b in s.colours.get(k,()):
            if b or s.tint(q,d+1,seen+(k,)):return True
        return False
    def body(s,k):return s.M.db[k][1][4:] if k else b''.join((h or b'')+b for t,b,h in s.M.ts if t in(1,26,70,5,28,43))
    def unit(s,k,d=0):
        """a clip that holds nothing but one shape: (shape, matrix, colour transform, chain of clips)"""
        x=s.M.db.get(k)
        if not x or d>4:return None
        if x[0] in(2,22,32,83):return k,(1,1,0,0,0,0),SD.ID,()
        if x[0]!=39 or k in s.inv:return None
        L=[(a,v) for a,v,_ in tags(x[1],4)];P=[(a,v) for a,v in L if a in(26,70)]
        if len(P)!=1 or sum(a==1 for a,_ in L)!=1 or any(a in(43,12,59,82) for a,_ in L):return None
        o=obj(*P[0]);u=s.unit(o[0],d+1) if o[0] is not None and not o[5] else None
        return u and (u[0],T_mul(o[3] or(1,1,0,0,0,0),u[1]),SD.mulc(o[4] or SD.ID,u[2]),(k,)+u[3])
    def scan(s):
        """[dict(host, tag index, depth, name, label, unit, matrix, colour transform, new = the tag brings the clip)]"""
        out=[];s.colours=collections.defaultdict(list);flat=lambda c:c is not None and any(abs(a-256)>10 for a in c[0][:3])|any(abs(a)>6 for a in c[1][:3])
        for k in [0]+[k for k,x in s.M.db.items() if x[0]==39]:
            at={};lab='';fr=1
            for i,(a,v,_) in enumerate(tags(s.body(k),0)) if k or s.body(0) else ():
                if a==43:lab=v[:v.index(b'\0')].decode('latin1')
                elif a==1:fr+=1
                elif a==28:at.pop(u16(v),None)
                elif a==5:at.pop(u16(v,2),None)
                elif a in(26,70):
                    o=obj(a,v);old=at.get(o[2]) if v[0]&1 else None;q=dict(host=k,i=i,depth=o[2],char=o[0] if o[0] is not None else old and old['char'],name=o[1] or (old and old['name']) or '',m=o[3] or(old and old['m']) or(1,1,0,0,0,0),cx=o[4] or(old and old['cx']) or SD.ID,label=lab,frame=fr,mask=o[5],new=o[0] is not None,has=o[4] is not None)
                    at[o[2]]=q
                    if q['char'] is None:continue
                    if o[0] is not None or o[4] is not None:s.colours[q['char']].append((k,flat(q['cx'])))
                    u=s.unit(q['char'])
                    if u:q['unit']=u;out.append(q)
        return out
def T_mul(a,b):
    ap=lambda m,p:(m[0]*p[0]+m[3]*p[1]+m[4],m[2]*p[0]+m[1]*p[1]+m[5]);return (a[0]*b[0]+a[3]*b[2],a[2]*b[3]+a[1]*b[1],a[2]*b[0]+a[1]*b[2],a[0]*b[3]+a[3]*b[1],*ap(a,(b[4],b[5])))
gx=lambda m:(m[0]**2+m[2]**2)**.5
gy=lambda m:(m[1]**2+m[3]**2)**.5
def ext(E):
    """box of an outline in units, curves as far as they really bulge"""
    X=[];Y=[]
    for a,c,b in E:
        for o,i in((X,0),(Y,1)):
            o+=[a[i],b[i]]
            if c is not None:
                d=a[i]-2*c[i]+b[i];t=(a[i]-c[i])/d if d else -1
                if 0<t<1:o.append((1-t)**2*a[i]+2*t*(1-t)*c[i]+t*t*b[i])
    return min(X)/20,max(X)/20,min(Y)/20,max(Y)/20
def parts(e):
    """one fill with several separate boxes in it is several blocks, unless there are many (stripes, letters) or one lies in another (frames)"""
    C=list(SD.chain(e));B=[(min(p[0][0] for p in c),max(p[0][0] for p in c),min(p[0][1] for p in c),max(p[0][1] for p in c)) for c in C]
    if len(C)>6 or len(C)<2 or any(i!=j and a[0]<b[1]-20 and b[0]<a[1]-20 and a[2]<b[3]-20 and b[2]<a[3]-20 for i,a in enumerate(B) for j,b in enumerate(B)):return [e]
    return C
def blocks(D,k,cx):
    """a shape's fills: (kind, colour with opacity, box, area, edges)"""
    F,L,P,Q=D.shape(k);o=[]
    for i,e in sorted(P.items()):
        f=F[i-1];b=ext(e)
        if f[0]=='b':o.append(('b',None,b,0,e));continue
        c=f[1] if f[0]=='c' else max(f[3],key=lambda s:s[1][3])[1]
        for e in parts(e):
            ar=abs(sum(a[0]*q[1]-q[0]*a[1] for a,_,q in e))/800;o.append((f[0],SD.cx(c,cx),ext(e),ar,e))
    return o,[(L[i-1],e) for i,e in sorted(Q.items())]
def rule(R,stem,q,inv,c,w,h,al,full=1.,kind='fill',count=1):
    path='%s/%s/%s/%s'%(stem,inv.get(q['host'],q['host'] or 'root'),q['name'],q['label'])
    for r in R:
        if r['k']==kind and count<=r['of'] and r['f'][0]<=full<=r['f'][1] and r['m'].match(stem) and (r['c'] is None or r['c'].fullmatch(hx(c))) and r['s'][0]<=w<=r['s'][1] and r['s'][2]<=h<=r['s'][3] and r['a'][0]<=al<=r['a'][1] and (r['p'] is None or r['p'].search(path)):return r
def run(p,log=None,listing=False):
    f=os.path.basename(p);stem=f.rsplit('.',1)[0].replace('_lrg','');R=[r for r in dressrules.RULES if r['m'].match(stem)]
    s=Look(p);M=s.M;Q=s.scan();want={};tones={};n=0
    for q in Q:
        k,um,uc,ch=q['unit']
        if q['mask']:continue
        cx=SD.mulc(q['cx'],uc);B,LN=blocks(s.D,k,((*cx[0][:3],256),(*cx[1][:3],0)));op=lambda b:max(0,min(1,(b[1][3]*cx[0][3]/256+cx[1][3])/255))
        mix=any(b[0]=='b' for b in B)
        if not B and not LN or mix and(q['cx'][0][:3]!=(256,256,256) or any(q['cx'][1][:3])):continue
        ux,uy=s.up(q['host']);tr=next((r for r in s.T[q['host']] if r['char']==q['char'] and r['depth']==q['depth']),None);bx,by=PL.big(tr['ms']) if tr else(gx(q['m']),gy(q['m']));sx,sy=ux*bx*gx(um),uy*by*gy(um)
        got=[]
        for kind,c,b,ar,e in B:
            if kind=='b':got.append(None);continue
            w,h=(b[1]-b[0])*sx,(b[3]-b[2])*sy;got.append(rule(R,stem,q,s.inv,c,w,h,op((0,c)),ar/max((b[1]-b[0])*(b[3]-b[2]),1e-3),count=len(B)))
        if not B:
            (wd,lf),e=LN[0];X=[p[0]/20 for z in e for p in(z[0],z[2])];Y=[p[1]/20 for z in e for p in(z[0],z[2])];c=lf[1] if lf[0]=='c' else lf[3][0][1];g=rule(R,stem,q,s.inv,c,(max(X)-min(X))*sx,(max(Y)-min(Y))*sy,op((0,c)),0,'line')
            if g:tones[q['host'],q['i']]=(q,g,cx,uc,('line',c))
            continue
        if not mix and any(g and g['mat'][:4] in('gone','tone') for g in got):tones[q['host'],q['i']]=(q,next(g for g in got if g),cx,uc,B[0][:2]);continue
        if not any(got):continue
        if s.tint(q['host']) and not any(g and g['force'] for g in got):mix or print('  TINTED by a clip around it, left:',f,s.inv.get(q['host'],q['host']),q['name'],[b[1] and hx(b[1]) for b in B]);continue
        if (set(ch)|{q['host']})&s.grid and not any(g and g['force'] for g in got):print('  nine-slice, left:',f,s.inv.get(q['host'],q['host']),q['name'],[b[1] and hx(b[1]) for b in B]);continue
        if mix:got=[g and dict(g,t=True,mix=True) for g in got]
        if any(g and g['trim'] for g in got) and len(B)==1:                      # a panel that runs on under the next one ends before it
            b=B[0][2];b=(b[0],b[1],b[2],b[3]-got[0]['trim']/sy);B=[(*B[0][:2],b,(b[1]-b[0])*(b[3]-b[2]),B[0][4])];LN=[];got=[dict(got[0],box=True)]
        if any(g and g['whole'] for g in got) and len(B)==1 and LN:
            X=[p[0]/20 for _,e in LN for z in e for p in(z[0],z[2])];Y=[p[1]/20 for _,e in LN for z in e for p in(z[0],z[2])];b=B[0][2];b=(min(b[0],min(X)),max(b[1],max(X)),min(b[2],min(Y)),max(b[3],max(Y)));B=[(B[0][0],B[0][1],b,(b[1]-b[0])*(b[3]-b[2]),B[0][4])];LN=[];got=[dict(got[0],box=True)]
        want[q['host'],q['i']]=(q,k,um,cx,ch,B,LN,sx,sy,got)
    # a clip that is only a wrapper is dealt with where it is placed, unless somebody else still shows it as it was
    done=collections.defaultdict(set);uses=collections.defaultdict(set)
    for q in Q:
        if q['new']:uses[q['char']].add((q['host'],q['i']))
    for (h,i),v in want.items():
        for c in v[4][:1]:done[c].add((h,i))
    covered=set(done)
    for _ in range(4):
        for (h,i),v in list(want.items()):
            if h in covered:del want[h,i];covered|={v[0]['char']} if v[4] else set()
    if listing:
        seen=collections.Counter()
        for (h,i),(q,k,um,cx,ch,B,LN,sx,sy,got) in want.items():
            z=(s.inv.get(h,h),q['name'],k,[('PIC',) if b[1] is None else (hx(b[1]),round(b[1][3]/255*cx[0][3]/256+cx[1][3]/255,2),round((b[2][1]-b[2][0])*sx),round((b[2][3]-b[2][2])*sy),g and g['mat']) for b,g in zip(B,got)].__repr__());seen[z]+=1
        for (h,i),(q,g,cx,uc,b) in tones.items():seen[s.inv.get(h,h),q['name'],q['unit'][0],b[0]+' '+hx(b[1]),g['mat']]+=1
        for z,c in seen.items():print(f,*z,'x%d'%c if c>1 else '')
        return len(want)
    made={};edits=collections.defaultdict(dict)
    for (h,i),(q,k,um,cx,ch,B,LN,sx,sy,got) in want.items():
        # colours of one place under the same clip that only differ in opacity share a picture
        top=max(b[1][3] if b[1] else 255 for b in B) or 1;grow=next((g['grow'] for g in got if g and g['grow']),None);x0,x1,y0,y1=min(b[2][0] for b in B),max(b[2][1] for b in B),min(b[2][2] for b in B),max(b[2][3] for b in B)
        far=False                                                               # an outline that runs around more than the fill keeps its place
        for (wd,lf),e in LN if not grow else ():
            z=ext(e)
            if lf[0]=='c' and lf[1][3]>8 and(z[0]<x0-1.5 or z[1]>x1+1.5 or z[2]<y0-1.5 or z[3]>y1+1.5):far=True;x0,x1,y0,y1=min(x0,z[0]-wd/2),max(x1,z[1]+wd/2),min(y0,z[2]-wd/2),max(y1,z[3]+wd/2)
        if grow:sx,sy=grow[0]/(x1-x0),grow[1]/(y1-y0)
        key=(k,ch,round(sx,3),round(sy,3),tuple(map(lambda v:round(v,1),B[0][2])),tuple((b[1] and hx(b[1]),b[1] and round(b[1][3]/top,2),g and g['mat'],g and g['al']) for b,g in zip(B,got)))
        if key not in made:far and os.environ.get('FAR') and print('  outline runs further:',f,s.inv.get(h,h),q['name'],k,[round(v) for v in(x0,x1,y0,y1)],'shared' if any(g and g['t'] for g in got) else '');made[key]=shared(s,k,ch,B,LN,sx,sy,got,top) if any(g and g['t'] for g in got) else build(s,k,um,ch,B,LN,sx,sy,got,(x0,x1,y0,y1),top,far);n+=1
        gain=next((g['al'] for g in got if g and g['al'] is not None),1);edits[h][i]=(made[key],max(0,min(255,round(256*gain*(top*cx[0][3]/256+cx[1][3])/255))))
    for (h,i),(q,g,cx,uc,b) in tones.items():
        if h in covered or (h,i) in edits.get(h,{}):continue
        a,ad=q['cx'][0][3],q['cx'][1][3];n+=1
        if g['mat']=='gone':edits[h][i]=(None,None,((*q['cx'][0][:3],0),(*q['cx'][1][:3],0)));continue
        to=unhx(g['mat'][5:]);k=g['al'] if g['al'] is not None else 1;edits[h][i]=(None,None,((0,0,0,min(256,round(a*k))),(*[int(v) for v in to],ad)))
    n+=repaint(s,Q,edits,stem)
    if stem not in DROWNED:n+=undrown(s,Q,edits)
    back(s,Q,edits,f)
    for h,E in edits.items():apply(s,h,E)
    if stem in SPECIAL:n+=SPECIAL[stem](s)
    if n or tones:r=M.out();open(p,'wb').write(prune(r))
    if log is not None:log.append((f,len(want),n))
    return n
def back(s,Q,edits,f):
    """a placement lives on through later frames; where one state is dressed and a later one is not, the later one gets its own shape and colour back"""
    st={}
    for q in sorted(Q,key=lambda q:(str(q['host']),q['i'])):
        k=(q['host'],q['depth']);e=edits.get(q['host'],{}).get(q['i'])
        if q['new']:st[k]=None
        if e:st[k]=(q['char'] if e[0] is not None else (st.get(k) or (None,))[0],)
        elif st.get(k):edits[q['host']][q['i']]=(st[k][0],None,q['cx']);st[k]=None;a=(q['cx'][0][3]/256+q['cx'][1][3]/255);a>.04 and print('  kept as it was:',f,s.inv.get(q['host'],q['host']),q['name'],q['label'],hx([q['cx'][0][i]*.6+q['cx'][1][i] for i in range(3)]),round(a,2))
def repaint(s,Q,edits,stem):
    M=s.M;n=0;R=[r for r in dressrules.REPAINT if r[0].match(stem)]
    for q in Q if R else []:
        r=next((r for r in R if r[1].match(s.inv.get(q['host'],'')) and r[2].match(q['label'])),None);k,um,uc,ch=q['unit']
        if not r or q['mask'] or not q['new'] or not fills(M,k):continue
        b=[v/20 for v in shape(*M.db[k][:2])[0]];ux,uy=s.up(q['host']);tr=next((t for t in s.T[q['host']] if t['char']==q['char'] and t['depth']==q['depth']),None);bx,by=PL.big(tr['ms']) if tr else(1,1);w,h=(b[1]-b[0])*ux*bx*gx(um),(b[3]-b[2])*uy*by*gy(um)
        if w<200 or h<20:continue
        sc=scale_of(w,h);p=pic(M,size(material(r[3],w,h,(0,0,0),sc),round(w*sc),round(h*sc)));j=next(M.ids);edits[q['host']][q['i']]=(wrapped(s,k,ch,j,[p[1],rect_shape(j,p[0],(b[0],b[2],b[1]-b[0],b[3]-b[2]))]),255);n+=1
    return n
def undrown(s,Q,edits):
    """themed pictures that a colour change paints over completely (nothing of them times zero, plus a colour): the colour stays, but as a shift of the picture, so its grain and rim show;
    light ones, the chosen rows, get the parchment instead"""
    M=s.M;n=0;mean={};made={}
    for q in Q:
        k,um,uc,ch=q['unit'];c=q['cx'];h,i=q['host'],q['i']
        if q['mask'] or i in edits.get(h,{}) or max(c[0][:3])>40 or max(c[1][:3])<5 or uc and(min(uc[0][:3])<250 or max(map(abs,uc[1][:3]))>4):continue
        ids=fills(M,k)
        if len(ids)!=1 or len([f for f in shape(*M.db[k][:2])[1] if f[0]<64]):continue
        b=[v/20 for v in shape(*M.db[k][:2])[0]];ux,uy=s.up(h);tr=next((r for r in s.T[h] if r['char']==q['char'] and r['depth']==q['depth']),None);bx,by=PL.big(tr['ms']) if tr else(gx(q['m']),gy(q['m']));w,hh=(b[1]-b[0])*ux*bx*gx(um),(b[3]-b[2])*uy*by*gy(um)
        if w<120 and hh<40 or w<40 or hh<14:continue
        if ids[0] not in mean:
            im=s.D.image(ids[0])
            if not im:continue
            a=im[2].reshape(-1,4).astype(np.float32);o=a[:,0]>200;mean[ids[0]]=a[o][:,1:].mean(0) if o.sum()>50 else None
        mu=mean[ids[0]]
        if mu is None:continue
        to=np.array(c[1][:3],np.float32)+mu*np.array(c[0][:3],np.float32)/256;to=OLDER.get(hx(to),to)
        if to.mean()>175 and 0<=to[0]-to[2]<90 and to[0]>=to[1]>=to[2] and c[0][3]>230 and c[1][3]==0 and w>250:
            key=(k,ch,round(w),round(hh))
            if key not in made:
                sc=scale_of(w,hh);r=pic(M,size(material('choice',w,hh,(0,0,0),sc),round(w*sc),round(hh*sc)));j=next(M.ids);made[key]=wrapped(s,k,ch,j,[r[1],rect_shape(j,r[0],(b[0],b[2],b[1]-b[0],b[3]-b[2]))])
            edits[h][i]=(made[key],min(255,round(c[0][3])));n+=1;continue
        if to.mean()<mu.mean():m=int(np.clip(256*to.mean()/mu.mean(),90,256));edits[h][i]=(None,None,((m,m,m,c[0][3]),(0,0,0,c[1][3])));n+=1;continue
        edits[h][i]=(None,None,((256,256,256,c[0][3]),(*[int(round(float(x))) for x in to-mu],c[1][3])));n+=1
    return n
OLDER={'29a3b8':np.array([48,122,130],np.float32),'5f6e70':np.array([92,80,60],np.float32)}                                   # the game's cyan as old paint
DROWNED=set('securitymenu shieldthrottlecomponent chargenmenu'.split())              # left alone, or done by hand
def pic(M,o):
    """big pictures give up the last bit or two of their grain, which nobody sees and which is most of what they weigh"""
    o=np.clip(o,0,255)
    if o.shape[0]*o.shape[1]>2.5e5:
        k=2 if o[...,:3][o[...,3]>200].mean()<90 else 4;o=o.copy();o[...,:3]=np.minimum(255,np.round(o[...,:3]/k)*k)
    return M.pic(o)
def image(M,k,arr,shapes):
    """another picture under an old number, and the shapes that show it"""
    r=pic(M,arr);first=True
    for j,box in shapes:
        x=M.db[j];new=rect_shape(j,r[0],box);n=u16(new)&63;x[0],x[1],x[2]=32,new[6 if n==63 else 2:],None
        if first:M.before(j,r[1]);first=False
def tiers(s):
    """skill tree: the four shelves of a tab are dyed leather; what the tab does to their colour becomes a dimming of the same leather"""
    M=s.M;tab,row=M.cls_('SkillTab_7'),M.cls_('RowBG_8');n=0
    if not tab or not row:return 0
    last={};at={}
    for a,v,_ in tags(M.db[tab][1],4):
        if a in(26,70):
            o=obj(a,v)
            if o[0] is not None:at[o[2]]=o[1]
            q=at.get(o[2]) or ''
            if q.startswith('RowBG') and o[4]:last[q]=o[4][1][:3]
    inner=next(obj(a,v)[0] for a,v,_ in tags(M.db[row][1],4) if a in(26,70));u=s.unit(inner);box=[v/20 for v in shape(*M.db[u[0]][:2])[0]];w,h=box[1]-box[0],box[3]-box[2];ids={}
    for q,c in sorted(last.items()):
        o=material('hide',w,h,np.array(c,np.float32)*1.22,scale_of(w,h));r=pic(M,o);i=next(M.ids);j=next(M.ids);b=[w16(j)+M.db[row][1][2:4]]
        for a,v,hh in tags(M.db[row][1],4):b.append(tag(a,edit(a,v,i,SAFE)) if a in(26,70) else hh+v)
        M.before(tab,r[1],rect_shape(i,r[0],(box[0],box[2],w,h)),tag(39,b''.join(b)));ids[q]=j;n+=1
    at={}
    def fn(fr,lab,a,v,full,o):
        if not o:return
        if o[0] is not None:at[o[2]]=o[1]
        q=at.get(o[2]) or ''
        if q not in ids:return
        cx=o[4] and ((*[min(256,round(256*x/max(y,1))) for x,y in zip(o[4][1][:3],last[q])],min(255,o[4][0][3])),(0,0,0,o[4][1][3]));return tag(a,edit(a,v,ids[q] if o[0] is not None else None,cx))
    M.sprite(tab,fn);return n
def lab(s):
    """research laboratory: the brushed metal page is a drawing sheet in the menu frame, its title strip a mahogany board"""
    M=s.M;n=0
    for k,x in list(M.db.items()):
        if x[0] not in(2,22,32,83):continue
        try:b,fs,_=shape(x[0],x[1])
        except Exception:continue
        if len(fs)!=1 or fs[0][0]<64:continue
        x0,x1,y0,y1=[v/20 for v in b];w,h=x1-x0,y1-y0;im=s.D.image(u16(x[1],fs[0][1]+1))
        if not im or foreign_(s,u16(x[1],fs[0][1]+1)):continue
        if abs(w-1920)<2 and abs(h-1080)<2:
            a=im[2].astype(np.float32)[::40,::40]
            if a[...,0].mean()<250 or a[...,1:].mean()>225:
                if a[...,0].mean()<30 or a[...,0].mean()>200:gone.setdefault(id(M),set()).add(k)          # the shading and the grid of dots over it
                continue
            page=size(material('sheet:dccba6',1920,1080,(0,0,0),1.3334),2560,1440);sh=cv2.resize(P3.inner_shadow(),(2560,1440),interpolation=cv2.INTER_AREA);page[...,:3]*=1-.75*sh[...,None];fr=cv2.resize(P3.frame(),(2560,1440),interpolation=cv2.INTER_AREA);image(M,k,P3.over(page,fr),[(k,(x0,y0,w,h))]);n+=1
        elif w>1500 and h<140:
            o=np.zeros((round(h*1.5),round(w*1.5),4),np.float32);q=size(material('plate',w-102,h,(0,0,0),scale_of(w,h)),round((w-102)*1.5),round(h*1.5));o[:,66:66+q.shape[1]]=q;image(M,k,o,[(k,(x0,y0,w,h))]);n+=1      # between the sides of the frame
    G=gone.pop(id(M),())
    for k,x in list(M.db.items()):
        if x[0]==39 and any(obj(a,v)[0] in G for a,v,_ in tags(x[1],4) if a in(26,70)):M.sprite(k,lambda fr,lb,a,v,full,o:tag(a,edit(a,v,None,((256,256,256,0),(0,0,0,0)))) if o and o[0] in G else None)
    return n
gone={}
def foreign_(s,i):
    from safe import foreign
    if not hasattr(s,'own'):s.own=foreign(s.M.raw)
    return s.own(i)
def fills(M,k):
    """the pictures a shape shows"""
    x=M.db[k];return [u16(x[1],f[1]+1) for f in shape(x[0],x[1])[1] if f[0]>=64 and u16(x[1],f[1]+1)!=65535]
def beam(o,x,y,w,h,k):
    """a walnut moulding with its brass laid over a page"""
    q=size(material('plate/v' if h>w else 'plate',w,h,(0,0,0),1.3334),round(w*k),round(h*k));X,Y=round(x*k),round(y*k);sh=np.zeros(o.shape[:2],np.float32);cv2.rectangle(sh,(X,Y),(X+q.shape[1],Y+q.shape[0]),1,-1);sh=cv2.GaussianBlur(sh,(0,0),7*k)*.55;o[...,:3]*=1-sh[...,None];over(o,q,X,Y)
def record(s):
    """the character's file: a page of rag paper mounted round the room, its edge a walnut moulding; the footer another sheet"""
    M=s.M;n=0;k=1.3334;W,H=2560,1440;page=size(material('sheet:d2ceb4',1920,1080,(0,0,0),k),W,H)
    band=size(material('sheet:bdb99e',1920,199,(0,0,0),k),W,round(199*k));page[:band.shape[0]]=band
    sh=cv2.resize(P3.inner_shadow(),(W,H),interpolation=cv2.INTER_AREA);page[...,:3]*=1-.55*sh[...,None]
    c=M.cls_('Background_2');lab_={}
    for a,v,_ in tags(M.db[c][1],4):
        if a==43:cur=v[:-1].split(b'\0')[0].decode()
        elif a in(26,70):
            o=obj(a,v);j=o[0]
            if j is None or v[0]&64:continue
            for _ in range(3):
                if M.db[j][0]==39:j=next(obj(a2,v2)[0] for a2,v2,_ in tags(M.db[j][1],4) if a2==26)
            lab_[cur,o[2]]=j
    for q,j in sorted(lab_.items()):
        if not fills(M,j):continue
        if not n:                                                               # the same page whether the room is to the right or to the left of the edge at 622
            p=page.copy()
            for x in(608,622):beam(p,x,199,14,754,k)
            for y in(185,953):beam(p,0,y,1920,14,k)
            r=pic(M,p);M.before(min(lab_.values()),r[1])
        x=M.db[j];new=rect_shape(j,r[0],(0,0,1920,1080));m=u16(new)&63;x[0],x[1],x[2]=32,new[6 if m==63 else 2:],None;n+=1
    soft={j for q,j in lab_.items() if not fills(M,j) and M.db[j][0]!=39}
    def fn(fr,lb,a,v,full,o):
        if not o:return
        if o[0] in soft:return tag(a,edit(a,v,None,((256,256,256,0),(0,0,0,0))))
        if o[4] and o[4][1][0]>40 and o[2]==2:return tag(a,edit(a,v,None,((226,244,256,256),(0,0,0,0))))
    M.sprite(c,fn);c=M.cls_('BodyModifier_102')
    if c:M.sprite(c,lambda fr,lb,a,v,full,o:tag(a,edit(a,v,None,((*((244,240,226) if o[4][1][2]>170 else (214,212,200)),o[4][0][3]),(0,0,0,0)))) if o and o[4] and o[4][1][0]>100 and max(o[4][0][:3])<9 else None)
    # the two notes that ask for a yes: the same paper
    for c in ('CompleteConfirm','ConfirmDestroy'):
        def walk(i,d=0):
            for a,v,_ in tags(M.db[i][1],4):
                if a in(26,70):
                    j=obj(a,v)[0]
                    if j in M.db and M.db[j][0]==39 and d<4:yield from walk(j,d+1)
                    elif j in M.db and M.db[j][0] in(2,22,32,83):yield j
        for j in sorted(set(walk(M.cls_(c)))):
            b=[v/20 for v in shape(*M.db[j][:2])[0]]
            if fills(M,j) and b[1]-b[0]>700 and b[3]-b[2]>200:
                if ('note',j) in M.pics:continue
                M.pics['note',j]=1;w,h=b[1]-b[0],b[3]-b[2];image(M,j,size(material('sheet:d9d4bb',w,h,(0,0,0),1.3334),round(w*1.3334),round(h*1.3334)),[(j,(b[0],b[2],w,h))]);n+=1
    return n
def glaze(kind):
    """the grain of a material as a veil: laid over the game's own picture it turns a flat print into one on that material"""
    q=material(kind+':ffffff',1920,1080,(0,0,0),1.3334);g=size(q,2560,1440)[...,1];L=cv2.GaussianBlur(g,(0,0),30);t=g/np.maximum(L,1);t/=np.percentile(t,96);a=np.clip((1-t)*(1.5 if kind=='sheet' else 1.2),0,.8);sh=cv2.resize(P3.inner_shadow(),(2560,1440),interpolation=cv2.INTER_AREA);a=1-(1-a)*(1-.85*sh)
    return np.dstack([np.full((1440,2560,3),(6,9,13),np.float32),a*255])
def boards(s):
    """mission boards: each faction's print keeps its colours, on paper or on leather, behind the menus' walnut frame"""
    M=s.M;c=M.cls_('MissionBoard');ids={}
    for q in('sheet','hide'):r=pic(M,glaze(q));i=next(M.ids);M.before(c,r[1],rect_shape(i,r[0],(0,0,1920,1080)));ids[q]=i
    r=pic(M,cv2.resize(P3.frame(),(2560,1440),interpolation=cv2.INTER_AREA));f=next(M.ids);M.before(c,r[1],rect_shape(f,r[0],(0,0,1920,1080)))
    used={obj(a,v)[2] for a,v,_ in tags(M.db[c][1],4) if a in(26,70)};d1,d2=[d for d in range(5,12) if d not in used][:2];assert d1>4 and d2<12;st={'on':None}
    KIND=dict(Constellation='sheet',UnitedColonies='sheet',Ryujin='sheet')
    def put(d,i,move=False):return tag(26,bytes([(3 if move else 2)|8|(0 if move else 4)])+w16(d)+w16(i)+(b'' if move else mat(1,1,0,0))+cxform((256,256,256,255),(0,0,0,0)))
    def fn(fr,lb,a,v,full,o):
        if a!=43:return
        n=v[:-1].split(b'\0')[0].decode()
        if n=='Open':return
        want=KIND.get(n,'hide');out=full
        if st['on'] is None:out+=put(d1,ids[want])+put(d2,f)
        elif st['on']!=want:out+=put(d1,ids[want],True)
        st['on']=want;return out
    M.sprite(c,fn)
    # the veil over a mission that is already taken: grey glass again, not a board that hides the row
    for c,k in M.cls.items():
        if not c.split('.')[-1].startswith('RegisteredOverlay'):continue
        o=next(obj(a,v) for a,v,_ in tags(M.db[k][1],4) if a in(26,70));sh=obj(*next((a,v) for a,v,_ in tags(M.db[o[0]][1],4) if a in(26,70)))[0]
        if fills(M,sh):b=[v/20 for v in shape(*M.db[sh][:2])[0]];image(M,sh,np.full((8,8,4),(38,38,38,128),np.float32),[(sh,(b[0],b[2],b[1]-b[0],b[3]-b[2]))])
    return 3
def growing(s):
    """the cost panel of a recipe: one clip that a tween grows out of a corner and tints; leather in its place, and only its opacity still moves"""
    M=s.M;n=0
    for c in ('RecipeCostPanel','ComponentCostPanelNoButton'):
        c=M.cls_(c)
        if not c:continue
        P=[obj(a,v) for a,v,_ in tags(M.db[c][1],4) if a in(26,70)];top=collections.Counter()
        for o in P:
            if o[0] in M.db and M.db[o[0]][0]==39 and o[3] and o[3][0]<.2 and o[3][1]<.1 and not o[1]:top[o[0]]+=1
        for w in top:
            sh=next(iter(s.S_(w)),None)
            if sh is None:continue
            x0,x1,y0,y1=[v/20 for v in shape(*M.db[sh][:2])[0]];k=max([o[3][1] for o in P if o[3]] or [1]);h=min(1,k)*(y1-y0);o=size(material('plain',x1-x0,h,(0,0,0),1.3334),round((x1-x0)*1.3334),round(h*1.3334));r=pic(M,o);i=next(M.ids);j=next(M.ids)
            M.before(c,r[1],rect_shape(i,r[0],(x0,y0,x1-x0,y1-y0)),tag(39,w16(j)+w16(1)+tag(26,bytes([14])+w16(1)+w16(i)+mat(1,1,0,0)+cxform((256,256,256,250),(0,0,0,0)))+tag(1,b'')+tag(0,b'')));at={}
            def fn(fr,lb,a,v,full,o):
                if not o:return
                if o[0] is not None:at[o[2]]=o[0]
                if at.get(o[2])!=w:return
                return tag(a,edit(a,v,j if o[0] is not None else None,((256,256,256,max(0,min(256,o[4][0][3]))),(0,0,0,o[4][1][3])) if o[4] else None))
            M.sprite(c,fn);n+=1
    return n
def slate(s):
    """the head of a data slate: the board gets its right edge, the ruled boxes turn to brass"""
    n=relined(('d3dbdeff','c69d5aff'),('535f5dff','806640ff'),('828d8fff','806640ff'))(s);M=s.M
    for k,x in list(M.db.items()):
        if x[0]not in(2,22,32,83):continue
        F,L,P,Q=s.D.shape(k)
        for i,e in P.items():
            f=F[i-1];ids=fills(M,k)
            if f[0]!='b' or len(ids)!=1:continue
            b=ext(e);w,h=b[1]-b[0],b[3]-b[2]
            if not(300<w<420 and 200<h<280):continue
            im=s.D.image(ids[0])[2];sx,sy=f[2][0]/20*1.,f[2][1]/20*1.;W,H=round(w/sx),round(h/sy)
            if W>im.shape[1]+2 or H>im.shape[0]+2:continue
            o=np.zeros((*im.shape[:2],4),np.float32);q=size(material('plate',w,h,(0,0,0),1/sx),min(W,im.shape[1]),min(H,im.shape[0]));o[:q.shape[0],:q.shape[1]]=q
            from hudbuild import lossless
            y=next(t for t in M.ts if t[0] in(20,36) and u16(t[1])==ids[0]);t,v,_=next(tags(lossless(ids[0],arr=np.clip(o,0,255).round().astype(np.uint8))[1],0));y[0],y[1],y[2]=t,v,None;n+=1
    return n
def rows(s):
    """data rows of the planet cards: the ship's HUD tints the same clip, so the cards on foot and on the map get a copy of their own on dark wood"""
    M=s.M;n=0
    for w,x in list(M.db.items()):
        if x[0]!=39 or not s.tint(w):continue
        got=None
        for a,v,_ in tags(x[1],4):
            o=obj(a,v) if a in(26,70) else None
            if o and o[0] is not None:
                u=s.unit(o[0])
                if u and not u[3] and M.db[u[0]][0] in(2,22,32,83):
                    B,L=blocks(s.D,u[0],((*o[4][0][:3],256),(*o[4][1][:3],0)) if o[4] else SD.ID)
                    if len(B)==1 and L and B[0][0]=='c' and hx(B[0][1])=='d8b782' and 24<B[0][2][3]-B[0][2][2]<44 and 140<B[0][2][1]-B[0][2][0]<260:got=(o[0],B[0][2],[ext(e) for _,e in L])
        if not got:continue
        k,b,E=got;b=(min(b[0],*[e[0] for e in E]),max(b[1],*[e[1] for e in E]),min(b[2],*[e[2] for e in E]),max(b[3],*[e[3] for e in E]));W,H=b[1]-b[0],b[3]-b[2];r=pic(M,size(material('dark',W,H,(0,0,0),2),round(W*2),round(H*2)));i,j=next(M.ids),next(M.ids)
        q=[w16(j)+x[1][2:4]]
        for a,v,h in tags(x[1],4):q.append(tag(a,edit(a,v,i,((256,256,256,190),(0,0,0,0)))) if a in(26,70) and obj(a,v)[0]==k else h+v)
        flat={h for h,t in s.colours[w] if t};hosts={h for h,t in s.colours[w]}-flat-{0}
        if not hosts:continue
        M.before(min(hosts),r[1],rect_shape(i,r[0],(b[0],b[2],W,H)),tag(39,b''.join(q)))
        for h in hosts:M.sprite(h,lambda fr,lb,a,v,full,o:tag(a,edit(a,v,j)) if o and o[0]==w else None);n+=1
    return n
def shift(s,k,want):
    """moves placements in one clip: want(name, character) -> (dx, dy) in units or None"""
    M=s.M;at={};n=0
    def f(fr,lb,a,v,full,o):
        nonlocal n
        if not o:return
        if o[0] is not None:at[o[2]]=(o[1] or at.get(o[2],('',0))[0],o[0])
        d=want(*at.get(o[2],('',0)))
        if not d or not o[3] or not v[0]&4:return
        i=3 if a==26 else 4
        if a==70 and v[1]&8:i=v.index(b'\0',i)+1
        i+=2 if v[0]&2 else 0;m,j=matrix(v,i)
        if m[2] or m[3]:return
        n+=1;return tag(a,v[:i]+mat(m[0],m[1],round((m[4]+d[0])*20),round((m[5]+d[1])*20))+v[j:])
    M.sprite(k,f);return n
def aside(names,dx):
    """the bench's name to the middle of its batten"""
    return lambda s:sum(shift(s,k,lambda nm,c:(dx,0) if nm in names else None) for k,x in list(s.M.db.items()) if x[0]==39 and any(m.encode()+b'\0' in x[1] for m in names))
def roomy(s):
    """large text on the benches stands 2 units from the edges the game never drew: labels go up a little, first letters in"""
    from touching import textfield
    M=s.M;n=0;kids=lambda k:[obj(a,v)[0] for a,v,_ in tags(M.db[k][1],4) if a in(26,70) and obj(a,v)[0] is not None] if M.db.get(k,[0])[0]==39 else []
    big=lambda k:any(c in M.db and M.db[c][0]==37 and(textfield(M.db[c][1])['size'] or 0)>22 for c in kids(k))
    plate=lambda k:any(c not in M.db or M.db[c][0] in(2,22,32,83,39) for c in kids(k))          # new art isn't in the list of characters
    seen=set();host=lambda k:s.inv.get(k,'')
    for k,x in list(M.db.items()):
        if x[0]!=39:continue
        P=[obj(a,v) for a,v,_ in tags(x[1],4) if a in(26,70)]
        for o in P:                                                             # column heads carry their own plate
            if o[0] in M.db and(o[1] or '').endswith('Header_mc') and o[0] not in seen and big(o[0]) and plate(o[0]):seen.add(o[0]);n+=shift(s,o[0],lambda nm,c:(0 if o[1]=='Header_mc' else 3,-2) if nm=='Text_tf' else None)
        up={'Label_mc','DirectoryLabel_mc'};e=host(k)
        def want(nm,c):
            if c not in M.db or not big(c) or plate(c):return None
            if nm in up or nm=='Header_mc' and 'Popup' in e:return(0,-2)
            if nm in('Name_mc','Component_mc') and e=='ModSlotsList_Entry':return(4,0)
            if nm=='Count_mc' and e.startswith(('ComponentsList_Entry','RequirementsList_Entry')):return(-2,0)
        if any((o[1] or '') in up|{'Header_mc','Name_mc','Component_mc','Count_mc'} for o in P):n+=shift(s,k,want)
    return n
def groove(x,h):
  """persuasion rows: the line between the chance and the words, which a picture over the whole row had hidden"""
  def fn(s):
    M=s.M;n=0;k=M.cls_('PersuasionListEntry')
    if k is None:return 0
    a=np.zeros((80,4,4),np.float32);a[:,1]=(20,44,74,190);a[:,2]=(150,206,236,130);r=pic(M,a);i,j=next(M.ids),next(M.ids);M.before(k,r[1],rect_shape(i,r[0],(x,1,2,h-2)));new={};at=set()
    def f(fr,lb,a_,v,full,o):
        nonlocal n
        if not o:return
        if o[1]=='BG_mc':at.add(o[2])
        if o[0] is None or o[2] not in at or lb=='unselected':return
        if o[0] not in new:
            new[o[0]]=q=next(M.ids);M.before(k,tag(39,w16(q)+w16(1)+tag(26,bytes([6])+w16(1)+w16(o[0])+mat(1,1,0,0))+tag(26,bytes([14])+w16(2)+w16(i)+mat(1,1,0,0)+cxform((256,256,256,255),(0,0,0,0)))+tag(1,b'')+tag(0,b'')))
        n+=1;return tag(a_,edit(a_,v,new[o[0]],None))
    M.sprite(k,f);return n
  return fn
def flash(s):
    """the click on the big button: candle light instead of a white sheet"""
    M=s.M;n=0;k=M.cls_('CreateButton') or M.cls_('MiniCategoryListButton')
    if k is None:return 0
    def f(fr,lb,a,v,full,o):
        nonlocal n
        if not o or not lb.startswith('ButtonClicked') or not o[4] or tuple(o[4][0][:3])!=(256,256,256) or any(o[4][1][:3]) or o[0] is not None:return
        n+=1;return tag(a,edit(a,v,None,((256,226,160,round(o[4][0][3]*.72)),(0,0,0,0))))
    M.sprite(k,f);return n
def also(*F):return lambda s:sum(f(s) for f in F)
def relined(*pairs):
    """other colours for the thin lines of shapes that also hold a picture"""
    def fn(s):
        n=0
        for x in s.M.db.values():
            for old,new in pairs:
                if x[0] in(2,22,32,83) and bytes.fromhex(old) in x[1][:200]:x[1]=x[1].replace(bytes.fromhex(old),bytes.fromhex(new),1);x[2]=None;n+=1
        return n
    return fn
def title(s):
    """research laboratory: the window that slides open over the title board was lower than the board and cut its lower edge off"""
    M=s.M;k=M.cls_('ResearchMenu');w=next(obj(a,v)[0] for a,v,_ in tags(M.db[k][1],4) if a in(26,70) and obj(a,v)[2]==16 and obj(a,v)[5]);o=next(obj(a,v) for a,v,_ in tags(M.db[w][1],4) if a in(26,70));x=M.db[w];x[1]=w16(w)+w16(1)+tag(26,bytes([6])+w16(o[2])+w16(o[0])+mat(1,1.2,0,-80))+tag(1,b'')+tag(0,b'');x[2]=None;return 1
def under(s):
    """research laboratory: the red sheet of a skill you don't have lay over its name; now it lies below"""
    M=s.M;k=M.cls_('ProjectSkillRequirement');n=[0]
    def fn(fr,lb,a,v,full,o):
        if o and o[1]=='Locked_mc':j=1 if a==26 else 2;n[0]+=1;return tag(a,v[:j]+w16(2)+v[j+2:])
    M.sprite(k,fn);assert n[0]==1 and not any(obj(a,v)[2]==2 for a,v,_ in tags(s.D.db[k][1],4) if a in(26,70));return 1
def field(s):
    """character creator: the field for the build showed as one flat blue-grey sheet when chosen, because its colour was replaced instead of tinted"""
    M=s.M;n=[0]
    for c,k in M.cls.items():
        if c.split('.')[-1].startswith('BodyModifier_'):
            def fn(fr,lb,a,v,full,o):
                if o and o[2]==1 and o[4] and not any(o[4][0][:3]) and lum3(o[4][1])>90:n[0]+=1;return tag(a,edit(a,v,None,((256,256,256,255),(0,0,0,0))))
            M.sprite(k,fn)
    return n[0]
lum3=lambda c:c[0]*.3+c[1]*.59+c[2]*.11
SPECIAL={'settingspanel':relined(('03cbd9ff','c69d5aff')),'mainmenu_settingspanel':relined(('03cbd9ff','c69d5aff')),'dataslatemenu':slate,'dialoguemenu':groove(74.9,40),'shipdialoguemenu':groove(70.5,34),'planetinfocard':rows,'starmaptemplate':rows,'inspectmenu':rows,'systeminfopanel':rows,'recipespage':also(growing,flash),'workshoppage':also(growing,flash),'resourcepage':growing,**{k:also(growing,flash,aside(('MenuBannerLabel_mc',),-2.5),roomy) for k in('armorcraftingmenu','drugscraftingmenu','foodcraftingmenu','industrialcraftingmenu','weaponscraftingmenu','workshopbuildermenu')},'skillsmenu':tiers,'researchmenu':also(lab,flash,title,under),'chargenmenu':also(record,field),'missionboard':boards}
def build(s,k,um,ch,B,LN,sx,sy,got,box,top,far=False):
    """one new shape (and copies of the clips around it) with everything the old one drew"""
    M=s.M;x0,x1,y0,y1=box;w,h=(x1-x0)*sx,(y1-y0)*sy;small=max(w,h)<=100 and any(g and g['mat'][:4]=='slot' for g in got);sc=4 if small else scale_of(w,h);W,H=max(2,round(w*sc)),max(2,round(h*sc));o=np.zeros((H,W,4),np.float32);kx,ky=W/(x1-x0),H/(y1-y0)
    for (kind,c,b,ar,e),g in zip(B,got):
        bw,bh=(b[1]-b[0]),(b[3]-b[2]);px,py=round((b[0]-x0)*kx),round((b[2]-y0)*ky);pw,ph=max(1,min(W-px,round(bw*kx))),max(1,min(H-py,round(bh*ky)));full=ar/max(bw*bh,1e-3)
        if g is None:
            if c[3]<2:continue
            q=np.zeros((ph,pw,4),np.float32);q[...,:3]=np.array(c[:3])[::-1];q[...,3]=c[3]/top*255*trace(e,b[0],b[2],kx,ky,pw,ph);over(o,q,px,py);continue
        if g['mat']=='clear':continue
        if full>.965 or g['box']:q=size(material(g['mat'],bw*sx,bh*sy,c,sc),pw,ph)
        else:                                                                   # another outline: the material's middle, cut along it, with a gilt edge
            q=material(g['mat'],bw*sx+60,bh*sy+60,c,sc);d=round(30*sc);q=size(q[d:d+max(2,round(bh*sy*sc)),d:d+max(2,round(bw*sx*sc))],pw,ph);a=trace(e,b[0],b[2],kx,ky,pw,ph);q[...,3]*=a
            if g['edge']:t=trace(e,b[0],b[2],kx,ky,pw,ph,line=g['edge']*2/((sx*sy)**.5))*a;q[...,:3]=q[...,:3]*(1-t[...,None])+gold(ph,pw)*t[...,None]
        if g['al'] is None and c[3]<top-2:q[...,3]*=c[3]/top
        over(o,q,px,py)
    for ((wd,f),e) in LN:                                                       # rules inside stay, outlines are the rim's business now
        if f[0]!='c':continue
        X=[p[0]/20 for q in e for p in(q[0],q[2])];Y=[p[1]/20 for q in e for p in(q[0],q[2])]
        inner=[q for q in e if far or not(max(abs(q[0][0]/20-x0),abs(q[2][0]/20-x0))<1.5 or max(abs(q[0][0]/20-x1),abs(q[2][0]/20-x1))<1.5 or max(abs(q[0][1]/20-y0),abs(q[2][1]/20-y0))<1.5 or max(abs(q[0][1]/20-y1),abs(q[2][1]/20-y1))<1.5)]
        if inner:
            t=np.zeros((H,W),np.float32)
            for q in inner:t=np.maximum(t,trace([q],x0,y0,kx,ky,W,H,line=max(.9,wd*(sx*sy)**.5)/((sx*sy)**.5)))
            q=np.dstack([gold(H,W)*.8,t*150]);over(o,q.astype(np.float32),0,0)
    sig=(hash(o.astype(np.uint8).tobytes()),W,H,id(M))
    if sig not in M.pics:M.pics[sig]=pic(M,o);first=True
    else:first=False
    ref,t=M.pics[sig];i=next(M.ids);sh=rect_shape(i,ref,(x0,y0,x1-x0,y1-y0));return wrapped(s,k,ch,i,([t] if first else [])+[sh])
OVERLAY={}                                                                     # what lies untinted on a tinted piece (night.py: the gilt rim)
def shared(s,k,ch,B,LN,sx,sy,got,top):
    """the same for a movie with many colours of one thing: one white picture for each size, tinted where it is placed, all in a small clip instead of the shape"""
    M=s.M;pool=M.__dict__.setdefault('pool',[]);pre=[];put=[];n=1;X=[b[2] for b in B]+[ext(e) for _,e in LN];cover=sum((b[2][1]-b[2][0])*(b[2][3]-b[2][2]) for b in B)/max(1e-3,(max(x[1] for x in X)-min(x[0] for x in X))*(max(x[3] for x in X)-min(x[2] for x in X)))
    if any(g is None and(b[1] is None or b[1][3]>2) for b,g in zip(B,got)) or(LN and cover<.9):put.append(tag(26,bytes([6])+w16(n)+w16(k)+mat(1,1,0,0)));n+=1
    for (kind,c,b,ar,e),g in zip(B,got):
        if g is None or g['mat']=='clear':continue
        w,h=(b[1]-b[0])*sx,(b[3]-b[2])*sy;spec,_,own=g['mat'].partition(':');q=next((q for q in pool if q[0]==spec and abs(q[1]-w)<.16*w and abs(q[2]-h)<.16*h),None)
        if q is None:
            sc=min(scale_of(w,h),1.3334 if w*h<4e5 else 1.);o=size(material(spec+':ffffff',w,h,(255,255,255),sc),max(2,round(w*sc)),max(2,round(h*sc)));r=pic(M,o);i=next(M.ids);pre+=[r[1],rect_shape(i,r[0],(0,0,w,h))];q=(spec,w,h,i);pool.append(q)
        col=(unhx(own) if own else aged(c)) if spec.split('/')[0].rstrip('~') in VEIL else (255,255,255);al=(g['al'] if g['al'] is not None else 1)*c[3]/top;m=tuple(min(256,max(0,round(float(x)*256/255))) for x in col)
        v=bytes([2|4|8])+w16(n)+w16(q[3])+mat((b[1]-b[0])/q[1],(b[3]-b[2])/q[2],round(b[0]*20),round(b[2]*20))+cxform((*m,min(255,round(255*min(1,al)))),(0,0,0,0));put.append(tag(26,v));n+=1
        if spec in OVERLAY:put.append(OVERLAY[spec](M,pool,pre,n,b,q,al));n+=1
    j=next(M.ids);pre.append(tag(39,w16(j)+w16(1)+b''.join(put)+tag(1,b'')+tag(0,b'')));return wrapped(s,k,ch,j,pre)
def wrapped(s,k,ch,i,out):
    """copies of the clips around a shape, showing the new one"""
    M=s.M;cur=i;old=k
    for c in reversed(ch):
        j=next(M.ids);q=[w16(j)+M.db[c][1][2:4]]
        for a,v,hh in tags(M.db[c][1],4):q.append(tag(a,edit(a,v,cur,SAFE if old==k else None,first=old==k)) if a in(26,70) else hh+v)
        out.append(tag(39,b''.join(q)));cur=j;old=c
    M.before(ch[0] if ch else k,*out);return cur
def edit(a,v,char=None,cx=None,first=True):
    """a placement with another character and colour transform"""
    if char is not None:
        if v[0]&2:v=RS.setchar(a,v,char)
        else:
            j=3 if a==26 else 4
            if a==70 and(v[1]&8):j=v.index(b'\0',j)+1
            v=bytes([v[0]|2])+v[1:j]+w16(char)+v[j:]
    if cx is not None:v=with_cx(a,v,cx if callable(cx) else lambda c:cx)
    return v
def apply(s,h,E):
    M=s.M;st={'i':-1}
    def fn(full,a,v):
        st['i']+=1
        if a in(26,70) and st['i'] in E:
            new,want,*c=E[st['i']];return tag(a,edit(a,v,new,c[0] if c else ((256,256,256,want),(0,0,0,0))))
        return full
    if h:
        x=M.db[h];b=x[1];x[1]=b[:4]+b''.join(fn(hh+v,a,v) for a,v,hh in tags(b,4));x[2]=None
    else:
        for x in M.ts:
            if x[0] in(1,26,70,5,28,43):
                r=fn((x[2] or b'')+x[1],x[0],x[1])
                if x[0] in(26,70) and r!=(x[2] or b'')+x[1]:n=u16(r)&63;x[1]=r[6 if n==63 else 2:];x[2]=None
if __name__=='__main__':
    a=sys.argv[1:];ls='--list' in a;a=[q for q in a if q!='--list'];D=a[0].rstrip('/')+'/';log=[]
    for f in a[1:] or sorted(os.listdir(D)):
        if f.endswith(('.swf','.gfx')) and not f.startswith('fonts'):
            n=run(D+f,log,ls)
            if n and not ls:print(f,n,'pieces',flush=True)
    print(sum(l[1] for l in log),'places in',len(log),'movies')
