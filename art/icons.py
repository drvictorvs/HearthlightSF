"""Icons as small castings: champleve enamel in brass, ivory, leather and glass. Used by menus/icons.py, which knows where each one goes.
A design is a list of layers from the bottom up. Many designs share one sheet, so that Blender starts once for a few dozen of them.
python3 icons.py NAME[,NAME] [samples] renders the designs drawn here to out/ic/."""
import sys,os
sys.path[:0]=['/work/art']
from markers import *
from scipy.ndimage import binary_fill_holes,label
RI=6;CELL=76.
IVORY=('9c7a48','f3dcae','fffaf0');AQUA=AQ;AMBER=('5a2002','e08a1c','ffe0a0');GARNET=('4a0508','c81c1c','ff8a6a');MOSS=('16330f','5f9a3c','d2f0a0');SMOKED=('0e1a20','3a5a66','c4e0e6')
def shade(h,f):v=[int(h[i:i+2],16) for i in(0,2,4)];return '%02x%02x%02x'%tuple(int(max(0,min(255,q*f))) for q in v)
def mix(h,o,f):a,b=([int(q[i:i+2],16) for i in(0,2,4)] for q in(h,o));return '%02x%02x%02x'%tuple(int(x+(y-x)*f) for x,y in zip(a,b))
def toned(h):
    """enamel in a colour somebody else chose: never so dark that the slot swallows it, never so pure that it looks printed"""
    import colorsys;r,g,b=(int(h[i:i+2],16)/255 for i in(0,2,4));H,L,S=colorsys.rgb_to_hls(r,g,b);L=min(max(L,.40),.70);S=min(S,.72);q='%02x%02x%02x'%tuple(int(v*255) for v in colorsys.hls_to_rgb(H,L,S));return shade(q,.34),q,mix(q,'fff6e0',.62)
class Cell(P2):
    """one design in its own square, centred on (0,0)"""
    def __init__(s,seed=1,size=CELL):
        P2.__init__(s,-size/2,size/2,-size/2,size/2,m=0,r=RI,seed=seed);s.put(np.ones_like(s.z),hexl('120a06')*np.ones((1,1,3),np.float32),.55);s.z[:]=-.6;s.sil=np.full_like(s.z,-9.);s.seed=seed;s.top=np.zeros_like(s.z)
    def dist(s,q):
        """distance inside a coverage map, negative outside"""
        k=(q>.5).astype(np.uint8);a=cv2.distanceTransform(k,cv2.DIST_L2,5);b=cv2.distanceTransform(1-k,cv2.DIST_L2,5);return blur(np.where(q>.5,a-1+q,-(b-q)),.7)/s.R
    def seam(s,d,w=.7):
        """a dark joint round a part that lies on another"""
        m=(d>-w)&(d<=.05);s.z=np.where(m,np.maximum(s.z-.9,-.2),s.z);k=m[...,None];s.col=np.where(k,hexl('120a06'),s.col).astype(np.float32);s.metal=np.where(m,0,s.metal);s.coat=np.where(m,0,s.coat);s.rough=np.where(m,.6,s.rough)
    def part(s,d,mat,base=1.,rim=0.,rad=7.,h=.42,tint='dcae62',hot=1.,seed=None,seam=True,ext=None,rough=None,vein=.45):
        """d: distance field. mat: a tone of three colours (enamel, stone, glass), 'brass', 'steel', 'leather:RRGGBB', 'wood:RRGGBB', 'cloth:RRGGBB', 'dark'"""
        sd=s.seed if seed is None else seed;s.sil=np.maximum(s.sil,d);on=d>0
        if seam:s.seam(d)
        if not on.any():return
        ys,xs=np.nonzero(on);cx,cy=(xs.mean()+.5)/s.R+s.ox,(ys.mean()+.5)/s.R+s.oy;e=d-rim;m=(e>0).astype(np.float32)
        if isinstance(mat,tuple):
            if (e>0).any():cab(s,np.where(e>0,e,0),min(rad,max(float(e.max()),1.2)),mat,seed=sd,h=h,base=base+(rim>0)*.25,hot=hot,cx=cx,cy=cy,sheen=.22,ext=ext or max(xs.max()-xs.min(),ys.max()-ys.min())/s.R*.55,vein=vein)
        elif mat in('brass','steel'):
            z=base+rad*h*np.sqrt(np.clip(1-(1-np.clip(e/rad,0,1))**2,0,1));s.z=np.where(e>0,z,s.z);s.brass(m,k=2.2,ou=60*sd,tint=tint if mat=='brass' else 'aeb6ba',rough=rough or(.19 if mat=='brass' else .24),wear=.14);s.coat*=1-m
        else:
            k,c=mat.split(':') if ':' in mat else(mat,'160d08');z=base+rad*h*np.sqrt(np.clip(1-(1-np.clip(e/rad,0,1))**2,0,1))
            if k=='wood':q=s.z.copy();s.wood(m,k=9,ou=90*sd,ov=61*sd,tint=c,relief=.05,coat=.9,contrast=1.2);s.z=np.where(e>0,z+(s.z-q),q)
            else:
                n=(s.noise(1.5 if k=='cloth' else 2.6,sd+4,3)-.5);s.put(m,(hexl(c)*np.exp(n*.55+(s.noise(16,sd+8,3)-.5)*.7)[...,None]).astype(np.float32),{'dark':.5,'cloth':.72,'leather':.45}[k],0,{'leather':.35}.get(k,0));s.z=np.where(e>0,z+n*.35,s.z)
        if rim>0:
            r=((d>=0)&(d<rim)).astype(np.float32);u=np.clip(d/rim,0,1);s.z=np.where(r>0,base+.95*rim*np.sqrt(np.clip(1-(2*u-.95)**2/1.12,0,1)),s.z);s.brass(r,k=2.2,ou=40,tint=tint,rough=.19,wear=.12);s.coat*=1-r
    def shape(s,fn,*a,**k):s.part(s.field(fn),*a,**k)
    def ground(s,d,w=1.1):
        """a dark bed that reaches a little further than the icon, so that it stands off parchment as well as off a bright sky"""
        s.sil=np.maximum(s.sil,d+w);m=(d>-w).astype(np.float32);s.put(m,hexl('170d07')*np.ones((1,1,3),np.float32),.42,0,.5);s.z=np.where(m>0,.55*np.clip((d+w)/.6,0,1),s.z)
    def end(s,pat=.55):
        s.sil=np.maximum(s.sil,-9);return done(s,s.sil,pat)
def sign(L,S,near=3.):
    """whether small openings stand close together, as the parts of one sign on a label: those have to be dark to be read at the size of a slot"""
    g=[]
    for i in S:
        d=cv2.distanceTransform((L!=i).astype(np.uint8),cv2.DIST_L2,5)/RI;g.append(min(d[L==j].min() for j in S if j!=i))
    return float(np.median(g))<near
def many(A,fill):
    """the small round openings of a sign, if there are five or more (seeds, crumbs, perforations)"""
    L,n=label(fill&(A<=.5));R=[]
    for i in range(1,n+1):
        m=L==i;k=m.sum()
        if RI*RI*.3<k<RI*RI*14:
            ys,xs=np.nonzero(m);h,w=np.ptp(ys)+1,np.ptp(xs)+1
            if max(h,w)<2.2*min(h,w) and k>.5*h*w:R.append(i)
    return R if len(R)>4 else []
def flat(cov,tone,seed=1,rim=1.35,w=1.1,colours=None,h=.42,bed=True,label_=False):
    """a flat sign as champleve: every edge a brass wall, enamel wherever there is room for it, dark ground in the openings. cov: coverage in a cell.
    colours: {n: tone} for the n-th piece, counted from the largest. label_: a sign of small parts, as on a label, is filled darkly"""
    c=Cell(seed);A=smooth(.38,.62,cv2.GaussianBlur(cov.astype(np.float32),(0,0),.42*RI));fill=binary_fill_holes(cv2.morphologyEx((A>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((int(2.2*RI),)*2,np.uint8))>0)|(A>.5)
    lab=label_ and len(many(A,fill))>0 and sign(label(fill&(A<=.5))[0],many(A,fill),5.)           # a bunch of grapes, the rays of a sun
    if many(A,fill) and not lab:A=np.where(np.isin(label(fill&(A<=.5))[0],many(A,fill)),1.,A).astype(np.float32)          # five or more specks: closed
    d=c.dist(A);c.ground(c.dist(np.maximum(A,fill)),w)
    if colours:
        L,n=label(A>.5);S=sorted(range(1,n+1),key=lambda i:-(L==i).sum())
        for j,i in enumerate(S):
            if (L==i).sum()>3*RI:c.part(np.where(cv2.dilate((L==i).astype(np.uint8),np.ones((5,5)))>0,d,-9.),colours.get(j,tone),base=.7,rim=rim,h=h,seam=False,seed=seed+j)
    else:c.part(d,tone,base=.7,rim=rim,h=h,seam=False)
    # three or more small openings of a kind are filled with paler enamel, level with the rest: no rows of holes
    L,n=label(fill&(A<=.5));S=[i for i in range(1,n+1) if RI*RI*1.5<(L==i).sum()<RI*RI*48]
    if len(S)>2 and isinstance(tone,tuple):
        dark=lab or label_ and sign(L,S);m=np.isin(L,S).astype(np.float32);pale=(tone[1],tone[2],mix(tone[2],'ffffff',.5));deep=(mix(tone[0],'000000',.72),mix(tone[0],'000000',.6),mix(tone[0],'000000',.35))
        c.part(c.dist(m),deep if dark else pale,base=1.6,rad=3,h=.25,seam=False,vein=0 if dark else .45)
    return c.end()
def solid(cov,tone,heart,seed=1):
    """a mine whose lid is a lattice or a ring of holes in the flat icon: a smooth lid with a stone in its middle"""
    fill=binary_fill_holes(cv2.morphologyEx((cov>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((int(3*RI),)*2,np.uint8))>0).astype(np.float32);c=Cell(seed);d=c.dist(fill);ys,xs=np.nonzero(d>=d.max()-.4);x,y=xs.mean()/RI+c.ox,ys.mean()/RI+c.oy;R_=float(d.max())
    c.ground(d);c.part(d,'steel',base=.8,rad=4.5,h=.5);r=np.hypot(c.X-x,c.Y-y);c.part(R_*.80-r,tone,base=2.4,rim=1.7,rad=12,h=.34);c.part(R_*.32-r,heart,base=5.6,rim=1.6,rad=5,h=.5);return c.end()
def casting(cov,seed=1,plate=None,hang='wood:6a3a1c'):
    """a weapon's silhouette built of parts: what runs along it is ivory plate in a brass wall, what hangs below it or stands off it is walnut,
    thin pieces are brass, and slots and openings stay dark"""
    ys,xs=np.nonzero(cov>.5);q=np.ptp(ys)/np.ptp(xs);grow=1.1 if q<.17 else .55 if q<.36 else 0;rim=.8 if grow else 1.05            # long thin ones a little stouter, or a slot shows only a line
    if grow:cov=cv2.dilate(cov.astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*round(grow*RI)+1,)*2))
    c=Cell(seed);A=smooth(.38,.62,cv2.GaussianBlur(cov.astype(np.float32),(0,0),.24*RI));on=(A>.5).astype(np.uint8);d=c.dist(A);fill=binary_fill_holes(on>0)
    xs=np.nonzero(on.any(0))[0];L=max(int((xs[-1]-xs[0])*.34),3);k=np.ones((1,L),np.uint8);body=cv2.dilate(cv2.erode(cv2.morphologyEx(on,cv2.MORPH_CLOSE,np.ones((int(2.6*RI),)*2,np.uint8)),k),k)&on
    rest=on&(1-body);Q,n=label(rest)
    for i in range(1,n+1):
        m=Q==i;t=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5).max()/RI
        if m.sum()<26*RI*RI or t<2.1:rest[m]=0
    c.ground(c.dist(np.maximum(A,fill)),.9);B=(on&(1-rest)).astype(np.float32);W=rest.astype(np.float32)
    c.part(np.minimum(c.dist(B),d),plate or IVORY,base=1.2,rim=rim,rad=2.2,h=.5,ext=60,vein=.25)
    if rest.any():c.part(np.minimum(c.dist(W),d),hang,base=1.2,rim=rim,rad=3.4,h=.6,seam=False)
    return c.end()
