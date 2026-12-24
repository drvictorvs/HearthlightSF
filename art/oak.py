"""Bullion embroidery: oak sprays as on nineteenth century court and army coats. Padded lobes, a bright cord for the midrib, soft thread."""
from forge import *
class Spray:
    def __init__(s,p):
        s.p=p;s.z=np.full(p.z.shape,-9.,np.float32);s.m=np.zeros_like(p.z);s.t=np.zeros_like(p.z);s.c=np.zeros_like(p.z);s.th=np.zeros_like(p.z)
    def _win(s,x,y,r):
        p=s.p;ox,oy=p.x[0,0],p.y[0,0];i0,i1=max(0,int((x-r-ox)*p.R)),min(p.w,int((x+r-ox)*p.R)+2);j0,j1=max(0,int((y-r-oy)*p.R)),min(p.h,int((y+r-oy)*p.R)+2)
        return (slice(j0,j1),slice(i0,i1)) if i1>i0 and j1>j0 else None
    def lobe(s,x,y,a,L,W,h,base,tone=0.,cord=False,fat=.62):
        """one padded finger, fattest past the middle"""
        w=s._win(x,y,L+W+1)
        if w is None:return
        X=s.p.x[w]-x;Y=s.p.y[w]-y;c,n=math.cos(a),math.sin(a);t=(X*c+Y*n)/L;q=-X*n+Y*c;u=np.clip(t,0,1)
        env=np.sqrt(np.clip(1-np.where(u<fat,((fat-u)/(fat+.10))**2,((u-fat)/(1-fat))**2),0,1));ww=W*env+1e-4;e=np.abs(q)/ww;ins=(t>-.02)&(t<1)
        cov=np.where(ins,np.clip((ww-np.abs(q))*s.p.R+.5,0,1),0);z=base+h*np.sqrt(np.clip(1-e*e,0,1))*(.55+.45*np.sqrt(env))
        up=ins&(e<1.02)&(z>s.z[w]);
        s.z[w]=np.where(up,z,s.z[w]);s.m[w]=np.maximum(s.m[w],cov);s.t[w]=np.where(up,tone+.30*(u-.4)+.18*(1-e),s.t[w]);s.c[w]=np.where(up,1. if cord else 0.,s.c[w]);s.th[w]=np.where(up,q*1.0 if not cord else t*L*1.0,s.th[w])
    def cord(s,P,r0,r1,h,base):
        """twisted cord along points"""
        P=np.array(P);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=max(2,int(d[-1]*4));k=np.linspace(0,d[-1],n);xs,ys=np.interp(k,d,P[:,0]),np.interp(k,d,P[:,1])
        for i,(x,y) in enumerate(zip(xs,ys)):
            r=r0+(r1-r0)*i/(n-1);w=s._win(x,y,r+.6)
            if w is None:continue
            q=np.hypot(s.p.x[w]-x,s.p.y[w]-y);z=base+h*np.sqrt(np.clip(1-(q/r)**2,0,1));up=(q<r)&(z>s.z[w]);s.z[w]=np.where(up,z,s.z[w]);s.m[w]=np.maximum(s.m[w],np.clip((r-q)*s.p.R+.5,0,1));s.t[w]=np.where(up,.35,s.t[w]);s.c[w]=np.where(up,1.,s.c[w])
    def leaf(s,x,y,a,L,W,bend=0.,base=0.,h=1.,n=3,tone=0.):
        """oak leaf. W: half width; bend: how far the heading turns towards the tip"""
        N=24;P=[(x,y)];H=[a]
        for i in range(N):
            b=a+bend*(i+.5)/N;P.append((P[-1][0]+math.cos(b)*L/N,P[-1][1]+math.sin(b)*L/N));H.append(a+bend*(i+1)/N)
        at=lambda t:(P[int(round(t*N))],H[int(round(t*N))])
        # web between the lobes, then the lobes from the stalk up, each lying on the one before
        q,b=at(.10);s.lobe(q[0],q[1],b+bend*.35,L*.84,W*.66,h*.60,base,tone-.25)
        T=np.linspace(.12,.60,n);S=[.74,1.,.86] if n==3 else [.86,.92] if n==2 else np.interp(np.linspace(0,1,n),[0,.45,1],[.68,1,.80])
        for t,k in zip(T,S):
            q,b=at(t)
            for sd in(1,-1):s.lobe(q[0],q[1],b+sd*(.74-.40*t),max(W*1.38,L*.31)*k,W*.47*k,h*.80,base+.10+.25*t,tone+(.10 if sd<0 else -.05))
        q,b=at(.66);s.lobe(q[0],q[1],b+bend*.15,L*.37,W*.50,h*.85,base+.32,tone+.12)
        s.cord(P[:int(N*.86)],max(.26,W*.10),max(.16,W*.05),.42,base+h*.70)
    def lay(s,ground,tint='ae8b47',bright='e6cc92',depth=1.,face=1.):
        """put the work on the cloth: contact shadow first, then gold"""
        p=s.p;m=s.m*face;sh=blur(m,.9*p.R);p.col*=(1-.62*np.clip(sh*1.5,0,1)*(1-m)*face)[...,None]
        p.z=np.where((m>.4)&(s.z>-8),ground+np.maximum(s.z,0)*depth,p.z)
        col=hexl(tint)*(1-s.c[...,None])+hexl(bright)*s.c[...,None];thr=np.cos(s.th*2*math.pi/.62)
        p.put(m,(col*np.exp(np.clip(s.t,-.6,.6)*.95+thr*.07*(1-s.c))[...,None]).astype(np.float32),(.40-.08*s.c).astype(np.float32),.92,0.);p.z+=m*thr*.03*(1-s.c);return m
