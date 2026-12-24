"""Hold sweep and small meters. The gilded button is the parchment one with leaf laid over its field, so a sweep only changes the field."""
import sys
from forge import *;from ornament import *
import masters
def gilt(W=320,H=83,R=4):
    p=masters.survey(W,H,R);O=octagon(.6,.6,W-1.2,H-1.2,8);d,idx,run,ln=poly_field(p,O);m=smooth(7.9,8.4,d)
    def ink(g):
        o=octagon(11.4,11.4,W-22.8,H-22.8,4);g.set_line_width(.7);g.move_to(*o[0]);[g.line_to(*q) for q in o[1:]];g.close_path();g.stroke();compass(g,72,H/2,15.5,1.1)
    t=p.mask(ink)
    # burnished leaf: broad soft clouds, brushed along the button, no seams or specks
    cl=p.noise(70,11,2)-.5;br=p.noise(2.2,12,2,ax=.05,ay=1.)-.5
    c=hexl('eab04a')*np.exp(cl*.34+br*.10)[...,None];mm=m*(1-.86*t)
    p.col=p.col*(1-mm[...,None])+c.astype(np.float32)*mm[...,None];p.rough=p.rough*(1-mm)+np.clip(.34+br*.10+cl*.12,.22,.5)*mm;p.metal=p.metal*(1-mm)+.92*mm;p.coat*=1-mm;p.col=p.col*(1-t[...,None])+hexl('4a290f')*t[...,None]
    p.z=np.where(d>8.6,p.z+cl*.5+br*.03,p.z);return p
def gutter(h,b,L=360,R=10):
    """brass lip round an open slot of height h; the slot itself is cut out afterwards"""
    M=2.;W=L+2*b;H=h+2*b;p=Piece(W,H,R,40+int(h));ch=min(b*.75,2.2)
    d,idx,run,ln=poly_field(p,octagon(.05,.05,W-.1,H-.1,ch));dx=np.maximum(np.maximum(b-p.x,p.x-(W-b)),0);dy=np.maximum(np.maximum(b-p.y,p.y-(H-b)),0);q=np.sqrt(dx*dx+dy*dy)
    p.put(np.ones_like(d),hexl('0d0a07')*np.ones((1,1,3),np.float32),.7);p.z[:]=-1.4
    t=np.clip(d/np.maximum(d+q,1e-3),0,1);lip=(q>0).astype(np.float32)
    p.z=np.where(q>0,profile(t*b,[(0,-1.2,0),(.10*b,.2,'l'),(.42*b,b*.42,'q'),(.62*b,b*.40,'l'),(.80*b,b*.12,'o'),(b,-1.0,'c')]),p.z)
    p.brass(lip,k=6,ou=77*h,ov=31,tint='d3a75c',rough=.23,wear=.3);p.patina(r=.8,amt=.7);p.alpha=np.clip(d*R+.5,0,1).astype(np.float32);p.b=b;return p
CLASS={3:(3.,2.2),5:(5.,2.6),12:(12.,3.2),16:(16.,3.6),30:(30.,4.)}
if __name__=='__main__':
    w=sys.argv[1];spp=int(sys.argv[2]);A=dict(ssr=1.5,stage=(470,-200,1300))
    if 'g' in w:
        render(gilt(),'out/m_gilt.png',spp=spp,**A)
        render(masters.survey(377,63),'out/m_power.png',spp=spp,**A);render(gilt(377,63),'out/m_powergilt.png',spp=spp,**A)
    if 'c' in w:
        for k,(h,b) in CLASS.items():render(gutter(h,b),f'out/gut{k}.png',scale=4,spp=spp,**A)