# ---- the kinds of the favorites menu
def rr(x,y,w,h,r):
    def f(g):
        g.new_sub_path()
        for a,b,t in((x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)):g.arc(a,b,r,math.radians(t),math.radians(t+90))
        g.close_path();g.fill()
    return f
def oval(x,y,a,b):
    def f(g):g.save();g.translate(x,y);g.scale(a,b);g.arc(0,0,1,0,7);g.restore();g.fill()
    return f
def poly_(P,r=0):
    def f(g):
        poly(g,P)
        if r:g.set_line_join(1);g.set_line_width(2*r);g.stroke_preserve()
        g.fill()
    return f
def line(P,w,cap=1):
    def f(g):g.set_line_width(w);g.set_line_cap(cap);g.set_line_join(1);g.move_to(*P[0]);[g.line_to(*q) for q in P[1:]];g.stroke()
    return f
def both(*F):return lambda g:[(f(g),g.new_path()) for f in F]
def mirror(f):
    def q(g):f(g);g.new_path();g.save();g.scale(-1,1);f(g);g.restore()
    return q
def at(f,x=0,y=0,a=0,s=1.):
    def q(g):g.save();g.translate(x,y);g.rotate(math.radians(a));g.scale(s,s);f(g);g.restore()
    return q
def Helmet():
    c=Cell(3);shell=both(oval(0,-1.5,25.5,24.5),rr(-19,2,38,21,9));c.ground(c.field(both(shell,mirror(rr(21.5,-7.5,8.5,16,4)),rr(-17,20,34,6.5,2))))
    c.shape(mirror(rr(20,-7.5,9.8,16,4)),'brass',base=.8,rad=3.4,h=.7);c.shape(rr(-17,18.5,34,7.6,2),'brass',base=.8,rad=2.6,h=.6);c.shape(shell,IVORY,base=1.2,rad=17,h=.42,rim=0)
    v=oval(0,-1,20.3,14.3);c.shape(v,AQUA,base=5.2,rim=2.1,rad=12,h=.36,hot=1.05);return c.end()
def Spacesuit():
    c=Cell(4);torso=poly_([(-12,-21),(12,-21),(12,3),(11,8),(-11,8),(-12,3)],2.2);arm=line([(13.5,-18),(18,-6),(19,7)],8.6);leg=line([(6.3,8),(7,24)],10.4);P=(torso,mirror(arm),mirror(leg),oval(0,-23.5,9.6,5.2));c.ground(c.field(both(*P,mirror(rr(1.2,22.5,12,6.8,2.4)))))
    c.shape(mirror(arm),IVORY,base=.9,rad=4.4,h=.7);c.shape(mirror(leg),IVORY,base=1.,rad=5.2,h=.6,seed=5);c.shape(mirror(rr(1.2,22.6,12.2,6.8,2.4)),'leather:6a3a1c',base=1.6,rad=3.4,h=.6);c.shape(torso,IVORY,base=1.9,rad=9,h=.42,seed=6)
    c.shape(mirror(both(at(rr(-5.1,-1.5,10.2,3,.8),18.4,1.6,-6),at(rr(-5.8,-1.5,11.6,3,.8),6.7,14.6,0))),'brass',base=3.6,rad=1.5,h=.7);c.shape(oval(0,-23,9.8,5),'brass',base=3.8,rad=2.4,h=.7);c.shape(oval(0,-23.4,6.4,2.7),'dark',base=2.6,rad=2,h=.1)
    c.shape(rr(-7.2,-14,14.4,10.4,2),AQUA,base=5.4,rim=1.3,rad=4,h=.35);c.shape(rr(-13.6,2.6,27.2,3.6,.8),'leather:5a2c14',base=5,rad=1.6,h=.5);c.shape(rr(-3,1.9,6,5,.9),'brass',base=6,rad=1.4,h=.6);return c.end()
def Pack():
    c=Cell(5);body=rr(-19,-22,38,50,8);c.ground(c.field(both(body,mirror(rr(7,-29.5,6,10,1.5)))));c.shape(mirror(rr(7,-29.5,6,12,1.5)),'brass',base=.8,rad=2.6,h=.7);c.shape(body,'leather:8a4a22',base=1.2,rim=1.9,rad=9,h=.42)
    def flap(g):g.move_to(-16.6,-12);g.curve_to(-16.6,-18.4,-14,-19.8,-10.5,-19.8);g.line_to(10.5,-19.8);g.curve_to(14,-19.8,16.6,-18.4,16.6,-12);g.line_to(16.6,2);g.curve_to(8,-3.4,-8,-3.4,-16.6,2);g.close_path();g.fill()
    c.shape(flap,IVORY,base=4.4,rim=1.2,rad=8,h=.3);c.shape(rr(-3.2,-6,6.4,10,1.4),'brass',base=6.4,rad=2,h=.55)
    c.shape(mirror(oval(8.6,14.6,7,7)),AQUA,base=4.8,rim=1.9,rad=5,h=.42,ext=6);return c.end()
def tee(g):
    g.move_to(-9,-24.6);g.curve_to(-6.4,-16.6,6.4,-16.6,9,-24.6);g.line_to(14.5,-24);g.line_to(29,-15.4);g.line_to(25.4,-1.6);g.line_to(16.6,-3.6);g.line_to(16.6,26);g.line_to(-16.6,26);g.line_to(-16.6,-3.6);g.line_to(-25.4,-1.6);g.line_to(-29,-15.4);g.line_to(-14.5,-24);g.close_path();g.fill()
def Apparel():
    c=Cell(6);d=c.field(tee);c.ground(d);c.part(d,'cloth:2f6f7c',base=1.,rim=0,rad=8,h=.36)
    f=np.zeros_like(c.z)
    for x0,x1,w,a in((-13,-9.5,1.5,1.1),(12.4,8.6,1.8,1.2),(-4,-6.4,1.4,.6),(5.6,3.4,1.3,.5)):q=(c.Y+6)/30.;x=x0+(x1-x0)*np.clip(1-q,0,1);f-=a*np.exp(-((c.X-x)/w)**2)*np.clip(q*1.5,0,1)
    c.z=np.where(d>0,c.z+blur(f,2.),c.z);c.shape(lambda g:(g.set_line_width(3.),g.set_line_cap(0),g.move_to(-10.4,-24.4),g.curve_to(-7.4,-14.6,7.4,-14.6,10.4,-24.4),g.stroke()),'brass',base=3.4,rad=1.5,h=.7)
    c.part(np.minimum(c.field(both(at(rr(-7,-1.2,14,2.6,.4),-21.2,-3.7,13),at(rr(-7,-1.2,14,2.6,.4),21.2,-3.7,-13),rr(-18,22.6,36,2.8,.4))),d+.25),'brass',base=2.6,rad=1.2,h=.7);return c.end()
def Drink():
    c=Cell(7);body=lambda g:(g.move_to(-27,-19),g.line_to(18,-19),g.line_to(18,10),g.curve_to(18,18,13,22,6,22),g.line_to(-15,22),g.curve_to(-22,22,-27,18,-27,10),g.close_path(),g.fill())
    ear=lambda g:(g.set_line_width(5.4),g.move_to(16,-10),g.curve_to(31,-12.4,31,10,16,9),g.stroke());c.ground(c.field(both(body,ear)));c.shape(ear,'brass',base=1.,rad=2.7,h=.8);c.shape(body,IVORY,base=1.4,rad=13,h=.46)
    c.shape(rr(-28,-20.5,47,5,1.6),'brass',base=5.4,rad=2.5,h=.6);k=c.field(body);c.part(np.minimum(k,c.field(rr(-30,4.4,60,7.4,.4))),GARNET,base=6.2,rim=1.1,rad=3,h=.3,ext=26);return c.end()
def Food():
    c=Cell(8);sp=at(both(oval(0,-20.5,7.3,10.4),line([(0,-10),(0,24)],4.),oval(0,25,3.2,5.6)),0,0,-45);fk=at(both(lambda g:(g.move_to(-6.8,-15),g.curve_to(-6.8,-6,-2.4,-7,-1.6,-2),g.line_to(1.6,-2),g.curve_to(2.4,-7,6.8,-6,6.8,-15),g.close_path(),g.fill()),*[line([(x,-30.4),(x,-13)],2.7) for x in(-5.4,-1.8,1.8,5.4)],line([(0,-4),(0,24)],4.),oval(0,25,3.2,5.6)),0,0,45)
    c.ground(c.field(both(sp,fk)));c.shape(fk,'steel',base=.8,rad=2.3,h=.75);c.shape(sp,'brass',base=2.6,rad=3.,h=.6);b=c.field(at(oval(0,-20.8,5.3,8.2),0,0,-45));t=np.clip(b/5.3,0,1);c.z=np.where(b>0,c.z-2.4*np.sqrt(np.clip(1-(1-t)**2,0,1)),c.z);return c.end()
def Meds():
    c=Cell(9);H=lambda s:poly_([(s*math.cos(math.radians(a)),s*math.sin(math.radians(a))) for a in range(0,360,60)],1.6);c.ground(c.field(H(28)));c.shape(H(28),GARNET,base=1.,rim=3.2,rad=14,h=.26,hot=1.05);c.shape(both(rr(-4.6,-15.6,9.2,31.2,1.2),rr(-15.6,-4.6,31.2,9.2,1.2)),IVORY,base=5.,rim=1.2,rad=3.6,h=.5);return c.end()
def Weapon_Generic():
    c=Cell(10);grip=poly_([(-19,-2),(-8,-2),(-13.4,17.6),(-25.4,17.6)],1.6);slide=poly_([(-27,-14.5),(-23,-18.5),(27,-18.5),(27,-6.4),(-25,-6.4),(-27,-9)],1.);frame=poly_([(-22,-7.4),(15,-7.4),(15,-3.6),(3,-2.4),(-20,-1)],1.);guard=lambda g:(g.set_line_width(2.5),g.set_line_join(1),g.move_to(4.6,-3),g.line_to(3.4,5.6),g.curve_to(2.4,8.4,-6,8.4,-9.6,7.2),g.stroke())
    c.ground(c.field(both(grip,slide,frame,guard)));c.shape(guard,'brass',base=.9,rad=1.3,h=.9);c.shape(line([(-3.8,-2.6),(-4.6,1.6),(-2.6,4.4)],2.2),'brass',base=1.,rad=1.1,h=.8);c.shape(grip,'wood:7a3c18',base=1.,rim=1.2,rad=5.6,h=.5);c.shape(frame,'brass',base=1.4,rad=2.4,h=.6);c.shape(slide,'steel',base=2.,rad=4.6,h=.5)
    c.shape(rr(-2,-15.2,12,4,.8),'dark',base=2.6,rad=1.4,h=.1);c.shape(both(*[line([(x,-15.4),(x-1.2,-9)],1.) for x in(-22,-19,-16)]),'dark',base=3.4,rad=.5,h=.1,seam=False);c.shape(rr(18,-20.8,4,2.6,.6),'brass',base=3.,rad=1.2,h=.7);return c.end()
