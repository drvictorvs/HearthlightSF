"""Libre Franklin in the four slots of the game's English font file."""
import sys; sys.path[:0]=['/work/core/font']
from f3 import *
from tools22 import WriteBits,signed
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
import numpy as np
U='/work/input/'
CAP=13640
def fonts(p):return {F['name'].rstrip(b'\0').decode():F for t,b,_ in unpack(open(p,'rb').read())[1] if t==75 for F in [parse(b)]}
def inst(w):
    from fontTools.ttLib.removeOverlaps import removeOverlaps
    T=instantiateVariableFont(TTFont('LibreFranklin_wght.ttf'),{'wght':w});removeOverlaps(T);return T
def contours(T,gn):
    gs=T.getGlyphSet();p=DecomposingRecordingPen(gs);gs[gn].draw(p);out=[];cur=None;st=None
    for op,a in p.value:
        if op=='moveTo':cur=st=a[0];out.append((cur,[]))
        elif op=='lineTo':out[-1][1].append((a[0],));cur=a[0]
        elif op=='qCurveTo':
            if a[-1] is None:                       # a contour without on-curve points
                pts=list(a[:-1]);s=((pts[-1][0]+pts[0][0])/2,(pts[-1][1]+pts[0][1])/2);out.append((s,[]));a=tuple(pts)+(s,);cur=st=s
            for c,e in decomposeQuadraticSegment(a):out[-1][1].append((c,e));cur=e
        elif op in('closePath','endPath'):
            if out and cur!=st:out[-1][1].append((st,));cur=st
    return out
