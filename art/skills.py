"""The skills' signs, the five badges they lie on, and the factions' emblems of the quest log, in the manner of icons.py.
python3 skills.py NAME[,NAME]|all|badges|factions [samples]      renders to out/ic/skills, out/ic/badges, out/ic/factions; the preview is /work/tmp/skills.png
A design is a list of layers from the bottom up, each (outline, material, options). A layer's height comes from what lies under it, so 'base' is rarely needed.
Hands, faces and animals take their contours from the game's symbol (trace.py), everything else is drawn here. Room: 28 units to the sides, 35 up and down."""
import sys
sys.path[:0]=['/work/art']
import icons as I
from icons import *
from trace import Figure as Fig
I.CELL=84.;I.Cell.__init__.__defaults__=(1,84.)                # a little more room than the other icons have
B='brass';ST='steel';BRONZE=('3a1c0c','b06c3a','f4cca0');FUR=('140c08','5c4230','b89a78');DEEP=('1a0306','6a1014','c8504a')
WOOD='wood:7a3c18';HIDE='leather:8a4a22'
USUAL={B:dict(rad=3.,h=.7),ST:dict(rad=5.,h=.55),'dark':dict(rad=2.,h=.1)}
def draw_(c,L,w=1.8):
    D=[q[0](c) if getattr(q[0],'__name__','')=='f_' else c.field(q[0]) for q in L];c.ground(np.maximum.reduce(D),w)
    for i,(d,q) in enumerate(zip(D,L)):
        m=q[1];o=dict(USUAL.get(m,dict(rad=7.,h=.5,rim=1.6) if isinstance(m,tuple) else dict(rad=5.,h=.45)));o.update(q[2] if len(q)>2 else {});on=d>.3
        if 'base' not in o:o['base']=1.+(float(np.percentile(c.z[on],70))-.55)*.8 if on.any() and i else 1.
        c.part(d,m,**o)
    return c
def P(*L,seed=300,w=1.8):return lambda:draw_(Cell(seed),L,w).end()
def within(a,b,out=False):
    """a, only inside (or outside) b"""
    def f_(c):
        q=[x(c) if getattr(x,'__name__','')=='f_' else c.field(x) for x in(a,b)];return np.minimum(q[0],-q[1] if out else q[1])
    return f_
turn=lambda a,L,x=0,y=0,s=1.:[(at(q[0],x,y,a,s),)+tuple(q[1:]) for q in L]
ell=lambda x,y,a,b,w,t=0:(lambda g:(g.save(),g.translate(x,y),g.rotate(math.radians(t)),g.scale(a,b),g.arc(0,0,1,0,7),g.restore(),g.set_line_width(w),g.stroke()))
curve=lambda w,*C:path(*C,w=w) if 0 else (lambda g:(g.set_line_width(w),g.set_line_cap(1),g.set_line_join(1),g.move_to(*C[0]),[g.curve_to(*q) if len(q)==6 else g.line_to(*q) for q in C[1:]],g.stroke()))
star=lambda x,y,r,t=GOLD,w=.26:(spark(x,y,r,w),t,dict(rim=1.3,rad=4,h=.6,hot=1.25))
bolt=lambda x,y,s=1.,a=0:at(poly_([(4,-26),(-13,3),(-2.6,3),(-6,26),(13,-6),(2.6,-6),(10,-26)],.8),x,y,a,s)
plus=lambda x,y,r:both(rr(x-r*.34,y-r,r*.68,2*r,.8),rr(x-r,y-r*.34,2*r,r*.68,.8))
flame=lambda x,y,s=1.:at(path(('m',0,-15),('c',3,-9,10,-4,10,5),('c',10,12,5,15,0,15),('c',-5,15,-10,12,-10,5),('c',-10,0,-6,-2,-5,-6),('c',-2,-5,0,-9,0,-15)),x,y,0,s)
FIRE=('a83a00','ffae2c','fff6c8');HOT=dict(rim=1.4,rad=6,h=.5,hot=1.3)
# ---- figures that come back in several signs
def astro(x=0,y=0,s=1.,wave=False,tone=AQUA):
    """a spacesuit from the front"""
    arm=line([(10,-5),(17,5),(17,15)],7.6);up=line([(10,-5),(19,-10),(21,-22)],7.4);left=at(arm,0,0);k=lambda f:at(f,x,y,0,s)
    L=[(rr(-13,-12,26,24,4),HIDE),(k(both(lambda g:(g.save(),g.scale(-1,1),arm(g),g.restore()),up if wave else arm)),IVORY,dict(rad=4,h=.6,rim=1.2)),(k(mirror(line([(5.6,12),(6.6,28)],9))),IVORY,dict(rad=4.6,h=.6,rim=1.2)),(k(mirror(rr(1.6,27,11,6,2))),HIDE),
       (k(rr(-11,-9,22,24,5)),IVORY,dict(rad=8,h=.45,rim=1.3)),(k(rr(-6,-2,12,8,1.6)),tone,dict(rim=1.2,rad=3,h=.4)),(k(oval(0,-18,11.6,11.6)),IVORY,dict(rad=9,h=.5,rim=1.3)),(k(oval(0,-17.4,8.2,6.8)),tone,dict(rim=1.4,rad=6,h=.5,hot=1.2))]
    L[0]=(k(L[0][0]),HIDE);return L
def shuttle(t,x=0,y=0,s=1.):
    """the ship of the weapon systems, from above"""
    k=lambda f:at(f,x,y,0,s);return [(k(mirror(poly_([(5,-2),(20,13),(20,19),(5,15)],.8))),t,dict(rad=5,h=.4)),(k(mirror(rr(2,15,6,6,1))),B),(k(path(('m',0,-25),('c',5,-20,8.4,-10,8.4,0),('l',8.4,17),('l',-8.4,17),('l',-8.4,0),('c',-8.4,-10,-5,-20,0,-25))),IVORY,dict(rim=1.6,rad=8,h=.55)),(k(oval(0,-8,3.9,6.4)),t,dict(rim=1.3,rad=4,h=.5,hot=1.25))]
def guns(t,shots,x=19.5,gun=None):
    """a ship with two guns that fire"""
    return P(*[(mirror(f),m,o) for f,m,o in shots],(mirror(gun or rr(x-3.6,4,7.2,17,1.4)),ST,dict(rad=3.6,h=.7)),(mirror(rr(x-4.6,9,9.2,4,1)),B),*shuttle(t,0,12,1.))
def pistol(s=1.,long=False):
    """a handgun that points right"""
    return [(curve(2.6,(4.6,-3),(3.4,5.6),(2.4,8.4,-6,8.4,-9.6,7.2)),B,dict(rad=1.3,h=.9)),(poly_([(-19,-2),(-8,-2),(-13.4,17.6),(-25.4,17.6)],1.6),WOOD),(poly_([(-22,-7.4),(15,-7.4),(15,-3.6),(3,-2.4),(-20,-1)],1.),B),(poly_([(-27,-14.5),(-23,-18.5),(22 if long else 27,-18.5),(22 if long else 27,-6.4),(-25,-6.4),(-27,-9)],1.),ST)]+([(rr(19,-17.6,20,10.2,2),ST,dict(rad=5,h=.6)),(rr(19,-17.6,3.6,10.2,.6),B)] if long else [])
