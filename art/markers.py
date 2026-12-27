"""The compass markers, the player's own marker, the enemy marker and the grenade and mine icons as small jewels: cut and domed
stones in brass settings on dark walnut. python3 markers.py all|name[,name] samples. Coordinates are those of the game's shapes."""
import sys
from craft import *
from ornament import *
R=22;AQ=('0e7296','34ccf0','d2faff');LIT=('58c6f4','96e2ff','e2f4ff');RED=('5c0406','e2100f','ff5a3c');FIRE=('8a0604','f5140c','ff4a34');SMOKE=('1b1d1f','74797b','c2c6c6');PEARL=('cdb48c','f7ead0','fffef8')
class P2(Piece):
    """a Piece that keeps the shape's own coordinates"""
    def __init__(s,x0,x1,y0,y1,m=1.,r=R,seed=1):
        Piece.__init__(s,x1-x0+2*m,y1-y0+2*m,r,seed);s.ox,s.oy=x0-m,y0-m
    def draw(s,fn):
        def g2(g):g.translate(-s.ox,-s.oy);fn(g)
        return s.mask(g2)
    def field(s,fn):
        """distance inside a drawn outline, negative outside"""
        q=s.draw(fn);a=cv2.distanceTransform((q>.5).astype(np.uint8),cv2.DIST_L2,5);b=cv2.distanceTransform((q<=.5).astype(np.uint8),cv2.DIST_L2,5);d=np.where(q>.5,a-1+q,-(b-q));return blur(d,.8)/s.R
    X=property(lambda s:s.x+s.ox);Y=property(lambda s:s.y+s.oy)
def poly(g,pts):
    g.move_to(*pts[0]);[g.line_to(*q) for q in pts[1:]];g.close_path()
def hexa(cx,cy,s):return [(cx+s*math.cos(math.radians(a)),cy+s*math.sin(math.radians(a))) for a in(-120,-60,0,60,120,180)]
def cutline(d,p):return np.clip(d*p.R+.5,0,1).astype(np.float32)
def walnut(p,d,seed=0):
    """turned and polished, nearly black: the ground that keeps a marker readable on a bright sky"""
    p.wood((d>-.3).astype(np.float32),k=9,ou=300+seed*170,ov=90+seed*61,tint='2a150b',relief=.05,coat=.9,contrast=1.3);p.z=np.where(d<1.5,1.5*np.sqrt(np.clip(1-(1-np.clip(d/1.5,0,1))**2,0,1)),1.5)+p.z*.3;p.z=np.where(d<0,-.6,p.z)
def bezel(p,d,a,b,h=1.7,base=1.5,tint='dcae62'):
    """a rubbed-over setting between the distances a and b"""
    m=((d>=a)&(d<b)).astype(np.float32);u=np.clip((d-a)/(b-a),0,1);p.z=np.where(m>0,base+h*np.sqrt(np.clip(1-(2*u-.9)**2/1.21,0,1)),p.z);p.brass(m,k=2.2,ou=40,tint=tint,rough=.20,wear=.12)
def film(col,ph,k,L):
    """the thin sheen of the watch's condition stones: the colour turns with the angle of the surface"""
    f=np.stack([.5+.5*np.cos(2*np.pi*(ph+s)) for s in(.02,.36,.70)],-1).astype(np.float32);k=k[...,None];return col*(1-.42*k)+f*np.array((.95,.70,1.),np.float32)*(.18+.55*L[...,None])*k*.62
def stonecol(p,body,tone,seed,deep,vein=1.):
    a,b=stone_tex(p,24,300+211*seed,90+77*seed);k=np.clip(body+(.10*a+.09*(p.noise(7,seed+3,3)-.5)*2)*vein,0,1.2);c0,c1,c2=(hexl(x) for x in tone);e=k[...,None]
    col=np.where(e<.5,c0+(c1-c0)*np.clip(e/.5,0,1),c1+(c2-c1)*np.clip((e-.5)/.6,0,1.1)).astype(np.float32);v=np.clip((b-1.6)*.30,0,.34)*deep*vein;return col*(1-v[...,None])+hexl('fff4dc')*v[...,None]*.8
