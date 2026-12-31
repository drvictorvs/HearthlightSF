"""The menu frame for wide screens: python3 widepage.py menu.swf OUTDIR        (menu.swf: any finished menu with the 1920 x 1080 page frame)
Lays the page picture out over 2580 units, the width a 3440x1440 screen shows: corners, plaques and everything on the left stay as they are, the shade between them
is spread, and the rails go on with their own wood. Writes hearthlight_wide.swf, which HearthlightPage.as loads on such screens only.
python3 widepage.py others DIR OUTDIR [DIR with skillsmenu.swf, name ...]: the pages of the other menus (widemenus.py), as hearthlight_wide_*.swf for HearthlightFrame.as. Painted panels stay in the
middle: what a menu's page has and the empty page of the skill menu doesn't is laid on that one's wide version. The pause menu's hills go on mirrored."""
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
def page(path,size=((3840,2160),(2560,1440))):
    for t,b,_ in unpack(open(path,'rb').read())[1]:
        if t==36 and b[2]==5 and (u16(b,3),u16(b,5)) in size:
            w,h=u16(b,3),u16(b,5);a=np.frombuffer(zlib.decompress(b[7:]),np.uint8).reshape(h,w,4).astype(np.float32)[...,[1,2,3,0]]
            return a if w==1920*S else cv2.resize(a,(1920*S,1080*S),interpolation=cv2.INTER_CUBIC).clip(0,255)
    raise SystemExit('no page picture in '+path)
def middle(a):
    """a 1920 wide picture in the middle of a wide one, its outer columns repeated"""
    g=(WIDE-1920)*S//2;return np.pad(a,((0,0),(g,g),(0,0)),'edge')
def soft(m):
    """a mask that is full a little beyond its parts and fades out over some 30 units, so that the shade around a panel has no edge"""
    g=lambda r:cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_RECT,(2*r*S+1,2*r*S+1)));return np.maximum(cv2.GaussianBlur(g(2).astype(np.float32),(0,0),S),cv2.GaussianBlur(g(14).astype(np.float32),(0,0),8*S))[...,None]
def panels(a,empty,wide):
    """the painted parts of a page on the empty wide one"""
    d=np.abs(a-empty).max(-1)>3;d=cv2.morphologyEx(d.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8));n,lab,st,_c=cv2.connectedComponentsWithStats(cv2.dilate(d,np.ones((9,9),np.uint8)));d*=(st[:,4]>9000)[lab]*(lab>0);d=d.astype(np.uint8);u=(np.arange(1920*S)+.5)/S;k=np.clip(np.minimum(u-46,1884-u)/6,0,1).astype(np.float32)[None,:,None]      # the page's own rims stay out
    m=middle(soft(d)*k);return wide*(1-m)+middle(a)*m
def hills(a):
    """a landscape: it goes on mirrored beside the stage, and the frame's four corners and sides move out"""
    g=(WIDE-1920)*S//2;W=WIDE*S;M=69*S;x=np.arange(W)-g;src=np.where(x<M,2*M-x,np.where(x>=1920*S-M,2*(1920*S-M)-x-1,x));o=a[:,src];r=build(a)      # rails with the plaque in the middle
    y=(np.arange(a.shape[0])+.5)/S;d=np.minimum(y,1080-y);k=np.clip((30-d)/5,0,1).astype(np.float32)[:,None,None];o=o*(1-k)+r*k
    u=np.minimum((np.arange(W)+.5)/S,WIDE-(np.arange(W)+.5)/S)[None,:];d=d[:,None];q=np.minimum(np.minimum(u-36,d+1e4),(u+d-128)*.7);k=np.clip(1-q/10,0,1).astype(np.float32)[...,None];return o*(1-k)+r*k
CUTS=(0,372,2208,WIDE)                   # the three pieces of HearthlightFrame.as: left edge, middle, right edge
def three(a,hd):
    from rack import rect_shape,put
    h,w=a.shape[:2];d=hd+tag(69,struct.pack('<I',8))+tag(9,b'\0\0\0')+lossless(1,a);p=b''
    for i,(x,z) in enumerate(zip(CUTS,CUTS[1:])):d+=rect_shape(2+2*i,(1,w,h),(0,0,z-x,1080),(-x,0,WIDE,1080))+tag(39,w16(3+2*i)+w16(1)+put(2+2*i,1)+tag(1,b'')+tag(0,b''));p+=put(3+2*i,1+i,(1,1,x,0),cx=None)
    d+=p+tag(1,b'')+tag(0,b'');return b'CWS\x14'+w32(len(d)+8)+zlib.compress(d,9)
def finish(a):
    w,h=round(WIDE*SC),round(1080*SC);b=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA);r=np.random.default_rng(7).random((h,w,1)).astype(np.float32)
    b=np.floor(np.clip(b,0,254.99)+r*(b[...,3:]<254.5)+.5*(b[...,3:]>=254.5));b=np.clip(b,0,255);b[...,:3]=np.minimum(b[...,:3],b[...,3:]);return b
def others(D,O,B=None,*names):
    B=B or D;hd=unpack(open(B+'/skillsmenu.swf','rb').read())[0][:-2]+b'\1\0';empty=page(B+'/skillsmenu.swf');wide=build(empty);p=lambda f:page(D+'/'+f+'.swf')
    P=dict(skills=lambda:wide,bench=lambda:build(p('armorcraftingmenu')),research=lambda:build(p('researchmenu')),pause=lambda:hills(p('pausebackgroundassets')))
    P.update({k:(lambda f=f:panels(p(f),empty,wide)) for k,f in dict(data='datamenu',status='statusmenu',status_lrg='statusmenu_lrg',mission='missionmenu',mission_lrg='missionmenu_lrg',crew='shipcrewmenu').items()})
    for k,f in P.items():
        if names and k not in names:continue
        q=O+'/hearthlight_wide_%s.swf'%k;open(q,'wb').write(three(finish(f()),hd));print(q,os.path.getsize(q)>>10,'KB')
if __name__=='__main__':
    if sys.argv[1]=='others':others(*sys.argv[2:]);sys.exit()
    b=finish(build(bitmap(sys.argv[1])))
    p=sys.argv[2]+'/hearthlight_wide.swf';hd=unpack(open(sys.argv[1],'rb').read())[0];assert hd[-2:]==b'\1\0';open(p,'wb').write(movie(b,hd));cv2.imwrite('/work/tmp/wide_page.png',np.dstack([np.where(b[...,3:]>0,b[...,2::-1]*255/np.maximum(b[...,3:],1),0),b[...,3]]).clip(0,255).astype(np.uint8));print(p,os.path.getsize(p)>>10,'KB')