knife=[(poly_([(-6,7),(-6,-26),(1.6,-38),(6.4,-27),(6.4,7)],.8),ST,dict(rad=6,h=.5)),(line([(-1,2),(-1,-22)],1.6),'dark'),(rr(-4.8,8,9.6,22,2.4),HIDE),(rr(-10.6,4.4,21.2,5.4,2),B),(oval(0,32,6,4.4),B)]
rifle=[(line([(8,-2.6),(38,-2.6)],4.8),ST,dict(rad=2.4,h=.9)),(rr(31,-9.4,3.4,7,.6),B),(poly_([(-37,-3),(-37,11),(-30,12),(-13,4),(-13,-6)],1.4),WOOD),(poly_([(-12,3),(-5,3),(-9,16),(-16,16)],1.),WOOD),(path(('m',-1,3),('l',8,3),('c',9,10,11,15,15,19),('l',7,23),('c',2,18,0,11,-1,3)),B,dict(rad=4)),(rr(6,-7.4,17,10.4,2),WOOD),(rr(-15,-8.4,23,12.4,1.6),ST)]
shotgun=[(curve(2.8,(-13,5),(-11,13,-2,13,-1,5)),B,dict(rad=1.4,h=.9)),(path(('m',-13,-7),('c',-22,-5,-27,2,-37,4),('l',-38,17),('c',-27,17,-20,10,-11,7)),WOOD,dict(rad=6)),(rr(-3,-8,41,5.6,1),ST,dict(rad=2.8,h=.9)),(rr(-3,-2.4,41,5.6,1),ST,dict(rad=2.8,h=.9)),(rr(6,-1,18,8.4,2.6),WOOD),(rr(-15,-8.6,14,15,2),B,dict(rad=5))]
sniper=[(line([(4,0),(40,0)],4.4),ST,dict(rad=2.2,h=.9)),(rr(33,-3.4,6.6,6.8,1),B),(path(('m',18,-3),('l',18,5),('l',-10,7),('c',-20,8,-26,13,-38,14),('l',-38,1),('c',-26,1,-20,-3,-12,-4)),WOOD,dict(rad=5)),(curve(2.6,(-9,6),(-8,13,0,13,1,6)),B,dict(rad=1.3,h=.9)),(rr(-13,-4.4,18,7,1.4),ST),(both(rr(-9,-9,3.4,6,.6),rr(3,-9,3.4,6,.6)),B),(rr(-16,-15.6,28,7.6,3),ST,dict(rad=3.8,h=.8)),(oval(10.6,-11.8,3.2,5),AQUA,dict(rim=1.2,rad=3,h=.5,hot=1.3))]
heavy=[(both(*[rr(4,y,33,5.6,1) for y in(-9.6,-2.8,4)]),ST,dict(rad=2.8,h=.9)),(both(rr(11,-11,4.6,22,1),rr(27,-11,4.6,22,1)),B),(curve(4,(-20,-10),(-20,-21,-4,-21,-4,-10)),B,dict(rad=2,h=.9)),(poly_([(-26,8),(-17,8),(-20,23),(-29,23)],1.2),WOOD),(rr(-29,-12.6,35,24,4),IVORY,dict(rad=9,h=.4)),(oval(-7,10.6,10,10),AMBER,dict(rad=8,h=.5,hot=1.1))]
revolver=[(curve(2.8,(-8,8),(-6,17,5,16,5,7)),B,dict(rad=1.4,h=.9)),(path(('m',-10,-6),('c',-19,-2,-24,8,-25,21),('l',-14,22),('c',-13,12,-8,8,-3,7)),WOOD,dict(rad=6)),(poly_([(-16,-13),(-11,-17),(-9,-9),(-14,-7)],.8),B),(rr(6,-3.6,21,4.8,1),B,dict(rad=2.4)),(rr(4,-13.4,27,9.4,1.2),ST),(rr(25,-16.6,3,4,.5),B),(rr(-12,-14.4,18,20.4,2.4),ST),(rr(-8.6,-11,12.6,14,2.6),B,dict(rad=6,h=.5)),(both(line([(-5.6,-6.6),(1,-6.6)],1.5),line([(-5.6,-1.2),(1,-1.2)],1.5)),'dark')]
padlock_=lambda x,y,s:[(q[0],q[1],{k:v for k,v in q[2].items() if k!='base'}) for q in padlock(x,y,s)]
coin=lambda x,y,r:[(oval(x,y,r,r),GOLD,dict(rim=r*.14,rad=r*.8,h=.3,hot=1.1)),(lambda g:(g.set_line_width(r*.3),g.new_sub_path(),g.arc(x,y,r*.46,math.radians(50),math.radians(310)),g.stroke()),EBONY,dict(rim=0,rad=2,h=.3))]
dome=lambda x,y,r:(lambda g:(g.arc(x,y,r,math.pi,0),g.close_path(),g.fill()))
cog=lambda r,n=8,t=5.:both(oval(0,0,r,r),*[at(poly_([(-t,-r-5.4),(t,-r-5.4),(t*1.3,-r+3),(-t*1.3,-r+3)],.5),0,0,360/n*i) for i in range(n)])
def compass(x,y,s,t):
    """a pair of dividers"""
    k=lambda f:at(f,x,y,0,s);return [(k(mirror(poly_([(1,-20),(6,-19),(20,24),(18.6,31),(14,26)],.8))),t,dict(rad=3,h=.6)),(k(rr(-2.4,-34,4.8,10,1)),B),(k(oval(0,-20.6,7,7)),B,dict(rad=5)),(k(oval(0,-20.6,2.6,2.6)),AQUA,dict(rim=.8,rad=2))]
person=lambda x,y,s:at(both(oval(0,-19,6.6,7),path(('m',-6,-10),('l',6,-10),('c',10,-10,12,-8,13,-4),('l',20,10),('l',15,13),('l',8,1),('l',8,30),('l',1,30),('l',1,12),('l',-1,12),('l',-1,30),('l',-8,30),('l',-8,1),('l',-15,13),('l',-20,10),('l',-13,-4),('c',-12,-8,-10,-10,-6,-10))),x,y,0,s)
missile=lambda t:[(mirror(poly_([(4,15),(12,24),(12,31),(4,27)],.8)),t,dict(rad=4)),(rr(-6.4,-20,12.8,48,1.4),IVORY,dict(rad=6,h=.55)),(path(('m',-6.4,-17),('c',-6.2,-27,-3,-32,0,-35),('c',3,-32,6.2,-27,6.4,-17)),t,dict(rad=6,h=.55,hot=1.2)),(rr(-7.2,-4,14.4,4.6,.8),B),(rr(-7.2,18,14.4,4.6,.8),B)]
pair=lambda L,S:[(mirror(q[0]),)+tuple(q[1:]) for q in L]
# ---- combat
C={}
C['ArmorPenetration']=P((path(('m',-20,-31),('l',-12,-31),('c',-10,-16,10,-16,12,-31),('l',20,-31),('c',19,-18,22,-10,27,-6),('l',26,28),('c',10,33,-10,33,-26,28),('l',-27,-6),('c',-22,-10,-19,-18,-20,-31)),'cloth:2f6f7c',dict(rim=1.6,rad=9,h=.4)),(rr(-18,-9,36,31,4),ST,dict(rad=7,h=.4)),(both(rr(-26.6,2,9,4,.6),rr(17.6,2,9,4,.6),rr(-26.6,15,9,4,.6),rr(17.6,15,9,4,.6)),B),
 (at(poly_([(16 if i%2==0 else 7)*np.array([math.sin(i*math.pi/7),math.cos(i*math.pi/7)]) for i in range(14)],.4),-3,8),'dark'),(at(both(rr(-4.6,-2,9.2,17,1),),0,4,-132),B,dict(rad=4.6)),(at(path(('m',-4.6,0),('c',-4.4,-8,-2,-12,0,-15),('c',2,-12,4.4,-8,4.6,0)),0,4,-132),GARNET,dict(rim=1.2,rad=4,h=.6,hot=1.2)))
C['Ballistics']=P((both(curve(13,(-3,30),(-1,20,16,20,14,7)),curve(9,(14,8),(13,-3,4,-3,-2,0))),AMETHYST,dict(rim=1.4,rad=6,h=.5,hot=1.1)),*turn(-30,pistol(),1,-11,.82),
 (curve(8.4,(13,8),(8,14,-9,16,-14,7),(-16,2,-13,-2,-9,-1)),AMETHYST,dict(rim=1.4,rad=4,h=.6,hot=1.15)),(both(oval(-4,28,1.9,2.3),oval(2,20.6,1.9,2.3)),IVORY,dict(rim=0,rad=2,h=.4)))
