"""Hearthlight's own badge: a turned brass medallion, dark enamel, an amber flame in a brass setting. The light inside the amber moves.
python3 badge.py render|frames"""
import sys
from forge import *;from ornament import *
from craft import amber
S=142.;C=S/2;A=dict(ssr=2,scale=256/142,stage=(520,-260,1300))
def flame(g):
    """one tall tongue that leans and two lower ones, drawn round the middle of the coin"""
    g.translate(C,C+3.);g.scale(.99,.99)
    g.move_to(9.5,-48)
    g.curve_to(7.5,-35,12.5,-27.5,17.5,-19);g.curve_to(20.5,-14,21.5,-9.5,21,-4.5)
    g.curve_to(24,-7.5,25.6,-12,25.4,-17.5)
    g.curve_to(32,-9,34.5,2,32.5,13);g.curve_to(29.5,29.5,16.5,39.5,0.5,39.5)
    g.curve_to(-15.5,39.5,-29,29.5,-31,14);g.curve_to(-32.5,2,-27.5,-7,-22.5,-14)
    g.curve_to(-19.5,-18.2,-18,-22,-18.6,-27);g.curve_to(-13.2,-22.6,-11,-17,-11.6,-10.5)
    g.curve_to(-3.5,-18,-4.5,-35,9.5,-48);g.close_path();g.fill()
def coin(R=5,lit=False):
    p=Piece(S,S,R,21);X=p.x-C;Y=p.y-C;r=np.hypot(X,Y);d=68.6-r
    # enamel, poured a little deeper in the middle
    n=p.noise(34,3,4)-.5;f=p.noise(5,9,3)-.5;p.put(np.ones_like(r),(hexl('14303a')*np.exp(n*.85+f*.12)[...,None]).astype(np.float32),.16,0,1.);p.z=-1.9-2.0*np.sqrt(np.clip(1-(r/60.)**2,0,1))+n*.25
    z=profile(d,[(0,-2.8,0),(.4,.3,'l'),(1.5,1.7,'q'),(2.3,1.7,'l'),(2.8,.8,'o'),(3.4,1.0,'l'),(5.6,3.2,'q'),(7.0,3.1,'l'),(9.4,.9,'o'),(9.8,.5,'l'),(10.6,1.3,'q'),(11.3,1.2,'l'),(12.1,-1.6,'c')])
    p.z=np.where(d<12.1,z,p.z);p.brass((d<11.9).astype(np.float32),k=5,ou=210,ov=90,tint='d6aa60',rough=.20,wear=.4);p.z+=((p.noise(9,91,2)-.5)*.16+(p.noise(28,92,2)-.5)*.2)*(d<11.9)
    # the flame: wire, then glass
    m=p.mask(flame);ins=(m>.5).astype(np.uint8);t=cv2.distanceTransform(ins,cv2.DIST_L2,5)/R-cv2.distanceTransform(1-ins,cv2.DIST_L2,5)/R;t=blur(t,.35*R);w0,w1=-1.6,.55
    amber(p,np.maximum(t-w1,0),(t>w1).astype(np.float32),10.5,4.2,seed=4,tone=('2a0c02','8f3d08','e8952c'),lamp=(.40,.55));p.z=np.where(t>w1,p.z-1.4,p.z)
    u=(t-w0)/(w1-w0);wire=(t>w0)&(t<=w1);p.z=np.where(wire,1.75*np.sqrt(np.clip(1-(2*u-1)**2,0,1))-.7,p.z);p.brass(wire.astype(np.float32),k=8,ou=33,tint='e2b86e',rough=.17,wear=.25)
    sh=np.exp(-np.maximum(-t-1.6,0)/2.2)*(t<w0);p.col*=(1-.5*sh)[...,None];rs=np.exp(-np.maximum(d-12.1,0)/3.)*(d>=12.1);p.col*=(1-.5*rs)[...,None]
    c0=p.col.copy();p.patina(r=.9,amt=.85);br=((d<11.9)|wire)[...,None].astype(np.float32);p.col=p.col*br+c0*(1-br);p.coat=np.where(br[...,0]>0,p.coat,1.)
    p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);p.t=t;p.d=d;return p
if __name__=='__main__':
    if 'render' in sys.argv:
        p=coin();o=render(p,'out/badge.png',spp=int(sys.argv[2]) if len(sys.argv)>2 else 96,**A);np.savez_compressed('out/badge.npz',t=cv2.resize(p.t,(256,256),interpolation=cv2.INTER_AREA),d=cv2.resize(p.d,(256,256),interpolation=cv2.INTER_AREA),z=cv2.resize(p.z,(256,256),interpolation=cv2.INTER_AREA))

def waves(seed,n=26,k=.085):
    """noise that repeats exactly after one turn"""
    r=np.random.default_rng(seed);a=r.uniform(0,2*math.pi,n);q=r.uniform(.35,1.,n)*k;ph=r.uniform(0,2*math.pi,n);m=r.integers(1,4,n);w=r.uniform(.5,1,n)/math.sqrt(n/3)
    return lambda x,y,t:sum(wi*np.sin(q_i*2*math.pi*(x*math.cos(ai)*1.5+y*math.sin(ai))+pi+2*math.pi*t*(mi if math.sin(ai)>0 else -mi)) for ai,q_i,pi,mi,wi in zip(a,q,ph,m,w))
