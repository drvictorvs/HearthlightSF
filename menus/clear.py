"""Slimmer rims where letters come too close to them. python3 clear.py dir [files] (in place), --lines: only the second step
touching.py says how much room each text leaves; the picture behind it is cut again at the same size, first without the tooled line inside the panel's moulding, then with a finer rim. Last, panels whose tooled line runs less than 5 units from a text lose the line."""
import sys,os,zlib,collections,json;sys.path[:0]=['/work/core/hl','/work/core','/work/core/s1','/work/core/font']
import numpy as np,cv2
import touching as T,resize as RS,parts3 as P3
from movie import *
from tint3 import pack
P='/work/core/pkg/Interface/';NEED=dict(up=2.5,left=3.,right=2.5,down=2.);RIM=dict(panel=6.6,plate=4.6,choice=4.4,dark=3.7);STEPS=(1,.85,.75,.65,.55,.5,.42)
MOVED=('NameAndAssignmentType_mc','LocationName_mc','ConsoleButton_tf')
def fine(fam,w,h,r,plain):
    """a cut of w x h units whose rim is r times as deep"""
    old=P3.cut
    if plain:P3.cut=lambda *a,**k:old(*a,**dict(k,plain=True))
    try:return RS.cut(fam,w/r,h/r)
    finally:P3.cut=old
def whole(d,sc):
    """no line across the middle: a card of several fields is not one panel"""
    m=round(20*sc);z=d[m:-m,m:-m] if min(d.shape)>5*m else d[:0]
    return not z.size or max(np.max(z.mean(0)-cv2.blur(z.mean(0)[None],(1+2*m,1))[0]),np.max(z.mean(1)-cv2.blur(z.mean(1)[None],(1+2*m,1))[0]))<6
_id={}
def family(px):
    """(material, w, h) of a picture cut by this theme, or None"""
    H,W=px.shape[:2]
    for sc in(2,1.5,1.3334):
        w,h=W/sc,H/sc
        if (sc==2)!=(w*h<=40000) or (sc==1.5)!=(40000<w*h<=110000) or w<4 or h<4:continue
        for fam in RIM:
            k=(fam,w,h)
            if k not in _id:
                if len(_id)>40:_id.clear()
                _id[k]=np.clip(RS.cut(fam,w,h),0,255)
            a=_id[k]
            if a.shape[:2]!=(H,W):continue
            q=lambda z:z[...,:3]*z[...,3:]/255
            d=np.abs(q(a)-q(px)).mean(2)
            if d.mean()<7 and whole(d,sc):return k
def run(p,F,log,did):
    f=os.path.basename(p);raw=open(p,'rb').read();n,R=T.scan(p,F);hd,ts=unpack(raw);bm={u16(b):b for t,b,_ in ts if t==36 and b[2]==5};pic={}
    for t,b,_ in ts:
        if t in(2,22,32,83):
            fs=[x for x in shape(t,b)[1] if x[0]>=64]
            if len(fs)==1:pic[u16(b)]=u16(b,fs[0][1]+1)
    want={}
    for key,v in R.items():
        if len(key)<3 or 'piece' not in v or v['piece'] not in pic:continue
        side=key[2];need=NEED[side]
        if v['gap']>=need or min(v['pw'],v['ph'])<14 or v['gap']+v['rim']<0 or any(q in v['path'] for q in MOVED):continue        # letters across the edge belong to another state or are moved by a script
        i=pic[v['piece']];room=v['gap']+v['rim']-need
        if i not in want or room<want[i][0]:want[i]=(room,v,side)
    new={}
    for i,(room,v,side) in want.items():
        k=family(RS.pixels(bm[i])) if i in bm else None
        if not k:log.append((f,i,'not a plain cut',side,v['gap'],v['path'],v['text']));continue
        fam,w,h=k;base=RIM[fam] if fam=='panel' or v['rim']>RIM[fam]*1.35 else max(RIM[fam],v['rim']);r=next((z for z in STEPS if base*z<=room+.15),STEPS[-1]);plain=fam=='panel';was=did.get(i)
        if was:          # a later pass only ever goes finer
            if was==STEPS[-1]:continue
            r=min(r,STEPS[STEPS.index(was)+1])
        elif r==1 and(not plain or min(w,h)<75):continue
        did[i]=r;H,W=u16(bm[i],5),u16(bm[i],3)
        a=fine(fam,w,h,r,plain);a=np.clip(a,0,255).astype(np.float32);al=a[...,3:]/255;q=cv2.resize(np.dstack([a[...,:3]*al,a[...,3]]),(W,H),interpolation=cv2.INTER_AREA);q=np.clip(q,0,255).round().astype(np.uint8)
        new[i]=bm[i][:7]+zlib.compress(q[...,[3,2,1,0]].tobytes(),9);log.append((f,i,fam,w,h,'rim x%.2f'%r+(' plain' if plain else ''),side,v['gap'],v['path'],v['text']))
    if new:open(p,'wb').write(pack(raw,hd,[tag(36,new[u16(b)]) if t==36 and u16(b) in new else h+b for t,b,h in ts]))
    return len(new)
