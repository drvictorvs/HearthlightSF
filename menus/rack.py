"""The open container panel (vanilla and StarUI HUD), item cards with one picture per card kind, the mods panel,
the plate behind the HUD item card, the health panel's star and label, the leader line and its ring.
python3 rack.py dir core|full (in place). Run before safe.py."""
import sys,os,re,textwrap,math; sys.path[:0]=['/work/core','/work/core/hl','/work/hl','/work/core/s1']
import numpy as np,cv2,pics,places as PL
from movie import *
from tools22 import mat,cxform
from hudbuild import lossless
from meters3 import WriteBits,signed,with_cx
from tint3 import pack
from build3 import image_fill
from cards3 import stain
from resize import cut
import pcode as P
F='/work/art/out/'
SAFE=((256,256,256,255),(0,0,0,0));NONE=((256,256,256,0),(0,0,0,0));GOLD=(247,222,180);INK=lambda a=256:((0,0,0,a),(*GOLD,0))
def rect_shape(k,ref,r,full=None):
    """Shape3 rectangle r=(x0,y0,w,h) in units that shows its part of a picture laid over full"""
    x0,y0,w,h=[int(round(v*20)) for v in r];f=[int(round(v*20)) for v in(full or r)];b=WriteBits();b.group(x0,x0+w,y0,y0+h);box=b.done();e=WriteBits();e.num(4,1);e.num(4,0);n=max(signed(x0),signed(y0));e.bits+='000101'+format(n,'05b');e.num(n,x0);e.num(n,y0);e.bits+='1'
    for v,ver in((w,0),(h,1),(-w,0),(-h,1)):
        m=max(2,signed(v));assert m<=17;e.bits+='11'+format(m-2,'04b')+'0'+str(ver);e.num(m,v)
    e.bits+='000000';return tag(32,w16(k)+box+b'\x01'+image_fill(None,ref,(f[0],f[0]+f[2],f[1],f[1]+f[3]))+b'\0'+e.done())
def put(ch,d,m=(1,1,0,0),cx=SAFE,move=False,nm=''):
    """place or replace; m = scale x, scale y, x, y in units"""
    f=(1 if move else 0)|(2 if ch else 0)|(4 if m else 0)|(8 if cx else 0)|(32 if nm else 0)
    return tag(26,bytes([f])+w16(d)+(w16(ch) if ch else b'')+(mat(m[0],m[1],m[2]*20,m[3]*20) if m else b'')+(cxform(*cx) if cx else b'')+(nm.encode()+b'\0' if nm else b''))
class Mov:
    def __init__(s,path):
        s.raw=open(path,'rb').read();s.hd,s.ts=unpack(s.raw);s.ts=[list(x) for x in s.ts];s.used={u16(b) for t,b,_ in s.ts if len(b)>1};s.ids=(i for i in range(31000,65000) if i not in s.used);s.db={u16(x[1]):x for x in s.ts if x[0] in(2,22,32,83,39,37,11,33)};s.cls={}
        for t,b,_ in s.ts:
            if t==76:
                i=2
                for _ in range(u16(b)):e=b.index(b'\0',i+2);s.cls[b[i+2:e].decode()]=u16(b,i);i=e+1
        s.pre={};s.pics={}
    def pic(s,arr):
        k=next(s.ids);r=lossless(k,arr=np.clip(arr,0,255).round().astype(np.uint8));return r
    def before(s,k,*tags_):s.pre.setdefault(k,[]).extend(tags_)
    def sprite(s,k,fn):
        """fn(frame, label, tag code, value, full tag, obj or None) -> bytes or None to keep"""
        x=s.db[k];b=x[1];out=[b[:4]];fr=1;lab=''
        for a,v,h in tags(b,4):
            if a==43:lab=v[:v.index(b'\0')].decode()
            o=obj(a,v) if a in(26,70) else None;r=fn(fr,lab,a,v,h+v,o);out.append(h+v if r is None else r)
            if a==1:fr+=1
        x[1]=b''.join(out);x[2]=None
    def out(s):
        r=[]
        for t,b,h in s.ts:
            k=u16(b) if t in(2,22,32,83,39) and len(b)>1 else None
            if k in s.pre:r+=s.pre.pop(k)
            r.append(h+b if h is not None else tag(t,b))
        assert not s.pre;return pack(s.raw,s.hd,r)
