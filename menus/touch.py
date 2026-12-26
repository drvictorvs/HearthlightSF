"""2.8.4 small repairs next to the resized panels: ship header strips, Q/T caps, power lamps, the rated header that ran off the page.  python3 touch.py dir (in place)"""
import sys,os; sys.path[:0]=['/work/core','/work/core/hl','/work/hl','/work/core/s1']
import pics,places as PL,numpy as np
from movie import *
from hudbuild import lossless
from tint3 import pack
from build3 import image_fill
from meters3 import with_cx
from resize import cut
from safe import foreign
SAFE=((256,256,256,255),(0,0,0,0))
def facets(k,box,layers):
    """solid rectangles with cut corners, back to front, as one DefineShape3 per call; box in twips"""
    from meters3 import WriteBits,signed
    out=[];put=lambda n,v:out.append(format(v&((1<<n)-1),f'0{n}b'));nb=len(bin(len(layers)))-2;put(4,nb);put(4,0)
    for i,(x0,y0,x1,y1,c,col) in enumerate(layers,1):
        T=lambda v:int(round(v*20));P=[(x0+c,y0),(x1-c,y0),(x1,y0+c),(x1,y1-c),(x1-c,y1),(x0+c,y1),(x0,y1-c),(x0,y0+c)];P=[(T(a),T(b)) for a,b in P]
        put(6,1|4 if i==1 else 1|4);w=max(signed(P[0][0]),signed(P[0][1]));put(5,w);put(w,P[0][0]);put(w,P[0][1]);put(nb,i)      # right-hand fill, clockwise
        for p,q in zip(P,P[1:]+P[:1]):
            dx,dy=q[0]-p[0],q[1]-p[1]
            if not dx and not dy:continue
            w=max(2,signed(dx),signed(dy));put(2,3);put(4,w-2)
            if dx and dy:put(1,1);put(w,dx);put(w,dy)
            else:put(1,0);put(1,int(dy!=0));put(w,dx or dy)
    put(6,0);z=''.join(out);z+='0'*(-len(z)%8);bits=WriteBits();bits.group(*box)
    return w16(k)+bits.done()+bytes([len(layers)])+b''.join(b'\0'+bytes(l[5])+b'\xff' for l in layers)+b'\0'+int(z,2).to_bytes(len(z)//8,'big')
def run(src,f):
    stem=f.rsplit('.',1)[0].replace('_lrg','');open('/work/core/_t%d.bin'%os.getpid(),'wb').write(src);M=pics.Movie('/work/core/_t%d.bin'%os.getpid());hd,ts=unpack(src);P=pics.picshapes(M);own=foreign(src);mine={k for k,v in P.items() if any(own(i) for i in v[0])};used=set(M.db)|{u16(b) for t,b,_ in ts if len(b)>1};ids=(i for i in range(50100,65000) if i not in used);st=dict(strip=0,cap=0,lamp=0,exotic=0);out=[]
    for t,b,h in ts:
        k=u16(b) if t in(2,22,32,83,39) else None
        if t in(2,22,32,83) and stem in('spaceshipinfomenu','spaceshipeditormenu_assetlibrary2'):
            box,fs,_=shape(t,b)
            if len(fs)==1 and fs[0][0]==0 and b[fs[0][1]+1:fs[0][1]+4]==b'\x64\xe1\xf3':
                a,j,e,c=fs[0];w,hh=(box[1]-box[0])/20,(box[3]-box[2])/20
                r=lossless(next(ids),arr=np.clip(cut('choice',round(w),round(hh)),0,255).round().astype(np.uint8));out+=[r[1],tag(t,b[:j]+image_fill(None,r[0],box)+b[e:])];st['strip']+=1;continue
        if stem=='spaceshipinfomenu' and k in LAMP.get(f,{}):
            box=shape(t,b)[0];x0,x1,y0,y1=[v/20 for v in box];lit=LAMP[f][k]
            col=((96,62,34),(255,250,238),(255,255,255),(206,186,156)) if lit else((70,46,28),(150,140,128),(178,168,154),(112,102,90))
            out.append(tag(32,facets(k,box,[(x0,y0,x1,y1,.5,col[0]),(x0+.75,y0+.75,x1-.75,y1-.75,.3,col[1]),(x0+1.2,y0+.9,x1-1.2,y0+1.7,.1,col[2]),(x0+1.2,y1-1.6,x1-1.2,y1-.8,.1,col[3])])));st['lamp']+=1;continue
        if t==39:
            q=[b[:4]];ch=False;at={}
            exotic=wide=None
            if b'Exotic\0' in b:
                R=[(obj(x,y)[0],obj(x,y)[3]) for x,y,_ in tags(b,4) if x in(26,70) and obj(x,y)[2]<20];R=[(shape(*M.db[i])[0],m or(1,1)) for i,m in R if i in M.db and M.db[i][0] in(2,22,32,83)]
                if R:exotic,wide=max(((r[1]-r[0])*m[0],(r[3]-r[2])*m[1]) for r,m in R)
            for a,v,hh in tags(b,4):
                if a in(26,70):
                    o=obj(a,v)
                    if o[0] is not None:at[o[2]]=o[0]
                    if stem in('spaceshipinfomenu','chargenmenu') and a==70 and v[1]&8 and v[4:16]==b'BasicButton\0' and o[4] and max(o[4][0][:3])<8:
                        q.append(tag(a,with_cx(a,v,lambda c:((256,256,256,min(255,c[0][3])),(0,0,0,0)))));st['cap']+=1;ch=True;continue
                    if stem=='spaceshipinfomenu' and o[4] and o[0] in GLOW.get(f,()) and k in GLOWHOST.get(f,()):
                        q.append(tag(a,with_cx(a,v,lambda c:((256,256,256,40),(0,0,0,0)))));ch=True;continue
                    if exotic and o[0] is not None and o[2]<20 and o[3] and o[3][0]>1.2 and M.db[o[0]][0]==39:
                        # the game scales a small header up here; ours is already drawn at full size
                        kb=[shape(*M.db[i])[0] for i in [obj(x,y)[0] for x,y,_ in tags(M.db[o[0]][1],4) if x in(26,70)] if i in P and i in mine]
                        if kb and (kb[0][1]-kb[0][0])*o[3][0]>1.15*exotic:
                            assert a==26 and v[0]&2;kb=kb[0];q.append(tag(26,v[:5]+mat(exotic/(kb[1]-kb[0]),wide/(kb[3]-kb[2]),round(o[3][4]*20),0)+v[matend(v):]));st['exotic']+=1;ch=True;continue
                q.append(hh+v)
            if ch:out.append(tag(39,b''.join(q)));continue
        out.append(h+b)
    return (pack(src,hd,out) if any(st.values()) else None),st
from tools22 import mat
def matend(v):
    _,e=matrix(v,5);return e
LAMP={};GLOW={};GLOWHOST={}
def tabs(D):
    """containers and trade: the names of the other inventories in the title are nearly black in the game, which is lost on dark leather"""
    for f in('containermenu.swf','containermenu_lrg.swf','bartermenu.swf','bartermenu_lrg.swf'):
        p=D+'/'+f
        if not os.path.exists(p):continue
        src=open(p,'rb').read();hd,ts=unpack(src);n=0;out=[]
        for t,b,h in ts:
            if t==37 and b'#1d282f' in b and(b'$CONTAINER' in b or b'$VENDOR' in b) and b.count(b'\x1d\x28\x2f\xff')==1:b=b.replace(b'\x1d\x28\x2f\xff',b'\x96\x82\x62\xff').replace(b'#1d282f',b'#968262');n+=1
            out.append(h+b)
        if n:open(p,'wb').write(pack(src,hd,out));print(f,'other tabs',n)
def lamps(D):
    """lit and unlit lamp shapes of the ship menu, by their use: 22 x 5 units, one picture"""
    for f in('spaceshipinfomenu.swf','spaceshipinfomenu_lrg.swf'):
        if not os.path.exists(D+'/'+f):LAMP[f]={};continue
        M=pics.Movie(D+'/'+f);P=pics.picshapes(M);L={k for k,v in P.items() if abs(v[2][1]-v[2][0]-22)<.2 and abs(v[2][3]-v[2][2]-5)<.2};W=pics.walk(M);lit=set()
        for k,rows in W.items():
            if len(rows)==2 and any(r['char'] in L for r in rows):
                other=[r['char'] for r in rows if r['char'] not in L]
                if other:lit|={r['char'] for r in rows if r['char'] in L};GLOW.setdefault(f,set()).update(other);GLOWHOST.setdefault(f,set()).add(k)
        LAMP[f]={k:k in lit for k in L};print(f,LAMP[f],GLOW.get(f),GLOWHOST.get(f))
if __name__=='__main__':
    D=sys.argv[1].rstrip('/');lamps(D);tabs(D)
    for f in sorted(os.listdir(D)):
        if not f.endswith(('.swf','.gfx')) or f.startswith('fonts'):continue
        r,st=run(open(D+'/'+f,'rb').read(),f)
        if r:open(D+'/'+f,'wb').write(r);print(f,st)
