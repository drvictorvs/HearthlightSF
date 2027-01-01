"""The painted pieces as clips that a script can make: python3 pieces.py in.swf out.swf
Compiles as3/ with mxmlc, adds every picture with its nine cuts, the clips and their classes to the movie. The movie's own script is not touched here."""
import sys,os,re,subprocess,shutil,struct,glob;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font']
import numpy as np,cv2
from movie import *
from rack import Mov,rect_shape,put,SAFE
import dress as D,meters3 as M3
HERE=os.path.dirname(os.path.abspath(__file__))+'/';W='/work/tmp/skin/'
ROOT='HearthlightSkin';AS=[HERE+'as3/']      # enhanced-dialogue-interface/rows.py sets its own class, folders and pieces
FLEX=os.environ.get('FLEX','/work/flex/lib/flex_sdk');PG=os.environ.get('PLAYERGLOBAL','/work/flex/playerglobal.swc')
# name: material, width, height, corner across and down, all in units
SIGN={0:'plate',1:'sign:7a302a',2:'sign:2c5868',3:'sign:594870',4:'sign:42583c',5:'sign:8f6732',6:'sign:68628a'}
PIECES={'Overview':('panel',344,822,34,34),'Tree':('panel',817,822,34,34),'Detail':('panel',504,874,34,34),'Card':('panel/.6',364,170,24,24),
 **{'Head%d'%i:(s,785,44,14,14) for i,s in SIGN.items()},**{'Spine%d'%i:('enamel:'+c,8,90,0,12) for i,c in enumerate(('c79a58','b5453a','3c86a6','8468a6','6b8f5e','d19a4c','9c93c6'))},
 'Band0':('hide:6e6e6e',785,177,12,12),'Band1':('hide:333c40',785,177,12,12),'Band2':('hide:1f4044',785,177,12,12),'Band3':('hide:343250',785,177,12,12),'Band4':('hide:3d3a2a',785,177,12,12),
 'Row':('dark',312,96,14,14),'RowOpen':('plate',312,184,16,16),'Strip':('dark',1175,40,14,14),'Plate':('plate',134,34,12,12),'Well':('dark',232,34,12,12),'WellOn':('well',232,34,12,12),'Leaf':('choice',224,38,12,12),
 'Rank':('plate',470,110,16,16),'Tile':('plate',103,103,14,14),'Tube':('tube',238,10.2,16,0),'TubeShort':('tube',73.5,10.2,14,0),'TubeLong':('tube',988,10.2,20,0)}
# only in Fields of Expertise
FIELDS={'LeafWide':('choice',472,40,12,12),'WellWide':('dark',472,30,12,12),'PlateWide':('plate',472,30,12,12),**{n:('enamel:'+c,8,90,0,12) for n,c in dict(Bronze='c07b3c',Silver='b4bcc8',Gold='eab534',Diamond='8fd6ee',Onyx='202028').items()}}
def picture(spec,w,h):
    """BGRA float, and its pixels for each unit"""
    if spec=='tube':a,(bx,b)=M3.gauge(w-8,h-5.2);assert abs(bx-4)<.6 and abs(b-2.6)<.05,(bx,b);return a.astype(np.float32),a.shape[1]/w
    sc=2 if w*h<60000 else 1.5 if w*h<110000 else 1.3334
    if spec[:6]=='enamel':                                                    # a bar of glass enamel in a brass setting
        sc=4;H,W_=round(h*sc),round(w*sc);o=D.size(D.material('gilt',w,h,(0,0,0),sc),W_,H);c=D.unhx(spec[7:])[::-1];i=round(1.5*sc);y,x=np.mgrid[0:H,0:W_].astype(np.float32);u=(x-i)/(W_-2*i);v=(y-i)/(H-2*i);ins=(u>0)&(u<1)&(v>0)&(v<1)
        r=np.random.default_rng(int(c.sum()));n=cv2.GaussianBlur(r.normal(0,1,(H,W_)).astype(np.float32),(0,0),9);n/=np.abs(n).max();t=.62+.42*np.exp(-((u-.34)/.22)**2)-.30*np.clip((u-.62)/.38,0,1)+.10*n;e=c*t[...,None]+np.array((205,232,250),np.float32)*(.50*np.exp(-((u-.27)/.085)**2)*np.clip(.55+.7*n,0,1)*np.clip((.5-np.abs(v-.5))*14,0,1))[...,None]
        edge=np.clip(np.minimum(np.minimum(x-i,W_-1-i-x),np.minimum(y-i,H-1-i-y))/3.,0,1)[...,None];o[...,:3]=np.where(ins[...,None],e*(.35+.65*edge),o[...,:3]);return np.clip(o,0,255),sc
    if spec=='well':o=picture('dark',w,h)[0].copy();g=cv2.GaussianBlur(o[...,3],(0,0),1);y,x=np.mgrid[0:o.shape[0],0:o.shape[1]].astype(np.float32);d=np.minimum(np.minimum(x,o.shape[1]-1-x),np.minimum(y,o.shape[0]-1-y));k=np.exp(-(d/5.)**2)[...,None];o[...,:3]=np.clip(o[...,:3]*(1+k*1.6)+np.array((40,130,215),np.float32)*k*.55,0,255);return o,sc
    return D.material(spec,w,h,(60,60,60),sc),sc
