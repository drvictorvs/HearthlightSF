import sys; sys.path.insert(0,'/work/core/rev')
from keys_tab import *
K=set(table()[2]); F=HEAP+0x20000
def sid(fill,flags,batch):
    mu.mem_write(F,struct.pack('<I',flags)); return call(0x2ad2670,HAL,fill,F,batch)&0xffffffff
FILL={0:'none',1:'mask',2:'solid',3:'vcolor',4:'vcolor EA',5:'texture',6:'texture EA',7:'tex+vcolor',8:'tex+vcolor EA',9:'2tex',10:'2tex EA',11:'uvtex',12:'12',13:'13'}
if __name__=='__main__':
    # which blend / mask / other values give hits for the everyday case (solid EA, single)
    for name,s in(('vcolor EA single',sid(4,0,0)),('texture EA batched',sid(6,0,1))):
        ok=[(bl,mk,f2,m208) for bl in range(0x13) for mk in range(6) for f2 in(0,1) for m208 in((0,0),(1,2)) if key(s,bl,m208[0],m208[1],mk,f2) in K]
        print(name,hex(s),len(ok)); print('  blends',sorted({o[0] for o in ok}),'masks',sorted({o[1] for o in ok}),'f200',sorted({o[2] for o in ok}),'f208',sorted({o[3] for o in ok}))
