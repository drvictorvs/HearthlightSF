"""Dark pages for the interfaces that are paper by default: research laboratory, mission boards, terminals, kiosks, data slates, character creator.
python3 night.py dir [files] (in place), instead of dress.py and before clear.py; then  python3 night.py --ink dir [files]  after clear.py and before safe.py.
First step: the paper becomes dyed leather, dark, in each faction's colour, and the prints behind it (boards, desktops) are dyed over.
Second step: every letter, line and sign is looked at on the ground it now stands on, in every state, and turned light where it would be lost."""
import sys,os,re,collections,struct;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font']
import numpy as np,cv2,cairocffi as cairo
from movie import *
import dress as D,dressrules as DR,swfdraw as SD,touching as T,places as PL
from rack import rect_shape,SAFE
from resize import prune
STEMS='researchmenu missionboard genesisterminalmenu genesisterminalkiosk_assetlibrary terminalassetlibrary dataslatemenu chargenmenu'.split()
# ---- the leather of each house: what lies on the desk, and the desk itself
FAC=dict(Constellation='17243c',UnitedColonies='1e2b36',Ryujin='271417',Crimson='260c0c',CrimsonFleet='260c0c',Freestar='2b2217',HouseVaruun='211f27',VaRuun='211f27',TrackersAlliance='182634',TerranArmada='2c140b',NASA='16292a',SlaytonAerospace='10263b',Generic='2a2016',ShipUpgrade='141d27')
DESK=dict(Constellation='0f1827',UnitedColonies='111a21',Ryujin='190d0f',Freestar='1d1811',NASA='0e1b1c',SlaytonAerospace='0a1828',Generic='1d160f')
LAB='131d1d';LABNOTE='1f2c2a';FILE='1c2321';FILEBAND='151b1a';SLATE='221c15'
D.VEIL['hide']=.45
_mat=D.material;MAPPED={'dccba6':LAB,'d2ceb4':FILE,'bdb99e':FILEBAND,'d9d4bb':'262d2a','dccba4':LABNOTE,'cdc09a':'2a3734','dc9c86':'4a1914','c9c3a6':'2a322e','d9bd8c':'33281a','aeb0a0':'28302d','b9b79f':FILEBAND,'dacfae':'2f261b','e9dbb8':'1f2a30'}
STEM=['']
def material(spec,w,h,col,sc):
    n,_,c=spec.partition(':')
    if n.split('/')[0]=='sign' and STEM[0]=='missionboard':q=np.array(D.unhx(c) if c else col[:3],np.float32);l=lum(q);k=min(1,(26+l*.2)/max(l,1));col=tuple(int(v) for v in q*k)+tuple(col[3:]);c=D.hx(q*k) if c else ''
    if n.split('/')[0].rstrip('~')=='sheet':n=n.replace('sheet','hide');c=c if c=='ffffff' else MAPPED.get(c) or deep(D.unhx(c) if c else col)
    return _mat(n+(':'+c if c else ''),w,h,col,sc)
D.material=material
def rim(M,pool,pre,n,b,q,al):
    """the gilt edge of a leather piece, over its tinted field"""
    w,h=q[1],q[2];z=next((z for z in pool if z[0]=='rim' and z[1]==w and z[2]==h),None)
    if z is None:
        sc=min(D.scale_of(w,h),1.3334);o=D.size(_mat('hide:0c0c0c',w,h,(0,0,0),sc),round(w*sc),round(h*sc));H,W=o.shape[:2];y,x=np.mgrid[0:H,0:W].astype(np.float32)+.5;d=np.minimum(np.minimum(x,W-x),np.minimum(y,H-y))/sc;o[...,:3]=np.clip(o[...,:3]*(1.75-.12*d[...,None]),0,255);o[...,3]*=np.clip((7-d)/3.5,0,1);o[o[...,3]<1]=0
        p=D.pic(M,o);i=next(M.ids);pre+=[p[1],rect_shape(i,p[0],(0,0,w,h))];z=('rim',w,h,i);pool.append(z)
    return tag(26,bytes([14])+w16(n)+w16(z[3])+D.mat((b[1]-b[0])/w,(b[3]-b[2])/h,round(b[0]*20),round(b[2]*20))+D.cxform((256,256,256,min(255,round(255*min(1,al)))),(0,0,0,0)))
D.OVERLAY['hide']=rim
def deep(c):
    """the dark leather a light colour turns into: same family, about a sixth of its light"""
    c=np.array(c[:3],np.float32);m=c.mean();o=(m+(c-m)*1.5)*.155+4;return D.hx(o)
def rules():
    R=DR.RULES;old=list(R);R.clear();r=DR.r;A=DR.A
    for f,c in FAC.items():
        r('missionboard','eaebeb|ebecec|ededed|cccccc|e5e7e6|ffffff',(500,A,200,A),'hide:'+c,t=True,p='/%s$'%f)
        r('genesisterminalmenu','d1d8e0|d6f7ff|cccccc|ebecec|d4d0cd|9d9ea0|d1c1a7|e8dcc6|ffe7bd',(900,A,600,A),'hide:'+c,a=(.9,1),t=True,p='(?:%s).*/%s$'%(DR.WIN,f))
        r('genesisterminalmenu','[c-f][0-9a-f]{5}|a79b89|9[df]c[0-9a-f]{3}|b[5-e][0-9a-f]{4}',(120,180,70,130),'hide:'+c,a=(.9,1),p='IconBackground_%s'%f)
        if f in('Generic','VaRuun'):r('genesisterminalmenu','7b654e',(120,180,70,130),'hide:'+c,a=(.9,1),p='IconBackground_%s'%f)
        r('genesisterminalkiosk_assetlibrary','ffe7bd',(1200,A,500,A),'hide:'+c,al=1.25,t=True,p='/%s$'%f)
    r('genesisterminalmenu','796965',(120,180,70,130),'hide:3b3442',a=(.9,1),p='IconBackground_VaRuun');r('genesisterminalmenu','000000',(120,180,70,130),'sign:8fb0c4',a=(.9,1),f=(0,1.1),p='IconBackground_UnitedColonies')
    r('chargenmenu','233b45|243b45',(140,A,24,60),'plate',a=(.9,1),p=r'(Entry|Entry_\d+)/[^/]*/[sS]elected$')
    for q in old:
        if q['mat'].endswith(':1f3640'):q=dict(q,mat='plate')                       # the chosen row: mahogany, as in the other menus
        if q['mat'].startswith('sheet'):q=dict(q,mat='hide:'+(MAPPED.get(q['mat'].partition(':')[2]) or '')) if ':' in q['mat'] else dict(q,mat=q['mat'].replace('sheet','hide:'+FAC['Generic'],1))
        if q['mat']=='choice' and q['p'] and re.search('MiniCategory|Material',q['p'].pattern):q=dict(q,mat='plate')
        if q['mat']=='hide:':q=dict(q,mat='hide:'+FAC['Generic'])
        R.append(q)