def compiled():
    shutil.rmtree(W,ignore_errors=True);os.makedirs(W+'src')
    for d in AS:
        for f in glob.glob(d+'*.as'):
            if d==HERE+'as3/' and ROOT!='HearthlightSkin' and not f.endswith('HearthlightPiece.as'):continue
            shutil.copy(f,W+'src/')
    for n,(s,w,h,cx,cy) in {**PIECES,**FIELDS}.items():open(W+'src/Hearthlight%s.as'%n,'w').write('package\n{\n   public class Hearthlight%s extends HearthlightPiece\n   {\n      public function Hearthlight%s()\n      {\n         super(%s,%s,%s,%s);\n      }\n   }\n}\n'%(n,n,w,h,cx or 0,cy or 0))
    r=subprocess.run(['java','-Xmx1g','-jar',FLEX+'/lib/mxmlc.jar','+flexlib='+FLEX+'/frameworks','-load-config=','-external-library-path='+PG,'-library-path=','-source-path='+W+'src','-static-link-runtime-shared-libraries=true','-debug=false','-optimize=true','-target-player=11.1.0','-swf-version=14','-output',W+'skin.swf',W+'src/'+ROOT+'.as'],capture_output=True,text=True)
    if not os.path.exists(W+'skin.swf'):raise SystemExit(r.stdout+r.stderr)
    hd,ts=unpack(open(W+'skin.swf','rb').read());L=[b for t,b,_ in ts if t==82];assert L;return L
def add(src,dst):
    M=Mov(src);out=[];links=[];fields=any(x[0]==82 and b'RdPrDraw' in x[1] for x in M.ts)
    for n,(s,w,h,cx,cy) in (dict(PIECES,**FIELDS) if fields else PIECES).items():
        a,sc=picture(s,w,h);a=D.size(a,round(w*sc),round(h*sc));ref,t=D.pic(M,a);out.append(t);L=[]
        def shp(r):k=next(M.ids);out.append(rect_shape(k,ref,r,(0,0,w,h)));L.append(k)
        shp((0,0,w,h));o=.5
        whole=cx is None                                                       # a picture that is only shown whole
        X=((0,cx),(cx-o,w-2*cx+2*o),(w-cx,cx)) if cx else ((0,w/3),(w/3,w/3),(w*2/3,w/3));Y=((0,cy),(cy-o,h-2*cy+2*o),(h-cy,cy)) if cy else None
        for r in range(0 if whole else 3):
            for c in range(3):
                if Y:shp((X[c][0],Y[r][0],X[c][1],Y[r][1]))
                else:shp((X[c][0],0,X[c][1],h) if r==1 else (X[c][0],0,.1,.1))      # only as tall as it is: the middle row does all
        k=next(M.ids);out.append(tag(39,w16(k)+w16(1)+b''.join(put(q,i+1) for i,q in enumerate(L))+tag(1,b'')+tag(0,b'')));links.append((k,'Hearthlight'+n))
    abc=compiled();r=[]
    for x in M.ts:
        if x[0]==82 and out:r+=[[0,t,'raw'] for t in out]+[x]+[[82,b,None] for b in abc];out=None;continue   # after the menu's own script: tools that look for that one take the first
        if x[0]==76:x=[76,w16(u16(x[1])+len(links))+x[1][2:]+b''.join(w16(k)+n.encode()+b'\0' for k,n in links),None]
        r.append(x)
    assert out is None;b=b''.join(t if h=='raw' else h+t if h is not None else tag(a,t) for a,t,h in r)
    from tint3 import pack
    open(dst,'wb').write(pack(M.raw,M.hd,[b]));return len(links)
if __name__=='__main__':print(add(*sys.argv[1:3]),'pieces',os.path.getsize(sys.argv[2])>>10,'KB')