HERO={k:globals()[k] for k in'Helmet Spacesuit Pack Apparel Drink Food Meds Weapon_Generic'.split()}
# ---- small signs
def bang(s=1.,x=0,y=0):return at(both(poly_([(-3.1,-16),(3.1,-16),(2.2,5),(-2.2,5)],1.2),oval(0,13.4,4.2,4.2)),x,y,0,s)
def New(chosen=False):
    """the tile that marks something new"""
    c=Cell(12);o=poly_(octagon(-28,-28,56,56,7),1.);d=c.field(o);c.ground(d);c.part(d,GARNET if not chosen else AQUA,base=.8,rim=4.2,rad=12,h=.24,ext=40);c.shape(bang(1.12),IVORY,base=3.8,rim=1.4,rad=3.4,h=.5);return c.end()
def Available():
    c=Cell(13);d=c.field(poly_(octagon(-28,-28,56,56,7),1.));c.ground(d);c.part(d,AMBER,base=.8,rim=4.4,rad=12,h=.24,ext=40);c.shape(bang(1.2),'dark',base=2.6,rad=3,h=.25);return c.end()
def Error():
    c=Cell(14);d=30-np.hypot(c.X,c.Y);c.ground(d);c.part(d,GARNET,base=.8,rim=3.6,rad=15,h=.26);c.shape(bang(1.1),IVORY,base=4.,rim=1.3,rad=3.4,h=.5);return c.end()
def Required():
    c=Cell(15);d=c.field(poly_([(0,-25),(27.5,23),(-27.5,23)],3.4));c.ground(d,2.);c.part(d,AMBER,base=.8,rim=4.2,rad=12,h=.3,hot=1.1);c.shape(bang(.98,0,7),'dark',base=2.6,rad=3,h=.25);return c.end()
def Blocked():
    c=Cell(16);r=np.hypot(c.X,c.Y);d=np.maximum(np.minimum(29-r,r-17.5),np.minimum(c.field(line([(-15,15),(15,-15)],10.5)),24-r));c.ground(29-r,2.);c.part(d,('6a0608','e23028','ffa08a'),base=.9,rim=2.2,rad=6,h=.5,seam=False,hot=1.15);return c.end()
def Completed():
    c=Cell(17);d=26-np.hypot(c.X+3,c.Y-2);t=line([(-13,0),(-3.4,11),(27,-22)],8.6);c.ground(np.maximum(d,c.field(t)),2.);c.part(d,MOSS,base=.8,rim=3.6,rad=13,h=.3,hot=1.1);c.shape(t,IVORY,base=3.6,rim=1.8,rad=4,h=.5);return c.end()
def Tracked():
    c=Cell(18);x,y=-6,-7;h=line([(10,10),(24,25)],10.5);r=np.hypot(c.X-x,c.Y-y);c.ground(np.maximum(24-r,c.field(h)),2.);c.shape(h,'wood:7a3c18',base=.8,rim=1.6,rad=5,h=.6);c.shape(line([(9,9),(13.5,14)],11),'brass',base=1.6,rad=4,h=.6);c.part(23.5-r,AQUA,base=1.4,rim=6.4,rad=15,h=.24,hot=1.1);return c.end()
def Recon():
    c=Cell(19);d=c.field(poly_([(0,-30),(28,0),(0,30),(-28,0)]));c.ground(d,2.4);c.part(d,AMBER,base=.8,rim=5.,rad=16,h=.42,hot=1.2);return c.end()
def Enemy():
    c=Cell(20);d=c.field(poly_(octagon(-28,-28,56,56,6)));c.ground(d,3);c.part(d,FIRE,base=.8,rim=6.,rad=18,h=.42,hot=1.3);return c.end()
def Pointer():
    c=Cell(21);d=c.field(poly_([(0,-25),(27,23),(-27,23)],2.));c.ground(d,2.4);c.part(d,AMBER,base=.8,rim=5,rad=12,h=.45,hot=1.25);return c.end()
def Physical():
    c=Cell(22);P=[(-28,24),(-20,16),(-28,12),(-17,8),(-27,-15),(-9.5,-1.5),(0,-29),(9.5,-1.5),(18,-11),(16.5,6),(29,5),(19.5,15),(27,24)];d=c.field(poly_(P,.8));c.ground(d,1.6);c.part(d,GARNET,base=.8,rim=2.6,rad=10,h=.42,hot=1.1)
    c.shape(poly_([(-11,24),(-9.5,17),(-15,11),(-5,12),(0,2),(5,12),(15,11),(9.5,17),(11,24)],.6),AMBER,base=4.,rim=1.6,rad=5,h=.5,hot=1.2);return c.end()
def Energy():
    c=Cell(23);d=c.field(poly_([(6,-30),(-17,5),(-3,5),(-8,30),(17,-7),(3,-7)],1.4));c.ground(d,1.8);c.part(d,('8a4a00','f6b52c','fff0b0'),base=.8,rim=2.8,rad=9,h=.5,hot=1.15);return c.end()
def EM():
    """a coil round a rod of glass"""
    c=Cell(24);rod=line([(-27,0),(27,0)],10);turn=lambda x:line([(x-4,-18),(x+4,18)],6.4);T=[turn(x) for x in(-16,-5.3,5.3,16)];c.ground(c.field(both(rod,*T)),1.6);c.shape(rod,AQUA,base=.9,rim=2.,rad=5,h=.6,hot=1.2)
    c.shape(both(rr(-30,-7.5,5.5,15,1.6),rr(24.5,-7.5,5.5,15,1.6)),'brass',base=1.6,rad=2.6,h=.7)
    for f in T:c.shape(f,'brass',base=3.2,rad=3.2,h=.85)
    return c.end()
def Vehicle():
    """the rover, for a marker of 25 x 13 units"""
    c=Cell(25);body=poly_([(-29,3),(-26,-3),(-15,-5),(-7,-14.5),(25,-14.5),(28.5,-9),(28.5,3),(24,6),(-26,6)],1.4);wh=mirror(oval(18.5,6.5,8.6,8.6));c.ground(c.field(both(body,mirror(oval(18.5,6.5,9.4,9.4)))),2.)
    c.shape(body,IVORY,base=.9,rim=1.5,rad=7,h=.45);c.shape(poly_([(-10.5,-4.5),(-4.4,-11.2),(5,-11.2),(5,-4.5)],.4),AQUA,base=3.6,rim=1.2,rad=3,h=.4);c.shape(line([(10,-11.2),(10,3)],1.6),'brass',base=3.6,rad=.8,h=.7,seam=False)
    c.shape(wh,'leather:3a2a20',base=2.6,rad=4,h=.7);c.shape(mirror(oval(18.5,6.5,4.4,4.4)),'brass',base=4.6,rad=3,h=.6);return c.end()
def Outpost():
    """a habitat dome on its footing"""
    c=Cell(26);dome=lambda g:(g.arc(0,12,25,math.pi,0),g.close_path(),g.fill());foot=rr(-30,11,60,8,2.4);c.ground(c.field(both(dome,foot)));d=c.field(dome);c.part(d,AQUA,base=1.,rim=2.4,rad=20,h=.42,hot=1.05)
    ribs=lambda g:[(g.save(),g.translate(0,12),g.scale(f,1),g.arc(0,0,24,math.pi,0),g.restore(),g.set_line_width(2.1),g.stroke()) for f in(.44,)]+[(g.move_to(-22.4,1),g.line_to(22.4,1),g.stroke())];e=c.field(ribs);z=c.z.copy();b=np.where(d>1.6,e,-9.)
    c.part(b,'brass',base=0,rad=1.05,h=.9,seam=False);c.z=np.where(b>0,z+np.sqrt(np.clip(1-(1-np.clip(b/1.05,0,1))**2,0,1))*1.,c.z);c.shape(foot,IVORY,base=3.,rim=1.4,rad=4,h=.5);c.shape(rr(-6,.4,12,14,1.6),'steel',base=9.6,rim=1.5,rad=4,h=.4);return c.end()
def Ring():
    """the hoop round a research category"""
    c=Cell(5);r=np.hypot(c.X,c.Y);d=np.minimum(35.2-r,r-32.2);c.ground(d,.7);c.part(d,'brass',base=1.,rad=1.5,h=.8,seam=False);return c.end()
SIGNS=dict(Ring=Ring,Physical=Physical,Energy=Energy,EM=EM,Vehicle=Vehicle,OutpostDevelopmentIcon=Outpost,EquipmentIcon=lambda:Helmet(),New=New,NewChosen=lambda:New(True),Available=Available,Error=Error,Required=Required,Blocked=Blocked,Completed=Completed,Tracked=Tracked,Recon=Recon,Enemy=Enemy,Pointer=Pointer)
def olive():
    q=grenade(('2e3514','87964a','e0e6a8'),(0,0),4);c=Cell(4);H,W=q.z.shape[:2];f=63*RI/H;h,w=round(H*f),round(W*f);n=c.z.shape[0];y,x=(n-h)//2,(n-w)//2;c.alpha[:]=0        # the HUD's grenade, larger
    for k in('z','col','rough','metal','coat','alpha'):getattr(c,k)[y:y+h,x:x+w]=cv2.resize(np.asarray(getattr(q,k),np.float32),(w,h),interpolation=cv2.INTER_AREA)*(f*q.R/RI if k=='z' else 1)
    c.z=np.where(c.alpha>0,c.z,-.6).astype(np.float32);return c
# ---- the item card: effects of legendary items, and mods
SAPPHIRE=('062a4a','2f9fe0','d4f4ff');AMETHYST=('2a0c56','8f52e6','ead8ff');TOPAZ=('6a3400','f4aa22','fff2b4');RUBY=('4e0410','e02a3c','ffc0b4')
def jewel(c,x,y,r,tone,seed=1,waist=.44,rim=.11):
    """a four-pointed star cut from one stone, in a brass setting: eight facets that meet in a table"""
    P=[((r if i%2==0 else r*waist)*math.cos(math.radians(45*i-90)),(r if i%2==0 else r*waist)*math.sin(math.radians(45*i-90))) for i in range(8)]
    d=c.field(poly_([(x+a,y+b) for a,b in P],.4));w=r*rim;c.part(d,tone,base=.9,rim=w,rad=r*.4,h=.3,hot=1.1,seed=seed,seam=False,ext=r,vein=.12)
    X,Y=c.X-x,c.Y-y;z=np.full_like(c.z,9.);k=np.zeros_like(c.z)
    for i in range(8):
        a,b=P[i],P[(i+1)%8];D=a[0]*b[1]-a[1]*b[0];u=(X*b[1]-Y*b[0])/D;v=(a[0]*Y-a[1]*X)/D;m=(u>=0)&(v>=0);nx,ny=(b[1]-a[1])/D,(a[0]-b[0])/D;q=math.hypot(nx,ny);z=np.where(m,1-u-v,z);k=np.where(m,-(nx*.5+ny*.86)/q,k)
    t=np.clip(z,0,.62);on=(d>w)[...,None];top=(z>=.62);f=np.where(top,1.18,1+.62*blur(k,.12*RI));c.col=np.where(on,np.clip(c.col*f[...,None]+np.clip(k-.35,0,1)[...,None]*np.float32([.24,.22,.18]),0,1),c.col).astype(np.float32)
    c.z=np.where(on[...,0],1.2+r*.34*t,c.z).astype(np.float32)
def stars(*S):
    """S: x, y, radius, tone; in units of the item card times 3"""
    def f():
        c=Cell(21);g=lambda q:[(poly(q,[(x+(r if i%2==0 else r*.44)*math.cos(math.radians(45*i-90)),y+(r if i%2==0 else r*.44)*math.sin(math.radians(45*i-90))) for i in range(8)]),q.fill()) for x,y,r,t in S]
        c.ground(c.field(g),1.7)
        for i,(x,y,r,t) in enumerate(S):jewel(c,x,y,r,t,21+i)
        return c.end()
    return f