_=(0,-8,12,18);t=Fig('Combat_Crippling',[2],1.,-4,0,keep=_)
C['Crippling']=P((t([2],keep=_,grow=.5),IVORY,dict(rim=1.4,rad=8)),(t([2],keep=(13,-10,15,-6)),IVORY,dict(rim=1.2)),(poly_([(-7,-22),(4,-10),(-2,-7),(11,5),(5,8),(21,27),(12,10),(17,7),(6,-7),(11,-10)],.5),GARNET,dict(rim=1.3,rad=3,h=.5,hot=1.3)))
C['Demolitions']=I.Grenade
C['Dueling']=P(*turn(38,knife,-1,-1))
C['HeavyWeaponCertification']=P(*turn(-48,heavy,0,0,.95));C['RifleCertification']=P(*turn(-50,rifle,0,0,.98));C['ShotgunCertification']=P(*turn(-50,shotgun,0,0,.96));C['SniperCertification']=P(*turn(-52,sniper,0,0,.97))
C['PistolCertification']=P(*pistol());C['Targeting']=P(*turn(-14,revolver,-1,0,1.))
C['Incapacitation']=P((ell(0,4,31,9,3.4,20),B,dict(rad=1.7,h=.9)),star(-5,3,27,AQUA,.3),star(15,-20,13),star(17,19,9),star(-19,-22,8))
ray=lambda n,a,b,w:both(*[line([(a*math.sin(t),-a*math.cos(t)),(b*math.sin(t),-b*math.cos(t))],w) for t in[2*math.pi*(i+.5*(n==8))/n for i in range(n)]])
C['Lasers']=P((ray(8,16,30,5.4),GARNET,dict(rim=1.4,rad=3,h=.6,hot=1.25)),(oval(0,0,17,17),B,dict(rad=5)),(oval(0,0,11.6,11.6),GARNET,dict(rim=1.,rad=9,hot=1.35)))
C['ParticleBeams']=P((ray(12,15,32,3.8),B,dict(rad=1.9,h=.9)),(oval(0,0,13,13),AMETHYST,dict(rim=2.2,rad=10,hot=1.3)))
C['Marksmanship']=P(*turn(40,[(line([(0,-24),(0,30)],4.),WOOD),(mirror(poly_([(1,18),(9,25),(9,38),(1,31)],.6)),GARNET,dict(rim=1.2,rad=4,hot=1.1)),(poly_([(0,-38),(10,-18),(0,-23),(-10,-18)],.8),ST)]))
C['RapidReloading']=P((oval(7,-5,23,23),ST,dict(rad=6,h=.5)),(both(*[oval(7+13.4*math.sin(a),-5-13.4*math.cos(a),5.4,5.4) for a in[math.radians(72*i) for i in range(5)]]),B,dict(rad=4,h=.5)),(oval(7,-5,3.4,3.4),'dark'),(path(('m',-25,0),('c',-25,-13,-21,-21,-16.4,-25),('c',-11,-21,-7.6,-13,-7.6,0)),('4a1808','c8622e','ffc79a'),dict(rad=7,h=.6,base=5.5)),(rr(-26,-2,19.4,31,1.4),B,dict(rad=8,h=.55,base=6.)),(rr(-27.4,27,22.2,6,1.4),B,dict(base=8.)))
C['Sharpshooting']=P((lambda g:[(g.set_line_width(7),g.new_sub_path(),g.arc(0,0,26,math.radians(a+9),math.radians(a+81)),g.stroke()) for a in(0,90,180,270)],GARNET,dict(rim=1.5,hot=1.15,rad=4)),(hoop(0,0,16.5,3.4),B,dict(rad=1.7,h=.9)),(both(*[at(rr(-1.9,-31,3.8,22,.8),0,0,a) for a in(0,90,180,270)]),IVORY,dict(rim=.9,rad=2)),(oval(0,0,3.6,3.6),GARNET,dict(rim=1.,rad=3,hot=1.4)))
# ---- physical
H={}
t=Fig('Physical_Boxing',[2,3],1.5)
H['Boxing']=P((t([2,3],fill=True),HIDE,dict(rim=1.7,rad=8)),(t([2]),IVORY,dict(rim=1.4,rad=7)))
t=Fig('Physical_Concealment',[2,3],1.5)
H['Concealment']=P((t([2,3],fill=True),'dark',dict(h=.1)),(t([2],keep=(-3,4,4,9)),IVORY,dict(rim=1.4)),(t([2],keep=(0,-16,3,-12)),AMETHYST,dict(rim=1.5)),(t([3]),'cloth:2f6f7c',dict(rim=1.2)))
H['Decontamination']=P((path(('m',0,-33),('c',9,-27,18,-25,26,-25),('c',28,0,20,22,0,34),('c',-20,22,-28,0,-26,-25),('c',-18,-25,-9,-27,0,-33)),MOSS,dict(rim=2.2,rad=12,h=.35)),(both(*[at(lambda g:(g.new_sub_path(),g.arc(0,-11.5,9.,math.radians(-62),math.radians(242)),g.set_line_width(4.6),g.set_line_cap(1),g.stroke()),0,1,a) for a in(0,120,240)]),GOLD,dict(rim=1.1,rad=3,hot=1.2)),(hoop(0,1,7.4,2.6),B,dict(rad=1.3,h=.8)))
H['EnergyWeaponDissipation']=P(*astro(5,8,.82,False),(path(('m',-27,-5),('c',-20,-5,-14,-8,-12,-10),('c',-10,-8,-4,-5,2,-5),('c',3,14,-2,24,-12.5,30),('c',-23,24,-28,14,-27,-5)),ST,dict(base=7.,rad=7)),(bolt(-9,-15,.78,14),GOLD,dict(HOT,base=10.)))
H['EnvironmentalConditioning']=P(*[(both(*[line([(x,y),(x-3.4,y+8)],3.8) for x,y in S]),t,dict(rim=1.1,rad=2,hot=1.3)) for S,t in((((-19,-30),(-25,-12),(-24,8)),AQUA),(((25,-30),(27,-10),(27,8)),FIRE))],(curve(5,(-28,29),(-14,22,10,37,28,27)),B),*astro(0,-3,.9))
H['Fitness']=P((Fig('Physical_Fitness',[2],2.5)([2]),IVORY,dict(rim=1.5,rad=8)))
t=Fig('Physical_Gymnastics',[2],1.7)
H['Gymnastics']=P((t([3]),AMETHYST,dict(rim=1.,rad=3,hot=1.2)),(t([2]),IVORY,dict(rim=1.3,rad=6)))
t=Fig('Physical_MartialArts',[2,3,4,5],1.14);_=(-40,-45,40,3)
H['MartialArts']=P((t([2,3,4],box=_,fill=True,keep=(-3,-24,3,-18)),MOSS,dict(rim=1.6)),(t([4],keep=(-2,-12,2,-8)),GARNET,dict(rim=1.,rad=5)),(t([4],box=(-40,-45,40,-16.4)),GOLD,dict(rim=.7,rad=2,hot=1.3)),(t([3],box=(-9,-14,9,2)),IVORY,dict(rim=.7,rad=2)),
 (t([2,3,5],box=(-40,1,40,40),fill=True,keep=(-3,10,3,18)),HIDE,dict(rim=1.6)),(t([3],box=(-14,4,16,24)),IVORY,dict(rim=1.2)))
