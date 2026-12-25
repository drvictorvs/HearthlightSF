"""Moves the few texts a finer rim can't free (clear.py), and puts a plain dial behind the watch's pages, whose words ran across the rings. python3 room.py dir (in place). Before clear.py and safe.py.
MOVE: movie (regular expression), clip that holds it, child by name (or #number of a text); @name is whatever is placed under that name, x, y in units, lettering size or None"""
import sys,os,re;sys.path[:0]=['/work/core','/work/core/hl','/work/hl','/work/core/s1','/work/core/font']
import numpy as np,cv2
from movie import *
from rack import Mov,rect_shape,put,cx_of,cut
from compact import setmat,field,shifted
import touching as T
from meters3 import WriteBits
S='(_lrg)?$'
COST='(armor|drugs|food|industrial|weapons)craftingmenu_lrg$|workshopbuildermenu_lrg$'
MOVE=[('almanacmenu$','PageTabButton','Label_mc',0,-1.5),('almanacmenu_lrg$','PageTabButton','Label_mc',0,0,21),('almanacmenu_lrg$','SystemBodyListPopupEntry','Distance_mc',0,-1.5),
 ('chargenmenu$','AdditionalSlidersEntry','Text_mc',-2,0),('chargenmenu_lrg$','AdditionalSlidersEntry','Text_mc',0,6.2,12),('chargenmenu'+S,r'\w+Tab_\d+','#',0,-1.5),
 ('(drugs|food|industrial)craftingmenu'+S,'*','CurrentQuantity_tf',0,-2.5),('drugscraftingmenu_lrg$','ComponentsList_Entry(Wide)?','Count_mc',-2.5,0),
 (COST,'ComponentCostPanel|RequirementsPanel','ComponentCostLabel_mc|SkillsHeader_mc|ConditionsHeader_mc',4.5,0),(COST,'@Condition1_mc','Value_mc',-8,0),
 ('galaxystarmapmenu'+S,'FilterListEntry','FilterEntry_tf',2.5,0),('hudmenu'+S,r'EnemyHealthAnimBase_\d+','EnemyName_tf',0,-2),('jumpdatapanel_lrg$','HeaderSingle_18pt_2_5','Header_mc',0,-2.7),
 ('missionmenu_lrg$','CategoryTab','Text_mc',0,-1.5),('shiphudquickcontainer_lrg$','ShipHudQuickContainer','TargetName_tf',0,-1),
 ('spaceshipeditormenu_assetlibrary2'+S,'FlightCheckTab','Text_mc',4.5,0),('spaceshipiteminfocard'+S,'MyShipsTab','Text_mc',5.5,0),('spaceshipinfomenu$','*','#167',0,-1.5),
 ('weapongroupassignmentmenu'+S,'WeaponGroupWidget','WeaponGroupLabel\\d_mc',4.5,0),('weapongroupassignmentmenu'+S,'WeaponGroupWidget','#27',4.5,0),('inventorymenu_lrg$','*','#339',0,-3,45),('inventorymenu_lrg$','InventoryMenu','CategoryFooter_mc',0,2),('bartermenu_lrg$','BarterInventoryPanel','PanelTitle_mc',0,-2.5,23),('workshopsharedassets'+S,'ColorTab','Label_mc',2,0),('powersmenu'+S,'*','UpgradeUnavailableText_mc',90,0),
 ('workshopsharedassets'+S,'*','InputPeriodSeconds_mc',-4,0),('workshopsharedassets'+S,'*','ProductionContent_mc|ProductionPerHour_mc|Source_mc|Target_mc',-3,0),('workshopsharedassets$','NameSection_106','Name_mc',0,2.5),('workshopsharedassets_lrg$','NameSection_106','Name_mc',0,1.5),
 ('armorcraftingmenu_lrg$','InventoryHeaders_48','NameHeader_mc',4,0),('spaceshipinfomenu$','AttributesSection_28','AttributesLabel_mc',0,-1.5),
 ('playerhudcomponents$','*','O2Txt_mc|CO2Txt_mc',0,-5),('playerhudcomponents_lrg$','*','O2Txt_mc',0,0,15),('playerhudcomponents_lrg$','*','CO2Txt_mc',-1,0,15),('playerhudcomponents_lrg$','*','Health_txt',0,10.85,15),
 ('playerhudcomponents_lrg$','BottomRightGroup','EquippedWeaponAmmo_mc|EquippedWeaponAmmoTotal_mc|VerticalDivider_mc',-7,0),('playerhudcomponents_lrg$','BottomRightGroup','EquippedGrenadeIcon_mc|EquippedGrenadeCount_mc|VerticalDivider2_mc',-7,-3)]