def cx_of(full,a,v,fn):return tag(a,with_cx(a,v,fn))
def cards(M,lrg):
    """each kind of item card gets a panel of its own height instead of one tall picture pressed flat"""
    n=0
    for k,x in list(M.db.items()):
        if x[0]!=39 or b'MiscDescription\0' not in x[1] or b'Medicine\0' not in x[1]:continue
        cur={};made={};todo=[]
        def look(fr,lab,a,v,full,o):
            if a in(5,28):cur.pop(u16(v,2) if a==5 else u16(v),None)
            if not o or o[2]>4:return
            if o[0] is not None:cur[o[2]]=o[0]
            c=cur.get(o[2]);q=M.db.get(c)
            if lab in('MiscDescription','Misc','Medicine') and o[3] and q and q[0] in(2,22,32,83) and shape(*q[:2])[1][0][0]>=64:
                b=shape(*q[:2])[0];W,H=(b[1]-b[0])/20*o[3][0],(b[3]-b[2])/20*o[3][1];todo.append((fr,o[2],round(W,2),round(H,2)))
        M.sprite(k,look)
        if not todo:continue
        for fr,d,W,H in todo:
            ref,t=M.pic(cut('panel',W,H));i=next(M.ids);made[fr,d]=i;M.before(k,t,rect_shape(i,ref,(0,0,W,H)))
        def edit(fr,lab,a,v,full,o):
            if o and (fr,o[2]) in made:n_=made.pop((fr,o[2]));return put(n_,o[2],(1,1,o[3][4],o[3][5]),SAFE,bool(v[0]&1) or fr>todo[0][0])
        M.sprite(k,edit);assert not made;n+=len(todo);print('   card panels',k,todo)
    return n
def modspanel(M,lrg):
    n=0
    for k,x in list(M.db.items()):
        if x[0]!=39:continue
        for a,v,_ in list(tags(x[1],4)):
            if a in(26,70) and obj(a,v)[1]=='BGMods_mc' and (not obj(a,v)[4] or obj(a,v)[4][0][0]>0):
                host=obj(a,v)[0];inner=[obj(p,q)[0] for p,q,_ in tags(M.db[host][1],4) if p in(26,70) and obj(p,q)[1]=='Internal_mc']
                if not inner:continue
                w=inner[0];s=[obj(p,q)[0] for p,q,_ in tags(M.db[w][1],4) if p in(26,70)];
                if len(s)!=1 or shape(*M.db[s[0]][:2])[1][0][0]<64 or (w,'done') in M.pics:continue
                M.pics[w,'done']=1;b=shape(*M.db[s[0]][:2])[0];ref,t=M.pic(cut('panel',*((500,236) if lrg else (360,170))));i=next(M.ids);M.before(w,t,rect_shape(i,ref,(b[0]/20,b[2]/20,(b[1]-b[0])/20,(b[3]-b[2])/20)))
                M.sprite(w,lambda fr,lab,a_,v_,full,o:put(i,o[2],(o[3][0],o[3][1],o[3][4],o[3][5]),SAFE) if o and o[3] else None);n+=1;print('   mods panel',w,[round(q/20) for q in b])
    return n
S=1.3334;RW=422.;TOP=30.5;CAP=24.;FADE=6.
LOW=14;STEP=2;UNDER=11;heights=[h+44+UNDER for h in range(LOW,391,STEP)];RH=heights[-1]      # list height for an empty container, and the steps the case is cut in; never scaled, or the name board is pressed flat
# UNDER: how far the case reaches below the list (StarUI: 5), so the last row stays clear of the inner line; the buttons follow it
TEXTX=34        # the container's name; StarUI Injector sets a 16 unit icon just before the first letter, and it has to clear the rim
HEADY=-40.5     # StarUI: -40. In the game the capitals then stand in the middle between the board's gold lines
MID=-29         # that middle, 15 units below the top of the case, measured from the list
def rackpic():
    """one case: a mahogany nameboard set on the front of a leather lined panel"""
    W,H=round(RW*S),round(RH*S);o=np.zeros((H,W,4),np.float32);y0=round(23.5*S);b=np.clip(cut('panel',RW,RH-23.5),0,255);b=b[:H-y0,:W];o[y0:y0+b.shape[0],:b.shape[1]]=b
    if y0+b.shape[0]<H:o[-1]=o[-2]
    h=stain(RW,TOP).astype(np.float32);h=cv2.resize(np.dstack([h[...,:3]*h[...,3:]/255,h[...,3]]),(W,round(TOP*S)),interpolation=cv2.INTER_AREA);n=h.shape[0]
    y=np.arange(H,dtype=np.float32)-n;sh=.62*np.exp(-np.maximum(y,0)/(3.2*S))*(y>=0);o[...,:3]*=(1-sh)[:,None,None]
    a=h[...,3:]/255;d=o[:n].copy();da=d[...,3:]/255;oa=a+da*(1-a);o[:n,:,:3]=(h[...,:3]+d[...,:3]*da*(1-a)*.55)/np.maximum(oa,1e-4);o[:n,:,3:]=oa*255;return o