def cut(p,cx,cy,s,tone,seed=1,table=.52,h=2.7,base=1.5,hot=1.,clip=None,sheen=1.):
    """a stone cut in six: crown facets that rise to a flat table. s: radius of its corners"""
    d,idx,run,ln=poly_field(p,[(x-p.ox,y-p.oy) for x,y in hexa(cx,cy,s)]);ap=s*.866;w=ap*(1-table);m=(d>0).astype(np.float32);
    if clip is not None:m=m*clip
    t=np.clip(d/w,0,1);z=h*t;tb=d>w;an=np.arctan2(p.Y-cy,p.X-cx)
    lamp=((p.X-cx)*.55+(p.Y-cy)*.83)/s;face=np.array([.62,.40,.34,.74,.98,.86],np.float32)[idx]                # light goes in at the upper left and comes out at the lower right
    inner=np.where(tb,.56+.40*lamp+.10*np.cos(6*an+.6)*np.clip((s*table*.8-np.hypot(p.X-cx,p.Y-cy))/s+.4,0,1),face*(.80+.22*t))
    col=stonecol(p,inner,tone,seed,np.ones_like(d)*.7);edge=np.exp(-((d-w)/.20)**2)
    ph=.12*idx+.10*t+.05*(p.X-p.Y)/s;col=film(col,ph,np.where(tb,.10,.48).astype(np.float32)*sheen,np.clip(inner,0,1));col=col*(1+.55*edge[...,None])
    ridge=np.exp(-(np.minimum(run,ln-run)/.24)**2)*(~tb);col=col*(1+.35*ridge[...,None])
    p.put(m,(col*hot).astype(np.float32),.07,0,1.);p.z=np.where(m>0,base+z+(p.noise(5,seed+9,2)-.5)*.05,p.z);sh=np.exp(-np.maximum(d,0)/.45)*m;p.col*=(1-.55*sh)[...,None];return d
def cab(p,d,rad,tone,seed=1,h=.62,base=1.5,hot=1.,cx=0.,cy=0.,sheen=.75,ext=None,vein=1.):
    """a domed stone inside distance field d (0 at its edge)"""
    m=(d>0).astype(np.float32);t=np.clip(d/rad,0,1);z=rad*h*np.sqrt(np.clip(1-(1-t)**2,0,1));gx=cv2.Sobel(z.astype(np.float32),cv2.CV_32F,1,0,ksize=3)/8*p.R;gy=cv2.Sobel(z.astype(np.float32),cv2.CV_32F,0,1,ksize=3)/8*p.R;nz=1/np.sqrt(1+gx*gx+gy*gy)
    lamp=((p.X-cx)*.55+(p.Y-cy)*.83)/(ext or rad);body=.50+.40*lamp*np.clip(t*2.4,0,1)+.16*np.exp(-((t-.42)/.25)**2)*np.clip(lamp*2,0,1);col=stonecol(p,body,tone,seed,smooth(0,.6,t),vein)
    col=film(col,(1-nz)*1.3+.05*(p.X+p.Y*.6)/rad,np.clip(.10+1.0*(1-nz)**.9,0,1)*sheen,np.clip(body,0,1));sh=np.exp(-np.maximum(d,0)/.5);col=col*(1-.5*sh[...,None]);p.put(m,(col*hot).astype(np.float32),.07,0,1.);p.z=np.where(m>0,base+z,p.z);return t
def done(p,d,pat=.7):
    c=p.col.copy();ct=p.coat.copy();p.patina(r=.5,amt=pat);k=(ct>.95)[...,None];p.col=np.where(k,c,p.col);p.coat=np.where(k[...,0],ct,p.coat);p.alpha=cutline(d,p);return p
# ---- the quest marker: ground, stone, and the parts that light up
B1=(-12.8,12.45,-11.4,10.8);B2=(-10.2,9.95,-9.3,8.8);C=(-.12,-.28)
def ground(tab=False):
    p=P2(*(B1 if not tab else(-12.8,12.45,-11.4,13.35)),r=16)
    def o(g):
        poly(g,hexa(*C,12.6));g.fill()
        if tab:poly(g,[(-5.2,7),(4.8,7),(4.8,12.1),(3.6,13.35),(-4.0,13.35),(-5.2,12.1)]);g.fill()
    d=p.field(o);walnut(p,d,int(tab));return done(p,d)
