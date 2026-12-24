"""Letters let into their plates. The old hard shadow sat beside the word and took on any tint of the clip above it.
Now: tints multiply, and the letter gets a cut edge, and on clips a lit lower lip."""
from trace import *
import struct,math,re
PANELS={'loadpanel','mainmenu_loadpanel','savepanel','settingspanel','mainmenu_settingspanel','helppanel','installedcontentpanel','creationslibrarypanel','photogallerymenu','starbornselectpanel','mainmenu','bethesdanetlogin','planetinfocard','spaceshipiteminfocard','armorcraftingmenu','weaponscraftingmenu'}
SKIP={'mainpanel','mainmenu_mainpanel'}
def sh(col,alpha,deg,dist,inner=False,passes=1):
    assert not inner,'the game cannot draw this one, see filtids.py'
    fx=lambda v:struct.pack('<i',int(round(v*65536)));return b'\0'+bytes(col)+b'\xff'+fx(0)+fx(0)+fx(math.radians(deg))+fx(dist)+struct.pack('<H',int(round(alpha*256)))+bytes([(0x80 if inner else 0)|0x20|passes])
DBG=False
# Outer shadows only. An inner shadow (flag 0x80) needs effect 0x300800: the shader exists, but the game's own +2AC86A0 calls it
# unsupported, so no pipeline is ever found and the game dies at +29D1225. filtids.py knows which effects can be drawn.
LIGHT=b'\x02'+sh((18,6,2),.85,225,.80)+sh((190,122,70),.62,45,.75)
HEAD=b'\x02'+sh((18,6,2),.85,225,.80)+sh((214,178,150),.42,45,.75)
ROW=b'\x02'+sh((18,6,2),.58,225,.70)+sh((190,122,70),.45,45,.75)
# A bare text field takes ONE shadow: +32D0E50 pours the list into a single TextFilter, the first shadow wins, the rest and the
# inner flag are ignored. So it gets the cut edge alone, the main menu's own recipe. Only a clip can also show the lit lip.
ONE={LIGHT:b'\x01'+sh((26,10,3),.88,225,.95,passes=3),HEAD:b'\x01'+sh((26,10,3),.88,225,.95,passes=3),ROW:b'\x01'+sh((18,6,2),.62,225,.80)}
def colour(b):
    m=re.search(rb'color="#([0-9A-Fa-f]{6})"',b);i,_=txtpos(b);return tuple(bytes.fromhex(m.group(1).decode())) if m else tuple(b[i:i+3])
def recolour(b,c):
    i,_=txtpos(b);b=b[:i]+bytes(c)+b[i+3:];return re.sub(rb'color="#[0-9A-Fa-f]{6}"',b'color="#'+bytes(c).hex().encode()+b'"',b)
def hard(v):
    q=filters(v);return bool(q) and any(t==0 and 'blur 0.0' in show(t,x) for t,x in q[2])
def lum(c):return .3*c[0]+.59*c[1]+.11*c[2]
def add_filter(t,v,F):
    """a placement tag with this filter list, whatever it had"""
    if t==26:
        assert not v[0]&128;return 70,bytes([v[0],1])+v[1:]+F
    if v[1]&1:i,j,_=filters(v);return 70,v[:i]+F+v[j:]
    r,nm,d,m,c,mask,s,e=obj(70,v);i=e+(2 if v[0]&16 else 0)
    if v[0]&32:i=v.index(b'\0',i)+1
    if v[0]&64:i+=2
    return 70,bytes([v[0],v[1]|1])+v[2:i]+F+v[i:]