def Cog():
    """a mod: a small wheel of a mechanism"""
    c=Cell(27);r=np.hypot(c.X,c.Y);a=np.arctan2(c.Y,c.X);T=np.abs(((a/(2*np.pi)*8)%1)-.5)*2*np.pi/8*r;d=np.minimum(27.5-r,np.maximum(21.5-r,6.4-.16*np.maximum(r-21,0)-T));d=c.dist(smooth(-.25,.25,blur(d,.5*RI)))
    c.ground(d,1.8);c.part(d,'brass',base=.9,rad=4.6,h=.75);c.part(16.8-r,('1a1410','4a3626','a88a62'),base=2.4,rim=1.6,rad=9,h=.2,seam=False,vein=.1);c.part(9.2-r,AQUA,base=3.6,rim=2.2,rad=7,h=.5,hot=1.25);return c.end()
CARD=dict(Star1=stars((0,0,30,SAPPHIRE)),Star2=stars((-18.6,0,17.2,AMETHYST),(18.6,0,17.2,AMETHYST)),Star3=stars((0,-15.4,17,TOPAZ),(-18.4,11.6,17,TOPAZ),(18.4,11.6,17,TOPAZ)),Star4=stars((0,-19.4,16.6,SAPPHIRE),(-19.4,0,16.6,AMETHYST),(19.4,0,16.6,RUBY),(0,19.4,16.6,TOPAZ)),Cog=Cog)
# ---- powers
# ---- the categories of the inventory; the others are those of the favorites menu (HERO) and Cog
def Grenade():
    c=Cell(31);x,y=-3,8.5;body=oval(x,y,18.6,21);neck=rr(x-6.4,-20.5,12.8,10,1.6);lever=lambda g:(g.set_line_width(5.6),g.set_line_join(1),g.set_line_cap(1),g.move_to(x-3,-21.6),g.line_to(x+11,-21.6),g.curve_to(x+19,-20,x+23.4,-8,x+24.4,8),g.stroke())
    ring=lambda g:(g.set_line_width(3.2),g.arc(x-14.6,-20.6,6.8,0,7),g.stroke());c.ground(c.field(both(body,neck,lever,ring)),1.6);c.shape(ring,'brass',base=.8,rad=1.6,h=.9);c.shape(neck,'brass',base=1.2,rad=4,h=.6)
    d=c.field(body);c.part(d,('2e3514','87964a','e0e6a8'),base=1.,rad=17,h=.46,hot=1.05);g=c.field(both(lambda g:(g.set_line_width(2.),g.move_to(x-30,y-7),g.curve_to(x-8,y-3.4,x+8,y-3.4,x+30,y-7),g.stroke()),lambda g:(g.set_line_width(2.),g.move_to(x-30,y+6),g.curve_to(x-8,y+10,x+8,y+10,x+30,y+6),g.stroke()),mirrored(lambda g:(g.set_line_width(2.),g.move_to(3.4,y-21),g.curve_to(8.6,y-8,8.6,y+8,3.4,y+21),g.stroke()),x)))
    m=smooth(-.6,.7,np.minimum(g,d-1.2));c.z-=1.5*m;c.col=(c.col*(1-.72*m[...,None])).astype(np.float32);c.shape(lever,'steel',base=6.4,rad=2.8,h=.7);return c.end()
def mirrored(f,x):
    """f, and f turned over about the upright line at x; f is drawn as if x were 0"""
    return lambda g:(g.save(),g.translate(x,0),mirror(f)(g),g.restore())
def Ammo():
    """three cartridges, the middle one in front"""
    c=Cell(32);case=lambda x,y:rr(x-7.4,y-7,14.8,33,1.2);foot=lambda x,y:rr(x-8.4,y+24,16.8,5.4,1.4);tip=lambda x,y:(lambda g:(g.move_to(x-6.4,y-5),g.curve_to(x-6.2,y-17,x-3,y-25,x,y-28),g.curve_to(x+3,y-25,x+6.2,y-17,x+6.4,y-5),g.close_path(),g.fill()))
    P=((-18.6,3.6),(18.6,3.6),(0,0));c.ground(c.field(both(*[both(case(*p),foot(*p),tip(*p)) for p in P])),1.6)
    for i,p in enumerate(P):
        b=.9+(i==2)*1.6;c.shape(tip(*p),('4a1808','c8622e','ffc79a'),base=b,rad=6,h=.7,seed=33+i,vein=.15,hot=1.15);c.shape(case(*p),'brass',base=b+.5,rad=7,h=.7);c.shape(rr(p[0]-7.4,p[1]-7,14.8,3.6,.6),'steel',base=b+4.4,rad=1.6,h=.6);c.shape(foot(*p),'brass',base=b+3.,rad=2.4,h=.8)
    return c.end()
def Notes():
    """a sheet with a turned corner, three lines and a seal"""
    c=Cell(33);sheet=poly_([(-20.5,-29),(9,-29),(20.5,-17.5),(20.5,29),(-20.5,29)],1.);d=c.field(sheet);c.ground(d,1.6);c.part(d,('b08a54','ecd3a2','fff2d6'),base=1.,rim=1.5,rad=5,h=.22,vein=.3,hot=1.05)
    c.shape(both(*[rr(-13.6,y,w,3.6,.9) for y,w in((-15.4,19.5),(-5,27.2),(5.4,27.2))]),'dark',base=1.9,rad=1.4,h=.12,seam=False);c.shape(poly_([(8.6,-28.4),(8.6,-17),(20,-17)],.8),'brass',base=2.6,rad=3.4,h=.5)
    x,y=9.4,20.4;r=np.hypot(c.X-x,c.Y-y)*(1+.045*np.sin(5*np.arctan2(c.Y-y,c.X-x)+.6));c.part(8.4-r,GARNET,base=2.8,rad=5,h=.45,hot=1.15,ext=9);c.part(4.6-r,GARNET,base=3.6,rad=3,h=.4,seam=False,hot=1.35,ext=6);return c.end()
def Resources():
    """three blocks of ore, stacked"""
    c=Cell(34);S=15.6;C=((-14.4,12.4,('0a3a44','2f9aa8','c4f4f4')),(14.4,12.4,('16330f','6aa844','dcf4ae')),(0,-12.2,('6a3400','ec9a26','ffe6a4')));hexa=lambda x,y:poly_([(x+S*.98*math.sin(math.radians(60*i)),y-S*.98*math.cos(math.radians(60*i))) for i in range(6)],.5);c.ground(c.field(both(*[hexa(x,y) for x,y,_ in C])),1.8)
    for i,(x,y,t) in enumerate(C):
        d=c.field(hexa(x,y));c.part(d,t,base=.9+.6*i,rim=1.7,rad=5,h=.3,seed=40+i,ext=20,vein=.35);X,Y=c.X-x,c.Y-y;top=Y<-np.abs(X)*.577;f=np.where(top,1.32,np.where(X<0,.98,.62)).astype(np.float32);m=d>1.7;c.col=np.where(m[...,None],np.clip(c.col*blur(f,.12*RI)[...,None],0,1),c.col).astype(np.float32)
        c.part(np.minimum(c.field(both(line([(x,y),(x,y+S)],1.8,0),line([(x,y),(x-S*.85,y-S*.49)],1.8,0),line([(x,y),(x+S*.85,y-S*.49)],1.8,0))),d-.6),'brass',base=3.+.6*i,rad=.9,h=.9,seam=False)
    return c.end()
def All():
    """four drawers of a case"""
    c=Cell(35);T=((-14.6,-14.6,GARNET),(14.6,-14.6,('6a3400','f0a22a','fff0b4')),(-14.6,14.6,AQUA),(14.6,14.6,MOSS));q=lambda x,y:rr(x-12.6,y-12.6,25.2,25.2,3.4);c.ground(c.field(both(*[q(x,y) for x,y,_ in T])),2.2)
    for i,(x,y,t) in enumerate(T):c.shape(q(x,y),t,base=.9,rim=2.6,rad=8,h=.34,seed=50+i,ext=22,hot=1.08)
    return c.end()
def spark(x,y,R,w=.2):return poly_([(x+(R if i%2==0 else R*w)*math.sin(math.radians(45*i)),y-(R if i%2==0 else R*w)*math.cos(math.radians(45*i))) for i in range(8)],.3)
def Crate():
    """an open crate with two stars rising from it: something new, and what can be bought back"""
    c=Cell(36);box=poly_([(-21,1),(21,1),(18.6,29),(-18.6,29)],1.2);L=poly_([(-20.6,1.6),(-30.6,-9.4),(-10,-13.4),(-3.4,-3)],1.);R=mirror(L);S=((-5.4,-21.4,12.6),(11.8,-23.4,8.2))
    back=poly_([(-20,2),(-3,-5.4),(3,-5.4),(20,2)],.6);c.ground(c.field(both(box,L,R,back,*[spark(*q) for q in S])),1.7)
    W=('3a1d0a','a8662e','ecb878');c.shape(back,('1c0e05','4a2810','7a4a22'),base=.7,rad=3,h=.2,seam=False)
    for f,k in((L,7),(R,8)):c.shape(f,W,base=1.8,rim=1.5,rad=4,h=.3,seed=k,vein=.4)
    c.shape(box,W,base=2.2,rim=1.9,rad=8,h=.28,seed=9,vein=.45);c.shape(rr(-20.8,13.4,41.6,2.,.5),('1c0e05','4a2810','6a3c18'),base=3.2,rad=1.,h=.1,seam=False)
    c.shape(rr(-5.4,3.4,10.8,11.,1.6),'brass',base=4.,rad=3,h=.5);c.shape(oval(0,8.8,2.5,2.5),AQUA,base=5.2,rad=2.4,h=.6,seam=False,hot=1.25)
    for q in S:c.shape(spark(*q),('8a5a10','f6c84a','fff6cc'),base=3.4,rad=4,h=.7,hot=1.2)
    return c.end()
SORTS=dict(Crate=Crate,Throwables=Grenade,Ammo=Ammo,Notes=Notes,Resources=Resources,All=All)
# ---- what Horizon UI shows besides: signs of the body, things one can look at, places, parts of a ship. Seen at 12 to 40 units, so there is little detail and the outlines are bold
ROSE=('6a1c20','d8686a','ffd0c0');GOLD=('8a5a10','f6c84a','fff6cc');LAPIS=('0c1e5a','3a66d8','cfdcff');EBONY=('0c0806','2a1a12','5a4030')
def path(*C,w=0):
    """a closed curve: ('m'|'l', x, y) or ('c', six numbers)"""
    def f(g):
        for q in C:{'m':g.move_to,'l':g.line_to,'c':g.curve_to}[q[0]](*q[1:])
        g.close_path()
        if w:g.set_line_join(1);g.set_line_width(2*w);g.stroke_preserve()
        g.fill()
    return f
def hoop(x,y,r,w,a=0,b=360):
    def f(g):g.new_sub_path();g.set_line_width(w);g.set_line_cap(1);g.arc(x,y,r,math.radians(a),math.radians(b));g.stroke()
    return f
def put(*L,w=1.7,seed=60):
    """a design as a list of (outline, material, options)"""
    def f():
        c=Cell(seed);D=[c.field(q[0]) for q in L];c.ground(np.maximum.reduce(D),w)
        for d,q in zip(D,L):c.part(d,q[1],**{**dict(base=1.),**q[2]})
        return c.end()
    return f
