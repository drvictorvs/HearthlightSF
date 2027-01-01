"""The factions' emblems as the coins of Transit Report's loading screen: python3 coins.py OUTDIR     writes <faction>-coin.swf, for Interface/TransitReport/Defaults of the patch
Transit Report loads one of these seven files for the character badge and the loading indicator when its theme is a faction. A file is a stage of 512 x 512 whose first
frames play in a loop. Ours have the emblem of the mission log (art/skills.py) and a band of light that crosses it every three seconds. The band is made of plain faces under
an outline, so that no picture lies under a mask. The movies are our own from the first byte on; nothing of the original's files is in them."""
import sys,os,struct
sys.path[:0]=['/work/core/hl','/work/core/s1','/work/core','/work/art']
from skillicons import *
from skillicons import _lossless
from tools22 import WriteBits as WriteBits_
COINS={'constellation':'Constellation','crimson-fleet':'Blackfleet','freestar-collective':'Freestar','house-varuun':'VaruunCoin','ryujin-industries':'RyujinCoin','trackers-alliance':'TrackersAlliance','united-colonies':'UnitedColonies'}
SIZE,ROOM,PICTURE=512,470,320                        # the stage, the emblem's longer side on it, and in pixels
LOOP,SWEEP=90,46                                     # frames at 30 a second
def face(k,rings,rgba):
    """a shape of one colour: closed rings of points in units of the stage"""
    P=[[(round(x*20),round(y*20)) for x,y in r] for r in rings];X=[p[0] for r in P for p in r];Y=[p[1] for r in P for p in r];o=[];put=lambda n,v:o.append(format(v&((1<<n)-1),'0%db'%n));put(4,1);put(4,0)
    need=lambda *v:max(max(abs(q).bit_length()+1 for q in v),2)
    for r in P:
        x,y=r[0];n=need(x,y);put(6,2|1);put(5,n);put(n,x);put(n,y);put(1,1)       # move, and the face to the left
        for (a,b),(c,d) in zip(r,r[1:]+r[:1]):
            if (a,b)!=(c,d):n=need(c-a,d-b);put(2,3);put(4,n-2);put(1,1);put(n,c-a);put(n,d-b)
    put(6,0);z=''.join(o);z+='0'*(-len(z)%8);w=WriteBits_();w.group(min(X),max(X),min(Y),max(Y))
    return tag(32,w16(k)+w.done()+b'\1\0'+bytes(rgba)+b'\0'+int(z,2).to_bytes(len(z)//8,'big'))
def outline(a,bed):
    """the casting without its dark bed, as rings of points in pixels"""
    m=(a>200).astype(np.uint8);m=cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*bed+1,)*2));C,_=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);return [cv2.approxPolyDP(c,.8,True)[:,0].astype(float)+.5 for c in C if cv2.contourArea(c)>30]
def coin(name,path):
    p=IC+'factions/%s.npz'%name;f=np.load(p);b=f['box'];im,_=picture(p,most=PICTURE);h,w=im.shape[:2];z=ROOM/max(w,h);x,y=(SIZE-w*z)/2,(SIZE-h*z)/2
    ref,raw=_lossless(1,arr=im);R=[q*z+(x,y) for q in outline(im[...,3],max(2,round(2.2*max(w,h)/max(b[2:]))))]
    band=lambda k,c,r,al:face(k,[[(c-r+190,-20),(c+r+190,-20),(c+r-190,SIZE+20),(c-r-190,SIZE+20)]],(255,238,206,al))
    o=[tag(69,b'\x08\0\0\0'),tag(9,b'\0\0\0'),raw,box_shape(2,ref,x,y,w*z,h*z),tag(39,w16(8)+w16(1)+put(1,2)+SHOW+END),face(3,R,(255,255,255,255))]+[band(4+i,0,r,a) for i,(r,a) in enumerate(((62,26),(44,30),(28,36),(12,40)))]
    at=lambda i:mat(1,1,round(20*(-320+(SIZE+640)*(.5-.5*math.cos(math.pi*i/SWEEP)))),0)
    o+=[put(1,8),tag(26,bytes([2|4|64])+w16(2)+w16(3)+mat(1,1,0,0)+w16(6))]+[tag(26,bytes([2|4])+w16(3+i)+w16(4+i)+at(0)) for i in range(4)]+[SHOW]
    for i in range(1,LOOP):o+=([tag(26,bytes([1|4])+w16(3+j)+at(i)) for j in range(4)] if i<=SWEEP else [])+[SHOW]
    w_=WriteBits_();w_.group(0,SIZE*20,0,SIZE*20);body=w_.done()+struct.pack('<HH',30*256,LOOP)+b''.join(o)+END;open(path,'wb').write(b'CWS\x0e'+struct.pack('<I',len(body)+8)+zlib.compress(body,9))
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True)
    for n,q in COINS.items():coin(q,sys.argv[1]+'/%s-coin.swf'%n);print(n,os.path.getsize(sys.argv[1]+'/%s-coin.swf'%n)>>10,'KB')