def tucked(W,H,up):
    p=np.clip(cut('panel',W,H),0,255).astype(np.float32);k=p.shape[0]/H;y=(np.arange(p.shape[0])+.5)/k-up;p[...,:3]*=(1-.62*np.exp(-np.maximum(y,0)/3.2))[:,None,None];return p
def ship(M,lrg):
    """the same panel inside a ship: its name bar was still the game's flat teal"""
    rows(M,'core');root=next(v for n,v in M.cls.items() if n.endswith('ShipHudQuickContainer'));O=[obj(a,v) for a,v,_ in tags(M.db[root][1],4) if a in(26,70)];hd_=next(o for o in O if o[1]=='Header_mc');box=O[0]
    inner=lambda k:next(obj(a,v)[0] for a,v,_ in tags(M.db[k][1],4) if a in(26,70))
    s=inner(hd_[0]);b=[q/20 for q in shape(*M.db[s][:2])[0]];W,H=(b[1]-b[0])*hd_[3][0],(b[3]-b[2])*hd_[3][1];ref,t=M.pic(stain(W,H));i=next(M.ids);M.before(hd_[0],t,rect_shape(i,ref,(b[0],b[2],b[1]-b[0],b[3]-b[2])));M.sprite(hd_[0],lambda fr,lab,a,v,full,o:put(i,o[2],(1,1,0,0),SAFE) if o else None)
    s=inner(box[0]);b=[q/20 for q in shape(*M.db[s][:2])[0]];ky=box[3][1];top=(hd_[3][5]+H-7-box[3][5])/ky;W2,H2=(b[1]-b[0])*box[3][0],(b[3]-top)*ky;ref,t2=M.pic(tucked(W2,H2,7.));j=next(M.ids);M.before(box[0],t2,rect_shape(j,ref,(b[0],top,b[1]-b[0],b[3]-top)));M.sprite(box[0],lambda fr,lab,a,v,full,o:put(j,o[2],(1,1,0,0),SAFE) if o else None)
    M.sprite(root,lambda fr,lab,a,v,full,o:cx_of(full,a,v,lambda c:SAFE) if o and o[2]==box[2] else cx_of(full,a,v,lambda c:INK()) if o and o[1]=='TargetName_tf' else None);print('   ship case',round(W2),round(H2))
def rack(M):
    """clip with one frame for every STEP units of list length: a piece cut from the top of the case, and its foot"""
    p=rackpic();ref,t=M.pic(p);full=(0,0,RW,RH);tags_=[t];foot=next(M.ids)
    n=round(CAP*S);f=p[-n:].copy();f[...,3]*=np.clip((np.arange(n)+.5)/(FADE*S),0,1)[:,None];r2,t=M.pic(f);tags_+=[t,rect_shape(foot,r2,(0,RH-CAP,RW,CAP))];q=[tag(1,b'')]      # the foot fades into any length of leather; the first frame stays empty
    for i,h in enumerate(heights):
        s=next(M.ids);tags_.append(rect_shape(s,ref,(0,0,RW,h-CAP+FADE+2),full));q+=[put(s,1,(1,1,0,0),SAFE,i>0),put(foot,2,(1,1,0,h-RH),SAFE) if not i else put(0,2,(1,1,0,h-RH),None,True),tag(1,b'')]
    k=next(M.ids);tags_.append(tag(39,w16(k)+w16(len(heights)+1)+b''.join(q)+tag(0,b'')));return k,tags_
