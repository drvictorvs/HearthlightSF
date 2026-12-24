import sys
from forge import *;from ornament import *
from oak import *
W,H=328,124
K=.84   # frame width
def plate(R=4):
    p=Piece(W,H,R,2)
    O=octagon(.6,.6,W-1.2,H-1.2,11);d,idx,run,ln=poly_field(p,O)
    vert=((idx==2)|(idx==6)).astype(np.float32)
    # ground: goatskin panel, slightly domed
    d0=d;d=d/K;ln=ln/K;run=run/K
    p.leather(np.ones_like(d),tint='12252e',cell=1.3,depth=0.,gloss=.55,grain=0.)
    glow=np.exp(-(((p.x-96)/150)**2+((p.y-52)/62)**2));p.col*=(.78+.42*glow)[...,None]
    p.z+=.5*smooth(12,40,d0)-1.6
    # moulded walnut frame with brass strings
    fr=1-smooth(11.2,11.5,d)
    prof=profile(d,[(0,-2.6,0),(.35,.6,'l'),(.9,1.2,'q'),(1.7,1.2,'l'),(2.0,.5,'l'),(2.5,.7,'l'),(4.6,4.0,'q'),(6.2,3.9,'l'),(8.2,1.5,'o'),(8.5,.8,'l'),(8.8,.8,'l'),(9.7,1.9,'q'),(10.4,1.9,'l'),(11.3,.4,'c'),(11.8,-1.6,'c')])
    p.z=np.where(d<11.8,prof,p.z)
    p.wood(fr,vert,tint='46250f',ou=140,ov=520,relief=.05,contrast=1.5)
    strings=(smooth(.5,.75,d)*(1-smooth(1.75,2.0,d))+smooth(8.35,8.55,d)*(1-smooth(11.2,11.5,d)))
    p.brass(strings,k=5,tint='d3ab66',rough=.22,wear=.14)
    # mitre joints
    mit=np.zeros_like(d)
    for i,(ax,ay) in enumerate(O):
        (bx,by)=O[i-1];(cx,cy)=O[(i+1)%8];
        t1=np.array([bx-ax,by-ay]);t2=np.array([cx-ax,cy-ay]);t=t1/np.hypot(*t1)+t2/np.hypot(*t2);t/=np.hypot(*t)
        s=(p.x-ax)*t[0]+(p.y-ay)*t[1];q=np.abs(-(p.x-ax)*t[1]+(p.y-ay)*t[0]);mit=np.maximum(mit,(1-smooth(.05,.28,q))*(s>0)*(s<13))
    p.z-=mit*fr*.55*(1-strings)
    # gauge rail across the plate
    y0,y1=23.2,44.2;ins=smooth(8.4,8.7,d);dr=np.minimum(p.y-y0,y1-p.y);rail=smooth(0,.25,dr)*ins
    zr=profile(dr,[(0,-1.4,0),(.5,1.2,'l'),(1.2,1.7,'q'),(2.0,1.6,'l'),(2.4,1.0,'c'),(3.2,1.3,'l')])
    p.z=np.where((dr>0)&(d>8.6),zr,p.z)
    g=(rail>0.5).astype(np.float32);p.wood(g*smooth(1.9,2.1,dr),None,tint='371b0b',ou=900,ov=1210,relief=.12)
    p.brass(g*(1-smooth(1.9,2.1,dr)),k=5,ou=300,tint='d3ab66',rough=.24)
    # brass cradle around the tube
    dx=np.maximum(np.maximum(14-p.x,p.x-314),0);dy=np.maximum(np.maximum(27.5-p.y,p.y-39.5),0);q=np.sqrt(dx*dx+dy*dy)
    cr=(q<2.2)
    zc=profile(q,[(0,-2.6,0),(.25,-.2,'l'),(.8,1.9,'q'),(1.3,1.9,'l'),(2.2,.9,'o')]);p.z=np.where(cr&(q>0),zc,p.z);p.brass((cr&(q>0)).astype(np.float32),k=6,ou=77,tint='dab574',rough=.2)
    bed=(q<=0).astype(np.float32);yy=(p.y-33.5)/6;p.put(bed,hexl('1a1009')*np.exp((p.noise(9,8,2)-.5)*1.1)[...,None],.6,0,0);p.z=np.where(q<=0,-2.8-1.6*np.sqrt(np.clip(1-yy*yy,0,1)),p.z)
    # turned ferrules at both ends, with a star screw
    for cx,sg in((10.6,1),(W-10.6,-1)):
        fx=np.abs(p.x-cx);m=(fx<3.2)&(np.abs(p.y-33.5)<7.6);r=np.sqrt(np.clip(1-((p.y-33.5)/7.6)**2,0,1))
        rib=.35*np.cos((p.x-cx)*2.6)+.4*(fx>2.3);z=1.2+3.4*r+rib*r;p.z=np.where(m,z,p.z);p.brass(m.astype(np.float32),k=6,ou=cx*9,tint='dab574',rough=.19)
    # gold tooling
    def tool(g):
        g.set_line_width(.55)
        def ring(x,y,w,h,c):
            o=octagon(x,y,w,h,c);g.move_to(*o[0]);[g.line_to(*q) for q in o[1:]];g.close_path();g.stroke()
        pass
        # lower panel: double fillet with palmettes in the corners
        g.set_line_width(.7);y=48.4;a=12.0;b=11.6;c=4.2
        o=[(a,y),(W-a,y),(W-a,H-b-c),(W-a-c,H-b),(a+c,H-b),(a,H-b-c)];g.move_to(*o[0]);[g.line_to(*q) for q in o[1:]];g.close_path();g.stroke()
        yy=16.7
        compass(g,306.6,yy,5.6,.56)
    p.gild((p.mask(tool)*(d>12.2)*(1-(dr>-.3).astype(np.float32))).astype(np.float32),depth=-.30)
    p.ground=((d>11.9)&~(dr>-.4)).astype(np.float32)*(1-np.clip(p.mask(tool)*1.4,0,1))
    p.patina()
    p.alpha=np.clip(d0*R+.5,0,1).astype(np.float32)
    return p
def dress(o,p):
    """the cloth of the menu panels, taken from the finished panel itself"""
    m=cv2.resize(p.ground,(o.shape[1],o.shape[0]),interpolation=cv2.INTER_AREA)[...,None];P=cv2.imread('v232/out/m_panel.png',-1)[420:420+o.shape[0],300:300+o.shape[1],[2,1,0]].astype(np.float32)/255
    near=blur(m[...,0],5)[...,None];lo=cv2.GaussianBlur(P,(0,0),40);k=.86+.30*np.exp(-(((np.arange(o.shape[1])[None,:]-300)/420.)**2+((np.arange(o.shape[0])[:,None]-90)/150.)**2))[...,None]
    base=lin(o[...,:3]);sm=cv2.GaussianBlur(base*m,(0,0),26)/np.maximum(cv2.GaussianBlur(m,(0,0),26)[...,None],.02);occ=np.clip(base/np.maximum(sm,1e-4),.25,1.15)      # keeps the shade that the frame throws
    q=srgb(np.clip(lin(P/np.maximum(lo,.01)*lo.mean((0,1)))*k*occ,0,1));o=o.copy();o[...,:3]=o[...,:3]*(1-m)+q*m;return o
if __name__=='__main__':
    R=int(sys.argv[1]) if len(sys.argv)>1 else 4;spp=int(sys.argv[2]) if len(sys.argv)>2 else 48;p=plate(R)
    render(p,'out/plate.png',scale=2,spp=spp,zs=1.0,post=lambda o:dress(o,p))
