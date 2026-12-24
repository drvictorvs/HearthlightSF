from b22core import *
from tools22 import *
def gauges(src,l):
    hd,ts=unpack(src);assert src[:3]==b'GFX'
    extra=[]
    for j,key in enumerate(['hp23','boost23','air22','air4']):
       n=6200+j*2
       ref,im=bitmap(n,key);extra.extend([im,image_shape(n+1,key,ref,ref[1]*10,ref[2]*10)])
    hp=1390-l;boost=1347-l
    placements={boost:(6203,16,1,-13.75,-5),1261 if l else 1058:(6205,5 if l else 4,1.01,-9.35+7.7*1.01,20.7),1054 if l else 1176:(6207,4,1,-.5,21.15)}
    result=[hd];seen=set();fades=0
    for t,b,h in ts:
       if t in (2,22,32,39,36,83):assert not 6200<=u16(b)<=6207
       if extra and t in (2,22,32,39,36,83):result.extend(extra);extra=[]
       if t!=39 or (u16(b)!=hp and u16(b) not in placements):result.append(h+b);continue
       k=u16(b);seen.add(k);seq=[b[:4]];added=False
       for a,v,g in tags(b,4):
           if a==1 and k in placements and not added:
               n,d,z,x,y=placements[k]
               seq.append(placement(n,d,mat(z,z,20*x,20*y)));added=True
           if a in (26,70,94):
               r,name,d,x,c,mask,s,e=obj(a,v)
               assert d!=(22 if k==hp else placements[k][1])
               if k==hp and d==19:
                   assert not mask and (not r or name=='HealthBar_mc')
                   q=bytes([(6 if r else 1)|(4 if x else 0)|(8 if c else 0)])+w16(22)
                   if r:q+=w16(6201)
                   if x:q+=mat(x[0],x[1],x[4]*20,x[5]*20)
                   if c:q+=cxform((256,256,256,c[0][3]),(0,0,0,0))
                   seq.append(tag(26,q));fades+=1
           seq.append(g+v)
       result.append(tag(39,b''.join(seq)))
    assert fades==120 and seen==set(placements)|{hp}
    body=b''.join(result);data=src[:4]+w32(len(body)+8)+body
    hh,ns=unpack(data)
    assert hh==hd and len(ns)==len(ts)+8
    for (a,b,g),(t,v,h) in zip(ts,[z for z in ns if not(z[0] in (36,32) and 6200<=u16(z[1])<=6207)]):
       if t!=39 or u16(v) not in seen:assert (a,b,g)==(t,v,h);continue
       assert b[:4]==v[:4]
       depth=22 if u16(v)==hp else placements[u16(v)][1]
       assert b[4:]==b''.join(i+y for x,y,i in tags(v,4) if x!=26 or obj(x,y)[2]!=depth)
    
    return data
