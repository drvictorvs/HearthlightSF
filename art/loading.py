"""The loading screen: a long leather tray with a card holder, and a turned dish for the coin."""
import sys
from forge import *;from ornament import *
TW,TH=1698,164                      # tray: stage x 158..1856, y 800..964
CARD=(658,23,824,118)               # parchment inside the tray
def tray(R=3):
    W,H=TW,TH;p=Piece(W,H,R,31);O=octagon(.6,.6,W-1.2,H-1.2,11);d,idx,run,ln=poly_field(p,O);vert=((idx==2)|(idx==6)).astype(np.float32)
    p.put(np.ones_like(d),hexl('12252e')*np.ones((1,1,3),np.float32),.55,0,.12);p.z+=-1.6;p.z+=(p.noise(30,3)-.5)*.25
    # walnut moulding between two brass strings, the same as on the HUD plate
    K=.90;e=d/K;fr=1-smooth(11.2,11.5,e)
    prof=profile(e,[(0,-2.6,0),(.35,.6,'l'),(.9,1.2,'q'),(1.7,1.2,'l'),(2.0,.5,'l'),(2.5,.7,'l'),(4.6,4.0,'q'),(6.2,3.9,'l'),(8.2,1.5,'o'),(8.5,.8,'l'),(8.8,.8,'l'),(9.7,1.9,'q'),(10.4,1.9,'l'),(11.3,.4,'c'),(11.8,-1.6,'c')])
    p.z=np.where(e<11.8,prof,p.z);p.wood(fr,vert,tint='46250f',ou=140,ov=520,relief=.05,contrast=1.5)
    p.brass(smooth(.5,.75,e)*(1-smooth(1.75,2.0,e))+smooth(8.35,8.55,e)*(1-smooth(11.2,11.5,e)),k=5,tint='d3ab66',rough=.22,wear=.14)
    # library card holder: stamped brass frame with an ear and a screw on each side
    x,y,w,h=CARD;b=5.2
    dc=np.minimum(np.minimum(p.x-(x-b),(x+w+b)-p.x),np.minimum(p.y-(y-b),(y+h+b)-p.y))
    ch=np.minimum(np.minimum(p.x-(x-b)+p.y-(y-b),(x+w+b)-p.x+p.y-(y-b)),np.minimum(p.x-(x-b)+(y+h+b)-p.y,(x+w+b)-p.x+(y+h+b)-p.y))/1.4142-2.2;dc=np.minimum(dc,ch)
    ear=np.full_like(d,-9.)
    for cx in(x-b-2.,x+w+b+2.):
        ear=np.maximum(ear,11.-np.hypot(p.x-cx,(p.y-(y+h/2))))
    lug=(ear>0)&(dc<=0);p.z=np.where(lug,profile(ear,[(0,-1.6,0),(.35,-.4,'l'),(1.1,.35,'q'),(9,.35,'l')]),p.z);p.brass(lug.astype(np.float32),k=5,ou=60,tint='cfa65f',rough=.27,wear=.25)
    fr2=(dc>0)&(dc<b);p.z=np.where(fr2,profile(dc,[(0,-1.4,0),(.3,.4,'l'),(1.4,1.7,'q'),(2.6,1.7,'l'),(3.6,.9,'o'),(4.4,.9,'l'),(5.2,-.8,'c')]),p.z);p.brass(fr2.astype(np.float32),k=5,ou=510,ov=30,tint='d3ab66',rough=.23,wear=.2)
    for sg,cx in((-1,x-b-6.4),(1,x+w+b+6.4)):       # slotted screws
        X=p.x-cx;Y=p.y-(y+h/2);r=np.hypot(X,Y);m=r<3.5;a=math.radians(24*sg+8);sl=np.abs(X*math.sin(a)+Y*math.cos(a))<.42
        p.z=np.where(m,.35+1.5*np.sqrt(np.clip(1-(r/3.6)**2,0,1))-(sl&(r<3.1))*.9,p.z);p.brass(m.astype(np.float32),k=6,ou=cx,tint='e0bb78',rough=.2,wear=.2)
    # the card: old manila stock, a shade darker towards its edges
    c=dc>=b;n=p.noise(60,1,4)-.5;f=p.noise(2.4,2,3)-.5;fib=p.noise(1.3,8,2,ax=.18,ay=1.)-.5;i=np.maximum(dc-b,0)
    col=hexl('a98c60')*np.exp(n*.30+f*.09+fib*.10)[...,None];col=col*(1-.42*np.exp(-i/3.2)-.16*np.exp(-i/16.))[...,None]
    p.put(c.astype(np.float32),col.astype(np.float32),.72,0,0.);p.z=np.where(c,-1.0+n*.25+f*.05,p.z)
    def ink(g):
        X,Y=x+w-64,y+h/2;compass(g,X,Y,30,1.0)
    t=p.mask(ink)*c;p.col=p.col*(1-.20*t[...,None])+hexl('6b4a26')*.20*t[...,None]
    p.ground=((e>11.9)&(dc<-1.2)&~lug).astype(np.float32)
    p.patina(r=1.5,amt=.95);p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);return p
