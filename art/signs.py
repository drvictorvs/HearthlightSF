"""2.10: painted boards, dyed leather and paper that can take any colour, the workbenches' action plate, the favourites' trays.
The coloured ones are photographed twice, over white and over black; colour*m + b gives the piece in that colour (see craft.twin).
python3 signs.py sign,hide,sheet,press,slot SAMPLES"""
import sys
from forge import *;from ornament import *
import masters,craft
A=dict(ssr=1.5,stage=(470,-200,1300))
def sign(w,W=940,H=150,R=4):
    """oil paint on a planed board, a slim brass bead around it; rubbed through to the wood in a few places along the edge"""
    p=Piece(W,H,R,61);O=octagon(.5,.5,W-1,H-1,3.);d,idx,run,ln=poly_field(p,O);p.wood(np.ones_like(d),None,k=4.2,tint='5a3619',ou=210,ov=905,relief=.0,contrast=2.,coat=.3);g=blur(p._g,1.6*R/4);wood=p.col.copy()
    br=p.noise(2.6,5,3,ax=.05,ay=1.)-.5;big=p.noise(70,6,3)-.5
    rub=smooth(.66,.82,p.noise(13,16,4,ax=.45,ay=1.)*.55+p.noise(60,17,2)*.45+.20*np.exp(-np.maximum(d-2.2,0)/1.6)-.03*np.clip(g,-1,1))*np.clip(1.15-np.maximum(d-2.2,0)/5,.0,1)*.38
    paint=w*np.exp(g*.10+br*.17+big*.26)[...,None]*np.ones(3,np.float32);m=(1-rub*.85)[...,None];p.col=(wood*(1-m)+paint*m).astype(np.float32);p.rough=np.clip(.52+br*.12+rub*.2,.3,.85);p.coat=.10*(1-rub);p.z+=(1-rub)*.10+br*.035+g*.018
    p.z+=profile(d,[(0,-2.,0),(.35,.4,'l'),(1.0,1.35,'q'),(1.5,1.25,'l'),(2.05,.1,'c'),(3.2,.0,'l')]);p.brass(((d>.3)&(d<1.85)).astype(np.float32),k=4.5,tint='d0a660',rough=.21);p.col*=(1-.42*np.exp(-np.maximum(d-1.85,0)/1.9)*(d>1.85))[...,None]
    c0=p.col.copy();p.patina(r=1.2,amt=.6);p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);return p
def hide(w,W=940,H=820,R=2):
    """the panels' leather, undyed, with only a brass bead for an edge"""
    p=Piece(W,H,R,62);O=octagon(.5,.5,W-1,H-1,3.2);d,idx,run,ln=poly_field(p,O);p.leather(np.ones_like(d),tint='ffffff',cell=1.3,depth=.12,gloss=.55);p.col*=.62*w;p.z-=.6
    z=profile(d,[(0,-2.,0),(.4,.4,'l'),(1.1,1.35,'q'),(1.6,1.25,'l'),(2.3,-.6,'c')]);p.z=np.where(d<2.3,z,p.z);p.brass(((d>.3)&(d<1.95)).astype(np.float32),k=4.5,tint='c69d5a',rough=.24);p.col*=(1-.45*np.exp(-np.maximum(d-2,0)/3)*(d>2))[...,None]
    p.patina(r=1.4,amt=.8);p.alpha=(np.clip(d*R+.5,0,1)*.985).astype(np.float32);return p
