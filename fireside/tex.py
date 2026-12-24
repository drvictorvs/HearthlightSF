import cairocffi as cairo, math, numpy as np, cv2, random
T=2*math.pi
def col(h,a=None):
    c=[int(h[i:i+2],16)/255 for i in(0,2,4)];return c if a is None else c+[a]
def surf(w,h,bg):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,w,h);c=cairo.Context(s);c.set_source_rgb(*col(bg));c.paint();c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND);return s,c
def arr(s):
    s.flush();return np.ndarray((s.get_height(),s.get_width(),4),'u1',bytes(s.get_data()))[:,:,:3].copy()
rng=np.random.default_rng(3)
def nz(h,w,s,seed=0):
    r=np.random.default_rng(seed);return cv2.resize(r.normal(0,1,(max(2,int(h/s)+2),max(2,int(w/s)+2))).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)
def fb(h,w,s,o=5,seed=0,g=.55):
    a=0;k=1
    for i in range(o):a=a+k*nz(h,w,max(1.01,s),seed*17+i);k*=g;s/=2
    return a
# ---------- Persian rug
def petal(c,x,y,a,l,w,h1,h2=None,h3=None):
    c.save();c.translate(x,y);c.rotate(a)
    for s,h in((1,h1),(.66,h2),(.34,h3)):
        if not h:continue
        c.move_to(0,0);c.curve_to(l*.25*s,-w*s,l*.75*s,-w*s*.9,l*s,0);c.curve_to(l*.75*s,w*s*.9,l*.25*s,w*s,0,0);c.set_source_rgb(*col(h));c.fill()
    c.restore()
def rosette(c,x,y,r,n,h,rot=0):
    for i in range(n):petal(c,x,y,rot+T*i/n,r,r*2.0/n,h[0],h[1],None)
    c.arc(x,y,r*.34,0,T);c.set_source_rgb(*col(h[2]));c.fill();c.arc(x,y,r*.17,0,T);c.set_source_rgb(*col(h[3]));c.fill()
def palmette(c,x,y,a,r,h):
    c.save();c.translate(x,y);c.rotate(a)
    for k in(-3,3,-2,2,-1,1,0):petal(c,-r*.25,0,k*.36,r*(1.15-.10*abs(k)),r*.24,h[0],h[1] if k%2==0 else h[2],None)
    petal(c,-r*.25,0,0,r*.55,r*.17,h[3],h[1]);c.arc(-r*.25,0,r*.17,0,T);c.set_source_rgb(*col(h[3]));c.fill();c.restore()
def vine(c,pts,h,w):
    c.move_to(*pts[0]);[c.line_to(*p) for p in pts[1:]];c.set_line_width(w);c.set_source_rgb(*col(h));c.stroke()
