"""The crew menu's last flat grey pieces: skill labels and column heads. A skill that counts where the person is assigned gets a mahogany plate with a brass rim,
one that does not stays in dark leather. python3 crewlook.py dir (in place). Run after resize.py, before safe.py; it reads the sizes from the movie, so it serves the compact rows too."""
import sys,os;sys.path[:0]=['/work/core','/work/core/hl','/work/hl','/work/core/s1']
import numpy as np
from movie import *
from rack import Mov,rect_shape,put,cx_of,cards,SAFE,INK,cut
from resize import prune
from clear import fine
from compact import setmat,centred
DIM=((0,0,0,256),(184,167,138,0))
def kids(M,k):return [(a,v,obj(a,v)) for a,v,_ in tags(M.db[k][1],4) if a in(26,70)]
def art(M,before,fam,box,z=1,r=1.):
    x,y,w,h=box;W,H=w*z,h*z;ref,t=M.pic(cut(fam,W,H) if r==1 else fine(fam,W,H,r,False));i=next(M.ids);M.before(before,t,rect_shape(i,ref,box));return i
def moved(a,v,dy):
    """the same placement a little lower"""
    o=obj(a,v);return setmat(a,v,None,lambda x,y,tx,ty:(x,y,tx,ty+dy)) if o[3] else tag(a,v)
def labels(M,low):
    k=M.cls['SkillClip'];host=next(q for q,x in M.db.items() if x[0]==39 and any(o[0]==k for a,v,o in kids(M,q)));z=next(o[3][0] for a,v,o in kids(M,host) if o[0]==k)
    s,m=next((o[0],o[3]) for a,v,o in kids(M,k) if o[2]==1);b=[q/20 for q in shape(*M.db[s][:2])[0]];box=(b[0]*m[0]+m[4],b[2]*m[1]+m[5],(b[1]-b[0])*m[0],(b[3]-b[2])*m[1]);on,off=art(M,k,'plate',box,z,.75),art(M,k,'dark',box,z,.75)
    def fn(fr,lab,a,v,full,o):
        if not o:return
        if o[2]==1:return put(on if lab=='Active' else off,1,(1,1,0,0),SAFE,bool(v[0]&1))
        name=o[1] or {q[2]:q[1] for *_,q in kids(M,k) if q[1]}.get(o[2])
        if name in('Name_mc','Rank_mc'):
            q=full if low else moved(a,v,1.);b=[(x,y) for x,y,_ in tags(q,0)][0]
            if name=='Name_mc' and o[4]:return cx_of(q,*b,lambda c:INK() if lab=='Active' else DIM)
            return cx_of(q,*b,lambda c:((256,)*4,(0,)*4)) if name=='Rank_mc' and lab=='Active' else q
    M.sprite(k,fn);return box
def tabs(M):
    """the names of the tabs clear of the rim; the script keeps the same room on the right"""
    k=M.cls['TabTextButton'];M.sprite(k,lambda fr,lab,a,v,full,o:setmat(a,v,full,lambda x,y,tx,ty:(x,y,max(tx,16.),ty)) if o and o[1]=='Label_mc' and o[3] else None)
def heads(M):
    n=0
    for c in('TabName','TabAssignment','TabSkills'):
        k=M.cls[c];a,v,o=next(q for q in kids(M,k) if q[2][2]==1 and q[2][3]);m1=o[3];_,_,p=kids(M,o[0])[0];m2=p[3];_,_,q=kids(M,p[0])[0];b=[z/20 for z in shape(*M.db[q[0]][:2])[0]];W,H=(b[1]-b[0])*q[3][0]*m2[0]*m1[0],(b[3]-b[2])*q[3][1]*m2[1]*m1[1]
        on,off=art(M,k,'plate',(0,0,W-2,H),1,.75),art(M,k,'dark',(0,0,W-2,H),1,.75);M.sprite(k,lambda fr,lab,a,v,full,o:put(on if lab=='rollOn' else off,1,(1,1,0,0),SAFE,bool(v[0]&1)) if o and o[2]==1 else None);n+=1
    return n
if __name__=='__main__':
    for f in('shipcrewmenu.swf','shipcrewmenu_lrg.swf'):
        p=sys.argv[1]+'/'+f
        if os.path.exists(p):M=Mov(p);low='compact' in sys.argv[1];b=labels(M,low);n=heads(M);tabs(M);r=prune(M.out());open(p,'wb').write(r);low or centred(p);print(f,'labels',[round(q,1) for q in b],'heads',n)
