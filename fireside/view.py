import OpenEXR,numpy as np,cv2,sys
def read(p):
    f=OpenEXR.File(p,separate_channels=True);return {k:v.pixels for q in f.parts for k,v in q.channels.items()}
def group(ch,g):
    k=[x for x in ch if ('Combined_'+g+'.') in x];k={x[-1]:ch[x] for x in k};return np.dstack([k['R'],k['G'],k['B']]).astype('f4')
AI=np.array([[0.842479,0.0784336,0.0792237],[0.0423282,0.878469,0.0791661],[0.0423757,0.0784336,0.879142]],'f4')
SAT=1.0
def tone(x,exp=1.0,sat=1.22,pw=1.08):
    x=np.maximum(x*exp,0)@AI.T;x=np.clip((np.log2(np.maximum(x,1e-10))+12.47393)/16.5,0,1);x2=x*x;x4=x2*x2
    y=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232
    y=np.clip(y,0,1)**pw;lu=(y@np.array([.2126,.7152,.0722],'f4'))[...,None];y=lu+(y-lu)*sat;y=y@np.linalg.inv(AI).T;return np.clip(y,0,1) # display-encoded
W=dict(fireL=1,fireM=1,fireR=1,coal=1,moon=1,lamp=1,spot=1,fill=1)
if __name__=='__main__':
    ch=read(sys.argv[1]);w=dict(W)
    for a in sys.argv[3:]:
        k,v=a.split('=');w[k]=float(v)
    if 'list' in w:print(list(ch))
    import dn,time;t=time.time();al,nr=dn.aux(ch);al=dn.run(al,hdr=False);nr=dn.run(nr,hdr=False)
    G={g:dn.run(group(ch,g),al,nr,True) for g in W};print('dn',round(time.time()-t,1))
    I=sum(G[g]*w[g] for g in W);ex=w.get('ex',1.);a=[ch[x] for x in ch if x.endswith('Combined.A')][0].astype('f4')[...,None]
    I=I+(1-a)*np.array([.02,.035,.07],'f4')*w.get('sky',1)
    cv2.imwrite(sys.argv[2],(tone(I,ex)[:,:,::-1]*255+.5).astype('u1'))
    for g in W:print(g,round(float(group(ch,g).mean()),5),end=' ')
