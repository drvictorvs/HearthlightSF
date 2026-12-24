"""2.7: the small working parts done as jewellery. Amber in a brass setting, gold leaf laid by hand, turned brass and glass."""
import sys
from forge import *;from ornament import *
import masters
A=dict(ssr=2,stage=(470,-200,1300))
def stone_tex(p,k,ou,ov,rot=.4):
    """onyx bands and marble veins from the scans, as two fields around zero"""
    o=tex('onyx_color').mean(2);m=tex('marble').mean(2);c,s=math.cos(rot),math.sin(rot);u=p.x*k;v=p.y*k;w=(p.noise(11,71,3)-.5)*k*5
    a=p.sample(o,u*c-v*s+ou+w,u*s+v*c+ov+w);b=p.sample(m,u*.6+ou*.7,v*.6+ov*1.3+w*.5);return np.clip((a-a.mean())/a.std(),-2.2,2.2),np.clip((b-b.mean())/b.std(),-1,3)
def amber(p,t,m,wide,rise,seed=0,tone=('240a02','96420a','f3a83a'),lamp=(.62,.78),hot=1.):
    """a polished piece of amber: t distance from its edge, wide = how far the shoulder reaches in"""
    q=np.clip(t/wide,0,1);z=np.sqrt(np.clip(1-(1-q)**2,0,1))*rise;a,b=stone_tex(p,26,300+211*seed,90+77*seed)
    W,H=p.W,p.H;g=((p.x-W/2)/W*lamp[0]+(p.y-H/2)/H*lamp[1])            # light enters at the upper left and gathers at the far side
    body=.46+.62*g+.13*a+.10*(p.noise(9,seed+3,3)-.5)*2;deep=smooth(0,1,q);k=np.clip(body*(.34+.66*deep)+.22*np.exp(-((q-.42)/.20)**2)*np.clip(g*2.2,0,1),0,1.25)
    c0,c1,c2=(hexl(x) for x in tone);e=k[...,None];col=np.where(e<.5,c0+(c1-c0)*np.clip(e/.5,0,1),c1+(c2-c1)*np.clip((e-.5)/.62,0,1.15)).astype(np.float32)
    v=np.clip((b-2.0)*.35,0,.5)*deep;col=col*(1-.34*v[...,None])+hexl('ffd98a')*(.20*v)[...,None]
    r=np.random.default_rng(seed+5);bub=np.zeros_like(p.z)
    for _ in range(5):
        x,y=r.uniform(.2,.8)*W,r.uniform(.25,.8)*H;s=r.uniform(.22,.5);d=np.hypot(p.x-x,p.y-y);bub=np.maximum(bub,np.exp(-((d-s)/.16)**2)*.5)
    col=col*(1+bub*deep)[...,None]
    p.put(m,col*hot,.10,0,1.);p.z=np.where(m>0,z+(p.noise(7,seed+31,2)-.5)*.10,p.z)
def setting(p,d,a,b,h,**k):
    """a rubbed-over brass bezel between distances a and b"""
    m=((d>=a)&(d<b)).astype(np.float32);u=(d-a)/(b-a);p.z=np.where(m>0,h*np.sqrt(np.clip(1-(2*u-1)**2,0,1))+.1,p.z);p.brass(m,k=9,tint=k.get('tint','d9ae66'),rough=.20,wear=.3,ou=k.get('ou',0))
def capstone(R=18):
    """fills the window of a one-letter key cap (38 x 36)"""
    p=Piece(38,36,R,5);d,idx,run,ln=poly_field(p,octagon(3.55,3.55,38-7.1,36-7.1,2.95));p.put(np.ones_like(d),hexl('0c0603')*np.ones((1,1,3),np.float32),.7);p.z[:]=-.7
    amber(p,d-1.15,(d>1.15).astype(np.float32),9.5,3.6,seed=1);setting(p,d,.05,1.2,.85)
    p.z+=.0;sh=np.exp(-np.maximum(d-1.2,0)/.8)*(d>1.2);p.col*=(1-.6*sh)[...,None];p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);return p
