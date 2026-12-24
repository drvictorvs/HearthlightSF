"""Hearthlight 2.2. Layer only on the verified 2.0 snapshot."""
from tools22 import *
from edition2 import inventory,archive,check_profile
from detail22 import scripts
from resolve import MO
import shutil
live=None
prior=ROOT/'inlay/prior'
stage=ROOT/'v22';out=stage/'payload';stage.mkdir(exist_ok=True)
manifest={}
TEX={}
def bitmap(k,key):
    png=(ART/(key+'.png')).read_bytes()
    w,h=struct.unpack_from('>II',png,16)
    buf=(ART/(key+'.z')).read_bytes()
    assert len(zlib.decompress(buf))==w*h*4
    return (k,w,h),tag(36,w16(k)+b'\x05'+w16(w)+w16(h)+buf)
def move(v,t,x,y,s,dx,dy):
    # Copy scale/rotation, adjust translation only.
    i=(3 if t==26 else 4)+(2 if v[0]&2 else 0)
    r=Bits(v,i);w=WriteBits()
    for j in range(2):
        flag=r.get(1);w.num(1,flag)
        if flag:w.group(*r.group(2))
    a,b=r.group(2)
    assert r.pos()==s and a==round(x*20) and b==round(y*20)
    w.group(a+int(dx*20),b+int(dy*20))
    return v[:i]+w.done()+v[s:]
def rewrite22(src,f):
    stem=f.split('.')[0].removesuffix('_lrg')
    head,ts=unpack(src);sym,rf,ms=symbols(ts)
    db={u16(b):b for t,b,h in ts if t==39}
    def places(k):
        for t,b,h in tags(db[k],4):
            if t in (26,70,94):yield obj(t,b)
    def ids(k,n):return [r for r,z,*_ in places(k) if z==n and r]
    def cls(k):return sym.get(k,'').split('.')[-1]
    inserts=[];swaps={};spec={};replacements={};nextid=6000
    seen=Counter()
    def art(key,width,height,clip=False,shapeID=None):
        nonlocal nextid
        n=nextid;nextid+=3
        ref,im=bitmap(n,key);inserts.append(im)
        draw=image_shape(shapeID or n+1,key,ref,width*20,height*20)
        if shapeID:
            replacements[shapeID]=draw;return
        inserts.append(draw)
        if clip:
            inserts.append(tag(39,w16(n+2)+w16(1)+placement(n+1,1)+tag(1,b'')+tag(0,b'')))
        return n+1+int(clip)
    def swap(before,after):
        if before not in TEX[f]:return
        k,w,h=TEX[f][before];r,im=bitmap(k,after)
        assert r==(k,w,h)
        swaps[k]=im
    save=stem in ('mainmenu_loadpanel','loadpanel','savepanel')
    ship=stem=='spaceshipeditormenu'
    info=stem=='spaceshipinfomenu'
    if stem in INVENTORY:swap('stores','stores22')
    if stem in ('planetinfocard','systeminfopanel','galaxystarmapmenu'):swap('panel','map22')
    if save:
        swap('band','row22');swap('choice','chosen22')
    if ship:swap('band','row22')
    cont={r for k in db for r in ids(k,'ContinueInfo_mc')} if save else set()
    if cont:plaque=art('plaque',100,100,True)
    holds={k for k in db if cls(k).startswith("HoldMeter_") and any(n=='ExecuteButtonBackground_mc' and c and c[1][:3]==(231,207,169) for _,n,d,x,c,*_ in places(k))}
    if holds:survey=art('survey',240,90,True)
    if stem=='playerhudcomponents':
        for k in db:
            if cls(k)=='BottomLeftGroup':spec[k]=(1,art('walnutDial',112,112))
            if cls(k)=='BottomRightGroup':spec[k]=(19,art('healthTop',328,45),art('healthBottom',328,75))
        assert len(spec)==2
    for k in db:
        if cls(k)=='BasicButton_PCButton':
            outer,=ids(k,'Outline_mc');shapeID,=[r for r,*_ in places(outer) if r]
            art('key22',74,36,False,shapeID)
    if inserts:
        assert not any(6000<=u16(b)<nextid for t,b,h in ts if t in (2,6,7,10,11,14,20,21,22,32,33,34,35,36,37,39,46,48,75,83,84,87,90,91))
    def sprite(b):
        k=u16(b);name=cls(k);seq=[b[:4]];delta=0;lastAlpha=0
        if k in spec:assert not any(d in (2,4) for r,n,d,*_ in places(k))
        for t,v,h in tags(b,4):
            raw=h+v
            if t in (26,70,94):
                r,n,d,x,c,mask,s,e=obj(t,v)
                def tintTo(mu,ad):
                    return bytes([v[0]|8])+v[1:s]+cxform(mu+((c[0][3] if c else 256),),ad+(0,))+v[e:]
                def replaceRef(new):
                    assert t==26 and u16(v,3)==r
                    return v[:3]+w16(new)+v[5:]
                if k in cont and n:
                    if n=='Fill_mc':v=replaceRef(plaque);seen['continue']+=1
                    else:v=tintTo((0,0,0),(255,209,142) if n=='PlayerName_mc' else (250,229,194))
                if k in holds and n=='ExecuteButtonBackground_mc' and c and c[1][:3]==(231,207,169):
                    v=replaceRef(survey);v=tintTo((256,256,256),(0,0,0));seen['action']+=1
                offset=None
                if stem in INVENTORY and n in ('ItemList_mc','ItemHeader_mc') and x and x[4]==52:
                    offset=(24,0);seen['list']+=1
                if info and n=='ShipSelector_mc':offset=(0,19);seen['selector']+=1
                if info and n=='ButtonBar_mc' and name=='SpaceshipInfoMenu':offset=(-12,-14);seen['footer']+=1
                if offset:v=move(v,t,x[4],x[5],s,*offset)
                if k in spec and d==spec[k][0]:
                    dial=d==1
                    if c:lastAlpha=min(256,round(c[0][3]*(1.87 if dial else .91)))
                    if not dial and x:
                        delta=x[5]+81.5;assert -13<=delta<=0
                    def layer(depth,char,m):
                        flags=14 if r else 13
                        return tag(26,bytes([flags])+w16(depth)+(w16(char) if r else b'')+m+cxform((256,256,256,lastAlpha),(0,0,0,0)))
                    if dial:seq.append(layer(2,spec[k][1],mat(1,1,1090,1090)))
                    else:
                        seq.append(layer(2,spec[k][1],mat(1,1,-6355,(-109+delta)*20)))
                        seq.append(layer(4,spec[k][2],mat(1,1-delta/75,-6355,(-64+delta)*20)))
                    seen['fade']+=1
                if raw!=h+v:raw=tag(t,v)
            seq.append(raw)
        return b''.join(seq)
    body=[head]
    for t,b,h in ts:
        if inserts and t not in (69,9,86,77,1000,41,65):
            body.extend(inserts);inserts.clear()
        raw=h+b
        if t==36 and u16(b) in swaps:raw=swaps.pop(u16(b))
        if t in (2,22,32,83) and u16(b) in replacements:
            box=shape(t,b)[0];assert abs(box[1]-box[0]-1480)<=12
            raw=replacements.pop(u16(b));seen['cap']+=1
        if t==39:
            v=sprite(b)
            if v!=b:raw=tag(t,v)
        if t==82 and ship:
            raw=tag(82,core_scripts(b,f));seen['abc']+=1
        body.append(raw)
    assert not (swaps or replacements or inserts)
    pass
    if stem=='playerhudcomponents':assert seen['fade']>100
    if stem in ('loadpanel','mainmenu_loadpanel'):assert seen['continue']
    if info:assert seen['selector'] and seen['footer']
    if stem=='planetinfocard':assert seen['action']==2
    b=b''.join(body);res=src[:4]+w32(len(b)+8)+(zlib.compress(b,6) if src[:1]==b'C' else b)
    assert src!=res and unpack(res)[0]==head
    print(f,dict(seen))
    return res