TINT={'':SAFE,'Rare':((176,240,256,236),(0,8,12,0)),'Epic':((214,190,256,236),(8,0,16,0)),'Legendary':((256,224,150,236),(14,8,0,0)),'Exotic':((188,226,256,236),(0,6,14,0))}
def rows(M,ed):
    k=M.cls.get('Shared.AS3.QuickContainer.QuickContainerListEntry') or next(v for n,v in M.cls.items() if n.endswith('QuickContainerListEntry'));W,H=0,0
    for a,v,_ in tags(M.db[k][1],4):
        if a in(26,70) and obj(a,v)[1]=='Border_mc':o=obj(a,v);w=M.db[o[0]];c=obj(*[(p,q) for p,q,_ in tags(w[1],4) if p in(26,70)][0]);b=shape(*M.db[c[0]][:2])[0];W,H=(b[1]-b[0])/20*o[3][0],(b[3]-b[2])/20*o[3][1];bd=o[2];break
    art={};T=[]
    for key,arr in [('off',cut('dark',W+4,H))]+[(r,stain(W+4,H,r or None)) for r in('','Rare','Epic','Legendary','Exotic')]:
        ref,t=M.pic(arr);i=next(M.ids);art[key]=i;T+=[t,rect_shape(i,ref,(-4,0,W+4,H))]
    if ed=='full':      # StarUI keeps its rows on the first frame, so it gets one clip with every state and switches that
        q=[]
        for j,ra in enumerate(('','Rare','Epic','Legendary','Exotic')):q+=[put(art['off'],1,(1,1,0,0),(TINT[ra][0][:3]+(236,),TINT[ra][1]),j>0),tag(1,b''),put(art[ra],1,(1,1,0,0),SAFE,True),tag(1,b'')]
        clip=next(M.ids);T.append(tag(39,w16(clip)+w16(10)+b''.join(q)+tag(0,b'')))
    M.before(k,*T);first=[1]
    def fn(fr,lab,a,v,full,o):
        r=''
        if o and o[2]==bd:full=r=cx_of(full,a,v,lambda c:NONE)
        elif o and o[2]==3 and M.db.get(o[0],[0])[0]==39 or o and o[2]==3 and o[0] is None:r=cx_of(full,a,v,lambda c:NONE)
        if a==1:
            sel=lab.endswith('Selected');ra=lab.replace('Selected','').replace('Normal','');mv=not first[0];first[0]=0;more=put(clip,4,(1,1,0,0),NONE) if ed=='full' and not mv else b''
            return more+put(art[ra if sel else 'off'],2,(1,1,0,0),SAFE if sel else(TINT[ra][0][:3]+(236,),TINT[ra][1]),mv)+full
        return r or None
    M.sprite(k,fn);print('   rows',k,round(W,1),round(H,1));return W,H
