"""The menus with the categories' signs as they were before sorticons.py, for the installer's choice: python3 flatsorts.py ORIGINAL DONE OUT
ORIGINAL: the folder with the menu's own files (the game's, or StarUI Inventory's), DONE: the finished ones. Only the signs, the clip that holds them and its tint
go back, so everything else is what it is in DONE. Needs no build."""
import sys,os,glob
sys.path[:0]=['/work/core/hl','/work/core/s1','/work/core','/work/art']
from iconsin import *
from cardicons import frames
from resize import prune
from rack import Mov
FLAT=(231,207,169)                                             # the tint of a sign in a row of Hearthlight's, where the original has a grey
def holder(M):
    K=[k for k,(t,b) in M.db.items() if t==39 and {'Weapons','Ammo','Notes','Resources','All'}<={l for l,_ in frames(M,k)}];assert len(K)==1,K;return K[0]
def classes(b):
    """[(character, class with its package)]"""
    i=2;L=[]
    for _ in range(u16(b)):c=u16(b,i);s,i=name(b,i+2);L.append((c,s))
    return L
def run(orig,done,out):
    O,D=Movie(orig),Movie(done);k=holder(O);assert holder(D)==k;S={c for _,c in frames(O,k)};assert S=={c for _,c in frames(D,k)} and len(S)==14
    raw={};src=open(done,'rb').read();hd,ts=unpack(src)
    for t,b,h in unpack(open(orig,'rb').read())[1]:
        if len(b)>1 and u16(b) in S|{k} and t in(2,22,32,83,39):raw[u16(b)]=h+b
    assert set(raw)==S|{k};cls=next(s for t,b,_ in unpack(open(orig,'rb').read())[1] if t==76 for c,s in classes(b) if c==k);r=[];n=0
    for t,b,h in ts:
        q=u16(b) if len(b)>1 else -1
        if q in raw and t in(2,22,32,83,39):r.append(raw[q]);continue
        if t==39 and q in O.db:                                # the places that painted the clip in one colour
            was=[obj(a,v) for a,v,_ in tags(O.db[q][1],4) if a in(26,70)];L=[b[:4]];i=0
            for a,v,hh in tags(b,4):
                if a in(26,70):
                    o=obj(a,v)
                    if o[0]==k:
                        w=[x for x in was if x[0]==k and x[1]==o[1]];assert len(w)==1,(q,w)
                        if w[0][4] and max(w[0][4][0][:3])==0:v=with_cx(a,v,lambda c,w=w:((0,0,0,min(256,w[0][4][0][3])),FLAT+(0,)));hh=tag(a,v)[:-len(v)];n+=1
                L.append(hh+v)
            b=b''.join(L);h=tag(39,b)[:-len(b)]
        if t==76:
            z=[w16(c)+(cls if c==k else s).encode()+b'\0' for c,s in classes(b)];b=w16(len(z))+b''.join(z);h=tag(76,b)[:-len(b)]
        r.append(h+b)
    open(out,'wb').write(pack(src,hd,r));M=Mov(out);open(out,'wb').write(prune(M.out()));return n
if __name__=='__main__':
    a,d,o=sys.argv[1:4];os.makedirs(o,exist_ok=True)
    for m in('inventorymenu','containermenu','bartermenu'):
        for x in('','_lrg'):f='/%s%s.swf'%(m,x);print(f[1:],run(a+f,d+f,o+f),'places',os.path.getsize(d+f)>>10,'->',os.path.getsize(o+f)>>10,'KB')