HEART=path(('m',0,27),('c',-9,19,-28,7,-28,-9),('c',-28,-19,-21,-25,-14,-25),('c',-7,-25,-2.4,-21,0,-15.6),('c',2.4,-21,7,-25,14,-25),('c',21,-25,28,-19,28,-9),('c',28,7,9,19,0,27))
DROP=lambda s=1.,x=0,y=0:at(path(('m',0,-29),('c',4,-18,19,-5,19,10),('c',19,21,10.6,29,0,29),('c',-10.6,29,-19,21,-19,10),('c',-19,-5,-4,-18,0,-29)),x,y,0,s)
Heart=put((HEART,GARNET,dict(rim=3.2,rad=13,h=.42,hot=1.15)),seed=61)
Tank=put((rr(-3.4,-28,6.8,12,1.4),'brass',dict(rad=2.6,h=.8)),(line([(-9.4,-27),(9.4,-27)],5.4),'brass',dict(base=2.,rad=2.7,h=.8)),(rr(-13.6,-19,27.2,48.4,11),IVORY,dict(base=1.4,rim=2.2,rad=12,h=.55)),(rr(-13.6,-4,27.2,15.4,.6),AQUA,dict(base=3.4,rim=2.,rad=11,h=.5,hot=1.25)),seed=62)
def jets(lit):
    nozzle=mirror(poly_([(8.4,10),(18.6,10),(21,20),(6,20)],.8));L=[(rr(-7,-15,14,22,2),'brass',dict(rad=4,h=.5)),(nozzle,'brass',dict(rad=3.6,h=.7)),(mirror(rr(5,-28,17,39.4,8)),IVORY,dict(base=1.6,rim=2.,rad=8,h=.6)),(mirror(rr(5,-12,17,7.4,.6)),AQUA,dict(base=3.6,rim=1.7,rad=5,h=.5,hot=1.25)),(oval(0,-4,3.4,3.4),AQUA,dict(base=3,rad=3,h=.5,hot=1.3,seam=False))]
    if lit:L=[(mirror(path(('m',7,20),('l',20,20),('c',20,25,16,29,13.5,34),('c',11,29,7,25,7,20))),('a83a00','ffae2c','fff6c8'),dict(base=.8,rad=5,h=.5,hot=1.4))]+L
    return put(*L,seed=63)
def Person():
    c=Cell(64);sh=path(('m',-27,29),('c',-27,12,-19,4.4,-7,3.4),('l',7,3.4),('c',19,4.4,27,12,27,29));head=oval(0,-13.4,12.4,14.6);c.ground(c.field(both(sh,head)),1.7)
    c.shape(sh,AQUA,base=.9,rim=2.2,rad=12,h=.45);c.shape(path(('m',-9.4,2.6),('l',9.4,2.6),('l',0,16.4)),'brass',base=3.,rad=3,h=.5);c.shape(head,IVORY,base=3.6,rim=2.,rad=11,h=.5,hot=1.04);return c.end()
def Planet():
    c=Cell(65);r=np.hypot(c.X,c.Y);a=math.radians(-22);u,v=c.X*math.cos(a)+c.Y*math.sin(a),-c.X*math.sin(a)+c.Y*math.cos(a);e=np.hypot(u/32.5,v/9.6);d=(3.-np.abs(e-1)*np.hypot(u,v)/np.maximum(e,.01)).astype(np.float32);e=np.minimum(d,np.where((v<0)&(r<20.4),-9.,9.)).astype(np.float32)
    c.ground(np.maximum(20.4-r,d*.6),1.5);c.part(d,'brass',base=.8,rad=2.,h=.8);c.part(20.4-r,AQUA,base=1.6,rim=2.2,rad=17,h=.5,hot=1.15,ext=30);c.part(e,'brass',base=7.,rad=2.,h=.8);return c.end()
def Sun():
    c=Cell(66);ray=lambda g:[(poly(g,[(34*math.sin(t),-34*math.cos(t)),(18*math.sin(t+.25),-18*math.cos(t+.25)),(18*math.sin(t-.25),-18*math.cos(t-.25))]),g.fill()) for t in [math.radians(45*i) for i in range(8)]];r=np.hypot(c.X,c.Y)
    c.ground(np.maximum(c.field(ray),18-r),1.5);c.shape(ray,GOLD,rad=3,h=.7,hot=1.15);c.part(18-r,TOPAZ,base=1.6,rim=2.6,rad=14,h=.5,hot=1.25);return c.end()
Moon=put((path(('m',9,-28),('c',-10,-27,-24,-14,-24,1),('c',-24,17,-11,29,4,29),('c',14,29,22,24,26,16),('c',12,21,-3,13,-5,-2),('c',-6,-13,0,-22,9,-28)),IVORY,dict(rim=2.6,rad=10,h=.5)),seed=67)
def Clock():
    c=Cell(68);r=np.hypot(c.X,c.Y);c.ground(30-r,1.5);c.part(30-r,IVORY,rim=4.6,rad=22,h=.14);T=both(*[line([(19*math.sin(t),-19*math.cos(t)),(22*math.sin(t),-22*math.cos(t))],3.,0) for t in [math.pi/2*i for i in range(4)]]);c.shape(T,'brass',base=3.6,rad=1.4,h=.6,seam=False)
    c.shape(both(line([(0,0),(0,-16)],4.6),line([(0,0),(11,7)],4.6)),EBONY,base=4.,rad=2.2,h=.4,seam=False);c.shape(oval(0,0,4,4),'brass',base=5.4,rad=3,h=.6);return c.end()
SHACKLE=lambda x,y,s:at(both(hoop(0,-8,10.4,6.6,180,360),line([(-10.4,-8),(-10.4,2)],6.6,0),line([(10.4,-8),(10.4,2)],6.6,0)),x,y,0,s)
def padlock(x,y,s,b=1.):return [(SHACKLE(x,y,s),'steel',dict(base=b,rad=3.3*s,h=.8)),(at(rr(-18,0,36,27,5),x,y,0,s),GOLD,dict(base=b+1.,rim=2.4*s,rad=9*s,h=.45)),(at(both(oval(0,10.4,4.4,4.4),poly_([(-2,11),(2,11),(3.4,20.6),(-3.4,20.6)],.4)),x,y,0,s),'dark',dict(base=b+3,rad=2,h=.1,seam=False))]
def door(lock):
    L=[(rr(-23,-30,46,60,4),'brass',dict(rad=3.4,h=.6)),(rr(-18.4,-25.4,17.6,55,1.4),IVORY,dict(base=1.,rim=1.3,rad=7,h=.34)),(rr(.8,-25.4,17.6,55,1.4),IVORY,dict(base=1.,rim=1.3,rad=7,h=.34,seed=7)),(mirror(rr(4.2,-19,10.8,16,1.6)),AQUA,dict(base=3.6,rim=1.5,rad=4,h=.4,hot=1.2))]
    return put(*(L+(padlock(11,9,.86,5.) if lock else [(mirror(rr(2.4,6,3.4,9,1)),'brass',dict(base=3.6,rad=1.6,h=.7))])),seed=69)
Lock=put(*padlock(0,-1,1.1),seed=70)
Terminal=put((rr(-9,16,18,10,1),'brass',dict(rad=3,h=.5)),(rr(-18,24,36,6.4,2.4),'brass',dict(base=1.4,rad=3,h=.6)),(rr(-30,-27,60,46,5),IVORY,dict(base=1.6,rim=2.2,rad=7,h=.3)),(rr(-24,-21.4,48,31,3),('06262c','1c7f8c','a6f0ee'),dict(base=3.2,rim=2.,rad=12,h=.26,hot=1.15)),(both(rr(-17.6,-14.6,20,3.8,1),rr(-17.6,-7.4,31,3.8,1),rr(-17.6,-.2,13,3.8,1)),('5aa6a0','bff4ea','ffffff'),dict(base=5.4,rad=1.6,h=.3,seam=False)),(oval(20,14.2,2.6,2.6),GARNET,dict(base=4.,rad=2,h=.6,hot=1.4)),seed=71)
Turret=put((both(line([(-8,10),(-22,28)],6.6),line([(8,10),(22,28)],6.6),line([(0,8),(0,29)],6.6)),'brass',dict(rad=3.2,h=.7)),(both(line([(4,-12.6),(31,-12.6)],5.2,0),line([(4,-3),(31,-3)],5.2,0)),'steel',dict(base=1.4,rad=2.6,h=.9)),(rr(-25,-23,35,31,8),IVORY,dict(base=1.8,rim=2.3,rad=12,h=.5)),(oval(-7.4,-7.6,8.6,8.6),GARNET,dict(base=5.2,rim=2.2,rad=6,h=.5,hot=1.25)),seed=72)
Bone=put((at(both(rr(-16,-5.2,32,10.4,4),mirror(oval(19.4,-7.6,9.4,9)),mirror(oval(19.4,7.6,9.4,9))),0,0,-45,1.),IVORY,dict(rim=2.,rad=8,h=.6)),seed=74)
Lungs=put((mirror(path(('m',5,-5),('c',10,-15,16,-17,20,-9),('c',26,2,29,14,28,23),('c',27,29,20,28,13,24),('c',7,21,5,18,5,10))),ROSE,dict(rim=2.2,rad=9,h=.5,hot=1.08)),(both(line([(0,-29),(0,-12)],7.4),line([(0,-12),(-9,-2)],5.6),line([(0,-12),(9,-2)],5.6)),IVORY,dict(base=2.4,rim=1.1,rad=3.4,h=.7)),seed=75)
def Brain():
    c=Cell(76);L=both(oval(-10.4,-13,12.4,11.4),oval(-18,1.4,11.6,12.6),oval(-9.6,14.6,12,11.4),rr(-14,-18,13.4,38,6));R=lambda g:(g.save(),g.scale(-1,1),L(g),g.restore());c.ground(c.field(both(L,R)),1.7)
    for f,k in((L,3),(R,9)):c.shape(f,ROSE,base=1.,rim=2.,rad=10,h=.45,seed=k,hot=1.08)
    c.shape(mirror(both(hoop(12,-9,6.6,2.6,70,250),hoop(13,5,7.,2.6,120,300),hoop(8.6,18,5.4,2.4,200,350))),('4a1014','8a3236','b0585a'),base=4.6,rad=1.2,h=.2,seam=False);return c.end()
Stomach=put((path(('m',-3,-30),('l',6,-30),('c',5,-21,8,-17,14,-16),('c',26,-14,31,-2,27,11),('c',22,26,2,32,-11,24),('c',-17,20,-20,20,-22,27),('l',-30,25),('c',-29,12,-20,7,-11,10),('c',-2,13,6,10,5,1),('c',4,-8,-5,-12,-3,-30)),ROSE,dict(rim=2.4,rad=10,h=.5,hot=1.08)),seed=77)
def Germ():
    c=Cell(78);S=both(*[both(line([(0,0),(25*math.cos(t),25*math.sin(t))],4.4),oval(27*math.cos(t),27*math.sin(t),4.8,4.8)) for t in [math.radians(45*i+22.5) for i in range(8)]]);r=np.hypot(c.X,c.Y);c.ground(np.maximum(c.field(S),18.6-r),1.6);c.shape(S,MOSS,base=.8,rad=3.,h=.7,hot=1.1)
    c.part(18.6-r,MOSS,base=1.8,rim=2.2,rad=15,h=.5,hot=1.12,seed=5);c.shape(both(oval(-5,-6,4.4,4.4),oval(7,-1,3.4,3.4),oval(-1.6,7.4,3.8,3.8)),('0a1808','24401a','4a7030'),base=6.2,rad=2,h=.2,seam=False);return c.end()
Water=put((DROP(),AQUA,dict(rim=2.6,rad=13,h=.5,hot=1.2)),seed=79);Blood=put((DROP(),GARNET,dict(rim=2.6,rad=13,h=.5,hot=1.2)),seed=80)
def Thirst():
    """the same drop, nearly empty"""
    c=Cell(81);d=c.field(DROP());c.ground(d);c.part(d,EBONY,base=.8,rim=3.,rad=8,h=.06,hot=.9,vein=0);lo=np.minimum(d-3.,(c.Y-17.)).astype(np.float32);c.part(lo,AQUA,base=1.4,rad=5,h=.4,hot=1.3,seam=False);c.shape(line([(-13.6,14),(13.6,-3)],5.6),AMBER,base=3.,rim=1.3,rad=3,h=.6,hot=1.15);return c.end()
