"""Hearthlight's pieces and colours for Horizon UI's menus"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font',H+'/../skill-menu-ui-overhaul',H+'/../menus']
import numpy as np,cv2
import pieces as S,night
# name: material, width, height, corner across and down
PIECES={'Card':('panel/.6',392,84,18,18),'CardLow':('plate',120,30,11,11),'CardTall':('panel/.6',400,300,18,18),'CardWide':('plain',1260,726,34,34),
 'Well':('well',184,32,10,10),'Dark':('dark',600,150,14,14),'Plate':('plate',244,42,12,12),'PlateLow':('plate',92,24,9,9),'Leaf':('choice',160,32,10,10),

 'Hide':('hide:9a9a9a',500,300,14,14),'Rim':('rim',500,300,14,14),
 # bars: brass round a glass tube, over the drawing. TUBE: how far the brass goes beyond the liquid
 'Tube':('bar:hp',300+2*6.2,10+2*2.7,10,3.6),'TubeCold':('bar:jet',300+2*6.2,10+2*2.7,10,3.6),'TubeLow':('bar:hp:low',200+2*3.8,5+2*2.2,7,2.8),'TubeLowCold':('bar:jet:low',200+2*3.8,5+2*2.2,7,2.8),
 'Glaze':('glaze',60,10,2,1),'Collar':('collar',6,10.6,1,1),'Knob':('knob',18,18,1,1)}
TUBE=dict(TUBE_X=6.2,TUBE_Y=2.7,LOW_X=3.8,LOW_Y=2.2)
# Horizon's fixed colours, cold, and ours
WARM={0x3FD0E0:0xE2AE5E,0x0B1218:0x161A1B,0x0B1620:0x1A1714,0x060A0E:0x0E1213,0x080D12:0x0E1213,0x050C12:0x0E1213,0x070C10:0x0E1213,0x04080C:0x0B0D0D,0x0A1218:0x12100D,
 0xF2F7F9:0xFFEED0,0xF4F8FA:0xFFEED0,0xE8F0F5:0xFFEED0,0xF2FBFD:0xFFEED0,0xE2EDF2:0xEBD9B8,0xD8E4EA:0xEBD9B8,0xC4D2D9:0xDCC8A4,0xB4CAD4:0xDCC8A4,0xB2C0C7:0xD0BB96,0xD7E0E6:0xE6D4B2,0xD7E3E8:0xE6D4B2,0xD6DEE4:0xE6D4B2,
 0x96A6AE:0xB9A27F,0x8E9CA4:0xB39D7C,0x8FA3AE:0xB39D7C,0xA8B6BE:0xC4AE8A,0x808E96:0xA89272,0x46545E:0x55402D,0x26343F:0x3D2C1F,0x24414D:0x3A2C20,0x18242C:0x241B14,0x1C262E:0x2A2019,0x4A5A64:0x6A543C,0x5A6A76:0x7A6246,0xE6ECF0:0xFFF3DC,0xC9D7DE:0xE0CCA6,0x6E7C84:0x94805F,0x3A4450:0x6A4F2E,0x0E1218:0x161A1B,0x161A20:0x161A1B,0x0B0F14:0x0E1213,0xC9D3D9:0xE0CCA6,0x9DB2BD:0xC0A880,
 0x9FC7D4:0xE8C98C,0x8FD3F2:0xE8C98C,0x8CDCE6:0xE8C98C,0x5EE3A1:0xA3C77F,0xFF5B5B:0xE4694F,0xF2D35F:0xF0C862,0x4DB6FF:0x86B9CB}
# the first entry of each list of colours is Hearthlight's own now, so it gets another name.
NAMES={b'\x04CYAN':b'\x05BRASS',b'\x05SLATE':b'\x07LEATHER'}
def warm(p,more={}):
    n=night.constants(p,{**WARM,**more})
    raw=open(p,'rb').read();hd,ts=S.unpack(raw);o=[]
    for t,b,h in ts:
        if t==82:
            for a,c in NAMES.items():
                if b.count(a)==1:b=b.replace(a,c);h=None
        o.append(h+b if h is not None else S.tag(t,b))
    from tint3 import pack
    open(p,'wb').write(pack(raw,hd,o));return n
def lettering(p):
    """RESET in the settings window goes back to the game's lettering, where settings.py lets Horizon start, and not to Exo 2"""
    raw=open(p,'rb').read();hd,ts=S.unpack(raw);o=[];n=0
    for t,b,h in ts:
        if t==82 and b'\x08FontFace' in b:
            i=b.index(b'\0',4)+5
            for k in range(3):
                c,i=night_u(b,i)
                for _ in range(max(0,c-1)):i=i+8 if k==2 else night_u(b,i)[1]
            c,i=night_u(b,i);st=[b'']
            for _ in range(max(0,c-1)):l,i=night_u(b,i);st.append(b[i:i+l]);i+=l
            u=lambda v:bytes([v&127|128,v>>7]) if 127<v<16384 else bytes([v]) if v<128 else bytes([v&127|128,v>>7&127|128,v>>14])
            q=lambda w:b'\x2c'+u(st.index(w));a=q(b'FontFace')+b'\x24\1'+q(b'Font')+q(b'Exo2');n+=b.count(a);b=b.replace(a,a.replace(b'\x24\1',b'\x24\0'));h=None
        o.append(h+b if h is not None else S.tag(t,b))
    assert n,'the default font is somewhere else'
    from tint3 import pack
    open(p,'wb').write(pack(raw,hd,o));return n
