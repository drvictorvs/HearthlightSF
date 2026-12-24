"""Put the new gauge art into playerhudcomponents. Same characters, same places, same timelines; no nine-slice grids."""
import sys,json,hashlib;sys.path.insert(0,'/work/core/s1')
from tools22 import *
import cv2,numpy as np
OUT='/work/art/out/'
def lossless(k,path=None,arr=None):
    a=cv2.imread(path,-1) if arr is None else arr;h,w=a.shape[:2]
    f=a.astype(np.float32);al=f[...,3:]/255;pre=(f[...,:3]*al+.5).astype(np.uint8)
    raw=np.dstack([a[...,3],pre[...,2],pre[...,1],pre[...,0]]).astype(np.uint8).tobytes()
    return (k,w,h),tag(36,w16(k)+b'\x05'+w16(w)+w16(h)+zlib.compress(raw,9))
def box_shape(k,ref,x0,y0,w,h):
    """Shape3 rectangle at any offset with one clipped bitmap fill"""
    x0,y0,w,h=[int(round(v*20)) for v in(x0,y0,w,h)]
    bits=WriteBits();bits.group(x0,x0+w,y0,y0+h);box=bits.done();e=WriteBits();e.num(4,1);e.num(4,0)
    n=max(signed(x0),signed(y0));e.num(1,0);e.bits+='00101';e.bits+=format(n,'05b');e.num(n,x0);e.num(n,y0);e.num(1,1) if False else None;e.bits+='1'
    for v,vert in((w,0),(h,1),(-w,0),(-h,1)):
        m=max(2,signed(v));assert m<=17
        e.bits+='11'+format(m-2,'04b')+'0'+str(vert);e.num(m,v)
    e.bits+='000000'
    return tag(32,w16(k)+box+b'\x01'+image_fill(None,ref,(x0,x0+w,y0,y0+h))+b'\0'+e.done())
