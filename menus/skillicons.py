"""The skills' badges and the factions' emblems of art/skills.py in the game's own libraries: python3 skillicons.py DIR     (writes skillpatches.swf, .gfx and _lrg.swf, factions.swf and .gfx)
  skillpatches   every menu that shows a skill loads it: the skill menu, its replacements, the data menu, the HUD. A badge lies under the skill's sign. The sign stays the
                 same through the ranks and the badge changes: plain leather with a sign of lead for a skill that isn't learned (dimmed where it can't be learned yet),
                 then its group's enamel, lighter and with a richer rim at each rank. The menus' own frames, outlines and labels stay as they are.
  factions       only the coloured emblems (...ColorIcon), which the quest log uses. The plain ones are dyed by other menus.
       python3 skillicons.py DIR textures                the large badge of a skill's page: DIR/Textures/Interface/SkillPatches/<skill>_Full_Rank0.dds to _Rank4.dds"""
import sys,os,struct
sys.path[:0]=['/work/core/hl','/work/core/s1','/work/core','/work/art']
from iconsin import *
from hudbuild import lossless as _lossless
from tools22 import mat,cxform
from resize import prune
from rack import Mov
IC='/work/art/out/ic/';SAFE=((256,256,256,255),(0,0,0,0));DIM=((150,150,158,255),(0,0,0,0))
GROUP={'1':'Combat','2':'Science','3':'Technology','4':'Physical','5':'Social'}
SIGN=.76;PX=2.3;LIFT=dict(Physical=2.5,Combat=-1.5)                    # a sign's unit in the badge's units; pixels for a unit of the menu; how far a sign lies below the middle
def lead(im):
    """the same casting in lead: BGRA or RGBA, straight colours"""
    o=im.astype(np.float32);g=o[...,:3].max(-1)*.55+o[...,:3].mean(-1)*.45;t=np.clip(g/255,0,1)[...,None]**.9;w=np.float32([156,152,146]);hi=np.float32([232,228,220]);c=t*w*1.25;c=c+(hi-c)*np.clip((t-.72)/.28,0,1)*.7;o[...,:3]=np.clip(c,0,255);return o.round().astype(np.uint8)
def skill(n):
    """'Combat_Dueling' or '1_Default': its group and the file of its sign"""
    a=n.split('_')[0];return GROUP.get(a,a),IC+'skills/%s.npz'%n
class Library:
    def __init__(s,src):
        s.src=open(src,'rb').read();s.hd,s.ts=unpack(s.src);s.M=Movie(src);s.defs=[];s.out={};s.n=max([9000]+[u16(b)+1 for t,b,_ in s.ts if len(b)>1 and t in(2,22,32,39,20,36,83)])
    def shape(s,im,x,y,w,h):
        ref,raw=_lossless(s.n,arr=im);k=s.n+1;s.n+=2;s.defs+=[raw,box_shape(k,ref,x,y,w,h)];return k
    def write(s,path):
        first=next(i for i,(t,b,_) in enumerate(s.ts) if t==39 and u16(b) in s.out);o=[]
        for i,(t,b,h) in enumerate(s.ts):
            if i==first:o+=s.defs
            o.append(tag(39,s.out[u16(b)]) if t==39 and u16(b) in s.out else h+b)
        open(path,'wb').write(pack(s.src,s.hd,o));M=Mov(path);open(path,'wb').write(prune(M.out()))
