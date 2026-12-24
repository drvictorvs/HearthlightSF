"""Last build step: only combinations the game has a pipeline for (Starfield 1.16.244, technique 0xAB, 88 keys).
A picture without a tint has no pipeline when it is drawn instanced under a mask, and any picture under a mask in 3D
is only safe untinted and alone. So: tint every picture by 255/256 in 2D menus, and draw the controller's hold rings,
which sit under masks in the 3D ship HUD, as solid facets. Also: glass sliders keep their colours on selected rows."""
import sys,os,math,itertools; sys.path[:0]=['/work/core','/work/hl','/work/core/s1']
import pics,numpy as np,cv2,zlib
from movie import *
from meters3 import with_cx,signed,WriteBits
from tint3 import pack
HUD3D='spaceshiphudmenu shieldthrottlecomponent powerallocationcomponent targetpanel shiphudquickcontainer shiphudshared hailcomponent gravjumpcomponent gravjumpcomponentstarborn playerhudcomponents'.split()
RINGS='buttonclips spaceshiphudmenu shieldthrottlecomponent shiphudquickcontainer'.split()
SLIDERS={'mainmenu_settingspanel':'Slider_mc','settingspanel':'Slider_mc','photomodemenu':'Slider_mc','chargenmenu':'Slider_mc'}
SAFE=((256,256,256,255),(0,0,0,0));OURS=9000
from lowids import ALL,bitmaps                                                 # every picture in the game's own archive
def foreign(raw):
    B=bitmaps(raw);return lambda i:i>=OURS or B.get(i) not in ALL              # a low number does not make it the game's
stem=lambda f:f.rsplit('.',1)[0].replace('_lrg','')
def lossless(b):
    assert b[2]==5;w,h=u16(b,3),u16(b,5);a=np.frombuffer(zlib.decompress(b[7:]),np.uint8).reshape(h,w,4).astype(np.float32)
    al=a[...,:1];return np.concatenate([np.where(al>0,a[...,1:]*255/np.maximum(al,1),0),al],-1)          # straight RGBA