def leaf(W=320,H=83,R=5):
    """the parchment button with gold leaf laid over its field: sheets that overlap, burnished, thin where the red ground shows"""
    p=masters.survey(W,H,R);O=octagon(.6,.6,W-1.2,H-1.2,8);d,idx,run,ln=poly_field(p,O);m=smooth(8.0,8.5,d);r=np.random.default_rng(12)
    wx=(p.noise(17,61,4)-.5)*3.2+(p.noise(3.5,62,3)-.5)*1.3;wy=(p.noise(17,63,4)-.5)*3.2+(p.noise(3.5,64,3)-.5)*1.3
    z=np.zeros_like(d);lap=np.zeros_like(d);tone=np.zeros_like(d);x=-14.;i=0;top=np.zeros_like(d)
    rows=[(-10,H*.56),(H*.47,H+12)]
    for j,(y0,y1) in enumerate(rows):
        x=-14.-17*j
        while x<W+10:
            w=r.uniform(39,47);a=r.uniform(-.035,.035);X=p.x+wx-(x);Y=p.y+wy-y0;X=X+Y*a
            e=np.minimum(np.minimum(X,w-X),np.minimum(Y,(y1-y0)-Y));ins=smooth(0,.22,e);edge=np.exp(-np.maximum(e,0)/.55)*(e>0)
            z=np.where(e>0,np.maximum(z,0)+.10*ins,z);lap=lap*(1-ins*.85)+edge;tone=np.where(e>0,r.uniform(-.13,.13),tone);x+=w-r.uniform(4,7);i+=1
    cl=p.noise(44,11,3)-.5;fold=np.clip(1-np.abs(p.noise(13,14,2)-.5)/.016,0,1)*smooth(.66,.80,p.noise(34,15,2));st=p.noise(2.0,12,3,ax=.35,ay=1.)-.5
    rub=smooth(.62,.86,p.noise(5.5,16,4)*.62+p.noise(52,17,2)*.38+.16*np.clip(lap,0,1)+.10*np.exp(-np.maximum(d-8.4,0)/2.2))
    au=hexl('f0b553')*np.exp(cl*.22+tone+st*.06-.20*np.clip(lap,0,1))[...,None];bole=hexl('7d2c12')*np.exp(st*.3)[...,None];c=au*(1-rub[...,None]*.88)+bole*rub[...,None]*.88
    def ink(g):
        o=octagon(11.4,11.4,W-22.8,H-22.8,4);g.set_line_width(.7);g.move_to(*o[0]);[g.line_to(*q) for q in o[1:]];g.close_path();g.stroke();compass(g,72,H/2,15.5,1.1)
    t=p.mask(ink);mm=m*(1-.92*t)
    p.col=p.col*(1-m[...,None])+c.astype(np.float32)*m[...,None];p.rough=p.rough*(1-m)+np.clip(.30+st*.10+cl*.16+rub*.4+np.clip(lap,0,1)*.08,.16,.8)*m;p.metal=p.metal*(1-m)+(1-rub*.9)*.98*m;p.coat*=1-m
    p.col=p.col*(1-t[...,None])+hexl('3f1c0a')*t[...,None];p.metal*=1-t;p.rough=p.rough*(1-t)+.6*t
    # the ground under the leaf is never quite flat; that is what makes gold come alive
    dome=2.6*np.sqrt(np.clip(1-(1-np.clip((d-8.4)/30,0,1))**2,0,1))
    p.z=np.where(d>8.3,p.z+(dome+(p.noise(30,21,2)-.5)*2.7+(p.noise(9,22,2)-.5)*.55+z*.9+fold*.07+st*.03-rub*.05)*m-t*.24,p.z);return p