def dish(R=4):
    W=188;p=Piece(W,W,R,9);c=94;X=p.x-c;Y=p.y-c;r=np.hypot(X,Y);th=np.arctan2(Y,X);lamp=np.exp(-(((X+28)/70)**2+((Y+42)/66)**2))
    p.put(np.ones_like(r),hexl('0f1d25')*(.55+.95*lamp)[...,None]*np.exp((p.noise(40,3)-.5)*.5)[...,None],.5,0,.25)
    def rose(g):g.translate(c,c);compass(g,0,0,40,1.6)
    p.gild(p.mask(rose),depth=-.12,worn=.45,tint='8d6c3a')
    l=(p.sample(tex('wood_color'),np.abs(th)/math.pi*94*8+300,r*5.5).mean(2)-.27)/.27;g_=np.clip(l*1.7,-1.2,1.4);m=((r>=74)&(r<91.6)).astype(np.float32)
    p.put(m,(hexl('46250f')*np.exp(g_*.50+(p.noise(60,6)-.5)*.6)[...,None]).astype(np.float32),.42,0,.7)
    e=93.4-r
    z=profile(e,[(0,-2.4,0),(.35,.6,'l'),(1.1,1.5,'q'),(1.8,1.5,'l'),(2.1,.7,'l'),(2.5,1.0,'l'),(5.4,4.4,'q'),(10.5,4.2,'l'),(15.2,1.4,'o'),(15.5,.6,'l'),(15.9,1.1,'l'),(17.4,2.3,'q'),(18.6,2.2,'l'),(20.2,.2,'o'),(21.6,-2.2,'c')])
    bowl=-2.2-2.6*np.sqrt(np.clip(1-(r/71.8)**2,0,1));p.z=np.where(e<21.6,z+g_*.02*m,bowl+p.z)
    p.brass((((e>.3)&(e<2.05))|((e>15.55)&(e<21.2))).astype(np.float32),k=5,rough=.21,tint='d3ab66',wear=.2)
    def marks(g):
        g.translate(c,c)
        for i in range(4):a=i*math.pi/2;star(g,83.6*math.cos(a),83.6*math.sin(a),4.0,.8)
    p.gild(p.mask(marks),depth=-.10,worn=.15)
    sh=np.exp(-np.maximum(71.8-r,0)/9.)*(r<71.8);p.col*=(1-.55*sh)[...,None]
    p.patina(r=1.5);p.alpha=np.clip((93.4-r)*R+.5,0,1).astype(np.float32);return p
def dress(o,p,sc):
    """the cloth of the menu panels, taken from the finished panel itself"""
    m=cv2.resize(p.ground,(o.shape[1],o.shape[0]),interpolation=cv2.INTER_AREA)[...,None];q=cv2.imread('out/m_panel.png',-1)[60:-60,60:-60,[2,1,0]];q=cv2.resize(q,None,fx=sc/2,fy=sc/2,interpolation=cv2.INTER_AREA).astype(np.float32)/255
    h,w=o.shape[:2];q=q[300:300+h];lo=cv2.GaussianBlur(q,(0,0),60);mean=q.mean((0,1));q=np.clip(q/np.maximum(lo,.01)*mean,0,1)
    while q.shape[1]<w:q=np.hstack([q,q[:,::-1]])
    q=q[:,:w];x=np.arange(w)[None,:]/w;k=(1.16-.34*np.clip(np.abs(x-.22)*1.1,0,1))[...,None]
    base=lin(o[...,:3]);sm=cv2.GaussianBlur(base*m,(0,0),26)/np.maximum(cv2.GaussianBlur(m,(0,0),26)[...,None],.02);occ=np.clip(base/np.maximum(sm,1e-4),.2,1.12)
    o=o.copy();o[...,:3]=o[...,:3]*(1-m)+srgb(np.clip(lin(q)*k*occ,0,1))*m;return o
if __name__=='__main__':
    spp=int(sys.argv[2]);R=float(sys.argv[3]) if len(sys.argv)>3 else 3
    if 't' in sys.argv[1]:p=tray(R);render(p,'out/ls_tray.png',scale=4/3,spp=spp,ssr=1.5,stage=(700,-60,900),post=lambda o:dress(o,p,4/3))
    if 'd' in sys.argv[1]:render(dish(),'out/ls_dish.png',scale=4/3,spp=spp,ssr=2)
