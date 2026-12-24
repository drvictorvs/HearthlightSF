"""Glass tubes with a stone-like glow. They lie over the game's own flat, moving fills, so the colour stays the game's."""
from forge import *
SS=4
def stone(u,v,k,ang=.35,seed=0):
    """two CC0 scans: onyx bands and marble veins, sampled at the same scale both ways so nothing is stretched"""
    o=tex('onyx_color').mean(2);m=tex('marble').mean(2);c,s=math.cos(ang),math.sin(ang);U=u*k;V=v*k
    a=cv2.remap(o,np.mod(U*c-V*s+seed*311,2047).astype(np.float32),np.mod(U*s+V*c+seed*173,2047).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    b=cv2.remap(m,np.mod(U*.62+90,1023).astype(np.float32),np.mod(V*.62+200+seed*70,1023).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    a=(a-a.mean())/a.std();b=(b-b.mean())/b.std();return np.clip(a,-2,2),np.clip(b,-1,3)
def glaze(u,v,h,ny_dir,seed=0,dark=(46,20,6),band=(150,74,14),wash=(255,176,74),wq=.20,hot=(255,250,236),bounce=(255,205,128),vein=(255,248,226),k=9.,depth=1.):
    """u along, v across 0..h. ny_dir: 1 when v=0 faces the lamp, -1 when v=h does"""
    f=np.clip(v/h,0,1);n=2*f-1;nz=np.sqrt(np.clip(1-n*n,0,1));up=-n*ny_dir
    a,b=stone(u,v,k,seed=seed);cloud=cv2.GaussianBlur(a.astype(np.float32),(0,0),SS*2.2);soft=cv2.GaussianBlur(a.astype(np.float32),(0,0),SS*.55)
    rgb=np.zeros(u.shape+(3,),np.float32);al=np.zeros(u.shape,np.float32)
    def over(col,q):
        nonlocal rgb,al
        q=np.clip(q,0,1);o=q+al*(1-q);rgb=(np.array(col,np.float32)*q[...,None]+rgb*(al*(1-q))[...,None])/np.maximum(o,1e-5)[...,None];al=o
    over(wash,wq*(1-.6*np.exp(-((up-.05)/.42)**2)))                        # lamplight held in the stone, palest along the core
    over(band,depth*np.clip(.10+.17*np.clip(-soft,-.5,2)+.22*np.clip(-cloud,-.3,1.5),0,.62)*(1-.30*np.exp(-((up-.1)/.35)**2)))
    over(vein,depth*np.clip((b-.6)*.20,0,.34)*nz)
    limb=.86*(1-nz)**1.35+.12*(1-nz);lit=.34*np.clip(-up*.8+.08,0,1);lip=.60*np.exp(-np.minimum(v,h-v)/(h*.05+.15))
    over(dark,np.clip(1-(1-limb)*(1-lit)*(1-lip),0,.95))
    over(bounce,.42*np.exp(-((up+.58)/.16)**2)*(1-.3*np.clip(-cloud,0,1)))   # glow gathered at the foot of the glass
    win=.5+.5*np.tanh(6*np.sin(u*2*math.pi/(h*3.6)+1.1)+4.2);wob=.06*np.sin(u*.21)+.03*np.sin(u*.53+1)
    over(hot,(.86*np.exp(-((up-.62-wob*.3)/.085)**2)*win+.24*np.exp(-((up-.50)/.22)**2)))
    over(hot,.22*np.exp(-((up+.87)/.05)**2))
    return rgb,al
def collar(rgb,al,s,v,h,w,ny_dir):
    """brass band around the tube; s: signed distance from its centre along the tube"""
    f=v/h;n=2*f-1;up=-n*ny_dir;m=np.clip((w/2-np.abs(s))*SS*2+.5,0,1)
    t=s/(w/2);ridge=np.sqrt(np.clip(1-t*t,0,1));L=.30+.62*np.exp(-((up-.52)/.26)**2)+.95*np.exp(-((up-.62)/.075)**2)+.26*np.exp(-((up+.62)/.17)**2)+.16*(1-np.abs(n))
    L=L*(.72+.85*ridge-.30*t);c=np.stack([255*np.clip(L*1.18,0,1),222*np.clip(L*1.04,0,1),150*np.clip(L*.95,0,1.25)],-1);c=np.clip(c+np.array([40,20,6]),0,255)
    sh=np.clip(1-np.abs(np.abs(s)-w/2)/.9,0,1)*(np.abs(s)>w/2)*.55;o=sh+al*(1-sh);rgb=rgb*((al*(1-sh))/np.maximum(o,1e-5))[...,None];al=o
    return rgb*(1-m[...,None])+c*m[...,None],al*(1-m)+m
def finish(rgb,al,W,H,out,scale=2):
    P=np.dstack([rgb*al[...,None],al]).astype(np.float32);P=cv2.resize(P,(int(W*scale),int(H*scale)),interpolation=cv2.INTER_AREA)
    a=P[...,3:];c=np.where(a>1e-4,P[...,:3]/np.maximum(a,1e-4),0);o=np.dstack([np.clip(c,0,255),a*255]);cv2.imwrite(out,cv2.cvtColor((o+.5).clip(0,255).astype(np.uint8),cv2.COLOR_RGBA2BGRA))
def straight(W,h,out,seed,marks=(.25,.5,.75),cw=3.1,**kw):
    y,x=np.mgrid[0:h*2*SS,0:W*2*SS].astype(np.float32);x=(x+.5)/(2*SS);y=(y+.5)/(2*SS);rgb,al=glaze(x,y,h,1.,seed,**kw)
    for q in marks:rgb,al=collar(rgb,al,x-W*q,y,h,cw,1.)
    finish(rgb,al,W,h,out)
def ring(h,out,seed,cw=3.4,marks=(45,90,135),**kw):
    y,x=np.mgrid[0:90*2*SS,0:180*2*SS].astype(np.float32);x=(x+.5)/(2*SS)-90;y=(y+.5)/(2*SS);r=np.hypot(x,y);th=np.arctan2(y,x);v=90-r;R0=90-h/2
    # the lamp hangs above and to the left: which side of the tube faces it depends on where you are on the arc
    d=(-x*.55-y*.83)/np.maximum(r,1);k=np.sign(d)*np.abs(d)**.6
    rgb,al=glaze((math.pi-th)*R0,np.clip(v,0,h),h,k,seed,**kw)
    if h>8:
        for q in marks:rgb,al=collar(rgb,al,(th-math.radians(q))*r,np.clip(v,0,h),h,cw,k)
    al=al*np.clip(v*2*SS+.5,0,1)*np.clip((h-v)*2*SS+.5,0,1);finish(rgb,al,180,90,out)
def full(out,rm,h,seed,**kw):
    """thin glass over the suit protection ring in the middle of the watch"""
    S=112;y,x=np.mgrid[0:S*2*SS,0:S*2*SS].astype(np.float32);x=(x+.5)/(2*SS)-S/2;y=(y+.5)/(2*SS)-S/2;r=np.hypot(x,y);th=np.arctan2(y,x);v=rm+h/2-r
    d=(-x*.55-y*.83)/np.maximum(r,1);k=np.sign(d)*np.abs(d)**.6;rgb,al=glaze((math.pi-th)*rm,np.clip(v,0,h),h,k,seed,**kw)
    al=al*np.clip(v*2*SS+.5,0,1)*np.clip((h-v)*2*SS+.5,0,1);finish(rgb,al,S,S,out)
if __name__=='__main__':
    full('out/suit.png',51.18,2.6,6,k=9.)
    straight(300,12,'out/hp.png',1)
    straight(300,20,'out/jet.png',3,dark=(8,22,40),band=(24,84,132),wash=(104,190,242),wq=.34,bounce=(196,240,255),vein=(240,251,255),cw=3.3,k=8.)
    ring(22,'out/air22.png',2,k=7.5);ring(4,'out/air4.png',4,k=9.)
