"""Reads the game's .strings, .dlstrings and .ilstrings files."""
import struct
def load(p):
    """-> list of (id, offset), dict offset->bytes, header raw"""
    d=open(p,'rb').read();n,s=struct.unpack('<II',d[:8]);il=not p.endswith('.strings')
    base=8+8*n;ents=[struct.unpack('<II',d[8+8*i:16+8*i]) for i in range(n)];T={}
    for i,o in ents:
        if o in T:continue
        q=base+o
        if il: L=struct.unpack('<I',d[q:q+4])[0];T[o]=d[q+4:q+4+L]
        else: T[o]=d[q:d.index(b'\0',q)+1]
    return d,ents,T
def texts(p):
    d,e,T=load(p);return {i:T[o].rstrip(b'\0').decode('utf-8','surrogateescape') for i,o in e}
