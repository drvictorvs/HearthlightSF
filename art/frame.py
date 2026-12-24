import sys
from forge import *;from ornament import *
from oak import *
SW,SH=1920,1080
OPEN=octagon(23,23,SW-46,SH-46,29.7)
def corner_poly(fx,fy):
    P=[(-2,-2),(103,-2),(82.4,23.4),(52.7,23.4),(23.4,52.7),(23.4,82.4),(-2,103)]
    return [((SW-x) if fx else x,(SH-y) if fy else y) for x,y in P]
def sd_poly(p,pts):
    """signed distance to any simple polygon, positive inside"""
    d=np.full(p.z.shape,1e9,np.float32);ins=np.zeros(p.z.shape,bool);n=len(pts)
    for i in range(n):
        (ax,ay),(bx,by)=pts[i],pts[(i+1)%n];ex,ey=bx-ax,by-ay;wx,wy=p.x-ax,p.y-ay;t=np.clip((wx*ex+wy*ey)/(ex*ex+ey*ey),0,1)
        d=np.minimum(d,np.hypot(wx-ex*t,wy-ey*t))
        c=((ay>p.y)!=(by>p.y));
        if by!=ay:ins^=c&(p.x<(bx-ax)*(p.y-ay)/(by-ay)+ax)
    return np.where(ins,d,-d)
def build(x0,y0,w,h,R=3):
    p=window(x0,y0,w,h,R,11);e,idx,run,ln=outside(p,OPEN);vert=((idx==2)|(idx==6)).astype(np.float32);diag=(idx%2==1)
    p.wood(np.ones_like(e),vert,k=3.1,tint='4a2610',ou=60,ov=350,relief=.05,contrast=1.6)
    z=profile(e,[(0,-3.,0),(.3,.6,'l'),(1.1,1.9,'q'),(1.7,1.9,'l'),(2.2,.9,'c'),(2.5,.9,'l'),(3.4,2.0,'q'),(3.9,2.0,'l'),(4.9,.9,'c'),(5.3,1.6,'l'),(5.8,1.9,'l'),(11.8,5.6,'q'),(12.6,5.6,'l'),(13.0,4.6,'l'),(13.4,5.0,'l'),(14.6,5.0,'l'),(15.0,4.4,'l'),(19.8,4.4,'l'),(20.4,5.6,'o'),(22.4,5.3,'l'),(23.2,3.8,'q')])
    # plain polished moulding
    p.z+=z
    br=(e<1.8).astype(np.float32)+((e>2.1)&(e<5.0))+((e>13.0)&(e<14.75))+((e>20.6)&(e<22.6));p.brass(np.clip(br,0,1).astype(np.float32),k=4.2,rough=.24,tint='c69d5a',wear=.14)
    p.gild((smooth(16.75,17.0,e)*(1-smooth(17.8,18.05,e))).astype(np.float32),depth=-.08,worn=.12)
    # corner blocks and centre plaques: painted panels with gilt relief
    blocks=[]
    for fx in(0,1):
        for fy in(0,1):blocks.append(('c',corner_poly(fx,fy),fx,fy))
    for fy in(0,1):
        P=[(960-97,-2),(960-97,10.5),(960-81,27.4),(960+81,27.4),(960+97,10.5),(960+97,-2)];blocks.append(('p',[(x,SH-y) if fy else (x,y) for x,y in P],0,fy))
    al=smooth(-.35,.35,e)
    for kind,P,fx,fy in blocks:
        xs=[q[0] for q in P];ys=[q[1] for q in P]
        if min(xs)>x0+w or max(xs)<x0 or min(ys)>y0+h or max(ys)<y0:continue
        s=sd_poly(p,P);edge=np.minimum(np.minimum(p.x,SW-p.x),np.minimum(p.y,SH-p.y));s=np.where(edge<2.2,np.minimum(s,np.maximum(edge,0)+.4),s)
        m=s>0;zb=profile(s,[(0,3.6,0),(.3,6.4,'l'),(1.0,7.3,'q'),(1.5,7.2,'l'),(2.0,6.1,'c'),(2.9,6.1,'l'),(3.1,6.7,'l'),(3.5,6.7,'l'),(3.9,5.8,'l')])
        p.z=np.where(m,zb,p.z);face=smooth(3.7,3.9,s);groove=smooth(1.6,1.9,s)*(1-smooth(2.8,3.0,s))
        p.wood(groove.astype(np.float32),None,tint='2c1407',relief=.05);p.leather(face,tint='15303b',cell=1.15,depth=.02,gloss=.5,grain=.12);p.brass((smooth(.0,.2,s)*(1-smooth(3.6,3.85,s))*(1-groove)).astype(np.float32),k=4.5,tint='c69d5a',rough=.24,wear=.14)
        def art(g):
            if kind=='c':
                g.translate(SW if fx else 0,SH if fy else 0);g.scale(-1 if fx else 1,-1 if fy else 1)
                compass(g,21.4,21.4,13.2,1.05)
            else:
                g.translate(960,SH if fy else 0);g.scale(1,-1 if fy else 1);compass(g,0,13.2,9.6,.95)
        t=p.mask(art)*face;p.gild(t,depth=0,worn=.22,tint='d2a862');p.z+=blur(t,.35*R)*.85
        al=np.maximum(al,smooth(-.3,.3,s))
        sh=np.clip(np.exp(s/3.2),0,1)*(s<=0)*.5;p.col*=(1-sh*.6)[...,None]
    p.patina(r=1.8,amt=.8);p.alpha=np.clip(al,0,1).astype(np.float32);p.e=e;return unshift(p)
w_=lambda a:a[2]>1000
def go(name,x0,y0,w,h,R,spp,ssr=2,scale=2):
    p=build(x0,y0,w,h,R);render(p,f'out/{name}.png',scale=scale,spp=spp,ssr=ssr,stage=(960-x0,-(540-y0),2300),zs=1.,exposure=.86)
if __name__=='__main__':
    if sys.argv[1]=='test':go('ft_t',0,0,330,130,4,24);go('ft2',860,0,200,40,4,24)
    else:
        spp=int(sys.argv[2])
        for n,a in dict(ft=(0,0,1920,106),fb=(0,974,1920,106),fl=(0,96,30,888),fr=(1890,96,30,888)).items():
            if sys.argv[1] in('all',n):go(n,*a,4 if w_(a) else 3,spp,1.5)
