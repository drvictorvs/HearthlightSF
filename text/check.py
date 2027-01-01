"""Checks what sentencecase.py made: python3 check.py GAME OUT
Same IDs in the same order, same tags and placeholders, nothing but capitals changed (apart from the spellings in names/*.txt), only texts in capitals touched."""
import os,sys,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import strings,sentencecase as S
from truecase import TAG,caps
G,O=sys.argv[1:3];bad=0
def same(l,w,a,b,odd):
    global bad
    if a==b:return 0
    if not caps(a) and a not in S.LOWER or TAG.findall(a)!=TAG.findall(b) or len(a)!=len(b) and a.upper()!=b.upper():bad+=1;print('BAD',l,w,repr(a)[:90],repr(b)[:90])
    elif a.upper()!=b.upper():odd.append(b)
    return 1
for l in S.LANGS:
    n=0;odd=[];tot=0
    for p in S.FILES:
        for e in S.EXT:
            f=f'/strings/{p}_{l}.{e}';q=O+f'/Strings/{p}_{l}.{e}';d1,e1,T1=strings.load(G+f);d2,e2,T2=strings.load(q);tot+=len(e1)
            if [i for i,_ in e1]!=[i for i,_ in e2] or int.from_bytes(d2[4:8],'little')!=len(d2)-8-8*len(e2):bad+=1;print('BAD table',q)
            for (i,o),(_,o2) in zip(e1,e2):
                a,b=T1[o],T2[o2];n+=a!=b and same(l,i,a.rstrip(b'\0').decode('utf-8','surrogateescape'),b.rstrip(b'\0').decode('utf-8','surrogateescape'),odd)
                if a.count(b'\0')!=b.count(b'\0'):bad+=1
    x,y=(S.labels(r+f'/{d}/translate_{l}.txt').split('\r\n') for r,d in((G,'interface'),(O,'Interface')));m=0
    if len(x)!=len(y):bad+=1;print('BAD lines',l)
    for a,b in zip(x,y):
        k=a.split('\t',1)
        if len(k)==2 and a!=b:
            if b.split('\t',1)[0]!=k[0]:bad+=1;print('BAD key',k[0])
            m+=same(l,k[0],k[1],b.split('\t',1)[1],odd)
        elif a!=b:bad+=1;print('BAD line',a)
    print(l,tot,'texts,',n,'changed;',len(x),'labels,',m,'changed; other spelling:',sorted(set(odd)))
print('problems:',bad);sys.exit(bad>0)
