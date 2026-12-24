import numpy as np,subprocess,json
from scipy.signal import butter,sosfilt,sosfiltfilt
sr=48000;T=24;n=T*sr
r=np.frombuffer(subprocess.run('ffmpeg -v error -i ../fireplace.ogg -af aresample=48000:resampler=soxr -f f32le -ac 1 -',shell=True,capture_output=True).stdout,'f4').astype(float)
if len(r)<n+1.5*sr: r=np.frombuffer(subprocess.run('ffmpeg -v error -i ../fireplace.ogg -ar 48000 -f f32le -ac 1 -',shell=True,capture_output=True).stdout,'f4').astype(float)
print(len(r)/sr,abs(r).max());r=r[:n+int(1.5*sr)]
k=len(r)-n;x=r[:n].copy();w=np.linspace(0,1,k);x[:k]=r[:k]*np.sin(w*np.pi/2)+r[n:n+k]*np.cos(w*np.pi/2)
F=lambda a:np.fft.rfft(a);f=np.fft.rfftfreq(n,1/sr)
def eq(a,g):return np.fft.irfft(F(a)*g,n)
db=lambda d:10**(d/20)
hp=1/(1+(55/np.maximum(f,1))**4)
low=1+(db(-9)-1)/(1+(f/130)**2);hi=1+(db(-3)-1)/(1+(5200/np.maximum(f,1))**2)
a=eq(x,hp*low*hi)
P=np.abs(F(x))**2
for lo,h in((20,80),(80,200),(200,500),(500,1500),(1500,5000),(5000,16000)):print(lo,h,round(10*np.log10(P[(f>=lo)&(f<h)].mean()+1e-12),1),end=' | ')
# lift the quiet bed, hold the loud snaps
def comp(a,th,ratio,mk):
    e=np.abs(a);c=np.exp(-1/(.0006*sr));rel=np.exp(-1/(.12*sr));env=np.zeros(n);v=0
    for p in range(2):
        for i in range(n):
            q=e[i];v=q+(v-q)*(c if q>v else rel);env[i]=v
    g=np.where(env>th,(np.maximum(env,1e-9)/th)**(1/ratio-1),1);return a*g*mk
# part the crackle from the steady hiss and rumble of the recorder, all on the loop as a ring
def gate(x,over=1.7,floor=.05):
    m=2048;h=512;k=n//h;w=np.hanning(m+1)[:m];z=np.r_[x,x[:m]];Z=np.stack([np.fft.rfft(z[i*h:i*h+m]*w) for i in range(k)]);A=np.abs(Z);N=np.median(A,0)*1.0
    g=np.clip(1-(over*N/np.maximum(A,1e-12))**1.5,floor,1);g=(np.roll(g,1,0)+2*g+np.roll(g,-1,0))/4;g=np.maximum(g,np.clip(1-(over*1.6*N/np.maximum(A,1e-12)),floor,1));Z*=g;o=np.zeros(n+m);nr=1.5
    for i in range(k):o[i*h:i*h+m]+=np.fft.irfft(Z[i],m)*w/nr
    o[:m]+=o[n:n+m];return o[:n]
air=1/np.sqrt(1+(f/7000)**4);cr=gate(gate(eq(x,air/(1+(420/np.maximum(f,1))**4)),2.4,.03),1.8,.06);bed=eq(x,1/(1+(70/np.maximum(f,1))**4)/(1+(f/420)**2)**1.0)
e=lambda v:20*np.log10(np.sqrt((v**2).mean()));print('crackle',e(cr),'bed',e(bed),'crest',20*np.log10(abs(cr).max()/np.sqrt((cr**2).mean())))
cr=comp(cr,.012,2.0,1);cr/=np.abs(cr).max();bed/=np.abs(bed).max()
a=cr+bed*.040;b=np.roll(cr,int(11.37*sr));c=np.roll(cr,int(-6.81*sr));d_=np.roll(cr,int(3.93*sr))
rng=np.random.default_rng(2)
def room(a,seed,g=.16):
    q=np.random.default_rng(seed);m=int(.38*sr);t=np.arange(m)/sr;ir=q.normal(0,1,m)*np.exp(-t/.075);ir[:int(.007*sr)]=0;s=butter(2,[180,3800],'band',fs=sr,output='sos');ir=sosfilt(s,ir);ir/=np.sqrt((ir**2).sum());h=np.zeros(n);h[:m]=ir*g;h[0]+=1;return np.fft.irfft(F(a)*np.fft.rfft(h),n)
soft=1/(1+(f/3600)**2)
soft2=1/(1+(f/2200)**2)
L=room(.78*a+.55*eq(b,soft)+.30*eq(c,soft2)+.42*d_*.6,1);R=room(1.0*a+.30*eq(b,soft2)+.55*eq(c,soft)+.42*d_*.9,2)   # the fire stands on the right
s=np.stack([L,R],1);s/=np.abs(s).max();s=np.tanh(s*4.5)/4.5;s*=.70/np.abs(s).max()
s.astype('f4').tofile('fire.pcm')
import wave
q=(np.clip(s,-1,1)*32767).astype('<i2');W=wave.open('Hearthlight - Fire crackling.wav','wb');W.setnchannels(2);W.setsampwidth(2);W.setframerate(sr);W.writeframes(q.tobytes());W.close()
print('rms',20*np.log10(np.sqrt((s**2).mean())),'peak',abs(s).max(),'seam step',abs(s[0]-s[-1]).max(),'typ step',np.abs(np.diff(s,axis=0)).mean())
hpx=eq(x,1/(1+(1500/np.maximum(f,1))**4));e=np.sqrt(np.convolve(np.r_[hpx[-960:],hpx,hpx[:960]]**2,np.ones(480)/480,'same')[960:-960])
ev=[];o=np.argsort(-e)
for i in o:
    t=i/sr
    if all(min(abs(t-z),T-abs(t-z))>.7 for z,_ in ev):ev.append((float(t),float(e[i])))
    if len(ev)>=17:break
print([(round(t,2),round(v,3)) for t,v in sorted(ev)]);json.dump(sorted(ev),open('snaps.json','w'))
# the bed over time, for the flicker
env=np.sqrt((x.reshape(T*60,-1)**2).mean(1));np.save('env.npy',env)