def calm(p,F,log):
    """panels that still have the tooled line, with letters less than 5 units from it: cut without it, and so are the others of the same width, which are the same card in another state"""
    f=os.path.basename(p);raw=open(p,'rb').read();n,R=T.scan(p,F);hd,ts=unpack(raw);bm={u16(b):b for t,b,_ in ts if t==36 and b[2]==5};pic={}
    for t,b,_ in ts:
        if t in(2,22,32,83):
            fs=[x for x in shape(t,b)[1] if x[0]>=64]
            if len(fs)==1:pic[u16(b)]=u16(b,fs[0][1]+1)
    near={}
    for key,v in R.items():
        if len(key)==3 and v.get('piece') in pic and v['gap']<5 and min(v['pw'],v['ph'])>=75 and v['gap']+v['rim']>=0:
            i=pic[v['piece']]
            if i not in near or v['gap']<near[i]['gap']:near[i]=dict(v,side=key[2])
    def lined(i):
        k=family(RS.pixels(bm[i])) if i in bm else None
        if not k or k[0]!='panel' or min(k[1:])<75:return None
        q=lambda z:z[...,:3].astype(np.float32)*z[...,3:]/255
        return k if np.abs(q(np.clip(RS.cut(*k),0,255))-q(RS.pixels(bm[i]))).mean()<1.6 else None
    hit={i:k for i in near for k in[lined(i)] if k}
    if not hit:return 0
    W={round(k[1]) for k in hit.values()};new={}
    for i in set(pic.values()):
        k=hit.get(i) or lined(i)
        if k and any(abs(k[1]-w)<2 for w in W):
            H,Wd=u16(bm[i],5),u16(bm[i],3);a=np.clip(fine(*k,1,True),0,255).astype(np.float32);al=a[...,3:]/255;q=cv2.resize(np.dstack([a[...,:3]*al,a[...,3]]),(Wd,H),interpolation=cv2.INTER_AREA);q=np.clip(q,0,255).round().astype(np.uint8)
            new[i]=bm[i][:7]+zlib.compress(q[...,[3,2,1,0]].tobytes(),9);v=near.get(i);log.append((f,i,*k,'no line',v and v['side'],v and v['gap'],v and v['path'],v and v['text']))
    open(p,'wb').write(pack(raw,hd,[tag(36,new[u16(b)]) if t==36 and u16(b) in new else h+b for t,b,h in ts]));return len(new)
if __name__=='__main__':
    only='--lines' in sys.argv;sys.argv=[a for a in sys.argv if a!='--lines'];D=sys.argv[1].rstrip('/')+'/';T.words(P+'translate_en.txt');F=T.fonts(P+'fonts_en.gfx');log=[]
    for f in sys.argv[2:] or sorted(os.listdir(D)):
        if f.endswith(('.swf','.gfx')) and not f.startswith('fonts'):
            n=0;did={}
            for _ in range(0 if only else 4):          # one text can sit in several cards; each pass frees the worst
                T._im.clear();k=run(D+f,F,log,did);n+=k
                if not k:break
            T._im.clear();c=calm(D+f,F,log)
            if n or c:print(f,n,'finer rims',c,'without the line',flush=True)
    json.dump(log,open('/work/core/clear.json','w'),indent=0)
    for l in log:print('  ',*l)