def widget(M,ed,lrg):
    rows(M,ed)
    # the name bar over plain things and containers: mahogany with gold letters instead of flat cream
    k=next(v for n,v in M.cls.items() if n.endswith('TitleBox_3'));ref,t=M.pic(stain(431,30.4));i=next(M.ids);M.before(k,t,rect_shape(i,ref,(0,-15.2,431,30.4)))
    M.sprite(k,lambda fr,lab,a,v,full,o:put(i,o[2],(1,1,0,0),SAFE) if o and lab=='Normal' and fr==1 else None)
    k=next(v for n,v in M.cls.items() if n.endswith('HUDRolloverHeader_Text_6'));M.sprite(k,lambda fr,lab,a,v,full,o:cx_of(full,a,v,lambda c:INK()) if o and fr==1 else None)
    # the travelling letters of an artifact were black on cream
    hk=M.cls['HUDRolloverHeader'];cnt=0
    for a,v,_ in tags(M.db[hk][1],4):
        if a in(26,70):
            o=obj(a,v);q=M.db.get(o[0])
            if q and q[0]==39 and not o[1]:
                L=[(p,z) for p,z,_h in tags(q[1],4) if p in(26,70)]
                if len(L)==1 and M.db.get(obj(*L[0])[0],[0])[0]==37 and not (obj(*L[0])[4] and obj(*L[0])[4][0][0]==0):M.sprite(o[0],lambda fr,lab,a_,v_,full,z:cx_of(full,a_,v_,lambda c:INK()) if z else None);cnt+=1
    # nothing behind the item card: its two boxes are solid, and this plate showed at their corners, stretched
    k=M.cls['HUDRolloverItemCard'];bg=[obj(a,v)[0] for a,v,_ in tags(M.db[k][1],4) if a in(26,70) and obj(a,v)[1]=='Background_mc'][0];M.sprite(bg,lambda fr,lab,a,v,full,o:cx_of(full,a,v,lambda c:NONE) if o else None)
    # the vanilla container panel keeps its leather but loses the thin cream outline around it
    root=M.cls['HUDRolloverActivationWidget'];lab='';box=None
    for a,v,_ in tags(M.db[root][1],4):
        if a==43:lab=v[:v.index(b'\0')].decode()
        if a in(26,70) and lab=='Inventory' and box is None and obj(a,v)[0] and M.db[obj(a,v)[0]][0]==39 and not obj(a,v)[1]:box=obj(a,v)[0]
    lines=[0]
    def hush(fr,lab,a,v,full,o):
        if o and M.db.get(o[0],[0])[0] in(2,22,32,83) and not shape(*M.db[o[0]][:2])[1]:lines[0]+=1;return cx_of(full,a,v,lambda c:NONE)
    M.sprite(box,hush)
    # tuck the case behind the name bar, as a board set on its front
    out_=next(obj(a,v)[3] for a,v,_ in tags(M.db[root][1],4) if a in(26,70) and obj(a,v)[0]==box);inn=next(obj(a,v) for a,v,_ in tags(M.db[box][1],4) if a in(26,70) and M.db[obj(a,v)[0]][0]==39);pan=[obj(a,v)[0] for a,v,_ in tags(M.db[inn[0]][1],4) if a in(26,70)][0]
    kx,ky=out_[0]*inn[3][0],out_[1]*inn[3][1];b=[q/20 for q in shape(*M.db[pan][:2])[0]];up=7.;W,H=(b[1]-b[0])*kx,(b[3]-b[2])*ky+up;ref,t=M.pic(tucked(W,H,up));i=next(M.ids);M.before(inn[0],t,rect_shape(i,ref,(b[0],b[2]-up/ky,b[1]-b[0],b[3]-b[2]+up/ky)));M.sprite(inn[0],lambda fr,lab,a,v,full,o:put(i,o[2],(1,1,0,0),SAFE) if o else None)
    M.sprite(box,lambda fr,lab,a,v,full,o:cx_of(full,a,v,lambda c:SAFE) if o and o[0]==inn[0] else None)
    print('   case',round(W),round(H),end=' ');print('   outlines',lines[0],'artifact letters',cnt)
    if ed=='full':
        k,T=rack(M);lst=[obj(a,v)[0] for a,v,_ in tags(M.db[root][1],4) if a in(26,70) and obj(a,v)[1]=='ContainerList_mc'][0];M.before(lst,*T);d=[obj(a,v) for a,v,_ in tags(M.db[lst][1],4) if a in(26,70)];assert [o[1] for o in d]==['Border_mc','ScrollBar'] and d[0][2]==1 and d[1][2]>2
        M.sprite(lst,lambda fr,lab,a,v,full,o:full+put(k,2,(1,1,0,0),NONE) if o and o[1]=='Border_mc' else None);print('   case',k)
Q=lambda n:'QName(PackageNamespace(""),"%s")'%n
LL='QName(PrivateNamespace("M8r.Starfield.Component:LootList"),"%s")'
def mtext(t,name=None):
    L=t.split('\n')
    i=next(i for i,l in enumerate(L) if '"%s")'%name in l and l.strip().startswith('trait method')) if name else next(i for i,l in enumerate(L) if re.match(r'\s*public function \w+\(',l) or l.strip()=='iinit')
    s=next(j for j in range(i,len(L)) if L[j].strip()=='method');ind=len(L[s])-len(L[s].lstrip());e=next(j for j in range(s,len(L)) if L[j].strip()=='end ; method' and len(L[j])-len(L[j].lstrip())==ind);return '\n'.join(l.strip() for l in L[s:e+1])+'\n'
def sub1(m,a,b,n=1):assert m.count(a)==n,(a,m.count(a));return m.replace(a,b)
def grow(m,st=0,lc=0):
    m=re.sub(r'maxstack (\d+)',lambda q:'maxstack %d'%(int(q[1])+st),m);return re.sub(r'localcount (\d+)',lambda q:'localcount %d'%(int(q[1])+lc),m)
