import pefile,capstone,sys,struct
P=[l for l in __import__('subprocess').run("find -L /work/input -name Starfield.exe -size +90M",shell=True,capture_output=True,text=True).stdout.split('\n') if l][0]
pe=pefile.PE(P,fast_load=True);D=open(P,'rb').read();S=[(s.VirtualAddress,s.Misc_VirtualSize,s.PointerToRawData,s.SizeOfRawData) for s in pe.sections]
def off(r):
    for v,n,p,q in S:
        if v<=r<v+max(n,q):return p+r-v
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64)
pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_EXCEPTION']])
import bisect
o=off(pe.OPTIONAL_HEADER.DATA_DIRECTORY[3].VirtualAddress);n=pe.OPTIONAL_HEADER.DATA_DIRECTORY[3].Size//12;F=[struct.unpack_from('<III',D,o+12*i) for i in range(n)];B=[f[0] for f in F]
def func(r):
    f=F[bisect.bisect_right(B,r)-1];return f[0],f[1]
def dis(a,b,mark=()):
    for i in md.disasm(D[off(a):off(a)+b-a],a):print(('>>' if i.address in mark else '  ')+'%x: %s %s'%(i.address,i.mnemonic,i.op_str))
if __name__=='__main__':
    for x in sys.argv[1:]:
        r=int(x,16);a,b=func(r);print('== func %x-%x'%(a,b));dis(max(a,r-0x90) if b-a>0x300 else a,min(b,r+0x60) if b-a>0x300 else b,(r,))
