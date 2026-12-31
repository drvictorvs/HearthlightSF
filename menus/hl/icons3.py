"""Watch status icons as cut stones: the game's own colour and signs, polished domes with veins and a thin-film sheen, set in gold."""
import sys;sys.path.insert(0,'/work/core/hl');sys.path.insert(0,'/work/art')
from trace import *
from swfdraw import Movie,draw as sdraw
from hudbuild import lossless,box_shape
from tint3 import pack
import tubes as T,cv2,numpy as np,cairocffi as cairo
from scipy.ndimage import binary_fill_holes
PRE=('HazardEffect_','Env_Cor','PersonalEffect_','Personal_');K=16;SC=2
def cov(M,k,box,mg=1.):
    """coverage of a shape at K samples per unit, with a margin"""
    x0,x1,y0,y1=[v/20 for v in box];w,h=int(np.ceil((x1-x0+2*mg)*SC))/SC,int(np.ceil((y1-y0+2*mg)*SC))/SC;s=cairo.ImageSurface(cairo.FORMAT_ARGB32,int(w*K),int(h*K));g=cairo.Context(s);g.scale(K,K);g.translate(-x0+mg,-y0+mg);sdraw(M,g,k,frame=1)
    a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(int(h*K),int(w*K),4);c=np.median(a[a[...,3]>250][:,:3],0)[::-1];return a[...,3].astype(np.float32)/255,x0-mg,y0-mg,w,h,tuple(c)
B=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s*K)
def shift(a,d):return cv2.warpAffine(a.astype(np.float32),np.float32([[1,0,d*K*.707],[0,1,d*K*.707]]),(a.shape[1],a.shape[0]))
def dome(sil,w):
    """pillow height over a silhouette, w units wide at the edge; returns the normal"""
    d=cv2.distanceTransform((sil>.5).astype(np.uint8),cv2.DIST_L2,5)/K;t=np.clip(d/w,0,1);z=w*.92*np.sqrt(np.clip(1-(1-t)**2,0,1));z=B(z,.35);gx=cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3)/8*K;gy=cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3)/8*K;n=np.sqrt(gx*gx+gy*gy+1);return -gx/n,-gy/n,1/n,d
def gem(sil,sign,col,seed,ring=False):
    h,w=sil.shape;y,x=np.mgrid[0:h,0:w].astype(np.float32);x=(x+.5)/K;y=(y+.5)/K;c=np.array(col,np.float32);deep=np.clip((c/255)**1.9*255*.42,0,255);pale=c*.42+np.array((255,250,238),np.float32)*.58
    R=np.sqrt(sil.sum()/np.pi)/K;nx,ny,nz,d=dome(sil,1.0 if ring else R*.80);up=-(nx*.50+ny*.86)          # 1 where the stone faces the lamp
    a,b=T.stone(x*1.,y*1.,34. if not ring else 40.,seed=seed);cloud=B(a,.9);soft=B(a,.22)
    lam=np.clip(.52+.50*(-(nx*-.0)+0)+0*nz+(-(nx*.42+ny*.72))*-1*-1*.0,0,1)
    L=np.clip(.50*nz+.52*(-(nx*.45+ny*.80)*-1)*-1+.26,0,1.15)                      # broad light from the upper left
    q=deep*(1-L[...,None])+c*L[...,None];band=np.clip(.10+.26*np.clip(-soft,-.5,2)+.30*np.clip(-cloud,-.3,1.5),0,.62)[...,None];q=q*(1-band)+deep*1.25*band
    v=(np.clip((b-.35)*.30,0,.46)*nz)[...,None];q=q*(1-v)+pale*v
    # thin film: colour turns with the angle of the surface
    ph=(1-nz)*1.55+.16*(x+y*.6)/R+.10*cloud;film=np.stack([.5+.5*np.cos(2*np.pi*(ph+s)) for s in(.02,.36,.70)],-1);fk=np.clip(.16+1.15*(1-nz)**.8,0,1)*(.50 if not ring else .30);q=q*(1-fk[...,None]*.55)+np.clip(film*np.array((255,220,255))*(.55+.45*L[...,None])+q*.35,0,255)*fk[...,None]*.80
    gl=np.exp(-((up+.60)/.20)**2)*.62*nz**.3;q=q+(pale-q)*gl[...,None]*.62                    # light gathered at the foot
    limb=np.clip((1-nz)**2.4*.72,0,1)[...,None]*(1-np.clip(up,0,1)[...,None]*.6);q=q*(1-limb)+deep*.35*limb
    sil2=np.clip(sil,0,1)
    if sign is not None:
        # the sign: cut into the stone, filled with dark enamel
        s_=np.clip(sign,0,1);dk=np.array((26,14,10),np.float32)+c*.05;sh=np.clip(1-shift(s_,.45),0,1)*s_;lip=np.clip(shift(s_,.38)-s_,0,1)*sil2;ed=np.clip(shift(s_,-.30)-s_,0,1)*sil2
        q=q*(1-ed[...,None]*.55);q=q+(pale-q)*(lip*.62)[...,None];q=q*(1-s_[...,None])+(dk*(1-.55*sh[...,None]))*s_[...,None]
    hi=.94*np.exp(-((up-.66)/.10)**2)*np.clip(1.15-np.abs(nx*.86-ny*.50+.10)/.62,0,1)**.6+.26*np.exp(-((up-.50)/.26)**2);hi=hi*(1 if sign is None else 1-.55*np.clip(sign,0,1));q=q+(np.array((255,252,244),np.float32)-q)*np.clip(hi,0,1)[...,None]
    if not ring:
        # gold setting
        bw=1.05 if R>12 or (sil.sum()/K/K<430 and R>10.8) else .85;t=np.clip(d/bw,0,1);m=np.clip((bw-d)*K*.35+.5,0,1)*(sil>.02);r=np.sqrt(np.clip(1-(2*t-1)**2,0,1));gx,gy,_,_=dome(sil,bw*1.2)[:4];side=(1-2*t);fl=-(gx*.5+gy*.86)*1.0;Lg=.42+.40*r+.55*fl*np.sign(side)*1.0+.75*np.exp(-((t-.42)/.16)**2)*np.clip(fl+.35,0,1);g=np.stack([246*np.clip(Lg*1.08,0,1),204*np.clip(Lg*.98,0,1),122*np.clip(Lg*.86,0,1)],-1);q=q*(1-m[...,None])+g*m[...,None]
        sh=np.exp(-np.clip(d-bw,0,9)/.55)*(d>bw)*.55;q=q*(1-sh[...,None])
    return np.clip(q,0,255),sil2
