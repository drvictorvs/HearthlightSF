"""Enhanced Dialogue Interface lays Hearthlight's plates behind its lines: python3 rows.py in.swf out.swf
One call is added at the end of the method that draws the ground of a line (P-code); nothing of the mod's logic changes. Then the plates and their class come in,
with the tools of the patch for Skill Menu UI Overhaul. A part that is not found stops the build."""
import sys,os;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font'];H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../skill-menu-ui-overhaul')
import pcode as P,pieces as S
from benches import text
CLS='Seb263.DialogueEntryUtil';FN='applyBackgroundSettings'
LINES={'Line':('choice',900,58,14,14),'Refused':('sign:6e3a2c',900,58,14,14)}      # material, width, height, corner across and down
def call(t):
    m=text(t,FN);L=m.rstrip('\n').split('\n');at=lambda *q:[i for i in range(len(L)) if [x.strip() for x in L[i:i+len(q)]]==list(q)]
    # the registers that the new call reads: the mod's sprite, the colour and the opacity
    assert at('coerce QName(PackageNamespace("flash.display"),"Sprite")','setlocal2') and len(at('coerce_s','setlocal3'))==6 and len(at('convert_d','setlocal 4'))==6,'another version of the mod'
    e=at('returnvoid','end ; code');assert len(e)==1
    box='QName(PrivateNamespace("Seb263:DialogueEntryUtil"),"backgroundData")';assert box in m
    L[e[0]:e[0]]=['getlex QName(PackageNamespace(""),"HearthlightDialogue")','getlocal2','getlex '+box,'getlocal3','getlocal 4','callpropvoid QName(PackageNamespace(""),"row"), 4']
    return '\n'.join(L)+'\n'
def run(src,dst):
    b,_=P.bodies(src);k=[c for c in b if c[1]==FN];assert len(k)==1,k
    os.makedirs('/work/ffdec/w',exist_ok=True);P.replace(src,dst+'.t',CLS,[(b[k[0]],call(P.export(src,CLS,'/work/ffdec/dialogue')))])
    S.ROOT='HearthlightDialogue';S.AS=[S.HERE+'as3/',H+'/as3/'];S.PIECES=LINES;n=S.add(dst+'.t',dst);os.remove(dst+'.t');return n
if __name__=='__main__':print(run(*sys.argv[1:3]),'plates',os.path.getsize(sys.argv[2])>>10,'KB')