_=(-3,2,3,20);t=Fig('Physical_Mindfulness',[2],1.45,0,15,keep=_)
H['Mindfulness']=P((t([2],keep=_),IVORY,dict(rim=1.5,rad=7)),(both(ell(0,-21,18,7,3.,35),ell(0,-21,18,7,3.,-35)),AMETHYST,dict(rim=.7,rad=1.6,hot=1.3)),star(0,-21,9))
t=Fig('Physical_Neurostrikes',[2],1.2,0,8)
H['Neurostrikes']=P((t([2]),IVORY,dict(rim=1.6)),(t([2],keep=(-9,4,-6,8)),AMETHYST,dict(rim=1.2,hot=1.15)),(bolt(5,-14,.9,8),GOLD,HOT))
H['Nutrition']=P((lambda g:(poly(g,[(0,-29),(29,22),(-29,22)]),g.set_line_width(6),g.set_line_join(1),g.stroke()),GOLD,dict(rim=1.3,rad=3)),(oval(-8.6,8.6,8,7.6),GARNET,dict(rim=1.4,hot=1.15)),(path(('m',-8,0),('c',-8,-7,-3,-9,1,-9),('c',0,-3,-4,0,-8,0)),MOSS,dict(rim=.9,rad=2,hot=1.3)),(poly_([(2,-3),(5,-8),(11,-8),(14,-3)],.5),B),(rr(1.4,-3,13.2,19,.8),IVORY,dict(rim=1.3)),(rr(1.4,4,13.2,6,.3),AQUA,dict(rim=.9,rad=2,hot=1.2)))
H['PainTolerance']=P((path(('m',-26,35),('c',-24,25,-12,24,-9,20),('l',9,20),('c',12,24,24,25,26,35)),'cloth:2f6f7c',dict(rim=1.4)),(path(('m',0,-33),('c',17,-33,23,-20,21,-4),('c',20,10,10,25,0,27),('c',-10,25,-20,10,-21,-4),('c',-23,-20,-17,-33,0,-33)),IVORY,dict(rim=1.7,rad=13,h=.4)),(mirror(curve(2.2,(5,3),(8,6,12,6,15,2))),'dark'),(curve(2.2,(-6,16),(-2,18,2,18,6,16)),'dark'),(oval(0,-15,12,12),GARNET,dict(rim=1.4,rad=8,hot=1.2)),(oval(0,-15,5.4,5.4),GOLD,dict(rim=1.2,hot=1.35)))
t=Fig('Physical_Rejuvenation',[2],1.06)
H['Rejuvenation']=P((t([2,3,4,5],fill=True),AMETHYST,dict(rim=1.4)),(t([5]),GARNET,dict(rim=.9,rad=3)),(t([3]),FIRE,dict(rim=.9,rad=4,hot=1.15)),(t([4]),IVORY,dict(rim=1.3,base=5.)))
H['Stealth']=P((path(('m',0,-27),('c',9,-31,20,-32,28,-30),('c',29,-18,24,-7,13,-6),('c',7,-6,3,-11,0,-11),('c',-3,-11,-7,-6,-13,-6),('c',-24,-7,-29,-18,-28,-30),('c',-20,-32,-9,-31,0,-27)),AMETHYST,dict(rim=1.7)),(mirror(path(('m',5,-18),('c',9,-24,17,-24,21,-20),('c',17,-14,9,-14,5,-18))),'dark'),*turn(-20,pistol(long=True),-6,18,.78))
H['WeightLifting']=P(*turn(-32,[(rr(-33,-3,66,6,2),B),(mirror(rr(11,-20,8,40,2.4)),ST),(mirror(rr(18,-16,8,32,2.4)),GARNET,dict(rim=1.6,rad=5,hot=1.1))]))
H['Wellness']=P((at(HEART,0,-2),GARNET,dict(rim=2.4,rad=13,h=.5,hot=1.1)),(at(path(('m',-18,-9),('c',-18,-15,-14,-18,-10,-18),w=3.4),0,-2),IVORY,dict(rim=0,rad=2,h=.4)) if 0 else (oval(16,17,12.6,12.6),IVORY,dict(rim=1.8)),(plus(16,17,8),MOSS,dict(rim=1.,rad=3,hot=1.2)))
# ---- science
S={}
S['AneutronicFusion']=P((hoop(0,0,20,10),IVORY,dict(rim=1.8,rad=5)),(both(*[at(rr(-6,-34,12,20,2),0,0,a) for a in(0,90,180,270)]),ST),(both(*[at(rr(-2.6,-30,5.2,8,1),0,0,a) for a in(0,90,180,270)]),GARNET,dict(rim=1.,rad=2,hot=1.3)),(oval(0,0,11,11),AQUA,dict(rim=1.8,hot=1.4)))
S['Astrodynamics']=P((both(hoop(0,2,28,2.8),hoop(0,2,17,2.8)),B,dict(rad=1.4,h=.9)),(lambda g:(g.set_line_width(5),g.new_sub_path(),g.arc(0,2,28,math.radians(-52),math.radians(70)),g.stroke()),AQUA,dict(rim=1.,rad=2.4,hot=1.2)),(at(poly_([(0,-11),(6.4,5),(0,2),(-6.4,5)],.6),6,-30,-62),AQUA,dict(rim=1.2,rad=3,hot=1.2)),(oval(0,2,9.4,9.4),GOLD,dict(rim=1.6,hot=1.2)),(oval(18,-20,6.4,6.4),IVORY,dict(rim=1.4)),(oval(-13,13,5.4,5.4),GARNET,dict(rim=1.3,hot=1.1)))
S['Astrophysics']=I.Planet
S['Botany']=P((oval(0,-7,26,26),LAPIS,dict(rim=2.2,rad=20,h=.3,hot=1.05)),(curve(4.6,(10,35),(-4,20,2,10,8,2),(13,-6,13,-19,3,-20),(-4,-20,-7,-16,-8,-12)),MOSS,dict(rim=.9,rad=2.4,hot=1.25)),(both(path(('m',2,17),('c',-6,10,-15,11,-19,16),('c',-13,22,-4,23,2,17)),path(('m',6,24),('c',12,15,20,15,25,18),('c',22,26,14,29,6,24)),path(('m',11,-6),('c',15,-13,21,-12,24,-9),('c',20,-4,15,-2,11,-6))),MOSS,dict(rim=1.,rad=3,hot=1.25)),(path(('m',-9,-16),('c',-2,-10,-3,2,-13,8),('c',-22,1,-20,-12,-9,-16)),ROSE,dict(rim=1.5,hot=1.2)))
S['Chemistry']=P((path(('m',-13,-31),('l',3,-31),('l',3,-10),('l',20,20),('c',23,27,20,31,14,31),('l',-22,31),('c',-29,31,-31,27,-28,20),('l',-13,-10)),IVORY,dict(rim=1.9)),(path(('m',-17.6,5),('l',8,5),('l',16,20),('c',18,25,16,27,13,27),('l',-21,27),('c',-26,27,-27,25,-25,20)),AQUA,dict(rim=1.3,hot=1.25)),(rr(-16,-34,22,6,2),B),*turn(-28,[(rr(-15,-6.6,15,13.2,6),GARNET,dict(rim=1.4,hot=1.15)),(rr(0,-6.6,15,13.2,6),IVORY,dict(rim=1.4)),(rr(-2,-6.6,4,13.2,.5),B)],14,24))
S['Geology']=P((both(mirror(poly_([(8,33),(24,33),(27,16),(18,24)],.8)),rr(-20,28,40,7,2)),B,dict(rad=4)),(poly_([(-2,-34),(-15,-20),(-15,17),(-5,31),(-3,-16)],.5),('0c2a14','3f9a5a','c4f4c0'),dict(rim=1.,rad=5,hot=1.1)),(poly_([(-2,-34),(8,-20),(7,31),(-5,31),(-5,-16)],.5),('1a4a24','7fd08a','f0fff0'),dict(rim=1.,rad=5,hot=1.25)),(poly_([(-2,-34),(15,-16),(15,17),(7,31),(6,-16)],.5),('0a2412','2f7a48','a4e4ac'),dict(rim=1.,rad=5)),star(-21,-20,8),star(22,-26,6))
t=Fig('Science_Medicine',[3],1.35,1,-2)
S['Medicine']=P((t([3]),BRONZE,dict(rim=1.3)),(t([2],box=(-9,-45,40,45)),IVORY,dict(rim=1.2)),(oval(16,23,11.6,11.6),IVORY,dict(rim=1.7)),(plus(16,23,7.6),GARNET,dict(rim=1.,rad=3,hot=1.25)))
S['OutpostEngineering']=P((path(('m',-29,31),('c',-27,18,-15,15,0,15),('c',15,15,27,18,29,31)),('3a1408','b4582c','f0a878'),dict(rim=1.5)),(oval(-14,-25,8,8),LAPIS,dict(rim=1.5,hot=1.1)),(line([(18,8),(18,-34)],2.8),B,dict(rad=1.4,h=.9)),(poly_([(18,-34),(3,-29),(18,-23)],.6),GARNET,dict(rim=1.1,hot=1.15)),(dome(9,22,20),IVORY,dict(rim=1.8,rad=12)),(dome(9,22,9.6),AQUA,dict(rim=1.6,hot=1.2)),*astro(-16,10,.56))
S['PlanetaryHabitation']=P((both(at(both(rr(-7,-33,6,16,.6),rr(1,-29,6,14,.6)),0,7,-58),at(both(rr(-3,-34,7,18,.6),),0,7,-34)),ST),(both(at(poly_([(0,-36),(7,-20),(-7,-20)],.6),0,7,48),at(poly_([(0,-33),(7,-20),(-7,-20)],.6),0,7,78)),MOSS,dict(rim=1.2,hot=1.2)),(line([(-2,-10),(6,-35)],3.),B,dict(rad=1.5,h=.9)),(path(('m',6,-35),('c',12,-31,16,-37,23,-33),('l',20,-22),('c',13,-26,9,-20,2.6,-24)),GARNET,dict(rim=1.1,hot=1.2)),(oval(0,10,21,21),LAPIS,dict(rim=2.,rad=17,hot=1.1)),(oval(6,7,12,10),MOSS,dict(rim=1.2,rad=7,h=.3,hot=1.1)))
S['ResearchMethods']=P(*turn(8,[(poly_([(-22,-31),(11,-31),(22,-20),(22,31),(-22,31)],1.2),IVORY,dict(rim=1.8,rad=8,h=.3)),(poly_([(11,-31),(11,-20),(22,-20)],.4),B),(both(line([(-14,12),(4,12)],2.6),line([(-14,19),(4,19)],2.6),line([(-14,-20),(4,-20)],2.6)),'dark')]),(line([(-28,4),(-14,-5),(-5,2),(5,-8)],3.4),GARNET,dict(rim=0,rad=1.6,h=.6,hot=1.3)),(line([(17,12),(26,27)],6.4),WOOD,dict(rad=3,h=.7)),(oval(10,0,13,13),B,dict(rad=4)),(oval(10,0,9,9),AQUA,dict(rim=.8,hot=1.3)))
S['Scanning']=P((oval(0,0,30,30),('06121a','1e4654','7cc0cc'),dict(rim=3.,rad=26,h=.16)),(both(hoop(0,0,18,2.),hoop(0,0,9.4,2.)),B,dict(rad=1,h=.7)),(lambda g:(g.move_to(0,0),g.arc(0,0,26,math.radians(-78),math.radians(-30)),g.close_path(),g.fill()),MOSS,dict(rim=1.2,hot=1.4)),(both(oval(-14,10,3.6,3.6),oval(8,17,3.6,3.6)),GARNET,dict(rim=.9,hot=1.4)),(oval(0,0,4,4),B))
S['SpacesuitDesign']=I.Spacesuit
S['SpecialProjects']=P((within(cog(22),oval(0,0,14,14),True),IVORY,dict(rim=1.6,rad=5)),*compass(0,3,1.,GARNET))
S['Surveying']=P((both(*[lambda g,r=r:(g.set_line_width(4.4),g.set_line_cap(1),g.new_sub_path(),g.arc(0,-1,r,math.radians(-122),math.radians(-58)),g.stroke()) for r in(15,23.5,32)]),AQUA,dict(rim=1.,rad=2.4,hot=1.35)),(path(('m',-16,-8),('l',16,-8),('l',15,8),('l',8,15),('l',8,35),('l',-8,35),('l',-8,15),('l',-15,8)),IVORY,dict(rim=1.8,rad=7)),(rr(-11,-4,22,9,1.4),MOSS,dict(rim=1.3,rad=4,hot=1.35)),(rr(-4.4,17,8.8,14,2),HIDE))
half=lambda g:(g.rectangle(0,-40,40,80),g.fill())
S['Textiles']=P((curve(3.4,(0,-20),(0,-26),(6,-28,6,-35,0,-35),(-3,-35,-5,-33,-5,-31)),B,dict(rad=1.7,h=.9)),(at(I.tee,0,0,0,.96),'cloth:c8b48c',dict(rim=1.4)),(within(at(I.tee,0,0,0,.96),half),'cloth:4f7a3a',dict(rim=1.2)),(both(line([(-20,8),(12,23)],4.6),line([(-20,23),(12,8)],4.6)),ST,dict(rad=2.3,h=.8)),(both(hoop(18,26,6,3.6),hoop(18,5,6,3.6)),B,dict(rad=1.8,h=.9)),(oval(-3.6,15.6,2.6,2.6),B))
S['WeaponEngineering']=P((rr(-25,-23,50,42,1.4),LAPIS,dict(rim=1.6,rad=9,h=.25,hot=1.1)),(both(rr(-29,-26,8.4,48,4),rr(20.6,-26,8.4,48,4)),IVORY,dict(rim=1.3,rad=4)),*turn(0,pistol(),0,-1,.62),*turn(-9,[(rr(-22,-4.6,44,9.2,1),GOLD,dict(rim=1.2,rad=3)),(both(*[line([(x,-3),(x,0)],1.5) for x in(-14,-7,0,7,14)]),'dark')],0,28))
t=Fig('Science_Zoology',[2,3],1.28)
S['Zoology']=P((t([2]),B,dict(rad=3)),(t.at(oval(-9.4,-13.4,5.4,5.4)),AQUA,dict(rim=1.2,hot=1.2)),(t([3],grow=.8),MOSS,dict(rim=1.,rad=5,hot=1.25)))
# ---- social
O={}
sack=lambda x,y,s:[(at(path(('m',-5,-14),('c',-9,-20,-11,-24,-8,-26),('c',-3,-23,3,-29,9,-25),('c',10,-21,7,-18,5,-14)),x,y,0,s),HIDE),(at(path(('m',-5,-13),('c',-18,-5,-21,6,-18,13),('c',-14,20,14,20,18,13),('c',21,6,18,-5,5,-13)),x,y,0,s),HIDE,dict(rim=1.5,rad=9)),(at(rr(-7,-16,14,4.4,1.4),x,y,0,s),B)]
O['Bargaining']=P((both(lambda g:(g.set_line_width(4.6),g.new_sub_path(),g.arc(0,2,26,math.radians(140),math.radians(215)),g.stroke()),lambda g:(g.set_line_width(4.6),g.new_sub_path(),g.arc(0,2,26,math.radians(-40),math.radians(35)),g.stroke()),at(poly_([(0,-8),(7,4),(-7,4)],.6),20,-18,-40),at(poly_([(0,-8),(7,4),(-7,4)],.6),-20,22,140)),GOLD,dict(rim=1.1,rad=2.6,hot=1.15)),*sack(0,-9,.94),*coin(0,-5,8.),(rr(-13,14,26,19,1.2),GARNET,dict(rim=1.4,base=5.)),(both(rr(-2.6,13,5.2,20,.5),rr(-15,11.6,30,5.6,1)),GOLD,dict(rim=1.,rad=2.4,base=7.5,hot=1.1)))
_=list(range(2,13));t=Fig('Social_Commerce',_,1.17)
O['Commerce']=P((t(_,fill=True),BRONZE,dict(rim=1.5)),(t.at(rr(-3.2,-24,12,31,6)),GOLD,dict(rim=1.6,rad=6,base=5.,hot=1.1)),(t.at(rr(0,-20,5.6,20,2.8)),MOSS,dict(rim=1.,rad=3,hot=1.25)),(t([2]),BRONZE,dict(rim=1.3,base=7.)))
_=dict(cut=((-40,-45,40,-6.5),));t=Fig('Social_Diplomacy',[2,3],1.1,0,7,**_)
O['Diplomacy']=P((t([2,3,4],fill=True,**_),EBONY,dict(rim=1.2)),(t([3],**_),IVORY,dict(rim=1.3,base=3.)),(t([2],**_),BRONZE,dict(rim=1.3,base=4.)),star(0,-22,11),star(-16,-17,7),star(16,-17,7))
_=dict(box=(-40,9,40,31));t=Fig('Social_Gastronomy',[2],1.12,0,22,**_)
O['Gastronomy']=P((t([2],fill=True,**_),IVORY,dict(rim=1.4,base=2.)),(both(oval(0,10,27,4.4)),B,dict(rad=4,h=.5,base=5.)),(within(at(oval(0,0,17,13),2,1,-24),rr(-40,-40,80,49.5,0)),MOSS,dict(rim=1.5,rad=5,base=5.5,hot=1.1)),(within(at(oval(-2.,-2.,12.6,9.),2,1,-24),rr(-40,-40,80,47,0)),FIRE,dict(rim=1.,rad=6,hot=1.1)),(at(oval(-2.,-2.,4.6,2.8),2,1,-24),'dark'),star(-13,-23,9),star(4,-28,6))
_=(4,10,8,28);t=Fig('Social_Instigation',[2],1.05,9,17,keep=_)
O['Instigation']=P((person(-7,-20,.46),MOSS,dict(rim=1.1,rad=4,hot=1.15)),(person(17,-20,.46),MOSS,dict(rim=1.1,rad=4,hot=1.15)),(within(person(-13,13,.96),rr(-40,-20,80,55,0)),AQUA,dict(rim=1.5)),(line([(5,8),(5,-7)],3.4),WOOD,dict(base=6.)),(t([2],keep=_,fill=True),BRONZE,dict(rim=1.5,base=5.)),(flame(5,-13,.72),FIRE,dict(HOT,base=7.)))
t=Fig('Social_Intimidation',[2],1.)
O['Intimidation']=P((path(('m',0,-36),('c',20,-36,26,-22,26,-4),('c',27,20,18,36,0,36),('c',-18,36,-27,20,-26,-4),('c',-26,-22,-20,-36,0,-36)),('0c0604','2a1a12','5a4030'),dict(rim=1.9,rad=14,h=.3)),(t([2]),FUR,dict(rim=.9,rad=5,hot=1.15)),(t.at(oval(0,11,13,8)),GARNET,dict(rim=0,rad=8,h=.2)),(t([3]),IVORY,dict(rim=1.,rad=4)),(t([4]),GOLD,dict(rim=.8,rad=3,hot=1.4)))
t=Fig('Social_Isolation',[3,5],1.16,0,-1)
O['Isolation']=P((oval(0,0,26,34),MOSS,dict(rim=2.2,rad=20,h=.22)),(oval(0,24,15,4.6),'dark'),(t([3,5],fill=True),IVORY,dict(rim=1.3,rad=6)),(t([5]),AQUA,dict(rim=.7,rad=2,hot=1.3)))
O['Leadership']=P((line([(20,34),(20,-34)],3.6),WOOD,dict(rad=1.8,h=.9)),(path(('m',19,-34),('c',10,-36,4,-29,-4,-29),('c',-12,-29,-18,-26,-25,-20),('c',-16,-22,-8,-20,-1,-20),('c',8,-20,12,-24,19,-19)),GOLD,dict(rim=1.3,rad=5,hot=1.1)),*astro(-17,15,.58,False,MOSS),*astro(3,6,.84))
O['Manipulation']=P((both(*[line([(x,-28),(x,y)],2.4) for x,y in((-19,9),(-7,-8),(7,-8),(19,9))]),B,dict(rad=1.2,h=.9)),(both(at(rr(-27,-3.2,54,6.4,2),0,-29,-6),at(rr(-16,-2.8,32,5.6,2),0,-29,12)),WOOD,dict(rad=3,h=.6)),(person(0,7,.9),IVORY,dict(rim=1.5,rad=6)))
t=Fig('Social_Negotiation',[2,4],1.12)
O['Negotiation']=P((t([2,4],box=(-40,-45,40,-6),fill=True),BRONZE,dict(rim=1.3)),(t([2,4],box=(-40,9,40,45),fill=True),IVORY,dict(rim=1.3)),*coin(0,2.6,10.4))
O['OutpostManagement']=P((rr(-29,18,58,8,1.4),B),(line([(-21,18),(-21,-30)],3.),B,dict(rad=1.5,h=.9)),(poly_([(-20,-30),(-3,-24.6),(-20,-18)],.6),GARNET,dict(rim=1.1,hot=1.15)),(dome(-3,19,19),AQUA,dict(rim=1.9,rad=13,hot=1.1)),(both(rr(-4,0,2.4,18,0),),B,dict(rad=1,h=.6)),(rr(11,3,17,16,7),IVORY,dict(rim=1.6)),(rr(16,8,7.4,11,1.4),HIDE),(rr(-14,23,28,11,1.4),IVORY,dict(rim=1.3,base=6.)),(line([(-9,28.6),(9,28.6)],2.4),'dark'))
t=Fig('Social_Persuasion',[2,3],1.1,0,0)
O['Persuasion']=P((t([2]),BRONZE,dict(rim=1.6,rad=9)),(t([3,4,5],box=(5,-20,40,40),fill=True,keep=(8,4,16,14)),IVORY,dict(rim=1.6,rad=9)),star(0,20,8),star(-1,-4,6.4),star(4,-18,5))
O['Scavenging']=P((at(rr(-24,-7,48,15,4),0,-6,-16),HIDE,dict(rim=1.5)),(both(at(rr(-15,-7.4,5,15.6,.6),0,-6,-16),at(rr(10,-7.4,5,15.6,.6),0,-6,-16)),B),(rr(-23,4,46,6,1),'dark'),(rr(-25,8,50,25,2),HIDE,dict(rim=1.7,rad=7)),(both(rr(-17,7.4,6,26,.6),rr(11,7.4,6,26,.6)),B),(rr(-5,12,10,10,1.6),GOLD,dict(rim=1.3)),*coin(-7,-24,10),star(13,-27,7))
O['ShipCommand']=P((poly_([(-8,14),(8,14),(26,31),(26,35),(-26,35),(-26,31)],.8),B,dict(rad=5)),(rr(-5,-2,10,26,1.4),ST),(mirror(path(('m',4,4),('l',13,4),('c',18,4,18,0,18,-6),('l',18,-14),w=6.4)),ST,dict(rad=3.2,h=.7)) if 0 else (mirror(curve(6.6,(3,7),(12,7),(20,7,21,2,21,-8))),ST,dict(rad=3.3,h=.7)),(mirror(rr(15,-29,11.4,25,3)),HIDE,dict(rim=1.4,rad=5)),(mirror(rr(12.6,-32,8,7,1.6)),GARNET,dict(rim=1.2,rad=3,hot=1.3)),(rr(-9.6,-22,19.2,22,2),IVORY,dict(rim=1.6)),(rr(-6,-18,12,13,1),AQUA,dict(rim=1.1,rad=4,hot=1.25)))
t=Fig('Social_Theft',[2],1.24,1,-5)
O['Theft']=P((t([2]),IVORY,dict(rim=1.5,rad=8)),(at(both(poly_([(-15,14),(3,14),(9,21),(-6,35),(-21,21)],.6)),-4,-2),AQUA,dict(rim=1.5,rad=8,hot=1.2)),(at(both(line([(-20,21.4),(8,21.4)],1.4),line([(-10.6,21.4),(-6,33)],1.4),line([(-1.6,21.4),(-6,33)],1.4)),-4,-2),B,dict(rad=.7,h=.9)),star(-18,8,6))
t=Fig('Social_Xenosociology',[2],1.06)
O['Xenosociology']=P((t.at(oval(0,-14,14.6,14.6)),AMETHYST,dict(rim=1.6,rad=12,h=.25)),(within(t([1]),t.at(oval(0,-14,13.2,13.2))),IVORY,dict(rim=.8,rad=4)),(t([2],keep=(-1,18,1,21),grow=.9),AQUA,dict(rim=1.2,rad=4,hot=1.25)))
# ---- technology
E={}
E['Astrodynamics']=S['Astrodynamics']
E['BallisticWeaponSystems']=guns(GOLD,[(both(*[path(('m',16.4,y+7),('l',16.4,y),('c',16.6,y-4,18,y-6,19.5,y-8),('c',21,y-6,22.4,y-4,22.6,y),('l',22.6,y+7)) for y in(-26,-8)]),('4a1808','d8702e','ffd0a0'),dict(rim=1.1,rad=3,hot=1.25))])
E['EMWeaponSystems']=guns(AQUA,[(poly_([(22,-35),(14.6,-16),(18.6,-16),(16.4,5),(25.6,-20),(21.4,-20),(25.4,-35)],.4),AQUA,dict(rim=1.1,rad=3,hot=1.4))])
E['EnergyWeaponSystems']=guns(GARNET,[(path(('m',19.5,-35),('c',21,-20,25,-10,23.6,-3),('c',22.6,3,16.4,3,15.4,-3),('c',14,-10,18,-20,19.5,-35)),GARNET,dict(rim=1.2,rad=3,hot=1.4))])
E['ParticleBeamWeaponSystems']=guns(AMETHYST,[(poly_([(14,-35),(25,-35),(22,5),(17,5)],.3),AMETHYST,dict(rim=1.2,rad=4,hot=1.4))],gun=both(rr(15.9,7,7.2,15,1.4),poly_([(13.6,0),(25.4,0),(23,8),(16,8)],.6)))
E['TurretWeaponSystems']=P((both(*[line([(-17,y),(-17,y+4)],5.2) for y in(-33,-22,-11)]),FIRE,dict(rim=1.,rad=2.4,hot=1.3)),*shuttle(AQUA,9,9,1.06),(rr(-19.6,-4,5.2,14,1),ST,dict(rad=2.6,h=.9)),(oval(-17,15,10.6,10.6),B,dict(rad=7)),(oval(-17,15,5.4,5.4),GARNET,dict(rim=1.2,hot=1.3)))
E['BoostAssaultTraining']=P((both(flame(-20,26,.62),flame(-9,31,.5)),FIRE,HOT),*[(at(q[0],0,0,24),)+tuple(q[1:]) for q in [(mirror(rr(9,-10,8,24,3.6)),GOLD,dict(rim=1.4))]+astro(0,-3,.95,True)])
E['BoostPackTraining']=I.jets(True)
E['EngineSystems']=P((path(('m',-10,10),('l',10,10),('c',12,20,6,28,0,36),('c',-6,28,-12,20,-10,10)),FIRE,dict(HOT,rad=8)),(path(('m',-7,-14),('l',7,-14),('c',9,-4,17,4,18,14),('l',-18,14),('c',-17,4,-9,-4,-7,-14)),ST,dict(rad=9,h=.5)),(rr(-20,11,40,6,2),B),(rr(-12.6,-5,25.2,4.6,1.4),B),(rr(-10,-35,20,20,3),IVORY,dict(rim=1.6)),(rr(-12,-20,24,6.4,1.6),B),(rr(-5,-31,10,7,1.4),AQUA,dict(rim=1.1,hot=1.3)))
E['MissileWeaponSystems']=P((oval(12,-15,17,17),AQUA,dict(rim=2.,rad=14,h=.35)),(path(('m',-10,10),('c',-18,18,-26,26,-30,30),('l',-20,35),('c',-14,30,-8,22,0,18)),FIRE,dict(HOT,rad=5)),*turn(42,missile(GARNET),0,2,.8))
E['Payloads']=P(*turn(0,[(mirror(poly_([(8,16),(20,27),(20,34),(8,30)],.8)),GARNET,dict(rim=1.4)),(rr(-9,-12,18,45,1.4),IVORY,dict(rim=1.6,rad=8)),(path(('m',-9,-12),('c',-8.6,-24,-5,-31,0,-35),('c',5,-31,8.6,-24,9,-12)),GARNET,dict(rim=1.5,rad=8,hot=1.15)),(rr(-15,-6,30,19,2),HIDE,dict(rim=1.6,base=5.)),(both(rr(-10,-6.6,4,20,.5),rr(6,-6.6,4,20,.5)),B),(rr(-3.6,0,7.2,7,1),GOLD,dict(rim=1.1))]))
E['Piloting']=P((path(('m',-9,-12),('c',8,-2,14,18,-1,35),('l',-14,35),('c',4,18,2,0,-13,-8)),AQUA,dict(rim=1.4,rad=5,hot=1.25)),(path(('m',-5,-14),('c',16,-4,24,18,13,35),('l',6,35),('c',14,18,8,0,-9,-10)),AMETHYST,dict(rim=1.2,rad=4,hot=1.2)),*turn(-38,shuttle(AQUA),-10,-17,.8),star(18,-22,8),star(-20,12,6))
E['Robotics']=P((path(('m',-20,35),('l',-16,20),('l',6,20),('l',10,35)),IVORY,dict(rim=1.6)),(line([(-5,15),(-14,-8)],9.),ST,dict(rad=4.5,h=.7)),(line([(-14,-8),(3,-26)],7.6),ST,dict(rad=3.8,h=.7)),(line([(3,-26),(18,-14)],6.4),ST,dict(rad=3.2,h=.7)),(both(curve(4.,(18,-12),(10,-6,10,2,14,6)),curve(4.,(20,-12),(28,-6,28,2,23,6))),GOLD,dict(rim=.8,rad=2)),(both(oval(-5,15,9.4,9.4),oval(-14,-8,7.4,7.4),oval(3,-26,6.6,6.6),oval(18,-14,5.6,5.6)),B,dict(rad=5)),(both(oval(-5,15,4,4),oval(-14,-8,3,3)),AQUA,dict(rim=.8,hot=1.3)))
E['Security']=P((lambda g:[(g.set_line_width(6),g.new_sub_path(),g.arc(0,0,28,math.radians(a+7),math.radians(a+83)),g.stroke()) for a in(30,120,210,300)],ST,dict(rad=3,h=.7)),(lambda g:[(g.set_line_width(5.4),g.new_sub_path(),g.arc(0,0,20,math.radians(a+12),math.radians(a+108)),g.stroke()) for a in(0,120,240)],AQUA,dict(rim=1.2,rad=3,hot=1.25)),*padlock_(0,0,.62))
E['ShieldSystems']=P((path(('m',0,-36),('c',16,-26,26,0,27,21),('c',18,31,-18,31,-27,21),('c',-26,0,-16,-26,0,-36)),AQUA,dict(rim=2.,rad=14,h=.35,hot=1.1)),(path(('m',0,-25),('c',10,-16,17,2,18,16),('c',10,21,-10,21,-18,16),('c',-17,2,-10,-16,0,-25)),('080c20','1c2a5a','6a86c8'),dict(rim=1.2,rad=9,h=.2)),(flame(0,16,.5),FIRE,HOT),*shuttle(GARNET,0,-1,.62))
E['StarshipDesign']=P((mirror(poly_([(11,-14),(25,-4),(25,12),(11,12)],1.)),AQUA,dict(rim=1.5)),(poly_([(-10,-20),(0,-35),(10,-20)],1.),AQUA,dict(rim=1.5,hot=1.1)),(both(rr(-11,-19,22,14,1.2),rr(-11,10,22,12,1.2)),IVORY,dict(rim=1.5)),(rr(-11,-4,22,13,1.2),GOLD,dict(rim=1.5)),(mirror(rr(1.4,22,8,7,1)),B),*turn(48,[(rr(-3.6,-14,7.2,24,.8),GOLD,dict(rim=1.,base=7.)),(poly_([(-3.6,10),(3.6,10),(0,18)],.4),IVORY,dict(rim=.6,base=7.)),(rr(-3.6,-18,7.2,5,1),GARNET,dict(rim=.8,base=7.))],14,22))
E['StarshipEngineering']=P(*compass(0,2,1.02,ST)[:1],(cog(19),B,dict(rad=5)),(oval(0,0,15,15),LAPIS,dict(rim=1.2,rad=12,h=.25)),*shuttle(GARNET,0,1,.56),*compass(0,2,1.02,ST)[1:])
E['TargetingControlSystems']=P((hoop(0,0,28,5.6),ST,dict(rad=2.8,h=.8)),(oval(0,0,21,21),('06121a','1e4654','7cc0cc'),dict(rim=2.2,rad=17,h=.2)),(both(*[at(line([(-5,-16),(0,-11),(5,-16)],3.8,1),0,0,a) for a in(0,90,180,270)]),FIRE,dict(rim=.8,rad=2,hot=1.2)),(plus(0,0,6.4),IVORY,dict(rim=.8,rad=2)))
# ---- for skills that have no picture of their own, in the same places as the game's
D={'1_Default':P((bolt(0,0,1.25),GOLD,HOT)),'2_Default':S['Surveying'],'3_Default':I.ship(AMETHYST,330),'4_Default':P((Fig('4_Default',[2],1.1)([2]),IVORY,dict(rim=1.5,rad=9))),'5_Default':I.Helmet}
SKILLS={'%s_%s'%(g,k):f for g,L in(('Combat',C),('Physical',H),('Science',S),('Social',O),('Technology',E)) for k,f in L.items()};SKILLS.update(D)
# ---- the badges
OUT={'Combat':path(('m',-24,-35.4),('l',24,-35.4),('c',25.6,-35.4,26.4,-34.4,26.4,-33),('l',26.4,8),('c',26.4,24,15,35.4,0,35.4),('c',-15,35.4,-26.4,24,-26.4,8),('l',-26.4,-33),('c',-26.4,-34.4,-25.6,-35.4,-24,-35.4)),
 'Physical':poly_([(-11.6,-34.2),(11.6,-34.2),(25,9.6),(24.8,15.4),(15.6,34.2),(-15.6,34.2),(-24.8,15.4),(-25,9.6)],1.5),'Science':oval(0,0,26.6,35.4),'Social':poly_([(-16,-34.2),(16,-34.2),(25,0),(16,34.2),(-16,34.2),(-25,0)],1.5),'Technology':poly_([(0,-34.8),(25,-24.6),(25,24.6),(0,34.8),(-25,24.6),(-25,-24.6)],1.5)}
