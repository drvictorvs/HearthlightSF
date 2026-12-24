import numpy as np,json,cv2
from scipy.ndimage import gaussian_filter1d
N=1440;K=72;S='/work/fireside/fire/full/'
def loop(names,off):
    o=np.lib.format.open_memmap('/work/fireside/out/_t.npy','w+','f4',(1,)) if 0 else None
    ms=[np.memmap(S+n+'.raw','u2','r',shape=(N+K,440,512)) for n,_ in names]
    def fr(m,i):a=m[i].astype('f4')*(2/65535);return a*a
    for t in range(N):
        s=0
        for (n,g),m,d in zip(names,ms,off):
            j=(t+d)%N
            e=fr(m,j)
            if j<K:
                w=(j+.5)/K;w=w*w*(3-2*w);e=e*w+fr(m,N+j)*(1-w)
            s=s+g*e
        yield s
def put(names,off,out):
    f=open(out,'wb');T=np.zeros((N,3),'f4');xs=np.linspace(0,1,512)
    win=[np.clip(1-np.abs(xs-c)/.27,0,1) for c in(.24,.5,.76)];win=np.array(win)/np.maximum(sum(win),1e-3)
    for t,s in enumerate(loop(names,off)):
        f.write((np.minimum(np.sqrt(s),2)*(65535/2)).astype('u2').tobytes());col=s.sum(0);T[t]=win@col
    f.close();return T
A=put([('a1',1),('a2',1),('a3',.95)],[0,480,960],'fireA.u16');B=put([('b1',.95),('a4',.55)],[240,720],'fireB.u16')
np.save('sums.npy',np.stack([A,B]));print(A.mean(0),B.mean(0),A.std(0)/A.mean(0))
