"""Moves the two framed panels of a page picture without stretching their corners, planks' medallions or rims. Used once to make registry.png and registryLarge.png fit the status page:
python3 relayout.py old.png out.png "x0,x1,y0,y1>X0,X1,Y0,Y1" ... in units (half a pixel of the picture)"""
import sys,cv2,numpy as np
def seg(a,n,cuts,axis):
    """new length n; cuts = [(from, to, may stretch)] along the axis"""
    fix=sum(b-c for c,b,s in cuts if not s);free=sum(b-c for c,b,s in cuts if s);k=(n-fix)/free;out=[];pos=0;L=[]
    for c,b,s in cuts:L.append((c,b,(b-c)*(k if s else 1)))
    e=np.cumsum([0]+[l for *_,l in L]);e=np.round(e).astype(int);e[-1]=n
    for (c,b,_),p,q in zip(L,e,e[1:]):
        z=a[c:b] if axis==0 else a[:,c:b];d=(z.shape[1],q-p) if axis==0 else (q-p,z.shape[0]);out.append(z if (q-p)==(b-c) else cv2.resize(z,d,interpolation=cv2.INTER_AREA if q-p<b-c else cv2.INTER_CUBIC))
    return np.concatenate(out,axis)
def run(src,dst,moves):
    a=cv2.imread(src,-1);H,W=a.shape[:2];M=28;hole=np.zeros((H,W),np.uint8);P=[]
    for (x0,x1,y0,y1),new in moves:
        X0,X1,Y0,Y1=[2*v for v in(x0,x1,y0,y1)];hole[Y0-M:Y1+M,X0-M:X1+M]=255;p=a[Y0-M:Y1+M,X0-M:X1+M].copy();P.append((p,new))
    k=16;s=cv2.resize(a[...,:3],(W//k,H//k),interpolation=cv2.INTER_AREA);h=(cv2.resize(hole,(W//k,H//k),interpolation=cv2.INTER_AREA)>0).astype(np.uint8)
    f=s.astype(np.float32);m=1-h.astype(np.float32);base=f*m[...,None];wt=m.copy()          # spread the surroundings inwards
    g=np.where(h[...,None]>0,0,f)
    for r in(64,32,16,8,4,2):
        num=cv2.GaussianBlur(base,(0,0),r);den=cv2.GaussianBlur(wt,(0,0),r)[...,None];g=np.where((h[...,None]>0)&(den>.02),num/np.maximum(den,1e-3),g)
    g=np.where(h[...,None]>0,cv2.GaussianBlur(np.where(h[...,None]>0,g,f),(0,0),3),f);G=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC);rng=np.random.default_rng(7);G+=rng.normal(0,.8,(H,W,1))
    soft=cv2.GaussianBlur(cv2.dilate(hole,np.ones((25,25))),(0,0),10).astype(np.float32)[...,None]/255;o=a.astype(np.float32);o[...,:3]=o[...,:3]*(1-soft)+G*soft
    al=a[...,3].astype(np.float32);o[...,3]=np.where(hole>0,np.median(al[(hole==0)&(al>200)]),al)
    for p,(X0,X1,Y0,Y1) in P:
        w,h_=p.shape[1],p.shape[0];nw,nh=2*(X1-X0)+2*M,2*(Y1-Y0)+2*M;c=w//2;q=seg(p,nw,[(0,110,0),(110,c-80,1),(c-80,c+80,0),(c+80,w-110,1),(w-110,w,0)],1);q=seg(q,nh,[(0,130,0),(130,h_-130,1),(h_-130,h_,0)],0).astype(np.float32)
        y,x=np.mgrid[0:nh,0:nw].astype(np.float32);e=np.minimum(np.minimum(x,nw-1-x),np.minimum(y,nh-1-y));t=np.clip(e/(M-8),0,1)[...,None];t=t*t*(3-2*t);u,v=2*X0-M,2*Y0-M;r=o[v:v+nh,u:u+nw];o[v:v+nh,u:u+nw]=r*(1-t)+q*t
    cv2.imwrite(dst,np.clip(o,0,255).round().astype(np.uint8))
if __name__=='__main__':run(sys.argv[1],sys.argv[2],[tuple(tuple(int(v) for v in s.split(',')) for s in m.split('>')) for m in sys.argv[3:]])
