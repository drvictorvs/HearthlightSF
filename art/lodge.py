import sys
from forge import *;from ornament import *
from frame import sd_poly,OPEN,SW,SH
rg=np.random.default_rng(4)
INNER=octagon(29.5,29.5,SW-59,SH-59,34.0)
def ridge(peaks,rough,seed):
    """polyline through hand placed peaks and valleys, with a little broken rock between them"""
    r=np.random.default_rng(seed);pts=[tuple(p) for p in peaks]
    for k in range(4):
        q=[pts[0]]
        for a,b in zip(pts,pts[1:]):
            L=math.hypot(b[0]-a[0],b[1]-a[1])
            if L>9:t=.5+r.uniform(-.14,.14);q.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+r.uniform(-1,1)*L*rough))
            q.append(b)
        pts=q
    return pts
def layer(y_mean,amp,n,seed,rough=.05,hi=(),pad=80):
    r=np.random.default_rng(seed);xs=np.linspace(-pad,SW+pad,2*n+1)+r.uniform(-1,1,2*n+1)*SW/n*.16;pk=[]
    for i,x in enumerate(xs):
        up=i%2==1;h=y_mean+(-amp if up else amp*.35)*r.uniform(.45,1.15)
        for cx,w,d in hi:h+=d*math.exp(-((x-cx)/w)**2)*(1 if up else .45)
        pk.append((x,h))
    return pk
# far to near. tint of the sunlit plane, tint of the shaded plane
LAYERS=[
 dict(p=layer(842,50,11,21,hi=((1560,260,-46),(1180,120,-20),(250,240,8))),rough=.06,a='6b5231',b='3f2d19',rel=0.0),
 dict(p=layer(884,44,9,8,hi=((1330,260,-24),(500,150,-8))),rough=.055,a='4d4f3b',b='2b3229',rel=.9),
 dict(p=layer(934,40,8,33,hi=((980,200,-22),(1750,180,-20))),rough=.05,a='28444a',b='152b32',rel=1.9),
 dict(p=layer(986,34,7,45,hi=((330,220,-14),(1450,240,-8))),rough=.05,a='172f3a',b='0d1d26',rel=3.0)]
def fields(p):
    X,Y=p.x,p.y;lay=np.full(X.shape,-1,np.int32);lit=np.zeros_like(X);edge=np.full_like(X,1e3);joint=np.full_like(X,1e3);under=np.full_like(X,1e3)
    ys=Y[:,0];xs=X[0]
    for li,L in enumerate(LAYERS):
        pts=ridge(L['p'],L['rough'],100+li);px=np.array([q[0] for q in pts]);py=np.array([q[1] for q in pts]);top=np.interp(xs,px,py)[None];sl=np.gradient(np.interp(xs,px,py),xs)[None]
        D=(Y-top)/np.sqrt(1+np.minimum(sl*sl,2));inside=D>0
        # boundaries that run down from every peak (spine) and valley
        P=L['p'];r=np.random.default_rng(300+li);cols=[]
        for i,(x,y) in enumerate(P):
            up=i%2==1;dr=r.uniform(-.25,.55) if up else r.uniform(-.35,.15);t=ys-y;z=np.interp(t,np.arange(-20,420,16),np.cumsum(r.uniform(-1,1,28))*(3.4 if up else 2.2));cols.append(x+dr*np.maximum(t,0)+z*(t>0))
        # small secondary spurs
        for i,(x,y) in enumerate(P):
            if i%2==1:
                for s in(-1,1):
                    t=ys-y-r.uniform(5,22);cols.append(np.where(t>0,np.interp(ys,ys,cols[i])+s*(np.abs(t)*r.uniform(.42,.85)+2.2*np.sin(t*.13+s)*np.clip(t/20,0,1)),np.nan))
        C=np.stack(cols[:len(P)],1);C=np.sort(C,1);k=np.stack([np.searchsorted(C[j],xs) for j in range(len(ys))]);par=(k%2==1)     # right of a valley, left of a spine: faces the lamp
        dj=np.full_like(X,1e3)
        for c in range(C.shape[1]):dj=np.minimum(dj,np.abs(X-C[:,c:c+1]))
        S=np.stack(cols[len(P):],1);tog=np.zeros_like(X,bool)
        for c in range(0,S.shape[1],2):
            a,b=S[:,c:c+1],S[:,c+1:c+2];ok=~np.isnan(a);tg=ok&(X>a)&(X<b);tg2=(X>np.nan_to_num(a,nan=1e9))&(X<np.nan_to_num(b,nan=-1e9))
            tog^=tg2;dj=np.where(ok,np.minimum(dj,np.minimum(np.abs(X-np.nan_to_num(a,nan=1e6)),np.abs(X-np.nan_to_num(b,nan=1e6)))),dj)
        par=par^tog
        lay=np.where(inside,li,lay);lit=np.where(inside,par,lit);joint=np.where(inside,dj,joint);edge=np.where(D>-1.2,np.where(np.abs(D)<np.abs(edge),D,np.where(inside,D,edge)),edge);under=np.where(inside,D,under)
    return lay,lit.astype(np.float32),edge,joint