# ---- the persuasion button's bezel: brass, a channel of dark enamel, brass. Lit: the channel holds amber
BZ=[(0,-1.4,0),(.22,.3,'l'),(1.0,1.75,'q'),(1.55,1.70,'l'),(2.15,.55,'o'),(2.3,-.9,'l')]
def channel(p,d,run,lit,seed=0,wide=7.2):
    """d: distance inwards from the outer edge"""
    a0,a1=2.3,5.5;z=profile(d,BZ+[(a1,-.9,'l'),(a1+.12,.55,'l'),(6.05,1.35,'q'),(6.35,1.35,'l'),(6.9,.2,'o'),(wide,-1.0,'c')]);p.z=z
    p.put(np.ones_like(d),hexl('120b08')*np.ones((1,1,3),np.float32),.6);en=((d>a0)&(d<a1)).astype(np.float32)
    if lit:
        t=np.minimum(d-a0,a1-d);amber(p,t+.05,en,1.62,1.95,seed=seed,tone=('6a2a04','ea9420','ffe8a0'),lamp=(.24,.34),hot=1.25);p.z=np.where(en>0,p.z-.9,p.z)
    else:
        n=p.noise(8,seed+4,3)-.5;p.put(en,(hexl('3a1210')*np.exp(n*.9)[...,None]).astype(np.float32),.16,0,1.);t=np.minimum(d-a0,a1-d);p.z=np.where(en>0,-.95-.55*np.sqrt(np.clip(t/1.6,0,1)),p.z)
    p.brass(((d<2.22)|(d>a1+.03)).astype(np.float32),k=9,ou=77,ov=31,tint='d6aa60',rough=.20,wear=.38)
def dents(p,k=1.):
    """tool marks: soft, irregular, far apart"""
    p.z+=((p.noise(5.5,91,2)-.5)*.16+(p.noise(17,92,2)-.5)*.22)*k
def bezel(lit,S=38.,R=14):
    p=Piece(S,S,R,8);d,idx,run,ln=poly_field(p,octagon(.02,.02,S-.04,S-.04,4.6));channel(p,d,run,lit,3);dents(p)
    if lit:pass
    p.patina(r=.5,amt=.85);p.alpha=(np.clip(d*R+.5,0,1)*np.clip((7.2-d)*R+.5,0,1)).astype(np.float32);p.d=d;return p
def hoop(lit,D=45.5,R=12,wide=5.6):
    """the round one, for a controller"""
    p=Piece(D,D,R,9);X=p.x-D/2;Y=p.y-D/2;r=np.hypot(X,Y);d=(D/2-.03-r)*(7.2/wide);channel(p,d,np.arctan2(Y,X)*r,lit,6);p.z*=wide/7.2;dents(p);p.patina(r=.5,amt=.85);p.alpha=(np.clip((D/2-.03-r)*R+.5,0,1)*np.clip((wide-(D/2-.03-r))*R+.5,0,1)).astype(np.float32);return p
def halo(R=16,D=30.,inner=12.1):
    """amber ring with brass wires, for holding a round controller button"""
    p=Piece(D,D,R,10);r=np.hypot(p.x-D/2,p.y-D/2);w=D/2-inner;d=D/2-r;p.put(np.ones_like(r),hexl('0c0603')*np.ones((1,1,3),np.float32),.7);p.z[:]=-1
    m=((d>.45)&(d<w-.45)).astype(np.float32);t=np.minimum(d-.45,w-.45-d);amber(p,t,m,(w-.9)/2,1.0,seed=7,tone=('6a2a04','ea9420','ffe8a0'),lamp=(.24,.34),hot=1.25)
    for a,b in((.0,.5),(w-.5,w)):setting(p,d,a,b,.55)
    p.alpha=(np.clip(d*R+.5,0,1)*np.clip((w-d)*R+.5,0,1)).astype(np.float32);return p
