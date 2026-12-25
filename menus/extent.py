"""Panels that are drawn much larger or smaller than in the original movie: python3 extent.py originals themed [files]. A new picture placed without the scale of the shape it replaces shows up here."""
import sys,os;sys.path[:0]=['/work/core','/work/core/hl']
import swfdraw as SD
from movie import *
def bb(x):
    n=x[2]>>3;s=''.join(format(z,'08b') for z in x[2:22]);g=[int(s[5+i*n:5+i*n+n],2) for i in range(4)];return [((z-(1<<n)) if z>>(n-1) else z)/20 for z in g]
def boxes(M):
    R={};inv={v:c for c,v in M.cls.items()}
    for k,x in list(M.db.items()):
        if x[0]!=39:continue
        n=1;L={}
        for a,v,_ in tags(x[1],4):
            if a==1:n+=1
            if a==28 and u16(v) in L:L.pop(u16(v))
            if a in(26,70):
                o=obj(a,v);q,m=L.get(o[2],(None,None));q=o[0] if o[0] is not None else q;m=o[3] or m or (1,1,0,0,0,0);L[o[2]]=(q,m)
                y=M.db.get(q)
                if y and y[0] in(2,22,32,83):
                    b=bb(y[1]);X=sorted((b[0]*m[0]+m[4],b[1]*m[0]+m[4]));Y=sorted((b[2]*m[1]+m[5],b[3]*m[1]+m[5]));R[k,n,o[2]]=(q,X,Y,o[1],inv.get(k))
    return R
if __name__=='__main__':
    A,B=sys.argv[1:3]
    for f in sys.argv[3:] or sorted(os.listdir(B)):
        if not f.endswith(('swf','gfx')) or f.startswith('fonts') or not os.path.exists(A+'/'+f):continue
        a,b=boxes(SD.Movie(A+'/'+f)),boxes(SD.Movie(B+'/'+f));S=set()
        for k,(q,X,Y,nm,c) in b.items():
            if k in a:
                q0,X0,Y0,_,_=a[k];w0,h0,w,h=X0[1]-X0[0],Y0[1]-Y0[0],X[1]-X[0],Y[1]-Y[0]
                if max(w0,h0)>30 and min(w0,h0)>12 and w>1 and(max(abs(w-w0),abs(h-h0))>14 or max(w/w0,w0/w,h/h0,h0/max(h,.01))>1.6) and q!=q0:
                    t=(k[0],round(w0),round(h0),round(w),round(h))
                    if t in S:continue
                    S.add(t);print(f,'sprite',k[0],c,'frame',k[1],'depth',k[2],nm,'%d->%d'%(q0,q),'%.0fx%.0f -> %.0fx%.0f'%(w0,h0,w,h),flush=True)