import upper
from detail22 import enc
def core_scripts(b,f):
    """the ship builder's action bar gets the same padding as in 2.2"""
    A=upper.avm.ABC(b);hit=A.find('ButtonBar','Initialize');assert len(hit)==1
    m,p,l,st,ex=hit[0];old=b[p:p+l];assert l==13 and old[-1]==0x47 and st>=2 and not ex
    ix={}
    for n in('fHorizontalPadding','fVerticalPadding'):
        c=[i for i,x in enumerate(A.mn) if x[0]==n];used=[i for i in c if b.count(b'\x68'+enc(i))];assert used,(n,c);ix[n]=used[0]
    new=old[:-1]+b'\xd0\x24\x10\x68'+enc(ix['fHorizontalPadding'])+b'\xd0\x24\x06\x68'+enc(ix['fVerticalPadding'])+b'\x47'
    full=enc(l)+old+b'\0';assert b.count(full)==1
    r=b.replace(full,enc(len(new))+new+b'\0');B=upper.avm.ABC(r);print(f,'padding',{n:A.mn[i] for n,i in ix.items()},[q for q in A.mn if 'Padding' in str(q[0])]);return r
selected=set('playerhudcomponents shieldthrottlecomponent workshopmenu workshopsharedassets planetinfocard systeminfopanel galaxystarmapmenu spaceshipinfomenu spaceshipeditormenu'.split())|INVENTORY
