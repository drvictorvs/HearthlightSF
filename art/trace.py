"""Figures that can't be built from plain outlines (hands, faces, animals): the contours come from the game's own skill symbol, one map for each colour in it.
The game's file is read from /work/input and is not in the repository; only finished castings are."""
import sys,functools
sys.path[:0]=['/work/core/hl','/work/core/s1','/work/core']
import numpy as np,cv2
HOME='/work/input/mods/Vanilla Interface/interface/';Z=14                     # pixels a unit of the symbol
@functools.cache
def movie(f):
    from swfdraw import Movie;return Movie(HOME+f)
@functools.cache
def labels(name,rank):
    """the symbol of a rank, or an emblem of the factions (a name without _), as a map of numbers, and its colours, the largest first; 0 is the badge's ground"""
    import cairocffi as cairo;from swfdraw import draw
    skill=name.count('_')>0;M=movie('skillpatches.swf' if skill else 'factions.swf');n=80*Z,90*Z;s=cairo.ImageSurface(cairo.FORMAT_ARGB32,*n);g=cairo.Context(s);g.set_antialias(cairo.ANTIALIAS_NONE);g.translate(n[0]/2,n[1]/2);g.scale(Z,Z);draw(M,g,M.cls['Patch_'+name if skill else name],frame=rank+2 if skill else 1)
    a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(n[1],n[0],4)[...,2::-1].astype(np.int32);v=a[...,0]<<16|a[...,1]<<8|a[...,2];u,c=np.unique(v,return_counts=True);P=[int(x) for x,k in sorted(zip(u,c),key=lambda q:-q[1]) if k>Z*Z*.6][:13]
    q=np.array([[x>>16,x>>8&255,x&255] for x in P]);L=np.argmin(((a[:,:,None]-q[None,None])**2).sum(3),2) ;return L,['%06x'%x for x in P]
class Figure:
    """contours of a symbol, in the symbol's own units (the middle of the badge is 0,0). refer: the colours whose extent is centred on (x,y) of the design; z: scale"""
    def __init__(s,name,refer,z=1.,x=0.,y=0.,rank=1,keep=None,box=None,cut=()):
        s.a=name,rank;s.z=z;s.to=x,y;s.r=refer;s.k=keep,box,cut
    def map(s,colours,keep=None,box=None,cut=()):
        """keep: only pieces that touch this box; box: nothing outside it; cut: boxes that are emptied"""
        L,_=labels(*s.a);m=np.isin(L,colours).astype(np.float32);Y,X=np.mgrid[:m.shape[0],:m.shape[1]];X=X/Z-40;Y=Y/Z-45
        for a,b,d,e in cut:m[(X>a)&(X<d)&(Y>b)&(Y<e)]=0
        if box:a,b,d,e=box;m[(X<a)|(X>d)|(Y<b)|(Y>e)]=0
        if keep:
            k,l=cv2.connectedComponents((m>.5).astype(np.uint8),connectivity=4);a,b,d,e=keep;I=np.unique(l[(X>a)&(X<d)&(Y>b)&(Y<e)&(m>.5)]);m=np.isin(l,I[I>0]).astype(np.float32)
        return m
    @functools.cached_property
    def mid(s):
        ys,xs=np.nonzero(s.map(s.r,*s.k));return (xs.min()+xs.max())/2/Z-40,(ys.min()+ys.max())/2/Z-45
    def __call__(s,colours,keep=None,box=None,cut=(),fill=False,grow=0.):
        """a layer for skills.py. fill: closes the openings; grow: makes it that much fatter"""
        def f_(c):
            m=s.map(colours,keep,box,cut);r=c.R*s.z/Z;(mx,my),(x,y)=s.mid,s.to;A=np.float32([[r,0,(x-mx*s.z-c.ox)*c.R-40*Z*r],[0,r,(y-my*s.z-c.oy)*c.R-45*Z*r]])
            q=cv2.warpAffine(cv2.GaussianBlur(m,(0,0),max(1/r/2.4,.4)),A,c.z.shape[::-1],flags=cv2.INTER_LINEAR)
            if fill:
                from scipy.ndimage import binary_fill_holes;q=binary_fill_holes(cv2.morphologyEx((q>.5).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((int(1.2*c.R),)*2,np.uint8))>0).astype(np.float32)
            return c.dist(q)+grow
        return f_
    def at(s,f):
        """an outline drawn in the symbol's units"""
        def q(g):g.save();g.translate(s.to[0]-s.mid[0]*s.z,s.to[1]-s.mid[1]*s.z);g.scale(s.z,s.z);f(g);g.restore()
        return q
if __name__=='__main__':
    O=[a.split(':') for a in sys.argv[2:]];T=[]
    C=np.array([[40,30,24],[90,160,220],[230,120,80],[120,220,120],[230,220,90],[200,90,210],[90,230,230],[150,150,255],[255,255,255],[120,80,40],[60,110,60],[190,190,120],[255,150,200],[130,130,130]],np.uint8)
    for n,r in O:
        L,P=labels(n,int(r));im=cv2.resize(C[L%14],None,fx=.36,fy=.36,interpolation=cv2.INTER_AREA);im[::int(Z*.36*10)+0 or 1]=im[::int(Z*.36*10)]//2+30
        im[:,::int(Z*.36*10)]=im[:,::int(Z*.36*10)]//2+30
        for i,p in enumerate(P[:14]):cv2.putText(im,'%d'%i,(4+i%7*22,im.shape[0]-22+i//7*14),0,.42,tuple(int(v) for v in C[i]),1)
        cv2.putText(im,n.split('_')[-1][:16]+r,(4,12),0,.4,(255,255,255),1);T.append(im)
    while len(T)%6:T.append(T[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+6]) for i in range(0,len(T),6)]))