put=lambda d,k,cx=SAFE,z=1.,x=0.,y=0.:tag(26,bytes([2|4|8])+w16(d)+w16(k)+mat(z,z,round(x*20),round(y*20))+cxform(*cx))
gone=lambda d:tag(28,w16(d));SHOW=tag(1,b'');END=tag(0,b'')
def patches(src,out):
    L=Library(src);B={};n=0
    for g in GROUP.values():
        for r in range(5):im,b=picture(IC+'badges/%s%d.npz'%(g,r),scale=PX/6.);B[g,r]=L.shape(im,*b)
    done={}
    for c,k in sorted(L.M.cls.items()):
        if not c.startswith('Patch_') or c.startswith(('Patch_Container','Patch_Icon')):continue
        g,p=skill(c[6:]);body=L.M.db[k][1];lab=[v.split(b'\0')[0].decode() for a,v,_ in tags(body,4) if a==43];assert lab[:6]==['Unavailable','Available','Rank1','Rank2','Rank3','Rank4'] and len(lab)==u16(body,2),c
        im,(x,y,w,h)=picture(p,scale=PX*SIGN/4.2);e=LIFT.get(g,0);box=(x*SIGN,y*SIGN+e,w*SIGN,h*SIGN);a,m=L.shape(im,*box),L.shape(lead(im),*box);q=w16(k)+w16(len(lab))
        for i,l in enumerate(lab):                                     # a depth for each state: some players keep what lies at a depth when they go back
            q+=tag(43,l.encode()+b'\0')
            if i==0:q+=put(1,B[g,0],DIM)+put(10,m,DIM)
            elif i==1:q+=gone(1)+gone(10)+put(2,B[g,0])+put(11,m)
            elif i==2:q+=gone(2)+gone(11)+put(3,B[g,1])+put(12,a)
            elif i<6:q+=gone(i)+put(i+1,B[g,i-1])
            q+=SHOW
        L.out[k]=q+END;n+=1
    for c,k in L.M.cls.items():                                        # the large badge where a skill has no texture of its own
        if c.startswith('PatchFull_'):
            g,p=skill(c[10:] if c!='PatchFull_Default' else '1_Default');L.out[k]=w16(k)+w16(1)+put(1,L.shape(*big(g,2,p)))+SHOW+END
    L.write(out);return n
def big(g,r,p,size=(300,386),unit=5.2,px=1.3):
    """badge and sign as one picture, RGBA, and its box"""
    w,h=size;o=compose(g,r,p,round(w*px),round(h*px),unit*px);return o,-w/2,-h/2,w,h
def compose(g,r,p,W,H,u):
    """badge r of a group with a sign on it, middle in the middle, u pixels for a unit of the badge"""
    o=np.zeros((H,W,4),np.float32)
    for q,z,e in((IC+'badges/%s%d.npz'%(g,r),1.,0.),(p,SIGN,LIFT.get(g,0))):
        f=np.load(q);im=f['im'];x,y,w,h=(float(v) for v in f['box'])
        if r==0 and z!=1:im=lead(im)
        k=im.shape[1]/w;m=u*z/k;a=im.astype(np.float32);a[...,:3]*=a[...,3:]/255;A=np.float32([[m,0,W/2+x*u*z+(m-1)/2],[0,m,H/2+(y*z+e)*u+(m-1)/2]])
        if m<1:a=cv2.GaussianBlur(a,(0,0),max(.01,.42*(1/m-.6))) if m<.85 else a
        a=np.clip(cv2.warpAffine(a,A,(W,H),flags=cv2.INTER_CUBIC),0,255);o=a+o*(1-a[...,3:]/255)
    c=np.clip(o[...,:3]*255/np.maximum(o[...,3:],1),0,255);c[o[...,3]<3]=0;return np.dstack([c,o[...,3]]).round().astype(np.uint8)
FIT=dict(Missions=(37,27),Blackfleet=(26.5,30.5),TerranArmada=(27,30),Activities=(30,27))      # half the room of an emblem in the quest log, where it isn't 27 x 27
def emblems(src,out,px=2.):
    L=Library(src);n=0
    for c,k in L.M.cls.items():
        if not c.endswith('ColorIcon'):continue
        p=IC+'factions/%s.npz'%c[:-9];b=np.load(p)['box'];hw,hh=FIT.get(c[:-9],(27.5,27.5));z=min(2*hw/b[2],2*hh/b[3]);im,(x,y,w,h)=picture(p,scale=px*z/4.);L.out[k]=w16(k)+w16(1)+put(1,L.shape(im,-w*z/2,-h*z/2,w*z,h*z))+SHOW+END;n+=1
    assert n==11,n;L.write(out);return n
