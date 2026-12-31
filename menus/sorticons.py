"""Modelled signs for the categories of the inventory, containers and trade: python3 sorticons.py DIR|FILE...     (in place, before safe.py and steady.py)
The menu has one clip with a frame for each category, for the wide list, the narrow column of StarUI Inventory and its rows without an icon of their own.
Every frame gets a picture (art/icons.py: SORTS, HERO and Cog). The menu painted them in one colour, by the rarity of what is equipped: the frames'
tints go, and the clip gets a class (sorts/HearthlightSort.as) that takes off the colour StarUI Inventory puts on the whole row. Letters and row keep it.
A file without such a clip, or with it done, stays as it is. Needs the Flex SDK like wide.py."""
import sys,os,glob
sys.path[:0]=['/work/core/hl','/work/core/s1','/work/core','/work/art']
from iconsin import *
from cardicons import frames
HERE=os.path.dirname(os.path.abspath(__file__))+'/sorts/';W='/work/tmp/sorts/';CLASS='HearthlightSort'
# the picture for a frame and its longer side in the row's units; a row is 80 high
SORT=dict(New=('Crate',60),Weapons=('kinds/Weapon_Generic',60),Spacesuits=('kinds/Spacesuit',63),Packs=('kinds/Pack',61),Helmets=('kinds/Helmet',57),Apparel=('kinds/Apparel',60),Throwables=('Throwables',60),
          Aid=('kinds/Meds',57),Notes=('Notes',57),Resources=('Resources',59),Misc=('Cog',56),All=('All',52),Ammo=('Ammo',58))
_abc=None
def run(path):
    global _abc
    e=Edit(path);M=e.M;K=[k for k,(t,b) in M.db.items() if t==39 and {'Weapons','Ammo','Notes','Resources','All'}<={l for l,_ in frames(M,k)}]
    if not K or any(t==76 and CLASS.encode()+b'\0' in b for t,b,_ in e.ts):return 0
    assert len(K)==1,K;k=K[0];n=0
    for l,c in frames(M,k):
        x,y,w,h=extent(M,c)
        if not w:e.over.add(c);continue                       # the empty square behind the sign for something new
        p,size=SORT[l];b=np.load(IC+p+'.npz')['box'];assert c not in e.new;z=max(b[2:])/size;e.show(c,IC+p+'.npz',(40-(b[0]+b[2]/2)/z,40-(b[1]+b[3]/2)/z),z,2.2);n+=1
    assert n==13,n
    if _abc is None:os.makedirs(W,exist_ok=True);_abc=mxmlc(HERE+CLASS+'.as',W+'sort.swf')
    e.sub['abc']=_abc
    def named(b):
        o=[];i=2;m=0
        for _ in range(u16(b)):
            q=u16(b,i);s,i=name(b,i+2)
            if q==k:s=CLASS;m=1
            o.append(w16(q)+s.encode()+b'\0')
        if not m:o.append(w16(k)+CLASS.encode()+b'\0')
        return w16(len(o))+b''.join(o)
    e.write(named);return n
if __name__=='__main__':
    for a in sys.argv[1:]:
        for p in sorted(glob.glob(glob.escape(a)+'/*.swf')) if os.path.isdir(a) else [a]:run(p)
