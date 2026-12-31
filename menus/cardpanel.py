"""The item card's panel for effects and mods, at every height: python3 cardpanel.py DIR|FILE...     (in place, after safe.py and steady.py)
The menu's script sets the height of Content_mc.BGMods_mc.Internal_mc to that of the text, which pressed the one picture and its rims flat.
Now the clip has a frame for every 2 units of height, each cut from the top of a tall panel with the foot set on, and a class of its own
(card/HearthlightPanel.as) that turns a height into the frame. The menu's own script stays as it is. A file without such a panel, or with it done, is left alone."""
import sys,os,glob,subprocess;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1']
import wide
from rack import *
from resize import extend
import parts3 as P3
HERE=os.path.dirname(os.path.abspath(__file__))+'/card/';W='/work/tmp/cardpanel/';CLASS='HearthlightPanel'
LOW,STEP,HIGH=40,2,640;CAP=24.;FADE=6.
def compiled():
    os.makedirs(W,exist_ok=True);o=W+'panel.swf'
    r=subprocess.run(['java','-Xmx1g','-jar',wide.FLEX+'/lib/mxmlc.jar','+flexlib='+wide.FLEX+'/frameworks','-load-config=','-external-library-path='+wide.PG,'-library-path=','-source-path='+HERE,'-static-link-runtime-shared-libraries=true','-debug=false','-optimize=true','-target-player=11.1.0','-swf-version=14','-output',o,HERE+CLASS+'.as'],capture_output=True,text=True)
    if r.returncode:raise SystemExit(r.stdout+r.stderr)
    L=[b for t,b,_ in unpack(open(o,'rb').read())[1] if t==82];assert len(L)==1;return L[0]
def run(path,abc):
    M=Mov(path);D=[b for t,b,_ in M.ts if t==39 and b'BGMods_mc\0' in b]
    if CLASS in M.cls or not D:return 0
    P=[obj(a,v) for a,v,_ in tags(D[0],4) if a in(26,70)];o=next(o for o in P if o[1]=='BGMods_mc');wx=o[3][0]
    k=next(obj(a,v)[0] for a,v,_ in tags(M.db[o[0]][1],4) if a in(26,70) and obj(a,v)[1]=='Internal_mc');assert k not in M.cls.values()
    c=next(obj(a,v) for a,v,_ in tags(M.db[k][1],4) if a in(26,70));q=shape(*M.db[c[0]][:2])[0];w=(q[1]-q[0])/20*c[3][0]      # its width as the script knows it
    big=w*wx>400;base=236 if big else 170;p=P3.cut('panel',w*wx,base,plain=not big);sy=p.shape[0]/base;p=np.clip(extend(p.astype(np.float32),round(HIGH*sy),0),0,255);ref,t=M.pic(p);T=[t];n=round(CAP*sy);f=p[-n:].astype(np.float32);f[...,3]*=np.clip((np.arange(n)+.5)/(FADE*sy),0,1)[:,None]
    r2,t=M.pic(f);foot=next(M.ids);T+=[t,rect_shape(foot,r2,(0,0,w,CAP))];b=[]
    N=(HIGH-LOW)//STEP+1
    for i in range(N):
        h=LOW+STEP*i;s=next(M.ids);T.append(rect_shape(s,ref,(0,0,w,h-CAP+FADE+2),(0,0,w,HIGH)))
        b+=[put(s,1,(1,1,0,0),SAFE,i>0),put(None if i else foot,2,(1,1,0,h-CAP),SAFE,i>0),tag(1,b'')]
    x=M.db[k];x[1]=w16(k)+w16(N)+b''.join(b)+tag(0,b'');x[2]=None;M.before(k,*T)
    last=max(i for i,x in enumerate(M.ts) if x[0]==82);y=[x for x in M.ts if x[0]==76];assert len(y)==1;y=y[0];y[1]=w16(u16(y[1])+1)+y[1][2:]+w16(k)+CLASS.encode()+b'\0';y[2]=None
    M.ts.insert(last+1,[82,abc,None]);open(path,'wb').write(M.out());print(os.path.basename(path),'panel',k,'width',round(w*wx),N,'heights');return 1
if __name__=='__main__':
    abc=compiled()
    for a in sys.argv[1:]:
        for p in sorted(glob.glob(glob.escape(a)+'/*.swf')+glob.glob(glob.escape(a)+'/*.gfx')) if os.path.isdir(a) else [a]:run(p,abc)