def sprites(p):return rename(p,b'flash.display',b'Shape',b'flash.display',b'Sprite')
def rename(p,pk,old,pk2,new):
    """a class has another name in the script. sprites: Horizon draws some cards on a flash.display.Shape, which can't hold anything"""
    raw=open(p,'rb').read();hd,ts=S.unpack(raw);o=[];n=0
    for t,b,h in ts:
        if t==82:
            i=b.index(b'\0',4)+5;u=lambda i:night_u(b,i)
            for k in range(3):
                c,i=u(i)
                for _ in range(max(0,c-1)):i=i+8 if k==2 else u(i)[1]
            c,i=u(i);st=[b'']
            for _ in range(max(0,c-1)):l,i=u(i);st.append(b[i:i+l]);i+=l
            c,i=u(i);ns=[None];nk=[0]
            for _ in range(max(0,c-1)):nk.append(b[i]);v,j=u(i+1);ns.append(st[v]);i=j
            c,i=u(i)
            for _ in range(max(0,c-1)):
                m,i=u(i)
                for _ in range(m):_x,i=u(i)
            c,i=u(i);to=st.index(new) if new in st else None;tn=next((k for k in range(1,len(ns)) if nk[k]==22 and ns[k]==pk2),None);cut=[]
            for _ in range(max(0,c-1)):
                q=b[i];i+=1
                if q in(7,13):
                    v,j=u(i);a,e=u(j)
                    if ns[v]==pk and nk[v]==22 and st[a]==old:assert tn and to;cut.append((i,e))
                    i=e
                elif q in(15,16):_x,i=u(i)
                elif q in(17,18):pass
                elif q in(9,14):_x,i=u(i);_x,i=u(i)
                elif q in(27,28):_x,i=u(i)
                elif q==29:
                    _x,i=u(i);m,i=u(i)
                    for _ in range(m):_x,i=u(i)
                else:raise ValueError(q)
            for j,e in reversed(cut):
                w=b''
                for v in(tn,to):
                    while 1:
                        x=v&127;v>>=7;w+=bytes([x|(128 if v else 0)])
                        if not v:break
                b=b[:j]+w+b[e:];n+=1;h=None
        o.append(h+b if h is not None else S.tag(t,b))
    assert n;from tint3 import pack
    open(p,'wb').write(pack(raw,hd,o));return n
def dynamic(p):
    """In the ship builder every Graphics is declared as one: the script's name for that class becomes Object, so that the pen can take its place"""
    return rename(p,b'flash.display',b'Graphics',b'',b'Object')
def night_u(b,i):
    v=s=0
    while 1:
        c=b[i];i+=1;v|=(c&127)<<s;s+=7
        if c<128 or s>=35:return v,i