def text_of(M,k,d=0):
    if M.db.get(k,[0])[0]==37:return k
    for a,v,_ in tags(M.db[k][1],4) if M.db.get(k,[0])[0]==39 else ():
        if a in(26,70) and obj(a,v)[0] in M.db and d<4:
            r=text_of(M,obj(a,v)[0],d+1)
            if r:return r
def move(M,host,child,dx,dy,size=None):
    n=0
    for k,x in list(M.db.items()):
        if x[0]!=39 or not(host=='*' or k in host):continue
        who={};hit={}
        for a,v,_ in tags(x[1],4):
            if a in(26,70):
                o=obj(a,v)
                if o[1]:who[o[2]]=o[1]
                if o[0] is not None:hit[o[2]]=o[0]
        def is_(o):
            if child=='#':return hit.get(o[2]) in M.db and M.db[hit[o[2]]][0]==37
            if child[0]=='#':return hit.get(o[2])==int(child[1:])
            return re.fullmatch(child,who.get(o[2],'') or '')
        got=[o for a,v,_ in tags(x[1],4) if a in(26,70) for o in[obj(a,v)] if is_(o) and o[3]]
        if not got:continue
        if size:            # a movie of another mod may keep the small layout under the large text's name: nothing to do there
            t=text_of(M,next(o[0] for o in got if o[0] is not None))
            if not t or T.textfield(M.db[t][1])['size']<=size:continue
        M.sprite(k,lambda fr,lab,a,v,full,o:setmat(a,v,full,lambda sx,sy,x,y:(sx,sy,x+dx,y+dy)) if o and o[3] and is_(o) else None);n+=len(got)
        if size:M.db[t][1]=field(M.db[t][1],size=size);M.db[t][2]=None
    return n
def status(M,lrg):
    """the status page's two framed panels where its two lists are; the large text layout got the small one's"""
    import glob,parts3 as P3
    from hudbuild import lossless
    n='registryLarge' if lrg else 'registry';a=cv2.imread('/work/core/s1/art/%s.png'%n,-1).astype(np.float32);a[...,:3]*=a[...,3:]/255          # as the first pass stores it
    x=next(q for q in M.ts if q[0]==36 and u16(q[1],3)==3840 and u16(q[1],5)==2160);r=np.clip(P3.page(np.clip(a,0,255).round().astype(np.uint8),P3.frame(),P3.inner_shadow()),0,255).round().astype(np.uint8);x[1]=x[1][:2]+unpack_tag(lossless(1,arr=r)[1])[2:];x[2]=None
    if lrg:         # the game's second line under the health bar would cross the panel's plank
        k=next(k for k,x in M.db.items() if x[0]==39 and b'HealthMeter_mc\0' in x[1] and b'PlayerName_mc\0' in x[1]);M.sprite(k,lambda fr,lab,a,v,full,o:cx_of(full,a,v,lambda c:((256,256,256,0),(0,0,0,0))) if o and o[3] and abs(o[3][5]-288.25)<1 else None)