def gem(lit=0,tone=None,tint='dcae62'):
    """0 at rest, 1 the stone alight, 2 alight with the setting fading"""
    p=P2(*B2);d,idx,run,ln=poly_field(p,[(x-p.ox,y-p.oy) for x,y in hexa(*C,10.05)]);p.put(np.ones_like(d),hexl('0c0705')*np.ones((1,1,3),np.float32),.6);p.z[:]=.8;bezel(p,d,.0,1.1,tint=tint if not lit else 'ffe0a0')
    cut(p,*C,8.82,tone or(LIT if lit else AQ),seed=2,hot=1.22);q=done(p,d)
    if lit==2:q.alpha=q.alpha*np.where(d<1.1,.55,1)
    return q
def core():
    """only the light in the stone; it fades out over the stone at rest"""
    p=P2(-8.95,8.75,-8.0,7.5);d=cut(p,*C,8.75,LIT,seed=2,hot=1.25);return done(p,d)
def wire(b,s,w,tone,c=(0,0),rnd=False,tint=None):
    p=P2(*b)
    if rnd:d=s-np.hypot(p.X-c[0],p.Y-c[1])
    else:d=poly_field(p,[(x-p.ox,y-p.oy) for x,y in hexa(*c,s)])[0]
    if tint:bezel(p,d,0,w,h=w*.7,base=0,tint=tint)
    else:
        t=np.minimum(d,w-d);cab(p,t,w/2,tone,seed=4,h=.8,base=0,hot=1.3,sheen=.25,ext=60.,vein=.5)
    p.alpha=cutline(np.minimum(d,w-d),p);return p
def arch(g,cx,y0,w,h):r=w/2;g.arc(cx,y0+r,r,math.pi,0);g.line_to(cx+r,y0+h);g.line_to(cx-r,y0+h);g.close_path();g.fill()
def door(lit=0):
    """a lit doorway"""
    p=P2(-2.95,2.55,5.4,10.9,r=30);d=p.field(lambda g:arch(g,-.2,5.4,5.5,5.5));p.put(np.ones_like(d),hexl('0c0705')*np.ones((1,1,3),np.float32),.6);bezel(p,d,.12,1.15,h=.9,base=.8,tint='e0b266' if not lit else 'ffe0a0');cab(p,d-1.15,1.6,LIT if lit else('1c8aa0','6fe0ee','e4ffff'),seed=5,h=.4,base=.7,hot=1.1,cx=-.2,cy=8.3,sheen=.3);return done(p,d)
def compassdoor():
    """the same marker without the ground, for the compass"""
    X,Y=8.70,17.35;p=P2(-1.85,19.25,8.25,29.3);D=lambda g:arch(g,X,22.9,6.3,6.3)
    def o(g):poly(g,hexa(X,Y,10.45));g.fill();D(g)
    d=p.field(o);p.put(np.ones_like(d),hexl('120a06')*np.ones((1,1,3),np.float32),.55);p.z[:]=.6;h=poly_field(p,[(x-p.ox,y-p.oy) for x,y in hexa(X,Y,10.45)])[0];bezel(p,h,.3,1.45);cut(p,X,Y,8.78,AQ,seed=2,hot=1.22)
    e=p.field(D);k=e>-.55;p.z=np.where(k,.9,p.z);p.col=np.where(k[...,None],hexl('120a06'),p.col).astype(np.float32);p.metal=np.where(k,0,p.metal);p.coat=np.where(k,0,p.coat);bezel(p,e,.1,1.25,h=1.3,base=2.2,tint='e0b266');cab(p,e-1.25,1.9,('1c8aa0','6fe0ee','e4ffff'),seed=5,h=.4,base=2.2,hot=1.1,cx=X,cy=26,sheen=.3);return done(p,np.maximum(d,e+.55*0))