TONE=dict(Combat=('1c0206','6a0f16','d8605a'),Physical=('06160a','2a5a2c','9cc884'),Science=('04101e','1c4a72','8cc0e0'),Social=('1c1202','7a5a14','f0d080'),Technology=('0e0624','43307e','b8a0f0'))
GEM=dict(Combat=GARNET,Physical=MOSS,Science=AQUA,Social=TOPAZ,Technology=AMETHYST)
def badge(cat,n):
    """n: 0 not learned, 1 to 4 the rank. The ground grows lighter, the rim wider and brighter; rank 3 has a second line, rank 4 a stone at the top"""
    def f():
        c=Cell(350+n);d=c.field(OUT[cat]);c.ground(d,.9);t=TONE[cat];rim=(1.7,2.,2.7,2.8,3.)[n]
        if n==0:c.part(d,'leather:3a2a20',base=1.,rim=rim,rad=5,h=.15,tint='8a7460')
        else:
            k=(.62,.85,1.,1.2)[n-1];c.part(d,tuple(shade(q,k) for q in t),base=1.,rim=rim,rad=16,h=.16,tint=('b07a48','dcae62','f0c460','ffd46a')[n-1],vein=.7)
        if n>2:c.part(np.minimum(d-4.5,5.9-d),B,base=2.6,rad=.7,h=.9,tint='f0c460',seam=False)
        if n==4:
            y=-33.;q=poly_([(0,y-4.6),(6.6,y),(0,y+7.4),(-6.6,y)],.8);c.sil=np.maximum(c.sil,c.field(q));c.shape(q,GEM[cat],base=6.,rim=1.5,rad=5,h=.6,hot=1.45)
        return c.end()
    return f
