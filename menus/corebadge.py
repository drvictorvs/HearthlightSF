"""Core edition: our medallion in the loading tray's dish and as the loading sign, as in the complete edition. python3 corebadge.py dir (in place)
The game's level patches (20 clips) show the medallion; the figures laid over them are empty, the level stands beside it in letters."""
import sys,os; sys.path[:0]=['/work/core','/work/core/hl','/work/hl','/work/core/s1','/work/art']
from badgein import clip
import pics
from movie import *
from tint3 import pack
from tools22 import mat,cxform
SAFE=((256,256,256,255),(0,0,0,0))
DISH=1.565;SIGN=.447         # same sizes as in the complete edition
def place(k,d,s=1.,x=0,y=0,nm=None):
    f=2|4|(32 if nm else 0);return tag(26,bytes([f])+w16(d)+w16(k)+mat(s,s,round(x*20),round(y*20))+(nm.encode()+b'\0' if nm else b''))
def body(*q):return w16(1)+b''.join(q)+tag(1,b'')+tag(0,b'')
def loading(src,frames=180):
    open('/work/core/_cb.swf','wb').write(src);M=pics.Movie('/work/core/_cb.swf');hd,ts=unpack(src);C=M.cls
    shapes=('Circle','Cirlce','Diamond','Polygon','Square','Triangle');cols=('Blue','Red','Yellow','Purple')
    patch={v for k,v in C.items() if '_' in k and k.split('_')[0] in shapes and k.split('_')[1] in cols and not k.endswith('_Gray')};fig={v for k,v in C.items() if k.startswith(('Ones_','Tens_')) and not k.endswith('_Gray')};assert len(patch)==20 and len(fig)==21,(len(patch),len(fig))
    root=M.db[C['LoadingMenu']][1];spin=[obj(a,v)[0] for a,v,_ in tags(root,4) if a in(26,70) and obj(a,v)[1]=='Spinner_mc'][0]
    return put(src,hd,ts,M,{**{k:(DISH,-4.57,0) for k in patch},spin:(SIGN,0,0)},fig,frames)
def put(src,hd,ts,M,hosts,empty,frames):
    used={u16(b) for t,b,_ in ts if len(b)>1}|set(M.db);ids=(i for i in range(9400,60000) if i not in used);D,B=clip(ids,frames);B0=next(ids);D=D+[tag(39,w16(B0)+B)];out=[];n=0
    for t,b,h in ts:
        k=u16(b) if t==39 else None
        if k in hosts:
            if D:out+=D;D=None
            s,x,y=hosts[k];out.append(tag(39,w16(k)+body(place(B0,1,s,x,y))));n+=1;continue
        if k in empty:out.append(tag(39,w16(k)+body()));continue
        out.append(h+b)
    assert n==len(hosts);return pack(src,hd,out)
def fader(src,frames=180):
    open('/work/core/_cb.swf','wb').write(src);M=pics.Movie('/work/core/_cb.swf');hd,ts=unpack(src);r=M.cls['FaderMenu'];o=[(a,v,obj(a,v)) for a,v,_ in tags(M.db[r][1],4) if a in(26,70)];a,v,s=[x for x in o if x[2][1]=='SpinnerIcon_mc'][0]
    nb=w16(r)+M.db[r][1][2:4]+b''.join(place(s[0],s[2],1.,1822,1024,'SpinnerIcon_mc') if q in(26,70) and obj(q,w)[1]=='SpinnerIcon_mc' else hh+w for q,w,hh in tags(M.db[r][1],4))
    src=pack(src,hd,[tag(39,nb) if t==39 and u16(b)==r else h+b for t,b,h in ts]);open('/work/core/_cb.swf','wb').write(src);M=pics.Movie('/work/core/_cb.swf');hd,ts=unpack(src)
    return put(src,hd,ts,M,{s[0]:(SIGN,0,0)},set(),frames)
if __name__=='__main__':
    D=sys.argv[1].rstrip('/')
    for f,fn in(('loadingmenu.swf',loading),('fadermenu.swf',fader)):
        s=open(D+'/'+f,'rb').read();r=fn(s);open(D+'/'+f,'wb').write(r);print(f,len(s),'->',len(r))