def frames(N=45,G=84):
    o=cv2.imread('out/badge.png',-1)[...,[2,1,0,3]].astype(np.float32)/255;B=lin(o[...,:3]);al=o[...,3];z=np.load('out/badge.npz');t,d=z['t'],z['d'];w0,w1=-1.6,.55
    glass=smooth(w1-.1,w1+.7,t);wire=smooth(w0-.5,w0+.2,t)*(1-smooth(w1-.1,w1+.6,t));rim=1-smooth(11.6,12.6,d)
    L=B.mean(2);lo=cv2.GaussianBlur(L,(0,0),9);vein=np.clip(L/np.maximum(lo,1e-3),.4,1.6)
    sat=B.min(2)/np.maximum(B.max(2),1e-3);spec=smooth(.46,.72,sat)*glass*smooth(.10,.4,B.max(2))           # the lamp's reflection is whiter than the stone
    # what stays: the metal, and the stone with its light turned down
    base=B.copy();base=base*(1-.45*glass[...,None]);
    top=np.dstack([B,np.maximum(wire,rim)*1.]);dark=np.clip(1-vein,0,1)*.50*glass;light=np.clip(vein-1,0,1)*.0
    tc=B*np.maximum(wire,rim)[...,None];ta=np.maximum(wire,rim)
    tc=tc+hexl('7a2c06')*(dark*(1-ta))[...,None];ta=ta+dark*(1-ta);s_=spec*.85*(1-np.maximum(wire,rim));tc=tc*(1-s_)[...,None]+np.array([1.,.93,.80])*s_[...,None];ta=ta*(1-s_)+s_
    top=np.dstack([srgb(tc/np.maximum(ta,1e-3)[...,None]),ta*np.where(rim>0,al,1)])
    save=lambda n,a:cv2.imwrite(n,cv2.cvtColor((np.clip(a,0,1)*255+.5).astype(np.uint8),cv2.COLOR_RGBA2BGRA))
    save('out/badge_base.png',np.dstack([srgb(base),al]));save('out/badge_top.png',top)
    y,x=np.mgrid[0:256,0:256].astype(np.float32);x=(x+.5)*S/256-C;y=(y+.5)*S/256-C-3.;v=np.clip((39.5-y)/87.5,0,1);n1,n2,n3=waves(3,k=.030),waves(8,k=.055),waves(13,k=.02)
    thick=smooth(0,7.,t-w1);out=(~(t>w0)).astype(np.uint8);dist=np.maximum(-(t-w0),0);D=[]
    for i in range(N):
        T=i/N;F=1+.10*math.sin(2*math.pi*T*2+.4)+.07*math.sin(2*math.pi*T*5+1.9)+.05*math.sin(2*math.pi*T*7+.2)
        ax=9.5*smooth(.35,1.,v)+3.4*n1(x*.25,y,T)*smooth(.10,.8,v);hw=17.*(1-v)**.62+2.5
        core=np.exp(-((x-ax)/hw)**2)*(1-smooth(.30,1.02,v+.10*n1(x,y*.6,T)))**.8;side=np.exp(-((v-.10)/.33)**2)*.55
        k=np.clip((core*1.05+side*(1-core)*.9)*(1+.34*n2(x,y,T))*F,0,1.5)*(.25+.75*thick)
        e=np.clip(k,0,1.45);c=np.array([1.0,.22,.018])*(e**1.0)[...,None]*.95+np.array([.22,.62,.12])*(np.clip(e-.22,0,2)**1.35)[...,None]+np.array([0,.10,.42])*(np.clip(e-.72,0,2)**1.6)[...,None]
        a=np.clip(e*1.25,0,.97)*glass
        # light on the enamel round it, nearer the foot where the fire is hottest
        h=np.exp(-dist/8.5)*(1-glass)*(1-rim)*F*(.60+.40*np.clip(1-v,0,1))*.46*(1+.18*n3(x,y,T));hc=np.array([.95,.36,.085])
        aa=a+h*(1-a);cc=(np.clip(c,0,1)*a[...,None]+hc*(h*(1-a))[...,None])/np.maximum(aa,1e-3)[...,None]
        q=np.dstack([cc*aa[...,None],aa]).astype(np.float32);q=cv2.resize(q,(G,G),interpolation=cv2.INTER_AREA);q[...,:3]=srgb(q[...,:3]/np.maximum(q[...,3:],1e-3));D.append((np.clip(q,0,1)*255+.5).astype(np.uint8))
    np.savez_compressed('out/badge_glow.npz',g=np.array(D))
if __name__=='__main__' and 'frames' in sys.argv:frames()
def look(i,scale=1.,bg=(40,34,30)):
    """one frame the way the game stacks it"""
    r=lambda n:cv2.imread(n,-1)[...,[2,1,0,3]].astype(np.float32)/255;b,t=r('out/badge_base.png'),r('out/badge_top.png');g=cv2.resize(np.load('out/badge_glow.npz')['g'][i].astype(np.float32)/255,(256,256),interpolation=cv2.INTER_LINEAR);o=np.ones((256,256,3),np.float32)*np.array(bg,np.float32)/255
    for l in(b,g,t):o=o*(1-l[...,3:])+l[...,:3]*l[...,3:]
    return cv2.resize((np.clip(o,0,1)*255).astype(np.uint8)[...,::-1],None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC)
