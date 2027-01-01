"""Hearthlight for Horizon Ship Builder: python3 shipbuilder.py in.swf out.swf
Its panels are all drawn by one kit of parts (HsbKit). The pen takes the place of every Graphics in it; each part has a fixed colour, which stands for a material now."""
import sys,os,re;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,'/work/core','/work/core/hl','/work/core/s1','/work/core/font',H+'/../skill-menu-ui-overhaul']
from pmethods import *
import look
import signs as sg
# ours for the kit's colours; the first six are told apart by the pen. The ship's own paints are not touched
KIT={0x0B1016:0x161A1B,0x192027:0x1D1915,0x0E1419:0x120E0B,0x060A0E:0x120E0B,0x142D33:0x4A2618,0x1A2128:0x2E2018,0xE8C547:0xE2AE5E,0x4FD1BE:0xE2AE5E,
 0x22292E:0x46341F,0x3A444B:0x6A4F2E,0x181E24:0x1F1A15,0x1F2429:0x2A2118,0xF2F4F5:0xFFEED0,0xB4BBC0:0xDCC8A4,0x8A9298:0xB9A27F,0x5C646A:0x8A7558,0x59626A:0x8A7558,
 0x6FE3A6:0xA3C77F,0x16302A:0x22301A,0xFF6A6A:0xE97A5C,0x34191D:0x3A1A14,0x1D2328:0x3A2C1C,0x14191E:0x1B1612,0x13181D:0x1A1511,0x14181C:0x19140F,0x12181E:0x18130F,0x0E151C:0x17120E,
 0x262D33:0x33271B,0x2A3238:0x3A2D1F,0x222A30:0x2C2219,0x3A4148:0x5A452C,0x3A4248:0x5A452C,0x3C4A54:0x5F4A30,0x8D959B:0xBCA583,0xB8BEC2:0xDCC8A4,0xC5CCD1:0xE0CCA6,0xC9D0D4:0xE6D4B2,0xD6DBDF:0xEBD9B8,0xB4C0C6:0xDCC8A4,0xD8E2E8:0xEBD9B8}
def build(src,dst):
    b,_=P.bodies(src);C=sorted({k[0].rstrip('$') for k in b if k[0] and k[0].startswith(('Hsb','HorizonShipBuilder')) and 'Probe' not in k[0]});X={};n=0
    for c in C:
        M=methods(src,c);E={}
        for f,t in M.items():
            if f in('iinit','cinit') or f.startswith(('iinit','cinit')) or not f:continue
            L=t.split('\n');o=[];k=0
            for l in L:
                if G.match(l):o+=['getlex '+INK,'swap','callproperty '+PUB%'kit'+', 1'];k+=1
                else:o.append(l)
            if k:E[f]=head('\n'.join(o),maxstack=int(re.search(r'(?m)^maxstack (\d+)',t)[1])+2);n+=k
        if c=='HsbKit':
            pre=''.join(re.findall(r'(?m)^param .*\n',M['card']));assert pre.count('\n')==6,'another version of the ship builder'
            op=next(l for l in M['card'].split('\n') if l.startswith('getproperty') and '"opacity"' in l)
            E['card']=body(M['card'],'\n'.join(['getlocal0','pushscope','getlex '+INK,'getlocal1','getlocal2','getlocal3','getlocal 4','getlocal 5','getlocal 6','getlocal0',op,'callpropvoid '+PUB%'kitCard'+', 7','returnvoid']),12)
            E['outline']=first(M['outline'],'\n'.join(['getlex '+INK,'getlocal1','getlocal2','getlocal3','getlocal 4','getlocal 5','getlocal 7','callproperty '+PUB%'edged'+', 6','iffalse hlgo','returnvoid','hlgo:']),8)
            E=sg.builder(M,E)
        if c=='HsbHangar':
            t=E.get('paintSystems') or M['paintSystems'];L=t.split('\n')      # the steps of the power meters in Ship Services: flat boxes, and too high for the pen to see cells in them
            e=next(i for i in range(next(i for i,l in enumerate(L) if '"PIP_EMPTY"' in l),len(L)) if L[i].startswith('callpropvoid') and '"fill"' in L[i])
            s=max(i for i in range(e) if L[i]=='getlocal1' and next(l for l in L[i+1:] if not l.startswith('debug'))=='getlocal2')
            L[s]='getlex '+INK;L[e]='callpropvoid '+PUB%'bead'+', 8';E['paintSystems']='\n'.join(L)
        if E:X[c]=E
    print({c:len(E) for c,E in X.items()},n,'pens')
    setmany(src,dst+'.1',X);print('graphics',look.dynamic(dst+'.1'),'colours',look.warm(dst+'.1',KIT),'pieces',look.add(dst+'.1',dst,signs=(sg.PARTS,sg.PSCALES)));os.remove(dst+'.1')
if __name__=='__main__':build(sys.argv[1],sys.argv[2]);print(os.path.getsize(sys.argv[2])>>10,'KB')
