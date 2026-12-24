import sys
from forge import *;from ornament import *
def row(W,H,sel,R=5):
    p=Piece(W,H,R,7+int(W));c=4.4 if sel else 2.2;O=octagon(.5,.5,W-1,H-1,c);d,idx,run,ln=poly_field(p,O)
    if sel:
        p.wood(np.ones_like(d),None,k=4.6,tint='46240f',ou=210,ov=700,relief=.13,contrast=2.4,coat=.5)
        glow=np.exp(-(((p.x-W*.30)/(W*.42))**2+((p.y-H*.35)/(H*.9))**2));p.col*=(.80+.36*glow)[...,None]
        z=profile(d,[(0,-2.2,0),(.3,.5,'l'),(.9,1.5,'q'),(1.4,1.5,'l'),(1.8,.4,'c'),(2.4,.5,'l'),(2.6,.9,'l'),(3.1,.9,'l'),(3.4,.2,'l'),(4.3,.0,'l')]);p.z+=z
        p.brass(((d<1.6)|((d>2.5)&(d<3.25))).astype(np.float32),k=5,rough=.22,tint='d8b06a')
        p.col*=(1-.45*np.exp(-np.maximum(d-3.3,0)/2.2)*(d>3.25))[...,None]
        def art(g):
            for x,s in((9.6,1),(W-9.6,-1)):
                star(g,x,H/2,5.6,.95);star(g,x,H/2,2.7,.9,rot=math.pi/4)
            x=W-20
            for i,q in enumerate((.85,.62,.42)):ball(g,x-i*3.4,H/2,q)
        p.gild(p.mask(art),depth=.14,worn=.12,tint='e2bd78')
    else:
        p.wood(np.ones_like(d),None,k=4.6,tint='150d0a',ou=900,ov=1300,relief=.09,contrast=1.9,coat=.12)
        p.z+=profile(d,[(0,-2.0,0),(.3,.0,'l'),(1.3,.9,'q'),(2.4,.9,'l'),(2.7,.45,'l'),(3.2,.45,'l'),(3.5,.9,'l'),(8,1.0,'l')])
        line=((d>2.65)&(d<3.25)).astype(np.float32);p.brass(line*.9,k=5,rough=.36,tint='8f6e3c')
        p.gild(p.mask(lambda g:star(g,9.6,H/2,3.4,.62)),depth=-.12,worn=.3,tint='a27c45')
    p.patina(r=1.2,amt=.9);p.alpha=np.clip(d*R+.5,0,1).astype(np.float32)*(1 if sel else .965);return p
SIZES={'std':(214,34),'big':(300,40),'title':(364,38)}
if __name__=='__main__':
    for k,(W,H) in SIZES.items():
        for s in(0,1):render(row(W,H,s),f'out/row_{k}_{s}.png',spp=int(sys.argv[1]),exposure=1.05 if s else .95)
