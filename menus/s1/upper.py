"""Find the scripts' display-only upper-casing by pattern instead of by known hash, so it works on the game's own files."""
import re,sys,importlib.util
sp=importlib.util.spec_from_file_location('avm','/work/hl/abc.py');avm=importlib.util.module_from_spec(sp);sp.loader.exec_module(avm)
U=rb'(?:[\x80-\xff]{0,4}[\x00-\x7f])'
P=re.compile(rb'(?s)\x12...\x29([\xd1\xd2])\x24\x00\x46('+U+rb')\x01\x2c('+U+rb')\xab\x96\x12...([\xd1\xd2])(\x46('+U+rb')\x00)\x85[\xd5\xd6][\xd0\xd1]')
def u30(b):
    n=k=0
    for v in b:n|=(v&127)<<k;k+=7
    return n
def spans(b):
    A=avm.ABC(b);out=[]
    for m in P.finditer(b):
        if m[1]!=m[4] or A.mn[u30(m[2])][0]!='charAt' or A.str[u30(m[3])]!='$' or A.mn[u30(m[6])][0]!='toUpperCase':continue
        out.append([m.start(5),m.end(5)-m.start(5)])
    return out
