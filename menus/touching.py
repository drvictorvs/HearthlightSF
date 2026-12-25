"""Finds letters that touch a border: every clip is drawn without its text, the place where the letters land is computed from the font,
and the picture around that place is searched for straight lines and rims. python3 touching.py dir... [--out file.json]
gap = free units between the letters and the nearest line on that side; negative: the line runs through the letters."""
import sys,os,re,json,collections,html;sys.path[:0]=['/work/core/hl','/work/core','/work/core/s1','/work/core/font']
import numpy as np,cairocffi as cairo
from movie import *
import swfdraw as SD
from f3 import parse
FONT={'$MAIN_Font':'NB Architekt Light','$MAIN_Font_Bold':'NB Architekt','$MAIN_Font_Light':'NB Architekt Light','$NB_Grotesk_Semibold':'NB Grotesk R Semibold','$NB_Grotesk_Bold':'NB Grotesk R Bold','$ControllerButtons':'Genesis Controller  Buttons'}
K=2                                       # pixels a unit
class Font:
    def __init__(s,F):
        s.asc,s.desc=F['asc']/20480,F['desc']/20480;s.g={c:(F['adv'][i]/20480,[v/20480 for v in F['bounds'][i]]) for i,c in enumerate(F['codes'])}
    def width(s,t,z,ls=0):return sum((s.g.get(ord(c),(.5,0))[0])*z+ls for c in t)
def fonts(path):
    r={}
    for t,b,_ in unpack(open(path,'rb').read())[1]:
        if t==75:F=parse(b);r[F['name'][:-1].decode()]=Font(F)
    return r
WORDS={}
def words(path):
    for l in open(path,'rb').read().decode('utf-16').splitlines():
        if '\t' in l:k,v=l.split('\t',1);WORDS[k.lower()]=v
_im={}
def paint(mv,g,f,c,old=SD.paint):
    """the drawing module's own, with the pictures kept"""
    if f[0]!='b':return old(mv,g,f,c)
    _,k,m,y=f;key=(id(mv),k,tuple(map(tuple,c)))
    if key not in _im:
        if len(_im)>60:_im.clear()
        n=[];keep=cairo.SurfacePattern
        old(mv,g,f,c);_im[key]=g.get_source()
    p=_im[key]
    if isinstance(p,cairo.SurfacePattern):
        sx,sy,ro,r1,x,yy=m;M=cairo.Matrix(sx/20,ro/20,r1/20,sy/20,x,yy);M.invert();p.set_matrix(M);p.set_extend(cairo.EXTEND_REPEAT if y in(64,66) else cairo.EXTEND_PAD)
    g.set_source(p);return True
SD.paint=paint
def states(b):
    """[(name, last frame of the state)]"""
    fr=1;L=[]
    for a,v,_ in tags(b,4):
        if a==43:L.append([fr,v[:v.index(b'\0')].decode('latin1')])
        elif a==1:fr+=1
    n=max(1,fr-1)
    if not L:return [('',n)]
    return [(l,(L[i+1][0]-1 if i+1<len(L) else n)) for i,(f,l) in enumerate(L)]
def shown(b,frame):
    dl={};fr=1
    for a,v,_ in tags(b,4):
        if a in(26,70):
            o=obj(a,v);r,n,d,m,cc=o[:5];mask=bool(v[0]&64)
            if v[0]&1 and d in dl:q=dl[d];dl[d]=[r or q[0],n or q[1],m or q[2],cc or q[3],mask or q[4]]
            elif r is not None:dl[d]=[r,n,m or(1,1,0,0,0,0),cc,mask]
        elif a==28:dl.pop(u16(v),None)
        elif a==5:dl.pop(u16(v,2),None)
        elif a==1:
            if fr>=frame:break
            fr+=1
    return dl
def textfield(b):
    n=b[2]>>3;s=''.join(format(q,'08b') for q in b[2:20]);g=[int(s[5+k*n:5+k*n+n],2) for k in range(4)];g=[(q-(1<<n) if q>>(n-1) else q)/20 for q in g];i=2+(5+4*n+7)//8
    f1,f2=b[i],b[i+1];i+=2;font='';size=12;al=0;lead=0
    if f1&1:i+=2
    if f2&128:e=b.index(b'\0',i);font=b[i:e].decode('latin1');i=e+1
    if f1&1 or f2&128:size=u16(b,i)/20;i+=2
    if f1&4:i+=4
    if f1&2:i+=2
    if f2&32:al=b[i];lead=u16(b,i+7);lead=(lead-65536 if lead>32767 else lead)/20;i+=9
    e=b.index(b'\0',i);t=b[e+1:-1].decode('utf-8','replace') if f1&128 else ''
    ls=float((re.search(r'letterSpacing="([-\d.]+)"',t) or [0,0])[1]);m=re.search(r'<font[^>]*size="(\d+)"',t);size=float(m[1]) if m else size
    p=re.search(r'align="(\w+)"',t);al={'left':0,'right':1,'center':2,'justify':0}.get(p[1],al) if p else al
    t=html.unescape(re.sub(r'<[^>]+>','',re.sub(r'</p>\s*<p[^>]*>|<br\s*/?>','\n',t))).replace('\r','\n').strip('\n')
    t=re.sub(r'\$[^\n]+',lambda q:WORDS.get(q[0].strip().lower(),q[0].strip('$')),t);return dict(box=g,font=font,size=size,al=al,lead=lead,ls=ls,text=t,wrap=bool(f1&64),multi=bool(f1&32))
