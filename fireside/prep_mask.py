import sys;sys.path.insert(0,'/work/fireside')
from view import *
ch=read('/work/fireside/mask.exr');k=[x for x in ch if x.endswith('Combined.R')][0][:-1];I=np.dstack([ch[k+c] for c in'RGB']).astype('f4');I=np.clip(I,0,1);print(I.shape) # placed at (2600,960)
def cut(x,y,w,h,c):
    o=np.zeros((h,w),'f4');a=I[y-960:y-960+h,x-2600:x-2600+w,c];o[:a.shape[0],:a.shape[1]]=a;return o
FX0,FY1,FRW,FRH=2704,1452,708,609;FY0=FY1-FRH
def big(c):
    o=np.zeros((FRH,FRW),'f4');d=960-FY0;o[d:]=I[0:FRH-d,FX0-2600:FX0-2600+FRW,c];return o
big(1).tofile('maskA.f32');big(0).tofile('maskB.f32');np.ascontiguousarray(I[0:560,40:860,2]).tofile('maskS.f32');cv2.imwrite('m.png',(I[:,:,::-1]*255).astype('u1'))
