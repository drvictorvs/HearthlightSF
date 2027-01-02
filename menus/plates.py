"""The chosen skill lies on a larger piece of gold in the shape of its badge: python3 plates.py skillsmenu.swf ...     (in place, the last step but widemenus.py)
For the game's skill menu (after badge.py), and for the themed ones of Skill Menu UI Overhaul and Fields of Expertise, where it takes the place of the square tile.
The five pictures (art/skills.py: PLATES) and their classes (plates/) are in the menu itself, so they don't depend on the file the badges come from.
A file that has them gets the new pictures and classes only. Needs the Flex SDK like wide.py."""
import sys,os,re,shutil,subprocess
sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font','/work/art']
from iconsin import *
import pcode as PC,badge
from benches import text
from hudbuild import lossless as _lossless
from rack import Mov
HERE=os.path.dirname(os.path.abspath(__file__))+'/plates/';W='/work/tmp/plates/';NAME='HearthlightChosen';GROUP=('Combat','Science','Technology','Physical','Social')
GOLD=('1c0c00','b06c10','ffc03c','fff0a4','ffffff')                # GoldLit of art/icons.py: the ship menu's bar that is chosen
def gold(g):
    """the grey casting in the gold of the ship menu's bars"""
    os.makedirs(W,exist_ok=True);z=np.load(IC+'plates/%s.npz'%g);im=z['im'].copy();l=im[...,:3].astype(np.float32).mean(2);m=im[...,3]>200;lo,hi=np.percentile(l[m],(3,96));t=np.clip((l-lo)/(hi-lo),0,1)
    k=m|(l>lo);c=np.dstack([np.interp(t,(0,.22,.5,.84,1),[int(h[i:i+2],16) for h in GOLD]) for i in(0,2,4)]);im[...,:3]=np.where(k[...,None],c,im[...,:3]).round();p=W+g+'.npz';np.savez(p,im=im,box=z['box']);return p
_abc=None
def run(path):
    global _abc
    if _abc is None:os.makedirs(W,exist_ok=True);_abc=mxmlc(HERE+NAME+'.as',W+'plates.swf','-source-path='+HERE)
    src=open(path,'rb').read();old=NAME.encode() in b''.join(b for t,b,_ in unpack(src)[1] if t==82)
    if not old:
        b,_=PC.bodies(path);t=badge.ctor(PC.export(path,'PatchClip','/work/ffdec/badge')).split('\n');i=max(i for i,l in enumerate(t) if l.strip()=='returnvoid')
        t[i:i]=['getlex QName(PackageNamespace(""),"%s")'%NAME,'getlocal0','callpropvoid QName(PackageNamespace(""),"dress"), 1']
        PC.replace(path,path+'.t','PatchClip',[(b['PatchClip','<init>'],'\n'.join(t))]);os.replace(path+'.t',path)
        if b'HearthlightSkin' in b''.join(b for t,b,_ in unpack(src)[1] if t==82):
            b,_=PC.bodies(path);t=text(PC.export(path,'SkillsMenu','/work/ffdec/badge'),'RdShowSel').split('\n');i=next(i for i,l in enumerate(t) if '"tiles"), 5' in l);j=max(j for j in range(i) if '"HearthlightSkin"' in t[j]);t[j]=t[j].replace('HearthlightSkin',NAME)
            k=[c for c in b if c[1]=='RdShowSel'];assert len(k)==1;PC.replace(path,path+'.t','SkillsMenu',[(b[k[0]],'\n'.join(t))]);os.replace(path+'.t',path)
    M=Mov(path);ids=M.ids;new=[];L=[]
    for n,g in enumerate(GROUP,1):
        im,(x,y,w,h)=picture(gold(g),scale=2.6/6.);a,s,c=(next(ids) for _ in range(3));ref,raw=_lossless(a,arr=im);new+=[raw,box_shape(s,ref,x,y,w,h),tag(39,w16(c)+w16(1)+tag(26,with_cx(26,bytes([6])+w16(1)+w16(s)+b'\0',lambda _:ID))+tag(1,b'')+tag(0,b''))];L.append((c,NAME+str(n)))
    r=[];put=False
    for t,b,h in M.ts:
        mine=t==82 and (NAME+'1').encode() in b
        if t==76:
            z=[];i=2
            for _ in range(u16(b)):
                c=u16(b,i);q,i=name(b,i+2)
                if not q.startswith(NAME):z.append(w16(c)+q.encode()+b'\0')
            z+=[w16(c)+q.encode()+b'\0' for c,q in L];b=w16(len(z))+b''.join(z);h=tag(76,b)[:-len(b)]
        if t==82 and not mine and not put:r+=new+[h+b,tag(82,_abc)];put=True;continue       # after the menu's own script: tools that look for that one take the first
        if not mine:r.append((h if h is not None else tag(t,b)[:-len(b)])+b)
    assert put;open(path,'wb').write(pack(M.raw,M.hd,r))
    if old:M=Mov(path);open(path,'wb').write(prune(M.out()))
    return 'new pictures' if old else 'added'
from resize import prune
if __name__=='__main__':
    for p in sys.argv[1:]:print(os.path.basename(p),run(p),os.path.getsize(p)>>10,'KB')
