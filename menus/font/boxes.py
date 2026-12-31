"""Icons behind item names, all in boxes of one width: the ink in the middle of the box, no taller than a capital, so that the gaps between them look alike.
boxed(b,adv,box,small) takes an outline as it stands in the font and gives (outline, advance, bounds). An arrow or a plus that belongs to the icon before it
stands close to its upper right corner, with the same air behind it as every other icon."""
import sys;sys.path[:0]=['/work/core/font','/work/core/s1','/work/core']
from f3 import *
CAP=13640;WIDE,HIGH=14600.,14600.;AIR=900.;BOX=int(WIDE+2*AIR);MIDDLE=-CAP/2
CORNER={0xF2C3,0xF2C4,0xF2C5};SMALL=5600.
def outline(b):
    """an outline as contours: [(start, [(point,) or (control, point)])]"""
    r=Bits(b,0);nf=r.get(4);nl=r.get(4);x=y=0;o=[]
    while True:
        if r.get(1)==0:
            fl=r.get(5)
            if not fl:break
            if fl&1:n=r.get(5);x=r.get(n,True);y=r.get(n,True);o.append(((x,y),[]))
            if fl&2:r.get(nf)
            if fl&4:r.get(nf)
            if fl&8:r.get(nl)
        else:
            st=r.get(1);n=r.get(4)+2
            if st:
                if r.get(1):dx=r.get(n,True);dy=r.get(n,True)
                elif r.get(1):dx=0;dy=r.get(n,True)
                else:dx=r.get(n,True);dy=0
                x+=dx;y+=dy;o[-1][1].append(((x,y),))
            else:
                c=(x+r.get(n,True),y+r.get(n,True));x=c[0]+r.get(n,True);y=c[1]+r.get(n,True);o[-1][1].append((c,(x,y)))
    return [c for c in o if c[1]]
def ink(C):
    """bounds of the ink itself: curves are followed, not their control points"""
    X=[];Y=[]
    for s,S in C:
        p=s;X.append(p[0]);Y.append(p[1])
        for g in S:
            e=g[-1]
            if len(g)==2:
                for t in(.25,.5,.75):X.append((1-t)**2*p[0]+2*t*(1-t)*g[0][0]+t*t*e[0]);Y.append((1-t)**2*p[1]+2*t*(1-t)*g[0][1]+t*t*e[1])
            X.append(e[0]);Y.append(e[1]);p=e
    return min(X),max(X),min(Y),max(Y)
def boxed(C,code,glyph):
    """C: contours (y down). glyph: make.glyph"""
    x0,x1,y0,y1=ink(C);w,h=x1-x0,y1-y0
    if code in CORNER:k=SMALL/max(w,h);cx,cy=w*k/2-AIR*.55,-CAP-300+h*k/2;adv=int(w*k+AIR*.45)
    else:k=min(1.,WIDE/w,HIGH/h);cx,cy=BOX/2,MIDDLE;adv=BOX
    f=lambda p:(cx+(p[0]-(x0+x1)/2)*k,-(cy+(p[1]-(y0+y1)/2)*k))
    b,q=glyph([(f(s),[tuple(f(p) for p in g) for g in S]) for s,S in C],1);return b,adv,q
def shorter(C,t0,t1):
    """a straight handle that runs down to the left, with the stretch between t0 and t1 of its length taken out"""
    import math
    x0,x1,y0,y1=ink(C);a=(x0,y1);d=(x1-x0,y0-y1);L=math.hypot(*d);d=(d[0]/L,d[1]/L);cut=(t1-t0)*L;T=lambda p:((p[0]-a[0])*d[0]+(p[1]-a[1])*d[1])/L
    def m(p):
        t=T(p)
        if t>=t1:return p
        q=cut if t<=t0 else (t1-t)*L;return p[0]+d[0]*q,p[1]+d[1]*q
    return [(m(s),[tuple(m(p) for p in g) for g in S]) for s,S in C]