def dxt5(im):
    """RGBA, straight colours, sides divisible by 4, as a DDS file. Ends on the main axis of each block's colours, then two rounds of least squares: much cleaner gold rims than Pillow's"""
    H,W=im.shape[:2];B=im.reshape(H//4,4,W//4,4,4).swapaxes(1,2).reshape(-1,16,4).astype(np.float32);C,A=B[...,:3],B[...,3];n=len(B);w=A/255+1e-4
    q=lambda e:np.clip((e*np.float32([31,63,31])/255).round(),0,(31,63,31)).astype(np.int32);full=lambda k:np.stack([k[...,0]<<3|k[...,0]>>2,k[...,1]<<2|k[...,1]>>4,k[...,2]<<3|k[...,2]>>2],-1).astype(np.float32);word=lambda k:k[:,0]<<11|k[:,1]<<5|k[:,2]
    m=(C*w[...,None]).sum(1)/w.sum(1)[:,None];D=C-m[:,None];v=np.linalg.eigh(np.einsum('nij,nik,ni->njk',D,D,w))[1][...,2];t=np.einsum('nij,nj->ni',D,v);t=np.where(A>8,t,0);e0,e1=m+v*t.max(1)[:,None],m+v*t.min(1)[:,None]
    T=np.float32([1,0,2/3,1/3]);best=np.full(n,np.inf);K=np.zeros((n,2),np.int64);I=np.zeros((n,16),np.int64)
    for _ in range(3):
        a,b=q(e0),q(e1);sw=word(a)<word(b);a[sw],b[sw]=b[sw],a[sw].copy();fa,fb=full(a),full(b);P=fa[:,None]*T[:,None]+fb[:,None]*(1-T)[:,None];d=((C[:,:,None]-P[:,None])**2).sum(-1);i=d.argmin(-1);i[word(a)==word(b)]=0;e=(np.take_along_axis(d,i[...,None],2)[...,0]*w).sum(1)
        u=e<best;best[u]=e[u];K[u]=np.stack([word(a),word(b)],-1)[u];I[u]=i[u]
        s=T[i];aa,bb,ab=(s*s*w).sum(1),((1-s)**2*w).sum(1),(s*(1-s)*w).sum(1);X,Y=np.einsum('ni,nij->nj',s*w,C),np.einsum('ni,nij->nj',(1-s)*w,C);det=aa*bb-ab*ab;ok=det>1e-3;g=np.where(ok,det,1)[:,None]
        e0=np.where(ok[:,None],(X*bb[:,None]-Y*ab[:,None])/g,fa);e1=np.where(ok[:,None],(Y*aa[:,None]-X*ab[:,None])/g,fb)
    hi,lo=A.max(1),A.min(1);flat=hi==lo;r=np.where(flat,1,hi-lo);l=((A-lo[:,None])/r[:,None]*7).round().astype(np.int64);J=np.where(l==7,0,np.where(l==0,1,8-l));J[flat]=0
    o=np.zeros(n,np.dtype([('a0','u1'),('a1','u1'),('ai','u1',6),('c','<u2',2),('ci','<u4')]));o['a0'],o['a1']=hi,lo;z=(J.astype(np.uint64)<<(3*np.arange(16,dtype=np.uint64))).sum(1)
    for k in range(6):o['ai'][:,k]=z>>np.uint64(8*k)&np.uint64(255)
    o['c']=K;o['ci']=(I.astype(np.uint64)<<(2*np.arange(16,dtype=np.uint64))).sum(1)
    return b'DDS '+struct.pack('<7I44x',124,0x81007,H,W,W*H,0,0)+struct.pack('<2I4s5I',32,4,b'DXT5',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+o.tobytes()
def textures(out):
    """the large badge of a skill's page; a page shows it at most 450 units high"""
    d=out+'/Textures/Interface/SkillPatches/';os.makedirs(d,exist_ok=True);L=[os.path.basename(p)[:-4] for p in sorted(glob.glob(IC+'skills/*_*.npz')) if not p.endswith('_Default.npz')]
    for s in L:
        for r in range(5):open(d+'Patch_%s_Full_Rank%d.dds'%(s,r),'wb').write(dxt5(compose(skill(s)[0],r,IC+'skills/%s.npz'%s,512,512,5.8)))
    return 5*len(L)
if __name__=='__main__':
    D=sys.argv[1];os.makedirs(D,exist_ok=True)
    if 'textures' in sys.argv:print(textures(D),'textures')
    else:
        for f in('skillpatches.swf','skillpatches.gfx','skillpatches_lrg.swf'):print(f,patches(GAME+f,D+'/'+f),'skills',os.path.getsize(D+'/'+f)>>10,'KB')
        for f in('factions.swf','factions.gfx'):print(f,emblems(GAME+f,D+'/'+f),'emblems')
