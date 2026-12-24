"""The loading screen: coin dish, leather tray, card for the tip, brass XP tube, desk clock, a second tray for the statistics.
The script places most of these parts itself, every frame, so its numbers are changed together with the art (pcode.py)."""
import sys,re;sys.path[:0]=['/work/core/hl','/work/art']
from filt import *
from swfdraw import Movie
import cv2,numpy as np,pcode as PC,inlay3 as L3
from hudbuild import lossless,box_shape
from parts3 import cut
F='/work/art/out/'
# ---- the plan, in stage units (1920 x 1080)
LT=(91.25,751.05)                                   # LeftText_mc
TRAY=(158,800,1698,164);DISH=(64,788,188);CX,CY=158,882
CARD=(816,823,824,118);TEXT=(840,760)               # parchment; the tip's left edge and width
NAME_X,TUBE_Y,TUBE_W,TUBE_H=284,918,500,12;XP_Y=875
STAT=(264,698,1592,94);COLS=(292,1316);INFO=(1616,212)
CLOCK=(1676,150,845);WIN=(871,46)
PROMPT=(1856,984);SPIN=(1822,1024,.75)
rx=lambda x:round(x-LT[0],3)
ry=lambda y:round(y-LT[1],3)
# ---- art
SC=4/3
def soft(shape,rects,sig,al):
    m=np.zeros(shape,np.float32)
    for a in rects:m=np.maximum(m,a)
    return cv2.GaussianBlur(m,(0,0),sig)*al
def over(d,s,x,y):
    h,w=s.shape[:2];r=d[y:y+h,x:x+w];a=s[...,3:]/255;b=r[...,3:]/255;o=a+b*(1-a);r[...,:3]=(s[...,:3]*a+r[...,:3]*b*(1-a))/np.maximum(o,1e-5);r[...,3:]=o*255
def shadowed(parts,m=30,sig=11,al=.72,dy=7):
    """[(art, x, y in units)] on one sheet with a soft shadow; returns (sheet, box in units)"""
    x0=min(x for _,x,_ in parts)-m;y0=min(y for _,_,y in parts)-m;x1=max(x+a.shape[1]/SC for a,x,_ in parts)+m;y1=max(y+a.shape[0]/SC for a,_,y in parts)+m
    W,H=int(round((x1-x0)*SC)),int(round((y1-y0)*SC));S=np.zeros((H,W,4),np.float32);M=np.zeros((H,W),np.float32)
    for a,x,y in parts:
        X,Y=int(round((x-x0)*SC)),int(round((y-y0)*SC));h,w=a.shape[:2];M[Y:Y+h,X:X+w]=np.maximum(M[Y:Y+h,X:X+w],a[...,3]/255)
    sh=cv2.GaussianBlur(M,(0,0),sig);sh=np.roll(sh,int(dy*SC),0);sh[:int(dy*SC)]=0
    ed=np.clip(np.minimum(np.minimum(np.arange(W)[None],W-1-np.arange(W)[None])/14.,np.minimum(np.arange(H)[:,None],H-1-np.arange(H)[:,None])/14.),0,1);S[...,:3]=(4,6,9);S[...,3]=sh*ed*al*255
    for i,(a,x,y) in enumerate(parts):
        X,Y=int(round((x-x0)*SC)),int(round((y-y0)*SC));h,w=a.shape[:2]
        if i:         # what lies on top throws its shadow on what is below
            m=np.zeros((H,W),np.float32);m[Y+5:Y+5+h,X+4:X+4+w]=a[...,3]/255;S[...,:3]*=(1-.62*cv2.GaussianBlur(m,(0,0),7))[...,None]
        over(S,a.astype(np.float32),X,Y)
    return np.clip(S+.5,0,255).astype(np.uint8),(x0,y0,W/SC,H/SC)
def rd(n):return cv2.imread(F+n+'.png',-1).astype(np.float32)
def tube(w,h):
    """the same gauge as everywhere else, in two layers: brass and a dark bed, and the glass that lies over the gold"""
    import meters3 as M3
    a,(bx,b)=M3.gauge(w,h);a=a.astype(np.float32);x,y=int(round(bx*2)),int(round(b*2));lip=a.copy();n=a.shape[0]-2*y;v=(np.arange(n)+.5)/n
    c=np.array([12,19,29],np.float32)[None]*(.55+.95*v[:,None]);lip[y:-y,x:-x]=np.dstack([np.repeat(c[:,None],a.shape[1]-2*x,1),np.full((n,a.shape[1]-2*x),255.)]);return np.clip(lip+.5,0,255).astype(np.uint8),a[y:-y,x:-x].round().astype(np.uint8),bx,b