def spiral(c,x,y,r,a0,d,turn,h,w,leaf,fl):
    P=[];n=90
    for i in range(n+1):
        t=i/n;rr=r*(1-t)**.85+r*.10*t;a=a0+d*turn*T*t;P.append((x+rr*math.cos(a),y+rr*math.sin(a)))
    vine(c,P,h,w)
    for i in range(6,n-6,11):
        dx,dy=P[i+1][0]-P[i-1][0],P[i+1][1]-P[i-1][1];a=math.atan2(dy,dx)
        for s in(-1,1):petal(c,*P[i],a+s*.85,r*.20,r*.05,leaf[(i//11)%len(leaf)],None)
    rosette(c,x,y,r*.27,8,fl)
def rug():
    W,H=4200,2800;s,c=surf(W,H,'14182a');CR,NV,RD,GD,TL,DK='d8c39a','141a30','6d1418','b98a3e','2e5a5c','2a0d10'
    def band(m0,m1,h):c.rectangle(m0,m0,W-2*m0,H-2*m0);c.set_source_rgb(*col(h));c.fill();c.rectangle(m1,m1,W-2*m1,H-2*m1);c.set_source_rgb(*col(NV));c.fill()
    band(0,34,DK);band(34,44,GD);band(44,120,RD);band(120,130,CR);band(430,440,CR);band(440,520,RD);band(520,530,GD);
    c.rectangle(530,530,W-1060,H-1060);c.set_source_rgb(*col('641217'));c.fill()
    # guard stripes: one unbroken zigzag between two hairlines, nothing round
    for m in(82,480):
        for hor in(0,1):
            L=(H if hor else W)-2*m;n=2*int(L/104)
            for side in(m,(W if hor else H)-m):
                for h,wd,am in((DK,24,21),(GD,13,21),(CR,4,21)):
                    for k in range(n+1):
                        p=m+L*k/n;o=side+(am if k%2 else -am);P=(o,p) if hor else (p,o);c.line_to(*P) if k else c.move_to(*P)
                    c.set_line_join(cairo.LINE_JOIN_MITER);c.set_source_rgb(*col(h));c.set_line_width(wd);c.stroke()
    # main border: undulating vine with palmettes and rosettes
    m=280
    for hor in(0,1):
        L=(H if hor else W)-2*m;n=2*round(L/2/250)
        for side in(0,1):
            f=(lambda p,o,side=side:((m if not side else W-m)+(o if not side else -o),p)) if hor else (lambda p,o,side=side:(p,(m if not side else H-m)+(o if not side else -o)))
            pts=[f(m+L*i/600,62*math.sin(math.pi*n*i/600)) for i in range(601)]
            vine(c,pts,GD,9);vine(c,pts,'7d5a2a',3)
            for k in range(n):
                p=m+L*(k+.5)/n;o=62*(1 if k%2==0 else -1);x,y=f(p,-o*.55);a=(math.pi/2 if not hor else 0)*(1)+(0 if (o>0)==(side==0) else math.pi)
                a=(-math.pi/2 if hor==0 else math.pi)*(1 if (o>0)==(side==0) else -1)*1.0 if hor==0 else (math.pi if (o>0)==(side==0) else 0)
                palmette(c,x,y,a,96,[CR,RD,'9b3b2c',GD] if k%2 else [GD,NV if 0 else TL,'8c2a24',CR])
                for sg in(-1,1):
                    x2,y2=f(p+sg*L/n*.33,o*.62);petal(c,x2,y2,(math.pi/2 if hor else 0)+sg*.6,62,15,TL,CR)
            for k in range(1,n):
                x,y=f(m+L*k/n,0);rosette(c,x,y,46,8,[CR,'9b3b2c',NV,GD],k*.4)
    for x in(m,W-m):
        for y in(m,H-m):rosette(c,x,y,104,12,[CR,RD,NV,GD]);rosette(c,x,y,58,8,[GD,'8c2a24',NV,CR])
    # field: arabesques, mirrored four ways
    q,cq=surf(W//2,H//2,'641217');cx,cy=W/2,H/2
    r=random.Random(5);fl=[[CR,'9b3b2c',NV,GD],[GD,TL,DK,CR],['8fa39a',NV,RD,CR]]
    for (x,y,R_,a,d,t) in((cx-1180,cy-520,250,.3,1,1.25),(cx-760,cy-620,210,2.6,-1,1.2),(cx-1260,cy-110,200,4.6,1,1.2),(cx-860,cy-170,215,1.2,-1,1.3),(cx-420,cy-640,190,.6,1,1.2),(cx-1010,cy-350,120,2.2,1,1.0),(cx-590,cy-420,140,3.7,1,1.1),(cx-1420,cy-660,150,1.0,-1,1.1),(cx-1450,cy-320,130,5.2,1,1.1),(cx-120,cy-700,150,2.0,-1,1.1)):
        spiral(cq,x,y,R_,a,d,t,GD if int(x)%2 else '9c7a46',8,[TL,CR,'8c2a24'],fl[int(R_)%3])
    for (x,y,a,R_) in((cx-1000,cy-690,1.4,95),(cx-1090,cy-250,.4,85),(cx-640,cy-250,-.5,90),(cx-1390,cy-490,.9,80),(cx-560,cy-660,2.0,78)):palmette(cq,x,y,a,R_,[CR,NV,'9b3b2c',GD])
    Q=arr(q);F=np.zeros((H,W,3),'u1');F[:H//2,:W//2]=Q;F[:H//2,W//2:]=Q[:,::-1];F[H//2:]=F[:H//2][::-1]
    A=arr(s);A[532:H-532,532:W-532]=F[532:H-532,532:W-532]
    s=cairo.ImageSurface.create_for_data(bytearray(np.dstack([A,np.full((H,W),255,'u1')]).tobytes()),cairo.FORMAT_RGB24,W,H);c=cairo.Context(s)
    # medallion
    def star(R_,k,h,n=16):
        for i in range(361):
            a=T*i/360;rr=R_*(1+k*math.cos(n*a));p=(cx+1.45*rr*math.cos(a),cy+rr*math.sin(a));c.line_to(*p) if i else c.move_to(*p)
        c.close_path();c.set_source_rgb(*col(h));c.fill()
    for R_,h in((560,GD),(545,NV),(440,CR),(430,'7a1a1c'),(300,GD),(290,NV)):star(R_,.045,h)
    for i in range(16):
        a=T*i/16;palmette(c,cx+1.45*490*math.cos(a),cy+490*math.sin(a),a,58,[CR if i%2 else GD,'8c2a24',TL,GD])
        a=T*(i+.5)/16;rosette(c,cx+1.45*365*math.cos(a),cy+365*math.sin(a),40,8,fl[i%3])
    rosette(c,cx,cy,200,16,[CR,'9b3b2c',NV,GD]);rosette(c,cx,cy,110,12,[GD,TL,RD,CR])
    A=arr(s).astype('f4');A*=(1+.10*fb(H,W,300,4,1)+.05*np.repeat(rng.normal(0,1,(H//5+1,1)),5,0)[:H]+.07*nz(H,W,2.2,9))[...,None]*.92
    cv2.imwrite('rug.png',np.clip(A,0,255).astype('u1'));yy,xx=np.mgrid[:H,:W];b=.5+.22*np.sin(yy*math.pi/3.5)+.2*np.sin(xx*math.pi/4+(yy//7)*math.pi)+.12*nz(H,W,2,4);cv2.imwrite('rugb.png',np.clip(b*255,0,255).astype('u1'))
# ---------- star atlas
def page(right):
    W,H=1650,2150;s,c=surf(W,H,'d9c7a0');m=70;c.rectangle(m,m,W-2*m,H-2*m);c.set_source_rgb(*col('10141f'));c.fill();c.rectangle(m,m,W-2*m,H-2*m);c.clip();r=random.Random(3+right);cx,cy=W/2,H*.47;ink='c8b27e'
    if right:
        s.flush();yy,xx=np.mgrid[:H,:W].astype('f4');dx,dy=xx-cx,(yy-cy)*1.0;a=.5;u=dx*math.cos(a)+dy*math.sin(a);v=(-dx*math.sin(a)+dy*math.cos(a))/.46;R=np.hypot(u,v)+1;th=np.arctan2(v,u);n=fb(H,W,120,6,8)
        arm=np.clip(np.cos(2*(th-1.0*np.log(R/60)*2.1)+.5*n)*.5+.5,0,1)**2.2;d=np.exp(-R/260);g=(arm*d*(1+.55*n)*1.5+np.exp(-(R/70)**1.3)*2.6);g=np.maximum(g,0);w=np.clip(R/420,0,1)
        G=np.stack([g*(110+120*w),g*(170-20*w),g*(235-95*w)],2);st=(rng.random((H,W))>.9985)*rng.uniform(40,190,(H,W));G+=cv2.GaussianBlur(st.astype('f4'),(0,0),.9)[...,None]*2.2
        buf=np.ndarray((H,W,4),'u1',s.get_data());I=buf[m:H-m,m:W-m,:3].astype('f4')+G[m:H-m,m:W-m];buf[m:H-m,m:W-m,:3]=np.clip(I,0,255);s.mark_dirty()
    else:
        for i in range(900):
            x,y=r.uniform(m,W-m),r.uniform(m,H-m);c.arc(x,y,abs(r.gauss(0,1.5))+.5,0,T);c.set_source_rgba(*col('e8dcb8'),r.uniform(.25,.9));c.fill()
    c.set_source_rgb(*col(ink))
    for k in range(1,6):
        for e in(1,):c.save();c.translate(cx,cy);c.rotate(.5 if right else 0);c.scale(1,.46 if right else 1);c.arc(0,0,125*k+(20 if right else 0),0,T);c.restore();c.set_line_width(4.0 if k==5 else 2.2);c.stroke()
    if not right:
        c.arc(cx,cy,660,0,T);c.set_line_width(5);c.stroke()
        for i in range(24):a=T*i/24;c.move_to(cx+125*math.cos(a),cy+125*math.sin(a));c.line_to(cx+660*math.cos(a),cy+660*math.sin(a));c.set_line_width(1.3 if i%6 else 3);c.stroke()
        for i in range(180):a=T*i/180;l=26 if i%5==0 else 12;c.move_to(cx+626*math.cos(a),cy+626*math.sin(a));c.line_to(cx+(626+l)*math.cos(a),cy+(626+l)*math.sin(a));c.set_line_width(2);c.stroke()
        c.save();c.translate(cx+60,cy-40);c.rotate(.4);c.scale(1,.72);c.arc(0,0,520,0,T);c.restore();c.set_line_width(3);c.stroke()
        for k in range(17):
            a=r.uniform(0,T);d=r.uniform(120,560);x,y=cx+d*math.cos(a),cy+d*math.sin(a);P=[(x,y)]
            for j in range(r.randint(3,6)):a+=r.uniform(-1.2,1.2);l=r.uniform(45,110);x+=l*math.cos(a);y+=l*math.sin(a);P.append((x,y))
            P=[p for p in P if math.hypot(p[0]-cx,p[1]-cy)<600]
            if len(P)<2:continue
            c.move_to(*P[0]);[c.line_to(*p) for p in P[1:]];c.set_source_rgba(*col('a9c0c8'),.8);c.set_line_width(2.6);c.stroke()
            for p in P:c.arc(*p,r.uniform(4,8),0,T);c.set_source_rgb(*col('f4e8c4'));c.fill()
    # small notes and tables, only marks
    c.set_source_rgba(*col(ink),.85)
    for bx,by,bw,nl in((m+60,H-m-250,430,6),(W-m-500,H-m-250,430,6),(m+60,m+60,330,4)):
        for k in range(nl):
            x=bx;y=by+k*32
            while x<bx+bw*(1 if k<nl-1 else .6):l=r.uniform(14,60);c.move_to(x,y);c.line_to(min(x+l,bx+bw),y);c.set_line_width(5);c.stroke();x+=l+13
    c.rectangle(m+18,m+18,W-2*m-36,H-2*m-36);c.set_source_rgb(*col(ink));c.set_line_width(4);c.stroke();c.rectangle(m+30,m+30,W-2*m-60,H-2*m-60);c.set_line_width(1.6);c.stroke()
    A=arr(s).astype('f4');A*=(1+.06*fb(H,W,260,5,12+right))[...,None];cv2.imwrite('page%d.png'%right,np.clip(A,0,255).astype('u1'))
# ---------- lamp shade: colour of the glass and the lead between
def shade():
    W,H=6144,1536;s,c=surf(W,H,'d99a3c');n=16;p=W/n;r=random.Random(2)
    lead=cairo.ImageSurface(cairo.FORMAT_A8,W,H);l=cairo.Context(lead);l.set_line_cap(cairo.LINE_CAP_ROUND);l.set_line_join(cairo.LINE_JOIN_ROUND)
    amb=['e8b050','e0a344','e9b95e','dfa548','edc06c']
    def path(k,P):
        k.move_to(*P[0])
        for q in P[1:]:(k.line_to if len(q)==2 else k.curve_to)(*q)
    def piece(P,h,w=15):path(c,P);c.close_path();c.set_source_rgb(*col(h));c.fill();path(l,P);l.close_path();l.set_line_width(w);l.stroke()
    y0,y1,y2,y3,y4=H*.28,H*.52,H*.70,H*.86,H*.925
    for i in range(n):
        x=i*p;m=x+p/2
        piece([(x,0),(x+p,0),(x+p,y0),(x,y0)],r.choice(amb),18);piece([(x,y0),(x+p,y0),(x+p,y2),(x,y2)],r.choice(amb),18)
        piece([(x,y2),(x+p,y2),(x+p,y4),(x,y4)],'d99a3e');piece([(x,y4),(x+p,y4),(x+p,H),(x,H)],'d58f34' if i%2 else 'c87a28')
        # a leaded swag that rises to the middle of each panel
        piece([(x,y2),(x+p*.16,y2-H*.02,x+p*.36,y1+H*.10,m,y1),(x+p*.64,y1+H*.10,x+p*.84,y2-H*.02,x+p,y2),(x+p*.84,y2+H*.055,x+p*.66,y2-H*.055,m,y2-H*.075),(x+p*.34,y2-H*.055,x+p*.16,y2+H*.055,x,y2)],'b8431c')
        # the jewel of the band and its wings
        piece([(x,y2),(x+p*.20,y2+H*.06,x+p*.30,y2+H*.02,m-p*.15,(y2+y3)/2),(x+p*.30,y3-H*.01,x+p*.16,y3-H*.035,x,y3)],'9c2413')
        piece([(x+p,y2),(x+p*.80,y2+H*.06,x+p*.70,y2+H*.02,m+p*.15,(y2+y3)/2),(x+p*.70,y3-H*.01,x+p*.84,y3-H*.035,x+p,y3)],'9c2413')
        piece([(m,y2-H*.055),(m+p*.15,(y2+y3)/2),(m,y3+H*.030),(m-p*.15,(y2+y3)/2)],'4d6a2e' if i%2 else 'e9b44c')
    for y in(y0,y4):l.move_to(0,y);l.line_to(W,y);l.set_line_width(20);l.stroke()
    A=arr(s).astype('f4');n1=fb(H,W,300,5,31);n2=fb(H,W,60,4,33);A*=(1+.055*n1+.03*n2)[...,None];A[:,:,0]*=(1-.05*n1)
    lead.flush();L=np.ndarray((H,lead.get_stride()),'u1',bytes(lead.get_data()))[:,:W];cv2.imwrite('shade.png',np.clip(A,0,255).astype('u1'));cv2.imwrite('shade_lead.png',L)
# ---------- plaid throw
def plaid():
    W,H=1536,3072;xs=np.arange(W);ys=np.arange(H)
    def seq(n,per):
        o=np.zeros((n,3),'f4');b=[(0,.20,'7c1f1f'),(.20,.24,'e2d5b8'),(.24,.34,'7c1f1f'),(.34,.40,'2a2523'),(.40,.60,'d9c9a8'),(.60,.63,'7c1f1f'),(.63,.80,'d9c9a8'),(.80,.86,'2a2523'),(.86,.96,'7c1f1f'),(.96,1,'e2d5b8')];t=(np.arange(n)/per)%1
        for a,z,h in b:o[(t>=a)&(t<z)]=[v*255 for v in col(h)[::-1]]
        return o
    wx,wy=seq(W,512)[None],seq(H,512)[:,None];tw=(((xs[None]//4+ys[:,None]//4)%4)<2)[...,None];A=np.where(tw,wx,wy).astype('f4');A=cv2.GaussianBlur(A,(0,0),1.6);A*=(1+.10*nz(H,W,3,3)+.07*fb(H,W,120,4,5))[...,None];cv2.imwrite('plaid.png',np.clip(A,0,255).astype('u1'));cv2.imwrite('plaidb.png',np.clip(128+55*np.where(tw[...,0],1,-1)*.6+45*nz(H,W,2.5,8),0,255).astype('u1'))
# ---------- the picture on the wall: a world's edge and its moon
def world():
    W,H=1500,1100;yy,xx=np.mgrid[:H,:W].astype('f4');I=np.zeros((H,W,3),'f4')+np.array([10,7,5],'f4');st=(rng.random((H,W))>.9990)*rng.uniform(60,255,(H,W));I+=cv2.GaussianBlur(st.astype('f4'),(0,0),.8)[...,None]*2;neb=np.clip(fb(H,W,420,6,41)*.5,0,2);I+=neb[...,None]*np.array([26,12,9],'f4')
    cx,cy,R=1150,1650,1130;d=np.hypot(xx-cx,yy-cy);m=1/(1+np.exp((d-R)/1.3));nx,ny=(xx-cx)/R,(yy-cy)/R;nzv=np.sqrt(np.clip(1-nx**2-ny**2,0,1));li=np.clip(nx*-.55+ny*-.70+nzv*.32,0,1)
    f=fb(H,W,260,7,43);f2=fb(H,W,60,5,44);land=1/(1+np.exp(-(f+.25*f2-.15)*7));C=(1-land[...,None])*np.array([92,58,24],'f4')+land[...,None]*np.array([62,80,92],'f4')*(1+.25*f2[...,None]);cl=np.clip(fb(H,W,130,7,45)*.34-.02,0,.8)[...,None];C=C*(1-cl)+205*cl
    I=I*(1-m[...,None])+C*li[...,None]*1.35*m[...,None];at=np.exp(-np.abs(d-R)/26)*np.clip(nx*-.5-ny*.6+.35,0,1.2);I+=at[...,None]*np.array([230,160,80],'f4')
    d=np.hypot(xx-430,yy-330);R=118;m=1/(1+np.exp((d-R)/1.2));nx,ny=(xx-430)/R,(yy-330)/R;li=np.clip(nx*-.5+ny*-.5+np.sqrt(np.clip(1-nx**2-ny**2,0,1))*.55,0,1);I=I*(1-m[...,None])+(np.array([150,162,170],'f4')*(1+.20*fb(H,W,50,6,47)[...,None]))*li[...,None]*m[...,None];cv2.imwrite('world.png',np.clip(I,0,255).astype('u1'))
# ---------- the model ship's paint
def hull():
    W,H=3600,1800;s,c=surf(W,H,'d6cdb8');r=random.Random(12) # u nose to tail, v around (0 = top)
    for i in range(46):
        x=r.uniform(.12,1)*W;w=r.uniform(60,330);y=r.uniform(0,H);h=r.uniform(40,190);k=r.uniform(.93,1.04);q=[v*k for v in col('d6cdb8')];c.rectangle(x,y,w,h);c.set_source_rgb(*q);c.fill();c.rectangle(x,y,w,h);c.set_source_rgba(.20,.18,.15,.45);c.set_line_width(3);c.stroke()
    for x in(.16,.30,.47,.66,.80,.9):c.move_to(x*W,0);c.line_to(x*W,H);c.set_source_rgb(.13,.12,.11);c.set_line_width(7);c.stroke()
    for v in(.235,.765):
        c.rectangle(.17*W,(v-.030)*H,.62*W,.050*H);c.set_source_rgb(*col('9c2a20'));c.fill();c.rectangle(.17*W,(v+.032)*H,.62*W,.010*H);c.set_source_rgb(*col('2a2926'));c.fill()
        for k in range(3):c.rectangle((.40+.075*k)*W,(v-.095)*H,.040*W,.030*H);c.set_source_rgb(.05,.06,.07);c.fill()
    c.rectangle(0,0,.075*W,H);c.set_source_rgb(*col('2b2a29'));c.fill();c.rectangle(.075*W,0,.012*W,H);c.set_source_rgb(*col('9c2a20'));c.fill();c.rectangle(.9*W,0,.1*W,H);c.set_source_rgb(*col('55524c'));c.fill()
    for i in range(10):x=r.uniform(.2,.9)*W;y=r.uniform(0,H);c.rectangle(x,y,r.uniform(12,50),r.uniform(6,14));c.set_source_rgb(.18,.17,.16);c.fill()
    A=arr(s).astype('f4');f=fb(H,W,200,6,51);sc=np.clip(fb(H,W,26,4,53)-1.35,0,1);A*=(1-.06*np.clip(f,-1,1.5))[...,None];st=np.clip(cv2.resize(rng.normal(0,1,(H//6,20)).astype('f4'),(W,H))-.6,0,1);A*=(1-.05*st)[...,None];cv2.imwrite('hull.png',np.clip(A,0,255).astype('u1'))
def dial():
    s,c=surf(1000,1000,'d8c89c');c.translate(500,500)
    for r_,l in((470,8),(440,3),(330,3)):c.arc(0,0,r_,0,T);c.set_source_rgb(*col('2a1c10'));c.set_line_width(l);c.stroke()
    for i in range(72):a=T*i/72;l=60 if i%6==0 else 28;c.move_to(440*math.cos(a),440*math.sin(a));c.line_to((440-l)*math.cos(a),(440-l)*math.sin(a));c.set_line_width(9 if i%6==0 else 4);c.stroke()
    for i in range(8):
        a=T*i/8;R=300 if i%2==0 else 190
        for sg,h in((1,'2a1c10'),(-1,'8c2a24' if i%2==0 else 'a88a50')):b=a+sg*.35;c.move_to(0,0);c.line_to(R*math.cos(a),R*math.sin(a));c.line_to(70*math.cos(b),70*math.sin(b));c.close_path();c.set_source_rgb(*col(h));c.fill()
    A=arr(s).astype('f4');A*=(1+.07*fb(1000,1000,200,5,61))[...,None];cv2.imwrite('dial.png',np.clip(A,0,255).astype('u1'))
# ---------- lettering for the beam, as a depth map
def letters():
    from fontTools.ttLib import TTFont
    f=TTFont('package/files/cinzel-latin-600-normal.woff');f.flavor=None;f.save('cinzel.ttf')
    from PIL import Image,ImageDraw,ImageFont
    W,H=9400,760;im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);t='AMOR·ORDO·ET·PROGRESSUS';sz=520;F=ImageFont.truetype('cinzel.ttf',sz);sp=36
    w=sum(d.textlength(ch,font=F) for ch in t)+sp*(len(t)-1);x=(W-w)/2;print('text width',w)
    for ch in t:d.text((x,H/2+sz*.36),ch,font=F,fill=255,anchor='ls');x+=d.textlength(ch,font=F)+sp
    a=(np.array(im)>127).astype('u1');D=cv2.distanceTransform(a,cv2.DIST_L2,5);print('stroke half width',D.max());cv2.imwrite('letters.png',np.clip(D*8,0,255).astype('u1'))
for f in(rug,lambda:page(0),lambda:page(1),shade,plaid,world,hull,dial,letters):f()
I=[cv2.resize(cv2.imread(n),None,fx=q,fy=q,interpolation=cv2.INTER_AREA) for n,q in(('rug.png',.25),('page0.png',.325),('page1.png',.325))];h=699;I=[x[:h] for x in I];A=np.hstack(I);B=np.hstack([cv2.resize(cv2.imread(n),(w,400),interpolation=cv2.INTER_AREA) for n,w in(('shade.png',800),('plaid.png',200),('world.png',545),('hull.png',540),('dial.png',400))]);B=np.pad(B,((0,0),(0,max(0,A.shape[1]-B.shape[1])),(0,0)))[:,:A.shape[1]];L=cv2.resize(cv2.imread('letters.png'),(A.shape[1],int(760*A.shape[1]/9400)));cv2.imwrite('t.jpg',np.vstack([A,B,L]),[1,90])
