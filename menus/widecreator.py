"""The character creator on wide screens: python3 widecreator.py DIR chargenmenu.swf ...      (in place; needs the Flex SDK like wide.py)
Works on the game's menu and on CharGenMenu's. Its page is a sheet with a window for the character, and every part of it is as wide as the stage.
- each of those parts gets a clip around it with the part once in its place and once mirrored on either side: leather, rails and lines go on beyond the stage,
  and the window does too. Nobody sees the two mirrored ones on 16:9 or between the game's black bars
- one of the clips that is there all the time has the class wide/HearthlightMirror.as, which tells the game the character's place on a wide screen
Nothing else moves, names and order of the clips stay. A menu that was done already is left alone."""
import sys,os,subprocess,zlib;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1']
from movie import *
from theme import cxform
HERE=os.path.dirname(os.path.abspath(__file__))+'/wide/';W='/work/tmp/wide/'
FLEX=os.environ.get('FLEX','/work/flex/lib/flex_sdk');PG=os.environ.get('PLAYERGLOBAL','/work/flex/playerglobal.swc')
CLASS='HearthlightMirror';SCENE='ChargenPaperdollSceneRect_mc'
def compiled():
    os.makedirs(W,exist_ok=True);o=W+'mirror.swf'
    if os.path.exists(o):os.remove(o)
    r=subprocess.run(['java','-Xmx1g','-jar',FLEX+'/lib/mxmlc.jar','+flexlib='+FLEX+'/frameworks','-load-config=','-external-library-path='+PG,'-library-path=','-source-path='+HERE,'-externs=scaleform.gfx.Extensions','-static-link-runtime-shared-libraries=true','-debug=false','-optimize=true','-target-player=11.1.0','-swf-version=14','-output',o,HERE+CLASS+'.as'],capture_output=True,text=True)
    if not os.path.exists(o):raise SystemExit(r.stdout+r.stderr)
    L=[b for t,b,_ in unpack(open(o,'rb').read())[1] if t==82];assert len(L)==1 and CLASS.encode() in L[0];return L[0]
def symbols(b):
    R={};i=2
    for _ in range(u16(b)):k=u16(b,i);n,i=name(b,i+2);R[k]=n
    return R
def mirrored(x):
    """a matrix that turns left and right round, x in twips"""
    n=18;v=[-65536,65536];m=max(abs(x).bit_length()+1,1);s='1'+format(n,'05b')+''.join(format(a&((1<<n)-1),'0%db'%n) for a in v)+'0'+format(m,'05b')+format(x&((1<<m)-1),'0%db'%m)+'0'*m
    s+='0'*(-len(s)%8);return bytes(int(s[i:i+8],2) for i in range(0,len(s),8))
def place(ch,d,m=None):
    """with a tint that changes nothing to the eye, because the game can't draw every picture without one (safe.py)"""
    return tag(26,bytes([14 if m else 10])+w16(d)+w16(ch)+(m or b'')+cxform((256,256,256,255),(0,0,0,0)))
def go(path,abc):
    s=open(path,'rb').read();hd,ts=unpack(s)
    if any(t==82 and CLASS.encode() in b for t,b,_ in ts):return 'has it already'
    S={};used={u16(b) for t,b,_ in ts if len(b)>1};free=(i for i in range(40000,65000) if i not in used);sym={};kids={}
    for t,b,_ in ts:
        if t in(2,22,32,83):
            r=rect(b,2)[0]
            if r[1]-r[0]>1900*20:S[u16(b)]=r
        if t==39:kids[u16(b)]=[(a,v) for a,v,_g in tags(b[4:],0)]
        if t==76:sym.update(symbols(b))
    # the stage's edges in each part's own measure: most count from the left edge, the lower bar from the middle
    edges={}
    for k,r in S.items():
        if abs(r[0])<60 and abs(r[1]-38400)<60:edges[k]=(0,38400)
        elif abs(r[0]+19200)<60 and abs(r[1]-19200)<60:edges[k]=(-19200,19200)
        else:raise SystemExit('%s: part %d is %s wide and not where the stage is'%(path,k,(r[0]/20,r[1]/20)))
    menu=next(k for k,n in sym.items() if n=='CharGenMenu');P={}
    for a,v in kids[menu]:
        if a in(26,70):o=obj(a,v);P.setdefault(o[2],[]).append((o[0],o[1]))
        elif a in(5,28):P.setdefault(u16(v,2 if a==5 else 0),[]).append('removed')
    assert any(SCENE in(q[1] for q in L if q!='removed') for L in P.values()),'no place for the character'
    always=[L[0][0] for d,L in sorted(P.items()) if len(L)==1 and L[0][0] in kids and L[0][0] not in sym and any(a in(26,70) and obj(a,v)[0] in S for a,v in kids[L[0][0]])]
    keep=obj(*next((a,v) for a,v in kids[always[0]] if a in(26,70) and obj(a,v)[0] in S))[0];new={k:next(free) for k in S}
    out=[];last=max(i for i,x in enumerate(ts) if x[0]==82);n=0
    for i,(t,b,h) in enumerate(ts):
        if t==39:
            q=[]
            for a,v,g in tags(b[4:],0):
                if a in(26,70):
                    o=obj(a,v)
                    if o[0] in new:j=3 if a==26 else 4;assert u16(v,j)==o[0];v=v[:j]+w16(new[o[0]])+v[j+2:];g=tag(a,v)[:-len(v)];n+=1
                q.append(g+v)
            b=b[:4]+b''.join(q);h=tag(39,b)[:-len(b)]
        if t==76:
            assert new[keep] not in sym;b=w16(u16(b)+1)+b[2:]+w16(new[keep])+CLASS.encode()+b'\0';h=tag(76,b)[:-len(b)]
        out.append(h+b)
        if t in(2,22,32,83) and u16(b) in new:
            k=u16(b);a,z=edges[k];out.append(tag(39,w16(new[k])+w16(1)+place(k,1)+place(k,2,mirrored(2*a))+place(k,3,mirrored(2*z))+tag(1,b'')+tag(0,b'')))
        if i==last:out.append(tag(82,abc))        # after the menu's own script: tools that look for that one take the first
    d=(hd[8:] if hd[:3] in(b'FWS',b'CWS') else hd)+b''.join(out);r=b'CWS'+s[3:4]+w32(len(d)+8)+zlib.compress(d,9);unpack(r);open(path,'wb').write(r)
    return '%d parts in %d places go on beside the stage, the character\'s place is kept by part %d'%(len(new),n,keep)
if __name__=='__main__':
    abc=compiled()
    for f in sys.argv[2:]:print(f,go(os.path.join(sys.argv[1],f),abc))
