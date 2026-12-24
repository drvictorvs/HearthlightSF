"""The small brass ring that marks the thing a leader line points at."""
import sys
from forge import *;from ornament import *
def ring(D=26.,R=20,wide=2.5):
    p=Piece(D,D,R,14);X=p.x-D/2;Y=p.y-D/2;r=np.hypot(X,Y);d=D/2-.45-r
    z=profile(d,[(0,-1.2,0),(.22,.25,'l'),(1.05,1.5,'q'),(1.5,1.45,'l'),(2.1,.35,'o'),(wide,-.9,'c')]);p.z=np.where((d>0)&(d<wide),z,-1.2)
    p.put(np.ones_like(d),hexl('140c08')*np.ones((1,1,3),np.float32),.6);p.brass(((d>0)&(d<wide)).astype(np.float32),k=9,tint='e0b566',rough=.2,wear=.2)
    p.patina(r=.5,amt=.7);p.alpha=(np.clip((d)*R+.5,0,1)*np.clip((wide-d)*R+.5,0,1)).astype(np.float32);return p
if __name__=='__main__':render(ring(),'out/ring.png',scale=5,spp=64,zs=1.0,exposure=1.1)
