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
        q=np.load(out+n+'.npz')['im'];q=cv2.resize(q,None,fx=z,fy=z,interpolation=cv2.INTER_AREA) if z!=1 else q;h,w=q.shape[:2];y=i//cols*cell+(cell-h)//2;x=i%cols*cell+(cell-w)//2;a=q[...,3:]/255.;T[y:y+h,x:x+w]=T[y:y+h,x:x+w]*(1-a)+q[...,:3]*a
    cv2.imwrite(path,T[...,::-1].astype(np.uint8))
if __name__=='__main__':
    H={**HERO,**CARD,**SORTS};w=list(HERO) if sys.argv[1]=='all' else sys.argv[1].split(',');sheets([(k,H[k]) for k in w],int(sys.argv[2]) if len(sys.argv)>2 else 64);contact(w,'/work/tmp/icons.png',cols=4)
