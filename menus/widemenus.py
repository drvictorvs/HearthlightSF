"""Wide screens for the other menus: python3 widemenus.py DIR menu.swf ...      (in place; needs the Flex SDK like wide.py)
Their contents stay in the middle, only the page around them grows. wide.py does the inventory, containers and trade, whose parts move to the edges.
- the page picture (frame, shade, painted panels) gets a clip around it, wide/HearthlightFrame.as, that shows a picture drawn for wide screens there. widepage.py makes those.
- the quarter of shade that is mirrored four times gets HearthlightShade, tints and textures over the whole page get HearthlightSheet
- flat colours with a window for the 3D picture, and the data menu's curtain, simply go on beyond the stage: nobody sees that on 16:9
Names and order of all clips stay as they are. A menu that was done already is left alone."""
import sys,os,subprocess,shutil,zlib;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1']
from movie import *
from meters3 import WriteBits,signed
from rack import put
HERE=os.path.dirname(os.path.abspath(__file__))+'/wide/';W='/work/tmp/wide/'
FLEX=os.environ.get('FLEX','/work/flex/lib/flex_sdk');PG=os.environ.get('PLAYERGLOBAL','/work/flex/playerglobal.swc')
BENCH='armorcraftingmenu weaponscraftingmenu foodcraftingmenu drugscraftingmenu industrialcraftingmenu'.split()
ART=dict({m:'bench' for m in BENCH},datamenu='data',statusmenu='status',missionmenu='mission',shipcrewmenu='crew',skillsmenu='skills',researchmenu='research',pausebackgroundassets='pause')
MENUS=list(ART)+['workshopbuildermenu']
OWN={'statusmenu_lrg':'status_lrg','missionmenu_lrg':'mission_lrg'}      # large text has other panels there
CLASSES='HearthlightFrame HearthlightStretchedFrame HearthlightShade HearthlightSheet'.split()
FAR=(-1000*20,2920*20)                                                  # how far a flat colour goes on: enough for 32:9
def compiled():
    shutil.rmtree(W+'m',ignore_errors=True);os.makedirs(W+'m');o=W+'m/all.swf'
    r=subprocess.run(['java','-Xmx1g','-jar',FLEX+'/lib/mxmlc.jar','+flexlib='+FLEX+'/frameworks','-load-config=','-external-library-path='+PG,'-library-path=','-source-path='+HERE,'-includes']+CLASSES+['-externs=scaleform.gfx.Extensions','-static-link-runtime-shared-libraries=true','-debug=false','-optimize=true','-target-player=11.1.0','-swf-version=14','-output',o,HERE+CLASSES[0]+'.as'],capture_output=True,text=True)
    if not os.path.exists(o):raise SystemExit(r.stdout+r.stderr)
    L=[b for t,b,_ in unpack(open(o,'rb').read())[1] if t==82];assert len(L)==1 and all(c.encode() in L[0] for c in CLASSES);return L[0]
def symbols_of(b):
    R={};i=2
    for _ in range(u16(b)):k=u16(b,i);n,i=name(b,i+2);R[k]=n
    return R
