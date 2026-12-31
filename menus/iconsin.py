"""Puts the pictures of icons.py into the favorites menu, the research laboratory and the HUD: python3 iconsin.py DIR        (in place)
Works on favoritesmenu.swf, researchmenu.swf and playerhudcomponents.gfx and their _lrg files, whichever are there. With the favorites menu it also writes
DIR/Hearthlight/Favorites/*.swf, one small file for each weapon, power and icon of StarUI Injector, and with the research laboratory hearthlight_researchicons.swf.
The favorites menu gets a class for its icon clips (favorites/HearthlightIcon.as), because it painted every icon in one colour; its own script stays as it is.
Needs the Flex SDK like wide.py."""
import sys,os,glob,shutil,subprocess,zlib
sys.path[:0]=['/work/core/hl','/work/core/s1','/work/core','/work/art']
import numpy as np,cv2
from movie import *
from swfdraw import Movie
from hudbuild import box_shape
from hudbuild import lossless as _lossless
from meters3 import with_cx
from tint3 import pack
from icons import cover,extent,GAME
from wide import FLEX,PG,symbols_of
HERE=os.path.dirname(os.path.abspath(__file__))+'/favorites/';IC='/work/art/out/ic/';W='/work/tmp/iconsin/'
ID=((256,256,256,255),(0,0,0,0));CLASS='HearthlightIcon';AIR=.05;TRY='TRY' in os.environ              # TRY=1: before every picture is rendered
POWER={'GravWell':'GravityWell','GravWave':'GravityWave','PersonalAtmo':'PersonalAtmosphere','AlienReanim':'AlienReanimation'}
KIND=dict(Weapon_Generic=7,Spacesuit=9,Pack=11,Meds=15,Helmet=17,Food=21,Drink=23,Apparel=25)
# Pictures are about two pixels for each unit of the 1920 x 1080 stage at the size they are seen at: enough for 4K, and not so much that 1440p has to skip pixels.
def picture(p,most=None,scale=None,air=0.):
    """a rendered picture (straight colours, BGRA) and its box in the design's units; most: its longer side in pixels at the most"""
    z=np.load(p);im=z['im'].copy();x,y,w,h=(float(v) for v in z['box']);n=min(1,most/max(im.shape[:2])) if most else 1
    if scale:n=min(1,scale)
    a=im[...,3:].astype(np.float32)/255;q=im.astype(np.float32);q[...,:3]*=a
    if n<1:
        s=(max(2,round(im.shape[1]*n)),max(2,round(im.shape[0]*n)));q=cv2.resize(q,s,interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(q,(0,0),.8);q=np.clip(q+.35*(q-b),0,None);q=np.minimum(q,np.maximum(q[...,3:],0)*np.array([1,1,1,1],np.float32)) if 0 else q
    q[...,3]=np.clip(q[...,3],0,255);c=np.clip(q[...,:3]*255/np.maximum(q[...,3:],1),0,255);c[q[...,3]<3]=0;o=np.dstack([c[...,2::-1],q[...,3]]).round().astype(np.uint8);o[o[...,3]<3]=0
    o[...,:3]=(o[...,:3]>>2<<2)+(o[...,:3]>>6)                      # six bits a colour, as in lighter.py
    if air:m=round(max(o.shape[:2])*air);u=w/o.shape[1];o=np.pad(o,((m,m),(m,m),(0,0)));x-=m*u;y-=m*u;w+=2*m*u;h+=2*m*u         # room around it: the menu fits a clip to the slot
    return o,(x,y,w,h)
def mxmlc(src,out,*q):
    r=subprocess.run(['java','-Xmx1g','-jar',FLEX+'/lib/mxmlc.jar','+flexlib='+FLEX+'/frameworks','-load-config=','-external-library-path='+PG,'-library-path=','-static-link-runtime-shared-libraries=true','-debug=false','-optimize=true','-target-player=11.1.0','-swf-version=14','-output',out,*q,src],capture_output=True,text=True)
    if not os.path.exists(out):raise SystemExit(r.stdout+r.stderr)
    L=[b for t,b,_ in unpack(open(out,'rb').read())[1] if t==82];assert len(L)==1,len(L);return L[0]
# ---- small files with one picture
_abc=None
def library(name,p,most=150,air=None):
    """a movie with the class HL_<name>, a clip that shows the picture"""
    global _abc
    if _abc is None:os.makedirs(W,exist_ok=True);_abc=mxmlc(HERE+'Picture.as',W+'picture.swf')
    n=('HL_'+name).encode();q=b'\x07Picture';assert _abc.count(q)==1,_abc.count(q);abc=_abc.replace(q,bytes([len(n)])+n)
    im,(x,y,w,h)=picture(p,most,air=AIR if air is None else air);ref,raw=_lossless(1,arr=im)
    place=bytes([6])+w16(1)+w16(2)+b'\0';place=with_cx(26,place,lambda c:ID)
    clip=w16(3)+w16(1)+tag(26,place)+tag(1,b'')+tag(0,b'')
    s=open(GAME+'powerslibrary.swf','rb').read();hd,ts=unpack(s);head=b''.join(tag(t,b) for t,b,_ in ts if t in(69,9))
    return pack(s,hd,[head,raw,box_shape(2,ref,x,y,w,h),tag(39,clip),tag(82,abc),tag(76,w16(1)+w16(3)+n+b'\0'),tag(1,b''),tag(0,b'')])
def libraries(out):
    """every picture of the groups that are loaded; returns the classes they stand for"""
    os.makedirs(out,exist_ok=True);L=[]
    for g in('weapons','powers','injector','food'):
        for p in sorted(glob.glob(IC+g+'/*.npz')):
            n=os.path.basename(p)[:-4]
            if g=='powers':n='P_'+POWER.get(n,n)
            open(out+'/'+n+'.swf','wb').write(library(n,p,air=.01 if g=='weapons' else None));L.append(n)
    assert len({n.lower() for n in L})==len(L) and (TRY or len(L)==481),len(L);return L
# ---- pictures in place of shapes
def swapped(a,v,n):
    i=3 if a==26 else 4
    if a==70 and (v[1]&8 or v[1]&16 and v[0]&2):i=v.index(b'\0',i)+1
    return v[:i]+w16(n)+v[i+2:]
class Edit:
    def __init__(s,path):
        s.path=path;s.src=open(path,'rb').read();s.hd,s.ts=unpack(s.src);s.M=Movie(path);s.new={};s.before={};s.cx=set();s.sub={};s.swap={};s.body={};s.named=set();s.over=set();s.borrow=None;s.paint={}
        used={u16(b) for t,b,_ in s.ts if len(b)>1};s.id=max([7400]+[q+1 for q in used if 7400<=q<7900])
    def next(s):s.id+=1;return s.id-1
    def show(s,k,p,mid,z,px=2.,air=0.):
        """picture p in place of character k: its middle goes to mid, z of its units make one of the menu's, px pixels for one of the menu's units"""
        im,(x,y,w,h)=picture(p,scale=px/z/3.,air=air);ref,raw=_lossless(s.next(),arr=im);s.before[k]=raw;s.new[k]=(ref,(mid[0]+x/z,mid[1]+y/z,w/z,h/z));return ref
    def like(s,k,p,fit=62.,px=2.,box=None):
        """the picture was made from shape k, and lies where that lies"""
        x,y,w,h=box or extent(s.M,k);s.show(k,p,(x+w/2,y+h/2),fit/max(w,h),px)
    def own(s,k,p,mid,z,px=2.):
        """the picture as a new character, for places that must not change every other use of a shape; goes before character k"""
        n=s.next();s.show(n,p,mid,z,px);ref,box=s.new.pop(n);raw=s.before.pop(n);s.before[k]=s.before.get(k,b'')+raw+box_shape(n,ref,*box);s.over.add(n);return n
    def plain(s):
        """placements that painted one of the new pictures in one colour, however deep it lies"""
        ours=set(s.new)|s.over|{k for k in s.body};grown=True
        while grown:
            grown=False
            for t,b,_ in s.ts:
                if t!=39 or u16(b) in ours:continue
                c={s.swap.get((u16(b),obj(a,v)[0]),obj(a,v)[0]) for a,v,_ in tags(b,4) if a in(26,70)}-{None}
                if c and c<=ours:ours.add(u16(b));grown=True
        return ours
    def write(s,extra=None):
        ours=s.plain();out=[];log=[];last=max(i for i,x in enumerate(s.ts) if x[0]==82)
        for i,(t,b,h) in enumerate(s.ts):
            k=u16(b) if len(b)>1 else -1
            if k in s.new and t in(2,22,32,83,46):
                assert t!=46;ref,box=s.new[k];out+=[s.before[k],box_shape(k,ref,*box)];log.append(k);continue
            if t==39 and k in s.body:
                n=s.body[k];b=w16(k)+w16(1)+tag(26,with_cx(26,bytes([6])+w16(1)+w16(n)+b'\0',lambda c:ID))+tag(1,b'')+tag(0,b'');out+=[s.before[k],tag(39,b)];log.append(k);continue
            if t==39:
                if k in s.before:out.append(s.before[k])
                q=[b[:4]];at={}
                for a,v,hh in tags(b,4):
                    if a in(26,70):
                        o=obj(a,v)
                        if (k,o[0]) in s.swap:v=swapped(a,v,s.swap[k,o[0]]);hh=tag(a,v)[:-len(v)];o=obj(a,v);log.append('swap %d'%k)
                        if o[0]:at[o[2]]=o[0]
                        c=o[4];d=at.get(o[2]);nm=o[1]
                        if nm in s.named:at[('n',o[2])]=1
                        if (k,nm) in s.paint:q.append(tag(a,with_cx(a,v,lambda c:s.paint[k,nm])));log.append('letters %d'%k);continue
                        if c and (d in ours or at.get(('n',o[2])) or d in s.cx) and max(c[0][:3])==0 and c[0][3]>0:q.append(tag(a,with_cx(a,v,lambda c:((256,256,256,min(255,c[0][3])),(0,0,0,0)))));log.append('tint %d/%s'%(k,nm or d));continue
                    q.append(hh+v)
                b=b''.join(q);h=tag(39,b)[:-len(b)]
            if t==71 and s.borrow and b.startswith(b'ResearchIcons.swf\0'):b=s.borrow+b[17:];h=tag(71,b)[:-len(b)];log.append('from '+s.borrow.decode())
            if t==76 and extra:b=extra(b);h=tag(76,b)[:-len(b)]
            out.append(h+b)
            if i==last and s.sub.get('abc'):out.append(tag(82,s.sub['abc']))
        assert set(s.new)<={x for x in log if isinstance(x,int)},(set(s.new)-set(log));open(s.path,'wb').write(pack(s.src,s.hd,out));print(os.path.basename(s.path),len([x for x in log if isinstance(x,int)]),'pictures,',len([x for x in log if isinstance(x,str)]),'tints')
        return log
def middle(M,k):x,y,w,h=extent(M,k);return (x+w/2,y+h/2),max(w,h)
def favorites(path,names):
    e=Edit(path);M=e.M
    if CLASS.encode()+b'\0' in e.src or any(t==76 and CLASS.encode()+b'\0' in b for t,b,_ in e.ts):print(path,'has them');return
    def of(cls):return [obj(a,v)[0] for a,v,_ in tags(M.db[M.cls[cls]][1],4) if a in(26,70) and obj(a,v)[0]][0]
    for n in KIND:
        k=of(n);m,s=middle(M,k);b=np.load(IC+'kinds/%s.npz'%n)['box'];e.show(k,IC+'kinds/%s.npz'%n,m,max(b[2:])/s,2.4,AIR)
    for n,p in(('Mine','1376'),('Grenade','1379')):
        k=of(n);m,s=middle(M,k);z=np.load('/work/art/out/mk/%s.npz'%p);x,y,w,h=(float(v) for v in z['box']);q=W+n+'.npz';os.makedirs(W,exist_ok=True);im=z['im'];h_,w_=im.shape[:2]
        np.savez(q,im=im,box=np.array([-w/2,-h/2,w,h]));zz=max(w,h)/s;im2,(x,y,w,h)=picture(q,most=150,air=AIR);ref,raw=_lossless(e.next(),arr=im2);e.before[k]=raw;e.new[k]=(ref,(m[0]-w/2/zz,m[1]-h/2/zz,w/zz,h/zz))
    for n,k in(('Physical',1),('Energy',2),('EM',3)):m,s=middle(M,k);b=np.load(IC+'signs/%s.npz'%n)['box'];e.show(k,IC+'signs/%s.npz'%n,m,max(b[2:])/s/1.12,1.8)
    item=M.cls['ItemIcon'];e.cx={item}
    for t,v,_ in tags(M.db[M.cls['FavoriteAssigningInfoDisplay']][1],4):          # the damage signs and their numbers were painted together: now only the numbers
        o=obj(t,v) if t in(26,70) else None
        if o and o[1]=='DamageTypeHolder_mc' and o[4] and max(o[4][0][:3])==0:e.named={'DamageTypeHolder_mc'};e.paint[M.cls['DamageType'],'text_tf']=o[4]
    src=W+'as/';shutil.rmtree(src,ignore_errors=True);shutil.copytree(HERE,src);open(src+'Pictures.as','w').write('package\n{\n   public class Pictures\n   {\n      public static const LIST:String = "%s";\n   }\n}\n'%' '.join(names))
    if os.path.exists(W+'icon.swf'):os.remove(W+'icon.swf')
    e.sub['abc']=mxmlc(src+CLASS+'.as',W+'icon.swf','-source-path='+src+','+src+'stubs','-externs=ItemIcon,Components.ImageFixture')
    e.write(lambda b:b.replace(w16(item)+b'ItemIcon\0',w16(item)+CLASS.encode()+b'\0'))
def size(p):return max(float(v) for v in np.load(p)['box'][2:])
def there(M,k,p,grow=1.):
    """middle and scale for a picture that takes the place of shape k, its longer side as long as the shape's"""
    m,s=middle(M,k);return m,size(p)/s/grow
SG=IC+'signs/%s.npz'
def research(path):
    e=Edit(path);M=e.M;out=[]
    if any(7400<=u16(b)<7900 for t,b,_ in e.ts if len(b)>1 and t==36):print(path,'has them');return
    for n,k,g,px in(('Tracked',25,1.3,2.5),('Error',28,1.05,2.),('Required',38,1.25,2.4),('Blocked',42,1.25,2.4),('Completed',46,1.25,2.4),('Available',197,1.25,2.4)):
        p=SG%n;m,z=there(M,k,p,g);e.show(k,p,m,z,px)
    for n,k,px in(('Chevrons',214,2.),('Arrow',242,2.)):e.like(k,SG%n,px=px)
    mark=[c for n,c in M.cls.items() if n.startswith('InProgressMarker_')][0]
    for n,k in(('Done',51),('Doing',52),('Ready',53)):
        x,y,w,h=extent(M,k);e.swap[mark,k]=e.own(mark,SG%n,(x+w/2,y+h/2),62./max(w,h),2.2)
    new=M.cls['NewIcon_125'];at=[obj(a,v)[0] for a,v,_ in tags(M.db[new][1],4) if a in(26,70) and obj(a,v)[2]==2];assert len(at)==2,at
    for n,k in zip(('New','NewChosen'),at):
        if M.db[k][0]==39:raise SystemExit('NewIcon %d is a clip'%k)
        p=SG%n;m,z=there(M,k,p,1.);e.swap[new,k]=e.own(new,p,m,z,1.6)
    e.named={'EntryIcon_mc'};e.borrow=OWNICONS.encode();r=e.write();assert 'from '+OWNICONS in r
OWNICONS='hearthlight_researchicons.swf'                        # not in place of ResearchIcons.swf: the workbenches borrow from that, and paint its icons in one colour
def categories(out):
    """the icons of the research categories, which the menu borrows from this file"""
    shutil.copyfile(GAME+'researchicons.swf',out);os.chmod(out,0o644);e=Edit(out);M=e.M
    for n in('EquipmentIcon','OutpostDevelopmentIcon','GastronomyIcon','PharmacologyIcon','WeaponryIcon','DefaultResearchIcon'):
        k=[obj(a,v)[0] for a,v,_ in tags(M.db[M.cls[n]][1],4) if a in(26,70)][0];p=SG%n;m,z=there(M,k,p,1.04);e.show(k,p,m,z,1.5)
    for n,k in(('Ring',3),('Legendary',15)):p=SG%n;m,z=there(M,k,p,1.);e.show(k,p,m,z,2.4)
    e.write()
def hud(path):
    e=Edit(path);M=e.M
    if any(7400<=u16(b)<7900 for t,b,_ in e.ts if len(b)>1 and t==36):print(path,'has them');return
    game=Movie(GAME+'playerhudcomponents.gfx');sig=lambda M,k:(shape(*M.db[k])[0],len(M.db[k][1]));at={}
    for k,(t,b) in M.db.items():
        if t in(2,22,32,83):at.setdefault(sig(M,k),k)
    find=lambda k:at[sig(game,k)]                       # numbers differ between the two sizes
    for n,k,g,px in(('Recon',64,1.25,2.),('Pointer',1230,1.15,2.)):k=find(k);p=SG%n;m,z=there(M,k,p,g);e.show(k,p,m,z,px)
    for i,k in enumerate((69,71,73,75)):e.like(find(k),SG%('Corner%d'%i),px=2.4)
    w=M.cls['CompassMarkerWidget'];k=[obj(a,v)[0] for a,v,_ in tags(M.db[w][1],4) if a in(26,70) and obj(a,v)[0] and M.db[obj(a,v)[0]][0]!=39][0];p=SG%'Vehicle';m,z=there(M,k,p,1.15);e.show(k,p,m,z,2.)
    q=[obj(a,v)[0] for a,v,_ in tags(M.db[M.cls['CompassMarker_Enemy_568']][1],4) if a in(26,70) and obj(a,v)[1]=='MarkerShape_mc'][0];k=[obj(a,v)[0] for a,v,_ in tags(M.db[q][1],4) if a in(26,70)][0]
    p=SG%'Enemy';m,z=there(M,k,p,1.45);e.swap[q,k]=e.own(q,p,m,z,2.)          # the plain square also makes the bars of the HUD
    for n,k in M.cls.items():
        if n.startswith('ArtifactPower_') and (not TRY or os.path.exists(IC+'powers/%s.npz'%n[14:])):e.body[k]=e.own(k,IC+'powers/%s.npz'%n[14:],(960.,538.),62./377,.27)
    e.write()
if __name__=='__main__':
    D=sys.argv[1];has=lambda f:os.path.exists(os.path.join(D,f))
    fs=[f for f in('favoritesmenu.swf','favoritesmenu_lrg.swf') if has(f)]
    if fs:
        L=libraries(os.path.join(D,'Hearthlight/Favorites'));print(len(L),'libraries')
        for f in fs:favorites(os.path.join(D,f),L)
    for f in('researchmenu.swf','researchmenu_lrg.swf'):
        if has(f):research(os.path.join(D,f));categories(os.path.join(D,OWNICONS))
    for f in('playerhudcomponents.gfx','playerhudcomponents_lrg.gfx'):
        if has(f):hud(os.path.join(D,f))
