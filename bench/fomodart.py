"""The installer's own pictures: the header, one card per option"""
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/work/art/out/';A='/work/core/art/';O='/work/core/pictures/';import os;os.makedirs(O,exist_ok=True)
LF='/work/core/bsrc/core/font/LibreFranklin_wght.ttf';CZ='/work/fireside/r2/cinzel.ttf'
def font(p,s,w):
    f=ImageFont.truetype(p,s)
    try:f.set_variation_by_axes([w])
    except Exception:pass
    return f
def text(im,xy,t,f,fill,anchor='lm',sh=2):
    s=Image.new('RGBA',im.size,(0,0,0,0));ImageDraw.Draw(s).text((xy[0],xy[1]+sh),t,font=f,fill=(0,0,0,215),anchor=anchor);im.alpha_composite(s.filter(ImageFilter.GaussianBlur(sh*1.4)))
    d=ImageDraw.Draw(im);d.text((xy[0]-1,xy[1]-1),t,font=f,fill=(24,10,4,230),anchor=anchor);d.text(xy,t,font=f,fill=fill,anchor=anchor)
def header():
    r=cv2.imread('/work/fireside/out4/s0480.png');W,H=1600,560;c=r[230:230+int(3840*H/W),:];c=cv2.resize(c,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
    x=np.linspace(0,1,W);k=np.clip((x-.3)/.36,0,1);k=.13+.87*(k*k*(3-2*k));c*=k[None,:,None];im=Image.fromarray(c[...,::-1].clip(0,255).astype(np.uint8)).convert('RGBA')
    b=Image.open(F+'badge.png').convert('RGBA').resize((236,236),Image.LANCZOS);g=Image.new('RGBA',im.size,(0,0,0,0));g.paste(Image.new('RGBA',b.size,(0,0,0,200)),(64,170),b.getchannel('A'));im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)));im.alpha_composite(b,(64,162))
    f=font(CZ,88,600);m=Image.new('L',im.size,0);ImageDraw.Draw(m).text((340,262),'Hearthlight',font=f,fill=255,anchor='lm')
    s=Image.new('RGBA',im.size,(0,0,0,0));s.putalpha(m.filter(ImageFilter.GaussianBlur(7)));im.alpha_composite(s,(0,5));im.alpha_composite(s)
    gl=cv2.imread(F+'m_gilt.png');gl=cv2.GaussianBlur(cv2.resize(gl[34:132,110:600],(W,H),interpolation=cv2.INTER_CUBIC),(0,0),6).astype(np.float32);ramp=np.interp(np.arange(H),[218,248,264,306],[1.45,1.15,.95,.8])[:,None,None];gl=np.clip(gl*.55*ramp+np.array((96,160,214))*.62*ramp,0,255).astype(np.uint8)
    G=Image.fromarray(gl[...,::-1]).convert('RGBA');G.putalpha(m);hi=Image.new('RGBA',im.size,(255,240,205,255));hi.putalpha(Image.fromarray(np.clip(np.asarray(m,int)-np.roll(np.asarray(m,int),2,0),0,255).astype(np.uint8)));im.alpha_composite(G);im.alpha_composite(hi)
    text(im,(344,336),'An interface theme for Starfield',font(LF,34,500),(244,226,190,255));im.convert('RGB').save(O+'header.png');return im
def frame(im):
    """thin brass edge around a picture"""
    w,h=im.size;d=ImageDraw.Draw(im)
    for i,c in enumerate(((58,30,14),(92,50,24),(150,98,44),(232,186,104),(120,76,34),(20,10,5))):d.rectangle((i,i,w-1-i,h-1-i),outline=c)
    return im