_pic=S.picture
def plain_glaze(n):
    """the filling of Hearthlight's health tube (hp) or boost tube (jet), BGRA with premultiplied colour, without the three brass bands"""
    a=cv2.imread('/work/art/out/%s.png'%n,-1).astype(np.float32);a[...,:3]*=a[...,3:]/255;W=a.shape[1]
    for q in(.25,.5,.75):
        c=int(W*q);r=6;x0,x1=c-r,c+r;k=np.linspace(0,1,2*r)[None,:,None];a[:,x0:x1]=a[:,x0-2*r:x1-2*r][:,::-1]*(1-k)+a[:,x0+2*r:x1+2*r][:,::-1]*k
    return a
def bar(n,w,h,low):
    """the brass and the glass of a gauge (art/hud_parts, as in menus/hl/meters3.py) with that filling, for any colour that lies under it"""
    sc=4;X,Y=(3.8,2.2) if low else(6.2,2.7);z=np.load('/work/art/out/rod%d.npz'%(5 if low else 12));g={k:z[k].astype(np.float32)/255 for k in('b','m','al')}
    ch,cb=(5.,2.6) if low else(12.,3.2);bx=float(z['bx']);W,H=round(w*sc),round(h*sc);e=int((bx+4)*4)
    def size(a):
        a=a if a.ndim==3 else a[...,None];o=np.zeros((H,W,a.shape[2]),np.float32);r=lambda q,ww,hh:cv2.resize(q,(ww,hh),interpolation=cv2.INTER_AREA).reshape(hh,ww,-1);y0=round(Y*sc);c0=round(cb*4);ew=round(e/4*X/bx*sc);mid=a[:,e:-e]
        for s,d in((slice(0,c0),slice(0,y0)),(slice(c0,-c0),slice(y0,H-y0)),(slice(-c0,None),slice(H-y0,H))):
            n_=d.stop-d.start;o[d,:ew]=r(a[s,:e],ew,n_);o[d,W-ew:]=r(a[s,-e:],ew,n_);o[d,ew:W-ew]=r(mid[s],W-2*ew,n_)
        return o
    al=size(g['al']);b=size(g['b']*g['al'][...,None])/np.maximum(al,1e-3);m=size(g['m']*g['al'])/np.maximum(al,1e-3);b=b[...,::-1].copy();x0,y0=round(X*sc),round(Y*sc);q=cv2.resize(plain_glaze(n),(W-2*x0,H-2*y0),interpolation=cv2.INTER_CUBIC)/255
    ga=np.clip(q[...,3:],0,1);b[y0:H-y0,x0:W-x0]=q[...,:3]+b[y0:H-y0,x0:W-x0]*.35*(1-ga);m[y0:H-y0,x0:W-x0]=1-ga
    a=np.clip(1-m,0,1);return np.dstack([np.clip(b/np.maximum(a,1e-3),0,1)*255,np.clip(a*al,0,1)*255]),sc
def straight(a):return np.dstack([np.clip(a[...,:3]*255/np.maximum(a[...,3:],.5),0,255),a[...,3]])
def picture(spec,w,h):
    if spec[:4]=='bar:':return bar(spec.split(':')[1],w,h,spec.endswith(':low'))
    if spec=='glaze':return straight(cv2.resize(plain_glaze('hp')[:,330:450],(w*4,h*4),interpolation=cv2.INTER_CUBIC)),4
    if spec=='knob':
        n=72;y,x=(np.mgrid[0:n,0:n].astype(np.float32)+.5)/n*2-1;d=np.hypot(x,y)/.94;z=np.sqrt(np.clip(1-d*d,0,1));L=np.clip(-.45*x-.62*y+.64*z,0,1);ring=np.exp(-((d-.80)/.05)**2);v=.20+.72*L+.75*np.exp(-(((x+.28)/.20)**2+((y+.36)/.15)**2))-.42*ring+.25*np.exp(-((d-.90)/.05)**2)*(.4+L)
        c=np.stack([150*np.clip(v*.92,0,1.3),214*np.clip(v*1.02,0,1.1),255*np.clip(v*1.16,0,1)],-1);return np.dstack([np.clip(c+np.array([4,10,18]),0,255),np.clip((1-d)*n*.45+.5,0,1)*255]).astype(np.float32),4
    if spec=='collar':
        a=cv2.imread('/work/art/out/hp.png',-1).astype(np.float32);a=a[:,294:306].copy();x=np.abs(np.arange(12)-5.5);a[...,3]*=np.clip((4.6-x)/1.2,0,1);a[...,:3]*=a[...,3:]/255;return straight(cv2.resize(a,(round(w*4),round(h*4)),interpolation=cv2.INTER_CUBIC)),4
    if spec!='rim':return _pic(spec,w,h)
    a,sc=_pic('hide:9a9a9a',w,h);a=a.copy();hh,ww=a.shape[:2];y,x=np.mgrid[0:hh,0:ww].astype(np.float32);d=np.minimum(np.minimum(x,ww-1-x),np.minimum(y,hh-1-y))/sc
    a[...,3]*=np.clip((4.2-d)/1.2,0,1);return a,sc
