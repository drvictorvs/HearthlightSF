import os,sys;sys.path.insert(0,'/work/fireside')
from view import *;import dn,glob
GR=['fireL','fireM','fireR','coal','moon','lamp','spot','fill'];TL=sorted(glob.glob('/work/fireside/tiles/t*.exr'));e=os.environ.get
if not os.path.exists('den.npz'):
    ch={}
    def put(p):
        n,x,y=p[:-4].split('@');x,y=int(x),int(y);q=read(p)
        for k,v in q.items():
            if not (('Combined_' in k) or k.endswith('Combined.A') or 'Denoising' in k or 'Depth.Z' in k):continue
            if k not in ch:ch[k]=np.zeros((2160,3840),'f4' if 'Depth.Z' in k else 'f2')
            ch[k][y:y+v.shape[0],x:x+v.shape[1]]=v
    assert len(TL)==12;[put(p) for p in TL]
    for p in sorted(glob.glob('/work/fireside/fix_*.exr'),key=os.path.getmtime): # corrected areas, faded in at the edges
        n,x,y=p[:-4].split('@');x,y=int(x),int(y);q=read(p);h,w_=q['ViewLayer.Depth.Z'].shape;big=9999;W_=30 if 'fix_wood@' in p or 'fix_ivy@' in p else 90;r=np.minimum(np.minimum(np.arange(w_)[None]+(big if x==0 else 0),w_-1-np.arange(w_)[None]+(big if x+w_>=3840 else 0)),np.minimum(np.arange(h)[:,None]+(big if y==0 else 0),h-1-np.arange(h)[:,None]+(big if y+h>=2160 else 0))).astype('f4');f=np.clip((r-3)/W_,0,1);f=f*f*(3-2*f)
        for k in ch:
            if k not in q:continue
            c=ch[k][y:y+h,x:x+w_];v=q[k].astype('f4')
            if 'Combined_' in k:
                old=c.astype('f4');print(k,'edge change',round(float((v-old)[f<.05].mean()),5),'of',round(float(old[f<.05].mean()),5)) if k.endswith('.R') else 0
                ch[k][y:y+h,x:x+w_]=old*(1-f)+v*f
            elif 'Depth' in k:ch[k][y:y+h,x:x+w_]=v
            else:ch[k][y:y+h,x:x+w_]=c.astype('f4')*(1-f)+v*f
        print(p,flush=True)
    al,nr=dn.aux(ch);G={} # raw albedo and normal: smoothing them first wipes out the grain
    for g in GR:G[g]=np.minimum(dn.run(group(ch,g),al,nr,True),200).astype('f2');print(g,G[g].mean(),flush=True)
    G['A']=[ch[x] for x in ch if x.endswith('Combined.A')][0].astype('f2');G['Z']=ch['ViewLayer.Depth.Z'].astype('f2');del ch
    np.savez('den.npz',**G);del G
D=np.load('den.npz');w={k:float(e(k.upper(),v)) for k,v in dict(moon=.5,lamp=1.4,spot=.9,fill=.75,ext=.80).items()};EX=float(e('EXPO',1.1));coal=np.array(eval(e('COAL','(1,1,1)')),'f4');fire=np.array(eval(e('FIRE','(1.05,.98,.92)')),'f4')
yy,xx=np.mgrid[:2160,:3840].astype('f4');ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def box(x0,y0,x1,y1,f):return (ss((xx-x0)/f+.5)*ss((x1-xx)/f+.5)*ss((yy-y0)/f+.5)*ss((y1-yy)/f+.5))[...,None]
def oval(x,y,rx,ry):return ss(1.35-np.hypot((xx-x)/rx,(yy-y)/ry))[...,None]
base=sum(D[g].astype('f4')*w[g] for g in('moon','lamp','spot','fill'));a=np.clip(D['A'].astype('f4'),0,1);X0,SW,SH=704,840,1552
ext=np.load('/work/fireside/ext4k.npy')[:SH,:SW];tr=1-a[:SH,X0:X0+SW];base[:SH,X0:X0+SW]+=ext*tr[...,None]*w['ext'];tr.astype('f4').tofile('trans.f32')
def blur(I,s,f):b=cv2.resize(I,(3840//f,2160//f),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(b,(0,0),s/f);return cv2.resize(b,(3840,2160),interpolation=cv2.INTER_LINEAR)
# relief: a fixed map worked out from the whole picture, applied to every light alike, so nothing can flicker
tot=base+sum(D[g].astype('f4') for g in('fireL','fireM','fireR'))*fire+D['coal'].astype('f4')*coal;Lg=np.log2(np.maximum(tot@np.array([.2126,.7152,.0722],'f4'),1e-4)+.004);bg=cv2.resize(cv2.GaussianBlur(cv2.resize(Lg,(960,540),interpolation=cv2.INTER_AREA),(0,0),13),(3840,2160),interpolation=cv2.INTER_LINEAR);fg=cv2.GaussianBlur(Lg,(0,0),3.2);REL=np.exp2(np.clip(float(e('K1',.42))*np.clip(fg-bg,-1.6,1.3)+float(e('K2',.55))*np.clip(Lg-fg,-.8,.8),-1,.9))[...,None];base*=REL;del tot,Lg,bg,fg
hi=np.minimum(np.maximum(base-.8,0),12);base+=blur(hi,10,2)*.10+blur(hi,36,4)*.09+blur(hi,130,8)*.09
vg=1-.18*np.clip(((xx-2050)/2300)**2+((yy-1080)/1500)**2,0,1.4);s=np.clip((840-xx)/600,0,1);vg*=1-.45*s*s*(3-2*s);vg=vg[...,None]
def out(I,n):np.ascontiguousarray((np.maximum(I,0)*EX*vg).transpose(0,2,1),'f4').tofile(n)
out(base,'base.f32')
for g in('fireL','fireM','fireR'):out(D[g].astype('f4')*fire*REL,g+'.f32')
out(D['coal'].astype('f4')*coal*REL,'coal.f32');print('ok',base.mean())