def pine(g,x,y,h,r):
    n=int(5+h/9);w=h*.19
    g.move_to(x,y-h)
    L=[];R=[]
    for i in range(1,n+1):
        t=i/n;yy=y-h+h*t*.94;ww=w*(t**.85)*(1+r.uniform(-.18,.18));L.append((x-ww,yy));L.append((x-ww*.45,yy-h/n*.25));ww=w*(t**.85)*(1+r.uniform(-.18,.18));R.append((x+ww,yy));R.append((x+ww*.45,yy-h/n*.25))
    for q in R:g.line_to(*q)
    g.line_to(x+h*.02,y-h*.06);g.line_to(x+h*.02,y);g.line_to(x-h*.02,y);g.line_to(x-h*.02,y-h*.06)
    for q in reversed(L):g.line_to(*q)
    g.close_path();g.fill()
SUN=(755,905)
def build(y0,h,R=2):
    p=window(0,y0,SW,h,R,3);X,Y=p.x,p.y;lay,lit,edge,joint=fields(p);sky=lay<0
    def grain(a,k,ou,ov):
        c,s=math.cos(a),math.sin(a);t=p.sample(tex('wood_color'),(X*c+Y*s)*k+ou,(-X*s+Y*c)*k*1.1+ov).mean(2);return np.clip((t-.27)/.27*1.9,-1.3,1.4)
    # night sky: blue-stained veneer, book matched, warm towards the sunrise
    q=np.floor(X/240);fl=np.where(q%2==0,X%240,240-X%240);gs=p.sample(tex('wood_color'),(Y+q*0)*2.6+400,fl*2.9+120).mean(2);gs=np.clip((gs-.27)/.27*1.7,-1.3,1.4)
    t=np.clip(Y/900,0,1)[...,None];c=hexl('0a141c')*(1-t)+hexl('16303a')*t
    r=np.hypot(X-SUN[0],(Y-SUN[1])*1.15);warm=np.exp(-(r/430)**1.5)[...,None];lampl=np.exp(-(((X-120)/620)**2+((Y-60)/520)**2))[...,None]
    c=c*(1-.55*warm)+hexl('5a3414')*.55*warm;c=c*(1-.35*lampl)+hexl('2e2013')*.35*lampl
    p.put(np.ones_like(X),(c*np.exp(gs*.42+(p.noise(300,3)-.5)*.5)[...,None]).astype(np.float32),.40,0,.35);p.z+=gs*.05
    # sunrise dial: fan of rays in two veneers, brass circles and graduations
    th=np.arctan2(SUN[1]-Y,X-SUN[0]);n=26;f=th/math.pi*n;ray=(np.floor(f)%2==0);rr=np.hypot(X-SUN[0],Y-SUN[1]);m=(sky&(rr<156)).astype(np.float32)
    gr=p.sample(tex('wood_color'),rr*3.2+90,(np.round(f+.5)*137+(f-np.floor(f))*rr*.12*3)).mean(2);gr=np.clip((gr-.27)/.27*1.7,-1.3,1.4)
    cc=np.where(ray[...,None],hexl('b07a34'),hexl('6e4117'))*np.exp(gr*.4-(rr/156)**2*.75)[...,None];p.put(m,cc.astype(np.float32),.36,0,.4)
    dray=np.abs(f-np.round(f))*math.pi/n*rr;p.z-=m*(1-smooth(.1,.5,dray))*.35;p.col*=(1-.55*m*(1-smooth(.25,.7,dray)))[...,None]
    def brass_sky(g):
        cx,cy=SUN;g.translate(0,0)
        for q,w in((157,1.7),(171,1.0),(252,1.35),(258,.6)):g.new_sub_path();g.set_line_width(w);g.arc(cx,cy,q,math.pi,2*math.pi);g.stroke()
        for i in range(0,91):
            a=math.pi+i*math.pi/90;L=10 if i%15==0 else 6 if i%5==0 else 3;g.set_line_width(1.1 if i%5==0 else .7);g.move_to(cx+173*math.cos(a),cy+173*math.sin(a));g.line_to(cx+(173+L)*math.cos(a),cy+(173+L)*math.sin(a));g.stroke()
        for i in range(1,12):
            a=math.pi+i*math.pi/12;x,y=cx+215*math.cos(a),cy+215*math.sin(a)
            if i==6:star(g,x,y-40,11,1.8);star(g,x,y-40,5.4,1.7,rot=math.pi/4)
            star(g,x,y,5.2 if i%2 else 7.5,1.0 if i%2 else 1.4)
        r=np.random.default_rng(12);pts=[]
        while len(pts)<150:
            x,y=r.uniform(50,SW-50),r.uniform(52,820)**1.0
            if math.hypot(x-cx,y-cy)<275 or(x<300 and 360<y<820):continue
            if all(math.hypot(x-a,y-b)>34 for a,b in pts):pts.append((x,y))
        for i,(x,y) in enumerate(pts):
            if i<9:star(g,x,y,7.4,1.05);star(g,x,y,3.4,1.0,rot=math.pi/4)
            elif i<34:star(g,x,y,4.0,.75)
            else:ball(g,x,y,r.uniform(.5,1.0))
        # two charted constellations, hair-thin lines
        g.set_line_width(.55)
        for ox,oy,sc,P in((1270,150,1.25,[(0,60),(46,30),(88,48),(140,20),(180,44),(236,10)]),(1560,300,1.1,[(0,0),(52,34),(40,92),(104,120),(150,82),(104,120),(120,176)]),(500,140,1.1,[(0,40),(60,0),(118,36),(176,14),(118,36),(130,98)])):
            Q=[(ox+a*sc,oy+b*sc) for a,b in P]
            for a,b in zip(Q,Q[1:]):
                L=math.hypot(b[0]-a[0],b[1]-a[1])
                if L<14:continue
                ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L;g.move_to(a[0]+ux*7,a[1]+uy*7);g.line_to(b[0]-ux*7,b[1]-uy*7);g.stroke()
            for i,(a,b) in enumerate(Q):star(g,a,b,5.6 if i%2 else 4.2,.9)
    bs=p.mask(brass_sky)*sky;p.gild(bs,depth=.10,worn=.18,tint='d2a862')
    # mountains
    for li,L in enumerate(LAYERS):
        ml=lay==li
        if not ml.any():continue
        ga=grain(.62,3.0,li*330,li*511);gb=grain(-.85,3.0,li*270+99,li*401+77);D=np.clip(edge,0,200)
        ca=hexl(L['a'])*np.exp(ga*.46+(p.noise(120,li+5)-.5)*.5)[...,None];cb=hexl(L['b'])*np.exp(gb*.46+(p.noise(120,li+9)-.5)*.5)[...,None]
        sun=np.exp(-((X-SUN[0])/430)**2)*np.exp(-np.maximum(edge,0)/60);cl=np.where(lit[...,None]>.5,ca,cb);cl=cl*(1+(.55 if li<2 else .25)*sun)[...,None]*np.array([1+.0,1,1],np.float32)
        cl=cl*(1-.32*smooth(20,170,D))[...,None]
        p.put(ml.astype(np.float32),cl.astype(np.float32),.38,0,.45);p.z=np.where(ml,L['rel']+1.1*np.sqrt(np.clip(1-(1-np.clip(D/2.6,0,1))**2,0,1))+np.where(lit>.5,.06*ga,.06*gb)-.45*(1-smooth(.1,.6,joint)),p.z)
        p.col*=(1-.6*ml*(1-smooth(.2,.75,joint)))[...,None]
        # shadow each sheet throws on the one behind is left to the light; brass string on the ridge
        p.brass((ml&(edge<1.35)).astype(np.float32),k=4,ou=li*100,tint=('d2a862','c89c58','b98d4c','a67d42')[li],rough=.24)
    # ebonised foreground with pines and a lit A-frame
    def trees(g):
        r=np.random.default_rng(6)
        g.move_to(-5,SH+5);g.line_to(-5,1016)
        for x in range(0,SW+41,40):g.line_to(x,1020+8*math.sin(x*.006+1)+5*math.sin(x*.017))
        g.line_to(SW+5,SH+5);g.close_path();g.fill()
        for i in range(120):
            x=r.uniform(0,SW);dens=.55+.45*math.sin(x*.0052+.6)
            if r.random()>dens or 1405<x<1530:continue
            pine(g,x,1026+8*math.sin(x*.006+1)+5*math.sin(x*.017),r.uniform(26,72)*(.75+.5*dens),r)
    fg=p.mask(trees)
    if fg.max()>0:
        gg=grain(1.45,3.0,700,300);p.put(fg,(hexl('0c1012')*np.exp(gg*.5)[...,None]).astype(np.float32),.33,0,.5);d=blur(fg,1.1*R);p.z=p.z*(1-fg)+fg*(4.2+1.6*smooth(.45,1,d)+gg*.04)
        rim=np.clip(fg-p.mask(lambda g:(g.translate(.9,1.1),trees(g))),0,1);p.brass(rim*.85,k=4,tint='9a753e',rough=.28)
    def house(g,part):
        X0,Y0=1467,1030
        if part=='body':
            for P in([(X0-46,Y0),(X0-4,Y0-66),(X0+4,Y0-66),(X0+46,Y0)],[(X0+20,Y0),(X0+34,Y0-38),(X0+40,Y0-38),(X0+72,Y0)]):
                g.move_to(*P[0]);[g.line_to(*q) for q in P[1:]];g.close_path();g.fill()
        elif part=='win':
            for a,b,c,d in((-30,-3,-14,-36),(-12,-3,-1,-36),(1,-3,12,-36)):g.rectangle(X0+a,Y0+d,b-b+c-a,-d-4);g.fill()
            g.move_to(X0-13,Y0-39);g.line_to(X0-1,Y0-57);g.line_to(X0-1,Y0-39);g.close_path();g.fill();g.move_to(X0+13,Y0-39);g.line_to(X0+1,Y0-57);g.line_to(X0+1,Y0-39);g.close_path();g.fill();g.rectangle(X0+14,Y0-22,13,18);g.fill();g.rectangle(X0+38,Y0-20,16,15);g.fill()
    b=p.mask(lambda g:house(g,'body'))
    if b.max()>0:
        gg=grain(0,3.4,200,900);p.put(b,(hexl('3a1f0e')*np.exp(gg*.6)[...,None]).astype(np.float32),.35,0,.5);p.z=np.where(b>.5,6.6+gg*.05,p.z)
        rim=np.clip(b-p.mask(lambda g:(g.translate(0,2.6),house(g,'body'))),0,1);p.brass(rim,k=4,tint='c89c58',rough=.24)
        wn=p.mask(lambda g:house(g,'win'))*np.minimum.reduce([p.mask(lambda g,a=a,c=c:(g.translate(a,c),house(g,'body'))) for a,c in((2.6,0),(-2.6,0),(0,3.0))]);p.put(wn,hexl('ffc46a')*np.ones((1,1,3),np.float32),.3,0,.6);p.glow=wn
    p.patina(r=1.4,amt=.5,edge=.35)
    # engraved line that follows all four chamfers, and the shadow of the frame
    s=sd_poly(p,INNER);so=sd_poly(p,OPEN);ln=(np.abs(s)<.6).astype(np.float32);gap=(np.abs(np.abs(X-960)-505)<7)|(np.abs(np.abs(Y-540)-196)<7)
    st=p.mask(lambda g:[star(g,960+a*505,29.5 if b<0 else SH-29.5,4.6,.8) for a in(-1,1) for b in(-1,1)]+[star(g,29.5 if a<0 else SW-29.5,540+b*196,4.6,.8) for a in(-1,1) for b in(-1,1)])
    p.gild(np.maximum(ln*(~gap),st),depth=0,worn=.1,tint='c69d5a');p.col*=(.30+.70*smooth(-2,26,so))[...,None]
    p.col*=(1-.30*smooth(500,1150,np.hypot((X-960)*.8,(Y-560)*1.15)))[...,None];return unshift(p)
def tile(i,spp,R=2,scale=2,ssr=1):
    H=(0,290,560,800,1080);a,b=H[i],H[i+1];y0=max(0,a-10);y1=min(SH,b+10);p=build(y0,y1-y0,R);gl=getattr(p,'glow',None)
    render(p,f'out/lodge{i}.png',scale=scale,spp=spp,ssr=ssr,stage=(960,-(540-y0),2300),exposure=.80)
    im=cv2.imread(f'out/lodge{i}.png',-1);cv2.imwrite(f'out/lodge{i}.png',im[int((a-y0)*scale):int((b-y0)*scale)])
    if gl is not None:cv2.imwrite(f'out/lodge_glow{i}.png',(cv2.resize(gl,(int(SW*scale),int((y1-y0)*scale)),interpolation=cv2.INTER_AREA)*255).astype(np.uint8)[int((a-y0)*scale):int((b-y0)*scale)])
if __name__=='__main__':
    if sys.argv[1]=='draft':
        for i in map(int,sys.argv[2]):tile(i,int(sys.argv[3]),1,1,1)
    else:
        for i in map(int,sys.argv[2]):tile(i,int(sys.argv[3]))
