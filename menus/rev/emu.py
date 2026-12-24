from sfre import *
from unicorn import *
from unicorn.x86_const import *
BASE=pe.OPTIONAL_HEADER.ImageBase
mu=Uc(UC_ARCH_X86,UC_MODE_64)
sz=(pe.OPTIONAL_HEADER.SizeOfImage+0xfffff)&~0xfffff
mu.mem_map(BASE,sz)
for v,n,p,q in S:
    if q:mu.mem_write(BASE+v,D[p:p+min(q,max(n,q))])
STK=0x10000000;mu.mem_map(STK,0x100000);HEAP=0x20000000;mu.mem_map(HEAP,0x1000000);RET=0x30000000;mu.mem_map(RET,0x1000)
def call(rva,*a,stop=None,count=200000):
    sp=STK+0x80000;mu.mem_write(sp,struct.pack('<Q',RET));mu.reg_write(UC_X86_REG_RSP,sp)
    for r,x in zip((UC_X86_REG_RCX,UC_X86_REG_RDX,UC_X86_REG_R8,UC_X86_REG_R9),a):mu.reg_write(r,x&(1<<64)-1)
    mu.emu_start(BASE+rva,BASE+stop if stop else RET,count=count)
    return mu.reg_read(UC_X86_REG_RAX)
HAL=HEAP;MT=HEAP+0x10000
def key(shader,blend=0x12,f208=0,mt=0,mask=0,f200=0):
    w=lambda o,v:mu.mem_write(HAL+o,struct.pack('<I',v))
    w(0x1318,shader);w(0x204,blend);w(0x208,f208);w(0x1f0,mask);w(0x200,f200)
    mu.mem_write(HAL+0x1200,struct.pack('<Q',MT))
    for i in range(32):mu.mem_write(MT+i*24+4,struct.pack('<I',mt))
    call(0x2acaa70,HAL,stop=0x2acabe4)
    return mu.reg_read(UC_X86_REG_R10)
if __name__=='__main__':
    for s in(0x300000,0x300001,0x300400,0x300800,0x302000,0x302400,0x302800,0x280000,0x2a0000,0x308000,0x350000,0x344000,0x200000,0x380000,0x180004,0x1a0002):
        i=call(0x2b86930,s)&0xffffffff;f=call(0x2ac86a0,i)
        print('%x idx %x feature %x  key(blend12) %x  key(blend0) %x key(blend1) %x'%(s,i,f,key(s),key(s,0),key(s,1)))
