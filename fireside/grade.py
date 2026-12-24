# quick look: denoise once, then try balances
import sys,os,cv2,numpy as np;sys.path.insert(0,'/work/fireside')
from view import *;import dn
GR=['fireL','fireM','fireR','coal','moon','lamp','spot','fill']
def groups(p):
    n=p[:-4]+'.npz'
    if os.path.exists(n) and os.path.getmtime(n)>os.path.getmtime(p):return dict(np.load(n))
    ch=read(p);al,nr=dn.aux(ch);G={g:np.minimum(dn.run(group(ch,g),al,nr,True),200) for g in GR};G['A']=[ch[x] for x in ch if x.endswith('Combined.A')][0].astype('f4');G['Z']=ch['ViewLayer.Depth.Z'].astype('f4');np.savez(n,**G);return G
def bloom(I):
    h,w=I.shape[:2];hi=np.minimum(np.maximum(I-.8,0),12);o=0
    for s,k in((w/384,.10),(w/107,.09),(w/30,.09)):o=o+cv2.GaussianBlur(hi,(0,0),s)*k
    return I+o
def clarity(I,k1=.30,k2=.35):
    """brings out relief: local contrast on a scale of a few centimetres, then of a few millimetres. a fixed map, so it can't flicker"""
    h,w=I.shape[:2];L=np.log2(np.maximum(I@np.array([.2126,.7152,.0722],'f4'),1e-4)+.004);b=cv2.GaussianBlur(cv2.resize(L,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),w/3840*52/4);b=cv2.resize(b,(w,h),interpolation=cv2.INTER_LINEAR);f=cv2.GaussianBlur(L,(0,0),w/3840*3.2)
    return np.exp2(np.clip(k1*np.clip(f-b,-1.6,1.3)+k2*np.clip(L-f,-.8,.8),-1,.9))[...,None]
def mix(G,ex=1,ext=None,k1=.30,k2=.35,pw=1.08,sat=1.22,**w):
    I=0
    for g in GR:
        k=np.array(w.get(g,w.get('fire',1) if g.startswith('fire') else 1),'f4');I=I+G[g]*k
    a=np.clip(G['A'],0,1)[...,None];I=I+(1-a)*(np.array([.012,.026,.062],'f4') if ext is None else ext);h,wd=I.shape[:2]
    I=I*clarity(I,k1,k2);return tone(bloom(I)*ex,1.0,sat,pw)
if __name__=='__main__':
    G=groups(sys.argv[1]);kw=eval('dict(%s)'%sys.argv[3]);cv2.imwrite(sys.argv[2],(mix(G,**kw)[:,:,::-1]*255+.5).astype('u1'))
