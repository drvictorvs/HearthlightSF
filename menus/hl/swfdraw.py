"""Render a sprite of an SWF/GFX movie at a chosen frame, with cairo."""
import sys;sys.path.insert(0,'/work/core/s1')
from movie import *
import cairocffi as cairo,numpy as np,zlib
class Movie:
    def __init__(s,path):
        s.head,s.ts=unpack(open(path,'rb').read());s.sy,s.rf,s.ms=symbols(s.ts)
        s.db={u16(b):(t,b) for t,b,_ in s.ts if t in(2,22,32,83,39,37,36,20,46,84,11,33)}
        s.im={};s.sc={};s.texts={};s.hidden=set();s.over={}
        s.cls={v.split('.')[-1]:k for k,v in s.sy.items()}
    def image(s,k):
        if k not in s.im:
            if k not in s.db or s.db[k][0] not in(20,36) or s.db[k][1][2]!=5:s.im[k]=None;return None
            t,b=s.db[k]
            w,h=u16(b,3),u16(b,5);a=np.frombuffer(zlib.decompress(b[7:]),np.uint8).reshape(h,w,4).copy()
            if t==20:a[...,0]=255
            s.im[k]=(w,h,a)
        return s.im[k]
    def shape(s,k):
        if k in s.sc:return s.sc[k]
        t,b=s.db[k];_,i=rect(b,2)
        if t==83:_,i=rect(b,i);i+=1
        def styles(i):
            n=b[i];i+=1
            if n==255:n=u16(b,i);i+=2
            F=[]
            for _ in range(n):
                f,i=fill(i);F.append(f)
            n=b[i];i+=1;L=[]
            if n==255:n=u16(b,i);i+=2
            for _ in range(n):
                w=u16(b,i)/20;i+=2
                if t==83:
                    fl=b[i];i+=2
                    if (fl>>4)&3==2:i+=2
                    if fl&8:f,i=fill(i);L.append((w,f));continue
                a=4 if t>=32 else 3
                L.append((w,('c',tuple(b[i:i+a])+((255,) if a==3 else ()))));i+=a
            return F,L,i
        def fill(i):
            y=b[i];i+=1
            if y==0:
                a=4 if t>=32 else 3
                return ('c',tuple(b[i:i+a])+((255,) if a==3 else ())),i+a
            if y in(16,18,19):
                m,i=matrix(b,i);n=b[i]&15;i+=1;st=[]
                for _ in range(n):
                    a=4 if t>=32 else 3
                    st.append((b[i]/255,tuple(b[i+1:i+1+a])+((255,) if a==3 else ())));i+=1+a
                if y==19:i+=2
                return ('g',y,m,st),i
            if 64<=y<=67:
                m,j=matrix(b,i+2);return ('b',u16(b,i),m,y),j
            raise ValueError(y)
        F,L,i=styles(i);r=Bits(b,i);nf=r.get(4);nl=r.get(4)
        x=y=0;f0=f1=l=0;off=0;fo=0;lo=0;paths={};lines={};AF=list(F);AL=list(L)
        while True:
            if r.get(1)==0:
                fl=r.get(5)
                if not fl:break
                if fl&1:
                    n=r.get(5);x=r.get(n,True);y=r.get(n,True)
                if fl&2:v=r.get(nf);f0=v+fo if v else 0
                if fl&4:v=r.get(nf);f1=v+fo if v else 0
                if fl&8:v=r.get(nl);l=v+lo if v else 0
                if fl&16:
                    i=r.pos();fo=len(AF);lo=len(AL);F,L,i=styles(i);AF+=F;AL+=L;r=Bits(b,i);nf=r.get(4);nl=r.get(4)
            else:
                st=r.get(1);n=r.get(4)+2;p=(x,y)
                if st:
                    if r.get(1):dx=r.get(n,True);dy=r.get(n,True)
                    elif r.get(1):dx=0;dy=r.get(n,True)
                    else:dx=r.get(n,True);dy=0
                    x+=dx;y+=dy;e=(p,None,(x,y))
                else:
                    c=(x+r.get(n,True),0);c=(c[0],y+r.get(n,True));x=c[0]+r.get(n,True);y=c[1]+r.get(n,True);e=(p,c,(x,y))
                if f1:paths.setdefault(f1,[]).append(e)
                if f0:paths.setdefault(f0,[]).append((e[2],e[1],e[0]))
                if l:lines.setdefault(l,[]).append(e)
        s.sc[k]=(AF,AL,paths,lines);return s.sc[k]
def chain(edges):
    from collections import defaultdict
    st=defaultdict(list)
    for e in edges:st[e[0]].append(e)
    while st:
        k=next(iter(st));e=st[k].pop();path=[e]
        if not st[k]:del st[k]
        while path[-1][2]!=path[0][0]:
            k=path[-1][2]
            if k not in st:break
            path.append(st[k].pop())
            if not st[k]:del st[k]
        yield path
def cx(c,m):
    return tuple(max(0,min(255,v*a/256+b)) for v,a,b in zip(c,m[0],m[1]))
def mulc(o,i):
    if i is None:return o
    return (tuple(a*b/256 for a,b in zip(o[0],i[0])),tuple(a*b/256+c for a,b,c in zip(o[0],i[1],o[1])))
ID=((256,)*4,(0,)*4)
def path(g,edges):
    for p in chain(edges):
        g.move_to(p[0][0][0]/20,p[0][0][1]/20);q=p[0][0]
        for a,c,b in p:
            if c is None:g.line_to(b[0]/20,b[1]/20)
            else:
                g.curve_to((a[0]+2*c[0])/60,(a[1]+2*c[1])/60,(b[0]+2*c[0])/60,(b[1]+2*c[1])/60,b[0]/20,b[1]/20)
