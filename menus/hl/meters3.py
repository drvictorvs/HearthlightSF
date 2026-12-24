"""Flat bars become small gauges: a brass channel and a glass tube laid over the game's own moving strip."""
import sys;sys.path[:0]=['/work/core/hl']
from filt import *
from swfdraw import Movie
from trace import parents
import os,glob,collections
def solid_rect(M,k,d=0):
    """(box, colour) if this character is one plain rectangle, through wrapper clips"""
    if k not in M.db or d>4:return None
    t,b=M.db[k]
    if t in(2,22,32,83):
        r,_=rect(b,2);F,L,P,Q=M.shape(k)
        if len(P)!=1 or Q:return None
        f=F[next(iter(P))-1]
        if f[0]!='c' or f[1][3]==0:return None
        pts={p for e in next(iter(P.values())) for p in(e[0],e[2])}
        if any(e[1] is not None for e in next(iter(P.values()))) or len(pts)>4 or len({p[0] for p in pts})>2 or len({p[1] for p in pts})>2:return None
        return(r[0]/20,r[2]/20,r[1]/20,r[3]/20),f[1]
    if t!=39:return None
    it=[(a,v) for a,v,_ in tags(b,4) if a in(26,70)]
    if len(it)!=1:return None
    o=obj(*it[0])
    if o[0] is None or it[0][1][0]&64:return None
    q=solid_rect(M,o[0],d+1)
    if not q:return None
    m=o[3] or(1,1,0,0,0,0)
    if m[2] or m[3]:return None
    (x0,y0,x1,y1),c=q;return(x0*m[0]+m[4],y0*m[1]+m[5],x1*m[0]+m[4],y1*m[1]+m[5]),c
def find(M):
    """[(clip, track depth, [strip depths], box, track colour)]"""
    out=[];g={u16(b) for t,b,_ in M.ts if t==78}
    for k,(t,b) in M.db.items():
        if t!=39:continue
        fr=1;L=[];mv=collections.Counter()
        for a,v,_ in tags(b,4):
            if a==1:fr+=1
            elif a in(26,70):
                o=obj(a,v)
                if o[0] is None:mv[o[2]]+=1;continue
                if v[0]&64:continue
                q=solid_rect(M,o[0]);m=o[3] or(1,1,0,0,0,0)
                if not q or m[2] or m[3]:continue
                (x0,y0,x1,y1),c=q;B=(x0*m[0]+m[4],y0*m[1]+m[5],x1*m[0]+m[4],y1*m[1]+m[5]);L.append((fr,o[2],o[0],o[1],B,o[4],c))
        used=set()
        for i,(f0,d0,r0,n0,B0,c0,s0) in enumerate(L):
            w,h=B0[2]-B0[0],B0[3]-B0[1]
            if d0 in used or w<40 or h<1.5 or h>26 or w/h<3:continue
            S=[x for x in L[i+1:] if x[1]!=d0 and x[1] not in used and abs(x[4][0]-B0[0])<3 and abs(x[4][1]-B0[1])<2 and abs(x[4][3]-B0[3])<2]
            a0=c0[0][3] if c0 else 256
            if not S or a0==0:continue
            used|={d0}|{x[1] for x in S};out.append((k,d0,sorted({x[1] for x in S}),B0,a0,s0,[(x[3],x[5],mv[x[1]]) for x in S],r0 in g))
    return out

# ------------------------------------------------------------------ art
import cv2,numpy as np
F='/work/art/out/'
sys.path.append('/work/art')
from hudbuild import lossless,box_shape
CLASS={3:(3.,2.2),5:(5.,2.6),12:(12.,3.2),16:(16.,3.6),30:(30.,4.)}
def pick(h):return min(CLASS,key=lambda k:abs(math.log(CLASS[k][0]/h)))
import math
_g={};_z={}
def sheet(b,m,al):
    """photographed over white and black: colour and cover that turn any fill f into b + f*m"""
    a=np.clip(1-m,0,1);c=np.clip(b/np.maximum(a,1e-3)[...,None],0,1);return np.clip(np.dstack([c[...,::-1],a*al])*255+.5,0,255).astype(np.uint8)
def load(n,clear=False):
    if (n,clear) not in _z:
        z=np.load(F+n);z={k:(z[k].astype(np.float32)/255 if z[k].dtype==np.uint8 else float(z[k])) for k in z.files};_z[n,clear]=polish(z,*CLASS[int(n[3:-4])],clear) if n.startswith('rod') else z
    return _z[n,clear]
def polish(z,h,b,clear=False):
    """what the lamp does to the glass itself: dark under the lip, a hand-drawn streak that breaks where it likes, the light
    that went in gathered at the foot, and clouds and veins in the filling"""
    import tubes as T
    H,W=z['m'].shape;y,x=np.mgrid[0:H,0:W].astype(np.float32);u=(x+.5)/4;v=((y+.5)/4-b)/h;n=2*v-1;r=np.random.default_rng(int(h)*7+1);bx=z['bx'];L=W/4
    wave=lambda s:np.interp(u[0],np.arange(0,L+s*2,s),r.uniform(0,1,len(np.arange(0,L+s*2,s))))[None]
    ends=np.clip((np.minimum(u,L-u)-bx-.6)/(h*.35+1.5),0,1);side=np.clip((np.minimum(u,L-u)-bx)*4,0,1);ins=((v>0)&(v<1)).astype(np.float32)*side;sm=lambda q,a_,b_:np.clip((q-a_)/(b_-a_),0,1)**2*(3-2*np.clip((q-a_)/(b_-a_),0,1))
    a,c=T.stone(u,np.clip(v,0,1)*h,min(20,110/h),seed=int(h)%5);cl=cv2.GaussianBlur(a.astype(np.float32),(0,0),max(1.2,h*.35));so=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.1)
    P=(.55+.45*np.exp(-((v-.68)/.25)**2))*(1-.72*np.clip(np.abs(n),0,1)**4.5)*(1-.16*np.exp(-np.maximum(v,0)*h/1.6))
    tx=1-np.clip(.08*np.clip(-so,-.5,1.6)+.17*np.clip(-cl,-.5,1.4),-.07,.34)*(1-.40*np.exp(-((v-.70)/.2)**2))-np.clip((c-1.4)*.05,0,.07)
    near=np.exp(-np.maximum(np.minimum(u,L-u)-bx,0)/(h*.10+.6))          # the ferrule's shadow
    m=z['m']*(1-ins)+ins*np.clip(P*tx*(1-.45*near),0,1);bb=z['b'].copy();bb=bb*(1-ins[...,None]*.55)+(ins*np.clip(1-tx,0,1)*P)[...,None]*np.array((26,34,40) if clear else (150,62,10),np.float32)/255*1.1;w=max(.045,.26/h);wob=(wave(31)-.5)*.06
    def lay(a_,q):
        nonlocal m,bb
        a_=np.clip(a_*ins*ends,0,1);bb=bb*(1-a_[...,None])+np.array(q,np.float32)/255*a_[...,None];m=m*(1-a_)
    lay(.13*np.exp(-((v-.30)/.13)**2),(255,244,222))
    lay((.12+.82*sm(wave(23)*.6+wave(61)*.4,.30,.60))*np.exp(-((v-.235-wob)/w)**2),(255,251,240))
    lay((.08+.30*sm(wave(37),.30,.75))*np.exp(-((v-.85+wob*.5)/(w*1.1))**2),(255,226,172))
    return dict(z,m=np.clip(m,0,1),b=np.clip(bb,0,1))