def ring(M,k):
    """a picture of half or all of a ring, rebuilt from small solid facets"""
    t,b=M.db[k];box,fs,_=shape(t,b);f=[x for x in fs if x[0]>=64 and u16(b,x[1]+1)!=65535];assert len(f)==1
    a,j,e,c=f[0];im=lossless(M.db[u16(b,j+1)][1]);(sx,sy,r0,r1,tx,ty),_m=matrix(b,j+3);sx/=20;sy/=20;H,W=im.shape[:2]
    x0,x1,y0,y1=[v/20 for v in box];full=y1-y0>25;top=not full and k in ring.top
    cx=(x0+x1)/2;cy=(y0+y1)/2 if full else(y1 if top else y0);R=(x1-x0)/2
    at=lambda x,y:im[min(H-1,max(0,int((y-ty)/sy))),min(W-1,max(0,int((x-tx)/sx)))]
    # where the ring begins, along a few spokes
    sp=[(math.cos(q),math.sin(q)*(-1 if top else 1)) for q in np.linspace(.2,math.pi-.2,23)]
    prof=[np.mean([at(cx+r*u,cy+r*v)[3] for u,v in sp]) for r in np.arange(R-6,R+.01,.1)];on=[i for i,v in enumerate(prof) if v>110];ri,ro=R-6+on[0]*.1,R-6+on[-1]*.1
    N=72 if full else 36;L=6;S=math.tau if full else math.pi;s0=0 if full else(math.pi if top else 0)
    P=lambda i,q:(cx+(ri+(ro-ri)*i/L)*math.cos(s0+S*q/N),cy+(ri+(ro-ri)*i/L)*math.sin(s0+S*q/N))
    C={}
    for i in range(L):
        for q in range(N):
            z=[at(cx+(ri+(ro-ri)*(i+u)/L)*math.cos(s0+S*(q+w)/N),cy+(ri+(ro-ri)*(i+u)/L)*math.sin(s0+S*(q+w)/N)) for u in(.2,.5,.8) for w in(.2,.5,.8)];z=[p for p in z if p[3]>60] or z
            C[i,q]=np.mean(z,0)[:3]
    K=list(C);X=np.array([C[z] for z in K],np.float32);n=min(120,len(np.unique(X.round(),axis=0)));cv2.setRNGSeed(1);_,lab,cen=cv2.kmeans(X,n,None,(3,30,.2),1,cv2.KMEANS_PP_CENTERS)
    ST=[tuple(int(v) for v in z.round()) for z in cen];F={z:int(l)+1 for z,l in zip(K,lab.ravel())};tw=lambda p:(int(round(p[0]*20)),int(round(p[1]*20)))
    nb=len(bin(len(ST)))-2;out=[];put=lambda n_,v:out.append(format(v&((1<<n_)-1),f'0{n_}b'));put(4,nb);put(4,0);cur=[None,None,None]
    def line(p,q,f0,f1):
        if f0==f1 or p==q:return
        a_,b_,mv=f0!=cur[1],f1!=cur[2],p!=cur[0]
        if a_ or b_ or mv:
            put(6,(4 if b_ else 0)|(2 if a_ else 0)|(1 if mv else 0))
            if mv:w=max(signed(p[0]),signed(p[1]));put(5,w);put(w,p[0]);put(w,p[1])
            if a_:put(nb,f0)
            if b_:put(nb,f1)
        dx,dy=q[0]-p[0],q[1]-p[1];w=max(2,signed(dx),signed(dy));put(2,3);put(4,w-2)
        if dx and dy:put(1,1);put(w,dx);put(w,dy)
        else:put(1,0);put(1,int(dy!=0));put(w,dx or dy)
        cur[:]=[q,f0,f1]
    g=lambda i,q:F.get((i,q%N if full else q),0)
    for i in range(L+1):
        for q in range(N):line(tw(P(i,q)),tw(P(i,q+1)),g(i,q),g(i-1,q))
    for i in range(L):
        for q in range(N if full else N+1):line(tw(P(i,q)),tw(P(i+1,q)),g(i,q-1),g(i,q))
    put(6,0);z=''.join(out);z+='0'*(-len(z)%8);bits=WriteBits();bits.group(*box)
    return w16(k)+bits.done()+bytes([len(ST)])+b''.join(b'\0'+bytes(c)+b'\xff' for c in ST)+b'\0'+int(z,2).to_bytes(len(z)//8,'big')
def rings(M):
    P=pics.picshapes(M);W=pics.walk(M);par={}
    for k,rows in W.items():
        for r in rows:par.setdefault(r['char'],[]).append((k,r))
    masked=set()
    for s,(ids,fl,box,t) in P.items():
        if ids[0]<OURS or abs(box[1]-box[0]-30)>.5:continue
        if any(r['masked'] for k,r in par.get(s,[])):masked.add(s)
    hosts={k for s in masked for k,_ in par[s]}                                    # the full ring of the same clips goes along
    for k in hosts:
        for r in W[k]:
            for q in W.get(r['char'],[]) :
                if q['char'] in P and P[q['char']][0][0]>=OURS and abs(P[q['char']][2][1]-P[q['char']][2][0]-30)<.5:masked.add(q['char'])
            if r['char'] in P and P[r['char']][0][0]>=OURS and abs(P[r['char']][2][1]-P[r['char']][2][0]-30)<.5:masked.add(r['char'])
    ring.top={s for s in masked if abs(P[s][2][3]-P[s][2][2]-15)<.6 and half_top(M,s)}
    return masked
def half_top(M,k):
    t,b=M.db[k];box,fs,_=shape(t,b);a,j,e,c=[x for x in fs if x[0]>=64 and u16(b,x[1]+1)!=65535][0];im=lossless(M.db[u16(b,j+1)][1]);(sx,sy,r0,r1,tx,ty),_m=matrix(b,j+3);sx/=20;sy/=20
    y0,y1=box[2]/20,box[3]/20;xm=(box[0]+box[1])/40;at=lambda y:im[min(im.shape[0]-1,max(0,int((y-ty)/sy))),min(im.shape[1]-1,max(0,int((xm-tx)/sx)))][3]
    return max(at(y0+d) for d in(.8,1.2,1.6))>max(at(y1-d) for d in(.8,1.2,1.6))
def run(src,f):
    from io import BytesIO
    open('/work/core/_safe%d.bin'%os.getpid(),'wb').write(src);M=pics.Movie('/work/core/_safe%d.bin'%os.getpid());hd,ts=unpack(src);own=foreign(src);P={k for k,v in pics.picshapes(M).items() if any(own(i) for i in v[0])};s=stem(f);st=dict(tint=0,rings=0,slider=0);rep={}
    if s in RINGS:
        for k in rings(M):rep[k]=ring(M,k);P.discard(k);st['rings']+=1
    # clips that hold one of our glass tubes next to a strip the script moves
    W=pics.walk(M);glass={k for k,rows in W.items() if any(r['char'] in P for r in rows) and any(r['name']=='Fill_mc' for r in rows)} if s in SLIDERS else set()
    out=[]
    for t,b,h in ts:
        k=u16(b) if t in(2,22,32,83,39) else None
        if k in rep:out.append(tag(32,rep[k]));continue
        if t in(26,70) and s not in HUD3D:                                       # placed straight on the stage
            o=obj(t,b)
            if o[0] in P and pics.ident(o[4]):out.append(tag(t,with_cx(t,b,lambda c:SAFE)));st['tint']+=1;continue
        if t!=39:out.append(h+b);continue
        q=[b[:4]];at={};ch=False
        for a,v,hh in tags(b,4):
            if a in(26,70):
                o=obj(a,v);d=o[2]
                if o[0] is not None:at[d]=o[0]
                n=v
                if at.get(d) in P and s not in HUD3D:
                    if o[4] is None and o[0] is not None or o[4] is not None and pics.ident(o[4]):n=with_cx(a,v,lambda c:SAFE);st['tint']+=1
                elif at.get(d) in glass and o[4] is not None and max(o[4][0][:3])<=8 and o[4][0][3]>0:
                    add=o[4][1][:3];dim=add in((135,111,86),);both=min(add)>150
                    m=(150,140,130) if dim else(176,160,142) if both else(256,256,256);n=with_cx(a,v,lambda c:((*m,o[4][0][3]),(0,0,0,0)));st['slider']+=1
                if n!=v:q.append(tag(a,n));ch=True;continue
            elif a in(5,28):at.pop(u16(v,2) if a==5 else u16(v),None)
            q.append(hh+v)
        out.append(tag(39,b''.join(q)) if ch else h+b)
    return (pack(src,hd,out) if any(st.values()) else None),st
if __name__=='__main__':
    D,O=sys.argv[1:3];os.makedirs(O,exist_ok=True);tot={}
    for f in sys.argv[3:] or sorted(os.listdir(D)):
        if not f.endswith(('.swf','.gfx')) or f.startswith('fonts'):continue
        r,st=run(open(D+'/'+f,'rb').read(),f)
        if r:open(O+'/'+f,'wb').write(r);tot[f]=st
    print(len(tot),'files',{k:sum(v[k] for v in tot.values()) for k in('tint','rings','slider')});print({f:v for f,v in tot.items() if v['rings'] or v['slider']})
