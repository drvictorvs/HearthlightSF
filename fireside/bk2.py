import struct,sys
def info(p):
    d=open(p,'rb').read(65536); import os
    sig=d[:4]; size,frames,largest,frames2,w,h,num,den,flags,nt=struct.unpack('<10I',d[4:44])
    o=44; tr=[]
    if sig[:3]==b'KB2' and sig[3:4] in b'ijk': o+=4
    a=[struct.unpack('<I',d[o+4*i:o+4*i+4])[0] for i in range(nt)]; o+=4*nt
    b=[struct.unpack('<HH',d[o+4*i:o+4*i+4]) for i in range(nt)]; o+=4*nt
    c=[struct.unpack('<I',d[o+4*i:o+4*i+4])[0] for i in range(nt)]; o+=4*nt
    off=struct.unpack('<40I',d[o:o+160])
    keys=[i for i,x in enumerate(off) if x&1]
    print(os.path.basename(p),os.path.getsize(p),sig,'frames',frames,f'{w}x{h}',f'{num/den:.3f}fps',f'{frames*den/num:.2f}s','flags',hex(flags),'tracks',nt,b,c,'keys<40',keys, 'MB/s',round(os.path.getsize(p)/(frames*den/num)/1e6,2))
for p in sys.argv[1:]: info(p)