def raster(q,a,w,h):
    P=np.dstack([q*a[...,None],a]).astype(np.float32);P=cv2.resize(P,(int(round(w*SC)),int(round(h*SC))),interpolation=cv2.INTER_AREA);al=P[...,3:];c=np.where(al>1e-4,P[...,:3]/np.maximum(al,1e-4),0);return np.dstack([np.clip(c[...,::-1],0,255),al*255]).round().astype(np.uint8)
def icon(M,k,seed,mg=1.):
    t,b=M.db[k];box,fs,_=shape(t,b);a,x0,y0,w,h,col=cov(M,k,box,mg);fill=binary_fill_holes(a>.5);ring=a.sum()/max(fill.sum(),1)<.45
    if ring:q,al=gem(a,None,col,seed,True)
    else:
        f=fill.astype(np.float32);sil=np.maximum(a,cv2.erode(f,np.ones((3,3))));sil=np.where(fill,np.maximum(sil,a),a);sign=np.clip(sil-a,0,1);q,al=gem(sil,sign,col,seed)
    return raster(q,al,w,h),x0,y0,w,h
def targets(M,PRE=PRE):
    o={}
    def down(k,n,d):
        if k not in M.db:return
        if M.db[k][0]!=39:
            if M.db[k][0] in(2,22,32,83):o.setdefault(k,n)
            return
        if d:
            for a,v,_ in tags(M.db[k][1],4):
                if a in(26,70) and obj(a,v)[0]:down(obj(a,v)[0],n,d-1)
    for n,k in M.cls.items():
        if n.startswith(PRE):down(k,n,5)
    return o
def blank(M,k):
    """a shape that only gives a clip its size"""
    return all(f[0]=='c' and len(f[1])>3 and f[1][3]==0 for f in M.shape(k)[0])
def run(src,f,PRE=PRE,mg=1.):
    open('/work/tmp/_k.swf','wb').write(src);M=Movie('/work/tmp/_k.swf');W={k:n for k,n in targets(M,PRE).items() if not blank(M,k)};hd,ts=unpack(src);used={u16(b) for t,b,_ in ts if len(b)>1};nid=max([7000]+[q+1 for q in used if 7000<=q<60000]);out=[];n=0
    for t,b,h in ts:
        k=u16(b) if len(b)>1 else -1
        if k in W and t in(2,22,32,83):
            im,x0,y0,w,hh=icon(M,k,k%7,mg);assert nid not in used;ref,raw=lossless(nid,arr=im);nid+=1;out+=[raw,box_shape(k,ref,x0,y0,w,hh)];n+=1
        else:out.append(h+b)
    return pack(src,hd,out),n
if __name__=='__main__':
    M=Movie('new/Interface/playerhudcomponents.gfx');s=open('new/Interface/playerhudcomponents.gfx','rb').read();r,n=run(s,'');open('/work/tmp/k_hud.gfx','wb').write(r);print(n)
    M=Movie('/work/tmp/k_hud.gfx');N=[n for n in M.cls if n.startswith(PRE)];s=cairo.ImageSurface(cairo.FORMAT_ARGB32,1500,900);g=cairo.Context(s);g.set_source_rgb(.10,.20,.23);g.paint()
    for i,n in enumerate(N):
        k=M.cls[n];x0=60+(i%4)*370;y0=70+(i//4)*175
        for j,(fr,z) in enumerate(((1,4.),(30,4.),(1,1.41*4/3),(1,.88))):g.save();g.translate(x0+(0,130,220,272)[j],y0);g.scale(z,z);sdraw(M,g,k,frame=fr);g.restore()
    s.write_to_png('/work/tmp/ic.png')