def shot(n,src,box):Image.open(src).convert('RGB').crop(box).resize((960,540),Image.LANCZOS).save(O+n+'.png');frame(Image.open(O+n+'.png')).save(O+n+'.png')
def card(n,title,lines,pic=None):
    W,H=960,540;p=cv2.imread(F+'m_panel.png')[300:300+H,300:300+W];im=Image.fromarray(p[...,::-1]).convert('RGBA');v=np.ones((H,W),np.float32);y,x=np.mgrid[0:H,0:W];v=1.25-.75*(((x/W-.5)*1.5)**2+((y/H-.5)*1.3)**2);im=Image.fromarray((np.asarray(im)[...,:3]*v[...,None]).clip(0,255).astype(np.uint8)).convert('RGBA')
    bar=Image.open(F+'m_plate.png').convert('RGBA');bw=W-120;b=bar.crop((0,0,bw//2,520)).resize((bw//2,520));t=Image.new('RGBA',(bw,92));h=46;lf=Image.new('RGBA',t.size);rt=Image.new('RGBA',t.size);[(z.paste(bar.crop((x,0,x+bw,h)),(0,0)),z.paste(bar.crop((x,520-h,x+bw,520)),(0,h))) for z,x in((lf,0),(rt,1880-bw))];mk=np.tile(np.clip((np.arange(bw)-bw*.4)/(bw*.2),0,1)*255,(92,1)).astype(np.uint8);t=Image.composite(rt,lf,Image.fromarray(mk));im.alpha_composite(t,(60,64))
    text(im,(96,110),title,font(LF,42,650),(255,230,188,255))
    for i,l in enumerate(lines):text(im,(66,206+i*44),l,font(LF,28,450),(236,222,196,255))
    if pic is not None:im.alpha_composite(pic,((W-pic.size[0])//2,H-pic.size[1]-46))
    frame(im.convert('RGB')).save(O+n+'.png')
if __name__=='__main__':
    header()
    # core: four boards in one
    c=Image.new('RGB',(960,540))
    for i,(n,b) in enumerate((('Inventory',(0,0,1280,720)),('HUD',(1440,280,2400,820)),('Ship',(20,20,980,560)),('Skills',(620,160,1900,880)))):
        a=Image.open(A+n+'.png').convert('RGB');a=a.crop(b) if b else a;c.paste(a.resize((478,268),Image.LANCZOS),((i%2)*482,(i//2)*272))
    c.save(O+'core.png');frame(Image.open(O+'core.png')).save(O+'core.png')
    shot('video',A+'Main menu.png',(0,0,2560,1440));shot('hud',A+'HUD with StarUI HUD.png',(1480,300,2560,908))
    Image.open('/work/bench/tr.png').convert('RGB').crop((40,700,2520,1440)).resize((1810,540),Image.LANCZOS).crop((0,0,960,540)).save(O+'transit.png');frame(Image.open(O+'transit.png')).save(O+'transit.png')
    T='/work/core/pkg/SFSE/Plugins/Liftoff/Themes/Hearthlight/';L=Image.open(T+'panel.png').convert('RGBA');fl=Image.open(T+'fill.png').convert('RGBA');q=fl.copy();q.putalpha(Image.fromarray(np.where(np.arange(1752)[None,:]<291+int(1302*.64),np.asarray(fl.getchannel('A')),0).astype(np.uint8)));L.alpha_composite(q);L.alpha_composite(Image.open(T+'overlay.png').convert('RGBA'));text(L,(280,126),'Loading your save',font(LF,52,500),(255,230,188,255));text(L,(1598,126),'64%',font(LF,52,500),(255,230,188,255),'rm');k=900/1752
    card('liftoff','Theme for Liftoff',['Liftoff’s progress box, drawn to match the','loading screen.'],L.resize((900,int(330*k)),Image.LANCZOS))
    card('fx','Hearthlight FX',['Lamplight follows the mouse across the menus,','and the view behind them is blurred.'])
    card('shaders','Warm tone shaders',['The greys the menus still draw by themselves','take the colour of old paper and lamplight.'])
    card('keep','The game’s own video',['Hearthlight’s menu, with the game’s planet','behind it.'])
    card('osf','OSF Settings',['Cream lettering on the settings page for','other mods.'])
    card('economy','Spacefaring Economy',['Its ship page with the added trade figures,','in the same leather and brass.'])
    card('transporter','Transporter',['The menus of the Transporter mod, in the','same leather and brass.'])
    # the two row sizes: bench/lists.py's shots of the mission log and the crew list, side by side
    for n,t in(('rows','game'),('rowslow','low')):
        c=Image.new('RGB',(960,540));k=2560/1920
        for i,(f,x,y) in enumerate((('/work/tmp/list-mission-%s.png'%t,835,185),('/work/tmp/list-crew-%s.png'%t,575,105))):
            if os.path.exists(f):a=Image.open(f).convert('RGB').crop((int(x*k),int(y*k),int((x+602)*k),int((y+680)*k)));c.paste(a.resize((478,540),Image.LANCZOS),(i*482,0))
        frame(c).save(O+n+'.png')
    # light and dark pages: bench/pages.py's shots of the research laboratory, a mission board and a terminal
    for n,t in(('pagelight','light'),('pagedark','dark')):
        c=Image.new('RGB',(960,540))
        for i,q in enumerate(('lab','board','res','term')):
            f='/work/tmp/pages-%s-%s.png'%(t,q)
            if os.path.exists(f):c.paste(Image.open(f).convert('RGB').resize((478,268),Image.LANCZOS),((i%2)*482,(i//2)*272))
        frame(c).save(O+n+'.png')
