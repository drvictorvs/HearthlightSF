import sys;sys.path[:0]=['/work/core/s1']
import importlib.util
sp=importlib.util.spec_from_file_location('avm','/work/core/hl/abc.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
from tools22 import *
from movie import *
hd,ts=unpack(open('/work/tmp/prev24/mainmenu.swf','rb').read())
A=m.ABC([b for t,b,_ in ts if t==82][0])
N={0x60:'getlex',0x5d:'findpropstrict',0x5e:'findproperty',0x61:'setproperty',0x66:'getproperty',0x68:'initproperty',0x46:'callproperty',0x4f:'callpropvoid',0x4a:'constructprop',0x59:'getdescendants',0x65:'getscopeobject',0x2c:'pushstring',0x24:'pushbyte',0x25:'pushshort',0x26:'true',0x27:'false',0x20:'null',0x2d:'pushint',0xd0:'this',0xd1:'l1',0xd2:'l2',0xd3:'l3',0x10:'jump',0x11:'iftrue',0x12:'iffalse',0x13:'ifeq',0x14:'ifne',0x47:'retvoid',0x48:'ret',0x96:'not',0xab:'eq',0x62:'getlocal',0x63:'setlocal',0x41:'call',0x6c:'getslot',0x6d:'setslot',0x80:'coerce',0x86:'astype',0x45:'callsuper',0x49:'constructsuper'}
mn={0x60,0x5d,0x5e,0x61,0x66,0x68,0x59,0x80,0x86};mc={0x46,0x4f,0x4a,0x45,0x4e};one={0x25,0x2d,0x2e,0x2f,0x62,0x63,0x41,0x42,0x49,0x6c,0x6d,0x55,0x56,0x5a,0x92,0x94,0x58,0x40,0x08,0x65*0,0xc2,0xc3,0x53,0x31,0xf0,0xf1}
def dump(p,l):
    s=A;s.i=p;o=[]
    while s.i<p+l:
        at=s.i-p;op=s.b[s.i];s.i+=1;n=N.get(op,'%02x'%op)
        if op in mn:o.append((at,n,s.mn[s.u30()][0]))
        elif op in mc:x=s.mn[s.u30()][0];o.append((at,n,x+'/%d'%s.u30()))
        elif op==0x2c:o.append((at,n,repr(s.str[s.u30()])))
        elif op==0x24:o.append((at,n,s.b[s.i]));s.i+=1
        elif op==0x65:o.append((at,n,s.b[s.i]));s.i+=1
        elif op in one:o.append((at,n,s.u30()))
        elif op==0x32:o.append((at,'hasnext2',(s.u30(),s.u30())))
        elif op==0xef:s.i+=1;s.u30();s.i+=1;s.u30()
        elif 0x0c<=op<=0x1a:
            v=int.from_bytes(s.b[s.i:s.i+3],'little');v-=(v>>23)<<24;s.i+=3;o.append((at,n if n[0]!='1' else 'if%02x'%op,'->%d'%(s.i-p+v)))
        elif op==0x1b:
            s.i+=3;c=s.u30();s.i+=3*(c+1);o.append((at,'switch',c))
        else:o.append((at,n,''))
    return o
for k,(c,n) in A.methods.items():
    if k not in A.body:continue
    p,l,*_=A.body[k];d=dump(p,l)
    ix=[i for i,x in enumerate(d) if 'ngagement' in str(x[2])]
    if ix:
        print('##',c,n,l)
        if n=='<init>' :continue
        for i in range(max(0,ix[0]-14),min(len(d),ix[-1]+12)):print('  ',*d[i])
