"""The finished icons on one sheet, with their names: python3 art/catalogue.py OUT.jpg [PICTURE|FOLDER ...] [px=90] [ground=32261a]
Without names it takes the general ones, by folder, as in docs/icons.jpg. Names and folders are those under art/out, without .npz: ic/Cog, ic/food, mk.
px is the longer side of a picture: give the size it has in the menu to judge it as the player sees it. Needs only numpy and pillow, no Blender."""
import sys,os,glob
import numpy as np
from PIL import Image,ImageDraw,ImageFont
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out')+'/'
GROUPS=('ic/kinds','ic','ic/signs','ic/ship','ic/horizon','ic/injector','ic/powers','ic/factions','ic/badges','ic/skills','ic/plates','mk')
def find(n):return sorted(glob.glob(glob.escape(OUT+n)+'/*.npz')) if os.path.isdir(OUT+n) else [OUT+n+'.npz']
def picture(p,px):
    im=Image.fromarray(np.load(p)['im'],'RGBA') if p else None;k=px/max(im.size);w,h=(max(1,round(v*k)) for v in im.size)
    return im.convert('RGBa').resize((w,h),Image.LANCZOS if k<1 else Image.BICUBIC).convert('RGBA')
def sheet(groups,path,px=90,ground='32261a',wide=1600):
    cw,ch=max(px+14,92),px+26;n=wide//cw;f,F=ImageFont.load_default(11),ImageFont.load_default(18);H=sum((30 if t else 0)+-(-len(P)//n)*ch for t,P in groups)+8
    T=Image.new('RGB',(n*cw,H),'#'+ground);d=ImageDraw.Draw(T);y=4
    for t,P in groups:
        if t:d.text((8,y+4),t,'#f0c870',F);y+=30
        for i,p in enumerate(P):
            q=picture(p,px);x,z=i%n*cw,y+i//n*ch;T.paste(q,(x+(cw-q.width)//2,z+4+(px-q.height)//2),q);s=os.path.basename(p)[:-4]
            while d.textlength(s,f)>cw-2:s=s[:-1]
            d.text((x+(cw-d.textlength(s,f))/2,z+px+7),s,'#e8d4b0',f)
        y+=-(-len(P)//n)*ch
    T.save(path,quality=86)
if __name__=='__main__':
    A=[a for a in sys.argv[1:] if '=' not in a];O=dict(a.split('=') for a in sys.argv[1:] if '=' in a);px=int(O.get('px',90))
    G=[('art/out/'+g,find(g)) for g in GROUPS] if len(A)<2 else [('',[p for a in A[1:] for p in find(a)])];sheet(G,A[0],px,O.get('ground','32261a'))