def paint(mv,g,f,c):
    if f[0]=='c':
        r=cx(f[1],c);g.set_source_rgba(*[v/255 for v in r]);return True
    if f[0]=='g':
        _,y,m,st=f;sx,sy,a,b,x,yy=m
        if y==16:p=cairo.LinearGradient(-819.2,0,819.2,0)
        else:p=cairo.RadialGradient(0,0,0,0,0,819.2)
        for o,col in st:p.add_color_stop_rgba(o,*[v/255 for v in cx(col,c)])
        M=cairo.Matrix(sx,a,b,sy,x,yy);M.invert();p.set_matrix(M);g.set_source(p);return True
    _,k,m,y=f;im=mv.image(k)
    if im is None:g.set_source_rgba(1,0,1,.3);return True
    w,h,a=im;q=a.astype(np.float32);al=q[...,:1]/255
    rgb=np.where(al>0,q[...,1:]/np.maximum(al,1e-6),0)
    rgb=np.clip(rgb*np.array(c[0][:3])/256+np.array(c[1][:3]),0,255);al=np.clip(al*c[0][3]/256+c[1][3]/255,0,1)
    o=np.dstack([rgb[...,2]*al[...,0],rgb[...,1]*al[...,0],rgb[...,0]*al[...,0],al[...,0]*255]).round().astype(np.uint8)
    s=cairo.ImageSurface.create_for_data(bytearray(o.tobytes()),cairo.FORMAT_ARGB32,w,h,w*4)
    p=cairo.SurfacePattern(s);p.set_filter(cairo.FILTER_GOOD);sx,sy,ro,r1,x,yy=m
    p.set_extend(cairo.EXTEND_REPEAT if y in(64,66) else cairo.EXTEND_PAD)
    M=cairo.Matrix(sx/20,ro/20,r1/20,sy/20,x,yy);M.invert();p.set_matrix(M);g.set_source(p);return True
def draw(mv,g,k,c=ID,frame=1,frames={},clip=False,names=()):
    if k in mv.hidden or k not in mv.db:return
    t,b=mv.db[k]
    if k in frames:frame=frames[k]
    if t in(2,22,32,83):
        F,L,P,Q=mv.shape(k)
        if clip:
            for i in P:path(g,P[i])
            return
        for i in sorted(P):
            g.new_path();path(g,P[i]);g.set_fill_rule(cairo.FILL_RULE_EVEN_ODD);paint(mv,g,F[i-1],c);g.fill()
        for i in sorted(Q):
            g.new_path();path(g,Q[i]);w,f=L[i-1];paint(mv,g,f,c);g.set_line_width(max(w,.5));g.set_line_cap(1);g.stroke()
        return
    if t==37:
        if not clip and mv.texts.get(k):
            txt,size,font,al=mv.texts[k];(x0,x1,y0,y1),_=rect(b,2)
            i,_=txtpos(b);col=tuple(b[i:i+4]) if i else(255,)*4
            g.set_source_rgba(*[v/255 for v in cx(col,c)]);g.set_font_face(font);g.set_font_size(size);e=g.text_extents(txt)
            x={'l':x0/20+2,'r':x1/20-2-e[4],'c':(x0+x1)/40-e[4]/2}[al];g.move_to(x,y0/20+2+size*.95);g.show_text(txt)
        return
    if t!=39:return
    dl={};fr=1
    for a,v,_ in tags(b,4):
        if a in(26,70,94):
            r,n,d,m,cc,mask,*_=obj(a,v);cd=None
            if v[0]&64:
                q=v;fl=v[0]
                # clip depth is the last field before filters in v3, trailing u16 in v2
                if a==26:
                    j=3+(2 if fl&2 else 0)
                    if fl&4:_,j=matrix(v,j)
                    if fl&8:_,j=xform(v,j)
                    if fl&16:j+=2
                    if fl&32:_,j=name(v,j)
                    cd=u16(v,j)
            if (v[0]&1) and d in dl:
                o=dl[d];dl[d]=[r or o[0],n or o[1],m or o[2],cc or o[3],o[4]]
            elif r is not None or n:dl[d]=[r,n,m or(1,1,0,0,0,0),cc,cd]
        elif a==28:dl.pop(u16(v),None)
        elif a==5:dl.pop(u16(v,2),None)
        elif a==1:
            if fr>=frame:break
            fr+=1
    clips=[]
    for d in sorted(dl):
        r,n,m,cc,cd=dl[d]
        while clips and d>clips[-1]:g.restore();clips.pop()
        if r is None or n in mv.hidden or r in mv.hidden:continue
        ov=mv.over.get(n)
        if ov:m=ov.get('m',m);cc=ov.get('c',cc)
        g.save();sx,sy,ro,r1,x,y=m
        if sx*sy-ro*r1==0:g.restore();continue
        g.transform(cairo.Matrix(sx,ro,r1,sy,x,y))
        fr2=frames.get(n,1)
        if cd and not clip:
            g.new_path();draw(mv,g,r,c,fr2,frames,True);inv=cairo.Matrix(sx,ro,r1,sy,x,y)
            p=g.copy_path();g.restore();g.save()
            g.save();g.transform(inv);g.new_path();g.append_path(p);g.restore();g.clip();clips.append(cd);continue
        draw(mv,g,r,mulc(c,cc),fr2,frames,clip);g.restore()
    while clips:g.restore();clips.pop()
def surface(w,h,bg=(.35,.38,.4)):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,int(w),int(h));g=cairo.Context(s);g.set_source_rgb(*bg);g.paint();return s,g