def horizon():
    """the stone rising behind the edge of the planet"""
    p=P2(-14.8,14.95,-26.6,-12.7);cx,cy=.08,-16.6;Rr=20.6;yc=-19.0+Rr;r=np.hypot(p.X-cx,p.Y-yc);above=r>Rr+.1
    H=[(x-p.ox,y-p.oy) for x,y in hexa(cx,cy+.0,10.9)];h=poly_field(p,H)[0];p.put(np.ones_like(h),hexl('120a06')*np.ones((1,1,3),np.float32),.55);p.z[:]=.4;bezel(p,h,.3,1.7,base=.8);cut(p,cx,cy,9.2,AQ,seed=2,base=.8,hot=1.22);p.z=np.where(above,p.z,.2);p.col=np.where(above[...,None],p.col,.004).astype(np.float32);p.coat=np.where(above,p.coat,0);p.metal=np.where(above,p.metal,0)
    a=np.arctan2(p.X-cx,yc-p.Y);L=.73;e=np.minimum(1.15-np.abs(r-(Rr-1.0)),0);arc=1.15-np.hypot(r-(Rr-1.0),np.maximum(np.abs(a)-L+.05,0)*Rr);k=arc>-.45;p.z=np.where(k,.6,p.z);p.col=np.where(k[...,None],hexl('120a06'),p.col).astype(np.float32);p.metal=np.where(k,0,p.metal);p.coat=np.where(k,0,p.coat)
    bezel(p,arc,0,2.3,h=2.4,base=1.4);m=arc>=0;p.z=np.where(m,1.4+2.2*np.sqrt(np.clip(1-(1-np.clip(arc/1.15,0,1))**2,0,1)),p.z);q=done(p,np.maximum(arc+.3,np.where(above,h,-1)));return q
# ---- a goal on another planet
def drop(g):
    r=11.1;g.arc(.05,0,r,-math.radians(62),math.radians(242));g.curve_to(-2.7,-11.1,-1.2,-14.2,.05,-19.65);g.curve_to(1.3,-14.2,2.8,-11.1,.05+r*math.cos(math.radians(62)),-r*math.sin(math.radians(62)));g.close_path();g.fill()
def pendant():
    p=P2(-11.05,11.15,-19.65,11.1,r=16);d=p.field(drop);walnut(p,d,2);return done(p,d)
def wake(g):
    """the way up: narrow at the ship, wide where it left the ground"""
    g.move_to(-.75,-9.5);g.curve_to(-1.0,-3.,-1.4,.8,-3.3,3.6);g.curve_to(-2.0,4.8,2.1,4.8,3.4,3.6);g.curve_to(1.5,.8,1.1,-3.,.85,-9.5);g.close_path();g.fill()
def globe(lit=0):
    p=P2(-8.55,8.6,-8.55,8.55);d=8.55-np.hypot(p.X-.02,p.Y);p.put(np.ones_like(d),hexl('0c0705')*np.ones((1,1,3),np.float32),.6);bezel(p,d,0,.95,h=1.2,tint='ffe0a0' if lit else 'dcae62');cab(p,d-.95,7.5,LIT if lit else AQ,seed=3,h=.55,hot=1.2)
    if lit!=2:
        w=p.field(wake)*1.;m=cutline(np.minimum(w,d-1.0),p);k=m[...,None];p.col=(p.col*(1-k)+hexl('0a1d24')*k).astype(np.float32);p.z-=m*.8;p.rough=p.rough*(1-m)+.35*m;p.coat=np.where(m>.5,.5,p.coat);e=np.exp(-((w+.16)/.16)**2)*(d>1.2);p.col=(p.col*(1+.7*e[...,None])).astype(np.float32)
    return done(p,d)
def ship(lit=0):
    p=P2(-3.65,3.65,-5.3,5.25,r=30);d=p.field(lambda g:(poly(g,[(0,-5.3),(1.55,-.9),(3.65,3.1),(3.65,5.25),(1.5,3.7),(0,4.75),(-1.5,3.7),(-3.65,5.25),(-3.65,3.1),(-1.55,-.9)]),g.fill()));p.brass((d>-.2).astype(np.float32),k=2.2,tint='f0c274' if not lit else 'fff0c8',rough=.17,wear=.12);u=np.abs(p.X)/3.65;p.z=np.clip(d/.35,0,1)*.5+2.2*np.clip(1-np.abs(p.X)/(1.9+.35*np.clip(p.Y+1,0,6)),0,1);q=done(p,d,.5);return q
# ---- pins
def pearl(p,d,rad,seed=8,cx=0,cy=0,base=1.2):cab(p,d,rad,PEARL,seed=seed,h=.58,base=base,cx=cx,cy=cy,sheen=.62,hot=1.05)
def pin():
    p=P2(-4.9,4.9,-4.9,4.9,r=30);d=4.9-np.hypot(p.X,p.Y);p.put(np.ones_like(d),hexl('0c0705')*np.ones((1,1,3),np.float32),.6);p.z=np.clip(d/.4,0,1)*.6;bezel(p,d,.35,1.25,h=1.0,base=.6);pearl(p,d-1.25,3.65);return done(p,d)