def liquid(h,sc=4,w=16):
    """gold; shaded only from top to bottom, because the script stretches it sideways"""
    n=int(h*sc);v=(np.arange(n)+.5)/n;L=.80+.34*np.exp(-((v-.40)/.26)**2)+.10*np.exp(-((v-.84)/.10)**2);c=np.array([50,152,234],np.float32)[None]*L[:,None]
    return np.dstack([np.repeat(np.clip(c,0,255)[:,None],w,1),np.full((n,w),255.)]).round().astype(np.uint8)
def window(w,h):
    """the clock's opening: brass lip round dark enamel"""
    import meters3 as M3
    m=cv2.imread(F+'gut30.png',-1).astype(np.float32);b=4.;m[...,:3]*=m[...,3:]/255;k=4;W,H=int((w+2*b)*k),int((h+2*b)*k);e=int(9*k);o=np.zeros((H,W,4),np.float32)
    row=np.hstack([m[:,:e],np.repeat(m[:,e:e+1]*0,W-2*e,1),m[:,-e:]]);mid=m[:,e:-e];
    while mid.shape[1]<W-2*e:mid=np.hstack([mid,mid[:,::-1]])
    row[:,e:W-e]=mid[:,:W-2*e];q=int(8*k);o[:q]=row[:q];o[-q:]=row[-q:];M_=row[q:-q];
    while M_.shape[0]<H-2*q:M_=np.vstack([M_,M_[::-1]])
    o[q:H-q]=M_[:H-2*q];o=cv2.resize(o,(int(round(W/2)),int(round(H/2))),interpolation=cv2.INTER_AREA);bx=int(b*2)
    y,x=np.mgrid[0:o.shape[0]-2*bx,0:o.shape[1]-2*bx].astype(np.float32);u=x/x.shape[1];v=y/x.shape[0];g=.55+.55*v+.35*np.exp(-((u-.3)/.35)**2)*v;c=np.array([22,15,9],np.float32)*g[...,None]
    edge=np.minimum(np.minimum(x,x.shape[1]-1-x),np.minimum(y*.6,x.shape[0]-1-y));c*=(1-.7*np.exp(-edge/4.))[...,None];gl=.05*np.clip(1-(v*1.6+u*.35),0,1);c+=255*gl[...,None]
    o[bx:-bx,bx:-bx,:3]=np.clip(c,0,255);o[bx:-bx,bx:-bx,3]=255;al=o[...,3:];return np.dstack([np.where(al>.5,o[...,:3]*255/np.maximum(al,.5),0),al]).clip(0,255).round().astype(np.uint8),b
# ---- the script
def num(v):
    v=float(v);return 'pushbyte %d'%v if v==int(v) and -128<=v<128 else 'pushshort %d'%v if v==int(v) and abs(v)<32768 else 'pushdouble %s'%repr(round(v,4))
class Edit:
    def __init__(s,text,name):s.name=name;s.t='\n'.join(l.strip() for l in PC.method(text,name).split('\n'));s.n=0
    def re(s,pat,new,count=1):
        t,k=re.subn(pat,new,s.t);assert k==count,(s.name,pat[:90],k);s.t=t;s.n+=k;return s
    def put(s,clip,prop,old,new,tf=False,count=1,own=False):
        """clip.prop = old  ->  new, where the listing reads  get clip [text_tf], push old, set prop"""
        mid=r'getproperty Multiname\("text_tf"[^\n]*\n' if tf else ''
        return s.re(r'(getproperty Multiname\("%s"[^\n]*\n%s)%s\n(setproperty (?:Multiname|QName)\((?:PackageNamespace\(""\),)?"%s")'%(clip,mid,re.escape(old),prop),lambda m:m.group(1)+(new if isinstance(new,str) else num(new))+'\n'+m.group(2),count)