def scripts(path):
    """StarUI's own list: show the case instead of drawing plain boxes"""
    b,A=P.bodies(path);C='M8r.Starfield.Component.LootList';t=P.export(path,C,'/work/ffdec/rk1');ink=(GOLD[0]<<16)|(GOLD[1]<<8)|GOLD[2]
    setc=re.compile(r'pushbyte 0\n(callproperty Multiname\("setColor")')
    m=mtext(t);m,n=setc.subn('pushint %d\n\\1'%ink,m);assert n==1
    m=sub1(m,'pushbyte 18\n','pushbyte %d\n'%TEXTX);ctor=grow(sub1(m,'returnvoid\n','getlocal0\ngetlocal2\ngetlocal2\ngetproperty %s\ndecrement\ncallproperty %s, 1\npushbyte 2\ncallpropvoid %s, 2\ngetlocal0\npushstring "enterFrame"\ngetlocal0\ngetproperty %s\ncallpropvoid %s, 2\nreturnvoid\n'%(Q('numChildren'),Q('getChildAt'),Q('addChildAt'),Q('eventDisableInput'),Q('addEventListener'))),2)
    m=mtext(t,'setListColumns');cols,n=setc.subn('pushint %d\n\\1'%ink,m);assert n==1
    m=mtext(t,'updateDimensionAndMode');dim=sub1(sub1(sub1(m,'pushbyte -20\n','pushbyte -23\n'),'pushbyte -4\n','pushbyte -14\n'),'pushbyte 1\n','pushbyte %d\n'%LOW);dim,n=re.subn(r'pushbyte -14\npushbyte 24\nsubtract\npushbyte 2\nsubtract\n','pushdouble %.1f\n'%HEADY,dim);assert n==2,n
    m=mtext(t,'setDimension');i=m.index('getlocal1\niffalse ');j=m.index('\n',i+10)+1;m=m[:i]+m[j:]                   # the scanner's list sits in the same case
    m,n=re.subn(r'pushint 16777215\npushbyte 1\n','pushint 16777215\npushbyte 0\n',m);assert n==3,n
    m=sub1(m,'pushbyte 0\npushdouble 0.8\n','pushbyte 0\npushbyte 0\n');m=sub1(m,'pushbyte 5\n','pushbyte %d\n'%UNDER)
    prop=lambda n,code:'getlocal 6\n'+code+'setproperty %s\n'%Q(n);math2=lambda f:'getlex %s\n'%Q('Math')
    draw='getlocal0\npushbyte 2\ncallproperty %s, 1\ncoerce_a\nsetlocal 6\n'%Q('getChildAt')
    draw+='getlex %s\npushbyte 0\ngetlex %s\npushshort %d\ngetlocal3\npushdouble %.1f\nsubtract\npushdouble %.1f\ndivide\ncallproperty %s, 2\ncallproperty %s, 2\nconvert_i\nsetlocal 7\n'%(Q('Math'),Q('Math'),len(heights)-1,LOW-STEP/2,STEP,Q('min'),Q('max'))
    draw+='getlocal 6\ngetlocal 7\npushbyte 2\nadd\ncallpropvoid %s, 1\n'%Q('gotoAndStop')
    draw+=prop('x','pushbyte -23\n')+prop('y','pushbyte -44\n')+prop('scaleX','getlocal2\npushbyte 49\nadd\npushdouble %.1f\ndivide\n'%RW)
    draw+=prop('scaleY','getlex %s\npushbyte 1\ngetlocal3\npushbyte %d\nadd\npushdouble %.1f\ndivide\ncallproperty %s, 2\n'%(Q('Math'),44+UNDER,RH,Q('max')))      # only a list set longer than StarUI's own 390 is stretched
    size=grow(sub1(m,'returnvoid\n',draw+'returnvoid\n'),2,2)
    m=mtext(t,'colorize');i=m.index('getlocal0\ngetproperty '+LL%'bgHeader');tint='getlocal0\npushbyte 2\ncallproperty %s, 1\ngetproperty %s\ngetlocal2\nsetproperty %s\n'%(Q('getChildAt'),Q('transform'),Q('colorTransform'));col=grow(m[:i]+tint+m[i:],2)
    key=lambda c,n:b[(c,n)];ck=next(k for k in b if k[0]=='LootList' and k[1]=='<init>')
    P.replace(path,path+'.1',C,[(b[ck],ctor),(key('LootList','setListColumns'),cols),(key('LootList','updateDimensionAndMode'),dim),(key('LootList','setDimension'),size),(key('LootList','colorize'),col)])
    C2='M8r.Starfield.Component.LootListEntry';t=P.export(path,C2,'/work/ffdec/rk2');m=mtext(t,'init2');m,n=re.subn(r'pushint 16777215\npushbyte 1\n','pushint 16777215\npushbyte 0\n',m);assert n==1
    R='getlocal0\ngetproperty %s\n'%Q('Rarity_mc')      # an unused slot of the game's own row class holds the clip
    ini2=grow(sub1(m,'returnvoid\n',R+'getlocal0\ngetproperty %s\ngetproperty %s\npushdouble 370.9\ndivide\nsetproperty %s\nreturnvoid\n'%(Q('Border_mc'),Q('width'),Q('scaleX'))),2)
    m=mtext(t,'init');i=m.index('pushscope\n')+10
    ini=grow(m[:i]+'getlocal0\ngetlocal0\npushbyte 3\ncallproperty %s, 1\nsetproperty %s\n'%(Q('getChildAt'),Q('Rarity_mc'))+'getlocal0\npushbyte 1\ncallproperty %s, 1\npushfalse\nsetproperty %s\n'%(Q('getChildAt'),Q('visible'))+'getlocal0\n'+R+'pushbyte 1\ncallpropvoid %s, 2\n'%Q('addChildAt')+R+'pushbyte 1\nsetproperty %s\n'%Q('alpha')+R+'pushbyte 1\ncallpropvoid %s, 1\n'%Q('gotoAndStop')+m[i:],3)
    m=mtext(t,'applyRarityColor');j=m.rindex('returnvoid\n')
    rar=grow(m[:j]+R+'getlex %s\npushbyte 0\ngetlex %s\npushbyte 4\ngetlocal1\ncallproperty %s, 2\ncallproperty %s, 2\npushbyte 2\nmultiply\ngetlocal2\npushdouble 0.3\ngreaterthan\niftrue lit\npushbyte 1\njump lamp\nlit:\npushbyte 2\nlamp:\nadd\ncallpropvoid %s, 1\n'%(Q('Math'),Q('Math'),Q('min'),Q('max'),Q('gotoAndStop'))+m[j:],5)
    P.replace(path+'.1',path,C2,[(key('LootListEntry','init2'),ini2),(key('LootListEntry','init'),ini),(key('LootListEntry','applyRarityColor'),rar)]);os.remove(path+'.1')