S.picture=picture
# ---- modelled icons (signs.py)
def icon_file(name):
    """the rendered picture: ic/... and mk/... from the workshop, stone/<hazard> from the HUD's own shapes (menus/cardicons.py), gloss/<name>: the brass and the glass of a grey stone without the grey, for a stone in any colour"""
    p='/work/art/out/%s.npz'%name
    if 'TRY' in os.environ and not os.path.exists(p.replace('gloss/','ic/horizon/')) and name[0]!='s':return '/work/art/out/mk/48.npz'          # before every picture is rendered
    if name[:6]=='stone/' or name[:6]=='gloss/':
        p='/work/tmp/horizon/%s.npz'%name.replace('/','_')
        if not os.path.exists(p):
            if name[0]=='s':
                import cardicons;im,box=cardicons.stone(name[6:]);im=im[...,[2,1,0,3]]
            else:
                z=np.load('/work/art/out/ic/horizon/%s.npz'%name[6:]);im=z['im'].astype(np.float32);box=z['box'];x,y,w,h=box;v,u=np.mgrid[0:im.shape[0],0:im.shape[1]].astype(np.float32);r=np.hypot(x+(u+.5)*w/im.shape[1],y+(v+.5)*h/im.shape[0]);L=im[...,:3].mean(-1);L=L/np.median(L[r<12]);k=np.clip((20.9-r)*2+.5,0,1)
                a=np.where(L>1,np.clip((L-1)*.75,0,.9),np.clip((1-L)*.9,0,.9));q=np.dstack([np.repeat(np.where(L>1,255.,0.)[...,None],3,-1),a*255]);im=np.clip(im*(1-k[...,None])+q*k[...,None],0,255).round().astype(np.uint8)
            np.savez(p,im=im,box=np.array(box,float))
    return p
_icons={}
def icon(name,px):
    if (name,px) not in _icons:
        import iconsin;im,box=iconsin.picture(icon_file(name),px)
        if name[:10]=='ic/powers/':im=im.astype(np.float32);im[...,:3]=255*(1-(1-im[...,:3]/255)**1.7);im=im.round().astype(np.uint8)   # a seal is dark glass: on a dark dish, this small, it needs more light
        _icons[name,px]=im,box
    return _icons[name,px]
def sign_size(name,px):
    a,(x,y,w,h)=icon(name,px);return a.shape[1]/4,a.shape[0]/4                # any unit will do: the pen gives it its size
_painted=picture
def picture(spec,w,h):
    if spec[:5]=='icon:':_,n,px=spec.split(':');return icon(n,int(px))[0].astype(np.float32),4
    return _painted(spec,w,h)
S.picture=picture
def add(src,dst,plain=False,least=.6,root='HearthlightInk',only=None,more=(),signs=None):
    d='/work/tmp/horizon/look/';os.makedirs(d,exist_ok=True);open(d+'HearthlightLook.as','w').write('package\n{\n   public class HearthlightLook\n   {\n      public static const PLAIN:Boolean = %s;\n      /** how solid a box has to be to count as a card */\n      public static const LEAST:Number = %s;\n%s   }\n}\n'%('true' if plain else 'false',least,''.join('      public static const %s:Number = %s;\n'%q for q in TUBE.items())))
    import signs as sg;pics,txt=sg.library(*(signs or ({},)));more={**dict(more),**pics};open(d+'HearthlightSigns.as','w').write(txt)
    S.ROOT=root;S.AS=[S.HERE+'as3/',H+'/as3/',d];S.PIECES={k:v for k,v in {**PIECES,**dict(more)}.items() if only is None or k in only};S.FIELDS={};return S.add(src,dst)