def gauge(w,h,clear=False,sc=2):
    """a glass rod in brass for a strip of w x h, a ferrule at each end; returns the sheet that lies over the game's own strip, and its margins"""
    key=(round(w,1),round(h,1),clear)
    if key in _g:return _g[key]
    c=pick(h);ch,b=CLASS[c];z=load('rod%d.npz'%c,clear);bx=z['bx'];e=int(round((bx+h*.35+2.8)*4));bb=int(round(b*4));H=int(round((h+2*b)*sc));W=int(round((w+2*bx)*sc));tp=int(round(b*sc))
    def fit(a,n):
        """ends stay as they are, the middle is laid out to length, and the joints are blended"""
        a=a if a.ndim==3 else a[...,None];N=int(round(W*4/sc));f=min(40,max(1,N//2-e-2)) if N//2>e+3 else 0;mid=a[:,e:-e]
        if N//2<=e:a=np.hstack([a[:,:N//2],a[:,-(N-N//2):]])
        else:
            off=int(w*37)%max(1,mid.shape[1]//3) if N<mid.shape[1]*2/3 else 0;mid=mid[:,off:]
            while mid.shape[1]<N:mid=np.hstack([mid,mid[:,::-1]])
            o=mid[:,:N].copy();g_=e+f;k=np.clip((g_-np.arange(g_))/max(f,1),0,1).astype(np.float32)[None,:,None];o[:,:g_]=a[:,:g_]*k+o[:,:g_]*(1-k);o[:,-g_:]=a[:,-g_:]*k[:,::-1]+o[:,-g_:]*(1-k[:,::-1]);a=o
        r=lambda x,k:cv2.resize(x,(W,k),interpolation=cv2.INTER_AREA if k<x.shape[0] or W<x.shape[1] else cv2.INTER_LINEAR).reshape(k,W,-1)
        return np.vstack([r(a[:bb],tp),r(a[bb:-bb],H-2*tp),r(a[-bb:],tp)])
    al=fit(z['al'],1);B=fit(z['b']*z['al'][...,None],3)/np.maximum(al,1e-3);m=fit(z['m']*z['al'],1)/np.maximum(al,1e-3);_g[key]=(sheet(B,m[...,0],al[...,0]),(bx,b));return _g[key]
def lamp_art(kind,col,scale=None):
    """an enamel lamp in one colour"""
    z=load('lamp_%s.npz'%kind);c=np.array(col[:3],np.float32)/255;a=np.dstack([np.clip(z['b']+c*z['m'][...,None],0,1)[...,::-1]*z['al'][...,None],z['al']])
    a=cv2.resize(a,None,fx=1/3,fy=1/3,interpolation=cv2.INTER_AREA);al=a[...,3:];return np.clip(np.dstack([a[...,:3]/np.maximum(al,1e-3),al*(col[3]/255 if len(col)>3 else 1)])*255+.5,0,255).astype(np.uint8)
def rd(n,k=1.):
    a=cv2.imread(F+n+'.png',-1).astype(np.float32)
    if k!=1:q=np.dstack([a[...,:3]*a[...,3:]/255,a[...,3]]);q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);a=np.dstack([q[...,:3]*255/np.maximum(q[...,3:],.5),q[...,3]])
    return np.clip(a+.5,0,255).astype(np.uint8)
def lift(a,p=.80,m=17):
    """a lighter ground for the dark letters: the shadows of the leaf come up, its lights stay"""
    h,w=a.shape[:2];y,x=np.mgrid[0:h,0:w];k=np.clip((np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))-m)/6.,0,1)[...,None];f=a[...,:3].astype(np.float32)/255;l=f.max(2,keepdims=True)+1e-4;return np.dstack([np.clip(f*(1+(l**p/l-1)*k)*255+.5,0,255).astype(np.uint8),a[...,3]])
# ---- free outlines
def outline(k,pts,fill,box=None):
    """a closed polygon (px) with one fill: ('p', picture id, picture box) or an rgba colour"""
    P=[(int(round(x*20)),int(round(y*20))) for x,y in pts];P=[p for i,p in enumerate(P) if p!=P[i-1]];X=[p[0] for p in P];Y=[p[1] for p in P];bits=WriteBits();bits.group(min(X),max(X),min(Y),max(Y));hd=bits.done();e=WriteBits();e.num(4,1);e.num(4,0)
    x,y=P[0];n=max(signed(x),signed(y));e.bits+='0'+'00101'+format(n,'05b');e.num(n,x);e.num(n,y);e.bits+='1'
    for a,z in zip(P,P[1:]+P[:1]):dx,dy=z[0]-a[0],z[1]-a[1];n=max(2,signed(dx),signed(dy));e.bits+='11'+format(n-2,'04b')+'1';e.num(n,dx);e.num(n,dy)
    e.bits+='000000'
    if fill[0]=='p':x,y,w,h=fill[2];f=image_fill(None,fill[1],tuple(int(round(v*20)) for v in(x,x+w,y,y+h)))
    else:f=b'\0'+bytes(fill)
    return tag(32,w16(k)+hd+b'\x01'+f+b'\0'+e.done())
_torn=None
def torn(y):
    """how far the loose edge of the leaf sticks out at height y: ragged, never regular"""
    global _torn
    if _torn is None:r=np.random.default_rng(23);a=r.normal(0,1,256);k=lambda s:np.interp(np.arange(256)*.5,np.arange(0,128+s,s),r.normal(0,1,len(np.arange(0,128+s,s))));_torn=1.5*k(17)+.9*k(6.5)+.45*k(2.5)+.18*a
    return float(np.interp(y,np.arange(256)*.5,_torn))
def tube_of(M,k,box,col,sc=4):
    """a ring or bar drawn as polished metal: its own outline, rounded over"""
    import cairocffi as cairo
    from swfdraw import path
    w,h=int(round((box[2]-box[0])*sc))+2*sc,int(round((box[3]-box[1])*sc))+2*sc;s=cairo.ImageSurface(cairo.FORMAT_A8,w,h);g=cairo.Context(s);g.scale(sc,sc);g.translate(1-box[0],1-box[1]);F_,L_,P_,Q_=M.shape(k)
    g.set_source_rgba(1,1,1,1);g.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    for i in P_:g.new_path();path(g,P_[i]);g.fill()
    m=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(h,s.get_stride())[:,:w];d=cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5);r=max(np.percentile(d[d>0],97),1);t=np.clip(d/r,0,1);z=np.sqrt(np.clip(1-(1-t)**2,0,1))*r
    z=cv2.GaussianBlur(z.astype(np.float32),(0,0),1.);gx=cv2.Sobel(z,cv2.CV_32F,1,0,scale=1/8);gy=cv2.Sobel(z,cv2.CV_32F,0,1,scale=1/8);n=np.sqrt(gx*gx+gy*gy+1);lx,ly,lz=-.42,-.62,.66;D=np.clip((-gx*lx-gy*ly+lz)/n,0,1)
    c=np.array(col[:3],np.float32)[::-1];S=np.clip(D,0,1)**22;q=c*(.30+.85*D)[...,None];q=q*(1-.75*S[...,None])+np.array([215,242,255],np.float32)*.75*S[...,None]
    return np.dstack([np.clip(q,0,255),np.full((h,w),255.)]).round().astype(np.uint8)[sc:-sc,sc:-sc]
# ------------------------------------------------------------------ the movies
GOLD=(244,172,70);TEAL=(30,124,138);BED=((0,0,0,0),(20,13,8,214))
NOT={'ListEntry','PipBar','ColorPipBar'}
NOFILE={'transporter_sf_countdown','transportercountdown','transportercomponent','spaceshiphudmenu'}
CELLS={'shiphudshared','spaceshippowergrid','powerallocationcomponent','spaceshipeditormenu_assetlibrary2','spaceshiphudmenu','spaceshipinfomenu','spaceshipiteminfocard','targetpanel'}
def cool(M,k):
    q=solid_rect(M,k);return bool(q) and max(q[1][:3])>60 and(q[1][1]>q[1][0]+15 or q[1][2]>q[1][0]+15)
