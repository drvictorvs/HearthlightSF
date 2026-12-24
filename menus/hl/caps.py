"""Key caps drawn as one planar map of solid facets: turned brass rim, walnut dish, dark translucent bed.
No bitmaps, so the nine-slice grid on the outline clip stays on ground the game itself uses."""
import sys,math;sys.path.insert(0,'/work/core/s1')
from tools22 import *
LIGHT=(-.46,-.66,.60)
def shade(o,s,base,amb,dif,spec,pw):
    n=math.sqrt(s*s+1);nx,ny,nz=o[0]*s/n,o[1]*s/n,1/n;l=max(0,nx*LIGHT[0]+ny*LIGHT[1]+nz*LIGHT[2])
    hx,hy,hz=LIGHT[0],LIGHT[1],LIGHT[2]+1;m=math.sqrt(hx*hx+hy*hy+hz*hz);h=max(0,(nx*hx+ny*hy+nz*hz)/m)**pw
    return tuple(int(max(0,min(255,c*(amb+dif*l)+w*spec*h))) for c,w in zip(base,(255,240,205)))
def rings(kind):
    """(depth in px, slope or None, base colour, alpha) from the outside in"""
    R=[(0,None,(12,7,4),120),(.45,None,(40,24,12),235)];brass=(203,154,82)
    # torus: rises, crests, falls
    a,b,N=.75,3.25,8
    for i in range(N):t=(i+.5)/N*2-1;R.append((a+(b-a)*i/N,-t/math.sqrt(max(.08,1-t*t))*1.0,brass,255))
    R.append((b,None,(22,12,6),250))
    if kind=='dark':
        for i in range(5):t=(i+.5)/5;R.append((b+.55+2.3*i/5,-(1-t)*.95,(92,52,28),235))
        R.append((b+2.85,None,(182,136,74),175));R.append((b+3.3,None,(24,14,9),158))
    else:
        for i in range(5):t=(i+.5)/5;R.append((b+.55+2.0*i/5,(1-t)*.9,(236,212,168),255))
        R.append((b+2.55,None,(243,222,182),255))
    return R
def cap(t,b,kind='dark',flat_bounds=None):
    (l,r,u,d),pos=rect(b,2);W,H=r-l,d-u;cut0=min(100,H*.14);R=rings(kind);V=[]
    k8=math.tan(math.pi/8)
    for depth,*_ in R:
        i=round(depth*20);c=max(8,round(cut0-i*(2-math.sqrt(2))));L,Q,U,D=l+i,r-i,u+i,d-i
        V.append([(L+c,U),(Q-c,U),(Q,U+c),(Q,D-c),(Q-c,D),(L+c,D),(L,D-c),(L,U+c)])
    ON=[(0,-1),(.7071,-.7071),(1,0),(.7071,.7071),(0,1),(-.7071,.7071),(-1,0),(-.7071,-.7071)]
    styles=[];ix={}
    def st(c):
        if c not in ix:styles.append(c);ix[c]=len(styles)
        return ix[c]
    S=[]
    for q,(depth,s,base,al) in enumerate(R):
        if s is None:S.append([st(base+(al,))]*8)
        else:
            br=base[0]>190 and al==255 and kind=='dark' or depth<3.2
            S.append([st(shade(ON[j],s,base,.30 if br else .42,.95 if br else .85,.85 if br else .10,14 if br else 8)+(al,)) for j in range(8)])
    assert len(styles)<=250
    e=WriteBits();nb=len(bin(len(styles)))-2;e.num if 0 else None
    out=[];put=lambda n,v:out.append(format(v&((1<<n)-1),f'0{n}b'))
    put(4,nb);put(4,0);cur=[None,None,None]
    def line(p,q,f0,f1):
        if f0==f1:return
        ch0=f0!=cur[1];ch1=f1!=cur[2];mv=p!=cur[0]
        if ch0 or ch1 or mv:
            put(6,(4 if ch1 else 0)|(2 if ch0 else 0)|(1 if mv else 0))
            if mv:
                n=max(signed(p[0]),signed(p[1]));put(5,n);put(n,p[0]);put(n,p[1])
            if ch0:put(nb,f0)
            if ch1:put(nb,f1)
        dx,dy=q[0]-p[0],q[1]-p[1];n=max(2,signed(dx),signed(dy));put(2,3);put(4,n-2)
        if dx and dy:put(1,1);put(n,dx);put(n,dy)
        else:put(1,0);put(1,int(dy!=0));put(n,dx or dy)
        cur[:]=[q,f0,f1]
    for q in range(len(R)):
        for j in range(8):line(V[q][j],V[q][(j+1)%8],S[q-1][j] if q else 0,S[q][j])     # clockwise: inside on the right
    for q in range(len(R)-1):
        for j in range(8):line(V[q][j],V[q+1][j],S[q][j],S[q][j-1])                      # inwards: edge j on the left
    put(6,0);s=''.join(out);s+='0'*(-len(s)%8);edges=int(s,2).to_bytes(len(s)//8,'big')
    fills=(bytes([len(styles)]) if len(styles)<255 else b'')+b''.join(b'\0'+bytes(c) for c in styles)+b'\0'
    if t==83:return 83,b[:pos]+b[2:pos]+b'\0'+fills+edges
    return 32,b[:pos]+fills+edges
def is_cap(t,b):
    if t not in(2,22,32,83):return False
    x=shape(t,b)[0];return abs(x[1]-x[0]-1480)<14 and abs(x[3]-x[2]-720)<14
def label_colour(path):pass