BADGES={'%s%d'%(k,n):badge(k,n) for k in OUT for n in range(5)}
def plate(cat,e=4.8):
    """the gold behind the chosen skill: the badge's own shape, e units larger all around, shaded like the bars of gold. Rendered in grey, then dyed by icons.METAL"""
    def big(g):x,y=OUT_R[cat];g.save();g.scale(1+e/x,1+e/y);OUT[cat](g);g.restore()
    def f():
        c=Cell(360);d=c.field(big);c.ground(d,.9);c.part(d,'steel',base=2,rad=1.4,h=.9,tint='c8c8c8',rough=.24,seam=False)
        t=np.clip(d/1.6,0,1);c.z=np.where(d>0,4.4+1.3*np.sqrt(1-(1-t)**2)+.13*np.clip(d-1.6,0,9),c.z).astype(np.float32)       # a rounded edge, and a face that rises a little towards the badge, so that its upper side is lit
        k=1.3-.55*np.clip((c.Y+34)/56,0,1);c.col=np.where((d>0)[...,None],np.clip(c.col*k[...,None],0,1),c.col).astype(np.float32);return c.end()
    return f
OUT_R=dict(Combat=(26.4,35.4),Physical=(25,34.2),Science=(26.6,35.4),Social=(25,34.2),Technology=(25,34.8))
PLATES={k:plate(k) for k in OUT}
# ---- the emblems in the quest log
F={}
disc=lambda t,**o:(oval(0,0,30,30),t,dict(dict(rim=2.8,rad=24,h=.2),**o))
arc=lambda y,r,x=0:within(oval(x,y,r,r),oval(0,0,27.2,27.2))
SLATE=('0c1420','33455e','86a4c8');UCBLUE=('2a4264','7792bc','cfe2ff');ICE=('4880b8','a4ccfa','e6f2ff');PEARL=('6076a0','d6e6ff','f2f8ff');SILVER='c8dcec'      # United Colonies: slate, steel blue, ice blue and white, and the lines inside are silver
NAVY=('04163a','174682','5f90cc');F['Constellation']=P(disc(NAVY,vein=.3),(arc(41,30),GOLD,dict(rim=.8,rad=3)),(arc(42.3,28.2),('8a3210','f07c46','ffd0a8'),dict(rim=.7,rad=5,hot=1.05)),(arc(40.1,22.6,-6),('5a0818','cc2440','ff9a9a'),dict(rim=.8,rad=8,hot=1.)),*[(spark(x,y,r,.34),PEARL,dict(rim=q*.85,rad=3,h=.6,hot=1.3,tint=SILVER,vein=0)) for x,y,r,q in((0,-16.6,6.8,.8),(0,-1.2,5.6,.8),*((m*a,b,r,.8 if r>4 else .55) for m in(1,-1) for a,b,r in((9.8,-7.2,3.8),(16.8,5,4.7),(6.7,6.4,3.6))))])     # eight stars, white on navy, and below them the red off to the left in an orange crescent, as on the game's
hexa=lambda r,x=0,y=0:poly_([(x+r*math.sin(math.radians(a)),y-r*math.cos(math.radians(a))) for a in range(0,360,60)],.9)
F['Blackfleet']=P((hexa(31),('0c0204','34080c','8a2a28'),dict(rim=2.8,rad=12,h=.25)),(Fig('BlackfleetIcon',[1],1.42)([1],keep=(-2,-8,2,-4),fill=True),GARNET,dict(rim=1.5,rad=8,hot=1.2)),(mirror(hexa(5.4,7.4,4.6)),'dark'),(poly_([(-4,14),(0,10.4),(4,14),(4,17.6),(0,15.4),(-4,17.6)],.3),'dark'))
F['Freestar']=P(disc(('0a0806','2e2a2a','8a8688')),(Fig('FreestarIcon',[1],1.2,0,0)([1],keep=(-5,4,5,9)),GOLD,dict(rim=1.3,rad=6,hot=1.1)),(poly_([((8.6 if i%2==0 else 3.6)*math.sin(math.pi*i/5),-16-(8.6 if i%2==0 else 3.6)*math.cos(math.pi*i/5)) for i in range(10)],.5),GOLD,dict(rim=1.1,rad=3,hot=1.3)))
F['Missions']=P((oval(-2,3,20,20),AQUA,dict(rim=2.,rad=16,h=.45,hot=1.1)),(Fig('MissionsColorIcon',[1],.96,-2,3)([2]),GARNET,dict(rim=1.2,rad=4,hot=1.25)),star(19,-18,13),star(-24,-14,8))
F['NoFaction']=P((rr(-27,-27,54,54,12),('020a0e','0a2028','3a7884'),dict(rim=1.,rad=8,h=.15,vein=.2)),(Fig('NoFactionIcon',[1],2.)([1],grow=.5),('0c7890','2cc4e0','d4fbff'),dict(rim=.9,rad=5,hot=1.2)))      # in the quest log it is 24 units: a dark ground, or the figure drowns
F['RyujinIndustries']=P((rr(-28,-28,56,56,6),GARNET,dict(rim=2.8,rad=14,h=.25,hot=1.1)),(Fig('RyujinIndustriesColorIcon',[2],1.02)([2],keep=(-10,-18,10,16)),IVORY,dict(rim=1.2,rad=4,hot=1.1)))
F['TerranArmada']=P((Fig('TerranArmadaColorIcon',[2],1.08)([1,2,3,4,5],fill=True),('06101c','1a3c54','6a9cb8'),dict(rim=3.,rad=10,h=.25)),(Fig('TerranArmadaColorIcon',[2],1.08)([3,4]),FIRE,dict(rim=1.,rad=4,hot=1.1)),(spark(0,-18,7.4,.3),IVORY,dict(rim=.9,rad=3,hot=1.3)))
F['TrackersAlliance']=P(disc(IVORY),(hoop(0,0,23.4,2.8),LAPIS,dict(rim=.6,rad=1.4)),(path(('m',0,29),('c',-7,18,-15.6,10,-15.6,-3),('c',-15.6,-12,-9,-18.6,0,-18.6),('c',9,-18.6,15.6,-12,15.6,-3),('c',15.6,10,7,18,0,29)),GARNET,dict(rim=1.4,rad=7,hot=1.15)),(oval(0,-3,10,10),LAPIS,dict(rim=1.2,rad=6,hot=1.1)),(oval(0,-3,4.4,4.4),IVORY,dict(rim=.9,rad=3)),(curve(3.6,(3,-8),(10,-12),(18,-19)),GARNET,dict(rim=.7,rad=2)),(at(poly_([(0,-9),(5.4,6),(0,3.4),(-5.4,6)],.6),20,-20,48),LAPIS,dict(rim=1.,rad=3)))
UCF=Fig('UnitedColoniesColorIcon',[2],1.1)
F['UnitedColonies']=P(disc(UCBLUE,rad=6,vein=.3),(oval(0,0,24.4,24.4),SLATE,dict(rim=.8,rad=18,h=.15,tint=SILVER,vein=.3)),(within(path(('m',0,-25),('c',1.2,-4,5.4,13,16,19),('c',8,26,-8,26,-16,19),('c',-5.4,13,-1.2,-4,0,-25)),oval(0,0,24,24)),ICE,dict(rim=.7,rad=6,h=.3,tint=SILVER,vein=.3)),*[(UCF([2],box=b),PEARL,dict(rim=.7,rad=3,hot=1.15,tint=SILVER,vein=0)) for b in((-20,-12,-2.5,8),(2.5,-12,20,5))],(spark(0,8.6,11.4,.28),PEARL,dict(rim=.8,rad=3,hot=1.25,tint=SILVER,vein=0)))
F['Varuun']=P((Fig('VaruunIcon',[1],1.8)([1],grow=1.2),('1a1030','6e58a8','d8c8f8'),dict(rim=1.3,rad=5,h=.6,hot=1.35)))
F['VaruunCoin']=P(disc(('03060a','101c22','5a7078')),(Fig('VaruunIcon',[1],1.5)([1],grow=1.),('1a1030','6e58a8','d8c8f8'),dict(rim=1.2,rad=5,h=.6,hot=1.35)))          # coins for the round dish on the loading screen
F['RyujinCoin']=P(disc(GARNET,rad=14,hot=1.1),(Fig('RyujinIndustriesColorIcon',[2],.98)([2],keep=(-10,-18,10,16)),IVORY,dict(rim=1.2,rad=4,hot=1.1)))
F['Activities']=P((Fig('ActivitiesIcon',[1],1.95)([1]),MOSS,dict(rim=1.9,rad=6,hot=1.1)))
if __name__=='__main__':
    w=sys.argv[1];n=int(sys.argv[2]) if len(sys.argv)>2 else 48;G=(('skills',SKILLS,4.2),('badges',BADGES,6.),('factions',F,4.),('plates',PLATES,6.))
    for g,Dd,z in G:
        k=list(Dd) if w in(g,'all') and not(w=='all' and g!='skills') else [q for q in w.split(',') if q in Dd]
        if not k:continue
        if 'PART' in __import__('os').environ:i,m=map(int,__import__('os').environ['PART'].split('/'));k=k[i::m]
        if n==0:                                                  # the outlines alone, without Blender: for a first look
            m=min(10,len(k));im=np.zeros((-(-len(k)//m)*228,m*228,3),np.uint8)
            for i,q in enumerate(k):
                try:c=Dd[q]();gy,gx=np.gradient(c.z);a=c.col*c.alpha[...,None]*np.clip(1-.5*(gx+gy),.3,1.9)[...,None]
                except Exception as e:print(q,repr(e));continue
                if c.alpha.max()==0 or not np.isfinite(a).all():print('empty',q)
                e=max(c.alpha[2].max(),c.alpha[-3].max(),c.alpha[:,2].max(),c.alpha[:,-3].max())
                if e>.01:print('touches the edge',q)
                y,x=i//m*228,i%m*228;im[y:y+228,x:x+228]=np.clip(cv2.resize(a.astype(np.float32),(228,228),interpolation=cv2.INTER_AREA),0,1)**(1/2.2)*255;t=im[y:y+228,x:x+228].copy();cv2.putText(t,q.split('_')[-1][:24],(3,223),0,.45,(255,255,200),1);im[y:y+228,x:x+228]=t
            cv2.imwrite('/work/tmp/skills.png',im[...,::-1]);continue
        sheets([(q,Dd[q]) for q in k],n,scale=z,out='/work/art/out/ic/%s/'%g);contact(k,'/work/tmp/skills%s.png'%__import__('os').environ.get('PART','').replace('/','_'),'/work/art/out/ic/%s/'%g,cols=min(8,len(k)),cell=230,z=.72)