def sheet(w,W=940,H=820,R=2):
    """heavy rag paper: fibres, a soft wave, edges browned by handling"""
    p=Piece(W,H,R,63);O=octagon(.4,.4,W-.8,H-.8,.6);d,idx,run,ln=poly_field(p,O);fi=(p.noise(1.5,3,2,ax=.28,ay=1.)-.5)+(p.noise(1.5,13,2,ax=1.,ay=.28)-.5);cl=p.noise(34,4,4)-.5;sp=p.noise(4,8,3)-.5
    tone=np.exp(-np.maximum(d,0)/(5+9*p.noise(26,9,3)));k=np.exp(cl*.17+fi*.07+sp*.05)*(1-.26*tone);p.put(np.ones_like(d),(.80*w*k[...,None]*(1-tone[...,None]*np.array([0,.07,.18],np.float32))).astype(np.float32),.86,0,0)
    p.z=fi*.07+sp*.10+(p.noise(150,21,2)-.5)*5.+(p.noise(48,22,2)-.5)*1.1;p.z=np.where(d<1.1,p.z-(1.1-d)*.8,p.z);p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);return p
def press(gilt,W=315,H=88,R=5):
    """the action plate without its compass, because a key cap stands there"""
    keep=masters.compass;masters.compass=craft.compass=lambda *a,**k:None
    try:return craft.leaf(W,H,R) if gilt else masters.survey(W,H,R)
    finally:masters.compass=craft.compass=keep
def slot(lit,S=80.,R=10):
    """a tray for one favourite: walnut edge, brass, and a well of dark leather, or of parchment for the one in hand"""
    p=Piece(S,S,R,64);d,idx,run,ln=poly_field(p,octagon(.5,.5,S-1,S-1,4.));vert=((idx==2)|(idx==6)).astype(np.float32)
    if lit:n=p.noise(38,1,4)-.5;f=p.noise(3,2,3)-.5;p.put(np.ones_like(d),(hexl('d9b67c')*np.exp(n*.5+f*.14)[...,None]).astype(np.float32),.46,0,.25);p.z+=f*.1+n*.2
    else:p.leather(np.ones_like(d),tint='10161a',cell=1.2,depth=.12,gloss=.55)
    p.z-=2.2;z=profile(d,[(0,-2.2,0),(.4,.5,'l'),(1.1,1.5,'q'),(1.6,1.1,'l'),(3.4,2.0,'q'),(4.4,1.1,'o'),(4.6,1.3,'l'),(5.3,1.3,'l'),(6.0,-2.2,'c')]);p.z=np.where(d<6.,z,p.z);p.wood(1-smooth(5.5,5.7,d),vert,k=4,tint='43230f',ou=40+300*lit,ov=90,relief=.1)
    p.brass((((d>.35)&(d<1.45))|((d>4.5)&(d<5.6))).astype(np.float32),k=4.5,tint='d6ab62' if lit else 'b98f50',rough=.21);p.col*=(1-.5*np.exp(-np.maximum(d-5.8,0)/3.2)*(d>5.8))[...,None];p.patina(r=1.2,amt=.85);p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);return p
def twin(make,scale,spp,name,norm=.95,**k):
    """b and m as one file; m is set so that a colour comes out about as light as the game's flat one"""
    b,m,al=craft.twin(make,scale,spp,**{**A,**k});H,W=m.shape;q=m[H//4:-H//4,W//4:-W//4].mean();m=np.clip(m*(norm-b[H//4:-H//4,W//4:-W//4].mean())/q,0,1.25);print(name,'field',round(float(q),3))
    np.savez_compressed('out/t_%s.npz'%name,b=(b*255).round().astype(np.uint8),m=(m/1.25*255).round().astype(np.uint8),al=(al*255).round().astype(np.uint8))
if __name__=='__main__':
    w=sys.argv[1].split(',');spp=int(sys.argv[2]);D='out/'
    if 'sign' in w:twin(sign,2,spp,'sign')
    if 'hide' in w:twin(hide,2,spp,'hide',ssr=1.25)
    if 'sheet' in w:twin(sheet,2,spp,'sheet',norm=.98,ssr=1.25)
    if 'press' in w:
        for i in(0,1):render(press(i),D+'c_press%d.png'%i,spp=spp,**A)
    if 'slot' in w:
        for i in(0,1):render(slot(i),D+'c_slot%d.png'%i,scale=4,spp=spp,ssr=2,stage=None)