Pill=put((at(rr(-28,-12.4,56,24.8,12.4),0,0,-45,1.),IVORY,dict(rim=2.2,rad=10,h=.6)),(at(lambda g:(g.rectangle(0,-30,60,60),g.clip(),g.new_path(),rr(-28,-12.4,56,24.8,12.4)(g),g.reset_clip()),0,0,-45,1.),GARNET,dict(rim=2.2,rad=10,h=.6,hot=1.15)),seed=82)
Plus=put((both(rr(-9.4,-28,18.8,56,4),rr(-28,-9.4,56,18.8,4)),MOSS,dict(rim=2.8,rad=8,h=.5,hot=1.12)),seed=83)
def Hunger():
    """the plate that has nothing on it"""
    c=Cell(84);r=np.hypot(c.X,c.Y);c.ground(30-r,1.5);c.part(30-r,IVORY,base=.9,rim=2.,rad=7,h=.5);c.part(19.6-r,('7a5a34','c8a674','f0dcb4'),base=2.,rim=1.6,rad=14,h=.1,seam=False);c.shape(line([(-22,22),(22,-22)],8.4),GARNET,base=4.,rim=1.7,rad=4,h=.5,hot=1.2);return c.end()
Paw=put((path(('m',0,0),('c',9,0,19,11,19,20),('c',19,28,11,29,0,26),('c',-11,29,-19,28,-19,20),('c',-19,11,-9,0,0,0)),AMBER,dict(rim=2.2,rad=9,h=.5,hot=1.1)),(both(at(oval(0,0,6.6,9.4),-22,-3,-24),at(oval(0,0,7,10.4),-8.6,-18,-8),at(oval(0,0,7,10.4),8.6,-18,8),at(oval(0,0,6.6,9.4),22,-3,24)),AMBER,dict(rim=1.9,rad=6,h=.5,hot=1.1,seed=4)),seed=85)
def Leaf():
    c=Cell(86);leaf=path(('m',26,-28),('c',3,-30,-23,-18,-24,4),('c',-24.4,13,-21,18,-17,21),('c',-2,27,22,20,26,-28));stem=line([(15,-16),(-10,10),(-27,28)],4.2);c.ground(c.field(both(leaf,stem)),1.7);c.shape(leaf,MOSS,rim=2.2,rad=12,h=.42,hot=1.12);c.shape(both(stem,line([(-1,0),(-3,-13)],2.8),line([(-1,0),(13,1)],2.8)),'brass',base=4.4,rad=2,h=.7);return c.end()
def Ore():
    """a crystal: one stone with five faces"""
    c=Cell(87);P=[(-25,24),(-20,-6),(-4,-29),(13,-20),(26,8),(22,24)];d=c.field(poly_(P,1.));c.ground(d);c.part(d,('1a2a6a','6a86e0','e0eaff'),base=.9,rim=2.3,rad=12,h=.35,hot=1.12);M=(-2,-4);f=np.ones_like(c.z)
    for i,k in enumerate((1.08,1.34,1.02,.7,.6,.82)):
        a,b=P[i],P[(i+1)%6];s=lambda p,q:(q[0]-p[0])*(c.Y-p[1])-(q[1]-p[1])*(c.X-p[0]);f=np.where((s(M,a)>=0)&(s(b,M)>=0),k,f)
    m=(d>2.3)[...,None];c.col=np.where(m,np.clip(c.col*blur(f.astype(np.float32),.12*RI)[...,None],0,1),c.col).astype(np.float32);c.part(np.minimum(c.field(both(*[line([M,q],1.7,0) for q in P])),d-.6),'brass',base=4.2,rad=.9,h=.8,seam=False);return c.end()
Cave=put((path(('m',-31,28),('l',-27,-2),('l',-17,-20),('l',-3,-28),('l',14,-23),('l',26,-6),('l',31,28),w=1.),('3a2c20','9a7c5a','e8d4b0'),dict(rim=2.4,rad=12,h=.4)),(path(('m',-15,29),('l',-15,10),('c',-15,-10,15,-10,15,10),('l',15,29)),('060403','160e0a','2a1c14'),dict(base=4.,rim=2.2,rad=8,h=.02,vein=0)),seed=88)
House=put((line([(10,-29),(10,-18)],4.),'brass',dict(rad=2.,h=.8)),(oval(10,-29,4.2,4.2),GARNET,dict(base=1.6,rad=3.4,h=.7,hot=1.4)),(rr(-4,-21,28,50,2),IVORY,dict(base=1.2,rim=2.,rad=8,h=.34)),(rr(-26,-2,26,31,2),'brass',dict(base=2.4,rad=6,h=.4)),(both(*[rr(x,y,7.4,6.4,1) for x in(1.4,12) for y in(-15,-4.6,5.8)],rr(-20,5,13.6,6.4,1)),AQUA,dict(base=4.4,rim=1.1,rad=3,h=.4,hot=1.3)),(rr(5,17,9.4,12,1),EBONY,dict(base=3.8,rim=1.3,rad=3,h=.1,vein=0)),seed=89)
def Coin():
    c=Cell(90);r=np.hypot(c.X,c.Y);c.ground(30-r,1.5);c.part(30-r,'brass',base=.9,rad=4.4,h=.7);c.part(22.6-r,GOLD,base=2.6,rim=1.6,rad=14,h=.2,seam=False,hot=1.05);c.shape(both(hoop(0,0,10.4,5.4,48,312),line([(0,-17),(0,17)],4.4)),EBONY,base=4.2,rad=2.2,h=.4,seam=False);return c.end()
Cuffs=put((line([(-7,5),(7,-5)],6.),'brass',dict(rad=2.6,h=.8)),(hoop(-15,10,12,7),'steel',dict(base=1.4,rad=3.5,h=.9)),(hoop(15,-10,12,7),'steel',dict(base=1.4,rad=3.5,h=.9)),seed=91)
X=both(line([(-19,-19),(19,19)],12.6),line([(19,-19),(-19,19)],12.6));Cross=put((X,GARNET,dict(rim=2.8,rad=6,h=.5,hot=1.2)),seed=92);Tick=put((line([(-23,1),(-7,18),(23,-18)],12.),MOSS,dict(rim=2.8,rad=6,h=.5,hot=1.2)),seed=93)
def Info():
    c=Cell(94);r=np.hypot(c.X,c.Y);c.ground(30-r,1.5);c.part(30-r,AQUA,base=.8,rim=3.6,rad=15,h=.26);c.shape(both(rr(-4.2,-4.4,8.4,22,1.6),oval(0,-13.4,4.9,4.9)),IVORY,base=4.,rim=1.4,rad=3.4,h=.5);return c.end()
def Query():
    c=Cell(95);r=np.hypot(c.X,c.Y);c.ground(30-r,1.5);c.part(30-r,AQUA,base=.8,rim=3.6,rad=15,h=.26);c.shape(both(lambda g:(g.set_line_width(7.4),g.set_line_cap(1),g.set_line_join(1),g.move_to(-9,-8),g.curve_to(-8,-21,10,-19,9,-7.6),g.curve_to(8.6,-1,0,-1,0,6.4),g.stroke()),oval(0,15.6,4.4,4.4)),IVORY,base=4.,rim=1.3,rad=3.,h=.5);return c.end()
Pause=put((mirror(rr(5.4,-26,15,52,3.4)),IVORY,dict(rim=2.4,rad=6,h=.5)),seed=96)
Gem=put((poly_([(0,-30),(28,0),(0,30),(-28,0)]),AMETHYST,dict(rim=4.2,rad=16,h=.45,hot=1.15)),(oval(0,0,6,6),IVORY,dict(base=7.,rim=1.6,rad=4,h=.5)),w=2.,seed=100)
STAR8=lambda R,w=.44:poly_([((R if i%2==0 else R*w)*math.sin(math.radians(36*i)),-(R if i%2==0 else R*w)*math.cos(math.radians(36*i))) for i in range(10)],1.)
Star=put((at(STAR8(31,.5),0,2),TOPAZ,dict(rim=3.,rad=10,h=.5,hot=1.25)),seed=101)
# the kinds of a ship's parts
Gun=put((rr(-26,-4,24,26,4),'brass',dict(rad=4,h=.5)),(line([(-6,-9),(30,-9)],7.4,0),'steel',dict(base=1.2,rad=3.6,h=.9)),(line([(-6,2.6),(30,2.6)],7.4,0),'steel',dict(base=1.2,rad=3.6,h=.9)),(rr(-29,-19,33,30,6),IVORY,dict(base=1.8,rim=2.2,rad=10,h=.45)),(both(rr(25,-14,6.4,10,1.4),rr(25,-2.4,6.4,10,1.4)),GARNET,dict(base=2.6,rim=1.4,rad=3,h=.6,hot=1.2)),seed=102)
Engine=put((path(('m',12,-13),('c',26,-12,31,-5,34,0),('c',31,5,26,12,12,13)),('a83a00','ffae2c','fff6c8'),dict(rad=7,h=.5,hot=1.4)),(poly_([(-4,-12),(14,-21),(14,21),(-4,12)],1.2),'brass',dict(base=1.4,rad=7,h=.55)),(rr(-31,-18,31,36,7),IVORY,dict(base=1.8,rim=2.2,rad=12,h=.5)),(rr(-20,-18,8,36,.6),AQUA,dict(base=4.,rim=1.5,rad=10,h=.5,hot=1.2)),seed=103)
def Reactor():
    c=Cell(104);E=[lambda g,a=a:(g.save(),g.rotate(math.radians(a)),g.scale(1,.37),g.new_sub_path(),g.arc(0,0,29,0,7),g.restore(),g.set_line_width(4.4),g.stroke()) for a in(0,60,120)];c.ground(c.field(both(*E)),1.6)
    for e in E:c.shape(e,'brass',base=1.2,rad=2.2,h=.8)
    c.part(9.6-np.hypot(c.X,c.Y),AQUA,base=3.,rim=2.,rad=7,h=.6,hot=1.4);return c.end()
def GravDrive():
    c=Cell(105);r=np.hypot(c.X,c.Y);T=both(*[at(rr(-4.6,-33,9.2,12,1.6),0,0,60*i) for i in range(6)]);c.ground(np.maximum(c.field(T),27-r),1.5);c.shape(T,'brass',base=1.,rad=3.4,h=.6);c.part(27-r,IVORY,base=1.4,rim=2.2,rad=6,h=.5);c.part(17.6-r,LAPIS,base=2.2,rim=2.2,rad=15,h=.5,hot=1.3);return c.end()
