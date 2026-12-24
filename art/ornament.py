"""Hand-drawn style ornament as cairo paths: scrolls with leaves, compass stars, tracery."""
import math
def leaf(g,x,y,a,l,w,bend=0.):
    """pointed leaf from (x,y) heading a"""
    c,s=math.cos(a),math.sin(a);n=(-s,c)
    def P(t,o):return x+c*l*t+n[0]*(o+bend*l*t*t),y+s*l*t+n[1]*(o+bend*l*t*t)
    g.move_to(*P(0,0));g.curve_to(*P(.18,w*.9),*P(.62,w*.75),*P(1,0));g.curve_to(*P(.62,-w*.55),*P(.18,-w*.7),*P(0,0));g.fill()
def ball(g,x,y,r):g.arc(x,y,r,0,7);g.fill()
def spiral(g,x,y,a,size,turn=1,rev=1.35,w0=1.1,w1=.45,leaves=5,bud=True):
    """a volute that starts at (x,y) heading a and curls towards turn (+1 clockwise on screen)"""
    n=70;px,py,ang=x,y,a;pts=[];tot=rev*2*math.pi;b=0.17
    R0=size;ds_total=0
    for i in range(n+1):
        t=i/n;R=R0*math.exp(-b*tot*t*1.25)
        pts.append((px,py,ang,R,t));dA=tot/n;px+=math.cos(ang+turn*dA/2)*R*dA;py+=math.sin(ang+turn*dA/2)*R*dA;ang+=turn*dA
    g.set_line_cap(1);g.set_line_join(1)
    for (p,q) in zip(pts,pts[1:]):
        g.set_line_width(w0+(w1-w0)*p[4]);g.move_to(p[0],p[1]);g.line_to(q[0],q[1]);g.stroke()
    if bud:ball(g,pts[-1][0],pts[-1][1],w0*.95)
    for j in range(leaves):
        i=int(n*(.06+.62*j/max(leaves-1,1)));p=pts[i];L=p[3]*(.95-.35*j/leaves)
        leaf(g,p[0],p[1],p[2]-turn*.62,L,L*.24,bend=turn*.35)
        if j%2==0:leaf(g,p[0],p[1],p[2]+turn*.75,L*.5,L*.15,bend=-turn*.3)
    return pts
def rinceau(g,x0,x1,y,h,n,w=1.,start=1,flip=False):
    """running foliate scroll between x0 and x1"""
    step=(x1-x0)/n;s=start
    for i in range(n):
        x=x0+i*step
        X=x1-(x-x0) if flip else x
        d=-1 if flip else 1
        spiral(g,X,y+s*h*.10,(0 if d>0 else math.pi)-s*d*.95,h*.46,turn=s*d,rev=1.25,w0=w*1.05,w1=w*.45,leaves=4)
        s=-s
def star(g,x,y,R,r=None,n=4,rot=0,split=False):
    r=r or R*.17;p=[]
    for i in range(2*n):
        a=rot-math.pi/2+i*math.pi/n;q=R if i%2==0 else r;p.append((x+q*math.cos(a),y+q*math.sin(a)))
    g.move_to(*p[0]);[g.line_to(*q) for q in p[1:]];g.close_path();g.fill()
def compass(g,x,y,R,w=.8):
    """compass rose: long points cross a ring, short points stay inside it"""
    star(g,x,y,R,R*.13);star(g,x,y,R*.50,R*.17,rot=math.pi/4)
    g.set_line_width(w)
    for k in range(4):
        a=k*math.pi/2;g.new_sub_path();g.arc(x,y,R*.66,a+.20,a+math.pi/2-.20);g.stroke()
def fleuron(g,x,y,a,s,w=.8):
    """corner tool: palmette with two volutes, pointing along a"""
    g.save();g.translate(x,y);g.rotate(a)
    for k,l in((0,1.),(.55,.74),(-.55,.74),(1.05,.48),(-1.05,.48)):leaf(g,s*.12*math.cos(k),s*.12*math.sin(k),k,s*l,s*.13*l,bend=.18*(1 if k>0 else -1 if k<0 else 0))
    for t in(1,-1):spiral(g,s*.05,t*s*.10,t*1.75,s*.24,turn=t,rev=1.1,w0=w,w1=w*.5,leaves=2)
    ball(g,0,0,w*1.1);g.restore()

def vine(g,x0,x1,y,amp,period,w=.7,flip=False):
    """a wavering stem with a curl and a pair of leaves in every bend"""
    n=max(1,round((x1-x0)/period*2));st=(x1-x0)/n;N=n*24
    def P(t):
        x=x0+(x1-x0)*t;k=min(1,t*n*1.2,(1-t)*n*1.2);return x,y+amp*k*math.sin(math.pi*n*t)
    g.set_line_cap(1);g.set_line_join(1);g.set_line_width(w);g.move_to(*P(0))
    for i in range(1,N+1):g.line_to(*P(i/N))
    g.stroke();d=-1 if flip else 1
    for i in range(n):
        s=1 if i%2==0 else -1
        t=(i+.5)/n;x,yy=P(t);a=0 if d>0 else math.pi
        # curl fills the inside of the bend
        t0=(i+(.02 if d>0 else .98))/n;xa,ya=P(t0)
        spiral(g,xa,ya,a-s*d*(-.15),st*.25,turn=-s*d,rev=1.05,w0=w*.95,w1=w*.6,leaves=0)
        leaf(g,x,yy,a+s*d*.95,amp*1.5+1.2,w*1.35,bend=-s*d*.3);leaf(g,x-d*st*.12,yy-s*.1,a+s*d*2.0,amp*1.1+.7,w*1.1,bend=s*d*.3)
def corner(g,s,w=.8):
    """corner bracket: two volutes springing from the angle with a leaf between them. x and y run along the sides"""
    for m in(0,1):
        g.save()
        if m:g.transform(__import__('cairocffi').Matrix(0,1,1,0,0,0))
        spiral(g,s*.10,s*.13,.10,s*.30,turn=1,rev=1.22,w0=w*1.15,w1=w*.6,leaves=0)
        leaf(g,s*.34,s*.17,-.16,s*.60,s*.075,bend=.22);leaf(g,s*.20,s*.12,.55,s*.30,s*.05,bend=-.2)
        g.restore()
    leaf(g,s*.06,s*.06,math.pi/4,s*.70,s*.10);leaf(g,s*.10,s*.10,math.pi/4+.42,s*.44,s*.06,bend=.25);leaf(g,s*.10,s*.10,math.pi/4-.42,s*.44,s*.06,bend=-.25)
    ball(g,s*.07,s*.07,w*1.0)
