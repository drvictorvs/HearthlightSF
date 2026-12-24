"""One 2560x1440 picture per menu out of the renders, plus the installer's own pictures"""
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
O='/work/core/art/';W,H=2560,1440
room=cv2.resize(cv2.imread('/work/fireside/out4/s0480.png'),(W,H),interpolation=cv2.INTER_AREA)
q=cv2.resize(room,(W//4,H//4),interpolation=cv2.INTER_AREA);soft=cv2.resize(cv2.GaussianBlur(q,(0,0),9),(W,H),interpolation=cv2.INTER_CUBIC)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);vig=1-.45*np.clip(((xx/W-.5)**2*1.6+(yy/H-.5)**2*1.8)*2,0,1)
def back(k,sharp=0):b=(room if sharp else soft).astype(np.float32)*k;return b if sharp else b*vig[...,None]
def over(b,a,wipe=()):
    a=a.astype(np.float32)
    for x0,y0,x1,y1 in wipe:a[y0:y1,x0:x1,3]=0
    al=a[...,3:]/255;return b*(1-al)+a[...,:3]*al
rd=lambda f:cv2.imread('/work/bench/'+f,-1)
def save(n,b,q=93):b=np.clip(b,0,255).astype(np.uint8);cv2.imwrite(O+n+'.png',b);return b
P={}
P['Main menu']=over(back(1,1),rd('b_main.png'),[(0,0,600,160),(0,1240,400,1440)])
L=cv2.imread('/work/ruffle/ls/qcore.png',-1);m=np.zeros((H+2,W+2),np.uint8);g=L[...,:3].copy();cv2.floodFill(g,m,(5,5),(0,0,0),(7,7,7),(7,7,7),4|(255<<8)|cv2.FLOODFILL_MASK_ONLY)
al=cv2.GaussianBlur(255-m[1:-1,1:-1],(0,0),.8);L=np.dstack([L[...,:3],al]);P['Loading screen']=over(back(.8),L)
P['Inventory']=over(back(.55),rd('inv_core_a.png'))
P['Ship']=over(back(.55),rd('b_ship.png'))
P['Skills']=over(back(.55),rd('b_skills.png'))
hw=[(1040,390,1140,570)]
def strip(a):
    # the player has no star power bar to hide, so its empty bed shows above the health panel
    y0,y1,x0,x1=1200,1246,2110,2515;a=a.copy();r=a[y0:y1,x0:x1];r[(r[...,3]<70)]=0;return a
P['HUD']=over(back(.72),strip(rd('hud_core_rack6_pic.png')))
P['HUD with StarUI HUD']=over(back(.72),strip(rd('hud_full_rack6_pic.png')))
for n,b in P.items():P[n]=save(n,b)
r=Image.new('RGB',(1600,2*900+0));
s=[cv2.resize(P[n],(800,450),interpolation=cv2.INTER_AREA) for n in P];s+=[s[0]*0]*(len(s)%2)
cv2.imwrite('/work/bench/t.png',np.vstack([np.hstack(s[i:i+2]) for i in range(0,len(s),2)]))