def rewrite_hud(src,dst,quiet_ring=False):
    data=open(src,'rb').read();hd,ts=unpack(data);assert data[:3]==b'GFX'
    pl=cv2.imread(OUT+'plate.png',-1);assert pl.shape==(248,656,4)
    new={6200:('hp.png',None),6202:('jet_full',None),6204:('air22.png',None),6206:('air4.png',None),6000:('watch.png',None),6003:(None,pl[:90]),6006:(None,pl[90:])}
    # the boost bitmap holds frame and glass in one piece, exactly as before
    fr=cv2.imread(OUT+'boost.png',-1).astype(np.float32);gl=cv2.imread(OUT+'jet.png',-1).astype(np.float32);j=fr.copy();a=np.zeros((60,656));g=np.zeros((60,656,3));a[10:50,28:628]=gl[...,3];g[10:50,28:628]=gl[...,:3]
    hole=np.zeros((60,656));hole[10:50,28:628]=1;m=hole[...,None];j[...,:3]=fr[...,:3]*(1-m)+g*m;j[...,3]=fr[...,3]*(1-hole)+a*hole
    out=[hd];seen=[];extra=set();sy,rf,ms=symbols(ts);anim={k for k,v in sy.items() if 'HealthBarAnim_mc' in v}
    fill={obj(a,v)[0] for t,b,_ in ts if t==39 and u16(b) in anim for a,v,_h in tags(b,4) if a in(26,70)}-{None};assert len(fill)==1
    for t,b,h in ts:
        k=u16(b) if len(b)>1 else -1
        if t==36 and k in new:
            p,arr=new[k];ref,raw=lossless(k,None if p in(None,'jet_full') else OUT+p,j if p=='jet_full' else arr);refs[k]=ref;seen.append(k)
            old=(u16(b,3),u16(b,5));assert old==ref[1:] or k in(6000,6006),(k,old,ref);out.append(raw);continue
        if t==32 and k==6007:out.append(box_shape(k,refs[6006],0,0,328,79));seen.append(k);continue
        if t==32 and k==6001:out.append(box_shape(k,refs[6000],-56,-56.0,224,224));seen.append(k);continue
        if t==32 and b'\xd8\xb7\x82\x4c' in b[:40] and shape(t,b)[0][1]-shape(t,b)[0][0]>4300:   # flat tan ring over the bezel: nearly clear, the view cone stays
            _,fs,_=shape(t,b);i=[f[3][0] for f in fs if b[f[3][0]:f[3][0]+4].hex()=='d8b7824c'][0];b=b[:i+3]+b'\x08'+b[i+4:];seen.append('bezel');extra.add(k);out.append(tag(t,b));continue
        q=[n for n,(w,c) in lines.items() if t==83 and all(b.count(bytes.fromhex(x))==1 for x,_ in c) and abs(shape(t,b)[0][1]-shape(t,b)[0][0]-w*20)<30]
        if q:                            # flat circles drawn on top of real brass
            for x,y in lines[q[0]][1]:
                assert b.count(bytes.fromhex(x))==1,(k,x,b.hex()[:120]);b=b.replace(bytes.fromhex(x),bytes.fromhex(y))
            seen.append(q[0]);extra.add(k);out.append(tag(t,b));continue
        if t==2 and abs(shape(t,b)[0][1]-shape(t,b)[0][0]-3888)<8 and abs(shape(t,b)[0][3]-shape(t,b)[0][2]-3888)<8 and b.count(b'\xff\xe7\xbd')==1:
            b=b.replace(b'\xff\xe7\xbd',b'\x9a\x74\x3c');seen.append('pointer ring');extra.add(k);out.append(tag(t,b));continue
        if t==39 and k in fill:          # the health fill is plain white in the game file: make it cream here
            q=[];n=0
            for a,v,hh in tags(b,4):
                if a in(26,70) and obj(a,v)[0]:
                    r,nm,d,m,c,mask,s_,e_=obj(a,v);assert nm=='HealthBarFill_mc' and c is None;v=bytes([v[0]|8])+v[1:s_]+cxform((256,232,190,256),(0,0,0,0))+v[e_:];hh=tag(a,v)[:-len(v)];n+=1
                q.append(hh+v)
            assert n==1;out.append(tag(39,b[:4]+b''.join(q)));seen.append('cream');extra.add(k);continue
        if t==39 and b'SuitLeftAnim_mc' in b:            # glass over the suit protection ring
            ref,raw=lossless(6208,OUT+'suit.png');out.append(raw);out.append(box_shape(6209,ref,-56,-56,112,112));parts=list(tags(b,4));used=set();seq=[b[:4]];done=False
            su=[obj(a,v)[3] for a,v,_ in parts if a in(26,70) and obj(a,v)[1]=='SuitLeftAnim_mc'][0]
            for a,v,hh in parts:
                if a in(26,70):used.add(obj(a,v)[2])
            dep=max(d for d in used)+1
            for a,v,hh in parts:
                if a==1 and not done:seq.append(placement(6209,dep,mat(1,1,su[4]*20,(su[5]+97.7*su[2])*20)));done=True
                seq.append(hh+v)
            out.append(tag(39,b''.join(seq)));seen.append('suit');extra.add(k);continue
        out.append(h+b)
    assert {*new,6001,6007,'bezel','pointer ring','day ring'}<=set(seen) and len(set(seen))==len(seen),seen
    body=b''.join(out);res=data[:4]+w32(len(body)+8)+body;unpack(res)
    n2=[x for x in unpack(res)[1] if not(x[0] in(32,36) and u16(x[1]) in(6208,6209))];assert len(n2)==len(ts) and [t for t,*_ in n2]==[t for t,*_ in ts]
    for (t,b,_),(u,c,_) in zip(ts,n2):
        if b!=c:assert u16(b)==u16(c) and u16(b) in set(new)|{6001,6007}|extra
    open(dst,'wb').write(res);return len(res),[x for x in seen if isinstance(x,str)]
refs={}
lines={'pointer ring':(194.4,[('ffe7bdff','ffe7bd18')]),'day ring':(89.3,[('897a6aff','c39c5e00'),('ffffffff','e2be78d8')])}
if __name__=='__main__':
    import os;os.makedirs('/work/core/hl/new/Interface',exist_ok=True)
    for s in('','_lrg'):
        f=f'Interface/playerhudcomponents{s}.gfx';print(f,rewrite_hud('/work/core/hl/live/'+f,'/work/core/hl/new/'+f))