def neutral(c):return max(c[:3])-min(c[:3])<26
def rects(M,k):
    return [(a,v,obj(a,v)) for a,v,_ in tags(M.db[k][1],4) if a in(26,70)]
def extras(M,stem,inv):
    """bars with another build: (clip, track depth or None, strip depths, box, clear)"""
    out=[]
    for k,(t,b) in M.db.items():
        if t!=39:continue
        R=[r for r in rects(M,k) if r[2][0] is not None];nm=inv.get(k,'');by={}
        for a,v,o in R:by.setdefault(o[1],o)
        def bx(o):
            q=solid_rect(M,o[0]);m=o[3] or(1,1,0,0,0,0)
            return q and(q[0][0]*m[0]+m[4],q[0][1]*m[1]+m[5],q[0][2]*m[0]+m[4],q[0][3]*m[1]+m[5])
        if 'Background_mc' in by and 'Max_tf' in by and 'Current_tf' in by and bx(by['Background_mc']):       # the script draws the strip at the very bottom
            out.append((k,None,[by['Background_mc'][2]],bx(by['Background_mc']),False))
        elif nm=='QuestUpdateXPBar':o=R[0][2];out.append((k,o[2],[by['LevelUpBar_mc'][2]],bx(o),False))
        elif nm=='QuantityMeter':o=by['Fill_mc'];q=solid_rect(M,o[0])[0];out.append((k,None,[o[2]],(q[0]+o[3][4],q[1]+o[3][5],q[2]+o[3][4],q[3]+o[3][5]),False))
        elif nm=='StealthMeter':
            i=by['StealthMeter_BG'];q=[r[2] for r in rects(M,i[0]) if r[2][0] is not None][-1];b2=solid_rect(M,q[0])[0];m=i[3];out.append((k,None,[by['StealthSecondaryColor_BG'][2]],(b2[0]+m[4],b2[1]+m[5],b2[2]+m[4],b2[3]+m[5]),True))
        elif stem.startswith(('hudmessagesmenu','commsrelaydevice')) and 'Fill_mc' in by and len(R)==2 and M.db[by['Fill_mc'][0]][0]==39 and solid_rect(M,by['Fill_mc'][0]) and solid_rect(M,by['Fill_mc'][0])[1][:3]==(0,204,255):
            out.append((k,None,[R[-1][2][2]],(0,0,349,20),True))
        elif stem.startswith('chargenmenu') and 'SliderBackground_mc' in by and 'Fill_mc' in by and u16(b,2)==100 and abs(by['SliderBackground_mc'][3][0])<=1.01:
            o=by['SliderBackground_mc'];q=[r[2] for r in rects(M,o[0])][0];r,_=rect(M.db[q[0]][1],2);m=o[3];y0=r[2]/20*m[1]+m[5];y1=r[3]/20*m[1]+m[5];x0=r[0]/20*m[0]+m[4];x1=r[1]/20*m[0]+m[4]
            out.append((k,None,[by['Fill_mc'][2]],(x0+.6,y0+.6,x1-.6,y1-.6),False))
    return out
def redepth(a,v,f,g):
    """move a display-list tag to another depth; g maps the end of a mask"""
    if a==26:
        v=v[:1]+w16(f(u16(v,1)))+v[3:]
        if v[0]&64:v=v[:-2]+w16(g(u16(v,len(v)-2)))
    elif a in(70,94):
        d=f(u16(v,2));q=v
        if v[0]&64:
            r,nm,dd,m,c,mask,s,e=obj(a,v);i=e+(2 if v[0]&16 else 0)
            if v[0]&32:i=v.index(b'\0',i)+1
            q=v[:i]+w16(g(u16(v,i)))+v[i+2:]
        v=q[:2]+w16(d)+q[4:]
    elif a==28:v=w16(f(u16(v)))
    elif a==5:v=v[:2]+w16(f(u16(v,2)))
    return v
def with_cx(a,v,fn):
    """rewrite (or add) the colour transform of a placement"""
    o=obj(a,v);c=o[4] if v[0]&8 else None;n=fn(c)
    if n is None:return v
    return bytes([v[0]|8])+v[1:o[6]]+cxform(*n)+v[o[7]:]
def nudge(a,v,dy):
    """move a placement up or down by dy px"""
    if a!=26 or not v[0]&4:return v
    i=3+(2 if v[0]&2 else 0);m,j=matrix(v,i)
    if m[2] or m[3]:return v
    return v[:i]+mat(m[0],m[1],round(m[4]*20),round((m[5]+dy)*20))+v[j:]
def lettered(M,k,d=0):
    if k not in M.db or d>4:return False
    t,b=M.db[k];return t==37 or t==39 and any(lettered(M,o[0],d+1) for a,v,o in rects(M,k) if o[0])
