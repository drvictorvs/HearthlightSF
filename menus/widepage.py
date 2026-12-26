"""The menu frame for wide screens: python3 widepage.py menu.swf OUTDIR        (menu.swf: any finished menu with the 1920 x 1080 page frame)
Lays the page picture out over 2580 units, the width a 3440x1440 screen shows: corners, plaques and everything on the left stay as they are, the shade between them
is spread, and the rails go on with their own wood. Writes hearthlight_wide.swf, which HearthlightPage.as loads on such screens only."""
import sys,os,zlib,struct;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1']
import numpy as np,cv2
from movie import *
WIDE=2580;SC=1.5;S=2                     # units; pixels for each unit in the result and in the page picture
def bitmap(path):
    """the biggest picture of the movie, RGBA float, colours not multiplied by the cover"""
    best=None
    for t,b,_ in unpack(open(path,'rb').read())[1]:
        if t==36 and b[2]==5:
            w,h=u16(b,3),u16(b,5)
            if best is None or w*h>best[0]*best[1]:best=(w,h,b)
    w,h,b=best;assert (w,h)==(1920*S,1080*S),(w,h);a=np.frombuffer(zlib.decompress(b[7:]),np.uint8).reshape(h,w,4).astype(np.float32);return a[...,[1,2,3,0]]      # stored ARGB, multiplied
def col(a,x):
    """columns at the given places, between the pixels"""
    x=np.clip(x,0,a.shape[1]-1);i=np.minimum(x.astype(int),a.shape[1]-2);f=(x-i).astype(np.float32)[None,:,None];return a[:,i]*(1-f)+a[:,i+1]*f
def build(a):
    L,R,C0,C1=480*S,1440*S,858*S,1062*S;G=(WIDE-1920)*S;W=WIDE*S;x=np.arange(W,dtype=np.float64)+.5
    # shade, title line and marks: left, middle and right as they are, spread in between
    src=np.interp(x,[0,L,C0+G/2,C1+G/2,R+G,W],[0,L,C0,C1,R,1920*S])-.5;o=col(a,src)
    # rails at their own size: the piece next to the plaque comes once more, faded into itself
    F=48*S;rail=o.copy();h=G//2
    def blend(dst0,s0,n,ramp0,ramp1):
        k=np.ones(n,np.float32)
        if ramp0:k[:F]=np.linspace(0,1,F)
        if ramp1:k[-F:]=np.minimum(k[-F:],np.linspace(1,0,F))
        rail[:,dst0:dst0+n]=rail[:,dst0:dst0+n]*(1-k)[None,:,None]+a[:,s0:s0+n]*k[None,:,None]
    n=C0-L;assert n>=h+F,(n,h)
    rail[:,L:L+n]=a[:,L:C0];blend(C0+h-n,L,n,True,False)
    n=R-C1;rail[:,R+G-n:R+G]=a[:,C1:R];blend(C1+h,C1,n,False,True)
    y=(np.arange(a.shape[0])+.5)/S;d=np.minimum(y,1080-y);m=np.clip((30-d)/5,0,1).astype(np.float32)[:,None,None];return o*(1-m)+rail*m
def lossless(k,a):
    h,w=a.shape[:2];q=a[...,[3,0,1,2]].astype(np.uint8);return tag(36,w16(k)+b'\x05'+w16(w)+w16(h)+zlib.compress(q.tobytes(),9))
def movie(a,hd):
    from rack import rect_shape,put
    h,w=a.shape[:2];d=hd+tag(69,struct.pack('<I',8))+tag(9,b'\0\0\0')+lossless(1,a)+rect_shape(2,(1,w,h),(0,0,WIDE,1080))+tag(39,w16(3)+w16(1)+put(2,1)+tag(1,b'')+tag(0,b''))+put(3,1,cx=None)+tag(1,b'')+tag(0,b'');return b'CWS\x14'+w32(len(d)+8)+zlib.compress(d,9)
if __name__=='__main__':
    a=build(bitmap(sys.argv[1]));w,h=round(WIDE*SC),round(1080*SC);b=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);r=np.random.default_rng(7).random((h,w,1)).astype(np.float32)
    b=np.floor(np.clip(b,0,254.99)+r*(b[...,3:]<254.5)+.5*(b[...,3:]>=254.5));b=np.clip(b,0,255);b[...,:3]=np.minimum(b[...,:3],b[...,3:])
    p=sys.argv[2]+'/hearthlight_wide.swf';hd=unpack(open(sys.argv[1],'rb').read())[0];assert hd[-2:]==b'\1\0';open(p,'wb').write(movie(b,hd));cv2.imwrite('/work/tmp/wide_page.png',np.dstack([np.where(b[...,3:]>0,b[...,2::-1]*255/np.maximum(b[...,3:],1),0),b[...,3]]).clip(0,255).astype(np.uint8));print(p,os.path.getsize(p)>>10,'KB')