def frame(x0,y0,w,h,c,b,mid,r=R):
    """the player's own marker: a brass frame with cut corners around a piece of mother-of-pearl"""
    p=P2(x0,x0+w,y0,y0+h,r=r);O=[(x-p.ox,y-p.oy) for x,y in octagon(x0,y0,w,h,c)];d=poly_field(p,O)[0];p.put(np.ones_like(d),hexl('120a06')*np.ones((1,1,3),np.float32),.55);p.z=np.clip(d/.3,0,1)*.5;e=b*.13;bezel(p,d,e,b-e,h=b*.62,base=.5);cx,cy=x0+w/2,y0+h/2
    if mid[0]=='bead':m=mid[1]+.35-np.hypot(p.X-cx,p.Y-cy);pearl(p,m-.35,mid[1],cx=cx,cy=cy,base=.6)
    else:
        s=mid[1];q=poly_field(p,[(x-p.ox,y-p.oy) for x,y in octagon(cx-s/2,cy-s/2,s,s,s*.17)])[0];m=q+.0;bezel(p,q,.25,1.25,h=.9,base=.5);cab(p,q-1.25,4.2,PEARL,seed=8,h=.30,base=1.0,cx=cx,cy=cy,sheen=.7)
    q=done(p,d);q.alpha=np.maximum(cutline(np.minimum(d,b-d),p),cutline(m,p));return q
def enemy():
    """a garnet, pointed at what it warns of"""
    p=P2(-4.6,4.75,-3.15,9.25,r=30);c=.07
    def o(g):g.move_to(c,-3.15);g.curve_to(1.7,-1.4,4.0,.4,4.72,1.5);g.curve_to(4.9,4.6,4.2,7.4,2.9,8.7);g.curve_to(1.6,9.4,-1.5,9.4,-2.8,8.7);g.curve_to(-4.1,7.4,-4.7,4.6,-4.57,1.5);g.curve_to(-3.9,.4,-1.6,-1.4,c,-3.15);g.close_path();g.fill()
    d=p.field(o);p.put(np.ones_like(d),hexl('0c0504')*np.ones((1,1,3),np.float32),.6);p.z=np.clip(d/.4,0,1)*.6;bezel(p,d,.35,.95,h=.7,base=.6);cab(p,d-.95,3.6,FIRE,seed=6,h=.62,base=.8,cx=c,cy=3.2,hot=1.25,sheen=.16,ext=5.5,vein=.2);return done(p,d)
def chevron():
    p=P2(-6.15,6.15,-3.3,3.25,r=30)
    def o(g):g.set_line_width(2.4);g.set_line_cap(1);g.set_line_join(0);g.move_to(-5.05,-2.2);g.line_to(0,2.0);g.line_to(5.05,-2.2);g.stroke()
    d=p.field(o);p.brass((d>-.2).astype(np.float32),k=2.2,tint='ffe2b0',rough=.18,wear=.12);p.z=np.clip(d/1.0,0,1)*1.35;return done(p,d,.5)