def run(src,f):
    stem=f.rsplit('.',1)[0];core=stem.replace('_lrg','');hd,ts=unpack(src);p='/work/tmp/_m.swf';open(p,'wb').write(src);M=Movie(p);inv={k:n for n,k in M.cls.items()};st=collections.Counter()
    used={u16(b) for t,b,_ in ts if len(b)>1}|set(M.db)
    for t,b,_ in ts:
        if t in(57,71):
            _,j=name(b,0);j+=2 if t==71 else 0;n=u16(b,j);j+=2
            for _ in range(n):used.add(u16(b,j));_,j=name(b,j+2)
    ids=(i for i in range(9000,60000) if i not in used);new=collections.defaultdict(list);bmp={}
    def bitmap(host,key,arr):
        """define a picture once, before the first clip that needs it"""
        if key not in bmp:bmp[key]=(lossless(next(ids),arr=arr),host);new[host].append(bmp[key][0][1])
        return bmp[key][0][0]
    order={u16(b):i for i,(t,b,_) in enumerate(ts) if t in(2,22,32,83,39)};jobs={}
    if core not in NOFILE:
        for k,d0,ds,B,a0,s0,S,gr in find(M):
            nm=inv.get(k,'')
            if nm in NOT or 'bootText' in nm or gr:continue
            clear=core!='loadingmenu' and any((c and c[0][:3]==(0,0,0) and c[1][2]>c[1][0]) for _,c,_ in S) or stem.startswith(('hudmenu','shieldthrottle')) or(max(s0[:3])-min(s0[:3])>60 and s0[2]+20>s0[0])
            jobs[k]=(d0,ds,B,clear)
        for k,d0,ds,B,cl in extras(M,stem,inv):jobs.setdefault(k,(d0,ds,B,cl))
        scope={k:1 for k in jobs if inv.get(k,'')=='StealthMeter'}
    else:scope={}
    # one picture must be defined ahead of every user: serve clips in file order
    rep={}
    for k in sorted(jobs,key=order.get):
        d0,ds,B,clear=jobs[k];w,h=B[2]-B[0],B[3]-B[1];cold=clear or core=='monoclemenu' or any(cool(M,o[0]) for a,v,o in rects(M,k) if o[2] in ds and o[0] is not None);art,(bx_,b)=gauge(w,h,cold);ref=bitmap(k,('g',round(w,1),round(h,1),cold),art);sid=next(ids);new[k].append(box_shape(sid,ref,B[0]-bx_,B[1]-b,w+2*bx_,h+2*b))
        host=d0 if d0 is not None else min(ds);masks=[(o[2],u16(v,len(v)-2)) for a,v,o in rects(M,k) if v[0]&64 and a==26];top=max(ds)
        sc_=scope.get(k,host);inner={c for m,c in masks if not m<sc_<=c and any(m<x<=c for x in ds)};top=max([top]+list(inner));fd=lambda d:4*d;gd=lambda c:4*c+(1 if c in inner else 3)
        leaf={}
        for a,v,o in rects(M,k):
            if o[0] is not None:q=solid_rect(M,o[0]);leaf.setdefault(o[2],q and q[1])
        moved=[o for a,v,o in rects(M,k) if o[2]==d0 and o[0] is None and o[4]];bed=d0 is not None and not stem.startswith(('hudmenu','shieldthrottle')) and all(o[4][0][3]>=40 for o in moved)
        tint={d for d in ds if d0 is not None and leaf.get(d) and(neutral(leaf[d]) or max(leaf[d][:3])<40) and not stem.startswith('hudmenu')} if not clear else set()
        if core=='loadingmenu':tint=set(ds)
        for d in list(tint) if core!='loadingmenu' else []:
            if any(o[4] and o[4][0][:3]==(0,0,0) for a,v,o in rects(M,k) if o[2]==d):tint.discard(d)
        # scripts hang the mouse on SliderBackground_mc: it must stay the topmost thing. Its picture, if any, stays where it was
        sb=[o for a,v,o in rects(M,k) if o[1]=='SliderBackground_mc'];sb=sb[0] if sb and sb[0][2]<=top else None
        # labels that stand right on the bar make room for its rim
        up={o[2]:-(b-.2) for a,v,o in rects(M,k) if a==26 and o[0] is not None and o[3] and o[2] not in ds and o[2]!=d0 and not v[0]&64 and B[1]-32<o[3][5]<B[1]-7 and(lettered(M,o[0]) or o[1]=='Weight_mc')} if core not in('hudmenu','chargenmenu','spaceshiphudmenu') else {}
        out=[M.db[k][1][:4]];on=False
        for a,v,hh in tags(M.db[k][1],4):
            if a not in(26,70,94,28,5):out.append(hh+v);continue
            o=obj(a,v) if a in(26,70) else None;d=o[2] if o else u16(v,len(v)-2)
            if o and d==d0 and bed and(o[0] is not None or v[0]&8):v=with_cx(a,v,lambda c:None if c and c[0][:3]==(0,0,0) and c[1][0]>200 and c[1][1]<40 else BED)
            if o and d in tint and(o[0] is not None or v[0]&8):v=with_cx(a,v,lambda c:((0,0,0,c[0][3] if c else 256),(TEAL if core=='monoclemenu' else GOLD)+(c[1][3] if c else 0,)))
            if o and d in up:v=nudge(a,v,up[d]);st['labels']+=o[0] is not None
            if o and sb and d==sb[2]:
                assert o[0] is not None,(f,k,'click area moves')
                if solid_rect(M,o[0]):i=v.index(b'SliderBackground_mc\0');dup=bytes([v[0]&~32])+v[1:i]+v[i+20:];assert a==26 and obj(26,dup)[0]==o[0];out.append(tag(26,redepth(26,dup,fd,gd)))
                v=with_cx(a,v,lambda c:((256,256,256,0),(0,0,0,0)));out.append(tag(a,redepth(a,v,lambda x:4*top+3,gd)));st['click areas']+=1;continue
            out.append(tag(a,redepth(a,v,fd,gd)))
            if o and d==host and o[0] is not None and not on:out.append(placement(sid,4*top+2));on=True
            if a in(28,5) and d==host and on:out.append(tag(28,w16(4*top+2)));on=False
        rep[k]=b''.join(out);st['gauges']+=1
    for k,(t,b) in M.db.items():
        if t==39 and inv.get(k,'').startswith('QuestTextWidget') and b'ProgressMeter_mc\0' in b and k not in rep:
            D={o[2] for a,v,o in rects(M,k) if o[1]=='ProgressMeter_mc'};rep[k]=b[:4]+b''.join(tag(a,nudge(a,v,2.4)) if a==26 and obj(a,v)[2] in D else hh+v for a,v,hh in tags(b,4))
    # ---- the sweep on the big buttons
    for k,(t,b) in M.db.items():
        if t!=39 or not inv.get(k,'').startswith('HoldMeter') or not b.count(b'StartHold'):continue
        R=rects(M,k);o1=R[0][2];m=o1[3];power=core=='powersmenu';W,H=240*m[0],90*m[1];X,Y=m[4],m[5];g=lift(rd('m_powergilt' if power else 'm_gilt'));ref=bitmap(k,('leaf',power),g);shp={}
        if power:
            pr=bitmap(k,'plate',rd('m_power'));ps=next(ids);new[k].append(box_shape(ps,pr,0,0,240,90))
        fy=H/(63 if power else 83);kx=W/(377 if power else 320);top_,bot_=9.2*fy,H-9.2*fy;ys=np.arange(top_,bot_,1.15)
        def edge_x(w):
            """the free edge at each height; it settles into the frame near the end"""
            k_=min(1.,max(0.,(W-9-w)/14),max(0.,(w-9)/14));return [(X+w+torn(y/fy)*k_*kx,Y+y) for y in ys]
        def part(w):
            w=round(w*20)/20
            if w not in shp:
                E=edge_x(w);x1=X+w;shp[w]=(next(ids),next(ids),next(ids));img=(X,Y,W,H)
                for i,(dx,al) in enumerate(((2.3,34),(.95,62))):new[k].append(outline(shp[w][i],[(x+dx,y+.3) for x,y in E]+[(x-2.5,y+.3) for x,y in reversed(E)],(46,20,4,al)))
                new[k].append(outline(shp[w][2],[(X,Y),(x1,Y),(x1,Y+top_-.3)]+E+[(x1,Y+bot_+.3),(x1,Y+H),(X,Y+H)],('p',ref,img)))
            return shp[w]
        fr=1;seq=[b[:4]];cur=None;vis=False;sh=False
        for a,v,hh in tags(b,4):
            if a==1:fr+=1;seq.append(hh+v);continue
            if a not in(26,70):seq.append(hh+v);continue
            o=obj(a,v)
            if fr==1:
                if power:i=3;v=bytes([v[0]])+v[1:i]+w16(ps)+v[i+2:];o=obj(a,v);v=v[:o[6]]+cxform((256,)*4,(0,)*4)+v[o[7]:];hh=tag(a,v)[:-len(v)]
                seq.append(hh+v);continue
            assert o[2]==3 and o[0] is None and a==26,(f,k,fr)
            if o[4]:vis=o[4][0][3]>0
            w=min(W,240*o[3][0]) if o[3] else cur;cur=w;seq.append(tag(28,w16(3)))
            if sh:seq+=[tag(28,w16(4)),tag(28,w16(5))];sh=False
            if vis:
                q=part(max(w,1.))
                if 9.5<w<W-9.5:seq+=[placement(q[0],3),placement(q[1],4),placement(q[2],5)];sh=True
                else:seq.append(placement(q[2],3))
        rep[k]=b''.join(seq);st['sweeps']+=1
    # ---- small fills: same outline, richer paint
    fills={};ringp={}
    for k,(t,b) in M.db.items():
        if t!=39:continue
        lab=b'StartHold\0' in b and b'buttonHoldComplete\0' in b;R=rects(M,k)
        if lab and not inv.get(k,'').startswith('HoldMeter') and core not in('transporter_sf_countdown','transportercountdown'):
            for a,v,o in R:
                if o[0] in M.db and M.db[o[0]][0]==39:
                    for a2,v2,o2 in rects(M,o[0]):
                        if o2[0] in M.db and M.db[o2[0]][0] in(2,22,32,83):
                            r,_=rect(M.db[o2[0]][1],2);w,h=(r[1]-r[0])/20,(r[3]-r[2])/20
                            if abs(w-68)<1 and abs(h-36)<1:fills[o2[0]]='clear';rep[k]=stone(M,k,o[2],bitmap,new,ids);st['cap holds']+=1
                            elif abs(w-5)<.6 and abs(h-34)<1:fills[o2[0]]='clear'
                            elif abs(w-30)<.2 and abs(h-30)<.2:fills[o2[0]]=('halo',(r[0]/20,r[2]/20,30.,30.),1.18)
                elif o[0] in M.db and M.db[o[0]][0] in(2,22,32,83):
                    r,_=rect(M.db[o[0]][1],2);w,h=(r[1]-r[0])/20,(r[3]-r[2])/20
                    if abs(w-30)<.2 and abs(h-15)<.2:
                        Y0=min(rect(M.db[q[2][0]][1],2)[0][2] for q in R if q[2][0] in M.db and M.db[q[2][0]][0] in(2,22,32,83) and abs((rect(M.db[q[2][0]][1],2)[0][3]-rect(M.db[q[2][0]][1],2)[0][2])/20-15)<.2)/20
                        fills[o[0]]=('halo',(r[0]/20,Y0,30.,30.),1.);st['rings']+=1
        if inv.get(k,'').startswith(('Progress_PCFill','Progress_ConsoleFill')):
            for a,v,o in R:
                s=o[0]
                if s in M.db and M.db[s][0] in(2,22,32,83):
                    F_,L_,P_,Q_=M.shape(s);c={F_[i-1][1][:3] for i in P_ if F_[i-1][0]=='c' and F_[i-1][1][3]>200}
                    if c in({(63,240,255)},{(158,143,127)}):ringp.setdefault(k,[]).append((s,'on' if c=={(63,240,255)} else 'off'))
        if inv.get(k,'').startswith('PersuasionMeter_Bar'):
            for a,v,o in R:
                c=o[0]
                if c in M.db and solid_rect(M,c) and solid_rect(M,c)[1][3]>200:
                    while M.db[c][0]==39:c=rects(M,c)[0][2][0]
                    fills[c]='cell'
    for k,(t,b) in M.db.items():
        if t==39 and inv.get(k,'') in('PostBlendRefinementSlider','FacialSlider'):
            c=[o[0] for a,v,o in rects(M,k) if o[1]=='Fill_mc' and o[0]][0]
            while M.db[c][0]==39:c=rects(M,c)[0][2][0]
            fills[c]='bead'
        if t==39 and inv.get(k,'').startswith('Pip_Anim') and core=='hudmenu':
            c=[o[0] for a,v,o in rects(M,k) if o[0] and not o[1]][0]
            c=rects(M,c)[0][2][0]
            q=bitmap(c,'notch',lamp_art('pip',(30,20,14,255)));n_=next(ids);new[c].append(box_shape(n_,q,-1.7,-7.4,3.4,14.8));rep[c]=M.db[c][1][:4]+placement(n_,1)+tag(1,b'')+tag(0,b'');st['notches']+=1
    if core in CELLS:
        made={}
        def lamp(ch,k,turn=False):
            q=solid_rect(M,ch)
            if (ch,turn) not in made:
                art=lamp_art('pip' if turn else 'cell',q[1])
                r=bitmap(k,('lamp',q[1],turn),art);made[ch,turn]=next(ids);new[k].append(box_shape(made[ch,turn],r,q[0][0],q[0][1],q[0][2]-q[0][0],q[0][3]-q[0][1]))
            return made[ch,turn]
        for k in sorted([k for k,(t,b) in M.db.items() if t==39],key=order.get):
            b=M.db[k][1];P_=[x for x in rects(M,k) if x[2][0] is not None];cnt=collections.Counter(o[0] for _,_,o in P_);q=[b[:4]];ch=False
            base=rep.get(k) if not isinstance(rep.get(k),tuple) else None
            for a,v,hh in tags(base or b,4):
                if a==26 and not v[0]&64:
                    o=obj(a,v)
                    if o[0] in M.db and not o[1]:
                        z=solid_rect(M,o[0]);m=o[3] or(1,1,0,0,0,0)
                        if z and not m[2] and z[1][3]==255:
                            w,h=(z[0][2]-z[0][0])*abs(m[0]),(z[0][3]-z[0][1])*abs(m[1]);tall=cnt[o[0]]>=20 and abs(w-6)<1 and abs(h-24)<1.5
                            if tall or(M.db[o[0]][0]!=39 and abs(w-22)<1.2 and abs(h-5)<.7):v=v[:3]+w16(lamp(o[0],k,tall))+v[5:];hh=tag(a,v)[:-len(v)];ch=True;st['lamps']+=1
                q.append(hh+v)
            if ch:rep[k]=b''.join(q)
        if core=='spaceshipiteminfocard':
            for s_,(t,b) in list(M.db.items()):
                if t not in(2,22,32,83):continue
                r,_=rect(b,2);F_,L_,P2,Q_=M.shape(s_)
                if abs(r[1]-r[0]-6400)<30 and abs(r[3]-r[2]-720)<12 and len(P2)==1 and not solid_rect(M,s_):        # the reactor's frame: a brass tray with a dark bed
                    q=bitmap(s_,'reactor',rd('c_reactor'));rep[s_]=box_shape(s_,q,r[0]/20-3,r[2]/20-3,326,42)[-0:];rep[s_]=body(rep[s_]);st['reactor']+=1
                elif len(P2)==33 and abs(r[3]-r[2]-480)<6 and r[1]-r[0]>5600:             # its unlit rods
                    fills[s_]='rods'
    # a flat tint would wipe the shading out: the same colour, multiplied
    for k,(t,b) in M.db.items():
        if t!=39 or core.startswith('playerhud') or not inv.get(k,'').startswith(('PowerBar','PersuasionMeter_Bar')):continue
        def leafcol(c,d=0):
            if c not in M.db or d>4:return None
            if M.db[c][0]!=39:
                q=solid_rect(M,c);return q and q[1]
            for a,v,o in rects(M,c):
                q=leafcol(o[0],d+1) if o[0] is not None else None
                if q:return q
        cur={};q=[b[:4]];ch=False
        for a,v,hh in tags(rep.get(k,b),4):
            if a in(26,70):
                o=obj(a,v)
                if o[0] is not None:cur[o[2]]=leafcol(o[0])
                L=cur.get(o[2])
                if L and v[0]&8 and o[4][0][:3]==(0,0,0) and any(o[4][1][:3]):
                    v=with_cx(a,v,lambda c:(tuple(min(400,int(round(256*c[1][i]/max(L[i],1)))) for i in range(3))+(c[0][3],),(0,0,0,c[1][3])));hh=tag(a,v)[:-len(v)];ch=True;st['tints']+=1
            q.append(hh+v)
        if ch:rep[k]=b''.join(q)
    grids={u16(b) for t,b,_ in ts if t==78}
    for c,L in ringp.items():
        off=[s_ for s_,y in L if y=='off'];on=[];[on.append(s_) for s_,y in L if y=='on' and s_ not in on];r,_=rect(M.db[off[0]][1],2);B=tuple(z/20 for z in r);st['bezels']+=1
        assert len(off)==1 and len(on)==10,(f,c,L)
        if c in grids:       # under a nine-slice grid: solid facets, coloured from the photograph
            for s_ in {o2[0] for a,v,o in rects(M,c) if o[0] in M.db and M.db[o[0]][0]==39 for _,_,o2 in rects(M,o[0])}:      # the flash at the end follows the new outline
                r,_=rect(M.db[s_][1],2);l,w=r[0]/20,(r[1]-r[0])/20;t_,h_=r[2]/20,(r[3]-r[2])/20;q=[]
                for d in(0.,7.2):
                    z=4.6-d*(2-math.sqrt(2));O=[(d+z,d),(38-d-z,d),(38-d,d+z),(38-d,38-d-z),(38-d-z,38-d),(d+z,38-d),(d,38-d-z),(d,d+z)];O=O+O[:1];q+=[(l+x*w/38,t_+y*h_/38) for x,y in(O if not d else O[::-1])]
                rep[s_]=body(outline(s_,q,(255,226,168,255)))
            rep[off[0]]=facets(off[0],B,'c_bezel0');[rep.__setitem__(s_,facets(s_,B,'c_bezel1',(i+1)/10)) for i,s_ in enumerate(on)]
        else:
            q0=bitmap(off[0],'hoop0',rd('c_hoop0',.5));q1=bitmap(off[0],'hoop1',np.clip(rd('c_hoop1',.5)*np.array([1.10,1.17,1.14,1.]),0,255).round().astype(np.uint8));w=B[1]-B[0];cx,cy,ro,ri=(B[0]+B[1])/2,(B[2]+B[3])/2,20.98*w/45.5,18.42*w/45.5
            rep[off[0]]=body(box_shape(off[0],q0,B[0],B[2],w,B[3]-B[2]))
            for i,s_ in enumerate(on):
                n=max(3,int(6*(i+1)));A=[-math.pi/2+2*math.pi*(i+1)/10*j/n for j in range(n+1)];P_=[(cx+ro*math.cos(x),cy+ro*math.sin(x)) for x in A]+[(cx+ri*math.cos(x),cy+ri*math.sin(x)) for x in reversed(A)];rep[s_]=body(outline(s_,P_,('p',q1,(B[0],B[2],w,B[3]-B[2]))))
    refill={}
    for s,kind in fills.items():
        r,_=rect(M.db[s][1],2);B=(r[0]/20,r[2]/20,r[1]/20,r[3]/20)
        if kind=='clear':refill[s]=(bitmap(s,'none',np.zeros((4,4,4),np.uint8)),B)
        elif kind=='cell':q=solid_rect(M,s);refill[s]=(bitmap(s,('cell',q[1]),lamp_art('bar',q[1])),B)
        elif kind=='bead':refill[s]=(bitmap(s,'bead',rd('c_bead')),B)
        elif kind=='rods':
            z=lamp_art('pip',(78,66,56,255));h_,w_=z.shape[:2];S_=w_/6.;im=np.zeros((h_,int(round((B[2]-B[0])*S_)),4),np.uint8);n=0
            for i in M.shape(s)[2]:
                from swfdraw import chain
                for p_ in chain(M.shape(s)[2][i]):x0=min(e[0][0] for e in p_)/20-B[0];x=int(round(x0*S_));q=z[:,:im.shape[1]-x];im[:,x:x+q.shape[1]]=q;n+=1
            assert n>=30,(f,s,n);refill[s]=(bitmap(s,'rods',im),B)
        elif kind[0]=='halo':
            z=rd('c_halo',.5).astype(np.float32);z[...,:3]=np.clip(z[...,:3]*kind[2],0,255);refill[s]=(bitmap(s,('halo',kind[2]),z.round().astype(np.uint8)),(kind[1][0],kind[1][1],kind[1][0]+30.,kind[1][1]+30.))
    for c in ringp:           # the flash at the end lets the amber show through
        q=[(rep.get(c) or M.db[c][1])[:4]];fl={o[2] for a,v,o in rects(M,c) if o[0] in M.db and M.db[o[0]][0]==39}
        for a,v,hh in tags(rep.get(c) or M.db[c][1],4):
            if a in(26,70):
                o=obj(a,v)
                if o[2] in fl and v[0]&8 and o[4][0][3]>0:v=with_cx(a,v,lambda z:((*z[0][:3],int(z[0][3]*.42)),z[1]));hh=tag(a,v)[:-len(v)]
            q.append(hh+v)
        rep[c]=b''.join(q)
    if refill:
        order_b={}
        for i,(t,b,_) in enumerate(ts):
            if t in(2,22,32,83):order_b[u16(b)]=i
        # a shared picture has to sit before its earliest user
        for key,(r,host) in list(bmp.items()):
            us=[s for s,(q,_) in refill.items() if q==r[0]]
            if us:
                first=min(us,key=order_b.get)
                if first!=host:new[host].remove(r[1]);new[first].insert(0,r[1]);bmp[key]=(r,first)
        for s,(r,B) in refill.items():
            t,b=M.db[s];st['repainted']+=1
            if fills[s]=='rods':rep[s]=body(box_shape(s,r,B[0],B[1],B[2]-B[0],B[3]-B[1]));continue
            rep[s]=redraw(M,s,r,B) if t!=32 and len(shape(t,b)[1])<len(M.shape(s)[0]) else repaint(t,b,r,B)
    # ---- flat plates that carry these bars
    from parts3 import cut
    if core=='monoclemenu':
        for s,(t,b) in list(M.db.items()):
            q=solid_rect(M,s) if t in(2,22,32,83) else None
            if q and abs(q[0][2]-405)<1.5 and abs(q[0][3]-42)<1 and q[1][3]==255:r=bitmap(s,'plate',np.clip(cut('choice',405,42),0,255).round().astype(np.uint8));rep[s]=repaint(t,b,r,q[0]);st['plates']+=1
    if core=='jumpdatapanel':
        for k,(t,b) in M.db.items():
            if t==39 and inv.get(k,'').startswith('HeaderSingle'):
                q=[b[:4]];sid=None
                for a,v,hh in tags(b,4):
                    if a==26 and obj(a,v)[0] is not None and solid_rect(M,obj(a,v)[0]):
                        o=obj(a,v);z=solid_rect(M,o[0])
                        if neutral((255,)) and max(z[1][:3])-min(z[1][:3])<100 and not v[0]&64:
                            if sid is None:sid=next(ids);r=bitmap(k,'head',np.clip(cut('choice',360,30),0,255).round().astype(np.uint8));new[k].append(box_shape(sid,r,z[0][0],z[0][1],z[0][2]-z[0][0],z[0][3]-z[0][1]))
                            v=v[:3]+w16(sid)+v[5:];hh=tag(a,v)[:-len(v)];st['plates']+=1
                    q.append(hh+v)
                if sid:rep[k]=b''.join(q)
    if not rep:return None,{}
    out=[]
    for t,b,h in ts:
        k=u16(b) if t in(2,22,32,83,39) else None
        if k in new:out+=new.pop(k)
        out.append(tag(tagof(t,rep[k]),rep[k][1] if isinstance(rep[k],tuple) else rep[k]) if k in rep else h+b)
    assert not new,(f,list(new))
    from tint3 import pack;return pack(src,hd,out),dict(st)
