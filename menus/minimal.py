"""The minimalistic HUD: python3 minimal.py IN OUT
IN holds finished HUD movies (the core's or those of a patch), OUT gets the same files with the wood, leather and glass taken out: hairlines of brass,
thin gauges of cream, and a faint shade behind them. Only shapes change, and every picture that goes is replaced by plain colours, which the game can always draw.
Clips, names, places and scripts stay, so scripts of the game, of StarUI HUD and of Suit Protection Meter find everything they look for.

Works by role, not by number, because the large text files count differently: see watch() and health(); panels() does the rest by size and colour."""
import sys,os,re,math,zlib;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1']
import numpy as np
from swfdraw import Movie,chain
from tools22 import *
from tint3 import pack
from shapely.geometry import Polygon,Point,box as Box,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
BRASS=(214,172,108);CREAM=(255,234,202);DARK=(17,13,10);RED=(226,62,48)
# ---- shapes out of areas
def encode(k,parts,box=None):
    """a Shape3 of solid areas, later ones above. parts: [(area, (r,g,b), opacity 0 to 1)]; box keeps the size that scripts may measure"""
    st=[];bits=[];put=lambda n,v:bits.append(format(v&((1<<n)-1),'0%db'%n)) if n else None;rings=[];tw=lambda p:(round(p[0]*20),round(p[1]*20))
    for a,c,o in parts:
        for p in getattr(a,'geoms',[a]):
            if p.is_empty or p.geom_type!='Polygon':continue
            if (c,o) not in st:st.append((c,o))
            for r in(p.exterior,*p.interiors):
                q=[tw(x) for x in r.coords];q=[x for i,x in enumerate(q) if not i or x!=q[i-1]]
                if len(q)>3:rings.append((st.index((c,o))+1,q))
    if not st:st=[(DARK,0)];x0,x1,y0,y1=[round(v*20) for v in box or(0,1,0,1)];rings=[(1,[(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)])]
    xs=[x for _,q in rings for x,_y in q];ys=[y for _,q in rings for _x,y in q];b=(min(xs),max(xs),min(ys),max(ys))
    if box:b=(min(b[0],round(box[0]*20)),max(b[1],round(box[1]*20)),min(b[2],round(box[2]*20)),max(b[3],round(box[3]*20)))
    w=WriteBits();w.group(*b);nb=len(st).bit_length();put(4,nb);put(4,0)
    # several areas of one shape may not overlap in this format, so each colour change starts a new layer
    last=None
    for f,q in rings:
        new=last is not None and f<last;last=f
        x,y=q[0];n=max(signed(x),signed(y));put(6,1|4);put(5,n);put(n,x);put(n,y);put(nb,f);del new
        for (x0,y0),(x1,y1) in zip(q,q[1:]):
            dx,dy=x1-x0,y1-y0;n=max(2,signed(dx),signed(dy));put(2,3);put(4,n-2)
            if dx and dy:put(1,1);put(n,dx);put(n,dy)
            else:put(1,0);put(1,int(dy!=0));put(n,dx or dy)
    put(6,0);z=''.join(bits);z+='0'*(-len(z)%8)
    return tag(32,w16(k)+w.done()+bytes([len(st)])+b''.join(b'\0'+bytes(c)+bytes([round(o*255)]) for c,o in st)+b'\0'+int(z,2).to_bytes(len(z)//8,'big'))
def flat(parts):
    """areas that lie over each other become areas side by side, with the colours they have together"""
    out=[]
    for a,c,o in parts:
        new=[];rest=a
        for b,d,p in out:
            i=b.intersection(a)
            if i.is_empty or i.area<1e-4:new.append((b,d,p));continue
            r=b.difference(a);q=o+p*(1-o);m=tuple(round((x*o+y*p*(1-o))/q) if q else x for x,y in zip(c,d))
            if not r.is_empty:new.append((r,d,p))
            new.append((i,m,q));rest=rest.difference(b)
        if not rest.is_empty:new.append((rest,c,o))
        out=new
    return out
def area(M,k,want=None):
    """{fill: area} of a shape in the movie, curves as short lines"""
    F,L,P,Q=M.shape(k);R={}
    for i,e in P.items():
        g=None
        for p in chain(e):
            pts=[]
            for a,c,b in p:
                if c is None:pts.append(a)
                else:pts+=[((1-t)**2*a[0]+2*t*(1-t)*c[0]+t*t*b[0],(1-t)**2*a[1]+2*t*(1-t)*c[1]+t*t*b[1]) for t in(0,.25,.5,.75)]
            if len(pts)>2:
                q=Polygon([(x/20,y/20) for x,y in pts]).buffer(0);g=q if g is None else g.symmetric_difference(q)
        if g is not None:R[i-1]=(g,F[i-1])
    return R
def ring(x,y,r0,r1,a0=0,a1=360,step=2.):
    """part of a ring; angles in degrees, clockwise from the right"""
    n=max(2,int(abs(a1-a0)/step));A=[math.radians(a0+(a1-a0)*i/n) for i in range(n+1)];P=lambda r,A:[(x+r*math.cos(t),y+r*math.sin(t)) for t in A]
    if a1-a0>=360:return Polygon(P(r1,A),[P(r0,A)] if r0 else [])
    return Polygon(P(r1,A)+P(r0,A[::-1]))
def shade(a,strength,soft,steps=5):
    """a dark ground that fades out at its edge: a few areas inside each other. a is its full size"""
    o=1-(1-strength)**(1/steps);core=a.buffer(-soft,join_style=2);return flat([(core.buffer(soft*(1-i/(steps-1))),DARK,o) for i in range(steps)])
# ---- a movie that is being changed
class Mov(Movie):
    def __init__(s,p):
        super().__init__(p);s.raw=open(p,'rb').read();s.new={};s.top=max([k for k in s.db]+[0]);s.box={k:[v/20 for v in rect(b,2)[0]] for k,(t,b) in s.db.items() if t in(2,22,32,83)};s.extra=[];s.log=[]
    def put(s,k,parts,why=''):
        s.new[k]=encode(k,flat(parts),s.box[k]);s.log.append((k,why))
    def pic(s,k):
        """the picture of a shape: its number, or None"""
        if k not in s.box:return None
        try:_,fs,_i=shape(*s.db[k])
        except Exception:return None
        q=[u16(s.db[k][1],f[1]+1) for f in fs if f[0]>=64];q=[x for x in q if x!=65535];return q[0] if q else None
    def rows(s,k):
        """(frame, tag, bytes, obj) of every placement in a clip"""
        f=1
        for a,v,_ in tags(s.sprite(k),4):
            if a==1:f+=1
            elif a in(26,70):yield f,a,v,obj(a,v)
    def sprite(s,k):return s.new[k][-len(s.db[k][1]):] if k in s.new and False else s.db[k][1]
    def first(s,k):
        """{depth: obj} of what a clip ever places, the first time each"""
        R={}
        for f,a,v,o in s.rows(k):
            if o[0] is not None:R.setdefault(o[2],o)
        return R
    def edit(s,k,fn):
        """fn(frame, obj) gives None or a new matrix (sx, sy, x, y) and/or a new character: dict(m=, k=)"""
        b=s.db[k][1];o=[b[:4]];f=1;n=0
        for a,v,h in tags(b,4):
            if a==1:f+=1
            if a in(26,70):
                q=obj(a,v);r=fn(f,q)
                if r:v=replace(a,v,r);h=tag(a,v)[:-len(v)];n+=1
            o.append(h+v)
        assert n,('nothing changed in',k);b=b''.join(o);s.db[k]=(39,b);s.new[k]=tag(39,b);return n
    def copy(s,k):
        """the same clip or shape again, under a new number"""
        s.top+=1;t,b=s.db[k];b=w16(s.top)+b[2:];s.db[s.top]=(t,b);s.extra.append((k,s.top));
        if k in s.box:s.box[s.top]=s.box[k]
        return s.top
    def out(s):
        o=[];left=dict(s.new);more={}
        for a,b in s.extra:more.setdefault(a,[]).append(b)
        for t,b,h in s.ts:
            k=u16(b) if t in(2,22,32,83,39,37) else None
            o.append(left.pop(k) if k in left else tag(37,s.db[k][1]) if t==37 and s.db[k][1]!=b else h+b)
            for q in more.get(k,()):t2,b2=s.db[q];o.append(left.pop(q,None) or tag(t2,b2))
        assert not left,left.keys();o=prune(o);return pack(s.raw,s.head,o)
def replace(a,v,r):
    """a placement with another matrix or character"""
    q=v[1] if a!=26 else 0;i=2 if a!=26 else 1;i+=2
    if q&8 or(q&16 and v[0]&2):_,i=name(v,i)
    if v[0]&2:
        if 'k' in r:v=v[:i]+w16(r['k'])+v[i+2:]
        i+=2
    if 'm' in r:
        assert v[0]&4;_,j=matrix(v,i);sx,sy,x,y=r['m'];v=v[:i]+mat(sx,sy,x*20,y*20)+v[j:]
    return v
def prune(L):
    """leave out pictures that nothing draws any more"""
    P=[(x,next(tags(x,0))) for x in L];use=set()
    for x,(t,b,_) in P:
        if t in(2,22,32,83):
            try:use|={u16(b,f[1]+1) for f in shape(t,b)[1] if f[0]>=64}
            except Exception:use|={u16(b,i) for i in range(len(b)-1)}          # can't be read: keep whatever number it might name
        elif t in(56,76):
            i=2
            for _ in range(u16(b)):use.add(u16(b,i));i=b.index(b'\0',i+2)+1
        elif t in(46,84):use|={u16(b,i) for i in range(len(b)-1)}
    return [x for x,(t,b,_) in P if not(t in(20,36) and u16(b) not in use)]
# ---- the watch
def watch(M):
    W=M.cls['BottomLeftGroup'];F=M.first(W);N={o[1]:o for o in F.values() if o[1]};box=lambda k:M.box[k];big=lambda o,a,b:o[0] in M.box and a<box(o[0])[1]-box(o[0])[0]<b
    # the case, the plain dial behind the watch's pages
    for o in F.values():
        if big(o,223,225) and M.pic(o[0]):M.put(o[0],flat(shade(ring(56,56,0,111),.5,13,9)+[(ring(56,56,109.7,110.9),BRASS,.75)]),'case')
        if big(o,181,183) and M.pic(o[0]):M.put(o[0],[],'dial')
    out=next(iter(M.first(N['WatchOutline_mc'][0]).values()))[0];M.put(out,[],'rim')
    # where the player looks: the light part of the ring, as a thin arc
    for o in F.values():
        if o[1] or o[0] not in M.db or M.db[o[0]][0]!=39:continue
        for q in M.first(o[0]).values():
            if q[0] in M.box and abs(box(q[0])[1]-box(q[0])[0]-218)<.5 and len(M.shape(q[0])[0])==2:
                A=area(M,q[0]);g=max(A.values(),key=lambda v:v[1][1][3] if v[1][0]=='c' else 0)[0];M.put(q[0],[(g.intersection(ring(0,0,105.2,107.8)),CREAM,.9)],'view')
    # oxygen and carbon dioxide: the same arcs, a fifth as wide, on a faint track
    def arcs(clip,c,r0,r1):
        for o in clip:
            for _f,_a,_v,q in M.rows(o):
                if q[0] in M.box and q[0] not in M.new:
                    A=area(M,q[0]);M.put(q[0],[(g.intersection(ring(*c,r0,r1)),f[1][:3],1) for g,f in A.values()],'arc')
    for host,r in(('O2CO2_mc',(84,88)),):
        G=M.first(N[host][0]);H={o[1]:o for o in G.values()};k=next(M.rows(H['O2Anim_mc'][0]))[3][0];b=box(k);c=((b[0]+b[1])/2,0);arcs((H['O2Anim_mc'][0],H['CO2Anim_mc'][0]),c,*r)
        for o in G.values():
            if M.pic(o[0]):
                w=box(o[0])[1]-box(o[0])[0];M.put(o[0],[(ring(90,0,*r,0,180),CREAM,.2)] if w>150 else [],'glass')
    for o in M.first(N['O2CO2thin_mc'][0]).values():
        if M.pic(o[0]):M.put(o[0],[],'glass')
    # day and night: a small planet
    D=N['DayCycleBase_mc'][0];M.edit(D,lambda f,o:dict(m=(SMALL,SMALL,o[3][4],o[3][5])) if o[3] else None)
SMALL=.6
# ---- health and ammunition
def health(M):
    H=M.cls['BottomRightGroup'];F=M.first(H);N={o[1]:o for o in F.values() if o[1]}
    bg=[o for o in F.values() if not o[1]]
    for o in bg:
        if o[0] in M.box:
            x0,x1,y0,y1=M.box[o[0]];h=y1-y0
            if M.pic(o[0]):M.put(o[0],[],'case' if h>20 else 'glass')
        else:
            for q in M.first(o[0]).values():
                if q[0] in M.box:M.put(q[0],[],'grey ground')
    # one ground for all, in place of the lower half of the case
    low=max((o for o in bg if o[0] in M.box),key=lambda o:M.box[o[0]][3]-M.box[o[0]][2]);x,y=low[3][4:6];a=Box(-322-x,-96-y,14-x,14-y).buffer(0);M.put(low[0],shade(a,.6,20,11),'ground')
    # bars: the leaf that every bar scales
    leaf=M.first(N['HealthBarEmpty_mc'][0]);o=next(iter(leaf.values()))
    full=M.copy(N['HealthBarEmpty_mc'][0])                                    # as it was, for the boost pack's mask
    thin=lambda y,h:lambda f,o:dict(m=(o[3][0],h/6,o[3][4],y)) if o[3] else None
    M.edit(N['HealthBarEmpty_mc'][0],thin(3,3.4))
    jet=M.first(N['JetpackMeterWrapper_mc'][0]);J=next(iter(jet.values()))[0];M.edit(J,lambda f,o:dict(k=full) if o[0]==N['HealthBarEmpty_mc'][0] else None)
    q=M.first(J)
    for o in q.values():
        if M.pic(o[0]):                                                  # the glass lies over the bars. Now it is the ground for them and the word, open where the bar is
            x,y=o[3][4:6];M.put(o[0],[(g.difference(Box(.2-x,10.2-y,300.3-x,13.8-y)),*c) for g,*c in shade(Box(-14-x,-26-y,314-x,26-y),.6,20,11)],'ground')
    bar=next(o for o in q.values() if o[1]=='BoostBarFill_mc')[0];M.edit(bar,thin(12,3.4))
    # the word over the bar: the bar says it alone
    for o in M.first(N['Health_mc'][0]).values():hide(M,o[0])
def hide(M,k):
    """letters without colour; the field stays for scripts"""
    t,b=M.db[k];i,_=txtpos(b);assert i;b=b[:i+3]+b'\0'+b[i+4:];M.db[k]=(37,re.sub(rb'\$[A-Za-z_]+(?=<)',b'',b))
# ---- plates, cases and glass of the other files
def panels(M,s):
    """every picture of ours by its size and colour. Icons, badges, stars and key caps stay as they are"""
    many=sum(M.box[k][1]-M.box[k][0]>400 and M.pic(k) is not None for k in M.box)>20
    foot={o[0] for _f,_a,_v,o in M.rows(M.cls['HearthlightPanel']) if o[2]==2} if 'HearthlightPanel' in M.cls else set();body={o[0] for _f,_a,_v,o in M.rows(M.cls['HearthlightPanel']) if o[2]==1} if foot else set()
    for k in sorted(M.box):
        n=M.pic(k)
        if n is None or M.image(n) is None:continue
        x0,x1,y0,y1=M.box[k];w,h=x1-x0,y1-y0;_w,_h,a=M.image(n);al=a[...,0]/255.
        if s in('hudmessagesmenu','commsrelaydevice') and w<200 and h>60:continue                     # the badges of the level
        if w<100 and not(s=='hudmenu' and (w,h)==(48,48)):continue
        mid=a[_h//4:max(_h//4+1,3*_h//4),_w//4:3*_w//4].reshape(-1,4).astype(float);q=mid[:,0].mean()/255
        c=tuple(mid[:,i].mean()/max(q,.01) for i in(1,2,3));top=max(c);hue=tuple(round(v*min(3.,215/max(top,1))) for v in c)
        cols=np.where(al.mean(0)>.55*al.mean(0).max())[0];l,r=x0+cols[0]*w/_w,x0+(cols[-1]+1)*w/_w          # some plates have an empty strip at one side
        if hue[0]>hue[1]>hue[2] and hue[1]/hue[0]<.68:hue=BRASS                 # mahogany stands for "nothing special"
        B=lambda a,b,c,d:Box(a,b,c,d);full=B(l,y0,r,y1)
        if q<.5 or h<12:                                                     # glass over a gauge, rims, thin gold
            if h<5:continue
            M.put(k,[],'glass');continue
        if s=='hudrolloveractivationwidget':
            dark=top<62
            if 365<w<385 and 26<h<42:M.put(k,[] if dark else flat([(full,DARK,.3),(full,hue,.2),(B(l,y0,l+2.5,y1),hue,1)]),'row')
            elif w>400 and 26<h<42 and x0>100:M.put(k,[],'seam')                     # the shadow line round the title
            elif w>400 and 26<h<42:M.put(k,[(B(l,y0,r,y1-(0 if many else 4.5)),DARK,.75),(B(l,y1-1.4,r,y1),hue if not dark else BRASS,.9)],'title')
            elif many and w>400 and y0>100:M.put(k,[],'foot')                                  # StarUI's list: a case for every length and a foot that goes along, in one piece here
            elif many and w>400:M.put(k,[(B(l,y0,r,y1+16),DARK,.72),(B(l,y0,r,y0+30.5),DARK,.1),(B(l,y0+29.1,r,y0+30.5),BRASS,.9)],'case')          # the name bar is part of it
            else:M.put(k,[(full,DARK,.72)] if dark or h>45 else [(full,hue,.26),(B(l,y0,l+2.5,y1),hue,1)],'case')
        elif s=='invitemcard':
            if k in foot:M.put(k,[],'foot');continue
            if k in body:M.put(k,[(B(l,y0,r,y1+16),DARK,.72)],'card');continue
            head=75<h<125 and top>=62 or h<125 and h>75 and k<30000
            M.put(k,[(full,DARK,.75),(B(l,y1-1.4,r,y1),hue if top>=62 else BRASS,.9)] if head else [(full,DARK,.72)],'card')
        elif s in('hudmessagesmenu','commsrelaydevice'):M.put(k,[(full,DARK,.68),(B(l,y0,l+2,y1),BRASS,.9)],'notice')
        else:M.put(k,[(full,DARK,.55)] if top<62 else [(full,hue,.3)],'plate')
PANELS=('hudmenu','hudmessagesmenu','hudrolloveractivationwidget','invitemcard')
def make(a,b):
    """the minimalistic version of the file a, as b. False if it isn't one of these menus"""
    f=os.path.basename(a);s=f.rsplit('.',1)[0].lower().replace('_lrg','')
    if s=='playerhudcomponents':M=Mov(a);watch(M);health(M)
    elif f.endswith('.gfx') and s in PANELS or s=='commsrelaydevice':M=Mov(a);panels(M,s)      # the .gfx of the item card is the HUD's, the .swf that of the inventory
    else:return False
    assert M.log,a;r=M.out();os.makedirs(os.path.dirname(b) or '.',exist_ok=True)
    if os.path.lexists(b):os.remove(b)                                  # the parts may be hard links
    open(b,'wb').write(r);print(b,len(M.raw)>>10,'->',len(r)>>10,'KB',len(M.log),'shapes');return True
# the installer's parts: the folder in HUD look, where the painted files are, and the files. ('' = Core)
SETS=[('Minimalistic choice','',('invitemcard.gfx','invitemcard_lrg.gfx','playerhudcomponents_lrg.gfx')),('Container list','',('hudmenu.gfx','hudmenu_lrg.gfx','hudrolloveractivationwidget.gfx','hudrolloveractivationwidget_lrg.gfx')),
 ('Watch and health','',('playerhudcomponents.gfx',)),('Subtitles','',('hudmessagesmenu.gfx','hudmessagesmenu_lrg.gfx')),
 ('StarUI HUD','StarUI HUD',('hudmenu.gfx','hudmenu_lrg.gfx','hudrolloveractivationwidget.gfx','hudrolloveractivationwidget_lrg.gfx')),('Suit Protection Meter','Suit Protection Meter',('playerhudcomponents.gfx',)),
 ('Enhanced Subtitles','Enhanced Subtitles',('hudmessagesmenu.gfx','hudmessagesmenu_lrg.gfx')),('ChronoMark MK II','ChronoMark MK II',('commsrelaydevice.swf','commsrelaydevice_lrg.swf'))]
def parts(W):
    """makes HUD look/ in the installer's folder. The painted files of the mods move there, because an option of theirs brings only what both looks share"""
    import shutil;L=W+'/HUD look/'
    for n,mod,F in SETS:
        for f in F:
            a=W+('/Patches/%s'%mod if mod else '/Core')+'/Interface/'+f
            if mod:
                q=L+'Wood and brass/%s/Interface/'%n+f
                if os.path.exists(a):os.makedirs(os.path.dirname(q),exist_ok=True);shutil.move(a,q)
                a=q
            assert make(a,L+'Minimalistic/%s/Interface/'%n+f),f
    horizon(W)
def horizon(W):
    """Horizon UI's HUD comes in both looks from horizon-ui/build.sh. The list of a container is the game's, for the case that Horizon's own is turned off: copies of Core's"""
    import shutil;L=W+'/HUD look/'
    for a,b in((W+'/Core','Wood and brass'),(L+'Minimalistic/Container list','Minimalistic')):
        for f in('hudrolloveractivationwidget.gfx','hudrolloveractivationwidget_lrg.gfx'):
            q=L+b+'/Horizon UI/Interface/'+f
            if os.path.isdir(os.path.dirname(q)):
                if os.path.lexists(q):os.remove(q)
                shutil.copyfile(a+'/Interface/'+f,q)
if __name__=='__main__':
    if sys.argv[1]=='parts':parts(sys.argv[2].rstrip('/'))
    else:
        I,O=sys.argv[1:3]
        for f in sorted(os.listdir(I)):
            if os.path.isfile(I+'/'+f):make(I+'/'+f,O+'/'+f)