# ---- colours
def spots(t,b):
    """where a shape keeps its colours: [(offset of r, g, b, kind, number of the fill or line)], every style list of it"""
    _,i=rect(b,2);O=[];a=4 if t>=32 else 3;c=[0,0]
    if t==83:_,i=rect(b,i);i+=1
    def fill(i):
        y=b[i];i+=1;c[0]+=1
        if y==0:O.append((i,'fill',c[0]));return i+a
        if y in(16,18,19):
            _,i=matrix(b,i);n=b[i]&15;i+=1
            for _ in range(n):O.append((i+1,'grad',c[0]));i+=1+a
            return i+(2 if y==19 else 0)
        return matrix(b,i+2)[1]
    def styles(i):
        n=b[i];i+=1
        if n==255:n=u16(b,i);i+=2
        for _ in range(n):i=fill(i)
        n=b[i];i+=1
        if n==255:n=u16(b,i);i+=2
        for _ in range(n):
            i+=2
            if t==83:
                fl=b[i];i+=2
                if (fl>>4)&3==2:i+=2
                if fl&8:i=fill(i);continue
            c[1]+=1;O.append((i,'line',c[1]));i+=a
        return i
    i=styles(i);r=Bits(b,i);nf=r.get(4);nl=r.get(4)
    while True:
        if r.get(1)==0:
            fl=r.get(5)
            if not fl:break
            if fl&1:n=r.get(5);r.get(n);r.get(n)
            if fl&2:r.get(nf)
            if fl&4:r.get(nf)
            if fl&8:r.get(nl)
            if fl&16:i=styles(r.pos());r=Bits(b,i);nf=r.get(4);nl=r.get(4)
        else:
            st=r.get(1);n=r.get(4)+2
            if st:
                if r.get(1):r.get(n);r.get(n)
                else:r.get(1);r.get(n)
            else:
                for _ in range(4):r.get(n)
    return O
def recolour(t,b,fn,keep=()):
    q=bytearray(b)
    for i,k,n in spots(t,b):
        if k!='line' and n in keep:continue
        q[i:i+3]=bytes(int(max(0,min(255,round(float(v))))) for v in fn(tuple(b[i:i+3]),k))
    return bytes(q)
flat=lambda c:max(c[0][:3])<=8
lum=lambda c:c[0]*.3+c[1]*.59+c[2]*.11
def dyed(base,ink='c79a55',lo=.0,hi=.62,own={}):
    """a print's colours on dark leather: the ground gives way to the leather's colour, darker marks turn into lighter ones, strong colours stay what they are"""
    B=np.array(D.unhx(base),np.float32);I=np.array(D.unhx(ink),np.float32)
    def fn(c,kind=None):
        if D.hx(c) in own:return D.unhx(own[D.hx(c)])
        c=np.array(c[:3],np.float32);l=lum(c)/255;ch=(c.max()-c.min())/255
        if ch>.42:return c*(.62 if l>.5 else .85)                               # the house's colours
        k=np.clip((1-l),0,1);k=lo+(hi-lo)*k**1.25;tint=I*.55+(c-c.mean())*.9+c.mean()*.0+B*.3;return B*(1-k)+np.clip(tint,0,255)*k
    return fn
def body_kids(M,k):return [obj(a,v) for a,v,_ in tags(M.db[k][1],4) if a in(26,70)] if M.db[k][0]==39 else []
def leaves(M,k,d=0,seen=None):
    seen=seen if seen is not None else set()
    if k in seen or d>8 or k not in M.db:return
    seen.add(k)
    if M.db[k][0] in(2,22,32,83):yield k
    elif M.db[k][0]==39:
        for o in body_kids(M,k):
            if o[0] is not None:yield from leaves(M,o[0],d+1,seen)
def at_label(M,k,label):
    """{depth: (character, name)} at the end of a state"""
    S=dict(T.states(M.db[k][1]));return {d:(q[0],q[1],q[2],q[3]) for d,q in T.shown(M.db[k][1],S[label]).items()} if label in S else {}
def thick(edges):
    """how broad a mark is: strokes and letters are thin, bars and plates are not"""
    ar=0;ln=0
    for a,c,b in edges:
        ln+=((a[0]-b[0])**2+(a[1]-b[1])**2)**.5
        ar+=(a[0]*b[1]-b[0]*a[1]) if c is None else (a[0]*c[1]-c[0]*a[1]+c[0]*b[1]-b[0]*c[1])*2/3+(a[0]*b[1]-b[0]*a[1])/3
    return abs(ar)/max(ln,1)/20
def deskleather(s,colour,W=1920,H=1080,shade=.8):
    """a full screen of leather with nothing on it"""
    q=_mat('hide:'+colour,W+80,H+80,(0,0,0),1.3334);d=round(40*1.3334);q=q[d:d+round(H*1.3334),d:d+round(W*1.3334)];q=D.size(q,round(W*1.3334),round(H*1.3334));sh=cv2.resize(D.P3.inner_shadow(),(q.shape[1],q.shape[0]),interpolation=cv2.INTER_AREA);y,x=np.mgrid[0:q.shape[0],0:q.shape[1]].astype(np.float32);v=1.12-.42*np.clip(np.hypot((x/q.shape[1]-.5)*1.25,(y/q.shape[0]-.45)*1.15)/.8,0,1)**1.6;q[...,:3]*=(v*(1-shade*sh))[...,None];q[...,3]=255;return q
# ---- the prints behind the pages
def swap(M,k,t,b):
    x=M.db[k];x[0],x[1],x[2]=t,b,None
def dye(s,k,fn):
    """a shape in other colours; dark bars right across the screen stay"""
    M=s.M;t,b=M.db[k][:2];F,_,P,_=s.D.shape(k);keep=set()
    for i,e in P.items():
        x=[p[0]/20 for q in e for p in(q[0],q[2])];y=[p[1]/20 for q in e for p in(q[0],q[2])]
        if F[i-1][0]=='c' and lum(F[i-1][1])<60 and F[i-1][1][3]>150 and max(x)-min(x)>1500 and 50<max(y)-min(y)<300:keep.add(i)
    swap(M,k,t,recolour(t,b,fn,keep))
def scaled(c,f):
    """a colour transform followed by a dimming"""
    c=c or SD.ID;f=np.array(f,np.float32);return ((*[max(0,min(256,round(float(v)))) for v in np.array(c[0][:3])*f],c[0][3]),(*[max(-255,min(255,round(float(v)))) for v in np.array(c[1][:3])*f],c[1][3]))
def dim(s,k,want,f):
    """placements in a clip, seen through dark glass: want(depth, character) says which"""
    M=s.M;at={}
    def fn(fr,lb,a,v,full,o):
        if not o:return
        if o[0] is not None:at[o[2]]=o[0]
        if want(o[2],at.get(o[2])) and(o[0] is not None or o[4] is not None):return tag(a,D.edit(a,v,None,scaled(o[4],f)))
    M.sprite(k,fn)
def pixels(s,i):
    """a stored picture as BGRA floats, straight alpha"""
    w,h,a=s.D.image(i);a=a.astype(np.float32);al=a[...,:1];return np.concatenate([np.where(al>0,a[...,3:0:-1]*255/np.maximum(al,1),0),al],-1)