def icon(path):
    """StarUI Injector SF puts its icon on the widget as SUII_<name>, white, and centres it on the line of text, not on the capitals.
    While the list is open this gives it the letters' gold and the middle of the name board, and white again for the other prompts.
    It lives in CList.eventDisableInput, which StarUI left empty, and runs once a frame."""
    C='M8r.Starfield.Component.ColumnedList.CList';b,A=P.bodies(path);t=P.export(path,C,'/work/ffdec/rk4');m=mtext(t,'eventDisableInput');assert m.count('\n')<25,m
    g=lambda n:'getproperty %s\n'%Q(n);col=lambda *v:'getlocal3\n'+g('transform')+'findpropstrict {0}\n{1}constructprop {0}, {2}\nsetproperty {3}\n'.format('QName(PackageNamespace("flash.geom"),"ColorTransform")',''.join('pushdouble %.4f\n'%q for q in v),len(v),Q('colorTransform'))
    code='getlocal0\n'+g('parent')+'coerce_a\nsetlocal 4\ngetlocal 4\niffalse done\ngetlocal 4\n'+g('numChildren')+'convert_i\nsetlocal2\njump test\nloop:\nlabel\ngetlocal2\ndecrement_i\nsetlocal2\ngetlocal 4\ngetlocal2\ncallproperty %s, 1\ncoerce_a\nsetlocal3\n'%Q('getChildAt')
    code+='getlocal3\n'+g('visible')+'iffalse test\ngetlocal3\n'+g('name')+'pushstring "SUII_"\ncallproperty QName(Namespace("http://adobe.com/AS3/2006/builtin"),"indexOf"), 1\npushbyte 0\nifne test\n'
    code+='getlex {0}\ngetlocal3\n{1}{2}{3}pushdouble {4:.4f}\nsubtract\ncallproperty {5}, 1\npushdouble 0.01\nlessthan\nsetlocal 5\ngetlocal0\n{6}iffalse plain\n'.format(Q('Math'),g('transform'),g('colorTransform'),g('blueMultiplier'),GOLD[2]/255,Q('abs'),g('visible'))      # local 5: it is gold already
    code+='getlocal3\ngetlocal0\n'+g('y')+'pushbyte %d\ngetlocal0\n'%MID+g('scaleY')+'multiply\nadd\npushbyte 32\ngetlocal3\n'+g('scaleY')+'multiply\nsubtract\nsetproperty %s\n'%Q('y')       # the icons fill a box of 64
    code+='getlocal 5\niftrue test\n'+col(*[q/255 for q in GOLD])+'jump test\nplain:\ngetlocal 5\niffalse test\n'+col()+'test:\ngetlocal2\npushbyte 0\nifgt loop\ndone:\n'
    i=m.index('pushscope\n')+10;m=grow(m[:i]+code+m[m.rindex('returnvoid'):],6,5);P.replace(path,path+'.1',C,[(b[('CList','eventDisableInput')],m)]);os.replace(path+'.1',path)
