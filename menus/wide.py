"""Wide screens for the inventory, containers and trade: python3 wide.py DIR menu.swf ...      (in place)
Gives the clip with a menu's shaded page and frame a class of its own, wide/HearthlightPage.as, which spreads the page and the menu around it over a screen
wider than 16:9. Nothing in the menu's own script changes. widepage.py draws the frame for such screens, plugin/wide/ takes the black bars away."""
import sys,os,subprocess,shutil;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1']
from movie import *
HERE=os.path.dirname(os.path.abspath(__file__))+'/wide/';W='/work/tmp/wide/';CLASS='HearthlightPage'
FLEX=os.environ.get('FLEX','/work/flex/lib/flex_sdk');PG=os.environ.get('PLAYERGLOBAL','/work/flex/playerglobal.swc')
def compiled():
    shutil.rmtree(W,ignore_errors=True);os.makedirs(W);o=W+'page.swf'
    r=subprocess.run(['java','-Xmx1g','-jar',FLEX+'/lib/mxmlc.jar','+flexlib='+FLEX+'/frameworks','-load-config=','-external-library-path='+PG,'-library-path=','-source-path='+HERE,'-externs=scaleform.gfx.Extensions','-static-link-runtime-shared-libraries=true','-debug=false','-optimize=true','-target-player=11.1.0','-swf-version=14','-output',o,HERE+CLASS+'.as'],capture_output=True,text=True)
    if not os.path.exists(o):raise SystemExit(r.stdout+r.stderr)
    L=[b for t,b,_ in unpack(open(o,'rb').read())[1] if t==82];assert len(L)==1 and b'visibleRect' in L[0];return L[0]
def page(ts):
    """the clip made of one quarter of shade, four times mirrored, and the frame"""
    R=[]
    for t,b,_ in ts:
        if t!=39:continue
        P=[obj(a,v) for a,v,_ in tags(b[4:],0) if a in(26,70)]
        if len(P)==5 and len({p[0] for p in P[:4]})==1 and all(p[3] and [abs(q) for q in p[3][:2]]==[1,1] and p[3][4:]==(960,540) for p in P[:4]):R.append(u16(b))
    assert len(R)==1,R;return R[0]
def go(path,abc):
    s=open(path,'rb').read();hd,ts=unpack(s)
    if any(t==76 and CLASS.encode()+b'\0' in b for t,b,_ in ts):return 'has it already'
    k=page(ts);out=[];last=max(i for i,x in enumerate(ts) if x[0]==82);sym=0
    for i,(t,b,h) in enumerate(ts):
        if t==76:
            ids=symbols_of(b);assert k not in ids,(k,ids[k]);b=w16(u16(b)+1)+b[2:]+w16(k)+CLASS.encode()+b'\0';h=tag(76,b)[:-len(b)];sym+=1
        out.append(h+b)
        if i==last:out.append(tag(82,abc))        # after the menu's own script: tools that look for that one take the first
    assert sym==1;d=(hd[8:] if hd[:3] in(b'FWS',b'CWS') else hd)+b''.join(out);import zlib
    open(path,'wb').write(b'CWS'+s[3:4]+w32(len(d)+8)+zlib.compress(d,9));return 'page is clip %d'%k
def symbols_of(b):
    R={};i=2
    for _ in range(u16(b)):k=u16(b,i);n,i=name(b,i+2);R[k]=n
    return R
if __name__=='__main__':
    abc=compiled()
    for f in sys.argv[2:]:print(f,go(os.path.join(sys.argv[1],f),abc))