# ---- grenade and mine
IV=('a5834f','f6dfb2','fffbee')
def egg(g):g.save();g.translate(0,2.9);g.scale(10.3,10.6);g.arc(0,0,1,0,7);g.restore();g.fill()
def grenade(tone,shift=(0,0),seed=1,hot=1.):
    """a smooth body in enamel with two turned grooves, brass head, lever and pin"""
    X0,Y0=shift;b=(-11.9+X0,11.85+X0,-15.55+Y0,15.55+Y0);p=P2(*b)
    at=lambda f:(lambda g:(g.save(),g.translate(X0,Y0),f(g),g.restore()))
    body=p.field(at(egg));foot=p.field(at(lambda g:(poly(g,[(-4.9,11.6),(4.9,11.6),(4.6,15.55),(-4.6,15.55)]),g.fill())))
    head=p.field(at(lambda g:(poly(g,[(-3.6,-6.2),(4.1,-6.2),(4.1,-10.2),(7.0,-10.2),(7.0,-14.2),(5.8,-15.55),(-1.6,-15.55),(-3.2,-14.2)]),g.fill())))
    lever=p.field(at(lambda g:(g.set_line_width(2.5),g.set_line_cap(1),g.set_line_join(1),g.move_to(-1.0,-13.9),g.line_to(-3.2,-13.4),g.line_to(-10.4,-4.0),g.line_to(-10.4,8.6),g.stroke())))
    x,y=p.X-X0,p.Y-Y0;t=np.clip(body/8.,0,1);p.put(np.ones_like(body),hexl('140b07')*np.ones((1,1,3),np.float32),.5)
    for f,z0 in((foot,2.2),(head,3.4)):
        m=(f>0).astype(np.float32);p.z=np.where(f>0,z0*np.sqrt(np.clip(1-(1-np.clip(f/1.8,0,1))**2,0,1)),p.z);p.brass(m,k=2.2,ou=120,tint='dcae62',rough=.18,wear=.12)
    gap=.75;m=body>0;cab(p,np.where(m,body,0),8.4,tone,seed=seed,h=.80,base=1.4,cx=X0,cy=Y0+3,hot=hot,sheen=.22,ext=11.,vein=.12 if tone is RED else .4)
    ring=np.zeros_like(body)
    for yy in(-1.3,6.5):
        bow=yy+1.7*(1-np.clip(x/10.3,-1,1)**2);ring=np.maximum(ring,np.clip((.72-np.abs(y-bow))*p.R*.6+.5,0,1))
    ring=ring*(body>0);k=ring[...,None];p.col=(p.col*(1-k)+hexl('1a0f08')*k).astype(np.float32);p.z-=ring*.9;p.coat=np.where(ring>.5,.3,p.coat);p.rough=np.where(ring>.5,.45,p.rough)
    # a dark seam keeps the lever apart from the body
    o=lever>-.8;p.z=np.where(o&(lever<=0),.2,p.z);p.col=np.where((o&(lever<=0))[...,None],hexl('140b07'),p.col).astype(np.float32);p.coat=np.where(o,0,p.coat);p.metal=np.where(o,0,p.metal)
    lm=(lever>0).astype(np.float32);p.z=np.where(lever>0,4.6+1.2*np.sqrt(np.clip(1-(1-np.clip(lever/1.2,0,1))**2,0,1)),p.z);p.brass(lm,k=2.2,ou=20,tint='e6ba70',rough=.17,wear=.12)
    al=np.maximum.reduce([body,foot,head,lever]);cutout=(o&(lever<=0)&(body<=0)&(head<=0));q=done(p,al,.6);q.sil=al;return q
def turned(p,cx,cy,prof,roll=45.,tilt=60.,n=900):
    """a body turned on the lathe, seen at an angle: for every pixel the height of its surface and the place on its profile.
    prof: (height along the axis, radius)"""
    f,ps=math.radians(tilt),math.radians(roll);X=p.X-cx;Y=p.Y-cy;u=X*math.cos(ps)+Y*math.sin(ps);v=X*math.sin(ps)-Y*math.cos(ps)      # v: along the axis as seen, up and to the right
    hs=np.linspace(prof[0][0],prof[-1][0],n);rs=cv2.GaussianBlur(np.interp(hs,[q[0] for q in prof],[q[1] for q in prof])[None],(0,0),n/110.,borderType=cv2.BORDER_REPLICATE)[0];z=np.full_like(p.z,-99.);at=np.full_like(p.z,-99.);sil=np.full_like(p.z,-9.)
    for h,r in zip(hs,rs):
        w=(v-h*math.sin(f))/math.cos(f);q=r-np.sqrt(u*u+w*w);k=q>=0;d=h*math.cos(f)-w*math.sin(f);g=k&(d>z);z[g]=d[g];at[g]=h;sil=np.maximum(sil,q)
    return z,at,sil