Shield=put((path(('m',0,-31),('c',8,-25,17,-22.6,26,-22),('c',27,6,18,23,0,32),('c',-18,23,-27,6,-26,-22),('c',-17,-22.6,-8,-25,0,-31)),AQUA,dict(rim=3.4,rad=13,h=.42,hot=1.1)),seed=106)
Fuel=put((both(rr(-16,-29,32,7,2),rr(-16,22,32,7,2)),'brass',dict(rad=3,h=.6)),(rr(-20,-24,40,48,9),AMBER,dict(base=1.4,rim=2.4,rad=14,h=.5,hot=1.05)),(DROP(.44,0,2),IVORY,dict(base=6.,rim=1.3,rad=5,h=.4)),seed=107)
Cargo=put((rr(-29,-20,58,41,3.4),('3a1d0a','a8662e','ecb878'),dict(rim=2.4,rad=8,h=.3)),(both(rr(-17,-20,7,41,.6),rr(10,-20,7,41,.6)),'brass',dict(base=3.2,rad=3,h=.5)),(rr(-6.4,-7,12.8,13,2),IVORY,dict(base=4.,rim=1.6,rad=4,h=.5)),seed=108)
Cockpit=put((path(('m',-31,14),('c',-27,-4,-12,-21,10,-21),('l',31,-21),('l',31,20),('l',-26,20),w=.8),IVORY,dict(rim=2.3,rad=10,h=.45)),(path(('m',-19.6,6),('c',-15,-5,-5,-13.6,9,-14),('l',9,6)),AQUA,dict(base=4.4,rim=2.,rad=8,h=.45,hot=1.25)),(rr(14,-12,10.6,12,1.6),AQUA,dict(base=4.4,rim=1.7,rad=4,h=.45,hot=1.2)),seed=109)
Hab=put((rr(-31,-19,62,39,10),IVORY,dict(rim=2.4,rad=11,h=.4)),(both(oval(-15,-1,6.8,6.8),oval(15,-1,6.8,6.8)),AQUA,dict(base=4.4,rim=2.,rad=5,h=.5,hot=1.25)),(rr(-5.6,-9,11.2,28,1.6),'wood:7a3c18',dict(base=3.8,rim=1.6,rad=4,h=.4)),seed=110)
Bay=put((rr(-30,-25,60,50,3),'brass',dict(rad=4,h=.5)),(rr(-24,-19,48,44,1.4),EBONY,dict(base=1.,rad=5,h=.04,vein=0)),(poly_([(-13,2),(13,2),(24,25),(-24,25)],.6),IVORY,dict(base=1.8,rim=1.7,rad=6,h=.3)),(both(rr(-8.6,8,17.2,3.2,.6),rr(-12,16,24,3.2,.6)),GARNET,dict(base=4.,rad=1.6,h=.4,seam=False)),seed=111)
Docker=put((hoop(0,0,23.6,11),'brass',dict(rad=5.4,h=.6)),(oval(0,0,18,18),EBONY,dict(rad=8,h=.04,vein=0)),(both(rr(-4.4,-31,8.8,11,1.4),rr(-4.4,20,8.8,11,1.4),rr(-31,-4.4,11,8.8,1.4),rr(20,-4.4,11,8.8,1.4)),GARNET,dict(base=4.,rim=1.3,rad=3,h=.5,hot=1.1)),(oval(0,0,10,10),AQUA,dict(base=1.6,rim=2.2,rad=8,h=.5,hot=1.25)),seed=112)
Legs=put((rr(-23,-28,46,15,3.4),IVORY,dict(rim=2.,rad=6,h=.45)),(both(line([(0,-14),(0,22)],9.4,0),line([(-17,-12),(0,10)],5.4),line([(17,-12),(0,10)],5.4)),'steel',dict(base=1.2,rad=4,h=.8)),(rr(-20,19,40,10,4),'brass',dict(base=2.,rad=4.4,h=.65)),seed=113)
Truss=put((both(line([(-26,-23),(26,-23)],9),line([(-26,23),(26,23)],9),line([(-26,-23),(-26,23)],9),line([(26,-23),(26,23)],9),line([(-26,-23),(26,23)],7.4),line([(26,-23),(-26,23)],7.4)),'brass',dict(rad=4,h=.7)),(both(*[oval(x,y,5.6,5.6) for x in(-26,26) for y in(-23,23)],oval(0,0,5.6,5.6)),AQUA,dict(base=4.,rim=1.4,rad=4,h=.5,hot=1.2)),seed=114)
Gear=put((at(both(rr(-4.6,-12,9.2,42,3.4),hoop(0,-18,10.4,9.4,-50,230)),0,0,45),'steel',dict(rad=4.4,h=.7)),(at(rr(-5.4,4,10.8,26,4),0,0,45),'wood:7a3c18',dict(base=2.4,rim=1.7,rad=4,h=.6)),seed=115)
def ship(t,seed):return put((mirror(path(('m',5,-3),('l',29,15),('l',29,24),('l',5,19),w=.8)),t,dict(rim=1.9,rad=7,h=.35)),(mirror(rr(2.4,20,7.6,9.4,1.4)),'brass',dict(rad=3,h=.7)),(path(('m',0,-32),('c',5.4,-24,9,-12,9,2),('l',9,23),('l',-9,23),('l',-9,2),('c',-9,-12,-5.4,-24,0,-32)),IVORY,dict(base=2.,rim=1.9,rad=8,h=.6)),(oval(0,-8.6,4.4,8),t,dict(base=5.4,rim=1.5,rad=4,h=.5,hot=1.25)),seed=seed)
QuestNew=put((poly_([(32*math.cos(math.radians(60*i)),32*math.sin(math.radians(60*i))) for i in range(6)]),AQUA,dict(rim=4.,rad=14,h=.36,hot=1.2)),(both(rr(-4,-14,8,28,1.4),rr(-14,-4,28,8,1.4)),IVORY,dict(base=6.,rim=1.3,rad=3,h=.5)),w=2.4,seed=116)
Fire=put((path(('m',2,-31),('c',5,-17,22,-9,22,10),('c',22,23,12,30,0,30),('c',-12,30,-22,23,-22,10),('c',-22,2,-18,-5,-12,-11),('c',-11,-5,-8,-2,-5,-2),('c',-6,-12,-4,-22,2,-31)),('8a1c04','f0641a','ffd08a'),dict(rim=2.4,rad=11,h=.5,hot=1.2)),(path(('m',1,2),('c',3,8,11,12,11,19),('c',11,25,6,28,0,28),('c',-6,28,-11,25,-11,19),('c',-11,14,-3,10,1,2)),TOPAZ,dict(base=5.,rim=1.2,rad=6,h=.45,hot=1.35)),seed=123)
Eye=put((path(('m',-32,0),('c',-20,-20,20,-20,32,0),('c',20,20,-20,20,-32,0)),IVORY,dict(rim=2.6,rad=9,h=.4)),(oval(0,0,12,12),AQUA,dict(base=4.,rim=2.,rad=8,h=.5,hot=1.25)),(oval(0,0,5,5),'dark',dict(base=7.4,rad=2,h=.1,seam=False)),seed=124)
CargoLock=put((rr(-30,-22,56,39,3.4),('3a1d0a','a8662e','ecb878'),dict(rim=2.4,rad=8,h=.3)),(both(rr(-19,-22,7,39,.6),rr(8,-22,7,39,.6)),'brass',dict(base=3.2,rad=3,h=.5)),*padlock(14,10,.8,5.),seed=125)
def chevrons(n,up,t):return put(*[(line([(-25,y+10),(0,y-10),(25,y+10)] if up else [(-25,y-10),(0,y+10),(25,y-10)],11.4),t,dict(rim=2.7,rad=5,h=.5,hot=1.2)) for y in((0,) if n==1 else (-13,13))],seed=117+n)
Station=put((both(line([(0,-31),(0,31)],6.6),line([(-22,0),(22,0)],6.)),'brass',dict(rad=3,h=.7)),(lambda g:(g.save(),g.scale(1,.46),g.new_sub_path(),g.arc(0,0,26,0,7),g.restore(),g.set_line_width(8),g.stroke()),IVORY,dict(base=1.4,rim=1.8,rad=4,h=.6)),(oval(0,0,8.4,10),AQUA,dict(base=3.4,rim=1.9,rad=6,h=.5,hot=1.3)),seed=120)
Blank=put((oval(0,0,26,26),('3c3c3c','808080','c4c4c4'),dict(rim=5.4,rad=20,h=.5,hot=1.1,vein=0)),w=2.4,seed=97)
HORIZON=dict(ShipOther=ship(AMETHYST,121),ShipPale=ship(('4a4238','a89a84','ece2cc'),122),QuestNew=QuestNew,Up1=chevrons(1,1,MOSS),Up2=chevrons(2,1,MOSS),Down1=chevrons(1,0,GARNET),Down2=chevrons(2,0,GARNET),Station=Station,Blank=Blank,Fire=Fire,Eye=Eye,CargoLock=CargoLock,Heart=Heart,Tank=Tank,Jets=jets(0),JetsLit=jets(1),Person=Person,Planet=Planet,Sun=Sun,Moon=Moon,Clock=Clock,Lock=Lock,Door=door(0),DoorLock=door(1),Terminal=Terminal,Turret=Turret,Ship=ship(AQUA,73),Bone=Bone,Lungs=Lungs,Brain=Brain,Stomach=Stomach,Germ=Germ,Water=Water,Blood=Blood,Thirst=Thirst,Pill=Pill,Plus=Plus,Hunger=Hunger,
    Paw=Paw,Leaf=Leaf,Ore=Ore,Cave=Cave,House=House,Coin=Coin,Cuffs=Cuffs,Cross=Cross,Tick=Tick,Info=Info,Query=Query,Pause=Pause,Gem=Gem,Star=Star,Gun=Gun,Engine=Engine,Reactor=Reactor,GravDrive=GravDrive,Shield=Shield,Fuel=Fuel,Cargo=Cargo,Cockpit=Cockpit,Hab=Hab,Bay=Bay,Docker=Docker,Legs=Legs,Truss=Truss,Gear=Gear)
def medallion(cov,seed=1):
    """a power's sign inlaid in gold on a dish of night blue enamel, with a stone in its middle"""
    c=Cell(seed);r=np.hypot(c.X,c.Y);c.ground(35.2-r,.9);c.part(35.2-r,('04080f','0d2030','2c5a70'),base=.6,rim=2.4,rad=24,h=.16,hot=.8,tint='c8974e',vein=0)
    A=smooth(.38,.62,cv2.GaussianBlur(cov.astype(np.float32),(0,0),.22*RI));L,n=label(A>.5);mid=L==L[np.abs(r)<.5].max() if L[np.abs(r)<.5].max() else None
    d=c.dist(A);core=None
    if mid is not None and (r[mid]).max()<13:core=float(r[mid].max());d=np.where(cv2.dilate(mid.astype(np.uint8),np.ones((5,5)))>0,-9.,d)
    c.part(d,'brass',base=4.0,rad=1.5,h=.8,tint='ffe0a0',seam=False,rough=.2)
    R_=max(core or 0,4.6);inner=[r[L==i].min() for i in range(1,n+1) if not(mid is not None and i==L[mid][0])];R_=min(R_,(min(inner) if inner else 9)-.8)
    if R_>2:c.part(R_-r,AQUA,base=4.2,rim=min(1.3,R_*.35),rad=6,h=.5,hot=1.25)
    return c.end()
# ---- the ship menu: the signs of the overview card, and the power as bars of gold
def letter(k):
    """the letter of a reactor's class, drawn as strokes 7 units wide"""
    W=7.4
    if k=='A':return both(line([(-10.4,13.4),(0,-13.4),(10.4,13.4)],W),line([(-6,5),(6,5)],6.))
    if k=='B':return lambda g:(g.set_line_width(W),g.set_line_join(1),*[(g.move_to(-8,a),g.line_to(x,a),g.curve_to(x+w,a,x+w,b,x,b),g.line_to(-8,b),g.close_path(),g.stroke()) for a,b,x,w in((-13,-.6,0,10),(-.6,13.2,1,12))])
    if k=='C':return lambda g:(g.set_line_width(W),g.set_line_cap(1),g.new_sub_path(),g.arc(1.6,0,12.8,math.radians(46),math.radians(314)),g.stroke())
    return line([(-12,13.2),(-12,-12.6),(0,5),(12,-12.6),(12,13.2)],6.8)
