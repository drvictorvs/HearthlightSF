import sys
from forge import *;from ornament import *
from oak import *
def panel(W=940,H=820,R=2):
    p=Piece(W,H,R,21);O=octagon(.5,.5,W-1,H-1,5);d,idx,run,ln=poly_field(p,O);vert=((idx==2)|(idx==6)).astype(np.float32)
    p.leather(np.ones_like(d),tint='12252e',cell=1.3,depth=.12,gloss=.55);p.z-=1.2
    fr=1-smooth(5.4,5.6,d)
    z=profile(d,[(0,-2.2,0),(.4,.6,'l'),(1.1,1.4,'q'),(1.6,1.0,'l'),(3.2,2.1,'q'),(4.6,1.0,'o'),(4.9,1.2,'l'),(5.4,1.2,'l'),(5.9,-1.2,'c')]);p.z=np.where(d<5.9,z,p.z)
    p.wood(fr,vert,k=4,tint='40210e',ou=40,ov=90,relief=.10);p.brass((((d>.35)&(d<1.45))|((d>4.65)&(d<5.6))).astype(np.float32),k=4.5,tint='c69d5a',rough=.24)
    def tool(g):
        o=octagon(10.5,10.5,W-21,H-21,4.2);g.set_line_width(.62);g.move_to(*o[0]);[g.line_to(*q) for q in o[1:]];g.close_path();g.stroke()
    p.gild(p.mask(tool),depth=-.22,worn=.35,tint='c69d5a')
    p.patina(r=1.4,amt=.9)
    p.alpha=(np.clip(d*R+.5,0,1)*.972).astype(np.float32);return p
def plate(W=940,H=260,R=3):
    p=Piece(W,H,R,22);O=octagon(.5,.5,W-1,H-1,5);d,idx,run,ln=poly_field(p,O)
    p.wood(np.ones_like(d),None,k=4.2,tint='4a2712',ou=420,ov=640,relief=.12,contrast=2.2,coat=.4)
    p.z+=profile(d,[(0,-2.2,0),(.4,.6,'l'),(1.1,1.6,'q'),(1.7,1.5,'l'),(2.2,.4,'c'),(3.0,.6,'l'),(3.2,1.0,'l'),(3.8,1.0,'l'),(4.2,.3,'l'),(6,.1,'l')])
    p.brass((((d>.35)&(d<1.9))|((d>3.1)&(d<3.9))).astype(np.float32),k=4.5,tint='cda562',rough=.23);p.col*=(1-.4*np.exp(-np.maximum(d-3.9,0)/3)*(d>3.9))[...,None]
    p.patina(r=1.3);p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);return p
def choice(W=940,H=130,R=4):
    """gilt vellum: the picked row, made for dark lettering"""
    p=Piece(W,H,R,23);O=octagon(.5,.5,W-1,H-1,3.4);d,idx,run,ln=poly_field(p,O);n=p.noise(38,1,4)-.5;f=p.noise(3,2,3)-.5;fl=p.noise(11,8,4)
    c=hexl('d9b67c')*np.exp(n*.42+f*.12)[...,None];worn=smooth(.60,.78,fl);c=c*(1-.35*worn[...,None])+hexl('c48f4e')*.35*worn[...,None]
    p.put(np.ones_like(d),c.astype(np.float32),.46,0,.25);p.leather(np.zeros_like(d));p.z+=f*.10+n*.2
    p.z+=profile(d,[(0,-2,0),(.35,.4,'l'),(1.0,1.3,'q'),(1.5,1.2,'l'),(2.0,.2,'c'),(3,.0,'l')]);p.brass(((d>.3)&(d<1.8)).astype(np.float32),k=4.5,tint='d8b06a',rough=.2)
    p.col*=(1-.30*np.exp(-np.maximum(d-1.8,0)/2.2)*(d>1.8))[...,None]
    def tool(g):o=octagon(4.6,4.6,W-9.2,H-9.2,2);g.set_line_width(.55);g.move_to(*o[0]);[g.line_to(*q) for q in o[1:]];g.close_path();g.stroke()
    t=p.mask(tool);p.col=p.col*(1-.62*t[...,None])+hexl('6b3f1c')*.62*t[...,None];p.z-=t*.15
    p.patina(r=1.2,amt=.7);p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);return p
def dark(W=940,H=130,R=4):
    p=Piece(W,H,R,24);O=octagon(.5,.5,W-1,H-1,2.4);d,idx,run,ln=poly_field(p,O)
    p.wood(np.ones_like(d),None,k=4.4,tint='130d0b',ou=930,ov=300,relief=.08,contrast=1.8,coat=.10)
    p.z+=profile(d,[(0,-1.8,0),(.35,.0,'l'),(1.2,.8,'q'),(2.0,.8,'l'),(2.3,.4,'l'),(2.8,.4,'l'),(3.1,.8,'l')]);p.brass(((d>2.2)&(d<2.85)).astype(np.float32),k=5,rough=.36,tint='84653a')
    p.patina(r=1.1,amt=.8);p.alpha=(np.clip(d*R+.5,0,1)*.955).astype(np.float32);return p
def survey(W=320,H=83,R=4):
    """the big action plate on planets and routes: dark letters, emblem on the left"""
    p=Piece(W,H,R,25);O=octagon(.6,.6,W-1.2,H-1.2,8);d,idx,run,ln=poly_field(p,O);vert=((idx==2)|(idx==6)).astype(np.float32);n=p.noise(38,1,4)-.5;f=p.noise(3,2,3)-.5
    c=hexl('d9b67c')*np.exp(n*.45+f*.12)[...,None];p.put(np.ones_like(d),c.astype(np.float32),.46,0,.25);p.z+=f*.1+n*.2-1.2
    z=profile(d,[(0,-2.2,0),(.4,.6,'l'),(1.2,1.6,'q'),(1.8,1.2,'l'),(4.2,3.1,'q'),(6.4,1.6,'o'),(6.7,1.9,'l'),(7.6,1.9,'l'),(8.2,-1.2,'c')]);p.z=np.where(d<8.2,z,p.z);p.wood((1-smooth(7.7,7.9,d)),vert,k=4,tint='46240f',ou=240,ov=90,relief=.1)
    p.brass((((d>.35)&(d<1.6))|((d>6.5)&(d<7.8))).astype(np.float32),k=4.5,tint='d0a660',rough=.22)
    def ink(g):
        o=octagon(11.4,11.4,W-22.8,H-22.8,4);g.set_line_width(.7);g.move_to(*o[0]);[g.line_to(*q) for q in o[1:]];g.close_path();g.stroke();compass(g,72,H/2,15.5,1.1)
    t=p.mask(ink);p.col=p.col*(1-.72*t[...,None])+hexl('5d3517')*.72*t[...,None];p.z-=t*.22;p.col*=(1-.28*np.exp(-np.maximum(d-8,0)/3)*(d>8))[...,None]
    p.patina(r=1.4,amt=.8);p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);return p
if __name__=='__main__':
    for n in sys.argv[1].split(','):render(globals()[n](),f'out/m_{n}.png',spp=int(sys.argv[2]),ssr=1.5 if n!='panel' else 1.25,stage=None if 0 else (470,-200,1300),exposure=dict(survey=1.0,choice=1.0,dark=.95,plate=.95,panel=.95)[n])