def script(path,out):
    b,A=PC.bodies(path);T=PC.export(path,'LoadingMenu','/work/ffdec/pc');E={}
    def m(n,full=None):E[n]=Edit(T,full or 'LoadingMenu/private/'+n);return E[n]
    NS=re.search(r'Multiname\("LSCXPBack_mc",(\[[^\n]*\])\)',T).group(1);MN=lambda n:'Multiname("%s",%s)'%(n,NS);Q=lambda n:'QName(PrivateNamespace("LoadingMenu"),"%s")'%n;LTX='getlocal0\ngetproperty QName(PackageNamespace(""),"LeftText_mc")\n'
    # nothing moves any more: the tray has one place, with or without statistics
    c=m('<init>','LoadingMenu/LoadingMenu');c.re(r'pushshort 135\nsubtract\n(setproperty QName\(PackageNamespace\(""\),"y"\))',r'pushbyte 0\nsubtract\n\1')
    e=m('LSCCompactInitialLayout');e.re(r'pushbyte 100\n','pushbyte 0\n')
    tf=LTX+'getproperty '+MN('LoadScreenText_tf')+'\n'
    big=lambda n,size:[tf+'getproperty '+MN('textHeight'),num(CARD[3]-14),'ifngt fits%d'%n,tf+tf+'callproperty '+MN('getTextFormat')+', 0','dup','pushbyte %d'%size,'setproperty '+MN('size'),'callpropvoid '+MN('setTextFormat')+', 1','fits%d:'%n]
    tip=big(1,20)+big(2,17)+[tf.rstrip('\n'),num(ry(CY)-2),tf+'getproperty '+MN('textHeight'),'pushbyte 2','divide','subtract','setproperty '+MN('y'),'returnvoid']      # centred on the card, smaller if it is a long one
    e.re(r'returnvoid\n',lambda _:'\n'.join(x for x in tip if x)+'\n')
    # name and level start at the same place whatever the coin measures at that moment
    e=m('OnLoadingMenuDataUpdate');e.re(r'getlocal0\ngetproperty QName\(PackageNamespace\(""\),"LeftText_mc"\)\ngetproperty Multiname\("Player_Level_Icon"[^\n]*\ngetproperty Multiname\("width"[^\n]*\ngetlex [^\n]*LEVEL_ICON_START_WIDTH"\)\nsubtract\n','pushbyte 0\n',2)
    e=m('ApplyLSCInformation');b2=B_LIP
    e.put('LSCXPBack_mc','height','pushbyte 2',TUBE_H+2*b2).put('LSCXPFill_mc','height','pushbyte 2',TUBE_H).put('LSCXPBack_mc','width','pushshort 510',TUBE_W+2*X_LIP)
    e.re(r'(getproperty Multiname\("PlayerName_mc"[^\n]*\ngetproperty Multiname\("x"[^\n]*\n)pushbyte 10\n',r'\1pushdouble 13.4\n').re(r'(getproperty Multiname\("LSCXPFill_mc"[^\n]*\n)pushshort 510\n',r'\1%s\n'%num(TUBE_W)).re(r'pushshort 290\nadd\n','%s\nadd\n'%num(TUBE_W-220+4))
    e=m('LSCDrawExtras');e.re(r'pushshort 1250\n(getlocal 25\ndivide\n)',r'%s\n\1'%num(COLS[1])).re(r'pushbyte 42\n(convert_d\nsetlocal 30\n)',r'%s\n\1'%num(ry(STAT[1])))
    e.re(r'(getlocal 33\n)pushbyte 95\n(setproperty QName\(PackageNamespace\(""\),"x"\))',r'\1%s\n\2'%num(rx(STAT[0]))).re(r'pushdouble 0.45\n','pushbyte 0\n')
    e.put('LSCSection_mc','x','pushbyte 105',rx(INFO[0])).put('LSCSection_mc','y','getlocal 30','getlocal 30\npushbyte 21\nadd').put('LSCSection_mc','width','pushshort 650',INFO[1],True)
    e.put('LSCPage_mc','x','pushshort 640',rx(INFO[0])).put('LSCPage_mc','y','getlocal 30','getlocal 30\npushbyte 48\nadd').put('LSCPage_mc','width','pushshort 300',INFO[1],True)
    e.put('LSCLocalClock_mc','x','pushshort 955',rx(CLOCK[0])).put('LSCLocalClock_mc','y','getlocal 30',ry(CLOCK[2])).put('LSCLocalClock_mc','width','pushshort 400',CLOCK[1],True).put('LSCLocalClock_mc','height','pushbyte 26',84,True)
    e.re(r'(getlocal 35\n)pushbyte 105\n',r'\1%s\n'%num(rx(COLS[0]))).re(r'(getlocal 35\ngetlocal 30\n)pushbyte 34\n',r'\1pushbyte 22\n')
    s_=lambda a,b:e.re(re.escape('pushstring "%s"'%a)+r'\n',lambda _:'pushstring "%s"\n'%b)
    BR,CR='#CDA768','#FFE6BC'
    s_(r'<font size=\"16\" color=\"#C9D0D2\">',r'<p align=\"right\"><font size=\"14\" color=\"%s\">'%BR);e.re(r'pushstring "</font>"\n',lambda _:'pushstring "</font></p>"\n')
    s_(r'<p align=\"right\"><font size=\"14\" color=\"#8C999E\">',r'<p align=\"right\"><font size=\"13\" color=\"#A98B5C\">')
    s_(r'<p align=\"right\"><font size=\"16\" color=\"#C9D0D2\">LOCAL TIME   ',r'<p align=\"center\"><font size=\"14\" color=\"%s\">LOCAL TIME</font></p><p align=\"center\"><font size=\"19\"> </font></p><p align=\"center\"><font size=\"25\" color=\"#FFCF85\">'%BR)
    e=m('LSCMetricHTML');e.re(r'pushbyte 16\n','pushbyte 14\n').re(r'pushbyte 18\n','pushbyte 16\n').re(r'pushbyte 30\n','pushbyte 28\n');s_(r'\" color=\"#AEB9BE\">',r'\" color=\"%s\">'%BR);s_(r'\" color=\"#E0E5E7\">',r'\" color=\"%s\">'%CR)
    m('LSCReadabilityBackground').re(r'pushbyte 0\n(equals\nconvert_b\n)',r'pushbyte 127\n\1')        # the tray is the ground for the letters now
    m('TRArtBackground').re(r'pushdouble 0.94\n','pushdouble 0.55\n').re(r'pushbyte 60\n','pushbyte 120\n')     # the picture stays visible around it
    P_='getlocal0\ngetproperty '+Q('LSCConfirmationPrompt')+'\n'
    m('LSCPositionConfirmationPrompt').re(r'getlex QName\(PackageNamespace\("Shared"\),"GlobalFunc"\)\n[\s\S]*?callpropvoid [^\n]*"LockToSafeRect"\), 5\n',lambda _:'\n'.join([P_.rstrip('\n'),num(PROMPT[0]-PL[0]-PL[2]),'getlocal0','getproperty '+Q('LSCOptions'),'getproperty '+MN('spinner'),'convert_i','pushbyte 2','ifne shown','pushbyte 0','jump placed','shown:','pushbyte 88','placed:','subtract','setproperty QName(PackageNamespace(""),"x")',P_.rstrip('\n'),num(PROMPT[1]-PL[1]),'setproperty QName(PackageNamespace(""),"y")',''])) 
    items=[]
    for n,e in E.items():items.append((b[('LoadingMenu',n)],e.t))
    PC.replace(path,out,'LoadingMenu',items);return sum(e.n for e in E.values())