MINE=[(-3.0,13.6),(-2.7,14.3),(-2.2,14.6),(1.4,14.6),(1.7,13.7),(2.5,13.6),(2.8,14.3),(3.8,14.1),(5.4,13.2),(7.0,11.4),(8.2,9.0),(8.6,7.2),(9.1,6.9),(9.6,6.9),(9.9,7.3),(11.9,7.1),(12.9,6.1),(13.6,4.0),(13.9,1.6),(14.0,.0)]
def mine(tone,seed=1,hot=1.):
    """a turned puck lying at an angle: brass foot, a dome of enamel, a brass button"""
    k_=.955;p=P2(0,28.25,0,28.25);z,h,sil=turned(p,11.55,16.75,[(a*k_,b*k_) for a,b in MINE],tilt=63.);h=h/k_;on=z>-90;z=np.where(on,z,z[on].min()-1.5);p.put(np.ones_like(z),hexl('140b07')*np.ones((1,1,3),np.float32),.5)
    en=(on&(h>2.6)&(h<8.5)).astype(np.float32);br=(on&((h<1.55)|(h>9.7))).astype(np.float32)
    lamp=((p.X-14.1)*.35+(p.Y-14.1)*.75)/14.;col=stonecol(p,.52+.34*lamp,tone,seed,np.ones_like(z),.12 if tone is RED else .45);p.put(blur(en,.5),(col*hot).astype(np.float32),.08,0,1.);p.brass(blur(br,.5),k=2.2,ou=70,tint='f2ca80',rough=.19,wear=.12)
    dk=1-np.clip(en+br,0,1);p.z=blur(z,1.2)*.85-(on&(dk>.5))*.5;q=done(p,blur(on.astype(np.float32),1.)*2-1,.5);q.alpha=blur(on.astype(np.float32),.8);return q
def smoky():
    p=P2(*B1);d=poly_field(p,[(x-p.ox,y-p.oy) for x,y in hexa(*C,12.6)])[0];walnut(p,d,3);e=poly_field(p,[(x-p.ox,y-p.oy) for x,y in hexa(*C,10.05)])[0];p.z=np.where(e>0,.8,p.z);bezel(p,e,0,1.35,tint='8b867a');cut(p,*C,8.55,SMOKE,seed=2,hot=.9,sheen=.12);return done(p,d)
A2=dict(ssr=2,stage=(470,-200,1300))
BRIGHT={'55':1.45,'24':1.25}
SETS={'1':ground,'14':lambda:ground(True),'2':gem,'9':lambda:gem(1),'10':lambda:gem(2),'7':core,'3':lambda:wire((-9.65,9.6,-8.5,8.55),9.6,1.0,LIT),'5':lambda:wire((-10,9.95,-8.85,8.85),9.98,1.5,LIT),
 '16':door,'17':lambda:door(1),'50':compassdoor,'57':horizon,'41':smoky,'28':pendant,'30':globe,'30l':lambda:globe(1),'36':lambda:globe(2),'32':ship,'34':lambda:wire((-8.05,8.1,-8.05,8.05),8.05,1.1,LIT,(.02,0),True),'38':lambda:wire((-8.55,8.6,-8.55,8.55),8.55,1.7,LIT,(.02,0),True,'ffe6b4'),
 '23':pin,'24':lambda:wire((-12.2,11.7,-10.95,10.15),12.0,.95,None,(-.25,-.4),False,'f2cd8c'),'45':lambda:frame(-6.4,-24.0,12.8,12.95,2.3,2.0,('bead',2.1),30),'61':lambda:frame(-14.5,-14.5,29.,29.,4.6,3.2,('tile',15.6),16),'48':enemy,'55':chevron,
 '1379':lambda:grenade(IV,(-1.52,-.9),2),'1380':lambda:grenade(RED,(0,0),6,1.2),'1376':lambda:mine(IV,2),'1377':lambda:mine(RED,6,1.2)}
if __name__=='__main__':
    w=list(SETS) if sys.argv[1]=='all' else sys.argv[1].split(',');spp=int(sys.argv[2]);import os;os.makedirs('out/mk',exist_ok=True)
    for k in w:
        p=SETS[k]();o=render(p,'mk'+k,scale=10,spp=spp,save=False,exposure=BRIGHT.get(k,1.),**A2);np.savez_compressed('out/mk/%s.npz'%k,im=(np.clip(o,0,1)*255+.5).astype(np.uint8),box=np.array([p.ox,p.oy,p.W,p.H]))
        cv2.imwrite('out/mk/%s.png'%k,cv2.cvtColor((np.clip(o,0,1)*255+.5).astype(np.uint8),cv2.COLOR_RGBA2BGRA))