# ---- glass over the game's own colour: the same piece photographed over white and over black gives the sheet that goes on top
def twin(make,scale,spp,**k):
    o=[]
    for c in(1.,0.):q=make(c);o.append(render(q,'',scale=scale,spp=spp,save=False,**{**A,**k}))
    w,b=o[0][...,:3],o[1][...,:3];m=np.clip((w-b).mean(2),0,1);return b,m,o[0][...,3]
def overlay(b,m,al,own=None):
    """colour and cover so that  colour*cover + fill*(1-cover) = b + fill*m"""
    a=np.clip(1-m,0,1);c=np.clip(b/np.maximum(a,1e-3)[...,None],0,1)
    return np.dstack([c,a*al])
def rod(h,b,white,L=360,R=None,seed=0):
    """a glass rod filled with something, held by brass lips along its sides and a turned ferrule at each end"""
    e=min(4.2,max(1.6,h*.36));bx=b+e;W=L+2*bx;H=h+2*b;R=R or max(8,min(16,int(96/H*1.6)));p=Piece(W,H,R,40+int(h)+seed)
    vy=p.y-b;f=np.clip(vy/h,0,1);n=2*f-1;ins=(vy>0)&(vy<h);r=h/2;wob=1+(p.noise(26,5,2)-.5)*.10
    zr=np.sqrt(np.clip(1-n*n,0,1))*r*.80*wob+(p.noise(9,6,2,ay=.4)-.5)*.10*min(1,h/12);p.z=np.where(ins,zr-.50*r,-1.)
    a_,b_=stone_tex(p,min(26,150/h),130+seed*97,40+seed*51,.35);cloud=(p.noise(h*1.9,8+seed,3,ax=.55)-.5)*2;d_=1-np.clip(-(.11*a_+.30*cloud),0,.50)*(.35+.65*(1-np.abs(n)));d_*=1-.18*np.clip((b_-1.5)*.4,0,1)
    glow=.74+.26*np.exp(-((n-.42)/.30)**2)                       # the light that went in at the top comes out at the foot
    g=np.where(ins,white*d_*glow*(1-.78*np.abs(n)**3.2),0);p.put(np.ones_like(g),(np.repeat(g[...,None],3,2)).astype(np.float32),.14,0,1.)
    # lips
    q=np.where(vy<0,-vy,np.where(vy>h,vy-h,0));lip=(vy<=0)|(vy>=h);t=np.clip(1-q/b,0,1)*b            # 0 outside .. b at the slot
    p.z=np.where(lip,profile(t,[(0,-1.4,0),(.08*b,.2,'l'),(.36*b,b*.44,'q'),(.60*b,b*.42,'l'),(.74*b,b*.16,'o'),(.80*b,b*.26,'l'),(.92*b,b*.24,'q'),(b,-.6,'c')]),p.z)
    # ferrules: a turned cap with a bead, a neck and a flange
    x=np.minimum(p.x,W-p.x);fe=x<bx+.35;yy=2*p.y/H-1;s=[(0,-1.5,0),(.05*bx,.3,'l'),(.26*bx,.80,'q'),(.34*bx,.62,'o'),(.42*bx,.62,'l'),(.60*bx,1.,'q'),(.78*bx,1.,'l'),(.92*bx,.80,'o'),(bx+.35,.78,'l')]
    # rounded at the outer corners, like a small end cap
    cr=min(bx*.72,H*.30);cx=np.maximum(cr-x,0);cy=np.maximum(np.abs(p.y-H/2)-(H/2-cr),0);k=cr-np.hypot(cx,cy);ed=np.minimum(k,np.minimum(x+1e-3,H/2-np.abs(p.y-H/2)))
    top=(r*.62+b*.30)*np.sqrt(np.clip(1-(yy*.93)**2,0,1))+.25;fz=profile(x,s)*top;fz=np.where(ed<.5,fz-(.5-ed)*1.4,fz);p.z=np.where(fe,fz,p.z)
    br=(lip|fe).astype(np.float32);p.brass(br,k=6,ou=77*h,ov=31,tint='d6aa60',rough=.20,wear=.42)
    p.z+=((p.noise(6,91,2)-.5)*.14+(p.noise(20,92,2)-.5)*.2)*br*min(1,b/3)
    # contact shadow of the ferrule and the lips on the glass
    sh=np.exp(-np.clip(x-bx-.35,0,None)/(h*.10+.5))*(~fe);p.col*=(1-.55*sh*(1-br))[...,None]
    c0=p.col.copy();p.patina(r=.7,amt=.75);m=br[...,None];p.col=p.col*m+c0*(1-m);p.coat=np.where(br>0,p.coat,1.)
    p.alpha=np.clip(ed*R+.5,0,1).astype(np.float32);p.bx=bx;return p