def Class(k,t):
    """a reactor looked at from its end: six clamps round a window, and the class in front of it"""
    def f():
        c=Cell(130+ord(k));r=np.hypot(c.X,c.Y);T=both(*[at(rr(-5.4,-35,10.8,12,1.8),0,0,60*i+30) for i in range(6)]);c.ground(np.maximum(c.field(T),31-r),1.5)
        c.shape(T,'brass',base=1.,rad=3.4,h=.6);c.part(31-r,'brass',base=1.6,rad=4.4,h=.6);c.part(24.6-r,t,base=2.2,rim=1.5,rad=22,h=.28,hot=1.1);c.shape(letter(k),IVORY,base=7.4,rim=1.25,rad=3.,h=.55,hot=1.1);return c.end()
    return f
def Crew():
    """three of a crew, the captain in front"""
    c=Cell(140);B=lambda x,y,s:at(path(('m',-19,25),('c',-19,9,-12,3,-5,2.4),('l',5,2.4),('c',12,3,19,9,19,25)),x,y,0,s);H=lambda x,y,s:at(oval(0,-9.6,9.,10.6),x,y,0,s);P=((-19,-3,.86,MOSS),(19,-3,.86,GARNET),(0,4.4,1.06,AQUA))
    c.ground(c.field(both(*[both(B(*p[:3]),H(*p[:3])) for p in P])),1.7)
    for i,(x,y,s,t) in enumerate(P):
        b=.9+(i==2)*2.6;c.shape(B(x,y,s),t,base=b,rim=1.9,rad=9,h=.45,seed=141+i,hot=1.08);c.shape(H(x,y,s),IVORY,base=b+2.2,rim=1.8,rad=8,h=.5,seed=144+i,hot=1.04)
    return c.end()
def Jump():
    """from one world to the next in a leap"""
    c=Cell(150);arc=lambda g:(g.set_line_width(5.6),g.set_line_cap(0),g.move_to(-20,2),g.curve_to(-15,-29,10,-32,18.6,-9.6),g.stroke());tip=poly_([(8.4,-11.4),(28,-15.4),(21.4,2.6)],.9);a=oval(-18.6,15,13.,13.);b=oval(19.4,18.4,9.6,9.6)
    c.ground(c.field(both(arc,tip,a,b)),1.6);c.shape(arc,'brass',base=1.,rad=2.8,h=.8);c.shape(tip,GOLD,base=1.6,rim=1.6,rad=5,h=.55,hot=1.15);c.shape(a,AQUA,base=1.8,rim=2.1,rad=10,h=.55,seed=151,hot=1.2);c.shape(b,AMBER,base=1.8,rim=1.9,rad=8,h=.55,seed=152,hot=1.2);return c.end()
def Arms():
    """laser, ballistic, missile, in the order of the numbers beside them"""
    c=Cell(160);S=('06262c','22b6c8','d4ffff');A=both(rr(-31,-4,16,33,2),poly_([(-31,-4),(-28,-12),(-18,-12),(-15,-4)],.6));lens=oval(-23,-17.6,6.6,9.4);case=rr(-8.4,0,16.8,29,1.6);slug=lambda g:(g.move_to(-7.4,2),g.curve_to(-7.2,-14,-4,-24,0,-29),g.curve_to(4,-24,7.2,-14,7.4,2),g.close_path(),g.fill())
    fin=poly_([(13.4,17),(17,10),(29,10),(32.6,17),(32.6,29),(13.4,29)],.8);body=rr(16.4,-14,13.2,42,1.4);nose=lambda g:(g.move_to(16.4,-12),g.curve_to(16.6,-22,20,-27,23,-30),g.curve_to(26,-27,29.4,-22,29.6,-12),g.close_path(),g.fill())
    c.ground(c.field(both(A,lens,case,slug,fin,body,nose)),1.6);c.shape(lens,S,base=.9,rim=1.4,rad=6,h=.6,hot=1.35);c.shape(A,'steel',base=1.8,rad=6,h=.55);c.shape(rr(-31,6,16,6,.5),S,base=4.6,rim=1.2,rad=3,h=.4,hot=1.3)
    c.shape(slug,('4a1808','c8622e','ffc79a'),base=1.,rad=6,h=.7,vein=.15,hot=1.15);c.shape(case,'brass',base=1.5,rad=7,h=.7);c.shape(rr(-9.4,24.4,18.8,5.2,1.3),'brass',base=4.,rad=2.4,h=.8)
    c.shape(fin,'brass',base=1.,rad=4,h=.5);c.shape(body,IVORY,base=2.2,rim=1.4,rad=6,h=.55);c.shape(nose,GARNET,base=2.4,rim=1.4,rad=6,h=.6,hot=1.2);c.shape(rr(16.4,2,13.2,5.4,.5),GARNET,base=4.8,rim=1.1,rad=3,h=.4,hot=1.15);return c.end()
Weight=put((hoop(0,-18,9.4,6.6),'brass',dict(rad=3.3,h=.8)),(poly_([(-17,-9),(17,-9),(27,28),(-27,28)],1.6),'steel',dict(base=1.6,rad=8,h=.5)),(rr(-10.6,6,21.2,11.4,1.8),IVORY,dict(base=5.6,rim=1.6,rad=4,h=.4)),seed=170)
Plating=put((poly_([(-30,-24),(30,-24),(30,24),(-30,24)],2.),'steel',dict(rad=4,h=.4)),(both(rr(-26.4,-20.6,25,19.4,1.4),rr(1.4,1.2,25,19.4,1.4)),IVORY,dict(base=2.4,rim=1.5,rad=6,h=.35)),(both(rr(1.4,-20.6,25,19.4,1.4),rr(-26.4,1.2,25,19.4,1.4)),AQUA,dict(base=2.4,rim=1.5,rad=6,h=.35)),seed=171)
def Ingot():
    """a bar of metal lying on its broad side, seen from a little above: the lit top and the sloping front. Rendered in grey; METAL has what it is dyed in"""
    c=Cell(180);top=poly_([(-26.4,-2.6),(26.4,-2.6),(23.4,-8.4),(-23.4,-8.4)],.5);front=poly_([(-27,-2.6),(27,-2.6),(31,8.6),(-31,8.6)],.5);d=c.field(both(top,front));c.ground(d,.8);c.part(d,'steel',base=2,rad=1.2,h=.8,tint='c8c8c8',rough=.24,seam=False)
    y=c.Y;e=np.clip(d/1.3,0,1);z=np.where(y<-2.4,6.4-.62*(-2.4-y),6.4-.17*(y+2.4));on=d>0;c.z=np.where(on,1.2+blur(z.astype(np.float32),.35*RI)*np.sqrt(np.clip(1-(1-e)**2,0,1)),c.z).astype(np.float32);c.col=np.where(on[...,None],np.clip(c.col*np.where(y<-2.6,1.3,1.)[...,None],0,1),c.col).astype(np.float32);return c.end()
METAL=dict(Gold=('120700','7a4406','d8941e','ffd766','fff6cc'),GoldLit=('1c0c00','b06c10','ffc03c','fff0a4','ffffff'),Gain=('02100f','0c5a58','2cb4ac','8cf0e4','f0ffff'),Loss=('140202','6e0c0a','cc2a20','ff8a70','fff0e6'),Lead=('0a0a0a','24282a','474d50','7c8486','c0c6c8'))
def dyed(out='/work/art/out/ic/ship/'):
    """the grey bar in every metal: what was dark, middling and bright in it takes the metal's own dark, middle and bright colour"""
    z=np.load(out+'Ingot.npz');im=z['im'];l=im[...,:3].astype(np.float32).mean(2);m=im[...,3]>200;lo,hi=np.percentile(l[m],(4,97));t=np.clip((l-lo)/(hi-lo),0,1)
    for n,T in METAL.items():q=im.copy();q[...,:3]=np.dstack([np.interp(t,(0,.22,.5,.84,1),[int(h[i:i+2],16) for h in T]) for i in(0,2,4)]).round();np.savez_compressed(out+n+'.npz',im=q,box=z['box'])
def Shelf():
    """what a stack stands on"""
    c=Cell(190);d=c.field(rr(-34,-2.3,68,4.6,1.2));c.ground(d,.8);c.part(d,'brass',base=1.,rad=2.3,h=.7);return c.end()
SHIP=dict(ClassA=Class('A',MOSS),ClassB=Class('B',LAPIS),ClassC=Class('C',('3a0e00','b4500c','ffb468')),ClassM=Class('M',('4a0508','b81a20','ff8a6a')),Crew=Crew,Jump=Jump,Arms=Arms,Weight=Weight,Plating=Plating,Ingot=Ingot,Shelf=Shelf)
# ---- rendering
def sheets(jobs,samples=64,scale=3.,per=4,out='/work/art/out/ic/'):
    """jobs: [(name, function that returns a cell)]. One picture per name, scale px a unit, with its box in units"""
    os.makedirs(out,exist_ok=True)
    for a in range(0,len(jobs),per*per):
        J=jobs[a:a+per*per];cols=min(per,len(J));rows=-(-len(J)//cols);S=P2(0,CELL*cols,0,CELL*rows,m=0,r=RI);n=round(CELL*RI);S.z[:]=-.6;S.alpha[:]=0
        for i,(k,f) in enumerate(J):
            c=f();y,x=i//cols*n,i%cols*n
            for q in('z','col','rough','metal','coat','alpha'):getattr(S,q)[y:y+n,x:x+n]=getattr(c,q)
        D=3200;o=render(S,'sheet %d'%(a//(per*per)),scale=scale,spp=samples,save=False,ssr=2,stage=(CELL*cols/2,-CELL*rows/2,D));m=round(CELL*scale)
        for i,(k,f) in enumerate(J):
            y,x=i//cols*m,i%cols*m;im=(np.clip(o[y:y+m,x:x+m],0,1)*255+.5).astype(np.uint8);ys,xs=np.nonzero(im[...,3]>3);y0,y1,x0,x1=max(ys.min()-1,0),ys.max()+2,max(xs.min()-1,0),xs.max()+2
            q=im[y0:y1,x0:x1];np.savez_compressed(out+k+'.npz',im=q,box=np.array([x0/scale-CELL/2,y0/scale-CELL/2,q.shape[1]/scale,q.shape[0]/scale]))
def contact(names,path,out='/work/art/out/ic/',cols=8,cell=240,bg=(64,50,38),z=1.):
    T=np.zeros((-(-len(names)//cols)*cell,cols*cell,3),np.float32)+bg
    for i,n in enumerate(names):
        q=np.load(out+n+'.npz')['im'];k=min(z,(cell-6)/max(q.shape[:2]));q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) if k!=1 else q;h,w=q.shape[:2];y=i//cols*cell+(cell-h)//2;x=i%cols*cell+(cell-w)//2;a=q[...,3:]/255.;T[y:y+h,x:x+w]=T[y:y+h,x:x+w]*(1-a)+q[...,:3]*a
    cv2.imwrite(path,T[...,::-1].astype(np.uint8))
if __name__=='__main__':
    H={**HERO,**CARD,**SORTS};w=list(HERO) if sys.argv[1]=='all' else list(HORIZON) if sys.argv[1]=='horizon' else sys.argv[1].split(',');n=int(sys.argv[2]) if len(sys.argv)>2 else 64
    if w[0] in HORIZON:sheets([(k,HORIZON[k]) for k in w],n,out='/work/art/out/ic/horizon/');contact(w,'/work/tmp/icons.png','/work/art/out/ic/horizon/',cols=8,cell=200)
    elif w[0] in SHIP or w[0]=='ship':w=list(SHIP) if w[0]=='ship' else w;sheets([(k,SHIP[k]) for k in w],n,out='/work/art/out/ic/ship/');dyed() if 'Ingot' in w else None;contact(w+list(METAL)*('Ingot' in w),'/work/tmp/icons.png','/work/art/out/ic/ship/',cols=5,cell=240,bg=(28,40,46))
    else:sheets([(k,H[k]) for k in w],n);contact(w,'/work/tmp/icons.png',cols=4)