def run(src,f):
    stem=f.rsplit('.',1)[0].replace('_lrg','')
    if stem in SKIP:return None,{}
    hd,ts=unpack(src);p='/work/tmp/_i.swf';open(p,'wb').write(src);M=Movie(p);P=parents(M);inv={k:n for n,k in M.cls.items()};S,_,_=sites(M);T={}
    # (clip, depth) -> text id, for every placement that shows shadowed letters
    if stem in PANELS or stem in('hudmessagesmenu','commsrelaydevice'):
        for k,c,d,r,nm,tx,C in S:T[k,d]=(r,tx)
    heads=set();card=set()
    for k,(t,b) in M.db.items():
        if t!=39:continue
        lab=b'Epic\0' in b and b'Legendary\0' in b and b'Selected\0' not in b
        info=inv.get(k,'').startswith('ContinueInfo') or any(n=='ContinueInfo_mc' for _,n,_,_ in P.get(k,[]))
        if not(lab and stem not in('hudrolloveractivationwidget','monoclemenu') or info):continue
        todo=[k];seen=set()
        while todo:
            q=todo.pop()
            if q in seen:continue
            seen.add(q)
            for a,v,_ in tags(M.db[q][1],4):
                if a in(26,70):
                    r,n,d,m,c,*_=obj(a,v)
                    if r in M.db and M.db[r][0]==37 and (q,d) not in T:T[q,d]=(r,[r]);heads.add((q,d));card|={(q,d)} if lab else set()
                    elif r in M.db and M.db[r][0]==39 and len(todo)<40 and not(n or '').startswith('ResourceRarity'):todo.append(r)
    if not T:return None,{}
    # every depth above those letters, up to four clips away
    depths={};todo=[(k,d,tx,0) for (k,d),(r,tx) in T.items()];seen=set()
    while todo:
        k,d,tx,l=todo.pop();depths.setdefault((k,d),set()).update(tx)
        if (k,tx[0]) in seen or l>3:continue
        seen.add((k,tx[0]))
        for u,n,dd,c in P.get(k,[]):todo.append((u,dd,tx,l+1))
    newcol={};cx={};stat=collections.Counter();dark=set();multi=collections.Counter()
    def seq(k,d):
        for i,(a,v,_) in enumerate(tags(M.db[k][1],4)):
            if a in(26,70):
                o=obj(a,v)
                if o[2]==d:yield i,a,v,o
    plans=[]
    for (k,d),tx in depths.items():
        L=[(i,o[4],not v[0]&1) for i,a,v,o in seq(k,d)];addv=any(c and any(c[1][:3]) and c[0][:3]!=(256,)*3 for _,c,_ in L);plans.append((k,d,tx,L,addv))
        if addv:
            for x in tx:multi[x]+=1
    fin=lambda c,b:b if c is None else tuple(min(255,b[j]*c[0][j]/256+c[1][j]) for j in range(3))
    gone=lambda c:c is not None and c[0][3]==0 and c[1][3]==0
    for k,d,tx,L,addv in plans:
        if not addv:continue
        base={colour(M.db[x][1]) for x in tx};b0=sorted(base,key=lum)[-1];vis=[fin(c,b0) for i,c,new in L if (c is not None or new) and not gone(c)]
        top=tuple(max(1,int(round(max(q[j] for q in vis)))) for j in range(3))
        own=len(base)==1 and all(multi[x]==1 and len(P.get(x,[]))==1 for x in tx) and top!=b0
        # shapes in the same clip follow the letters' tint, so the letters' own colour may only change when they are alone
        if own and any(has_shape(M,o[0]) for _,_,_,o in seq(k,d) if o[0]):own=False
        ref=tuple(max(1,q) for q in (top if own else b0))
        if own:
            for x in tx:newcol[x]=top
        for i,c,new in L:
            if c is None and not(new and own):continue
            col=fin(c,b0);al=(c[0][3],c[1][3]) if c else (256,0);cx[k,d,i]=(tuple(int(round(256*col[j]/ref[j])) for j in range(3))+(al[0],),(0,0,0,al[1]));stat['tints']+=1
    for k,d,tx,L,addv in plans:
        b0=sorted({newcol.get(x,colour(M.db[x][1])) for x in tx},key=lum)[-1]
        if any(lum(fin(cx.get((k,d,i),c),b0))<100 for i,c,new in L if (c is not None or new) and not gone(c)):dark|=set(tx)
    out=[]
    for t,b,h in ts:
        k=u16(b) if len(b)>1 else -1
        if t==37 and k in newcol:b=recolour(b,newcol[k]);out.append(tag(37,b));stat['colours']+=1;continue
        if t==39 and any(q[0]==k for q in list(cx)+list(T)):
            sq=[b[:4]]
            for i,(a,v,hh) in enumerate(tags(b,4)):
                ch=False
                if a in(26,70):
                    o=obj(a,v);d=o[2]
                    if (k,d,i) in cx:v=bytes([v[0]|8])+v[1:o[6]]+cxform(*cx[k,d,i])+v[o[7]:];ch=True
                    if (k,d) in T and stem not in('hudmessagesmenu','commsrelaydevice'):
                        tx=T[k,d][1];F=ROW if set(tx)&dark or lum(newcol.get(tx[0],colour(M.db[tx[0]][1])))<100 else HEAD if (k,d) in card else LIGHT
                        if (k,d) in heads and o[0] is not None or a==70 and hard(v):a,v=add_filter(a,v,ONE[F] if M.db.get(T[k,d][0],(0,))[0]==37 else F);ch=True;stat['row' if F is ROW else 'plate']+=1
                sq.append(tag(a,v) if ch else hh+v)
            out.append(tag(39,b''.join(sq)));continue
        out.append(h+b)
    return (pack(src,hd,out) if stat else None),dict(stat)
def has_shape(M,k,d=0):
    t,b=M.db.get(k,(0,b''))
    if t in(2,22,32,83):return True
    return t==39 and d<6 and any(has_shape(M,obj(a,v)[0],d+1) for a,v,_ in tags(b,4) if a in(26,70) and obj(a,v)[0])
def pack(src,hd,out):
    from tint3 import pack as p;return p(src,hd,out)
if __name__=='__main__':
    N='new/Interface/'
    for f in sorted(os.listdir(N)):
        if not f.endswith(('.swf','.gfx')):continue
        s=open(('/work/tmp/c_' if os.path.exists('/work/tmp/c_'+f) else N)+f,'rb').read()
        try:r,st=run(s,f)
        except Exception as e:print('!!',f,repr(e)[:200]);continue
        if r:open('/work/tmp/i_'+f,'wb').write(r);print(f,st)
