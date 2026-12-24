"""Item headers: every rarity on real wood. Stained veneer in the rarity colour, its stars let in as enamel and gold."""
from panels3 import *
from swfdraw import Movie,draw as sdraw
import cairocffi as cairo
RAR={'73ccdf':'Rare','9a7bff':'Epic','d1b5ff':'Epic','eec162':'Legendary','3e707b':'Rare','51468b':'Epic','7b622b':'Legendary'}
DYE={'Rare':((25,62,69),(150,226,240),.80),'Epic':((56,41,85),(196,168,255),.80),'Legendary':((94,64,20),(250,212,122),.72),'Exotic':((38,58,87),(206,232,255),.80)}
PLAIN={'d8c298','0d3a4f','d8b782','897a6a','ffda99','b2c290','8fc8c8','c8b560','c4b59a'}
def star_path(g,x,y,r):
    g.move_to(x,y-r)
    for dx,dy in((1,0),(0,1),(-1,0),(0,-1)):
        px,py=g.get_current_point();q=.13*r;ex,ey=x+dx*r,y+dy*r;mx,my=x+(q if (px-x)+(ex-x)>0 else -q),y+(q if (py-y)+(ey-y)>0 else -q);g.curve_to(px+(mx-px)*.8,py+(my-py)*.8,ex+(mx-ex)*.8,ey+(my-ey)*.8,ex,ey)
    g.close_path()
def cover(w,h,sc,fn,K=4):
    W,H=int(round(w*sc)),int(round(h*sc));s=cairo.ImageSurface(cairo.FORMAT_A8,W*K,H*K);g=cairo.Context(s);g.scale(sc*K,sc*K);g.set_source_rgba(1,1,1,1);fn(g);a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H*K,s.get_stride())[:,:W*K].astype(np.float32)/255;return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
def stain(w,h,rar=None,stars=(),alpha=None):
    """BGRA plate. The dye keeps the figure of the wood, the gold trim stays gold."""
    o=cut('plate',w,h).astype(np.float32);H,W=o.shape[:2];sc=W/w
    if rar:
        dye,lit,k=DYE[rar];y,x=np.mgrid[0:H,0:W].astype(np.float32);d=np.minimum(np.minimum(x,W-1-x),np.minimum(y,H-1-y))/sc;rgb=o[...,:3];L=rgb.mean(2,keepdims=True);m=np.median(L[int(H*.25):int(H*.75)]);f=np.clip((d-4.6)/.8,0,1)[...,None]*k
        c=np.array(dye[::-1],np.float32)
        if rar=='Exotic':t=(np.clip((x/W-.35)/.65,0,1)**1.3)[...,None];c=c*(1-t)+np.array((78,64,120),np.float32)*t
        lamp=(1.22-.42*np.clip(np.hypot((x/W-.30)*1.0,(y/H-.15)*.55),0,1))[...,None];v=c*np.power(np.maximum(L,1)/m,1.25)*lamp;o[...,:3]=rgb*(1-f)+v*f
    if len(stars):
        dye,lit,k=DYE[rar];q=.62*sc;sh=lambda a,dx,dy:cv2.warpAffine(a,np.float32([[1,0,dx],[0,1,dy]]),(W,H))
        def body(g):[(star_path(g,x,y,r),g.fill()) for x,y,r in stars]
        def core(g):[(star_path(g,x,y,r*.52),g.fill()) for x,y,r in stars]
        b=cover(w,h,sc,body);e=cover(w,h,sc,core);rgb=o[...,:3]
        dk=np.clip(sh(b,-q,-q)-b,0,1)[...,None]*.85;rgb=rgb*(1-dk)+np.array((4,8,16),np.float32)*dk;lp=np.clip(sh(b,q,q)-b,0,1)[...,None]*.55;rgb=rgb*(1-lp)+np.array(lit[::-1],np.float32)*.75*lp
        y=np.mgrid[0:H,0:W][0].astype(np.float32);x_=np.mgrid[0:H,0:W][1];D=np.stack([np.hypot(x_-a*sc,y-b_*sc) for a,b_,_ in stars]);cy=np.array([b_*sc for _,b_,_ in stars],np.float32)[D.argmin(0)];r_=stars[0][2]*sc;t=np.clip((y-cy)/(2.0*r_)+.5,0,1)[...,None];gold=np.array((150,214,246),np.float32)*(1-t)+np.array((58,122,178),np.float32)*t
        rgb=rgb*(1-b[...,None])+gold*b[...,None];en=np.array(lit[::-1],np.float32)*(1.05-.45*t);rgb=rgb*(1-e[...,None])+np.clip(en,0,255)*e[...,None];o[...,:3]=rgb
    return np.clip(o,0,255).round().astype(np.uint8)
