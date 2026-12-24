import subprocess,numpy as np
w,h=3840,2160;s=w*h*3//2
p=subprocess.Popen('ffmpeg -v error -i MainMenuLoop.bk2 -map 0:v -f rawvideo -pix_fmt yuv420p -',shell=True,stdout=subprocess.PIPE,bufsize=s);prev=None;first=None;d=[];m=[]
i=0
while True:
    b=p.stdout.read(s)
    if len(b)<s:break
    y=np.frombuffer(b,'u1',w*h).reshape(h,w)[::2,::2].astype('i2')
    if first is None:first=y
    if prev is not None:e=np.abs(y-prev);d.append((e.mean(),np.percentile(e[600:860,1380:1760],99),e[220:660,150:640].mean()))
    m.append(y.mean());prev=y;i+=1
e=np.abs(first-prev);L=(e.mean(),np.percentile(e[600:860,1380:1760],99),e[220:660,150:640].mean());d=np.array(d)
print(i,'frames; change between neighbours, whole / fire p99 / window: median',np.median(d,0).round(3),'p95',np.percentile(d,95,axis=0).round(3),'max',d.max(0).round(3));print('last to first',np.round(L,3));print('brightness',min(m),max(m),m[0],m[-1])
