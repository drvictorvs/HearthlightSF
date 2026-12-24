import sys
from forge import *;from ornament import *
def boost(R=5):
    W,H=328,30;p=Piece(W,H,R,5)
    P=[(12.6,.5),(W-12.6,.5),(W-.6,15),(W-12.6,29.5),(12.6,29.5),(.6,15)];d,idx,run,ln=poly_field(p,P)
    p.wood(np.ones_like(d),((idx==2)|(idx==5)).astype(np.float32)*0,tint='3d1f0c',ou=333,ov=1710,relief=.12)
    z=profile(d,[(0,-2.2,0),(.3,.4,'l'),(.8,1.1,'q'),(1.25,1.1,'l'),(1.5,.5,'l'),(1.8,.8,'l'),(2.7,1.5,'q'),(3.6,.8,'q'),(4.4,.5,'l')])
    ends=smooth(14,13.2,np.minimum(p.x,W-p.x));p.z=np.where(d<4.4,p.z+z,p.z+.5+ends*1.5*smooth(4.4,9,d))
    p.brass(smooth(.4,.6,d)*(1-smooth(1.25,1.45,d))+smooth(1.8,1.95,d)*(1-smooth(3.45,3.6,d)),k=5,rough=.23)
    dx=np.maximum(np.maximum(14-p.x,p.x-314),0);dy=np.maximum(np.maximum(5-p.y,p.y-25),0);q=np.sqrt(dx*dx+dy*dy)
    lip=(q>0)&(q<1.35);p.z=np.where(lip,profile(q,[(0,-2,0),(.2,.2,'l'),(.7,1.9,'q'),(1.35,.8,'o')]),p.z);p.brass(lip.astype(np.float32),k=6,ou=70,tint='dab574',rough=.2)
    yy=(p.y-15)/10;bed=(q<=0).astype(np.float32);p.put(bed,hexl('0d1215')*np.ones((1,1,3),np.float32),.6);p.z=np.where(q<=0,-2.4-2.4*np.sqrt(np.clip(1-yy*yy,0,1)),p.z)
    for cx in(8.9,W-8.9):   # jewelled boss with a compass star
        r=np.hypot(p.x-cx,p.y-15);m=r<4.5
        p.z=np.where(m,profile(r,[(0,2.3,0),(2.9,1.9,'l'),(3.1,1.5,'l'),(3.2,2.4,'l'),(3.8,2.8,'q'),(4.5,.9,'q')]),p.z)
        p.brass(((r>3.05)&m).astype(np.float32),k=6,ou=cx,tint='dab574',rough=.19);p.put((r<=3.05).astype(np.float32),hexl('17303b')*np.ones((1,1,3),np.float32),.14,0,1.)
        s=p.mask(lambda g:star(g,cx,15,2.95,.62));p.brass(s,tint='f0d49a',rough=.18);p.z+=s*.5
        for s_ in(-1,1):
            lf=p.mask(lambda g:[leaf(g,cx-.2*(1 if cx<99 else -1),15+s_*4.9,(-.25 if cx<99 else math.pi+.25)*(-s_ if cx<99 else s_),4.6,.85)]);p.gild(lf*(d>3.7),depth=-.18,worn=.2)
    p.patina(r=1.1);p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);return p