def star_spots(M,k,box):
    """where the game's own stars sit: centres and radii in the shape's coordinates"""
    x0,x1,y0,y1=[v/20 for v in box];K=4;s=cairo.ImageSurface(cairo.FORMAT_ARGB32,int((x1-x0)*K),int((y1-y0)*K));g=cairo.Context(s);g.set_source_rgb(0,0,0);g.paint();g.scale(K,K);g.translate(-x0,-y0);sdraw(M,g,k,frame=1)
    a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(s.get_height(),s.get_width(),4)[...,:3].astype(np.float32);bg=np.median(a.reshape(-1,3),0);d=(np.abs(a-bg).max(2)>40).astype(np.uint8);d[:8]=d[-8:]=0;d[:,:8]=d[:,-8:]=0
    n,lb,st,ce=cv2.connectedComponentsWithStats(d,connectivity=8);return [((st[i,0]+st[i,2]/2)/K,(st[i,1]+st[i,3]/2)/K,max(st[i,2],st[i,3])/2/K) for i in range(1,n) if st[i,2]>30]
EXO=('c7e6fe',)
def headers(src,f):
    """swap the flat header plates (and the ones that were plain colour at rest) for wood"""
    hd,ts=unpack(src);sy,rf,ms=symbols(ts);db={u16(b):(t,b) for t,b,_ in ts if t in(2,22,32,83,39)};hosts={}
    for k,(t,b) in db.items():
        if t==39 and b'Epic\0' in b and b'Legendary\0' in b and b'Selected\0' not in b:
            lab='';fr=1
            for a,v,_ in tags(b,4):
                if a==43:lab=name(v,0)[0]
                if a in(26,70):
                    q,n,d,m,c,*_=obj(a,v)
                    if q in db:hosts.setdefault(q,(k,lab,d,m))
    used={u16(b) for t,b,_ in ts if len(b)>1}|set(rf)|set(sy);nid=max([7000]+[q+1 for q in used if 7000<=q<60000]);M=None;rep={};n=0;pre={}
    def bitmap(arr):
        nonlocal nid
        assert nid not in used;ref,raw=lossless(nid,arr=arr);nid+=1;return ref,raw
    for k,(par,lab,d,m) in hosts.items():
        t,b=db[k]
        if lab=='Exotic' and t==39:
            # the drifting nebula: one veneer that runs from blue to rose, stars included
            star=[q for q,(p2,l2,*_ ) in hosts.items() if p2==par and l2=='Exotic' and db[q][0] in(2,22,32,83)]
            base=[q for q,(p2,l2,*_ ) in hosts.items() if p2==par and l2=='Normal' and db[q][0] in(2,22,32,83)]
            if not star or not base:continue
            M=M or Movie_of(src);bx=[v for v in rect(db[base[0]][1],2)[0]];w,h=(bx[1]-bx[0])/20,(bx[3]-bx[2])/20;sb=rect(db[star[0]][1],2)[0];sp=[(x+sb[0]/20-bx[0]/20,y+sb[2]/20-bx[2]/20,q) for x,y,q in star_spots(M,star[0],sb)]
            ref,raw=bitmap(stain(w,h,'Exotic',sp));sid=nid;nid+=1;assert sid not in used
            fr=sum(1 for a,_,_ in tags(b,4) if a==1);rep[k]=[raw,box_shape(sid,ref,bx[0]/20,bx[2]/20,w,h),tag(39,b[:4]+placement(sid,1)+tag(1,b'')*fr+tag(0,b''))]
            c=rect(db[star[0]][1],2)[0];rep[star[0]]=[clear_box(star[0],c)];n+=2;continue
        if t==39:continue
        box,fs,_=shape(t,b);w,h=(box[1]-box[0])/20,(box[3]-box[2])/20
        if not fs or not(350<=w<=1300 and 26<=h<=150 and w/h>3):continue
        q=fs[0]
        if q[0]!=0:continue
        rgb=b[q[3][0]:q[3][0]+3].hex();rar=RAR.get(rgb)
        if not rar and (rgb not in PLAIN or lab not in('Normal','')):continue
        if not rar and h<60:continue                      # the pick-up bar at rest already has its own plate
        if rar:M=M or Movie_of(src)
        sp=star_spots(M,k,box) if rar and len(b)>60 and h>60 else []
        ref,raw=bitmap(stain(min(w,1100),h,rar,[(x*min(w,1100)/w,y,z) for x,y,z in sp]));rep[k]=[raw,box_shape(k,ref,box[0]/20,box[2]/20,w,h)];n+=1
    if not rep:return None,0
    out=[]
    for t,b,h in ts:
        k=u16(b) if len(b)>1 else -1
        if k in rep and t in(2,22,32,83,39):out+=rep.pop(k)
        else:out.append(h+b)
    assert not rep;return pack(src,hd,out),n
