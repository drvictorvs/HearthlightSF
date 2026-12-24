from parts3 import *
import build3 as B
FAM={'1f0c27b0':'panel','71e160c5':'panel','747dd7c0':'panel','8b5dac40':'panel','8149b371':'dark','a134938f':'choice','a44d781d':'plate','1441c9e4':'plate','74ab7ffd':'dark','f13c8c13':'choice'}
def sizes(k,box,rf,depth=3):
    """drawn sizes of a shape: follow its placements up the display list"""
    W,H=(box[1]-box[0])/20,(box[3]-box[2])/20;out=[]
    def up(q,sx,sy,d):
        us=[u for u in rf.get(q,[]) if u[0]] if d else []
        if not us:out.append((abs(W*sx),abs(H*sy)));return
        for u,n,dep,m,c,mask in us[:12]:
            a,b=(m[0],m[1]) if m else(1,1)
            if m and abs(a)<.01 and abs(b)<.01:a,b=m[2],m[3]
            up(u,sx*a,sy*b,d-1)
    up(k,1,1,depth);out=[o for o in out if o[0]>4 and o[1]>4] or [(W,H)]
    out.sort(key=lambda o:o[0]*o[1]);return out[-1]
def reskin(src,f):
    hd,ts=unpack(src);sy,rf,ms=symbols(ts);im={u16(b):B.key(zlib.decompress(b[7:])) for t,b,_ in ts if t==36 and b[2]==5};want={i:FAM[q] for i,q in im.items() if q in FAM}
    if not want:return None,0
    grids={u16(b) for t,b,_ in ts if t==78};used={u16(b) for t,b,_ in ts if len(b)>1}|set(rf)|set(sy);nid=max([7000]+[q+1 for q in used if 7000<=q<60000]);made={};out=[];n=0;still=set()
    for t,b,h in ts:
        if t in(2,22,32,83):
            box,fs,_=shape(t,b);hit=[x for x in fs if x[0]>=64 and u16(b,x[1]+1) in want]
            still|={u16(b,x[1]+1) for x in fs if x[0]>=64 and x not in hit}
            if hit:
                assert len(fs)==1,(f,u16(b));users=[u for u,*_ in rf.get(u16(b),[])];assert not(set(users)&grids)
                a,j,e,_c=hit[0];fam=want[u16(b,j+1)];w,hh=sizes(u16(b),box,rf);w=min(w,1500);hh=min(hh,1000);w,hh=max(4,round(w)),max(4,round(hh))
                if (fam,w,hh) not in made:
                    assert nid not in used;ref,raw=lossless(nid,arr=np.clip(cut(fam,w,hh),0,255).round().astype(np.uint8));made[fam,w,hh]=ref;out.append(raw);nid+=1
                ref=made[fam,w,hh];b=b[:j]+image_fill(None,ref,box)+b[e:];out.append(tag(t,b));n+=1;continue
        out.append(h+b)
    # drop the old shared bitmaps once nothing points at them
    keep=[]
    for c in out:
        t=u16(c)>>6
        if t==36:
            i=2 if (u16(c)&63)!=63 else 6
            if u16(c,i) in want and u16(c,i) not in still:continue
        keep.append(c)
    return pack(src,hd,keep),n