def glyph(con,k,dx=0):
    """SWF shape: one fill, y down"""
    q=lambda p:(int(round(p[0]*k+dx)),int(round(-p[1]*k)));s=[];put=lambda n,v:s.append(format(v&((1<<n)-1),f'0{n}b'));put(4,1);put(4,0);first=True;xs=[];ys=[]
    for st,segs in con:
        x,y=q(st);n=max(signed(x),signed(y));put(6,3 if first else 1);put(5,n);put(n,x);put(n,y);xs.append(x);ys.append(y)
        if first:put(1,1);first=False
        for g in segs:
            if len(g)==1:
                a,b=q(g[0]);dx_,dy=a-x,b-y
                if not(dx_ or dy):continue
                n=max(2,signed(dx_),signed(dy));put(2,3);put(4,n-2)
                if dx_ and dy:put(1,1);put(n,dx_);put(n,dy)
                else:put(1,0);put(1,int(dy!=0));put(n,dx_ or dy)
                x,y=a,b;xs.append(x);ys.append(y)
            else:
                (cx,cy),(a,b)=q(g[0]),q(g[1]);v=(cx-x,cy-y,a-cx,b-cy);n=max(2,*map(signed,v));put(2,2);put(4,n-2)
                for t in v:put(n,t)
                xs+=[cx,a];ys+=[cy,b];x,y=a,b
    put(6,0);z=''.join(s);z+='0'*(-len(z)%8)
    # the control points can overshoot a little; near enough for a bounds box
    return int(z,2).to_bytes(len(z)//8,'big'),((min(xs),max(xs),min(ys),max(ys)) if xs else (0,0,0,0))
def kerning(T,want):
    """pairs from the font's own table"""
    rev={}
    for c,g in T.getBestCmap().items():
        if c in want:rev.setdefault(g,[]).append(c)
    R={}
    G=T['GPOS'].table;ix=[i for f in G.FeatureList.FeatureRecord if f.FeatureTag=='kern' for i in f.Feature.LookupListIndex]
    for i in sorted(set(ix)):
        for s in G.LookupList.Lookup[i].SubTable:
            if s.LookupType==9:s=s.ExtSubTable
            if s.LookupType!=2:continue
            cov=s.Coverage.glyphs
            if s.Format==1:
                for g,ps in zip(cov,s.PairSet):
                    for r in ps.PairValueRecord:
                        if g in rev and r.SecondGlyph in rev and r.Value1:
                            for a in rev[g]:
                                for b in rev[r.SecondGlyph]:R.setdefault((a,b),r.Value1.XAdvance or 0)
            else:
                C1,C2=s.ClassDef1.classDefs,s.ClassDef2.classDefs
                for g in cov:
                    if g not in rev:continue
                    row=s.Class1Record[C1.get(g,0)].Class2Record
                    for h in rev:
                        v=row[C2.get(h,0)].Value1;v=(v.XAdvance or 0) if v else 0
                        if v:
                            for a in rev[g]:
                                for b in rev[h]:R.setdefault((a,b),v)
    return R
def build(F,T,track=0,extra={}):
    cm=T.getBestCmap();ch=T['OS/2'].sCapHeight;k=CAP/ch;G=[];A=[];B=[];miss=[]
    for i,c in enumerate(F['codes']):
        gn=cm.get(c) or cm.get(extra.get(c,-1))
        if gn is None:
            miss.append(c);G.append(F['glyphs'][i]);A.append(F['adv'][i]);B.append(F['bounds'][i]);continue
        g,b=glyph(contours(T,gn),k,track/2);G.append(g);B.append(b);A.append(int(round(T['hmtx'][gn][0]*k+track)))
    want={c for c in F['codes'] if 32<c<127};K={p:v for p,v in kerning(T,want).items() if abs(v)*k>=160};K=sorted(sorted(K,key=lambda p:-abs(K[p]))[:420]);kr=w16(len(K))+b''.join(w16(a)+w16(b)+struct.pack('<h',int(round(K0*k))) for (a,b) in K for K0 in [kerning.cache[(a,b)]]) if False else None
    V=kerning(T,want);kr=w16(len(K))+b''.join(w16(a)+w16(b)+struct.pack('<h',int(round(V[a,b]*k))) for a,b in K)
    n=len(G);wide=True;tab=[];o=4*(n+1)
    for g in G:tab.append(o);o+=len(g)
    tab.append(o);rb=b''
    for b in B:
        w=WriteBits();w.group(*b);rb+=w.done()
    fl=F['flags']|8|0x80|4
    body=w16(F['id'])+bytes([fl,F['lang'],len(F['name'])])+F['name']+w16(n)+b''.join(w32(x) for x in tab)+b''.join(G)+b''.join(w16(c) for c in F['codes'])+struct.pack('<HHh',F['asc'],F['desc'],F['lead'])+b''.join(struct.pack('<h',a) for a in A)+rb+kr
    P=parse(body);assert P['codes']==F['codes'] and P['glyphs']==G and P['adv']==A and P['kern']==kr
    return body,miss,A
def merge(b,more):
    """a font with more characters: {code: (outline, advance, bounds)}; the ones it has stay as they are"""
    F=parse(b);L={c:(g,a,r) for c,g,a,r in zip(F['codes'],F['glyphs'],F['adv'],F['bounds'])};assert len(L)==len(F['codes']);L={**more,**L};C=sorted(L);G=[L[c][0] for c in C];A=[L[c][1] for c in C]
    tab=[];o=4*(len(C)+1)
    for g in G+[b'']:tab.append(o);o+=len(g)
    rb=b''
    for c in C:w=WriteBits();w.group(*L[c][2]);rb+=w.done()
    body=w16(F['id'])+bytes([F['flags']|8|0x80|4,F['lang'],len(F['name'])])+F['name']+w16(len(C))+b''.join(map(w32,tab))+b''.join(G)+b''.join(map(w16,C))+struct.pack('<HHh',F['asc'],F['desc'],F['lead'])+b''.join(struct.pack('<h',a) for a in A)+rb+F['kern']
    P=parse(body);assert P['codes']==C and P['glyphs']==G and P['adv']==A and P['kern']==F['kern'] and [tuple(r) for r in P['bounds']]==[tuple(L[c][2]) for c in C];return body
SLOT={'NB Architekt Light':400,'NB Architekt':700,'NB Grotesk R Semibold':560,'NB Grotesk R Bold':700}
if __name__=='__main__':
    his=fonts(U+'Hearthlight - Starfield Interface/Interface/fonts_en.gfx');ch='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
    from collections import Counter
    fr=dict(zip('etaoinshrdlcumwfgypbvk',[127,91,82,75,70,67,63,61,60,43,40,28,28,24,24,22,20,20,19,15,10,8]))
    def stem(F,c='l'):
        b=F['bounds'][F['codes'].index(ord(c))];return (b[1]-b[0])/CAP
    for n,F in his.items():
        if n not in SLOT:continue
        w=sum(fr[c]*F['adv'][F['codes'].index(ord(c))] for c in fr)/sum(fr.values())
        print(n,'stem %.3f'%stem(F),'mean adv %.0f'%w,'x-height',F['bounds'][F['codes'].index(ord('x'))][2],end=' | ')
        for W in (300,400,500,600,700,800):
            T=inst(W);k=CAP/T['OS/2'].sCapHeight;cm=T.getBestCmap();gl=T['glyf']['l'];a=sum(fr[c]*T['hmtx'][cm[ord(c)]][0] for c in fr)/sum(fr.values())*k
            print(W,'%.3f/%.0f'%((gl.xMax-gl.xMin)*k/CAP,a),end='  ')
        print()
