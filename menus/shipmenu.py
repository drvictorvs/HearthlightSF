"""The ship menu without its line drawings: python3 shipmenu.py FILE|DIR...     (in place; spaceshipinfomenu.swf and _lrg.swf, or a mod's version of them)
  the power          every cell a bar of gold on a brass shelf: twelve to a stack for the six systems, the reactor's 38 in piles of four. Frames and wires stay
                     where they are but are never seen, because the pointer finds a system by them and the menu's script plays them
  the states         lit gold for the chosen system, with its name on gold leaf and a glow behind the stack; aquamarine for what a change would add, garnet for
                     what it would take away, lead for what has no power, a faint hollow for what isn't there
  the overview       the class of the reactor, crew, jump range, shield, weapons, and the four signs the menu has but doesn't use (art/icons.py SHIP)
The script of the menu stays as it is: every clip keeps its name and the labels of its frames. Only for finished files, as the last step but drawcheck.py."""
import sys,os,glob,math
sys.path[:0]=['/work/core/hl','/work/core/s1','/work/core','/work/art']
from iconsin import *
from tools22 import mat,cxform
from hudbuild import lossless as _lossless
import panels3 as P3
NONE=((256,256,256,0),(0,0,0,0));S=IC+'ship/';H=IC+'horizon/'
SIGN=dict(ReactorClassA=S+'ClassA',ReactorClassB=S+'ClassB',ReactorClassC=S+'ClassC',ReactorClassM=S+'ClassM',Mass=S+'Weight',Damage=S+'Arms',Hull=S+'Plating',Cargo=H+'Cargo',Crew=S+'Crew',JumpRange=S+'Jump',Speed=H+'Shield')
BAR=30.;PITCH=7.6;FLOOR=100.                      # a stack, in the units of a system's frame (36 x 123): width of a bar, from one to the next, the shelf's upper edge
WIDE=27.2;STEP=28.6;RISE=6.9;BASE=33.2;PILE=4     # the same for the reactor (288 x 36)
METAL_W,METAL_Y=62.,8.6                           # the bar in its picture: width, lower edge
def put(depth,k,x=0,y=0,s=1.,cx=ID,name=None,sy=None):
    b=bytes([2|4|8|(32 if name else 0)])+w16(depth)+w16(k)+mat(s,sy or s,round(x*20),round(y*20))+cxform(*cx);return tag(26,b+((name.encode()+b'\0') if name else b''))
move=lambda depth,cx:tag(26,bytes([1|8])+w16(depth)+cxform(*cx))
gone=lambda depth:tag(28,w16(depth))
label=lambda s:tag(43,s.encode()+b'\0')
SHOW=tag(1,b'');END=tag(0,b'')
def soft(w,h,rgb,a,px=1.,rim=14.):
    """light without an outline: full inside, gone over the last rim units"""
    x=np.abs((np.arange(round(w*px))+.5)/px-w/2)-(w/2-rim);y=np.abs((np.arange(round(h*px))+.5)/px-h/2)-(h/2-rim);X,Y=np.meshgrid(np.maximum(x,0),np.maximum(y,0));t=np.clip(1-np.hypot(X,Y)/rim,0,1);q=t*t*(3-2*t)
    o=np.zeros((*q.shape,4),np.uint8);o[...,:3]=rgb[::-1];o[...,3]=(q*a*255).round();return o
def hollow():
    """where a bar could lie: a shade with a thread of light along its lower edge"""
    z=np.load(S+'Ingot.npz');im,box=z['im'],z['box'];k=3.;h,w=im.shape[:2];y=box[1]+(np.arange(h)+.5)/k;x=box[0]+(np.arange(w)+.5)/k;X,Y=np.meshgrid(x,y);half=27+4*np.clip((Y+2.6)/11.2,0,1);d=np.minimum(np.minimum(half-np.abs(X),Y+2.4),8.6-Y)
    a=np.clip(d/.8,0,1);lo=np.clip(1-np.abs(Y-7.7)/.9,0,1)*a;o=np.zeros((h,w,4),np.float32);al=.30*a*(1-lo)+.30*lo;o[...,:3]=np.float32([120,170,205])*lo[...,None];o[...,3]=al*255;return o.round().astype(np.uint8),box