def poster(s,k,base,ink=None):
    """a printed picture that fills the screen: its light ground becomes leather, its darker or coloured marks stay as a print on it"""
    M=s.M;i=D.fills(M,k)[0];p=pixels(s,i);h,w=p.shape[:2];o=deskleather(s,base);o=D.size(o,max(w,1920),max(h,1080));p=cv2.resize(p,(o.shape[1],o.shape[0]),interpolation=cv2.INTER_CUBIC);p=np.clip(p,0,255);g=lum(p[...,2::-1].transpose(2,0,1));c=p[...,:3].max(2)-p[...,:3].min(2)
    far=cv2.GaussianBlur(cv2.resize(g,(w//8,h//8),interpolation=cv2.INTER_AREA),(0,0),9);far=cv2.resize(far,(o.shape[1],o.shape[0]),interpolation=cv2.INTER_CUBIC);mark=np.clip((far-g)/90,0,1)+np.clip((c-26)/120,0,1);mark=np.clip(mark,0,1)[...,None];tone=np.array(D.unhx(ink),np.float32)[::-1] if ink else p[...,:3]
    q=o.copy();q[...,:3]=o[...,:3]*(1-mark*.8)+np.clip(tone,0,255)*.72*mark*.8;return q
def cover(s,k,arr):
    """a full-screen shape shows this picture instead"""
    M=s.M;b=[v/20 for v in shape(*M.db[k][:2])[0]];D.image(M,k,arr,[(k,(b[0],b[2],b[1]-b[0],b[3]-b[2]))])
def first(M,k):
    """the shape a wrapper clip holds"""
    for _ in range(5):
        if M.db[k][0]!=39:return k
        k=next(o[0] for o in body_kids(M,k) if o[0] is not None)
def plainbar(M,k):
    """the key hints at the foot: on paper they were one dark colour, here they show their brass"""
    at={}
    def fn(fr,lb,a,v,full,o):
        if not o:return
        if o[0] is not None:at[o[2]]=o[1]
        if at.get(o[2],'').startswith('ButtonBar') and o[4] and flat(o[4]):return tag(a,D.edit(a,v,None,((256,256,256,o[4][0][3]),(0,0,0,o[4][1][3]))))
    M.sprite(k,fn)
def chosen(s):
    """the chosen mission: mahogany with its gilt edge for every house; as dark leather it could hardly be told from the others"""
    M=s.M;K=[k for c,k in M.cls.items() if c.split('.')[-1].startswith('MissionEntry_')];q=D.pic(M,D.size(material('plate',908,92,(0,0,0),1.3334),round(908*1.3334),round(92*1.3334)));i=next(M.ids);M.before(min(K,key=list(M.db).index),q[1],rect_shape(i,q[0],(0,0,908,92)))
    q=D.pic(M,D.size(material('dark',908,92,(0,0,0),1.3334),round(908*1.3334),round(92*1.3334)));j=next(M.ids);none=M.cls_('MissionEntry_NoFaction');M.before(none,q[1],rect_shape(j,q[0],(0,0,908,92)))      # without a house every row was mahogany
    def fn(fr,lb,a,v,full,o):
        if o and o[2]==3 and o[0] is not None and lb=='selected':return tag(a,D.edit(a,v,i,SAFE))
        if o and o[2]==4 and o[4] and flat(o[4]) and(lb=='selected' or lum(o[4][1])<90):return tag(a,D.edit(a,v,None,(o[4][0],((255,236,208,0) if lb=='selected' else (212,200,173,0)))))      # the faction's sign comes from another movie
    for k in K:M.sprite(k,fn)
    M.sprite(none,lambda fr,lb,a,v,full,o:tag(a,D.edit(a,v,j,SAFE)) if o and o[2]==3 and o[0] is not None and lb!='selected' else None)
def boards(s):
    """mission boards: the light factions' prints on dark leather"""
    M=s.M;c=M.cls_('MissionBoard')
    for f,base,ink,own in(('Constellation','111a2a','8fa6c8',{'bfc5cd':'2c3e5c','d1d8e0':'263650'}),('UnitedColonies','15202a','9fb6c4',{'ffffff':'50677a'}),('HouseVaruun','17161c','9a94a6',{})):
        k=first(M,at_label(M,c,f)[1][0]);dye(s,k,dyed(base,ink,hi=.42,own=own))
    k=first(M,at_label(M,c,'Ryujin')[1][0]);cover(s,k,poster(s,k,'1a0f11','b3272c'))
    lab=['']                                                                    # grey and red-blue ones: the same print by lamplight
    def fn(fr,lb,a,v,full,o):
        if o and o[2]==1 and o[0] is not None and lb in('Freestar','TrackersAlliance'):return tag(a,D.edit(a,v,None,((118,112,100,255) if lb=='Freestar' else (142,146,150,255),(0,0,0,0))))
    M.sprite(c,fn);plainbar(M,c);chosen(s);return 6
def repicture(s,i,arr):
    """another picture of the same size under the same number"""
    from hudbuild import lossless
    x=next(q for q in s.M.ts if q[0] in(20,36) and u16(q[1])==i);t,v,_=next(tags(lossless(i,arr=np.clip(arr,0,255).round().astype(np.uint8))[1],0));x[0],x[1],x[2]=t,v,None
def flat_ground(s,k,m):
    """one light sheet right over the screen"""
    bx=shape(*s.M.db[k][:2])[0];m=m or(1,1,0,0,0,0);F,_,P,_=s.D.shape(k)
    return (bx[1]-bx[0])/20*m[0]>1850 and (bx[3]-bx[2])/20*m[1]>1000 and len(P)<=2 and all(f[0]=='g' or f[0]=='c' and lum(f[1])>90 and f[1][3]>200 for f in F)
def desks(s,clip='TerminalMenuBackground_2',houses=None):
    """terminals: the desktops of the light houses. Leather instead of the flat ground, and the print, the lines and the emblem laid over it"""
    M=s.M;c=M.cls_(clip);tone=dict(Constellation='7f93b5',Freestar='c79a45',Generic='a9885a',Ryujin='c0353a',UnitedColonies='9db3ad');done=set();pair={}
    q=deskleather(s,'808080');base=q[...,:3].mean();r=D.pic(M,q);leather=next(M.ids);M.before(c,r[1],rect_shape(leather,r[0],(0,0,1920,1080)))
    for f,ink in tone.items():
        host=at_label(M,c,f)[1][0];tint=tuple(int(min(256,max(6,round(float(v)*256/base)))) for v in D.unhx(DESK[f])*1.05);fn=dyed(DESK[f],ink,hi=.92 if f in('Constellation','Generic') else .5);gone=set()
        for o in body_kids(M,host):
            if o[0] is None:continue
            ks=list(leaves(M,o[0]));emblem=(o[3] or(1,))[0]>5
            if len(ks)==1 and (flat_ground(s,ks[0],o[3])):gone.add(o[2]);continue
            for k in ks:
                if k in done:continue
                done.add(k);F=s.D.shape(k)[0]
                for i in D.fills(M,k):
                    p=pixels(s,i);h,w=p.shape[:2]
                    if f=='Freestar':                                           # folds in the paper become folds in the leather
                        g=lum(p[...,2::-1].transpose(2,0,1));z=D.size(q.copy(),w,h);z[...,:3]*=np.clip(g/np.median(g),.2,1.6)[...,None]**1.4*(np.array(tint[2::-1],np.float32)/256);z[...,3]=255;repicture(s,i,z)
                    elif f=='UnitedColonies':                                   # only the dots of the pattern, over the leather
                        g=lum(p[...,2::-1].transpose(2,0,1));far=cv2.GaussianBlur(g,(0,0),14);a=np.clip(np.abs(g-far)/28,0,1);z=np.dstack([np.full((h,w,3),D.unhx(ink)[::-1],np.float32),a*70*(p[...,3]/255)]);repicture(s,i,z)
                if emblem and max([lum(x[1]) for x in F if x[0]=='c'] or [0])>120:continue      # emblems keep their colours
                if f=='UnitedColonies' and len(F)<=2 and all(x[0]!='c' or lum(x[1])>150 for x in F):continue      # its light dashes are right on dark as they are
                dye(s,k,fn)
        soft={o[2]:.62 for o in body_kids(M,host) if o[0] is not None and f=='UnitedColonies' and o[2]>11}
        def hide(fr,lb,a,v,full,o,gone=gone,soft=soft):
            if o and o[2] in soft and o[0] is not None:c=o[4] or SD.ID;return tag(a,D.edit(a,v,None,((*c[0][:3],round(c[0][3]*soft[o[2]])),c[1])))
            if o and o[2] in gone and(o[0] is not None or o[4]):return tag(a,D.edit(a,v,None,((256,256,256,0),(0,0,0,0))))
        M.sprite(host,hide)
        i=next(M.ids);pair[host]=i;w=[tag(39,w16(i)+w16(1)+tag(26,bytes([14])+w16(1)+w16(leather)+D.mat(1,1,0,0)+D.cxform((*tint,256),(0,0,0,0)))+tag(26,bytes([6])+w16(2)+w16(host)+D.mat(1,1,0,0))+tag(1,b'')+tag(0,b''))];M.before(c,*w)
    M.sprite(c,lambda fr,lb,a,v,full,o:tag(a,D.edit(a,v,pair[o[0]])) if o and o[0] in pair else None)
    host=at_label(M,c,'NASA')[1][0]                                             # a poster: its light sign stays the lightest thing on it
    for k in leaves(M,host):
        for i in D.fills(M,k):
            p=pixels(s,i);h,w=p.shape[:2];v=np.clip(p[...,:3]/255,0,1);g=(v*.45+v.mean(2,keepdims=True)*.55)**3.6*np.array([76,74,58],np.float32);t=D.size(q.copy(),w,h)[...,:3].mean(2,keepdims=True)/base;repicture(s,i,np.dstack([g*(.35+.65*t)+np.array([14,13,8],np.float32),p[...,3]]))
    for f,mu in(('SlaytonAerospace',(84,92,104)),):                             # a photograph of a print: seen in lamplight
        host=at_label(M,c,f)[1][0];M.sprite(host,lambda fr,lb,a,v,full,o,mu=mu:tag(a,D.edit(a,v,None,((*mu,255),(0,0,0,0)))) if o and o[0] is not None else None)
    k=M.cls_('BackgroundAnim_Starware_57')                                      # the light that runs over the screen when a terminal starts
    if k:dim(s,k,lambda d,ch:True,(.17,.16,.15))
    return len(done)
def kiosk(s):
    M=s.M;c=M.cls_('TerminalMenuBackground_3');k=max((k for k in leaves(M,c)),key=lambda k:np.prod([shape(*M.db[k][:2])[0][i+1]-shape(*M.db[k][:2])[0][i] for i in(0,2)]));dye(s,k,dyed('17232b','8fb0a8',hi=.45))
    for k in set(leaves(M,M.cls_('BackgroundDetails_25'))):
        t,b=M.db[k][:2];swap(M,k,t,recolour(t,b,lambda c,kind:np.array([30,37,42]) if lum(c)>200 else c))
    return 2
def page(w,h,col,sc=1.3334):
    """a leather sheet with its gilt edge, the same as the tinted ones"""
    W,H=round(w*sc),round(h*sc);o=D.size(_mat('hide:ffffff',w,h,(255,255,255),sc),W,H);o[...,:3]*=np.array(D.unhx(col)[::-1],np.float32)/255
    q=D.size(_mat('hide:0c0c0c',w,h,(0,0,0),sc),W,H);y,x=np.mgrid[0:H,0:W].astype(np.float32)+.5;d=np.minimum(np.minimum(x,W-x),np.minimum(y,H-y))/sc;q[...,:3]=np.clip(q[...,:3]*(1.75-.12*d[...,None]),0,255);q[...,3]*=np.clip((7-d)/3.5,0,1);D.over(o,q,0,0);return o
def pages(s,only=('FolderView','DocumentView','PopupWindow','DataSlateMenu','')):
    """sheets that came as pictures: folders of two houses, data slates"""
    M=s.M;n=0;inv={v:bare(k) for k,v in M.cls.items()}
    for h,x in list(M.db.items()):
        if x[0]!=39 or inv.get(h,'') not in only:continue
        lab=''
        for a,v,_ in tags(x[1],4):
            if a==43:lab=v[:-1].split(b'\0')[0].decode()
            if a not in(26,70):continue
            k=obj(a,v)[0]
            if k not in M.db or M.db[k][0] not in(2,22,32,83):continue
            b=[q/20 for q in shape(*M.db[k][:2])[0]];w,hh=b[1]-b[0],b[3]-b[2];F=D.fills(M,k)
            if len(F)!=1 or w<600 or hh<450 or w>1700 or('page',k) in M.pics:continue
            im=s.D.image(F[0])
            if not im or im[2][...,1:].mean()<120:continue
            M.pics['page',k]=1;col0=FAC.get(lab,SLATE if 'Slate' in inv.get(h,'') else FAC['UnitedColonies']);o=page(w,hh,col0);D.image(M,k,o,[(k,(b[0],b[2],w,hh))]);n+=1
    return n
def chips(own,wide=1e9):
    """plain blocks of colour, by hand"""
    own={k:D.unhx(v) for k,v in own.items()}
    def fn(s):
        M=s.M;n=0
        for k,x in list(M.db.items()):
            if x[0] not in(2,22,32,83):continue
            b=[q/20 for q in shape(*x[:2])[0]]
            if b[1]-b[0]>wide or not any(D.hx(x[1][i:i+3]) in own for i,_,_ in spots(*x[:2])):continue
            swap(M,k,x[0],recolour(x[0],x[1],lambda c,kind:own.get(D.hx(c),c)));n+=1
        return n
    return fn
def icons(s):
    """desktop icons: the frame of the chosen one was dark on paper; the little sign to restore a window"""
    M=s.M;own={'060f25':'96713a','000000':'9db3ad','2f4c79':'4d6694','578fc8':'34587f','339fe0':'1d5b84','1d5b84':'2f8fca'};n=chips({},1)(s)
    for k,x in list(M.db.items()):
        if x[0] in(2,22,32,83):
            b=[q/20 for q in shape(*x[:2])[0]];w,h=b[1]-b[0],b[3]-b[2]
            if 160<w<180 and 95<h<130 or 160<w<180 and 130<h<136 and not D.fills(M,k):swap(M,k,x[0],recolour(x[0],x[1],lambda c,kind:D.unhx(own.get(D.hx(c),D.hx(c)))));n+=1
            elif 36<w<44 and 36<h<44:swap(M,k,x[0],recolour(x[0],x[1],lambda c,kind:D.unhx({'d8b782':'33281a'}.get(D.hx(c),D.hx(c)))));n+=1
    for c,k in M.cls.items():                                                   # its sides were nearly black when chosen
        if 'IconBackground_UnitedColonies' in c:M.sprite(k,lambda fr,lb,a,v,full,o:tag(a,D.edit(a,v,None,(o[4][0],(104,130,148,0)))) if o and o[4] and flat(o[4]) and tuple(o[4][1][:3])==(58,66,74) else None);n+=1
    return n
def veil(s):
    """what darkens the page behind a pop-up was a light grey one"""
    M=s.M;n=0
    for k,x in list(M.db.items()):
        if x[0] in(2,22,32,83):
            b=[q/20 for q in shape(*x[:2])[0]]
            if b[1]-b[0]>1000 and b[3]-b[2]>300 and not D.fills(M,k):swap(M,k,x[0],recolour(x[0],x[1],lambda c,kind:(8,12,12) if max(c)-min(c)<40 and lum(c)>60 else c));n+=1
    return n
def signs(s):
    """the categories' pictures come from another movie and were dark; the title board shows its wood as it is"""
    M=s.M;n=[0]
    for h in [k for k,x in M.db.items() if x[0]==39]:
        def fn(fr,lb,a,v,full,o):
            c=o and o[4]
            if not c:return
            if o[0] is None and flat(c) and tuple(c[1][:3])==(65,70,73):n[0]+=1;return tag(a,D.edit(a,v,None,(c[0],(206,193,164,c[1][3]))))
            if o[0] is not None and c==((204,204,204,256),(15,23,21,0)):n[0]+=1;return tag(a,D.edit(a,v,None,SAFE))
            if o[1]=='Text_mc' and c==((256,256,256,154),(0,0,0,0)):n[0]+=1;return tag(a,D.edit(a,v,None,SD.ID))
        M.sprite(h,fn)
    return n[0]
def hatch(s):
    """slanted stripes behind 'no research in progress', and the label that flashes when a material is at hand"""
    M=s.M;n=0
    for h in [k for k,x in M.db.items() if x[0]==39]:
        def fn(fr,lb,a,v,full,o):
            if o and o[4] and flat(o[4]) and tuple(o[4][1][:3])==(95,110,112):return tag(a,D.edit(a,v,None,(o[4][0],(34,46,44,o[4][1][3]))))
        M.sprite(h,fn)
    for k,x in list(M.db.items()):
        if x[0] in(2,22,32,83):
            b=[q/20 for q in shape(*x[:2])[0]];w,h=b[1]-b[0],b[3]-b[2];H=[D.hx(f[1]) for f in s.D.shape(k)[0] if f[0]=='c']
            if 560<w<590 and 40<h<50 and set(H)=={'ffe7bd','ffffff'}:swap(M,k,x[0],recolour(x[0],x[1],lambda c,kind:D.unhx('35453f') if min(c)>150 else c));n+=1      # the heads of the lists, large text only
            if w>1000 and H==['5f6e70'] or 200<w<280 and h<24 and H==['d8b782']:swap(M,k,x[0],recolour(x[0],x[1],lambda c,kind:D.unhx('1a2322' if w>1000 else '574018')));n+=1
    return n
bare=lambda n:re.sub(r'_\d+$','',n.split('.')[-1])                          # a class without its number, which differs between the normal and the large text movie
def unshare(p,names):
    """states that quietly keep the sheet of the one before get it placed again, so that each house can have its own"""
    from rack import Mov
    M=Mov(p)
    for n in names:
        k=next(v for c,v in M.cls.items() if bare(c)==n);x=M.db[k];S=[];cur=[];fr=[]
        for a,v,h in tags(x[1],4):
            if a==1:S.append(fr);fr=[]
            elif a:fr.append((a,v,h))
        at={};out=[x[1][:4]]
        for i,F in enumerate(S):
            touched=set()
            for a,v,h in F:
                if a in(26,70):
                    o=obj(a,v);touched.add(o[2])
                    if o[0] is not None:at[o[2]]=(o[0],o[5])
                elif a==28:at.pop(u16(v),None);touched.add(u16(v))
                out.append(h+v)
            if any(a==43 for a,_,_ in F):out+=[tag(26,bytes([3])+w16(d)+w16(c)) for d,(c,mask) in sorted(at.items()) if d not in touched and not mask and M.db.get(c,[0])[0] in(2,22,32,83)]
            out.append(tag(1,b''))
        out.append(tag(0,b''));x[1]=b''.join(out);x[2]=None
    open(p,'wb').write(M.out())
SHARED=dict(missionboard=('MissionInfo','AvailableMissionsContainer'),genesisterminalmenu=('FolderView','DocumentView','PopupWindow'))
def library(s):
    M=s.M;n=pages(s)+icons(s)+chips({'9dc2c6':'22323a','bed9e9':'22323a'})(s)
    for k,x in list(M.db.items()):
        if x[0] in(2,22,32,83):
            b=[q/20 for q in shape(*x[:2])[0]]
            if D.fills(M,k) and b[1]-b[0]>1850:cover(s,k,poster(s,k,DESK['UnitedColonies'],'9db3ad'));n+=1
    return n
AFTER=dict(researchmenu=D.also(chips({'d9cbb2':'2c3b38','c5cbc6':'2c3b38','ccd1cc':'2c3b38'}),veil,hatch,signs),missionboard=boards,genesisterminalmenu=D.also(desks,pages,icons),genesisterminalkiosk_assetlibrary=kiosk,dataslatemenu=D.also(pages,chips({'94a2a3':'8a6a3c','384342':'b9925a'})),terminalassetlibrary=library)
def leather(p):
    stem=os.path.basename(p).rsplit('.',1)[0].replace('_lrg','');keep=D.SPECIAL.get(stem);now=AFTER.get(stem)
    F=[f for f in(keep,now) if f];D.SPECIAL[stem]=D.also(*F) if F else None
    if not F:del D.SPECIAL[stem]
    if stem in SHARED:unshare(p,SHARED[stem])
    STEM[0]=stem
    try:return D.run(p)
    finally:
        D.SPECIAL.pop(stem,None)
        if keep:D.SPECIAL[stem]=keep
def golds(p):
    """character creator: parchment is for the chosen row; the others become dark wood, the two fields to drag in become leather"""
    s=D.Look(p);M=s.M;E=collections.defaultdict(dict);made={};n=0
    for q in s.scan():
        k,um,uc,ch=q['unit'];F=D.fills(M,k)
        if len(F)!=1 or q['mask']:continue
        im=s.D.image(F[0])
        if not im:continue
        a=im[2].reshape(-1,4).astype(np.float32);o=a[:,0]>200
        if o.sum()<50:continue
        c=SD.cx((*a[o][:,1:].mean(0),255),SD.mulc(q['cx'],uc));host=s.inv.get(q['host'],'');b=[v/20 for v in shape(*M.db[k][:2])[0]];ux,uy=s.up(q['host']);w,h=(b[1]-b[0])*D.gx(q['m'])*ux*D.gx(um),(b[3]-b[2])*D.gy(q['m'])*uy*D.gy(um)
        if lum(c)<100 or not c[0]>c[1]>c[2]+20 or w<140 or h<24:continue
        big=h>200
        if not host and q['name']!='Border_mc' and s.par.get(q['host']) and not big:continue      # a wrapper: dealt with where it is placed
        big=big or h>80;t='hide:2a2318' if big else 'plate' if q['label'].lower()=='selected' and re.search(r'Entry(_\d+)?$|Tab_\d+$',host) else 'dark';key=(k,ch,round(w),round(h),t)
        if key not in made:sc=D.scale_of(w,h);p_=D.pic(M,D.size(material(t,w,h,(0,0,0),sc),round(w*sc),round(h*sc)));i=next(M.ids);made[key]=D.wrapped(s,k,ch,i,[p_[1],rect_shape(i,p_[0],(b[0],b[2],b[1]-b[0],b[3]-b[2]))])
        al=q['cx'][0][3];E[q['host']][q['i']]=(made[key],None,((256,256,256,min(255,al if big or al>200 else round(al*1.25))),(0,0,0,q['cx'][1][3])));n+=1
    for h,e in E.items():D.apply(s,h,e)
    plainbar(M,M.cls_('CharGenMenu'))
    for k,x in list(M.db.items()):                                              # the firm's sign and its mark
        if x[0] in(2,22,32,83):
            F=s.D.shape(k)[0];b=[v/20 for v in shape(*x[:2])[0]];w,h=b[1]-b[0],b[3]-b[2];H={D.hx(f[1]) for f in F if f[0]=='c'}
            if H=={'d8b782','233b45'} and 500<w<620 and 34<h<46:D.image(M,k,D.size(_mat('plate',w,h,(0,0,0),1.3334),round(w*1.3334),round(h*1.3334)),[(k,(b[0],b[2],w,h))]);n+=1
            elif H=={'233b45'} and 90<h<220 and 120<w<420 and max(thick(e) for e in s.D.shape(k)[2].values() or [[]])<30:swap(M,k,x[0],recolour(x[0],x[1],lambda c,kind:D.unhx('c79a55')));n+=1
    for k,x in list(M.db.items()):                                              # what holds its parchment inside: tabs, chosen rows with a name above them, filled places for traits
        if x[0] not in(2,22,32,83):continue
        F=D.fills(M,k);b=[v/20 for v in shape(*x[:2])[0]];w,h=b[1]-b[0],b[3]-b[2]
        if not F:continue
        im=s.D.image(F[0])
        if not im or('gold',F[0]) in made:continue
        a=im[2].reshape(-1,4).astype(np.float32);o=a[:,0]>40
        if o.sum()<50:continue
        c=a[o][:,1:].mean(0)*255/a[o][:,0].mean()
        if w>1800 and h>1000 and im[0]<=1920 and a[:,0].mean()<90 and max(c)-min(c)<20:                       # a light mist behind the texts beside the person
            z=pixels(s,F[0]);z[...,:3]=(13,14,12);z[...,3]=np.clip(z[...,3]*1.55,0,215);repicture(s,F[0],z);made['gold',F[0]]=1;n+=1;continue
        if lum(c)<95 or not c[0]>c[1]>c[2]+20 or w<140 or not 24<=h<=140:continue
        t='plate' if h<36 or im[2][...,0].mean()>250 and 38<h<42 else 'hide:2a2318' if w>740 else 'dark';repicture(s,F[0],D.size(material(t,w,h,(0,0,0),1.3334),im[0],im[1]));made['gold',F[0]]=1;n+=1
    open(p,'wb').write(prune(M.out()));return n
# ---- second step: letters, lines and signs
GROUND=dict(researchmenu=LAB,missionboard='1c2128',genesisterminalmenu='1a1e24',genesisterminalkiosk_assetlibrary='1a242a',terminalassetlibrary='161e25',dataslatemenu=SLATE,chargenmenu=FILE)
lin=lambda v:np.where(v<=.03928,v/12.92,((v+.055)/1.055)**2.4)
def light(c):return float(lin(np.clip(np.asarray(c[:3],np.float64)/255,0,1))@[.2126,.7152,.0722])
def contrast(a,b):a,b=light(a),light(b);return (max(a,b)+.05)/(min(a,b)+.05)
def relit(c,g,want=5.5):
    """a colour that reads on this ground: neutral ink turns to candle-lit cream, the houses' colours keep their hue"""
    import colorsys
    c=np.array(c[:3],np.float32);m=c.mean();ch=c.max()-c.min();dark=light(g)<.18
    if ch<46 or ch<.5*c.max() and c.max()<70 or c.max()<60:                     # ink: the darkest becomes the lightest
        o=np.array([240,226,196],np.float32)*(1-.38*min(1,max(0,m-20)/150)) if dark else np.array([44,34,24],np.float32)
    else:
        h,l,z=colorsys.rgb_to_hls(*(c/255));red=h<.045 or h>.94;l=(.57 if red else .66) if dark else .24;z=min(z,.66 if red else .62);h=.02 if red else h;want=min(want,4.2) if red else want;o=np.array(colorsys.hls_to_rgb(h,l,z),np.float32)*255
        o=o*.86+np.array([240,226,196],np.float32)*.14 if dark else o
    for _ in range(12):
        if contrast(o,g)>=want:break
        o=o+(np.array([255,246,226],np.float32)-o)*.18 if dark else o*.85
    return np.clip(o,0,255)
class Ink:
    ALSO=('on','open','isopen','unselected','idle')
    def __init__(s,p):
        s.p=p;s.L=D.Look(p);s.M=s.L.M;s.V=s.L.D;s.stem=os.path.basename(p).rsplit('.',1)[0].replace('_lrg','');s.V.db[0]=(39,b'\0\0\1\0'+b''.join(h+v for t,v,h in s.V.ts if t in(1,26,70,5,28,43)));s.g0=D.unhx(GROUND[s.stem]);s._d={};s._s={}
        for f in(T.P if hasattr(T,'P') else (),):pass
    def states(s,k):
        if k not in s._s:s._s[k]=T.states(s.V.db[k][1])
        return s._s[k]
    def shown(s,k,frame):
        """{depth: [character, matrix, colour transform, mask, tag that sets the colour, tag that brings it]}"""
        if (k,frame) not in s._d:
            fr=1;at={}
            for i,(a,v,_) in enumerate(tags(s.V.db[k][1],4)):
                if a in(26,70):
                    o=obj(a,v)
                    if v[0]&1 and o[2] in at:
                        q=at[o[2]]=list(at[o[2]])
                        if o[0] is not None:q[0]=o[0];q[5]=i
                        if o[3]:q[1]=o[3]
                        if o[4] is not None:q[2]=o[4];q[4]=i
                    elif o[0] is not None:at[o[2]]=[o[0],o[3] or(1,1,0,0,0,0),o[4],o[5],i,i]
                elif a==28:at.pop(u16(v),None)
                elif a==5:at.pop(u16(v,2),None)
                elif a==1:
                    if fr>=frame:break
                    fr+=1
            s._d[k,frame]=at
        return s._d[k,frame]
    def frame(s,k,labels):
        S=s.states(k);low=[(l.lower(),f) for l,f in S]
        for l in labels:
            for q,f in low:
                if q==l:return f
        return S[0][1]
    def leaves(s,k,frame,labels,m=(1,1,0,0,0,0),c=SD.ID,path=(),d=0):
        if d>8:return
        for dep,(r,mm,cc,mask,ci,pi) in sorted(s.shown(k,frame).items()):
            if r not in s.V.db or mask:continue
            q=T.mul(m,mm);e=SD.mulc(c,cc);t=s.V.db[r][0];P=path+((k,ci,pi,dep,cc or SD.ID,r),)
            if t in(2,22,32,83,37):yield r,t,q,e,P
            elif t==39:
                yield r,39,q,e,P
                yield from s.leaves(r,s.frame(r,labels),labels,q,e,P,d+1)
    def look(s,k,frame,labels,g0,z=.5):
        """draws the clip from back to front and tells, for every letter and drawn piece, its colour and the ground under it"""
        X0,Y0,X1,Y1=-300,-200,2120,1280;W,H=int((X1-X0)*z),int((Y1-Y0)*z);C=np.zeros((H,W,3),np.float32);C[:]=g0;painted=np.zeros((H,W),np.float32);out=[]
        for r,t,m,c,P in s.leaves(k,frame,labels):
            if t==39:
                x,y=int((m[4]-X0)*z),int((m[5]-Y0)*z);out.append((r,39,None,None,P,(x,y),None));continue
            if t==37:
                b=s.V.db[r][1];tf=T.textfield(b);i,raw=txtpos(b);col=field_colour(b);col=SD.cx((*col,255),c)
                if col[3]<40:continue
                (a0,a1,b0,b1),_=T.ink(tf,FONTS);p,q=T.ap(m,(a0,b0)),T.ap(m,(a1,b1));x0,x1=sorted((p[0],q[0]));y0,y1=sorted((p[1],q[1]));x0,x1,y0,y1=[int(v) for v in((x0-X0)*z,(x1-X0)*z+1,(y0-Y0)*z,(y1-Y0)*z+1)];x0,y0=max(0,x0),max(0,y0);g=C[y0:y1,x0:x1]
                if g.size<9:out.append((r,37,col,s.g0,P,0.,tf['text']));continue
                out.append((r,37,col,g.reshape(-1,3).mean(0),P,float(painted[y0:y1,x0:x1].mean()),tf['text']));continue
            bx=[v/20 for v in shape(*s.V.db[r])[0]];pts=[T.ap(m,q) for q in((bx[0],bx[2]),(bx[1],bx[3]),(bx[0],bx[3]),(bx[1],bx[2]))];x0,x1,y0,y1=min(q[0] for q in pts),max(q[0] for q in pts),min(q[1] for q in pts),max(q[1] for q in pts)
            x0,x1,y0,y1=max(0,int((x0-X0)*z)-1),min(W,int((x1-X0)*z)+2),max(0,int((y0-Y0)*z)-1),min(H,int((y1-Y0)*z)+2)
            if x1-x0<1 or y1-y0<1 or c[0][3]/256+c[1][3]/255<.02:continue
            sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,x1-x0,y1-y0);g=cairo.Context(sf);g.translate(-x0,-y0);g.scale(z,z);g.translate(-X0,-Y0);g.transform(cairo.Matrix(m[0],m[2],m[3],m[1],m[4],m[5]));T._im.clear() if len(T._im)>50 else None;SD.draw(s.V,g,r,c);a=np.ndarray((y1-y0,x1-x0,4),np.uint8,sf.get_data()).astype(np.float32);al=a[...,3:]/255;R=C[y0:y1,x0:x1]
            wt=al[...,0]
            if wt.sum()<.5:continue
            under=(R*wt[...,None]).sum((0,1))/wt.sum();F,Ln,Pa,Q=s.V.shape(r);cols=[]
            if not any(f[0]=='b' for f in F):
                for j in Pa:
                    f=F[j-1];cols.append((('fill',j),SD.cx(f[1],c) if f[0]=='c' else SD.cx(max(f[3],key=lambda q:q[1][3])[1],c)))
                for j in Q:
                    f=Ln[j-1][1]
                    if f[0]=='c':cols.append((('line',j),SD.cx(f[1],c)))
            size=float(wt.sum())/z/z;full=float(wt.sum())/max(1,(x1-x0-2)*(y1-y0-2))
            out.append((r,t,cols,under,P,float((painted[y0:y1,x0:x1]*wt).sum()/wt.sum()),(size,full)));R[...]=R*(1-al)+a[...,2::-1];pp=painted[y0:y1,x0:x1];pp[...]=np.maximum(pp,wt)
        return out,C,(X0,Y0,z)
BACKDROPS=('IconBackground_UnitedColonies','DesktopIcon_Highlight','TerminalMenuBackground','BackgroundDetails','BackgroundAnim','SplashScreen','GradientAnim','ForegroundAnim','bgFade','Background_2')
def field_colour(b):
    i,raw=txtpos(b);h=re.search(r'<font[^>]*color="#([0-9a-fA-F]{6})"',raw or '');return tuple(int(h[1][j:j+2],16) for j in(0,2,4)) if h else tuple(b[i:i+3]) if i else(0,0,0)
def recolour_field(b,c):
    c=[int(max(0,min(255,round(float(v))))) for v in c[:3]];i,raw=txtpos(b)
    if i:b=b[:i]+bytes(c)+b[i+3:]
    return re.sub(rb'(<font[^>]*color="#)([0-9a-fA-F]{6})(")',lambda m:m[1]+b'%02x%02x%02x'%tuple(c)+m[3],b)
FONTS=None
def ink(p,log=None):
    """every state of every clip is drawn; what doesn't stand out from the ground it is on gets a colour that does"""
    global FONTS
    if FONTS is None:T.words('/work/core/pkg/Interface/translate_en.txt');FONTS=T.fonts('/work/core/pkg/Interface/fonts_en.gfx')
    s=Ink(p);M=s.M;V=s.V;inv={v:k.split('.')[-1] for k,v in V.cls.items()};clips=[k for k in list(inv)+[0] if k in V.db and V.db[k][0]==39 and k];ground=collections.defaultdict(list);W=collections.defaultdict(list)
    deep_=lambda k,d=0:max([1+deep_(o[0],d+1) for o in body_kids(V,k) if o[0] in V.db and V.db[o[0]][0]==39 and d<7] or [0])
    for k in [0]+sorted(clips,key=lambda k:-deep_(k)):                          # outermost first: they tell the ground of what they hold
        G=ground.get(k);g0=np.mean(G,0) if G else s.g0
        for lab,fr in s.states(k)[:40]:
            labels=[lab.lower()]+[q for q in s.ALSO if q!=lab.lower()]
            R,C,(X0,Y0,z)=s.look(k,fr,labels,g0)
            for r,t,c,g,P,known,info in R:
                if t==39:
                    x,y=known;x,y=min(max(x+20,0),C.shape[1]-1),min(max(y+8,0),C.shape[0]-1)
                    if r in inv:ground[r].append(C[max(0,y-6):y+7,max(0,x-6):x+30].reshape(-1,3).mean(0))
                    continue
                W[t==37,r].append((k,lab,c,g,P,known if t==37 else info,info))
    # ---- what has to change, and where its colour is set
    F_=collections.defaultdict(list);n=0
    def control(P):
        for q in P:
            if flat(q[4]):return q
        return None
    text=collections.defaultdict(list);cxset={};dup=collections.defaultdict(dict)
    for (is_t,r),L in W.items():
        if is_t:
            for k,lab,col,g,P,known,info in L:
                a=col[3]/255;eff=np.array(col[:3])*a+g*(1-a);bad=contrast(eff,g)<3.6 and light(g)<.18;q=control(P)
                if q:F_[q[0],q[1]].append((bad,tuple(q[4][1][:3]),g,known,'text',r,lab,k))
                else:text[r].append((bad,col[:3],g,known,P[-1],lab,k))
        else:
            for k,lab,cols,g,P,info,_ in L:
                q=control(P);size,full=info
                if any(str(inv.get(z[0],'')).startswith(BACKDROPS) for z in P) or str(inv.get(k,'')).startswith(BACKDROPS):continue
                Pa=V.shape(r)[2]
                vis=[(j,c) for j,c in cols if c[3]>50 and(j[0]=='line' or thick(Pa[j[1]])<(40 if s.stem=='dataslatemenu' else 13))]
                if not vis or size>26000 and full>.8 or len(vis)<len([1 for j,c in cols if c[3]>50]) and not all(contrast(c,g)<2.1 for j,c in cols if c[3]>50):continue
                hue=lambda c:max(c[:3])-min(c[:3])>90
                B=[contrast(np.array(c[:3])*c[3]/255+g*(1-c[3]/255),g)<(1.45 if hue(c) else 2.1) for j,c in vis];bad=(any(B) if s.stem=='dataslatemenu' else all(B)) and light(g)<.18
                if q:F_[q[0],q[1]].append((bad,tuple(q[4][1][:3]),g,1,'shape',r,lab,k))
                else:dup[r].setdefault(tuple(j for j,_ in vis),[]).append((bad,[(j,c) for j,c in vis],g,P[-1],lab,k))
    edits=collections.defaultdict(dict);rep=[]
    for (h,i),L in F_.items():
        bad=[q for q in L if q[0]];good=[q for q in L if not q[0]]
        if not bad:continue
        new=relit(bad[0][1],np.mean([q[2] for q in bad],0))
        if any(contrast(new,q[2])<min(3,contrast(bad[0][1],q[2])) for q in good if q[4]=='text' or light(q[2])>.18):rep.append(('both ways',inv.get(h,h),i,D.hx(bad[0][1]),D.hx(np.mean([q[2] for q in bad],0)),D.hx(np.mean([q[2] for q in good],0)),bad[0][6],good[0][6]));continue
        cxset[h,i]=new
    # clips that a script fills (rows of buttons): their colour is set where they are placed
    for h in [0]+[k for k,x in V.db.items() if x[0]==39]:
        for i,(a,v,_) in enumerate(tags(V.db[h][1],4)):
            if a in(26,70):
                o=obj(a,v)
                if o[4] and flat(o[4]) and (h,i) not in cxset and o[1].startswith(('ButtonBar','MissionButton')) and light(o[4][1])<.12:cxset[h,i]=relit(o[4][1],s.g0)
    body={}
    for (h,i),new in cxset.items():body.setdefault(h,{})[i]=new
    for h,E in body.items():                                                    # the frames of a fade carry the colour too
        T_=[(i,a,v,obj(a,v) if a in(26,70) else None) for i,(a,v,_) in enumerate(tags(V.db[h][1],4))];at={};rgb={}
        for i,a,v,o in T_:
            if not o:continue
            if o[0] is not None:at[o[2]]=o[0]
            if o[4] is not None and flat(o[4]):rgb[i]=(o[2],at.get(o[2]),tuple(o[4][1][:3]))
        for i in rgb:
            if i in E:continue
            near=[j for j in E if j in rgb and rgb[j]==rgb[i]]
            if near:E[i]=E[min(near,key=lambda j:abs(j-i))]
        for i,new in E.items():
            o=next(q[3] for q in T_ if q[0]==i);edits[h][i]=(None,None,(o[4][0],(*[int(round(float(v))) for v in new],o[4][1][3])));n+=1
    for r,L in text.items():
        bad=[q for q in L if q[0]]
        if not bad:continue
        good=[q for q in L if not q[0]];new=relit(bad[0][1],np.mean([q[2] for q in bad],0))
        plain=all(q[4][4][0][:3]==(256,256,256) and not any(q[4][4][1][:3]) for q in L)
        if plain and all(contrast(new,q[2])>=min(3,contrast(q[1],q[2])) for q in good):
            x=M.db[r];x[1]=recolour_field(x[1],new);x[2]=None;n+=1
        else:
            for q in bad:
                h,i=q[4][:2];same=[z for z in good if z[4][:2]==(h,i) and contrast(new,z[2])<min(3,contrast(z[1],z[2]))]
                if same:rep.append(('text both ways',inv.get(h,h),r,q[5],D.hx(q[1]),D.hx(q[2]),D.hx(same[0][2])));continue
                c=q[4][4];edits[h][i]=(None,None,((0,0,0,c[0][3]),(*[int(round(float(v))) for v in relit(q[1],q[2])],c[1][3])));n+=1;rep.append(('text by placement',inv.get(h,h),r,q[5],D.hx(q[1]),D.hx(q[2])))
    for r,X in dup.items():
        L=[q for z in X.values() for q in z];bad=[q for q in L if q[0]]
        if not bad:continue
        good=[q for q in L if not q[0]];g=np.mean([q[2] for q in bad],0);want={}
        for j,c in bad[0][1]:want[j]=relit(c,g,3.2) if contrast(c,g)<2.1 or s.stem!='dataslatemenu' else c[:3]
        t,b=V.db[r]
        def paint(src):
            q=bytearray(src)
            for o,kind,j in spots(t,src):
                key=('line' if kind=='line' else 'fill',j)
                if key in want:q[o:o+3]=bytes(int(v) for v in want[key])
            return bytes(q)
        idn=all(q[3][4][0][:3]==(256,256,256) and not any(q[3][4][1][:3]) for q in bad)
        if not idn:rep.append(('shape under a colour',inv.get(bad[0][3][0],bad[0][3][0]),r,bad[0][4]))
        if all(contrast(relit(c,g,3.2),q[2])>=min(2.2,contrast(c0,q[2])) for q in good for (_,c0),c in zip(q[1],[c for _,c in bad[0][1]])):swap(M,r,t,paint(b));n+=1
        else:
            j=next(M.ids);use=0
            for q in bad:
                h,i,pi=q[3][:3]
                if any(z[3][:3]==(h,i,pi) for z in good):rep.append(('shape both ways',inv.get(h,h),r,q[4]));continue
                e=edits[h].get(pi);edits[h][pi]=(j,None,e[2] if e else (q[3][4] if q[3][4]!=SD.ID else SAFE));use=1
            if use:nb=paint(b);M.before(r,tag(t,w16(j)+nb[2:]));n+=1
    for h,E in edits.items():D.apply(s.L,h,E)
    raw=M.out();open(p,'wb').write(raw)
    if log is not None:log.extend(rep)
    return n
def constants(p,own):
    """whole numbers a script keeps as colours, changed in the script's own table"""
    raw=open(p,'rb').read();hd,ts=unpack(raw);out=[];n=0
    def pool(b,i,signed_):
        nonlocal n
        def u(i):
            v=s=0
            while 1:
                c=b[i];i+=1;v|=(c&127)<<s;s+=7
                if c<128 or s>=35:return v,i
        def w(v):
            o=b''
            while 1:
                c=v&127;v>>=7;o+=bytes([c|(128 if v else 0)])
                if not v:return o
        c,j=u(i);o=b[i:j]
        for _ in range(max(0,c-1)):
            v,k=u(j)
            if v in own:o+=w(own[v]);n+=1
            else:o+=b[j:k]
            j=k
        return o,j
    for t,b,h in ts:
        if t==82:
            i=b.index(b'\0',4)+1;j=i+4;a,j2=pool(b,j,1);c,j3=pool(b,j2,0);b=b[:j]+a+c+b[j3:];h=None
        out.append(h+b if h is not None else tag(t,b))
    if n:
        from tint3 import pack
        open(p,'wb').write(pack(raw,hd,out))
    return n
CREAM=0xE6D8B6
CONST=dict(researchmenu={4343626:CREAM},chargenmenu={2308933:CREAM})
if __name__=='__main__':
    a=sys.argv[1:];dark='--ink' in a;a=[q for q in a if q!='--ink'];DIR=a[0].rstrip('/')+'/';rules()
    for f in a[1:] or sorted(os.listdir(DIR)):
        if f.rsplit('.',1)[0].replace('_lrg','') in STEMS:
            stem=f.rsplit('.',1)[0].replace('_lrg','')
            if not dark:
                n=leather(DIR+f)
                if stem=='chargenmenu':n+=golds(DIR+f)
                print(f,n,'pieces',flush=True)
            else:
                log=[];n=[ink(DIR+f,log) for _ in range(2)];c=constants(DIR+f,CONST[stem]) if stem in CONST else 0;print(f,*n,'letters and lines,',c,'colours in the script',flush=True);[print('   ',*l) for l in dict.fromkeys(map(tuple,log))]
