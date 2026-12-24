"""Tabs and odd buttons that were flat blocks or bare outlines."""
from parts3 import *
def recx(v,new):
    r,n,d,m,c,mask,s,e=obj(26,v);return bytes([v[0]|8])+v[1:s]+cxform(*new)+v[e:]
FULL=((256,)*4,(0,)*4)
def clear(a=0):return ((256,256,256,a),(0,0,0,0))
class Kit:
    def __init__(s,ts,f):
        s.ts=list(ts);s.f=f;s.sy,s.rf,s.ms=symbols(ts);s.used={u16(b) for t,b,_ in ts if len(b)>1};s.nid=max([7000]+[q+1 for q in s.used if 7000<=q<60000]);s.n=0
    def ix(s,k):return next(i for i,(t,b,_) in enumerate(s.ts) if t==39 and u16(b)==k)
    def cls(s,c):return next(k for k,v in s.sy.items() if v.split('.')[-1]==c)
    def body(s,k):return s.ts[s.ix(k)][1]
    def set(s,k,b):s.ts[s.ix(k)]=(39,b,tag(39,b)[:-len(b)])
    def new(s,before,chunks):
        i=s.ix(before)
        for t,b in chunks:s.ts.insert(i,(t,b,tag(t,b)[:-len(b)]));i+=1
    def art(s,before,fam,w,h,box):
        """bitmap cut for w x h, laid on a local box (x,y,w,h)"""
        a,b=s.nid,s.nid+1;s.nid+=2;assert not s.used&{a,b};ref,raw=lossless(a,arr=np.clip(cut(fam,w,h),0,255).round().astype(np.uint8));sh=box_shape(b,ref,*box)
        def un(x):i=2 if (u16(x)&63)!=63 else 6;return u16(x)>>6,x[i:]
        s.new(before,[un(raw),un(sh)]);return b
    def edit(s,k,fn):
        """fn(frame, tag type, placement tuple, raw) -> new raw"""
        b=s.body(k);out=[b[:4]];fr=1
        for a,v,h in tags(b,4):
            if a==1:fr+=1
            if a==26:
                w=fn(fr,obj(26,v),v)
                if w is not None and w!=v:out.append(tag(26,w));continue
            out.append(h+v)
        s.set(k,b''.join(out));s.n+=1
    def swap(s,k,old,new,m=None):
        def fn(fr,o,v):
            if o[0]!=old:return v
            i=3;r=v[:3]+w16(new)
            if m is None:return r+v[5:]
            assert v[0]&4;_,j=matrix(v,5);return r+m+v[j:]
        s.edit(k,fn)
    def done(s,src,hd):return pack(src,hd,[h+b for t,b,h in s.ts])
def tab_like(K,resizable,shp,w,h,local,cls_k):
    n=K.art(resizable,'dark',w,h,(0,0)+local);K.swap(resizable,shp,n,b'\0')
    K.edit(resizable,lambda fr,o,v:recx(v,clear()) if o[4] and o[4][0][3]==128 else v)            # thin edge lines give way to the plate's own edge
    def st(fr,o,v):
        if fr==2 and o[2]==1:return recx(v,((256,256,256,256),(196,146,86,0)))                    # picked: same plate lit up, grain kept
        return v
    K.edit(cls_k,st)
def apply(src,f):
    stem=f.rsplit('.',1)[0].removesuffix('_lrg');hd,ts=unpack(src);K=Kit(ts,f)
    def place(k,cond):return next(obj(26,v) for a,v,_ in tags(K.body(k),4) if a==26 and cond(obj(26,v)))
    if stem in('workshopsharedassets','workshopmenu'):
        c=K.cls('ColorTab' if stem=='workshopsharedassets' else 'NavigationTab');bg=place(c,lambda o:o[1]=='ButtonBackground_mc');rz=place(bg[0],lambda o:o[1]=='ButtonBackgroundResizable_mc');sh=place(rz[0],lambda o:o[2]==1);w=135*bg[3][0]*rz[3][0]
        tab_like(K,rz[0],sh[0],w,36,(135,36),c)
    elif stem=='buttonclips':
        c=K.cls('TabButton');b0=place(c,lambda o:o[2]==1);n=K.art(c,'choice',100,25,(0,0,100,25))
        def st(fr,o,v):
            if o[2]!=1:return v
            if fr==1:return recx(v[:3]+w16(n)+v[5:],FULL)
            return recx(v,((92,72,58,256),(0,0,0,0)))
        K.edit(c,st)
    elif stem=='photomodemenu':
        c=K.cls('PanelTabButton');bg=place(c,lambda o:o[1]=='ButtonBackground_mc');rz=place(bg[0],lambda o:o[1]=='ButtonBackgroundResizable_mc');sh=place(rz[0],lambda o:o[2]==1);W,H=462.3*sh[3][0],583.9*sh[3][1]
        n=K.art(rz[0],'choice',W*rz[3][0]*bg[3][0],H,(0,0,W,H));K.swap(rz[0],sh[0],n,b'\0');K.edit(c,lambda fr,o,v:recx(v,FULL) if fr==2 and o[2]==1 else v)
    elif stem=='spaceshipeditormenu_assetlibrary2':
        c=K.cls('ModuleSelection_CategoryTab');ov=None
        for a,v,_ in tags(K.body(c),4):
            if a==43:fr=name(v,0)[0]
            if a==26 and fr=='over' and obj(26,v)[2]==1 and obj(26,v)[0]:ov=obj(26,v)[0]
        s0=place(ov,lambda o:o[2]==1);W=172*s0[3][0];n=K.art(ov,'choice',W,36,(0,0,W,36));K.swap(ov,s0[0],n,b'\0');K.edit(c,lambda fr,o,v:recx(v,clear()) if o[4] and o[4][0]==(256,256,256,128) else v)
        k=place(K.cls('ChangeCategoryButtonMKB'),lambda o:o[2]==1)[0];i=next(i for i,(t,b,_) in enumerate(K.ts) if t==83 and u16(b)==k);assert len(K.rf[k])==1;kd=cap(*K.ts[i][:2],'dark');K.ts[i]=(kd[0],kd[1],tag(*kd)[:-len(kd[1])])
    elif stem=='spaceshipeditormenu_assetlibrary':
        c=K.cls('ButtonContainer_mc_22');ol=place(c,lambda o:o[1]=='Button_Outline_mc')[0];fl=place(c,lambda o:o[1]=='Button_Fill_mc')[0];so=place(ol,lambda o:o[2]==1)[0];sf=place(fl,lambda o:o[2]==1)[0]
        t,b=next((t,b) for t,b,_ in K.ts if t in(2,32) and u16(b)==so);kd=cap(t,b,'dark');kl=cap(t,b,'light');i=next(i for i,(t,b,_) in enumerate(K.ts) if t in(2,32) and u16(b)==so)
        K.ts[i]=(kd[0],kd[1],tag(*kd)[:-len(kd[1])]);nid=K.nid;K.nid+=1;assert nid not in K.used;nb=w16(nid)+kl[1][2:];K.new(fl,[(kl[0],nb)])
        bg=place(c,lambda o:o[1]=='Button_BG_mc')[0];sb=place(bg,lambda o:o[2]==1)[0];i=next(i for i,(t,b,_) in enumerate(K.ts) if t==32 and u16(b)==sb);b=K.ts[i][1];q=shape(32,b)[1][0][3][0];b=b[:q+3]+b'\0'+b[q+4:];K.ts[i]=(32,b,K.ts[i][2]);K.swap(fl,sf,nid,b'\0')
    else:return None,0
    return K.done(src,hd),K.n
