"""Puts Hearthlight's own badge where Transit Report's animation was: python3 badgein.py in.swf out.swf"""
import sys;sys.path[:0]=['/work/hl','/work/core/s1','/work/art']
from swfdraw import Movie
from movie import *
from hudbuild import lossless,box_shape
from tint3 import pack
from tools22 import placement,mat
import cv2,numpy as np
F='/work/art/out/'
def clip(ids,frames,w=71.,step=2):
    """[definitions], body of a sprite: medallion, moving light, metal and glass on top"""
    b=lossless(next(ids),arr=cv2.imread(F+'badge_base.png',-1));bs=next(ids);t=lossless(next(ids),arr=cv2.imread(F+'badge_top.png',-1));ts_=next(ids);D=[b[1],box_shape(bs,b[0],-w,-w,2*w,2*w),t[1],box_shape(ts_,t[0],-w,-w,2*w,2*w)]
    G=np.load(F+'badge_glow.npz')['g'];S=[]
    for g in G:
        r=lossless(next(ids),arr=g[...,[2,1,0,3]]);s=next(ids);D+=[r[1],box_shape(s,r[0],-w,-w,2*w,2*w)];S.append(s)
    q=[];n=0
    for i in range(frames):
        if i%step==0:
            k=S[(i//step)%len(S)]
            if i==0:q+=[placement(bs,1),placement(k,2),placement(ts_,3)]
            else:q.append(tag(26,b'\x03'+w16(2)+w16(k)))          # swap the picture at that depth
        q.append(tag(1,b''))
    return D,w16(frames)+b''.join(q)+tag(0,b'')
def swap(src):
    open('/work/tmp/_b.swf','wb').write(src);M=Movie('/work/tmp/_b.swf');hd,ts=unpack(src)
    im={k for k,(t,b) in M.db.items() if t==36 and u16(b,3)==256==u16(b,5)};sh=set()
    for k,(t,b) in M.db.items():
        if t in(2,22,32,83):
            hit=[a for a,j,e,c in shape(t,b)[1] if a>=64 and u16(b,j+1) in im]
            if hit:assert len(shape(t,b)[1])<=2,k;sh.add(k)
    host={u for s in sh for u,*_ in M.rf.get(s,[])};assert len(im)==len(sh)==120 and len(host)==1;host=host.pop();fr=u16(M.db[host][1],2)
    inner={obj(a,v)[0] for a,v,_ in tags(M.db[host][1],4) if a in(26,70)}-{None};assert inner==sh
    used={u16(b) for t,b,_ in ts if len(b)>1}|set(M.db);ids=(i for i in range(9400,60000) if i not in used);D,body=clip(ids,fr);out=[];done=0
    for t,b,h in ts:
        k=u16(b) if t in(2,22,32,83,36,39,20) else None
        if k in im or k in sh:continue
        if k==host and t==39:out+=D+[tag(39,w16(host)+body)];done+=1;continue
        out.append(h+b)
    assert done==1;return pack(src,hd,out),fr
if __name__=='__main__':
    for f in('loadingmenu.swf','fadermenu.swf'):
        s=open('/work/pub/m/Interface/'+f,'rb').read();r,n=swap(s);open('/work/core/tr_'+f,'wb').write(r);print(f,n,'frames',len(s),'->',len(r))