def tagof(t,r):return r[0] if isinstance(r,tuple) else t
def clip_shape(k,ref,r,img):
    """box_shape, but the picture belongs to a larger rectangle"""
    x,y,w,h=r;t=box_shape(k,ref,x,y,w,h);I=[int(round(v*20)) for v in(img[0],img[0]+img[2],img[1],img[1]+img[3])];R=[int(round(v*20)) for v in(x,x+w,y,y+h)]
    a=image_fill(None,ref,tuple(R));assert t.count(a)==1;body=t[2 if (u16(t)&63)!=63 else 6:];return tag(32,body.replace(a,image_fill(None,ref,tuple(I))))
def bead(M,k,base):
    """the square ring as solid facets, like the key caps: it lies under a nine-slice grid, where a picture crashes the game"""
    from caps import shade
    from swfdraw import chain
    F_,L_,P_,Q_=M.shape(k);polys=[]
    for i in P_:
        for p in chain(P_[i]):
            q=[]
            for a,c,z in p:
                q.append(a)
                if c is not None:q.append((a[0]/4+c[0]/2+z[0]/4,a[1]/4+c[1]/2+z[1]/4))
            polys.append(q)
    def inside(x,y):
        n=0
        for q in polys:
            for (x0,y0),(x1,y1) in zip(q,q[1:]+q[:1]):
                if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0:n^=1
        return n
    ro,T,N=6.85,3.7,6;X0,Y0,X1,Y1=-.45,2.95,41.25,44.6;G=[]        # points along the ring: base point, outward direction
    def side(pts,o):
        for p in pts:G.append((p,o))
    def arc(cx,cy,a0):
        for j in range(5):a=math.radians(a0+22.5*j);G.append(((cx+ro*math.cos(a),cy+ro*math.sin(a)),(math.cos(a),math.sin(a))))
    l,r,u,d=X0+ro,X1-ro,Y0+ro,Y1-ro
    side([(x,Y0) for x in(9.9,20.45,30.9)],(0,-1));arc(r,u,-90);side([(X1,y) for y in(13.3,17.75,29.95,34.25)],(1,0));arc(r,d,0);side([(x,Y1) for x in(30.9,20.35,9.9)],(0,1));arc(l,d,90);side([(X0,y) for y in(34.25,29.75,17.55,13.3)],(-1,0));arc(l,u,180)
    n=len(G);V=[[(round((p[0]-o[0]*T*q/N)*20),round((p[1]-o[1]*T*q/N)*20)) for p,o in G] for q in range(N+1)];styles=[];ix={}
    def st(c):
        if c not in ix:styles.append(c);ix[c]=len(styles)
        return ix[c]
    S=[]
    for q in range(N):
        t=(q+.5)/N*2-1;sl=-t/math.sqrt(max(.10,1-t*t));row=[]
        for j in range(n):
            a,b_=G[j][1],G[(j+1)%n][1];o=(a[0]+b_[0],a[1]+b_[1]);m=math.hypot(*o) or 1;o=(round(o[0]/m,3),round(o[1]/m,3))
            c=[V[q][j],V[q][(j+1)%n],V[q+1][(j+1)%n],V[q+1][j]];cx_,cy_=sum(z[0] for z in c)/4,sum(z[1] for z in c)/4
            mid=[V[N//2][j],V[N//2][(j+1)%n]];mx,my=(mid[0][0]+mid[1][0])/2,(mid[0][1]+mid[1][1])/2       # a whole slice goes in or out
            row.append(st(shade(o,sl,base,.34,.95,.75,12)+(255,)) if inside(mx,my) else 0)
        S.append(row)
    assert len(styles)<250 and len(styles)>0;nb=len(bin(len(styles)))-2;out=[];put=lambda n_,v:out.append(format(v&((1<<n_)-1),f'0{n_}b'));put(4,nb);put(4,0);cur=[None,None,None]
    def line(p,q,f0,f1):
        if f0==f1 or p==q:return
        c0,c1,mv=f0!=cur[1],f1!=cur[2],p!=cur[0]
        if c0 or c1 or mv:
            put(6,(4 if c1 else 0)|(2 if c0 else 0)|(1 if mv else 0))
            if mv:w=max(signed(p[0]),signed(p[1]));put(5,w);put(w,p[0]);put(w,p[1])
            if c0:put(nb,f0)
            if c1:put(nb,f1)
        dx,dy=q[0]-p[0],q[1]-p[1];w=max(2,signed(dx),signed(dy));put(2,3);put(4,w-2)
        if dx and dy:put(1,1);put(w,dx);put(w,dy)
        else:put(1,0);put(1,int(dy!=0));put(w,dx or dy)
        cur[:]=[q,f0,f1]
    for q in range(N+1):
        for j in range(n):line(V[q][j],V[q][(j+1)%n],S[q-1][j] if q else 0,S[q][j] if q<N else 0)
    for q in range(N):
        for j in range(n):line(V[q][j],V[q+1][j],S[q][j],S[q][j-1])
    put(6,0);z=''.join(out);z+='0'*(-len(z)%8);box,_=rect(M.db[k][1],2);hb=WriteBits();hb.group(*box)
    return 32,w16(k)+hb.done()+bytes([len(styles)])+b''.join(b'\0'+bytes(c) for c in styles)+b'\0'+int(z,2).to_bytes(len(z)//8,'big')
def body(t):
    """a finished shape tag as (type, contents)"""
    return 32,t[2 if (u16(t)&63)!=63 else 6:]
def stone(M,k,d,bitmap,new,ids):
    """the hold on a key cap: a piece of amber in its own setting, uncovered from the left with a lit edge.
    The clip is 72 wide and the script squeezes it to the cap, 38 for one letter, so the stone is drawn for that"""
    ref=bitmap(k,'amber',rd('c_cap',.5));img=(0.,0.,72.,36.);u=72/38;L,R_,T,B=3.45*u,72-3.45*u,3.45,36-3.45;shp={};b=M.db[k][1]
    def part(q):
        q=round(q,3)
        if q not in shp:
            a,c=next(ids),next(ids);shp[q]=(a,c)
            if q>=.999:new[k].append(outline(a,[(0,0),(72,0),(72,36),(0,36)],('p',ref,img)));shp[q]=(a,None);return shp[q]
            x=L+(R_-L)*q;E=[(x+2.0*u*(1-((y-18)/(B-18))**2)*min(1,(1-q)*5,q*6)-.6*u,y) for y in np.linspace(T,B,15)]
            new[k].append(outline(a,[(0,0),(E[0][0],0)]+E+[(E[-1][0],36),(0,36)],('p',ref,img)))
            new[k].append(outline(c,[(max(L+.6*u,x_),y) for x_,y in E[1:-1]]+[(max(L+.6*u,x_-1.05*u*(1-((y-18)/(B-18))**2)),y) for x_,y in reversed(E[1:-1])],(255,214,128,185)))
        return shp[q]
    fr=1;seq=[b[:4]];cur=None;cx=((256,256,256,0),(0,0,0,0));lit=[False,False]
    for a,v,hh in tags(b,4):
        if a==1:fr+=1;seq.append(hh+v);continue
        if a in(26,70):
            o=obj(a,v);assert o[2] not in(20,21)
            if o[2]==d:
                if v[0]&8 and fr>1:cx=((256,256,256,min(256,int(o[4][0][3]*2.4))),(0,0,0,0))
                if fr>1 and o[3]:cur=min(1.,o[3][0])
                seq.append(hh+v)
                if fr>1 and cur is not None:
                    for i in(0,1):
                        if lit[i]:seq.append(tag(28,w16(20+i)))
                    q=part(1. if fr>=25 else cur);lit=[True,q[1] is not None and .04<cur<.97]
                    for i in(0,1):
                        if lit[i]:t_=bytes([2|4|8])+w16(20+i)+w16(q[i])+mat(1,1,0,0)+cxform(*cx);seq.append(tag(26,t_))
                continue
        seq.append(hh+v)
    return b''.join(seq)
BANDS=[0,.22,.6,1.,1.35,1.75,2.15,2.32,2.75,3.2,3.65,4.1,4.55,5.,5.48,5.66,6.05,6.4,6.8,7.2]
def facets(k,B,art,part=None,side=12,corner=3,S=38.,c0=4.6):
    """a bezel as a net of small solid facets, each one coloured from the photograph. part: only the channel, that far round"""
    im=cv2.imread(F+art+'.png',-1).astype(np.float32);k_=im.shape[1]/S;V=[];n=4*(side+corner);kx,ky=(B[1]-B[0])/S,(B[3]-B[2])/S
    for d in BANDS:
        c=c0-d*(2-math.sqrt(2));l,r=d,S-d;O=[(l+c,l),(r-c,l),(r,l+c),(r,r-c),(r-c,r),(l+c,r),(l,r-c),(l,l+c)];q=[]
        for e in range(8):
            m=corner if e%2 else side;a,b_=O[e],O[(e+1)%8];q+=[(a[0]+(b_[0]-a[0])*j/m,a[1]+(b_[1]-a[1])*j/m) for j in range(m)]
        q=q[side//2:]+q[:side//2];V.append(q)
    N=len(BANDS)-1;I=slice(0,N) if part is None else slice(BANDS.index(2.32),BANDS.index(5.48));C={};m=n if part is None else int(round(n*part))
    for i in range(*I.indices(N)):
        for j in range(m):
            p=[V[i][j],V[i][(j+1)%n],V[i+1][(j+1)%n],V[i+1][j]];acc=[]
            for u in(.17,.5,.83):
                for w in(.17,.5,.83):
                    x=(p[0][0]*(1-u)+p[1][0]*u)*(1-w)+(p[3][0]*(1-u)+p[2][0]*u)*w;y=(p[0][1]*(1-u)+p[1][1]*u)*(1-w)+(p[3][1]*(1-u)+p[2][1]*u)*w;xi=min(im.shape[1]-1,int(x*k_));yi=min(im.shape[0]-1,int(y*k_));acc.append(im[yi,xi,:3])
            C[i,j]=np.mean(acc,0)[::-1]
            if part is not None:C[i,j]=np.clip(C[i,j]*np.array([1.14,1.17,1.10]),0,255)
            if part is not None and part<1 and j>=m-2:C[i,j]=np.clip(C[i,j]*(1.10 if j==m-2 else 1.26)+(6 if j==m-2 else 22),0,255)      # the end that is moving glows
    K_=list(C);X=np.array([C[q] for q in K_],np.float32);nc=min(200,len(np.unique(X.round(),axis=0)));_,lab,cen=cv2.kmeans(X,nc,None,(3,30,.2),1,cv2.KMEANS_PP_CENTERS);styles=[tuple(int(z) for z in c.round()) for c in cen];S_={q:int(l)+1 for q,l in zip(K_,lab.ravel())}
    G=[[(int(round((B[0]+x*kx)*20)),int(round((B[2]+y*ky)*20))) for x,y in q] for q in V];nb=len(bin(len(styles)))-2;out=[];put=lambda n_,v:out.append(format(v&((1<<n_)-1),f'0{n_}b'));put(4,nb);put(4,0);cur=[None,None,None]
    def line(p,q,f0,f1):
        if f0==f1 or p==q:return
        a,b_,mv=f0!=cur[1],f1!=cur[2],p!=cur[0]
        if a or b_ or mv:
            put(6,(4 if b_ else 0)|(2 if a else 0)|(1 if mv else 0))
            if mv:w=max(signed(p[0]),signed(p[1]));put(5,w);put(w,p[0]);put(w,p[1])
            if a:put(nb,f0)
            if b_:put(nb,f1)
        dx,dy=q[0]-p[0],q[1]-p[1];w=max(2,signed(dx),signed(dy));put(2,3);put(4,w-2)
        if dx and dy:put(1,1);put(w,dx);put(w,dy)
        else:put(1,0);put(1,int(dy!=0));put(w,dx or dy)
        cur[:]=[q,f0,f1]
    g=lambda i,j:S_.get((i,j%n),0)
    for i in range(N+1):
        for j in range(n):line(G[i][j],G[i][(j+1)%n],g(i-1,j),g(i,j))
    for i in range(N):
        for j in range(n):line(G[i][j],G[i+1][j],g(i,j),g(i,j-1))
    put(6,0);z=''.join(out);z+='0'*(-len(z)%8);P_=[p for i in range(N+1) for j,p in enumerate(G[i]) if part is None or any((a,b_%n) in S_ for a in(i-1,i) for b_ in(j-1,j))];bits=WriteBits();bits.group(min(p[0] for p in P_),max(p[0] for p in P_),min(p[1] for p in P_),max(p[1] for p in P_))
    return 32,w16(k)+bits.done()+bytes([len(styles)])+b''.join(b'\0'+bytes(c)+b'\xff' for c in styles)+b'\0'+int(z,2).to_bytes(len(z)//8,'big')
def redraw(M,k,ref,B):
    """rewrite a shape whose styles change half way through its outline, with one picture for all of it"""
    from swfdraw import chain
    F_,L_,P_,Q_=M.shape(k);assert not Q_;box,_=rect(M.db[k][1],2);bits=WriteBits();bits.group(*box);hd=bits.done();e=WriteBits();e.num(4,1);e.num(4,0);first=True
    for i in P_:
        for p in chain(P_[i]):
            x,y=p[0][0];n=max(signed(x),signed(y));e.bits+='0'+('00101' if first else '00001')+format(n,'05b');e.num(n,x);e.num(n,y)
            if first:e.bits+='1'
            first=False
            for a,c,z in p:
                if c is None:
                    dx,dy=z[0]-a[0],z[1]-a[1]
                    if not dx and not dy:continue
                    n=max(2,signed(dx),signed(dy));e.bits+='11'+format(n-2,'04b')+'1';e.num(n,dx);e.num(n,dy)
                else:
                    v=(c[0]-a[0],c[1]-a[1],z[0]-c[0],z[1]-c[1]);n=max(2,*map(signed,v));e.bits+='10'+format(n-2,'04b')
                    for q in v:e.num(n,q)
    e.bits+='000000';I=tuple(int(round(v*20)) for v in(B[0],B[2],B[1],B[3]))
    return 32,w16(k)+hd+b'\x01'+image_fill(None,ref,I)+b'\0'+e.done()
def repaint(t,b,ref,B):
    """swap every plain fill of a shape for one picture laid over box B"""
    box,fs,_=shape(t,b);I=tuple(int(round(v*20)) for v in(B[0],B[2],B[1],B[3]))
    for a,j,e,c in sorted(fs,key=lambda x:-x[1]):
        if a==0:b=b[:j]+image_fill(None,ref,I)+b[e:]
    return b
if __name__=='__main__':
    if len(sys.argv)>2 and sys.argv[2]=='run':
        N=os.environ.get('SRC','new/Interface/');O=sys.argv[1];os.makedirs(O,exist_ok=True)
        for f in sys.argv[3:] or sorted(os.listdir(N)):
            if not f.endswith(('.swf','.gfx')) or f.startswith('fonts'):continue
            try:r,s=run(open(N+f,'rb').read(),f)
            except Exception as e:import traceback;print('!!',f,repr(e)[:150],traceback.format_exc().split('\n')[-4].strip()[:150]);continue
            if r:open(O+'/'+f,'wb').write(r);print(f,s)
        sys.exit()
    D=sys.argv[1] if len(sys.argv)>1 else 'new/Interface/'
    for p in sorted(glob.glob(D+'*')):
        f=os.path.basename(p)
        if not f.endswith(('swf','gfx')) or '_lrg' in f:continue
        M=Movie(p);inv={v:n for n,v in M.cls.items()};P=parents(M)
        for k,d0,ds,B,a0,s0,S,gr in find(M):
            print(f,k,inv.get(k,''),'d%d'%d0,ds,'box %.0f,%.0f %.0fx%.1f'%(B[0],B[1],B[2]-B[0],B[3]-B[1]),'track a%d #%02x%02x%02x'%(a0,*s0[:3]),S,'GRID' if gr else '','up',[(inv.get(q,q),n,c) for q,n,_,c in P.get(k,[])[:3]])