class Ship(Edit):
    def __init__(s,path):
        Edit.__init__(s,path);M=s.M;s.extra=[];s.out={};s.id=max([7900]+[u16(b)+1 for t,b,_ in s.ts if t in(2,20,22,32,35,36,37,39,83) and 7900<=u16(b)<8400])
        pd=M.cls.get('PowerDisplay');assert pd,path
        s.pd=pd;s.kid={n:k for k,n,_ in s.kids(pd) if n};s.add_art()
    def kids(s,k):return [(o[0],o[1],o[2]) for a,v,_ in tags(s.M.db[k][1],4) if a in(26,70) for o in[obj(a,v)] if o[0] is not None]
    def sprite(s,frames,body):k=s.next();s.extra.append(tag(39,w16(k)+w16(frames)+body+END));return k
    def pic(s,im,x,y,w,h):
        """a clip with one picture"""
        ref,raw=_lossless(s.next(),arr=im);n=s.next();s.extra+=[raw,box_shape(n,ref,x,y,w,h)];return s.sprite(1,put(1,n)+SHOW)
    def art(s,p,z,px):
        im,(x,y,w,h)=picture(p+'.npz',scale=px/z/3.);return s.pic(im,x/z,y/z,w/z,h/z)
    def add_art(s):
        z=METAL_W/BAR;s.a={n:s.art(S+n,z,3.2) for n in('Gold','GoldLit','Gain','Loss','Lead')};im,b=hollow();s.a['Hollow']=s.pic(im[::2,::2],*[v/z for v in b])
        s.a['Shelf']=s.art(S+'Shelf',68/34.5,2.6);q=picture(S+'Shelf.npz')[0];h,w=q.shape[:2];L=round(286/7.33*2*h*.5);m=np.hstack([q[:,:30],cv2.resize(q[:,30:w-30],(L-60,h),interpolation=cv2.INTER_LINEAR),q[:,w-30:]]);s.a['Long']=s.pic(m,0,-1.9,288,3.8)
        s.a['Glow']=s.pic(soft(64,128,(255,178,70),.30,2.,22.),-14,-12,64,128);s.a['Wide']=s.pic(soft(316,56,(255,178,70),.24,1.5,20.),-14,-8,316,56)
        s.large=not any(b'PowerPanelBackground_mc' in b for t,b,_ in s.ts if t==39)
        x,y,w,h=(-5,103,46,19) if s.large else (-2,103.2,40,18);s.a['Leaf']=s.pic(np.clip(P3.cut('choice',w,h),0,255).round().astype(np.uint8),x,y,w,h)
    def bars(s):
        """the two clips of a bar, which differ only in the spelling of a label"""
        for k in {k for n in('ShipPower_mc','ComponentMeter1_mc') for k2,n2,_ in s.kids(s.kid[n]) if n2=='PowerMeter_mc' for k,_,_ in s.kids(k2)}:
            L=[v.split(b'\0')[0].decode() for a,v,_ in tags(s.M.db[k][1],4) if a==43];assert len(L)==10 and L[0]=='Powered',L
            old={L[i]:c for i,c in enumerate([None]*10)};lab='';
            for a,v,_ in tags(s.M.db[k][1],4):
                if a==43:lab=v.split(b'\0')[0].decode()
                elif a in(26,70) and obj(a,v)[0] is not None:old[lab]=obj(a,v)[0]
            b=b''
            for i,l in enumerate(L):
                c,cx={'Powered':(s.a['Gold'],ID),'Unpowered':(s.a['Lead'],ID),'Repairing':(old[l],ID),'EMDamage':(old[l],ID),'PhysDamage':(s.a['Lead'],((256,150,132,255),(0,0,0,0))),'Empty':(s.a['Hollow'],ID),'Add':(s.a['Gain'],ID),'Remove':(s.a['Loss'],ID),'Powered_Highlight':(s.a['GoldLit'],ID)}.get(l,(s.a['Lead'],((300,300,300,255),(0,0,0,0))))
                b+=(gone(i) if i else b'')+label(l)+put(i+1,c,cx=cx)+SHOW              # a depth for each state: some players keep what lies at a depth when they go back
            s.out[k]=w16(k)+w16(10)+b+END
            gold=next(c for c,n,_ in s.kids(old['Repairing']) if n=='Bar1_mc');s.out[gold]=w16(gold)+w16(1)+put(1,s.a['Gold'])+SHOW+END      # the bar inside the two animations
    def meter(s,host,n,at_,shelf):
        k=next(k for k,m,_ in s.kids(s.kid[host]) if m=='PowerMeter_mc');K={m:c for c,m,_ in s.kids(k) if m};assert len(K)==n,(host,len(K));b=shelf
        for i in range(1,n+1):x,y,z=at_(i-1);b+=put(1+2*i,K['Bar%d_mc'%i],x,y,z,name='Bar%d_mc'%i)
        s.out[k]=w16(k)+w16(1)+b+SHOW+END
    def chosen(s,k,x,y,parts):
        """what lies under the chosen system: the old sheet, unseen, for the pointer, and light that breathes"""
        a,hit=next((a,v) for a,v,_ in tags(s.M.db[k][1],4) if a in(26,70) and obj(a,v)[2]==1);b=tag(a,with_cx(a,hit,lambda c:NONE))
        for i,p in enumerate(parts):b+=put(3+i,p,x,y)
        b+=SHOW
        for f in range(1,40):
            a=round(255*(.80+.20*math.cos(2*math.pi*f/40)));b+=move(3,((256,256,256,a),(0,0,0,0)))+SHOW
        s.out[k]=w16(k)+w16(40)+b+END
    def unseen(s,k,test):
        """hides placements of a clip, and every later change of their colour; what they are made of stays"""
        q=[s.M.db[k][1][:4]];D=set();n=0
        for a,v,h in tags(s.M.db[k][1],4):
            if a in(26,70):
                o=obj(a,v)
                if o[0] is not None:(D.add if test(*o[:3]) else D.discard)(o[2])
                if o[2] in D and (o[0] is not None or v[0]&8):v=with_cx(a,v,lambda c:NONE);h=tag(a,v)[:-len(v)];n+=1
            q.append(h+v)
        assert n,k;s.out[k]=b''.join(q)
    def signs(s):
        n=0
        for k,(t,b) in list(s.M.db.items()):
            if t!=39 or b'ReactorClassA\0' not in b:continue
            L=[v.split(b'\0')[0].decode() for a,v,_ in tags(b,4) if a==43];base=s.kids(k)[0][0];c=w16(k)+w16(len(L))+put(1,base)
            for i,l in enumerate(L):
                p=SIGN[l];x,y,w,h=(float(v) for v in np.load(p+'.npz')['box']);z=max(w/45,h/42);c+=(gone(2) if i else b'')+label(l)+put(2,s.art(p,z,2.7),20-(x+w/2)/z,20-(y+h/2)/z)+SHOW
            s.out[k]=c+END;n+=1
        assert n==1,n
    def sheet(s):
        """the menu for large text shows the systems apart from the card, without a ground of their own: the same panel as in normal text goes under them"""
        x0,y0,x1,y1=-94,-160,428,343;p=s.pic(np.clip(P3.cut('panel',x1-x0,y1-y0),0,255).round().astype(np.uint8),x0,y0,x1-x0,y1-y0);b=s.out[s.pd];q=[b[:4],put(1,p)];first=True
        for a,v,h in tags(b,4):
            if first and a in(26,70):
                i=1 if a==26 else 2;assert u16(v,i)==1 and obj(a,v)[1]=='ShipPower_mc';v=v[:i]+w16(2)+v[i+2:];first=False       # the reactor lay lowest: one depth up
            q.append(h+v)
        assert sum(u16(v,1 if a==26 else 2)==2 for a,v,_ in tags(b''.join(q),4) if a in(26,70))==1;s.out[s.pd]=b''.join(q)
    def run(s):
        P,O=s.kid['ShipPower_mc'],s.kid['ShipOverview_mc'];C=s.kid['ComponentMeter1_mc'];assert all(s.kid['ComponentMeter%d_mc'%i]==C for i in range(1,7))
        s.bars();z=WIDE/BAR;u=BAR/METAL_W
        s.meter('ComponentMeter1_mc',12,lambda i:(11,FLOOR-12-METAL_Y*u-i*PITCH,1.),put(1,s.a['Shelf'],11,FLOOR-12+1.5))
        s.meter('ShipPower_mc',38,lambda i:(1.1+WIDE/2+i//PILE*STEP-12,BASE-7.05-METAL_Y*u*z-i%PILE*RISE,z),put(1,s.a['Long'],-12,BASE-7.05+1.5))
        sel=next(k for k,n,_ in s.kids(C) if n=='ActiveSelection_mc');s.chosen(sel,1.4,-104.4,(s.a['Glow'],s.a['Leaf']))
        sel=next(k for k,n,d in s.kids(P) if not n and s.M.db[k][0]==39 and u16(s.M.db[k][1],2)==40)
        s.chosen(sel,0,0,(s.a['Wide'],))
        flat=lambda k,n,d:n in('ComponentMeterFrame_mc','ShipPowerFrame_mc') or not n and s.M.db[k][0]!=39
        for k in(P,C,O):s.unseen(k,flat)
        s.unseen(s.pd,lambda k,n,d:n=='ConnectionLines_mc');s.signs()
        if s.large:s.sheet()
        out=[];first=min(s.out,key=lambda k:next(i for i,(t,b,_) in enumerate(s.ts) if t==39 and u16(b)==k));done_=False
        users={k for k in s.out}
        for t,b,h in s.ts:
            k=u16(b) if len(b)>1 else None
            if t==39 and k==first and not done_:out+=s.extra;done_=True
            out.append(tag(39,s.out[k]) if t==39 and k in s.out else h+b)
        open(s.path,'wb').write(pack(s.src,s.hd,out))
if __name__=='__main__':

    for a in sys.argv[1:]:
        for p in sorted(glob.glob(glob.escape(a)+'/spaceshipinfomenu*.swf')) if os.path.isdir(a) else [a]:
            n=os.path.getsize(p);Ship(p).run();print(p,'%d KB, was %d'%(os.path.getsize(p)>>10,n>>10))