def box(t,b):return tuple(v/20 for v in rect(b,2)[0])
def beyond(t,b):
    """a flat shape as wide as the stage: its outer sides move out, everything within stays"""
    r,F,i=shape(t,b);assert all(f[0]==0 for f in F) and t in(2,22,32) and b[i]==0,(t,F);i+=1
    B=Bits(b,i);nf,nl=B.get(4),B.get(4);assert nl==0;x=y=0;far=lambda v:FAR[0] if v<=2 else FAR[1] if v>=1920*20-2 else v;w=WriteBits();w.num(4,nf);w.num(4,0);px=py=0
    def move(nx,ny):
        n=max(signed(nx),signed(ny),1);w.num(5,n);w.num(n,nx);w.num(n,ny)
    while True:
        if B.get(1):
            assert B.get(1),'curve';n=B.get(4)+2
            if B.get(1):dx,dy=B.get(n,True),B.get(n,True)
            elif B.get(1):dx,dy=0,B.get(n,True)
            else:dx,dy=B.get(n,True),0
            x+=dx;y+=dy;nx=far(x);ex,ey=nx-px,y-py;px,py=nx,y
            for ex,ey in(((ex//2,ey//2),(ex-ex//2,ey-ey//2)) if max(abs(ex),abs(ey))>=65536 else ((ex,ey),)):      # the longest edge the format has
                m=max(signed(ex),signed(ey),2);assert m<=17,(ex,ey);w.bits+='11'+format(m-2,'04b')+'1';w.num(m,ex);w.num(m,ey)
        else:
            f=B.get(5)
            if not f:break
            assert not f&16,'new styles';w.bits+='0'+format(f,'05b')
            if f&1:n=B.get(5);x,y=B.get(n,True),B.get(n,True);px,py=far(x),y;move(px,py)
            for q,n in((2,nf),(4,nf),(8,nl)):
                if f&q:w.num(n,B.get(n))
    w.bits+='000000';g=WriteBits();g.group(FAR[0],FAR[1],r[2],r[3]);return b[:2]+g.done()+b[rect(b,2)[1]:i]+w.done()
def go(path,abc):
    s=open(path,'rb').read();hd,ts=unpack(s);stem=os.path.basename(path).rsplit('.',1)[0];m=stem.replace('_lrg','');assert m in MENUS,m;pause=m=='pausebackgroundassets'
    if any(t==82 and b'HearthlightFrame' in b for t,b,_ in ts):return 'has it already'
    D={};S={}
    for t,b,_ in ts:
        if t in(2,22,32,83,39,36):D[u16(b)]=(t,b)
        if t==76:S.update(symbols_of(b))
    kind=lambda k:D.get(k,(0,))[0]                                       # 0: borrowed from another movie
    pics={k:(u16(b,3),u16(b,5)) for k,(t,b) in D.items() if t==36};SH=(2,22,32,83)
    fill=lambda k:{u16(D[k][1],j+1) for a,j,_i,_c in shape(*D[k])[1] if 64<=a<=67}
    stage=lambda k:max(abs(p-q) for p,q in zip(box(*D[k]),(0,1920,0,1080)))<2.1
    kids={k:[obj(a,v) for a,v,_ in tags(b[4:],0) if a in(26,70)] for k,(t,b) in D.items() if t==39}
    page={k for k in D if D[k][0] in SH and D[k][0]!=83 and stage(k) and any(pics.get(p) in((3840,2160),(2560,1440)) for p in fill(k))}
    free=(i for i in range(33000,65000) if i not in D);new={};cls={};wide={};n=dict(frame=0,shade=0,sheet=0,flat=0)
    if m in ART:
        assert len(page)==1,page;k=page.pop();w=next(free);label=OWN.get(stem,ART[m]);new[k]=(w,tag(39,w16(w)+w16(1)+tag(43,label.encode()+b'\0')+put(k,1)+tag(1,b'')+tag(0,b'')));cls[w]=CLASSES[1] if pause else CLASSES[0]
    if not pause:
        for q,O in kids.items():                                         # four mirrored quarters
            for c in {o[0] for o in O if o[0]}:
                P=[o[3] for o in O if o[0]==c]
                if len(P)==4 and kind(c)==39 and all(p and abs(p[0])==abs(p[1]) for p in P) and len({(p[0]>0,p[1]>0) for p in P})==4 and len({p[4:] for p in P})==1 and c not in S:cls[c]='HearthlightShade'
        for q,O in kids.items():                                         # one picture or shading over the whole page and nothing else
            O=[o for o in O if o[0]]
            if len(O)!=1 or q in S or q in cls or kind(O[0][0]) not in SH:continue
            c,M=O[0][0],O[0][3] or(1,1,0,0,0,0);x=box(*D[c]);F=shape(*D[c])[1]
            if c in new or not F or not(fill(c)-{65535} or F[0][0] in(16,18,19)):continue
            full=abs(x[0]*M[0]+M[4])<2.1 and abs(x[1]*M[0]+M[4]-1920)<25 and abs(x[3]*M[1]+M[5]-1080)<8
            if full or (m=='weaponscraftingmenu' and x==(0,360,0,924) and any(o[0]==q and o[3] and abs(o[3][0]*360-1920)<3 for O2 in kids.values() for o in O2)):cls[q]='HearthlightSheet'
        flat=set()
        for q,O in kids.items():
            cut=S.get(q,'').endswith('MenuBackgroundCut_3')
            if cut:flat|={i[0] for o in O if o[0] and kind(o[0])==39 for i in kids[o[0]] if i[0]}
            if any(o[1]=='Reveal_mc' for o in O):flat|={i[0] for o in O if o[1]=='Reveal_mc' for i in kids[o[0]] if i[0]}
        for c in flat:
            if kind(c) in SH and stage(c) and all(f[0]==0 for f in shape(*D[c])[1]):wide[c]=beyond(*D[c])
    out=[];last=max(i for i,x in enumerate(ts) if x[0]==82);sym=0;swap=0
    for i,(t,b,h) in enumerate(ts):
        k=u16(b) if t in SH+(39,) else None
        if k in wide:b=wide[k];h=tag(t,b)[:-len(b)]
        if t==39:
            q=[]
            for a,v,g in tags(b[4:],0):
                if a in(26,70):
                    o=obj(a,v)
                    if o[0] in new:
                        j=3 if a==26 else 4;assert u16(v,j)==o[0] and not(a==70 and v[1]&24);v=v[:j]+w16(new[o[0]][0])+v[j+2:];g=tag(a,v)[:-len(v)];swap+=1
                q.append(g+v)
            b=b[:4]+b''.join(q);h=tag(39,b)[:-len(b)]
        if t==76:
            old=symbols_of(b);assert not set(old)&set(cls),set(old)&set(cls);sym+=1
            b=w16(u16(b)+len(cls))+b[2:]+b''.join(w16(k)+c.encode()+b'\0' for k,c in cls.items());h=tag(76,b)[:-len(b)]
        out.append(h+b)
        if k in new and t!=39:out.append(new[k][1])
        if i==last:out.append(tag(82,abc))        # after the menu's own script: tools that look for that one take the first
    assert sym==1 and(swap or m not in ART),(sym,swap)
    C=list(cls.values());d=(hd[8:] if hd[:3] in(b'FWS',b'CWS') else hd)+b''.join(out);open(path,'wb').write(b'CWS'+s[3:4]+w32(len(d)+8)+zlib.compress(d,9))
    return '%d frame, %d shade, %d sheets %s, %d flat %s'%(swap,C.count('HearthlightShade'),C.count('HearthlightSheet'),[k for k in cls if cls[k]=='HearthlightSheet'],len(wide),sorted(wide))
if __name__=='__main__':
    abc=compiled()
    for f in sys.argv[2:]:print(f,go(os.path.join(sys.argv[1],f),abc))