def branch(s,P0,a,L,n,size,wide,curve=0.,base=0.,h=1.,spread=.52,stem=.40,taper=.75,lobes=4,flip=1,tip=.68):
    """a gently bowed stem with n leaves that alternate from side to side and one at the tip; each lies on the next one up, as in the embroidery"""
    N=60;P=[P0];H=[a-curve/2]
    for i in range(N):b=a-curve/2+curve*(i+.5)/N;P.append((P[-1][0]+math.cos(b)*L/N,P[-1][1]+math.sin(b)*L/N));H.append(b)
    q=int(N*tip);s.leaf(*P[q],H[q],L*(1-tip),wide*taper*.98,0,base+.05,h,lobes,.08)
    for j in reversed(range(n)):
        t=.03+(tip-.10)*j/max(n-1,1);i=int(t*N);k=1-(1-taper)*(j/max(n-1,1));sd=flip*(1 if j%2==0 else -1)
        s.leaf(*P[i],H[i]+sd*spread,size*k,wide*k,-sd*spread*.80,base+.12+.16*(n-j),h,lobes,.0)
    s.cord(P[:int(N*(tip+.05))],stem,stem*.7,.5,base+h*.95+.16*n)
def sprig(s,x,y,a,b,L,W,h=1.,base=0.,n=4):
    """two leaves out of a corner, one along each side; a and b are the directions (+1 or -1) into the panel"""
    for t in(0,1):
        c=math.atan2(b*.15,a) if not t else math.atan2(b,a*.15);e=-(a*b)*.26*(1 if not t else -1);s.leaf(x,y,c,L,W,e,base+.3*t,h,n)
    s.leaf(x,y,math.atan2(b,a),L*.55,W*.72,0,base+.8,h,max(2,n-1))
if __name__=='__main__':
    p=Piece(118,64,8,3);p.leather(np.ones_like(p.z),tint='15303b',cell=1.15,depth=.02,gloss=.5,grain=.12);s=Spray(p)
    branch(s,(4,12),0,46,2,19,4.5,0,h=1.5,spread=.50,taper=.80,lobes=3)
    branch(s,(62,12),0,46,3,17,4.2,0,h=1.5,spread=.50,taper=.72,lobes=2)
    branch(s,(4,32),0,46,2,21,4.8,.0,h=1.5,spread=.44,taper=.78,lobes=4)
    branch(s,(62,32),0,46,3,19,4.4,.5,h=1.5,spread=.42,taper=.70,lobes=3)
    s.leaf(6,52,-.12,24,5.4,.3,0,1.6,4);s.leaf(24,53,.18,24,5.0,-.35,.6,1.6,4)
    s.leaf(62,54,-.35,20,5,.55,0,1.6,3);s.leaf(76,50,.40,20,5,-.6,.4,1.6,3);s.leaf(90,54,-.35,18,4.4,.5,.2,1.6,3)
    s.lay(0.);p.patina(r=1.8,amt=.8);o=render(p,'/work/tmp/oak.png',scale=4,spp=24,ssr=1.5)
    a=cv2.imread('/work/tmp/oak.png');b=cv2.resize(a,None,fx=1/3,fy=1/3,interpolation=cv2.INTER_AREA);c=np.zeros((a.shape[0]*2+b.shape[0]+20,a.shape[1]*2,3),np.uint8);A=cv2.resize(a,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);c[:A.shape[0]]=A;c[A.shape[0]+20:,:b.shape[1]]=b;cv2.imwrite('/work/tmp/oak2.png',c)
