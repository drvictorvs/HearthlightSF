"""Structure checks on every file that ships."""
import sys,os,glob;sys.path.insert(0,'/work/core/s1')
from movie import *
import importlib.util
sp=importlib.util.spec_from_file_location('avm','/work/core/hl/abc.py');avm=importlib.util.module_from_spec(sp);sp.loader.exec_module(avm)
DEF=(2,22,32,83,36,20,39,37,46,84,34,7,10,48,75,91,33,11,6,21,35,90,60,87,14)
sys.path.insert(0,'/work/core/hl')
from filt import filters,show
import filtids
bad=0;tot=dict(filters=0,files=0,bitmaps=0,caps=0,grids=0,code=0)
def err(*a):
    global bad;bad+=1;print('PROBLEM',*a)
for p in sorted([q for q in glob.glob('new/Interface/*') if os.path.isfile(q) and q.endswith(('swf','gfx'))]):
    f=os.path.basename(p);d=open(p,'rb').read()
    try:hd,ts=unpack(d)
    except Exception as e:err(f,'unpack',e);continue
    tot['files']+=1;assert ts[-1][0]==0 and not ts[-1][1];ids=set();img={};shp={};spr={};imp=set()
    for t,b,_ in ts:
        if t in(57,71):
            _,j=name(b,0);j+=2 if t==71 else 0
            for i in range(u16(b,j)):
                if i==0:j+=2
                ids.add(u16(b,j));imp.add(u16(b,j));_,j=name(b,j+2)
    held={};fields={u16(b) for t,b,_ in ts if t==37}
    for t,b,_ in ts:
        k0=u16(b) if t==39 else -1
        for a,w,_h in([(t,b,0)] if t==70 else tags(b,4) if t==39 else []):
            if a in(26,70):
                q=obj(a,w)
                if q[0] is not None:held[k0,q[2]]=q[0]
            r=filters(w) if a==70 else None
            if r and len(r[2])>1 and held.get((k0,q[2])) in fields:err(f,'a text field shows only its first shadow',q[2])
            for ty,bb in r[2] if r else []:
                tot['filters']+=1
                if filtids.bad(ty,bb):err(f,'filter the game cannot draw (crash)',show(ty,bb))
    for t,b,_ in ts:            # sliders listen on this clip, nothing may lie over it but text
        if t==39 and b'SliderBackground_mc\0' in b:
            q=[obj(a,w) for a,w,_h in tags(b,4) if a in(26,70)];sd=[o[2] for o in q if o[1]=='SliderBackground_mc'];ov=[o[2] for o in q if o[0] is not None and o[0]>=9000]
            if sd and ov and max(ov)>sd[0]:err(f,'something covers a click area',u16(b),max(ov),sd[0])
    grids={u16(b) for t,b,_ in ts if t==78};tot['grids']+=len(grids)
    for n,(t,b,_) in enumerate(ts):
        if t in DEF:
            k=u16(b)
            if k in ids:err(f,'duplicate id',k)
            ids.add(k)
        if t in(20,36):
            if b[2]==5:
                if len(zlib.decompress(b[7:]))!=u16(b,3)*u16(b,5)*4:err(f,'bitmap size',k)
                img[k]=(u16(b,3),u16(b,5));tot['bitmaps']+=1
            else:img[k]=None
        if t in(2,22,32,83):
            box,fs,_i=shape(t,b);shp[k]=[u16(b,x[1]+1) for x in fs if x[0]>=64]
            for x in fs:
                if x[0] in(65,67) and img.get(u16(b,x[1]+1)):
                    w,h=img[u16(b,x[1]+1)];(sx,sy,r0,r1,tx,ty),_m=matrix(b,x[1]+3)
                    part=tx*20<=box[0]+2 and ty*20<=box[2]+2 and tx*20+sx*w>=box[1]-2 and ty*20+sy*h>=box[3]-2 and(k>=9000 or abs(sx*w-600)<8 and abs(sy*h-600)<8 or f.replace('_lrg','') in('dialoguemenu.swf','securitymenu.swf','shipdialoguemenu.swf'))   # a sweep step shows part of its picture
                    if not part and not r0 and not r1 and len(fs)==1 and (abs(sx*w-(box[1]-box[0]))>max(24,.02*(box[1]-box[0])) or abs(sy*h-(box[3]-box[2]))>max(24,.02*(box[3]-box[2]))):err(f,'picture does not fill shape',k,round(sx*w/(box[1]-box[0]),2),round(sy*h/(box[3]-box[2]),2))
            for q in shp[k]:
                if q!=65535 and q not in ids:err(f,'shape',k,'uses missing bitmap',q)
        if t==39:
            c=[]
            for a,v,_h in tags(b,4):
                if a in(26,70,94):
                    r=obj(a,v)[0]
                    if r is not None:
                        c.append(r)
                        if r not in ids:err(f,'sprite',k,'places missing',r)
            spr[k]=c
        if t==82:avm.ABC(b);tot['code']+=1
    def deep(k,s=()):
        if k in shp:return bool(shp[k])
        return any(deep(q,s+(k,)) for q in spr.get(k,[]) if q not in s)
    for g in grids:
        if deep(g):err(f,'bitmap under a nine-slice grid',g)
    # against what is installed: scripts may differ only by the blanked repaint
    o='live/Interface/'+f
    if not os.path.exists(o):o='/work/input/2026-12-21/cre/work/inputs/'+f
    h0,t0=unpack(open(o,'rb').read())
    if h0!=hd:err(f,'stage changed')
    A=[b for t,b,_ in t0 if t==82];B=[b for t,b,_ in ts if t==82]
    for a,b in zip(A,B):
        if len(a)!=len(b):err(f,'script length');continue
        df=[i for i in range(len(a)) if a[i]!=b[i]] if a!=b else []
        if df and(any(b[i]!=2 for i in df) or len(df)>11*2):err(f,'script bytes',len(df))
    keep=lambda T:[(t,b) for t,b,_ in T if t in(56,76,57,71,69,77,9,86,59,12,74,75,88,73,43)]
    if keep(t0)!=keep(ts):err(f,'names, fonts, imports or links changed')
    k0={(t,u16(b)) for t,b,_ in t0 if t==39};k1={(t,u16(b)) for t,b,_ in ts if t==39}
    if not k0<=k1:err(f,'sprite lost')
    L=lambda T:{u16(b):[name(v,0)[0] for a,v,_h in tags(b,4) if a==43]+[u16(b,2)]+[obj(a,v)[1] for a,v,_h in tags(b,4) if a in(26,70,94) and obj(a,v)[1]] for t,b,_ in T if t==39}
    l0,l1=L(t0),L(ts)
    for q in l0:
        if l0[q]!=l1.get(q):err(f,'sprite',q,'labels, frames or instance names changed')
print('problems:',bad,tot)