B_LIP=3.2;X_LIP=7.4;PL=(-14,-4,204,50)
# ---- the movie
def rects_(v):
    w=WriteBits();w.group(*[int(round(q*20)) for q in v]);return w.done()
def put(k,depth,name=None,x=0.,y=0.,sx=1.,sy=None,cx=None,F_=None):
    """a fresh placement"""
    v=bytes([2|4|(8 if cx else 0)|(32 if name else 0)])+w16(depth)+w16(k)+mat(sx,sx if sy is None else sy,x*20,y*20)+(cxform(*cx) if cx else b'')+(name.encode()+b'\0' if name else b'')
    return tag(*L3.add_filter(26,v,F_)) if F_ else tag(26,v)
def field(b,box=None,size=None,col=None,html=None):
    """a text field with another box, letter size, colour"""
    if box:r,i=rect(b,2);b=b[:2]+rects_(box)+b[i:]
    i,_=L3.txtpos(b)
    if size:
        b=b[:i-2]+w16(size*20)+b[i:];b=re.sub(rb'size="\d+"',b'size="%d"'%size,b)
    if col:b=L3.recolour(b,col)
    if html is not None:j=b.index(b'<p');e=b.index(b'\0',j);b=b[:j]+html+b[e:]
    return b
def run(src,f='loadingmenu.swf',tmp='/work/tmp/_ls'):
    open(tmp+'0.swf','wb').write(src);n=script(tmp+'0.swf',tmp+'1.swf');hd,ts=unpack(open(tmp+'1.swf','rb').read());hd0,ts0=unpack(src)
    assert hd==hd0 and len(ts)==len(ts0) and all(a[:2]==b[:2] for a,b in zip(ts,ts0) if a[0]!=82)
    M=Movie(tmp+'0.swf');used={u16(b) for t,b,_ in ts if len(b)>1}|set(M.db);ids=(i for i in range(9100,60000) if i not in used)
    root=[k for k,(t,b) in M.db.items() if t==39 and b'LeftText_mc\0' in b and b'Gradient_mc\0' in b];assert len(root)==1;root=root[0]
    kid=lambda k:{o[1]:o for a,v,_ in tags(M.db[k][1],4) if a in(26,70) for o in[obj(a,v)] if o[1]}
    R=kid(root);left=R['LeftText_mc'][0];C=kid(left);new={};rep={}
    def pic(host,arr,box):
        r=lossless(next(ids),arr=arr);s=next(ids);new.setdefault(host,[]).extend([r[1],box_shape(s,r[0],*box)]);return s
    # --- pictures
    panel,pb=shadowed([(rd('ls_tray'),*TRAY[:2]),(rd('ls_dish'),*DISH[:2])]);panel=pic(left,panel,(rx(pb[0]),ry(pb[1]),pb[2],pb[3]))
    st,sb=shadowed([(cut('panel',STAT[2],STAT[3],scale=SC),*STAT[:2])],m=26,sig=9);assert st.shape[0]>1
    TB,GL,lx,lip=tube(TUBE_W,TUBE_H);assert abs(lip-B_LIP)<1e-6 and abs(lx-X_LIP)<1e-6;wn,wl=window(CLOCK[1],WIN[1])
    pp,pq=shadowed([(cut('panel',PL[2],PL[3],scale=SC),PL[0],PL[1])],m=22,sig=8);sp,sq=shadowed([(cut('panel',352,66,scale=SC),-176,-30)],m=22,sig=8)
    # --- the left part: everything the script moves keeps its name and its depth order
    back,fill=C['LSCXPBack_mc'][0],C['LSCXPFill_mc'][0];ex=C['LSCExtraBack_mc'][0];ck=C['LSCLocalClock_mc'][0];lab=L3.LIGHT;q=[M.db[left][1][:4]];icon=C['Player_Level_Icon']
    spot={'PlayerName_mc':(rx(NAME_X+13.4),ry(830),lab),'PlayerLevel_mc':(rx(NAME_X+13.4),ry(XP_Y-2),None),'LSCXPText_mc':(rx(NAME_X+TUBE_W-216),ry(XP_Y),None),'LSCXPBack_mc':(rx(NAME_X),ry(TUBE_Y),None),'LSCXPFill_mc':(rx(NAME_X),ry(TUBE_Y),None),'LoadScreenText_tf':(rx(TEXT[0]),ry(CARD[1]+4),None)}
    q.append(put(panel,2))
    for a,v,h in tags(M.db[left][1],4):
        if a not in(26,70):q.append(h+v);continue
        o=obj(a,v)
        if not o[1]:continue                                     # the old divider and the tube that stood in the wrong place
        assert o[0] is not None
        if o[1] in spot:x,y,F_=spot[o[1]];q.append(put(o[0],4*o[2],o[1],x,y,F_=F_))
        elif o[1]=='Player_Level_Icon':q.append(put(o[0],4*o[2],o[1],rx(CX)+ICON[0]*ICON[2],ry(CY)+ICON[1]*ICON[2],ICON[2]))
        elif re.match(r'LSCExtra\d|LSCSection|LSCPage|LSCLocalClock',o[1]):q.append(put(o[0],4*o[2],o[1],o[3][4],o[3][5],F_=lab if not o[1].startswith('LSCLocalClock') else None))
        else:q.append(tag(a,redepth(a,v,lambda d:4*d,lambda d:4*d)))
    rep[left]=b''.join(q)
    # --- clips that carry their own art, so it comes and goes with them
    s=pic(ex,st,(sb[0]-STAT[0],sb[1]-STAT[1],sb[2],sb[3]));rep[ex]=M.db[ex][1][:4]+put(s,1)+tag(1,b'')+tag(0,b'')
    s=pic(ck,wn,(-wl,WIN[0]-CLOCK[2]-wl,CLOCK[1]+2*wl,WIN[1]+2*wl));rep[ck]=under(M,ck,[put(s,1)],F_=L3.LIGHT)
    s=pic(back,TB,(-lx,-lip,TUBE_W+2*lx,TUBE_H+2*lip));rep[back]=M.db[back][1][:4]+put(s,1)+tag(1,b'')+tag(0,b'')
    xt=C['LSCXPText_mc'][0];s=pic(xt,GL,(-(TUBE_W-216),TUBE_Y-XP_Y,TUBE_W,TUBE_H));rep[xt]=under(M,xt,[put(s,1)],F_=L3.LIGHT);lv=C['PlayerLevel_mc'][0];rep[lv]=under(M,lv,[],F_=L3.LIGHT)
    s=pic(fill,liquid(TUBE_H),(0,0,TUBE_W,TUBE_H));rep[fill]=M.db[fill][1][:4]+put(s,1)+tag(1,b'')+tag(0,b'')
    co=R['LSCContinue_mc'][0];s=pic(co,pp,pq);rep[co]=under(M,co,[put(s,1)]);bu=R['BuildingShaders_mc'][0];s=pic(bu,sp,sq);rep[bu]=under(M,bu,[put(s,1)])
    # --- letters
    tf=C['LoadScreenText_tf'][0];rep[tf]=field(M.db[tf][1],(0,TEXT[1],-2,CARD[3]-6),23,(52,31,15))
    # --- the frame of the page: a lighter shade under the picture, a smaller indicator out of the way
    q=[M.db[root][1][:4]]
    for a,v,h in tags(M.db[root][1],4):
        o=obj(a,v) if a in(26,70) else None
        if o and o[1]=='Gradient_mc':q.append(put(o[0],o[2],o[1],o[3][4],o[3][5],cx=((256,256,256,140),(0,)*4)))
        elif o and o[1]=='Spinner_mc':q.append(put(o[0],o[2],o[1],SPIN[0],SPIN[1],SPIN[2]))
        else:q.append(h+v)
    rep[root]=b''.join(q);out=[]
    for t,b,h in ts:
        k=u16(b) if t in(2,22,32,83,39,37) else None
        if k in new:out+=new.pop(k)
        out.append(tag(t,rep[k]) if k in rep else h+b)
    assert not new
    from tint3 import pack
    return pack(src,hd,out),{'script':n,'pictures':7}
