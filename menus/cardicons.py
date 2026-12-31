"""Modelled signs for the item card and wherever else the same ones are drawn: python3 cardicons.py DIR|FILE...     (in place)
  legendary effects   one star of sapphire, two of amethyst, three of topaz, and four stones for the fourth kind (art/icons.py Star1 to Star4)
  a mod               a small cogwheel (Cog)
  damage              the shot, the bolt and the coil of the favorites menu (out/ic/signs)
  resistances         the HUD's stones for heat, air, acid and radiation (hl/icons3.py, from the HUD's own shapes)
A place is found by the labels of its frames, so every movie can be given. One that has no such signs, or has these already, stays as it is."""
import sys,os,glob
sys.path[:0]=['/work/core/hl','/work/core/s1','/work/core','/work/art']
from iconsin import *
from hudbuild import lossless as _lossless
import icons3 as K
STAR=dict(Rare='Star1',Epic='Star2',Legendary='Star3',Exotic='Star4');HARM=dict(physical='Physical',energy='Energy',em='EM');RESIST=('Thermal','Airborne','Corrosive','Radiation')
_hud={}
def stone(n):
    """the HUD's stone for a hazard, as it lies there: picture and box"""
    if n not in _hud:
        if 'M' not in _hud:_hud['M']=Movie(GAME+'playerhudcomponents.gfx')
        M=_hud['M'];T=[]
        def down(k):
            if M.db[k][0]!=39:T.append(k);return
            for a,v,_ in tags(M.db[k][1],4):
                if a in(26,70) and obj(a,v)[0]:down(obj(a,v)[0])
        down([k for c,k in M.cls.items() if c.startswith('HazardEffect_%s_Negative'%n)][0]);k=T[-1];im,x,y,w,h=K.icon(M,k,k%7,.5);_hud[n]=(im,(x,y,w,h))
    return _hud[n]
def frames(M,k):
    """[(label, character)] of what is placed in a clip"""
    L='';o=[]
    for a,v,_ in tags(M.db[k][1],4):
        if a==43:L=v.split(b'\0')[0].decode('latin1')
        elif a in(26,70) and obj(a,v)[0]:o.append((L,obj(a,v)[0]))
    return o
def drawn(M,k):
    """the flat shape a character comes down to, if it is one"""
    while k in M.db and M.db[k][0]==39:
        q=[c for _,c in frames(M,k)]
        if len(q)!=1:return None
        k=q[0]
    if k not in M.db or M.db[k][0] not in(2,22,32,83) or any(f[0]=='b' for f in M.shape(k)[0]):return None
    return k
def run(path):
    e=Edit(path);M=e.M;n=0
    for k,(t,b) in list(M.db.items()):
        if t!=39:continue
        F=frames(M,k);L={l for l,_ in F}
        if len({'Rare','Epic','Legendary'}&L)>1:
            for l,c in F:
                c=drawn(M,c)
                if c is None or c in e.new or l not in(*STAR,'Normal'):continue
                x,y,w,h=extent(M,c)
                if l=='Normal':
                    if not(9<w<13 and 9<h<13 and 'Blank' in {v.split(b'\0')[0].decode('latin1') for a,v,_ in tags(b,4) if a==43}):continue
                    p,fit='Cog',(17.,17.)
                elif 12<w<40 and 12<h<34:p,fit=STAR[l],((19.5,19.5) if l=='Rare' else (30.,29. if l=='Exotic' else 25.))
                else:continue
                q=np.load(IC+p+'.npz')['box'];z=max(q[2]/fit[0],q[3]/fit[1]);e.show(c,IC+p+'.npz',(x+w/2,max(y+h/2,y+q[3]/z/2)),z,2.);n+=1      # not above the old one: the rows below follow from it
        elif {'physical','energy','em'}<=L and 'kinetic' not in L:                     # the lists' own signs are never shown
            for l,c in F:
                c=drawn(M,c)
                if l in HARM and c and c not in e.new:p=IC+'signs/%s.npz'%HARM[l];m,s=middle(M,c);e.show(c,p,m,max(np.load(p)['box'][2:])/s/1.12,2.4);n+=1
        elif set(RESIST)<=L:
            for l,c in F:
                c=drawn(M,c)
                if l in RESIST and c and c not in e.new:
                    im,(x,y,w,h)=stone(l);cx,cy,cw,ch=extent(M,c);ref,raw=_lossless(e.next(),arr=im);e.before[c]=raw;e.new[c]=(ref,(cx+cw/2-w/2,cy+ch/2-h/2,w,h));n+=1
    if n:e.write()
    return n
if __name__=='__main__':
    for a in sys.argv[1:]:
        for p in sorted(glob.glob(glob.escape(a)+'/*.swf')+glob.glob(glob.escape(a)+'/*.gfx')) if os.path.isdir(a) else [a]:run(p)