CLASS={3:(3.,2.2),5:(5.,2.6),12:(12.,3.2),16:(16.,3.6),30:(30.,4.)}
def lozenge(W,H,white,seed=0,R=None):
    """a small enamel lamp in a dark brass seat"""
    R=R or 14;p=Piece(W,H,R,60+seed);c=min(W,H)*.26;d,idx,run,ln=poly_field(p,octagon(.03,.03,W-.06,H-.06,c));sm=min(W,H);bz=min(.62,sm*.13)
    a_,b_=stone_tex(p,20,90+seed*57,310+seed*31);t=d-bz;q=np.clip(t/(sm*.40),0,1);z=np.sqrt(np.clip(1-(1-q)**2,0,1))*sm*.25
    g=white*(1-np.clip(-(.12*a_+.30*(p.noise(sm*1.3,seed,2)-.5)*2),0,.5))*(.30+.70*smooth(0,.55,q))*(.84+.16*np.clip((p.y/H-.3)*1.6,0,1))
    p.put(np.ones_like(d),np.repeat(g[...,None],3,2).astype(np.float32),.12,0,1.);p.z=z;s=d<bz;p.z=np.where(s,.55*sm*.16*np.sin(np.clip(d/bz,0,1)*math.pi)-.1,p.z);p.brass(s.astype(np.float32),k=9,tint='8a5f2c',rough=.3,wear=.5)
    p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);return p
def reactor(R=8):
    """the tray the reactor's glass rods stand in"""
    W,H=326.,42.;p=Piece(W,H,R,77);d,idx,run,ln=poly_field(p,octagon(.05,.05,W-.1,H-.1,4.2));n=p.noise(26,3,4)-.5;f=p.noise(1.7,4,2)-.5
    p.put(np.ones_like(d),(hexl('1a1712')*np.exp(n*.8+f*.35)[...,None]).astype(np.float32),.62,0,.1);p.z=-1.5+n*.3+f*.06
    z=profile(d,[(0,-1.4,0),(.3,.3,'l'),(1.3,1.7,'q'),(1.9,1.65,'l'),(2.4,.9,'o'),(2.7,1.15,'l'),(3.8,1.1,'l'),(4.6,-1.5,'c')]);p.z=np.where(d<4.6,z,p.z);p.brass((d<4.35).astype(np.float32),k=6,ou=140,ov=60,tint='d6aa60',rough=.20,wear=.42);br=(d<4.35);p.z+=((p.noise(6,91,2)-.5)*.14+(p.noise(20,92,2)-.5)*.2)*br
    # a cheek of brass at each end, with one pin
    x=np.minimum(p.x,W-p.x);e=np.minimum(10.6-x,d-4.4);m=(e>0)&(x<10.6);p.z=np.where(m,profile(e,[(0,-1.3,0),(.3,-.1,'l'),(1.1,.55,'q'),(9,.62,'l')]),p.z);p.brass(m.astype(np.float32),k=5,ou=300,tint='c99c55',rough=.24,wear=.5)
    r=np.hypot(x-7.6,p.y-H/2);q=r<1.7;p.z=np.where(q,.6+1.0*np.sqrt(np.clip(1-(r/1.75)**2,0,1)),p.z);p.brass(q.astype(np.float32),k=7,tint='e6c484',rough=.16,wear=.2)
    p.patina(r=1.0,amt=.9);p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);return p