def watch(R=4):
    W=224;p=Piece(W,W,R,9);c=112;X=p.x-c;Y=p.y-c;r=np.hypot(X,Y);th=np.arctan2(Y,X)
    # engine-turned face under deep teal enamel
    face=(r<97).astype(np.float32);ray=blur(np.tile(np.random.default_rng(5).normal(0,1,720).astype(np.float32),(3,1)),3)[1];ray=ray/ray.std();ray=np.interp((th+math.pi)/(2*math.pi)*720,np.arange(-1,721),np.r_[ray[-1],ray,ray[0]]).astype(np.float32);sun=np.cos(2*(th+math.radians(128)))
    lamp=np.exp(-(((X+34)/86)**2+((Y+52)/80)**2))
    p.put(face,hexl('16323d')*(.50+1.25*lamp)[...,None]*np.exp((p.noise(60,3)-.5)*.3+.05*ray+.20*sun)[...,None],.38,.45,.8)
    # gilt arabesque on the upper half, between tick ring and lip
    def arab(g):
        g.translate(c,c)
        compass(g,0,-79.6,8.2,.72)
        g.set_line_width(.75)
        for q in(69.4,89.8):g.new_sub_path();g.arc(0,0,q,math.pi*1.02,math.pi*1.98);g.stroke()
    # vine bent around the arc
    def strip(g):
        for s in(1,-1):
            g.save();g.translate(130,10);g.scale(s,1);vine(g,13,106,0,3.0,30,.8);g.restore()
    c2=cairo.ImageSurface(cairo.FORMAT_A8,260*8,20*8);g2=cairo.Context(c2);g2.scale(8,8);g2.set_source_rgba(1,1,1,1);strip(g2)
    im=np.frombuffer(bytes(c2.get_data()),np.uint8).reshape(160,c2.get_stride())[:,:2080].astype(np.float32)/255;im=cv2.GaussianBlur(im,(0,0),1.2)
    uu=(th+math.pi/2)*79.5+130;vv_=79.5-r+10;warp=cv2.remap(im,(uu*8).astype(np.float32),(vv_*8).astype(np.float32),cv2.INTER_LINEAR,borderValue=0)
    p.gild(p.mask(arab)*(Y<-9),depth=.12,worn=.25)
    # walnut bezel
    p.wood(((r>=97.2)&(r<110.3)).astype(np.float32),None,tint='43230e',ou=500,ov=60,relief=.0)
    # grain follows the turning of the bezel
    q=Piece.__new__(Piece);u=(th/math.pi*112*4.6)%2047;v=(r*4.6*1.2)
    l=(p.sample(tex('wood_color'),np.abs(th)/math.pi*112*8+300,r*5.5).mean(2)-.27)/.27;g_=np.clip(l*1.7,-1.2,1.4);m=((r>=97.2)&(r<110.3)).astype(np.float32)
    p.col=p.col*(1-m[...,None])+(hexl('43230e')*np.exp(g_*.50+(p.noise(70,6)-.5)*.6)[...,None])*m[...,None]
    zb=profile(111.4-r,[(0,-2.4,0),(.35,.5,'l'),(1.0,1.3,'q'),(1.6,1.3,'l'),(1.9,.7,'l'),(2.2,1.0,'l'),(4.6,3.2,'q'),(9.0,3.0,'l'),(11.9,1.0,'o'),(12.2,.4,'l'),(12.6,1.0,'l'),(13.9,1.8,'q'),(15.0,.4,'q'),(15.4,-1.2,'l')])
    rim=r>96.2;p.z=np.where(rim,zb+g_*.02*m,p.z)
    k=(r>109.8)|((r>96.2)&(r<99.4));p.brass((k&rim).astype(np.float32),k=5,rough=.22)
    # inlaid minute marks and star studs in the bezel
    def marks(g):
        g.translate(c,c)
        for i in range(120):
            a=i*math.pi/60;L=4.2 if i%15==0 else 2.6 if i%5==0 else 1.2;wd=.75 if i%15==0 else .5
            if i%30==0 or i%5:continue
            g.set_line_width(wd);g.move_to(108.6*math.cos(a),108.6*math.sin(a));g.line_to((108.6-L)*math.cos(a),(108.6-L)*math.sin(a));g.stroke()
        for i in range(4):
            a=i*math.pi/2;star(g,104.6*math.cos(a),104.6*math.sin(a),3.6,.7)
    p.gild(p.mask(marks),depth=-.10,worn=.15)
    # oxygen channel, lower half
    dr=np.maximum(np.maximum(68.6-r,r-91.0),0);low=Y>-1.6
    ch=low&(dr<=0);vv=(r-79.8)/11.2;p.put(ch.astype(np.float32),hexl('140d08')*np.ones((1,1,3),np.float32),.6);p.z=np.where(ch,-2.2-2.2*np.sqrt(np.clip(1-vv*vv,0,1)),p.z)
    lp=low&(dr>0)&(dr<1.7);p.z=np.where(lp,profile(dr,[(0,-2,0),(.25,.3,'l'),(.9,2.0,'q'),(1.7,.6,'o')]),p.z);p.brass(lp.astype(np.float32),k=6,ou=44,tint='dab574',rough=.2)
    for sg in(-1,1):       # ferrules that hold the tube
        cx=c+sg*79.8;dx=p.x-cx;dy=p.y-(c-4.4);m=(np.abs(dx)<12.6)&(np.abs(dy)<4.2);rr=np.sqrt(np.clip(1-(dx/12.6)**2,0,1))
        p.z=np.where(m,.6+4.6*rr+(.45*np.cos(dy*2.3)+.35*(np.abs(dy)>3.2))*rr,p.z);p.brass(m.astype(np.float32),k=6,ou=cx,tint='dab574',rough=.19)
    # centre dial: coin-edged ring and a walnut field with a marquetry rose
    m=(r<56.5);p.wood((r<49).astype(np.float32),None,tint='341809',ou=1000,ov=900,relief=.06)
    p.z=np.where(m,profile(56.5-r,[(0,-.6,0),(.5,1.2,'l'),(1.4,2.3,'q'),(2.6,2.3,'l'),(3.4,1.1,'o'),(3.7,-1.0,'l'),(6.9,-1.0,'l'),(7.1,.9,'l'),(7.8,1.5,'q'),(8.7,.1,'o'),(9.4,-.5,'c')]),p.z)
    p.brass((((r>=52.9)&m)|((r>=47.9)&(r<49.6))).astype(np.float32),k=6,ou=15,tint='d3ab66',rough=.22)
    p.put(((r>=49.6)&(r<52.9)).astype(np.float32),hexl('0e0906')*np.ones((1,1,3),np.float32),.6)
    rose=p.mask(lambda g:(star(g,c,c,42,6.6),))+0;rose2=p.mask(lambda g:star(g,c,c,30,7,rot=math.pi/4))
    half=(np.sin(th*4)>0).astype(np.float32);rm=np.maximum(rose,rose2)*(r<47.6)
    p.col=p.col*(1+rm*(1.3*half+.15)[...,None].squeeze(-1))[...,None] if False else p.col*(1+(rm*(1.1*half+.2)))[...,None]
    edge=np.clip(cv2.Laplacian(blur(rm+rm*half*.5,.3*R),cv2.CV_32F)**2*40,0,1);p.z-=edge*.05
    p.col*=np.where(r<47.9,(.62+.6*lamp),1)[...,None]
    p.patina(r=1.5);p.alpha=np.clip((111.4-r)*R+.5,0,1).astype(np.float32);return p
if __name__=='__main__':
    spp=int(sys.argv[2])
    if 'b' in sys.argv[1]:render(boost(),'out/boost.png',spp=spp)
    if 'w' in sys.argv[1]:render(watch(),'out/watch.png',spp=spp)
