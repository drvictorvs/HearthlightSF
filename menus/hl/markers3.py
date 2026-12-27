"""Puts the jewels of art/markers.py into playerhudcomponents: compass markers, the player's own marker, enemy, grenade and mine, and the
stone for recovering suit protection. python3 markers3.py in.gfx out.gfx. Only the pictures of shapes change; every clip keeps its children."""
import sys;sys.path[:0]=['/work/core/hl','/work/art','/work/core','/work/core/s1']
import icons3 as K3
from icons3 import *
from meters3 import with_cx
SC=2;ART='/work/art/out/mk/%s.npz'
SAME={1:'1',14:'14',2:'2',12:'2',15:'2',21:'2',9:'9',18:'9',10:'10',19:'10',11:'9',20:'9',7:'7',3:'3',5:'5',16:'16',17:'17',50:'50',57:'57',41:'41',28:'28',30:'30',36:'36',32:'32',34:'34',38:'38',23:'23',24:'24',45:'45',61:'61',48:'48',55:'55'}
BANG={1376:'1376',1377:'1377',1379:'1379',1380:'1380',1382:'glow'}
def fit(im,w,h):
    """10 px a unit down to SC, colours weighted by cover, a little crisper because it is seen at 13 to 40 px"""
    P=im.astype(np.float32)/255;P[...,:3]*=P[...,3:];P=cv2.resize(P,(w,h),interpolation=cv2.INTER_AREA);a=P[...,3:].copy();P=np.clip(P+.45*(P-cv2.GaussianBlur(P,(0,0),.9)),0,a);c=np.where(a>1e-4,P[...,:3]/np.maximum(a,1e-4),0);return np.dstack([np.clip(c[...,::-1],0,1),a]).__mul__(255).round().clip(0,255).astype(np.uint8)
GAIN={'48':(1.06,.52,.46),'1380':(1.02,.80,.76),'1377':(1.02,.80,.76)}      # the warnings: a red that is seen at once
def piece(n):
    z=np.load(ART%n);im=z['im'].copy();im[...,:3]=np.clip(im[...,:3]*np.array(GAIN.get(n,(1,1,1)),np.float32),0,255);x,y,w,h=(float(v) for v in z['box']);W=int(np.ceil(w*SC));H=int(np.ceil(h*SC));q=np.zeros((round(H/SC*10),round(W/SC*10),4),np.uint8);q[:im.shape[0],:im.shape[1]]=im[:q.shape[0],:q.shape[1]];return fit(q,W,H),x,y,W/SC,H/SC
def glow():
    """the red light around the grenade that blinks when it is about to go off"""
    z=np.load(ART%'1380');im=z['im'];x,y,w,h=(float(v) for v in z['box']);m=60;a=np.pad(im[...,3].astype(np.float32)/255,m);d=cv2.distanceTransform((a<.5).astype(np.uint8),cv2.DIST_L2,5)/10;g=np.exp(-(d/2.1)**1.6)*(1-a)*.95
    o=np.dstack([np.full_like(g,255),np.full_like(g,52),np.full_like(g,30),g*255]);W=int(np.ceil(a.shape[1]/10*SC));H=int(np.ceil(a.shape[0]/10*SC));q=np.zeros((round(H/SC*10),round(W/SC*10),4),np.float32);q[:o.shape[0],:o.shape[1]]=o;return fit(q,W,H),x-m/10,y-m/10,W/SC,H/SC
def plus(M,k):
    """the stone of the other conditions with a cross cut into it"""
    box=shape(*M.db[k])[0];a,x0,y0,w,h,col=cov(M,k,box);fill=binary_fill_holes(a>.5).astype(np.float32);c=[v/2*K for v in(w,h)]
    s=cairo.ImageSurface(cairo.FORMAT_A8,a.shape[1],a.shape[0]);g=cairo.Context(s);g.translate((box[0]+box[1])/40-x0<0 and c[0] or ((box[0]+box[1])/40-x0)*K,((box[2]+box[3])/40-y0)*K);g.scale(K,K)
    A,B,Q=5.9,1.65,.7
    for i in range(2):
        g.new_sub_path()
        for x,y,t in((B-Q,-A+Q,-90),(B-Q,A-Q,0),(-B+Q,A-Q,90),(-B+Q,-A+Q,180)):g.arc(x,y,Q,math.radians(t),math.radians(t+90))
        g.close_path();g.fill();g.rotate(math.pi/2)
    sign=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(a.shape[0],s.get_stride())[:,:a.shape[1]].astype(np.float32)/255;q,al=gem(cv2.GaussianBlur(fill,(0,0),1.2),sign,col,2);return raster(q,al,w,h),x0,y0,w,h
PALE=((112,112,112),(112,140,146))
def run(src):
    open('/work/tmp/_m.swf','wb').write(src);M=Movie('/work/tmp/_m.swf');hd,ts=unpack(src);o=M.cls['MineIcon_29']-1378;W={**SAME,**{k+o:v for k,v in BANG.items()},128:'plus'};used={u16(b) for t,b,_ in ts if len(b)>1};nid=max([7100]+[q+1 for q in used if 7000<=q<60000]);out=[];have={};n=0
    for t,b,h in ts:
        k=u16(b) if len(b)>1 else -1
        if k in W and t in(2,22,32,83):
            v=W[k]
            if v not in have:im,*box=glow() if v=='glow' else plus(M,k) if v=='plus' else piece(v);ref,raw=lossless(nid,arr=im);nid+=1;out.append(raw);have[v]=(ref,box)
            ref,box=have[v];out.append(box_shape(k,ref,*box));n+=1
        elif t==39 and k==40:                               # the flash of the other planet's marker painted its clips in one colour
            q=[b[:4]];at={}
            for a,v,hh in tags(b,4):
                if a in(26,70):
                    p=obj(a,v)
                    if p[0]:at[p[2]]=p[0]
                    c=p[4]
                    if p[0]==29:q.append(tag(a,with_cx(a,v,lambda c:((256,256,256,256),(0,0,0,0)))));continue      # the walnut under it is solid, like that of the other markers
                    if c and max(c[0][:3])==0 and max(c[1][:3])>0:
                        al=c[0][3];v2=with_cx(a,v,lambda c,al=al,ch=at.get(p[2]):((*PALE[0],al),(*PALE[1],0)) if ch in(31,33) else ((256,256,256,al),(0,0,0,0)));q.append(tag(a,v2));continue
                q.append(hh+v)
            out.append(tag(39,b''.join(q)))
        else:out.append(h+b)
    return pack(src,hd,out),n
if __name__=='__main__':
    r,n=run(open(sys.argv[1],'rb').read());open(sys.argv[2],'wb').write(r);print(sys.argv[2],n,'shapes',len(r)>>10,'KB')
