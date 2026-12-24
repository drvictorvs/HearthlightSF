"""Hearthlight 2.3. Starts from the files installed today and changes only what is listed here."""
import sys,os,glob,hashlib,json,shutil;sys.path.insert(0,'/work/core/hl');sys.path.insert(0,'/work/core/s1')
import hudbuild as HB
from hudbuild import lossless,box_shape
from caps import *
import cv2,numpy as np,importlib.util
sp=importlib.util.spec_from_file_location('avm','/work/core/hl/abc.py');avm=importlib.util.module_from_spec(sp);sp.loader.exec_module(avm)
import scancolor
LIVE='/work/core/hl/live/Interface/';NEW='/work/core/hl/new/Interface/';OUT='/work/art/out/';TEX='/work/core/hl/tex/'
os.makedirs(NEW,exist_ok=True)
def pack(src,hd,chunks):
    body=hd+b''.join(chunks);return src[:4]+w32(len(body)+8)+(zlib.compress(body,9) if src[:1]==b'C' else body)
def letters(ts,sy,rf,db,k):
    for u,*_ in rf[k]:
        for u2,*_ in rf[u]:
            for a,v,_ in tags(db[u2][1],4):
                if a in(26,70):
                    r=obj(a,v)[0]
                    if r in db and db[r][0]==37:
                        i,_=txtpos(db[r][1]);return db[r][1][i:i+3]
ART3={}          # md5 of an old texture -> new BGRA picture
def key(raw):return hashlib.md5(raw).hexdigest()[:8]
SOLID={'inspectmenu':42,'inspectmenu_lrg':42}
log={}
def convert(f):
    src=open(LIVE+f,'rb').read();hd,ts=unpack(src);sy,rf,ms=symbols(ts);db={u16(b):(t,b) for t,b,_ in ts if t in(2,22,32,83,39,37,36,20)};stem=f.rsplit('.',1)[0];n={'caps':0,'letters':0,'art':0,'solid':0,'text':0};out=[];resized={}
    for t,b,h in ts:
        k=u16(b) if len(b)>1 else -1
        if is_cap(t,b):
            c=letters(ts,sy,rf,db,k);kind='light' if c is not None and max(c)<90 else 'dark';u,v=cap(t,b,kind);out.append(tag(u,v));n['caps']+=1;continue
        if t==36 and b[2]==5:
            q=key(zlib.decompress(b[7:]))
            if q in ART3:
                if q not in _enc:_enc[q]=lossless(0,arr=ART3[q])[1]
                raw=_enc[q];i=2 if (u16(raw)&63)!=63 else 6;assert ((u16(raw)>>6)==36);out.append(raw[:i]+w16(k)+raw[i+2:]);n['art']+=1;hh,ww=ART3[q].shape[:2]
                if (ww,hh)!=(u16(b,3),u16(b,5)):resized[k]=(k,ww,hh)
                continue
        if t in(2,22,32,83) and resized:
            box,fs,_=shape(t,b);hit=[x for x in fs if x[0]>=64 and u16(b,x[1]+1) in resized]
            if hit:
                assert len(fs)==1;a,j,e,_c=hit[0];out.append(tag(t,b[:j]+image_fill(None,resized[u16(b,j+1)],box)+b[e:]));continue
        if t in(2,22,32,83) and stem in SOLID and k==SOLID[stem]:
            box,fs,_=shape(t,b);a,j,e,_c=fs[0];assert a==65 and len(fs)==1
            assert t==32,(t,);b2=b[:j]+b'\0'+bytes.fromhex('17100bd8')+b[e:];assert shape(t,b2)[0]==box;out.append(tag(t,b2));n['solid']+=1;continue
        if t==82:
            A=avm.ABC(b);buf=bytearray(b)
            for m,p,l,st,ex in A.find('MinimalButton','UpdateColor'):
                for i,j,nm in scancolor.hits(A,p,l):
                    if nm=='PCButtonInstance_mc':buf[i:j]=b'\x02'*(j-i);n['letters']+=1
            if bytes(buf)!=b:out.append(tag(82,bytes(buf)));continue
        if stem in TEXTMENUS and t==39:
            b2=TEXTMENUS[stem](k,b,ts,sy)
            if b2 is not None:out.extend(b2);n['text']+=1;continue
        out.append(h+b)
    if not any(n.values()):return None
    res=pack(src,hd,out);h2,t2=unpack(res);assert h2==hd;log[f]=n;return res
_enc={};TEXTMENUS={}
def swf_twin(gfx):
    """the .swf the menus load is the .gfx without its exporter tag"""
    hd,ts=unpack(gfx);assert gfx[:3]==b'GFX' and [t for t,*_ in ts].count(1000)==1
    return pack(b'CWS'+gfx[3:4],hd,[h+b for t,b,h in ts if t!=1000])
