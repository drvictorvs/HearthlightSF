from tabs3 import *
def cap_family(ts):
    db={u16(b):(t,b) for t,b,_ in ts if t in(2,22,32,83,39)};has={u16(b) for t,b,_ in ts if t in(2,22,32,83) and shape(t,b)[0][1]-shape(t,b)[0][0]==1480 and shape(t,b)[0][3]-shape(t,b)[0][2] in(720,730) and len(shape(t,b)[1])>40};caps_=set(has);ch=bool(has)
    while ch:
        ch=False
        for k,(t,b) in db.items():
            if t==39 and k not in has and any(obj(a,v)[0] in has for a,v,_ in tags(b,4) if a in(26,70)):has.add(k);ch=True
    return has-caps_
def detint(src,f):
    if f.startswith('genesis'):return None,0              # ink on paper there, no cap is shown
    hd,ts=unpack(src);fam=cap_family(ts);n=0;out=[]
    if not fam:return None,0
    for t,b,h in ts:
        if t==39 and u16(b) in fam:
            dep={};seq=[b[:4]];c0=n
            for a,v,hh in tags(b,4):
                if a==28:dep.pop(u16(v),None)
                if a==26:
                    r,nm,d,m,c,mask,s,e=obj(a,v)
                    if r is not None:dep[d]=(r,nm)
                    if c and dep.get(d,(0,''))[0] in fam and dep[d][1] in('PCButton_mc','ButtonInstance_mc') and (c[0][:3]!=(256,)*3 or any(c[1][:3])):
                        v=v[:s]+cxform((256,256,256,c[0][3]),(0,0,0,0))+v[e:];n+=1;seq.append(tag(26,v));continue
                seq.append(hh+v)
            if n>c0:out.append(tag(39,b''.join(seq)));continue
        out.append(h+b)
    return (pack(src,hd,out),n) if n else (None,0)
def back(src,f):
    """the square back button: a real key behind the arrow, dark at rest and light when picked"""
    hd,ts=unpack(src);sy,rf,ms=symbols(ts);ks=[k for k,v in sy.items() if v.endswith('DataMenuUniversalBackButton')]
    if not ks:return None,0
    sp=next(b for t,b,_ in ts if t==39 and u16(b)==ks[0]);want={obj(a,v)[0] for a,v,_ in tags(sp,4) if a in(26,70)}-{None};used={u16(b) for t,b,_ in ts if len(b)>1};nid=max([7000]+[q+1 for q in used if 7000<=q<60000]);out=[];n=0;caps_={}
    for t,b,h in ts:
        k=u16(b) if len(b)>1 else -1
        if t==83 and k in want:
            box,fs,_=shape(t,b)
            if box==(-10,610,-10,610):
                q=fs[0][3][0];lit=b[q+3]==255 and b[q]>180;kind='light' if lit else 'dark'
                if kind not in caps_:
                    r=WriteBits();r.group(0,600,0,600);assert nid not in used;c=cap(32,w16(nid)+r.done(),kind);out.append(tag(*c));caps_[kind]=nid;nid+=1
                x=bytearray(b);x[q+3]=0;_bx,_fs,i=shape(t,b)          # clear the flat square and its hairline, keep the arrow
                y=bytes(x);hit=[p for p in('b7b7b733','999999ff') if y.count(bytes.fromhex(p))==1];assert len(hit)==1,(f,k);x=bytearray(y.replace(bytes.fromhex(hit[0]),bytes.fromhex(hit[0][:6]+'00')))
                assert nid not in used;x[0:2]=w16(nid);out.append(tag(83,bytes(x)))
                out.append(tag(39,w16(k)+w16(1)+placement(caps_[kind],1)+placement(nid,2)+tag(1,b'')+tag(0,b'')));nid+=1;n+=1;continue
        out.append(h+b)
    return pack(src,hd,out),n