def unpack_tag(t):return t[6:] if u16(t)&63==63 else t[2:]
R=91.
def dial():
    """a round of the panels' leather, darker towards the rim it lies in"""
    s=3;N=int(2*R*s);p=np.clip(cut('panel',420,420),0,255)[...,:3].astype(np.float32);h=p.shape[0];q=N*2//s*2//3;p=p[h//2-q//2:h//2+q//2,h//2-q//2:h//2+q//2];p=cv2.resize(p,(N,N),interpolation=cv2.INTER_CUBIC)
    y,x=np.mgrid[0:N,0:N].astype(np.float32);d=np.hypot(x-(N-1)/2,y-(N-1)/2)/s;e=R-.6-d;p*=(1-.62*np.exp(-np.maximum(e,0)/4.5)-.16*np.clip((d/R)**3,0,1))[...,None]*.92
    return np.dstack([p,np.clip(e*s+.5,0,1)*255])
def bezel(M):
    """the ring round the watch's middle, 14 units wide, pressed into 3: the name of a place is written round it and stood on the gold"""
    import zlib
    from resize import pixels
    k=M.cls['BottomLeftGroup'];o=next(o for a,v,_ in tags(M.db[k][1],4) if a in(26,70) for o in[obj(a,v)] if o[2]==2);t,b=M.db[o[0]][:2];box,fs,_=shape(t,b);i=u16(b,fs[0][1]+1);x=next(q for q in M.ts if q[0]==36 and u16(q[1])==i);W,H=u16(x[1],3),u16(x[1],5)
    a=np.frombuffer(zlib.decompress(x[1][7:]),np.uint8).reshape(H,W,4);sx=W/(box[1]-box[0])*20;m=o[3];cx,cy=(110.5-m[4]-box[0]/20)*sx,(110.5-m[5]-box[2]/20)*sx
    X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32));dx,dy=X+.5-cx,Y+.5-cy;r=np.hypot(dx,dy)/sx;q=np.interp(r,[0,43.4,46.4,48.5,61.5,400],[0,43.4,58.2,59.6,61.5,400]).astype(np.float32);f=np.where(r>.1,q/np.maximum(r,.1),1);n=cv2.remap(a.copy(),(dx*f+cx-.5).astype(np.float32),(dy*f+cy-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    # the pressed part is four times finer than the picture, so it is averaged on the way
    z=np.zeros(a.shape,np.float32);N=8
    for j in range(N):
        rr=np.maximum(r+(j+.5)/N/sx-.5/sx,0);qq=np.interp(rr,[0,43.4,46.4,48.5,61.5,400],[0,43.4,58.2,59.6,61.5,400]);ff=np.where(r>.1,qq/np.maximum(r,.1),1);z+=cv2.remap(a.copy(),(dx*ff+cx-.5).astype(np.float32),(dy*ff+cy-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    n=np.where((r>43)[...,None]&(r<49)[...,None],(z/N).round().astype(np.uint8),n)
    n=np.where(((r<43)|(r>61.5))[...,None],a,n);x[1]=x[1][:7]+zlib.compress(n.astype(np.uint8).tobytes(),9);x[2]=None;return W,H
def matrix_of(m):
    """a matrix record from (scale x, scale y, skew 0, skew 1, x, y)"""
    w=WriteBits();q=[round(v*65536) for v in m[:4]];w.num(1,1);w.group(*q[:2]);r=any(q[2:]);w.num(1,int(r))
    if r:w.group(*q[2:])
    w.group(round(m[4]*20),round(m[5]*20));return w.done()
def about(a,v,o,c,g):
    """a placement made g times as large around a point"""
    i=v.index(b'\0',4)+1 if a==70 and v[1]&8 else 3 if a==26 else 4;i+=2 if v[0]&2 else 0;_,e=matrix(v,i);m=o[3];return tag(a,v[:i]+matrix_of(tuple(q*g for q in m[:4])+(c[0]+g*(m[4]-c[0]),c[1]+g*(m[5]-c[1])))+v[e:])
def ringed(M):
    """where another mod keeps a thin meter in that ring, the meter goes to the edge of the disc and the name a little further out"""
    k=next(k for k,x in M.db.items() if x[0]==39 and any(obj(a,v)[0]==6209 for a,v,_ in tags(x[1],4) if a in(26,70)));c=next((o[3][4],o[3][5]) for a,v,_ in tags(M.db[k][1],4) if a in(26,70) for o in[obj(a,v)] if o[0]==6209)
    M.sprite(k,lambda fr,lab,a,v,full,o:about(a,v,o,c,.88) if o and o[3] and(o[0]==6209 or o[1] in('SuitLeftAnim_mc','SuitRightAnim_mc')) else None)
    k=next(k for k,x in M.db.items() if x[0]==39 and b'char10\0' in x[1] and b'char20\0' in x[1]);G=1.035
    def fn(fr,lab,a,v,full,o):
        if not o or not o[3]:return
        i=v.index(b'\0',4)+1 if a==70 and v[1]&8 else 3 if a==26 else 4;i+=2 if v[0]&2 else 0;_,e=matrix(v,i);return tag(a,v[:i]+shifted(v[i:e],round(o[3][4]*G*20),round(o[3][5]*G*20))+v[e:])
    M.sprite(k,fn);return 'and the meter in it'
def pages(M,lrg):
    k=M.cls['BottomLeftGroup'];b=M.db[k][1];depth=10 if lrg else 8;names={};al={};fr=1;A=[]
    for a,v,_ in tags(b,4):
        if a in(26,70):
            o=obj(a,v);assert o[2]!=depth
            if o[1]:names[o[2]]=o[1]
            if names.get(o[2]) in('LocationAlertText','EnvAlertText') and v[0]&8:al[o[2]]=o[4][0][3] if o[4] else 256
        elif a==1:A.append(max(al.values() or [0]))
    ref,t=M.pic(dial());i=next(M.ids);M.before(k,t,rect_shape(i,ref,(-R,-R,2*R,2*R)));last=[None]
    def fn(fr,lab,a,v,full,o):
        if a!=1:return
        z=min(255,A[fr-1])
        if z==last[0]:return
        first=last[0] is None;last[0]=z;return put(i if first else 0,depth,(1,1,110.5,110.5) if first else None,((256,256,256,z),(0,0,0,0)),not first)+full
    M.sprite(k,fn);return sum(1 for q in A if q>0)
def go(D):
    for f in sorted(os.listdir(D)):
        s,e=os.path.splitext(f)
        if e not in('.swf','.gfx'):continue
        L=[m for m in MOVE if re.match(m[0],s)]
        if not L and not s.startswith('statusmenu'):continue
        M=Mov(D+'/'+f);lrg=s.endswith('_lrg');out=[]
        for _,host,child,dx,dy,*z in L:
            H='*' if host=='*' else [obj(a,v)[0] for x in M.db.values() if x[0]==39 for a,v,_ in tags(x[1],4) if a in(26,70) and obj(a,v)[1]==host[1:]] if host[0]=='@' else [k for c,k in M.cls.items() if re.fullmatch(host,c.split('.')[-1])];n=move(M,H,child,dx,dy,*z);out.append('%s %d'%(child[:28],n))
        if s.startswith('chargenmenu'):      # the ferrule of the small slider ends where the game's bar begins, not on the number beside it
            k=next(k for c,k in M.cls.items() if c.split('.')[-1]=='FacialSlider');M.sprite(k,lambda fr,lab,a,v,full,o:setmat(a,v,full,(130.6/134.6,1,2,0)) if o and o[2]==14 and o[0] and o[0]>=9000 and o[3] else None)
        if s.startswith('statusmenu'):status(M,lrg);out.append('page')
        if s.startswith('playerhudcomponents'):
            out.append('dial frames %d, ring %s'%(pages(M,lrg),str((bezel(M),ringed(M)) if 6209 in M.db else bezel(M))))
            if lrg:         # a half dark box behind two letters, square on a round watch
                k=next(k for k,x in M.db.items() if x[0]==39 and b'CO2Txt_mc\0' in x[1]);M.sprite(k,lambda fr,lab,a,v,full,o:cx_of(full,a,v,lambda c:((256,256,256,0),(0,0,0,0))) if o and o[2]==1 else None)
        open(D+'/'+f,'wb').write(M.out());print(f,'|',', '.join(out))
if __name__=='__main__':go(sys.argv[1])
