"""The characters StarUI Injector writes behind item names (its rule files' [NameIcons]), as letters for Hearthlight's fonts.
The code points are IconSortingTags' (Nexus Mods 312), whose fonts these fonts replace; the drawings are not its own: they are StarUI Injector's
silhouettes (tools/icons/glyphs.py there, GPL-3.0) and a few made for this. glyphs() gives {code: (outline, advance, bounds)} for make.merge."""
import math
from shapely.geometry import Polygon,Point,LineString,box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity
R=16
# ---- StarUI Injector's silhouettes, in a grid of 64 x 64
def rbox(x0, y0, x1, y1, r):
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=R)

def circ(x, y, r):
    return Point(x, y).buffer(r, quad_segs=R)

def stroke(pts, w, cap="round"):
    return LineString(pts).buffer(w / 2, quad_segs=R, cap_style=cap, join_style="round")

def arc_pts(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def drop(cx, cy, r):
    """Liquid drop: circle of radius r centered at (cx, cy) with a point above."""
    tip = (cx, cy - r * 2.15)
    c = circ(cx, cy, r)
    a = math.asin(r / (r * 2.15))  # tangent angle
    t1 = (cx - r * math.cos(a), cy - r * math.sin(a))
    t2 = (cx + r * math.cos(a), cy - r * math.sin(a))
    return unary_union([c, Polygon([tip, t1, (cx, cy), t2])])

def sparkle(cx, cy, r, waist=0.28):
    """Four-pointed star."""
    pts = []
    for k in range(8):
        a = math.radians(-90 + k * 45)
        rr = r if k % 2 == 0 else r * waist
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return Polygon(pts).buffer(0.8, quad_segs=R).buffer(-0.8, quad_segs=R)

def bubble(x0, y0, x1, y1, r, tail):
    """Speech bubble: a rounded box with a tail (three points, the middle one the tip)."""
    return unary_union([rbox(x0, y0, x1, y1, r), Polygon(tail).buffer(1, quad_segs=R).buffer(-1, quad_segs=R)])

def smooth(geom, r=1.2):
    return geom.buffer(r, quad_segs=R).buffer(-r, quad_segs=R)

def crosshair():
    ring = circ(32, 32, 24).difference(circ(32, 32, 18))
    ticks = unary_union([box(29, 2, 35, 20), box(29, 44, 35, 62), box(2, 29, 20, 35), box(44, 29, 62, 35)])
    return unary_union([ring.difference(unary_union([box(29.5, 0, 34.5, 64), box(0, 29.5, 64, 34.5)]).buffer(1.5)), ticks, circ(32, 32, 4)])

def fist():
    knuckles = unary_union([rbox(x, 12, x + 11, 32, 5) for x in (12, 22, 32, 42)])
    palm = rbox(12, 24, 53, 50, 7)
    thumb = affinity.rotate(rbox(5, 29, 33, 40, 5.5), 8, origin=(19, 34))
    wrist = rbox(18, 48, 47, 62, 3)
    gaps = unary_union([box(x - 0.8, 10, x + 0.8, 27) for x in (22, 32, 42)])
    hand = unary_union([knuckles, palm]).difference(gaps).difference(thumb.buffer(2))
    return unary_union([hand, thumb, wrist.difference(palm.buffer(1.8))])

def eye():
    lid = affinity.scale(circ(32, 32, 1), 29, 17).intersection(
        unary_union([affinity.scale(circ(32, 50, 1), 40, 34), affinity.scale(circ(32, 14, 1), 40, 34)]))
    lens = unary_union([circ(32, 32, 30).intersection(circ(32, 72, 52)).intersection(circ(32, -8, 52))])
    white = lens.difference(lens.buffer(-4.5))
    iris = circ(32, 32, 10).difference(circ(32, 32, 4))
    return unary_union([white, iris])

def oxygen():
    o = circ(24, 30, 19).difference(circ(24, 30, 12.5))
    two = stroke([(42, 45), (44.5, 41), (49, 40), (53, 42), (53, 46), (43, 58), (55, 58)], 4.6)
    return unary_union([o, two])

def chevrons():
    def chevron(x):
        return smooth(Polygon([(x, 10), (x + 12, 10), (x + 28, 32), (x + 12, 54), (x, 54), (x + 16, 32)]), 1)
    return unary_union([chevron(2), chevron(20), chevron(38)]).intersection(box(0, 0, 64, 64))

def eye_slash():
    e = eye()
    bar = affinity.rotate(rbox(4, 29, 60, 35, 2), -40, origin=(32, 32))
    return unary_union([e.difference(bar.buffer(3.2)), bar])

def hourglass():
    caps = unary_union([rbox(12, 3, 52, 9, 2), rbox(12, 55, 52, 61, 2)])
    glass = smooth(Polygon([(16, 9), (48, 9), (48, 14), (35, 31), (35, 33), (48, 50), (48, 55), (16, 55), (16, 50), (29, 33), (29, 31), (16, 14)]), 1.5)
    inside = smooth(Polygon([(21, 13), (43, 13), (32, 28), (32, 36), (43, 51), (21, 51), (32, 36), (32, 28)]), 0.5)
    sand = unary_union([Polygon([(25, 18), (39, 18), (32, 27)]), Polygon([(32, 40), (42, 51), (22, 51)])])
    return unary_union([caps, glass.difference(inside), sand])

def speech():
    b = bubble(3, 6, 61, 46, 12, [(14, 43), (10, 59), (28, 43)])
    dots = unary_union([circ(x, 26, 4.2) for x in (19, 32, 45)])
    return b.difference(dots)

def lightbulb():
    bulb = unary_union([circ(32, 24, 19), smooth(Polygon([(19, 34), (45, 34), (40, 46), (24, 46)]), 1)])
    base = unary_union([rbox(23, 46, 41, 51, 2), rbox(24, 53, 40, 57, 2), rbox(27, 58.5, 37, 62, 1.5)])
    filament = stroke([(26, 26), (29, 32), (32, 26), (35, 32), (38, 26)], 2.6)
    return unary_union([bulb.difference(filament.buffer(0.8)).difference(stroke([(32, 32), (32, 44)], 2.6)), base])

def pill_slash():
    pill = affinity.rotate(rbox(4, 21, 60, 43, 11), -40, origin=(32, 32))
    split = affinity.rotate(box(31, 18, 33, 46), -40, origin=(32, 32))
    bar = affinity.rotate(rbox(1, 28.5, 63, 35.5, 1.5), 50, origin=(32, 32))
    return unary_union([pill.difference(split).difference(bar.buffer(3.5)), bar]).intersection(box(0, 0, 64, 64))

def heater_shield(top=6.0, dip=4.5, half=22.0, shoulder=33.0, tip=61.0):
    """A shield with a dipping top edge, straight sides and a rounded point (as IconSortingTags' shields)."""
    left, right = 32 - half, 32 + half
    edge = [(left + 2 * half * i / 24, top + dip * math.sin(math.pi * i / 24)) for i in range(25)]
    side = []
    for i in range(1, 25):  # right side: down, then a curve into the point
        t = i / 24
        x = (1 - t) ** 2 * right + 2 * (1 - t) * t * (right - 2) + t * t * 32
        y = (1 - t) ** 2 * shoulder + 2 * (1 - t) * t * (tip - 9) + t * t * tip
        side.append((x, y))
    pts = edge + [(right, shoulder)] + side + [(64 - x, y) for x, y in reversed(side[:-1])] + [(left, shoulder)]
    return smooth(Polygon(pts), 1.5)

def energy_shield():
    """Energy resistance: the shield's rim, then a filled shield with a lightning bolt cut out of it."""
    outer = heater_shield()
    rim = outer.difference(outer.buffer(-4, quad_segs=R))
    inside = outer.buffer(-7, quad_segs=R)
    bolt = smooth(Polygon([(37, 14), (23, 37), (31, 37), (26, 54), (42, 29), (34, 29), (40, 14)]), 0.8)
    return unary_union([rim, inside.difference(bolt.buffer(1.6, quad_segs=R))])

def bandage():
    """An adhesive bandage, corner to corner: the pad outlined, holes in the ends."""
    strip = rbox(2, 21, 62, 43, 11)
    pad = rbox(22, 21, 42, 43, 1)
    holes = unary_union([circ(x, y, 1.9) for x in (10, 15) for y in (27.5, 36.5)] + [circ(x, y, 1.9) for x in (49, 54) for y in (27.5, 36.5)])
    cut = unary_union([box(19.8, 16, 22.2, 48), box(41.8, 16, 44.2, 48)])
    shape = strip.difference(cut).difference(holes)
    return affinity.rotate(shape, -45, origin=(32, 32)).intersection(box(0, 0, 64, 64))
# ---- drawn here
def arrow(up=True):
    s=smooth(unary_union([Polygon([(32,4),(52,30),(12,30)]),box(24.5,26,39.5,58)]),1);return s if up else affinity.rotate(s,180,origin=(32,31))
def plus():return smooth(unary_union([box(26,8,38,56),box(8,26,56,38)]),1)
def backpack():
    bag=unary_union([rbox(11,14,53,61,11),rbox(3,34,16,57,5),rbox(48,34,61,57,5)]);loop=stroke(arc_pts(32,13,8,180,360),4.5)
    seam=unary_union([box(9.4,0,11.8,64),box(52.2,0,54.6,64)]).intersection(box(0,30,64,64));pocket=rbox(18,37,46,55,4);flap=box(18,27,46,30.5)
    return unary_union([bag.difference(seam).difference(pocket.difference(pocket.buffer(-3))).difference(flap),loop])
def quarter_shield():
    outer=heater_shield();rim=outer.difference(outer.buffer(-4,quad_segs=R));inside=outer.buffer(-7,quad_segs=R)
    return unary_union([rim,inside.intersection(unary_union([box(0,0,32,32),box(32,32,64,64)]))])
def heart():return smooth(unary_union([circ(19,21,14),circ(45,21,14),Polygon([(7,28),(57,28),(32,59)]),box(24,20,40,34)]),1.5)
def xp():
    x=unary_union([stroke([(5,12),(28,52)],7.5),stroke([(28,12),(5,52)],7.5)]);p=unary_union([stroke([(39,12),(39,52)],7.5),stroke([(39,12),(48,12)]+arc_pts(48,22,10,-90,90)+[(39,32)],7.5)])
    return unary_union([x,p])
def star():return smooth(Polygon([(32+r*math.cos(math.radians(a)),34+r*math.sin(math.radians(a))) for i in range(10) for r,a in[((31,13.5)[i%2],-90+36*i)]]),1)
def capsules():
    def one(x,y,a):
        c=rbox(x-9,y-19,x+9,y+19,9);w=rbox(x-5.4,y+2,x+5.4,y+15.4,5.4).union(box(x-5.4,y+2,x+5.4,y+8));return affinity.rotate(c.difference(w),a,origin=(x,y))
    return unary_union([one(19,24,-28),one(45,41,-28)])
def bone():
    s=[affinity.translate(affinity.rotate(unary_union([box(-5,-25,5,0),circ(-6,-24,7.2),circ(6,-24,7.2)]).difference(Polygon([(-9,2),(-5,-5),(-1,0),(3,-6),(9,2)])),a,origin=(0,0)),32+dx,32+dy) for a,dx,dy in((45,3.5,-3.5),(225,-3.5,3.5))]
    return smooth(unary_union(s),.6)
def drops():return unary_union([drop(18,24,9.5),drop(42,43,16)])
def spray():
    can=unary_union([rbox(32,24,58,62,5),rbox(38,12,52,22,2.5)]);nozzle=box(32,14.5,40,19.5)
    return unary_union([can,nozzle]+[circ(x,y,2.6) for x,y in((24,17),(15,11),(15,23),(6,6),(6,17),(6,28))])
def quest():
    d=smooth(Polygon([(32,1),(63,32),(32,63),(1,32)]),1.5);a=unary_union([Polygon([(31,16),(48,32),(31,48)]),box(14,27.5,33,36.5)]);return d.difference(a)
MARKS={0xF2C3:(arrow,.50),0xF2C4:(lambda:arrow(False),.50),0xF2C5:(plus,.50),0xF335:(backpack,1),0xF489:(backpack,.8),0xF787:(quarter_shield,1),0xF781:(energy_shield,1),0xF81E:(crosshair,1),0xF192:(fist,1),
 0xF867:(eye,1),0xF86A:(chevrons,.92),0xF141:(eye_slash,1),0xF347:(hourglass,1),0xF2AC:(speech,1),0xF827:(heart,.95),0xF865:(lightbulb,1),0xF2C0:(xp,1),0xF2AB:(oxygen,1.05),0xF802:(star,1),
 0xF2C2:(pill_slash,1),0xF109:(capsules,1),0xF266:(bandage,1),0xF821:(bone,1),0xF122:(drops,1),0xF267:(spray,1),0xF806:(quest,1.05)}
UNIT=292;MIDDLE=-7300;AIR=1300                          # a mark is as tall as IconSortingTags' own, a little above the capitals and below the line
def glyphs(glyph):
    """glyph: make.glyph, which writes an outline"""
    o={}
    for c,(f,z) in MARKS.items():
        g=f().simplify(.06);x0,y0,x1,y1=g.bounds;k=UNIT*z;small=z==.5;ox=AIR/2-x0*k;oy=(-CAP-900-y0*k) if small else MIDDLE-32*k;con=[]
        for p in getattr(g,'geoms',[g]):
            p=orient(p,sign=1.)
            for r in[p.exterior]+list(p.interiors):q=[(ox+x*k,-(oy+y*k)) for x,y in r.coords];con.append((q[0],[(a,) for a in q[1:]]))
        b,box_=glyph(con,1);o[c]=(b,int(round((x1-x0)*k+AIR)),box_)
    return o
CAP=13640