def ink(T,F):
    """letters' box in the field's own units, and the box they could fill"""
    f=F.get(FONT.get(T['font'],T['font'])) or F['NB Architekt'];x0,x1,y0,y1=T['box'];z=T['size'];W=x1-x0-4;L=[]
    for p in (T['text'] or 'Mission').split('\n'):
        if not T['wrap']:L.append(p);continue
        cur=''
        for w in p.split(' '):
            t=(cur+' '+w).strip()
            if cur and f.width(t,z,T['ls'])>W:L.append(cur);cur=w
            else:cur=t
        L.append(cur)
    if not T['multi']:L=L[:1]
    pitch=(f.asc+f.desc)*z+max(0,min(T['lead'],20));n=max(1,min(len(L),int((y1-y0-4+pitch*.35)//pitch) or 1));L=L[:n];w=min(W,max(f.width(l,z,T['ls']) for l in L));tall=any(re.search(r'[A-Zbdfhklt0-9]',l) for l in L[:1]);low=re.search(r'[gjpqy,]',L[-1])
    a=x0+2+(0 if T['al']==0 else W-w if T['al']==1 else (W-w)/2);b=y0+2+f.asc*z;return (a,a+w,b-(.67 if tall else .5)*z,b+pitch*(n-1)+(.15*z if low else 0)),(x0+2,x1-2)
def ap(m,p):return (m[0]*p[0]+m[3]*p[1]+m[4],m[2]*p[0]+m[1]*p[1]+m[5])
def mul(a,b):
    """a after b; (sx, sy, r0, r1, x, y)"""
    return (a[0]*b[0]+a[3]*b[2],a[2]*b[3]+a[1]*b[1],a[2]*b[0]+a[1]*b[2],a[0]*b[3]+a[3]*b[1],*ap(a,(b[4],b[5])))
def texts(M,k,frame,m=(1,1,0,0,0,0),al=1.,d=0,path=()):
    if d>7:return
    for dep,(r,n,mm,cc,mask) in sorted(shown(M.db[k][1],frame).items()):
        if r not in M.db or mask:continue
        t=M.db[r][0];q=mul(m,mm);a=al*(cc[0][3]/256 if cc else 1)+(cc[1][3]/255 if cc else 0)
        if t==37:yield r,q,a,path+((n or '#%d'%r),)
        elif t==39 and a>.02:yield from texts(M,r,states(M.db[r][1])[0][1],q,a,d+1,path+((n or '#%d'%r),))
def pieces(M,own,k,frame,m=(1,1,0,0,0,0),al=1.,d=0):
    """the theme's own pictures in a clip: (opacity, shape, x0, x1, y0, y1), back to front"""
    if d>8:return
    for dep,(r,n,mm,cc,mask) in sorted(shown(M.db[k][1],frame).items()):
        if r not in M.db or mask:continue
        t=M.db[r][0];q=mul(m,mm);a=al*(cc[0][3]/256 if cc else 1)+(cc[1][3]/255 if cc else 0)
        if r in own:
            b=own[r];C=[ap(q,c) for c in((b[0],b[2]),(b[1],b[2]),(b[0],b[3]),(b[1],b[3]))]
            if a>.05:yield a,r,min(c[0] for c in C),max(c[0] for c in C),min(c[1] for c in C),max(c[1] for c in C)
        elif t==39:yield from pieces(M,own,r,states(M.db[r][1])[0][1],q,a,d+1)
def lines(L,axis):
    """rows (axis 0) or columns (axis 1) where a line or rim runs along the whole piece"""
    if L.shape[axis]<3 or L.shape[1-axis]<2:return np.zeros(0,int),np.zeros(0)
    g=np.diff(L,axis=axis);m=np.median(g,axis=1-axis);same=np.maximum((g>4).mean(1-axis),(g<-4).mean(1-axis));i=np.nonzero((np.abs(m)>9)&(same>.72))[0];return i+1,np.abs(m[i])
def scan(path,F,far=9.):
    import pics;from safe import foreign
    raw=open(path,'rb').read();mine=foreign(raw);own={k:v[2] for k,v in pics.picshapes(pics.Movie(path)).items() if any(mine(i) for i in v[0])}
    M=SD.Movie(path);f=os.path.basename(path);inv={v:k for k,v in M.cls.items()};R={}
    root=b'\0\0\1\0'+b''.join(h+v for t,v,h in M.ts if t in(1,4,5,26,28,43,70));M.db[0]=(39,root);hid={k for k,(t,b) in M.db.items() if t==37};M.hidden=set()
    has={}
    def inside(k,d=0):
        """a clip with text somewhere in it"""
        if k in has:return has[k]
        has[k]=False;has[k]=any(o[0] in M.db and(M.db[o[0]][0]==37 or M.db[o[0]][0]==39 and d<7 and inside(o[0],d+1)) for a,v,_ in tags(M.db[k][1],4) if a in(26,70) for o in[obj(a,v)] if o[0] is not None);return has[k]
    for k,(t,b) in list(M.db.items()):
        if t!=39 or not inside(k):continue
        for lab,fr in states(b)[:24]:
            frames={}
            def fix(q,d=0):
                for _,(r,n,mm,cc,mask) in shown(M.db[q][1],fr if d==0 else states(M.db[q][1])[0][1]).items():
                    if r in M.db and M.db[r][0]==39 and r not in frames:frames[r]=states(M.db[r][1])[0][1];d<7 and fix(r,d+1)
            fix(k)
            near=None
            for r,m,a,p in texts(M,k,fr):
                if a<.15:continue
                T=textfield(M.db[r][1]);(x0,x1,y0,y1),(f0,f1)=ink(T,F);C=[ap(m,c) for c in((x0,y0),(x1,y0),(x0,y1),(x1,y1))];X0,X1=min(c[0] for c in C),max(c[0] for c in C);Y0,Y1=min(c[1] for c in C),max(c[1] for c in C)
                if X1-X0<3 or Y1-Y0<3 or X1-X0>2600 or Y1-Y0>1400:continue
                ox,oy=X0-far,Y0-far;W,H=int((X1-X0+2*far)*K),int((Y1-Y0+2*far)*K);s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);g=cairo.Context(s);g.set_source_rgb(.09,.10,.11);g.paint();g.scale(K,K);g.translate(-ox,-oy)
                try:SD.draw(M,g,k,frame=fr,frames=frames)
                except Exception as e:R.setdefault(('error',repr(e)[:60]),dict(gap=0));continue
                px=np.ndarray((H,W,4),np.uint8,s.get_data()).astype(np.float32);L=px[...,2]*.3+px[...,1]*.6+px[...,0]*.1;q=int(far*K);cy=L[:,q:W-q];cx=L[q:H-q]
                for side,(E,P),size in(('up',lines(cy,0),H),('left',lines(cx,1),W)):
                    if not len(E):continue
                    lo,hi=q,size-q;mid=(lo+hi)/2;A=E[E<=mid];B=E[E>mid]
                    for nm,gap in((side,(lo-A.max())/K if len(A) else None),({'up':'down','left':'right'}[side],(B.min()-hi)/K if len(B) else None)):
                        if gap is None or gap>=far-1:continue
                        key=(r,p[-1] if len(p)<2 else '/'.join(p[-2:]),nm);z=dict(gap=round(gap,1),at=inv.get(k,k),k=k,frame=fr,label=lab,text=T['text'][:28],size=T['size'],al=T['al'],w=round(X1-X0),h=round(Y1-Y0,1),x=round(X0,1),y=round(Y0,1),path='/'.join(p))
                        if near is None:near=list(pieces(M,own,k,fr))
                        E_=dict(up=Y0-gap,down=Y1+gap,left=X0-gap,right=X1+gap)[nm];mx,my=(X0+X1)/2,(Y0+Y1)/2
                        for al_,q_,a0,a1,b0,b1 in sorted(reversed(near),key=lambda z:z[0]<.3):
                            if nm in('up','down') and a0<=mx<=a1 or nm in('left','right') and b0<=my<=b1:
                                D=dict(up=E_-b0,down=b1-E_,left=E_-a0,right=a1-E_)[nm]
                                if -.6<=D<=17:z.update(piece=q_,rim=round(D,1),pw=round(a1-a0,1),ph=round(b1-b0,1));break
                        if key not in R or z['gap']<R[key]['gap']:R[key]=z
    return f,R
if __name__=='__main__':
    a=sys.argv[1:];out=a[a.index('--out')+1] if '--out' in a else None;a=a[:a.index('--out')] if out else a;P='/work/core/pkg/Interface/';words(P+'translate_en.txt');F=fonts(P+'fonts_en.gfx');res={}
    for d in a:
        for f in(sorted(os.listdir(d)) if os.path.isdir(d) else [os.path.basename(d)]):
            p=os.path.join(d,f) if os.path.isdir(d) else d
            if not f.endswith(('.swf','.gfx')) or f.startswith('fonts'):continue
            _im.clear();n,R=scan(p,F);res[p]=[dict(v,id=k[0],who=k[1],side=k[2] if len(k)>2 else '') for k,v in R.items()];near=[v for v in res[p] if v['gap']<2.5];print(n,len(R),'near',len(near),flush=True)
    if out:json.dump(res,open(out,'w'),indent=0)