ICON=(3.2,0.,1.09)
def under(M,k,first,F_=None):
    """a clip with new things below everything it had; its own text may get the letters' shadow"""
    q=[M.db[k][1][:4]]+first
    for a,v,h in tags(M.db[k][1],4):
        if a in(26,70):
            v=redepth(a,v,lambda d:d+4,lambda d:d+4)
            if F_:a,v=L3.add_filter(a,v,L3.ONE[F_])
        elif a in(28,5):raise ValueError('timeline')
        q.append(tag(a,v))
    return b''.join(q)
from meters3 import redepth
def fader(src):
    """the short fade between places shows the same indicator, in the same corner"""
    hd,ts=unpack(src);out=[];n=0
    for t,b,h in ts:
        if t==39 and b'SpinnerIcon_mc\0' in b:
            q=[b[:4]]
            for a,v,hh in tags(b,4):
                o=obj(a,v) if a in(26,70) else None
                if o and o[1]=='SpinnerIcon_mc':assert o[3][4:]==(1839.75,968.25);q.append(put(o[0],o[2],o[1],SPIN[0],SPIN[1],SPIN[2]));n+=1
                else:q.append(hh+v)
            out.append(tag(39,b''.join(q)))
        else:out.append(h+b)
    assert n==1
    from tint3 import pack
    return pack(src,hd,out)
if __name__=='__main__':
    p=sys.argv[1];r,n=run(open(p,'rb').read());open(sys.argv[2],'wb').write(r);print(n,len(r)//1024,'KB')