def line(path):
    b,A=P.bodies(path);C='Shared.AS3.RolloverReticle';t=P.export(path,C,'/work/ffdec/rk3');m=mtext(t,'UpdateReticleLine');m=sub1(m,'pushbyte 1\npushint 16777215\npushbyte 1\n','pushdouble 1.6\npushint 15517316\npushbyte 1\n');k=next(k for k in b if k[1]=='UpdateReticleLine');P.replace(path,path+'.1',C,[(b[k],m)]);os.replace(path+'.1',path)
def ring(M):
    """the hollow circle at the end of the leader line"""
    k=[obj(a,v)[0] for a,v,_ in tags(M.db[M.cls['HUDRolloverWidget']][1],4) if a in(26,70) and obj(a,v)[1]=='Reticle_mc'][0];ref,t=M.pic(cv2.imread(F+'ring.png',-1));i=next(M.ids);M.before(k,t,rect_shape(i,ref,(-13,-13,26,26)))
    M.sprite(k,lambda fr,lab,a,v,full,o:put(i,o[2],(1,1,0,0),SAFE) if o else None)
def health(M,lrg):
    p=cv2.imread(F+'plate.png',-1);n=0
    for x in M.ts:
        if x[0]==36 and u16(x[1])==6003:_r,t=lossless(6003,arr=p[:90]);h=6 if u16(t)&63==63 else 2;x[1]=t[h:];x[2]=None;n+=1
    assert n==1
    if not lrg:         # the word stands on the same middle line as the star
        def fn(fr,lab,a,v,full,o):
            if o and o[1]=='Health_mc' or o and o[2]==dep[0] and o[3]:
                dep[0]=o[2];assert o[3][:4]==(1,1,0,0);i=3+(2 if v[0]&2 else 0) if a==26 else o[6]-0
                m0=i
                if a==70:
                    i=4
                    if v[1]&8 or(v[1]&16 and v[0]&2):i=v.index(b'\0',i)+1
                    m0=i+(2 if v[0]&2 else 0)
                _,e=matrix(v,m0);return tag(a,v[:m0]+mat(1,1,o[3][4]*20,(o[3][5]+1.8)*20)+v[e:])
        dep=[None];M.sprite(M.cls['BottomRightGroup'],fn)
def go(D,ed):
    for f in sorted(os.listdir(D)):
        stem,ext=os.path.splitext(f);lrg=stem.endswith('_lrg');base=stem.replace('_lrg','');p=D+'/'+f;M=None
        if ext not in('.swf','.gfx'):continue
        if base in('invitemcard','fanfaremenu','inventorymenu'):M=Mov(p);n=cards(M,lrg)+modspanel(M,lrg);M=M if n else None
        elif base=='hudrolloveractivationwidget':M=Mov(p);widget(M,ed,lrg)
        elif base=='hudrolloverwidget':M=Mov(p);ring(M)
        elif base=='shiphudquickcontainer':M=Mov(p);ship(M,lrg)
        elif base=='playerhudcomponents':M=Mov(p);health(M,lrg)
        if base in('hudmenu','spaceshiphudmenu'):line(p);print(f,'line')
        if not M:continue
        from resize import prune
        r=M.out();r=prune(r) if base!='playerhudcomponents' else r;open(p,'wb').write(r);print(f,len(M.raw),'->',len(r))
        if base=='hudrolloveractivationwidget' and ed=='full':scripts(p);icon(p)
        if base in('hudrolloverwidget','shiphudquickcontainer'):line(p)
if __name__=='__main__':go(sys.argv[1],sys.argv[2])
