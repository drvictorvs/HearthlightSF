"""Gives every script block (DoABC tag) of a movie a name of its own: python3 blocknames.py DIR|FILE...     (in place, the last step; --check only looks)
The game knows a block by the movie's path and the block's name. A second block with a name that is there already is taken for the first one and is never read
(Starfield.exe 1.16.244, +33699b0), so its classes don't exist and the clips linked to them fail. The Flex compiler calls every block "frame1", so a movie
that gets two of our classes at different steps would lose the second. Players such as Ruffle read both, so a test outside the game doesn't show it.
Blocks without a name are safe: the game numbers them. Needs nothing but Python, so the installer's script uses it too."""
import sys,os,zlib,struct
def movie(p):
    s=open(p,'rb').read();return s,(zlib.decompress(s[8:]) if s[:1]==b'C' else s[8:])
def blocks(r):
    """[(start of the tag, start of its body, end, name)] of the script blocks"""
    i=(5+4*(r[0]>>3)+7)//8+4;L=[]
    while i<len(r):
        a=i;h=struct.unpack_from('<H',r,i)[0];i+=2;n=h&63
        if n==63:n=struct.unpack_from('<I',r,i)[0];i+=4
        if h>>6==82:L.append((a,i,i+n,r[i+4:r.index(b'\0',i+4)]))
        i+=n
        if not h:break
    return L
def doubles(r):
    """the blocks that the game wouldn't read"""
    seen=set();D=[]
    for b in blocks(r):
        if b[3] and b[3] in seen:D.append(b)
        seen.add(b[3])
    return D
def run(p):
    s,r=movie(p);D=doubles(r)
    if not D:return 0
    have={b[3] for b in blocks(r)};n=1;o=[];at=0
    for a,i,e,name in D:
        while b'Hearthlight%d'%n in have:n+=1
        new=b'Hearthlight%d'%n;have.add(new);b=r[i:i+4]+new+r[i+4+len(name):e];o+=[r[at:a],struct.pack('<HI',82<<6|63,len(b)),b];at=e
    r=b''.join(o)+r[at:];assert not doubles(r)
    open(p,'wb').write(s[:4]+struct.pack('<I',len(r)+8)+(zlib.compress(r,0 if s[8:10]==b'\x78\x01' else 9) if s[:1]==b'C' else r));return len(D)
def files(A):
    for a in A:
        if os.path.isdir(a):
            for d,_,F in os.walk(a):yield from (os.path.join(d,f) for f in sorted(F) if f.endswith(('.swf','.gfx')))
        else:yield a
if __name__=='__main__':
    A=[a for a in sys.argv[1:] if a!='--check'];n=0
    for p in files(A):
        k=len(doubles(movie(p)[1])) if '--check' in sys.argv else run(p)
        if k:n+=1;print(p,k)
    print('movies with script blocks of the same name:',n,'' if '--check' in sys.argv else '(renamed)')
    if n and '--check' in sys.argv:raise SystemExit(1)
