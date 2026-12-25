"""contrast.py OLD NEW [files] : letters that stand out less against their ground than before, in every state of every named clip.
OLD and NEW are folders with the same movies. Without names it takes every file that differs, normal text size only.
Prints: file clip state, contrast before -> after, the letters' colour, their ground before -> after, the text."""
import sys,os,re
import touching as T,cairocffi as cairo,numpy as np
from movie import *
import swfdraw as SD
P='/work/core/pkg/Interface/'
def texts(M,k,frame,m=(1,1,0,0,0,0),c=SD.ID,d=0,frames={}):
    if d>7:return
    for dep,(r,n,mm,cc,mask) in sorted(T.shown(M.db[k][1],frame).items()):
        if r not in M.db or mask:continue
        t=M.db[r][0];q=T.mul(m,mm);e=SD.mulc(c,cc)
        if t==37:yield r,q,e
        elif t==39:yield from texts(M,r,frames.get(r,T.states(M.db[r][1])[0][1]),q,e,d+1,frames)
_M={}
def movie(p):
    if p not in _M:
        if len(_M)>3:_M.clear()
        M=SD.Movie(p);M.db[0]=(39,b'\0\0\1\0'+b''.join(h+v for t,v,h in M.ts if t in(1,4,5,26,28,43,70)));_M[p]=M
    return _M[p]
def extent(M,k,fr,frames,m=(1,1,0,0,0,0),d=0,al=1.):
    B=[]
    for dep,(r,n,mm,cc,mask) in T.shown(M.db[k][1],fr).items():
        if r not in M.db or d>7:continue
        a=al*(cc[0][3]/256 if cc else 1)+(cc[1][3]/255 if cc else 0)
        if a<.03:continue
        q=T.mul(m,mm);t=M.db[r][0]
        if t in(2,22,32,83):
            _,_ =0,0;b=[v/20 for v in shape(*M.db[r])[0]];B+=[T.ap(q,c) for c in((b[0],b[2]),(b[1],b[3]),(b[0],b[3]),(b[1],b[2]))]
        elif t==39:B+=extent(M,r,frames.get(r,T.states(M.db[r][1])[0][1]),frames,q,d+1,a)
    return B
lin=lambda c:np.where(c<=.03928,c/12.92,((c+.055)/1.055)**2.4);lum=lambda c:float(lin(np.asarray(c[:3],np.float64)/255)@[.2126,.7152,.0722]);con=lambda a,b:(max(a,b)+.05)/(min(a,b)+.05)
def ground(M,k,fr,box):
    x0,y0,x1,y1=box;z=1;W,H=max(8,int(x1-x0)),max(8,int(y1-y0));s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);g=cairo.Context(s);g.set_source_rgb(.10,.12,.14);g.paint();g.translate(-x0,-y0);T._im.clear();SD.draw(M,g,k,frame=fr,frames={});return np.ndarray((H,W,4),np.uint8,s.get_data())[...,[2,1,0]].astype(np.float32)
def look(M,k,fr):
    X=extent(M,k,fr,{})
    if not X:return {}
    x0,x1,y0,y1=min(c[0] for c in X)-4,max(c[0] for c in X)+4,min(c[1] for c in X)-4,max(c[1] for c in X)+4;x0,x1,y0,y1=max(x0,-400),min(x1,1960),max(y0,-400),min(y1,1100)
    if x1-x0<10 or y1-y0<8:return {}
    im=ground(M,k,fr,(x0,y0,x1,y1));o={}
    for r,m,c in texts(M,k,fr):
        b=M.db[r][1];tf=T.textfield(b);i,raw=txtpos(b);h=re.search(r'<font[^>]*color="#([0-9a-fA-F]{6})"',raw or '');col=tuple(int(h[1][j:j+2],16) for j in(0,2,4))+(255,) if h else tuple(b[i:i+4]) if i else(0,0,0,255);col=SD.cx(col,c)
        if col[3]<60 or not(tf['text'] or '').strip():continue
        (a0,a1,b0,b1),_=T.ink(tf,FONTS);p=T.ap(m,(a0,b0));q=T.ap(m,(a1,b1));X0,X1,Y0,Y1=[int(v) for v in(p[0]-x0,q[0]-x0,p[1]-y0,q[1]-y0)]
        g=im[max(0,Y0):max(0,Y1),max(0,X0):max(0,X1)]
        if g.size<60:continue
        a=col[3]/255;bg=g.reshape(-1,3).mean(0);fg=np.array(col[:3])*a+bg*(1-a);o[r,round(m[4]),round(m[5])]=(con(lum(fg),lum(bg)),HEX(fg),HEX(bg),(tf['text'] or '')[:18])
    return o
HEX=lambda c:'%02x%02x%02x'%tuple(int(max(0,min(255,v))) for v in c[:3])
if __name__=='__main__':
    T.words(P+'translate_en.txt');FONTS=T.fonts(P+'fonts_en.gfx')
    A,B=sys.argv[1:3];F=sys.argv[3:] or [f for f in sorted(os.listdir(B)) if f.endswith(('.swf','.gfx')) and not f.startswith('fonts') and '_lrg' not in f and open(A+'/'+f,'rb').read()!=open(B+'/'+f,'rb').read()]
    for f in F:
        Ma,Mb=movie(A+'/'+f),movie(B+'/'+f);seen=set()
        for c,k in sorted(Ma.cls.items()):
            if k not in Ma.db or Ma.db[k][0]!=39 or k not in Mb.db:continue
            S=T.states(Ma.db[k][1])[:30]
            for l,fr in S:
                try:a,b=look(Ma,k,fr),look(Mb,k,fr)
                except Exception as e:continue
                for t in b:
                    if t in a and b[t][0]<3.0 and b[t][0]<a[t][0]*.8:
                        z=(c,t[0],b[t][2],b[t][1])
                        if z in seen:continue
                        seen.add(z);print(f,c.split('.')[-1],l,'%.1f -> %.1f'%(a[t][0],b[t][0]),'letters',b[t][1],'on',a[t][2],'->',b[t][2],repr(b[t][3]),flush=True)
