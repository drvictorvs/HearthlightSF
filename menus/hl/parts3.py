from build3 import *
import build3 as B
F='/work/art/out/'
def rd(p):return cv2.imread(p,-1)
def over(dst,src):
    """straight-alpha 'over', float32"""
    a=src[...,3:]/255;d=dst[...,3:]/255;o=a+d*(1-a);c=(src[...,:3]*a+dst[...,:3]*d*(1-a))/np.maximum(o,1e-5);return np.dstack([c,o*255])
# ---- the frame, shared by every full-screen page
def frame():
    S=np.zeros((2160,3840,4),np.float32);l=rd(F+'fl.png').astype(np.float32);r=rd(F+'fr.png').astype(np.float32);S[:212]=rd(F+'ft.png');S[-212:]=rd(F+'fb.png')
    assert l.shape[0]==1776;S[200:-200,:60]=l[8:-8];S[200:-200,-60:]=r[8:-8];return S
def inner_shadow():
    y,x=np.mgrid[0:2160,0:3840].astype(np.float32);d=np.minimum(np.minimum(x-46,3839-46-x),np.minimum(y-46,2159-46-y))
    ax=np.minimum(x,3839-x);ay=np.minimum(y,2159-y);d=np.minimum(d,(ax+ay-151.5)/np.sqrt(2));return np.clip(.62*np.exp(-np.maximum(d,0)/17),0,1)
def page(old,FR,SH):
    q=np.dstack([np.zeros_like(old[...,:3],np.float32)+np.array([4,6,8],np.float32),SH*255]);return over(over(old.astype(np.float32),q),FR)
def lodge():
    a=np.vstack([rd(F+f'lodge{i}.png') for i in range(4)]).astype(np.float32);assert a.shape[:2]==(2160,3840)
    g=np.zeros((2160,3840),np.float32);t=rd(F+'lodge_glow3.png');t=t if t.ndim==2 else t[...,0];g[-t.shape[0]:]=t/255.
    a[...,:3]=a[...,:3]*(1-g[...,None])+np.array([120,200,255],np.float32)*g[...,None]*.98
    halo=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(960,540),interpolation=cv2.INTER_AREA),(0,0),9),(3840,2160))[...,None];a[...,:3]=np.clip(a[...,:3]+halo*np.array([28,74,120],np.float32)*1.6,0,255)
    # night sky a touch deeper and bluer, away from the sunrise
    yy,xx=np.mgrid[0:2160,0:3840].astype(np.float32);sun=np.exp(-(np.hypot(xx-1510,(yy-1810)*1.1)/760)**2);lum=a[...,:3].mean(2);dark=np.clip((74-lum)/26,0,1)*np.clip((1660-yy)/160,0,1)*(1-.75*sun);k=np.array([1.10,.95,.78],np.float32)*.90
    a[...,:3]*=1+(k-1)*dark[...,None]
    y=np.arange(2160)[:,None];al=230+22*np.clip((y-1350)/350.,0,1);a[...,3]=np.repeat(al,3840,1);return a
# ---- cut a plate to size from a master, corners and edges at their true scale
MASTER={}
def cut(name,w,h,c=None,scale=2,plain=False):
    if w*h>40000:scale=1.5 if w*h<=110000 else 1.3334      # 1.3334 is one texel per pixel at 1440p
    if (name,scale) not in MASTER:
        m=rd(F+f'm_{name}.png').astype(np.float32);MASTER[name,scale]=m if scale==2 else cv2.resize(m,None,fx=scale/2,fy=scale/2,interpolation=cv2.INTER_AREA)
    m=MASTER[name,scale];H,W=m.shape[:2];w,h=int(round(w*scale)),int(round(h*scale));q=scale/2;big=int({'panel':50,'plate':14,'choice':14,'dark':10}[name]*q)
    small=min(w,h)
    if name=='panel' and(plain or small<150*q):big=int(17*q)          # leave the tooled corners off the small ones
    cx=min(big,w//2);cy=min(big,h//2)
    if w>W or h>H:
        k=max(w/W,h/H);m=cv2.resize(m,None,fx=k*1.001,fy=k*1.001,interpolation=cv2.INTER_CUBIC);H,W=m.shape[:2]
    if name=='panel' and big>17*q+1:      # four copies, each anchored to its own corner, melt into each other across the middle: whole leaves, no seams
        keep=int(34*q*2);ramp=lambda n:(lambda t:t*t*(3-2*t))(np.clip((np.arange(n,dtype=np.float32)+.5-n/2)/max(min(n-2*keep,120*q),24*q)+.5,0,1))
        fx,fy=ramp(w)[None,:,None],ramp(h)[:,None,None];o=(m[:h,:w]*(1-fx)+m[:h,W-w:]*fx)*(1-fy)+(m[H-h:,:w]*(1-fx)+m[H-h:,W-w:]*fx)*fy
        y,x=np.mgrid[0:h,0:w].astype(np.float32);k=1.12-.27*np.clip(np.hypot((x-w*.36)/w*1.05,(y-h*.22)/h*.95),0,1);o[...,:3]*=k[...,None];return o
    o=np.empty((h,w,4),np.float32);r=np.random.default_rng(w*7919+h)
    def span(n,N,c0):  # a run of the edge or field, taken from somewhere inside the master
        q=N-2*c0-n;return c0+(int(r.integers(0,q+1)) if q>0 else 0)
    iw,ih=w-2*cx,h-2*cy;X=span(iw,W,max(cx,int(60*q) if name=='panel' else int(24*q)));Y=span(ih,H,max(cy,int(60*q) if name=='panel' and H>400 else int(20*q)))
    if X+iw>W-cx:X=W-cx-iw
    if Y+ih>H-cy:Y=H-cy-ih
    o[cy:h-cy,cx:w-cx]=m[Y:Y+ih,X:X+iw]
    if iw>0:o[:cy,cx:w-cx]=m[:cy,X:X+iw];o[h-cy:,cx:w-cx]=m[H-cy:,X:X+iw]
    if ih>0:o[cy:h-cy,:cx]=m[Y:Y+ih,:cx];o[cy:h-cy,w-cx:]=m[Y:Y+ih,W-cx:]
    o[:cy,:cx]=m[:cy,:cx];o[:cy,w-cx:]=m[:cy,W-cx:];o[h-cy:,:cx]=m[H-cy:,:cx];o[h-cy:,w-cx:]=m[H-cy:,W-cx:]
    if name=='panel':     # one lamp over the whole piece, whatever its size
        y,x=np.mgrid[0:h,0:w].astype(np.float32);k=1.12-.27*np.clip(np.hypot((x-w*.36)/w*1.05,(y-h*.22)/h*.95),0,1);o[...,:3]*=k[...,None]
    return o
