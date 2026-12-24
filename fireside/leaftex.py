# four ivy leaves, drawn flat: colour, relief. leaf space: base of the blade at (0,0), tip at (0,1), x to the right
import numpy as np,cv2,math
from scipy.interpolate import CubicSpline
N=1024;OUT='/work/fireside/tx/'
import os;os.makedirs(OUT,exist_ok=True)
X0,X1,Y0,Y1=-.85,.85,-.55,1.15 # the square that the picture covers
yy,xx=np.mgrid[:N,:N].astype('f4');X=X0+(xx+.5)/N*(X1-X0);Y=Y1-(yy+.5)/N*(Y1-Y0)
def fbm(s,o,seed):
    r=np.random.default_rng(seed);a=np.zeros((N,N),'f4');k=1
    for i in range(o):
        g=max(2,int(N/s*2**i));a+=k*cv2.resize(r.normal(size=(min(g,N)+2,)*2).astype('f4'),(N,N),interpolation=cv2.INTER_CUBIC);k*=.55
    return a/a.std()
SH=[]
def outline(tw,lx,ly,sx,bx,by,sharp): # half outline through its points, cornered at the lobe tips, then as radius by angle
    segs=[[(0,1),(.085*tw,.83),(.175*tw,.665),(.235*sx,.50),(.27*sx,.445)],[(.27*sx,.445),(.36*sx,.435),(.50*lx,.86*ly+.02),(.63*lx,.95*ly),(.76*lx,ly)],[(.76*lx,ly),(.69*lx,.66*ly),(.60*lx,.36*ly),(.53*bx,.07),(.505*bx,-.01)],[(.505*bx,-.01),(.535*bx,-.10),(.565*bx,.80*by),(.50*bx,by),(.38*bx,1.02*by),(.22*bx,.86*by),(.09,.45*by),(0,-.015)]];P=[]
    for g in segs:
        g=np.array(g,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(g,axis=0).T))];u=np.linspace(0,t[-1],60);P.append(np.stack([CubicSpline(t,g[:,k],bc_type='natural')(u) for k in(0,1)],1))
    P=np.concatenate(P);a=np.arctan2(P[:,0],P[:,1]);a[-1]=np.pi;r=np.hypot(P[:,0],P[:,1]);a=np.maximum.accumulate(a);a=np.r_[a,2*np.pi-a[::-1]];r=np.r_[r,r[::-1]];return lambda x:np.interp(x,a,r)
SPEC=[(1.05,1.0,.50,1.10,1.0,-.25,1),(1.25,.88,.47,1.38,.98,-.24,1),(1.30,1.02,.54,1.52,1.08,-.27,1),(.95,.84,.43,1.05,.90,-.21,1)];LA=[math.degrees(math.atan2(.76*q[1],q[2])) for q in SPEC];BA=[math.degrees(math.atan2(.50*q[4],q[5])) for q in SPEC]
for v,sp in enumerate(SPEC):
    f=outline(*sp);r=np.random.default_rng(v+5);ang=np.arctan2(X,Y);rad=np.hypot(X,Y);R=f(np.mod(ang,2*np.pi)).astype('f4');q=rad/R # 0 at the base, 1 at the edge
    vein=np.zeros((N,N),'f4');H=np.zeros((N,N),'f4');a1,a2=math.radians(LA[v]),math.radians(BA[v]-4)
    W=np.zeros((N,N),'f4');wx=X+.010*fbm(300,2,v+60);wy=Y+.010*fbm(300,2,v+61)
    def seg(p,d,L,w0,w1,bend,k):
        """a tapering vein from p in direction d"""
        global vein
        n=np.array([d[1],-d[0]]);t=((wx-p[0])*d[0]+(wy-p[1])*d[1])/L;s=(wx-p[0])*n[0]+(wy-p[1])*n[1]-bend*L*t*t;w=w0+(w1-w0)*np.clip(t,0,1);g=np.exp(-(s/w)**2)*np.clip(t*20+.6,0,1)*np.clip((1.02-t)*9,0,1);vein=np.maximum(vein,g*k)
    for a,L,w in((0,1,.017),(a1,.98,.013),(-a1,.98,.013),(a2,.95,.010),(-a2,.95,.010)):
        d=np.array([math.sin(a),math.cos(a)]);LL=float(f(a%(2*math.pi)))*L;seg((0,0),d,LL,w,.004,0,1)
        n=7 if a==0 else 6 if abs(a)==a1 else 4
        for i in range(n):
            t=.16+.76*(i+r.uniform(-.15,.15))/n;p=d*LL*t
            for s in(-1,1):
                b=a+s*math.radians(r.uniform(36,48));e=np.array([math.sin(b),math.cos(b)]);l=LL*(1-t)*.62+.05;seg(p,e,l,.0062,.0018,-s*.16,.62)
    # finest net between the veins: only a faint paler mottling
    net=np.abs(fbm(46,2,v+20));net=np.clip(1-net*3.2,0,1)
    H=1-np.clip(vein*1.15,0,1);H=cv2.GaussianBlur(H,(0,0),13)*.75+H*.25;puck=cv2.GaussianBlur(fbm(70,2,v+30),(0,0),6)*.10;H=H+puck+.03*net
    lum=.5+.16*fbm(210,4,v+40)+.05*fbm(30,3,v+41);lum=lum+.16*np.clip(1-q,0,1)-.10*np.clip((q-.85)/.15,0,1);lum=np.clip(lum,0,1)[...,None]
    dark=np.array([.0075,.027,.0070]);mid=np.array([.022,.066,.0150]);col=np.where(lum<.5,dark+(mid-dark)*lum*2,mid+(np.array([.052,.118,.026])-mid)*(lum-.5)*2)
    near=np.exp(-(cv2.GaussianBlur(1-vein,(0,0),9)/.30)**2)[...,None]*.0
    halo=np.clip(cv2.GaussianBlur(vein,(0,0),7)*1.5,0,1)[...,None];col=col*(1-.45*halo)+np.array([.058,.122,.034])*.45*halo;vv=np.clip(vein,0,1)[...,None];col=col*(1-.80*vv)+np.array([.200,.270,.110])*.80*vv
    # life: brown edge here and there, a few pale scars
    ed=np.clip((q-.93)/.07,0,1)*np.clip(fbm(120,3,v+70)-.35,0,1);col=col*(1-ed[...,None])+np.array([.115,.062,.020])*ed[...,None]
    s=np.where(col<=.0031308,col*12.92,1.055*np.clip(col,0,1)**(1/2.4)-.055);cv2.imwrite(OUT+'leaf%d.png'%v,(s[:,:,::-1]*255+.5).clip(0,255).astype('u1'));cv2.imwrite(OUT+'leafh%d.png'%v,(np.clip(H/1.35,0,1)*65535).astype('u2'));th=np.linspace(0,2*np.pi,361);SH.append(f(th));m=(q<1)[...,None];cv2.imwrite('/work/fireside/lf%d.jpg'%v,cv2.resize(np.where(m,(s[:,:,::-1]*255).clip(0,255),30).astype('u1'),(420,420),interpolation=cv2.INTER_AREA))
np.save(OUT+'leafshape.npy',np.array(SH))
cv2.imwrite('/work/fireside/t.jpg',np.vstack([np.hstack([cv2.imread('/work/fireside/lf%d.jpg'%v) for v in range(4)]),np.hstack([cv2.resize((cv2.imread(OUT+'leafh%d.png'%v,-1)/256).astype('u1'),(420,420)) for v in range(4)])[:,:,None].repeat(3,2)]),[1,92])