def Movie_of(src):
    p='/work/tmp/_m.swf';open(p,'wb').write(src);return Movie(p)
def clear_box(k,c):
    """an invisible stand-in with the same bounds"""
    x0,x1,y0,y1=c;bits=WriteBits();bits.group(x0,x1,y0,y1);e=WriteBits();e.num(4,1);e.num(4,0);w,h=x1-x0,y1-y0;n=max(signed(x0),signed(y0),1);e.num(1,0);e.bits+='00101';e.bits+=format(n,'05b');e.num(n,x0);e.num(n,y0);e.bits+='1'
    for v,vert in((w,0),(h,1),(-w,0),(-h,1)):m=max(2,signed(v));e.bits+='11'+format(m-2,'04b')+'0'+str(vert);e.num(m,v)
    e.bits+='000000';return tag(32,w16(k)+bits.done()+b'\x01\x00'+bytes((0,0,0,0))+b'\0'+e.done())
# ---- StarUI paints the whole header in one flat colour; let the plate through instead
def scripts(src,f):
    from dis3 import avm
    hd,ts=unpack(src);out=[];n=0
    for t,b,h in ts:
        if t==82 and (b'InvCardReplacer' in b or b'HudCardFix' in b or b'ItemCardFixerBench' in b):
            A=avm.ABC(b);buf=bytearray(b)
            for cls,nm in(('InvCardReplacer','SetItemData'),('HudCardFix','fixColors'),('ItemCardFixerBench','fixColors')):
                for m,p,l,st,ex in A.find(cls,nm):n+=noflood(A,buf,p,l,cls)
            out.append(tag(82,bytes(buf)));continue
        out.append(h+b)
    return (pack(src,hd,out),n) if n else (None,0)
def noflood(A,buf,p,l,cls):
    from dis3 import dis
    D=dis(A,p,l);tx=[':'.join(map(str,d[1:])) for d in D];at=[d[0] for d in D]+[l];N=0
    if cls!='ItemCardFixerBench':
        # "if not rated: header untinted, else flood it": always take the first branch
        for i in range(len(D)-1):
            if tx[i]=='not' and tx[i+1].startswith('jmp0x12') and (tx[i-1]=='getprop:uRarity' or tx[i-1]=='L1'):
                a,b=at[i+1],at[i+2];assert b-a==4 and buf[p+a]==0x12;buf[p+a:p+b]=b'\x29\x02\x02\x02';N+=1
        assert N==1,(cls,N)
        if cls=='HudCardFix':          # it also fades the plate afterwards
            i=[j for j in range(len(tx)) if tx[j]=='setprop:alpha'];assert len(i)==1;i=i[0];j=i
            while tx[j]!='getprop:numChildren':j-=1
            j-=1;assert tx[j]=='L2',tx[j-2:i+1];buf[p+at[j]:p+at[i+1]]=b'\x02'*(at[i+1]-at[j]);N+=1
    else:
        # crafting benches: drop the two colour products, keep the neutral one
        i=0
        while i<len(tx):
            if tx[i]=='L2' and tx[i+1]=='getlex:StarfieldData' and tx[i+2] in('callprop:getRarityColorsVanilla:0','callprop:getRarityColors:0'):
                j=i
                while tx[j]!='callvoid:concat:1':j+=1
                buf[p+at[i]:p+at[j+1]]=b'\x02'*(at[j+1]-at[i]);N+=1;i=j
            i+=1
        assert N==4,N
    return N
if __name__=='__main__':
    for f in('invitemcard.swf','inventorymenu.swf','hudrolloveractivationwidget.gfx','armorcraftingmenu.swf','fanfaremenu.swf','invitemcard_lrg.swf'):
        s=open('new/Interface/'+f,'rb').read();a,n=headers(s,f);b,m=scripts(a or s,f);print(f,'plates',n,'script',m)
        if b or a:open('/work/tmp/c_'+f,'wb').write(b or a)