def bead(R=20):
    """the slider's thumb: bone between two brass collars"""
    W,H=20.,8.;p=Piece(W,H,R,78);d,idx,run,ln=poly_field(p,octagon(.03,.03,W-.06,H-.06,1.5));n=2*p.y/H-1;cy=np.sqrt(np.clip(1-(n*.97)**2,0,1));x=np.minimum(p.x,W-p.x)
    a_,b_=stone_tex(p,14,500,900);g=hexl('d9bd8a')*np.exp(a_*.06+(p.noise(3,8,3,ax=.4)-.5)*.35)[...,None];p.put(np.ones_like(d),g.astype(np.float32),.18,0,1.)
    p.z=cy*2.9*(1+.03*np.sin(p.x));c=x<4.2;s_=profile(x,[(0,.55,0),(.9,1.02,'q'),(1.5,.92,'o'),(1.9,.92,'l'),(2.8,1.10,'q'),(3.5,1.06,'l'),(4.2,.90,'c')]);p.z=np.where(c,cy*3.0*s_,p.z);p.brass(c.astype(np.float32),k=8,tint='d9ae66',rough=.18,wear=.35);p.patina(r=.4,amt=.9);p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);return p
def rods(spp,only=None):
    for k,(h,b) in CLASS.items():
        if only and k not in only:continue
        B,m,al=twin(lambda w:rod(h,b,w),4,spp);np.savez_compressed('out/rod%d.npz'%k,b=(B*255).round().astype(np.uint8),m=(m*255).round().astype(np.uint8),al=(al*255).round().astype(np.uint8),bx=b+min(4.2,max(1.6,h*.36)))
def lamps(spp):
    for n,(W,H) in dict(cell=(22.,5.),pip=(6.,24.),bar=(16.,3.4)).items():
        B,m,al=twin(lambda w:lozenge(W,H,w),12,spp);np.savez_compressed('out/lamp_%s.npz'%n,b=(B*255).round().astype(np.uint8),m=(m*255).round().astype(np.uint8),al=(al*255).round().astype(np.uint8))
def paint(npz,col):
    """that piece over one colour (0..255 rgb)"""
    z=np.load(npz);b,m,al=(z[k].astype(np.float32)/255 for k in('b','m','al'));c=np.array(col[:3],np.float32)/255;return np.dstack([np.clip(b+c*m[...,None],0,1),al])
if __name__=='__main__':
    w=sys.argv[1].split(',');spp=int(sys.argv[2]);D='out/'
    if 'cap' in w:render(capstone(),D+'c_cap.png',scale=8,spp=spp,**A)
    if 'leaf' in w:render(leaf(),D+'m_gilt.png',spp=spp,ssr=1.5,stage=A['stage'])
    if 'power' in w:render(leaf(377,63),D+'m_powergilt.png',spp=spp,ssr=1.5,stage=A['stage'])
    if 'bezel' in w:
        for i in(0,1):render(bezel(i),D+'c_bezel%d.png'%i,scale=12,spp=spp,**A)
    if 'hoop' in w:
        for i in(0,1):render(hoop(i),D+'c_hoop%d.png'%i,scale=8,spp=spp,**A)
    if 'reactor' in w:render(reactor(),D+'c_reactor.png',scale=2,spp=spp,**A)
    if 'bead' in w:render(bead(),D+'c_bead.png',scale=8,spp=spp,**A)
    if 'halo' in w:render(halo(),D+'c_halo.png',scale=8,spp=spp,**A)
    if 'rods' in w:rods(spp)
    if 'rod12' in w:rods(spp,(12,5))
    if 'lamps' in w:lamps(spp)
