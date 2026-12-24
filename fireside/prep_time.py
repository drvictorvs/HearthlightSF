import numpy as np,json
from scipy.ndimage import gaussian_filter1d as G
N=1440;A,B=np.load('sums.npy');s=A+.8*B;s=G(s,1.5,axis=0,mode='wrap');tot=s.sum(1,keepdims=True)
m=s/s.mean(0);mt=tot/tot.mean();w=.55*m+.45*mt                       # mostly their own, partly shared
slow=G(w,40,axis=0,mode='wrap');fast=w-slow;amp=dict(slow=.62,fast=.66);w=1+amp['slow']*(slow-1)+amp['fast']*fast
snaps=json.load(open('snaps.json'))
t=np.arange(N)/60
for q,v in snaps:
    a=(t-q)%24;w+=(min(v/.047,1)*.07*np.exp(-a/.09)*(a<1.5)*np.clip(a/.02,0,1))[:,None]
w=np.clip(w,.62,1.5);print('flicker rms',w.std(0),'range',w.min(),w.max(),'step',np.abs(np.diff(w,axis=0,append=w[:1])).max())
c=1+.35*(G(mt[:,0],30,mode='wrap')-1);np.concatenate([w,c[:,None]],1).astype('f4').tofile('weights.f32')
r=np.random.default_rng(11);S=[]
def add(t0,big):
    x=3052+r.normal(0,92);y=r.uniform(1285,1400);a=r.uniform(-.55,.55);v=r.uniform(260,620)*(1.25 if big else 1)
    fall=r.random()<.16
    S.append([t0%24,x,y,v*np.sin(a),v*np.cos(a)*(.75 if fall else 1),r.uniform(.45,1.25),r.uniform(.5,1.15)*(1.2 if big else .9),r.uniform(1.6,3.2),r.uniform(-20,40) if fall else r.uniform(70,190),r.uniform(520,800) if fall else 0,r.uniform(3,16),r.uniform(1.2,3.6),r.uniform(0,6.28),r.uniform(1.0,1.75)])
for q,v in snaps:
    n=2+int(min(v/.047,1)*7)+int(r.integers(0,2))
    for k in range(n):add(q+abs(r.normal(0,.05))+.015*k,True)
for k in range(26):add(r.uniform(0,24),False)
np.array(S,'f4').tofile('sparks.f32');print(len(S),'sparks')
# fine even grain so dark gradients don't band
b=r.random((256,256));F=np.fft.fft2;fy=np.fft.fftfreq(256)[:,None];fx=np.fft.fftfreq(256)[None];hp=1-np.exp(-(fx**2+fy**2)/(2*.16**2))
for k in range(24):b=np.real(np.fft.ifft2(F(b-b.mean())*hp));o=np.argsort(b.ravel());q=np.empty(65536);q[o]=(np.arange(65536)+.5)/65536;b=q.reshape(256,256)
b.astype('f4').tofile('bn.f32')

# tileable noise for the steam
r=np.random.default_rng(3);fy=np.fft.fftfreq(1024)[:,None]*1024;fx=np.fft.fftfreq(256)[None]*256;k=np.hypot(fx*1.0,fy*.25*1.0);A=np.where(k>0,1/np.maximum(k,1e-3)**2.1,0)*(k>1.4)*(k<24);n=np.real(np.fft.ifft2(np.fft.fft2(r.normal(size=(1024,256)))*A));n/=n.std()*1.6;n.astype('f4').tofile('steam.f32')
