import sys;sys.path.insert(0,'/work/fireside')
from view import *;import dn
p=sys.argv[1];ch=read(p);al,nr=dn.aux(ch);al=dn.run(al,hdr=False);nr=dn.run(nr,hdr=False);k=[x for x in ch if x.endswith('Combined.R')][0][:-1];I=np.dstack([ch[k+c] for c in'RGB']).astype('f4');I=dn.run(np.minimum(I,60),al,nr,True);a=np.clip(ch[k+'A'].astype('f4'),0,1)[...,None];Z=ch['ViewLayer.Depth.Z'].astype('f4');h,w=Z.shape
yy=np.linspace(0,1580/2160,h)[:,None,None];xx=np.linspace(704/3840,1600/3840,w)[None,:,None];L=lambda *c:np.array(c,'f4');t=np.clip(yy/.42,0,1)**1.25;sky=(1-t)*L(.0125,.027,.078)+t*L(.052,.066,.128);sky=sky+np.exp(-((yy-.375)/.055)**2-((xx-.325)/.07)**2)*L(.060,.034,.022)
rng=np.random.default_rng(4);r=np.zeros((h,w),'f4');n=int(150);q=(w/896)
for i in range(n):
    x,y=rng.uniform(0,w),rng.uniform(0,h*.42);s=rng.uniform(.55,1.0)*q;b=rng.uniform(.03,.20)*(1.8 if rng.random()<.08 else 1);X0,Y0=int(x),int(y)
    for j in range(max(0,Y0-3),min(h,Y0+4)):
        for i_ in range(max(0,X0-3),min(w,X0+4)):r[j,i_]+=b*np.exp(-((i_-x)**2+(j-y)**2)/(2*s*s))
sky=sky+r[...,None]*L(.75,.85,1)
hz=(1-np.exp(-np.maximum(Z-11,0)/95))[...,None];hz[Z>1e4]=0;em=np.clip(I.max(2,keepdims=True)-.6,0,1);I=I*(1-hz*(1-em))+L(.044,.058,.115)*hz*a*(1-em);g=np.maximum(I-.7,0);o=I+(1-a)*sky
for s,kk in((2.5,.22),(9,.20),(30,.20)):o=o+cv2.GaussianBlur(np.minimum(g,8),(0,0),s*q)*kk
np.save(sys.argv[2],np.maximum(o,0).astype('f4'));cv2.imwrite(sys.argv[3],(tone(o,1.1)[:,:,::-1]*255+.5).astype('u1'));print(o.mean((0,1)))
