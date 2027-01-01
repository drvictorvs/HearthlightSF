"""Hearthlight for Horizon UI's HUD and settings window: python3 hudmenu.py in.gfx out.gfx [plain]
Horizon's drawing functions get Hearthlight's pen (as3/HearthlightInk.as) in place of a sprite's Graphics, and its colours that are fixed in the script turn warm. Nothing of its logic changes.
'plain' is for the minimalistic look: flat cards with a thin brass rim, no pictures. A part that is not found stops the build."""
import sys,os,re;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,'/work/core','/work/core/hl','/work/core/s1','/work/core/font',H+'/../skill-menu-ui-overhaul']
from pmethods import *
import look
CLS='HUDMenu';ME='QName(PrivateNamespace("HUDMenu"),"%s")'
# functions that draw a card's ground, and how many of their uses of .graphics belong to it (by the line before)
CARDS='hzHsDraw hzSetPvDraw hzSetPvTgDraw hzSetPvAfDraw hzPpDraw hzVnDraw hzCmpDraw19 hzQDraw19 hzJ19Draw hzAfLayoutChips hzE19Draw hzT19Content hz26CharSync hz26XpSync hz26EnDraw hz26StDraw hz31PvCont hzDrawBody hzDrawCmpBody hzDrawTile hz42VehDraw hz42ScDraw hzArrDraw hz41VitDraw hz41SABuild hz41SASocialMock'.split()
PAGES='hz51Draw hzMsglogDraw hzMsglogDrawConfirm hzMsglogDrawSettings hzMsglogDrawHist hzMsglogDrawChars'.split()
BARS='hzMeterDraw hz26VitExtras hzT19PaintFoeBars hzJ19Sync hz26EqRow hz26Bar'.split()
SKIP=('hzJ19Bolt','hzT19Kov','hzSetWinMask','hzSetKeyOv','hzMlCaret','hzSetCursor','"ov"')
def pens(t,fn):
    L=t.split('\n');o=[];n=0
    for i,l in enumerate(L):
        if G.match(l) and not any(s in x for s in SKIP for x in L[max(0,i-2):i]):o+=['getlex '+INK,'swap','callproperty '+PUB%fn+', 1'];n+=1
        else:o.append(l)
    return head('\n'.join(o),maxstack=int(re.search(r'(?m)^maxstack (\d+)',t)[1])+2),n
def call(f,*args):return ['getlex '+INK]+[y for a in args for y in ([a] if isinstance(a,str) else a)]+['callpropvoid '+PUB%f+', %d'%len(args)]
me=lambda f,*a:['getlocal0',*a,'callproperty '+ME%f+', %d'%len(a)]
var=lambda v:['getlocal0','getproperty '+PUB%v]
OWN=[*var('hzCardColor'),'pushbyte 0','equals',*me('hzDarkText'),'not','bitand','convert_b']
def panel(g,w,h,r,tint,edge,base):return call('panel',g,w,h,r,me('hzPanelFill'),me('hzPanelA','pushdouble 0.92'),tint,edge,base,me('hzLight'),OWN)
def build(src,dst,plain=False):
    M=methods(src,CLS);E={};log={}
    for f in CARDS:E[f],log[f]=pens(M[f],'card');assert log[f],f
    for f in PAGES:E[f],log[f]=pens(M[f],'sheet');assert log[f],f
    print(log)
    # the ground of nearly every card
    t=M['hzPanel'];assert len(re.findall(r'(?m)^param ',t))==7,'another version of Horizon UI'
    sh=me('hzCardShA','pushdouble 0.055')
    E['hzPanel']=body(t,'\n'.join(['getlocal0','pushscope']+panel('getlocal1','getlocal2','getlocal3','getlocal 4','getlocal 5','getlocal 6',['getlocal 7','iffalse none',*sh,'convert_d','jump done','none:','pushbyte 0','convert_d','done:'])+['returnvoid']),16)
    none='pushbyte -1'
    for f,w,h,r in(('hzDrawBody','getlocal2','getlocal3','pushbyte 9'),('hzDrawCmpBody',['getlocal0','getproperty '+ME%'HZ_CMP_W'],'pushbyte 36','pushbyte 8')):
        g=['getlex '+INK,'getlocal1','callproperty '+PUB%'card'+', 1']
        if f=='hzDrawCmpBody':
            m=re.search(r'(?m)^(getlex .*"HZ_CMP_W"\))$',M[f]);w=m[1]
        c=['getlocal0','pushscope',*g,'dup','coerce_a','setlocal 4','callpropvoid '+PUB%'clear'+', 0']+panel('getlocal 4',w,h,r,none,none,sh)+['returnvoid'];E[f]=head(body(M[f],'\n'.join(c),16),localcount=6)
    # a ring round a box that has a painted rim
    for f,a in(('hz34Ring',9),('hz33Edge',9),('hz51Stroke',8)):
        t=M[f];k=len(re.findall(r'(?m)^param ',t));X=['getlocal2','getlocal3','getlocal 4','getlocal 5']
        al={'hz34Ring':8,'hz33Edge':8,'hz51Stroke':7}[f]
        E[f]=first(t,'\n'.join(['getlex '+INK,*X,'callproperty '+PUB%'ringed'+', 4','iffalse hlgo','pushbyte 0','convert_d','setlocal %d'%al,'hlgo:']),8)
    # the window's colours are handed on where they are made
    t=M['hzSetTheme'];assert t.count('\nreturnvalue\n')==2;E['hzSetTheme']=head(t.replace('\nreturnvalue\n','\n'+'\n'.join(['getlex '+INK,'swap',*var('hzCardColor'),'callproperty '+PUB%'theme'+', 2'])+'\nreturnvalue\n'),maxstack=60)
    # bars
    for f in BARS:E[f],log[f]=pens(M[f],'meter' if f=='hzMeterDraw' else 'card');assert log[f],f
    E['hzMeterDraw']=first(E['hzMeterDraw'],'\n'.join(['getlex '+INK,'getlocal 4','callproperty '+PUB%'liquid'+', 1','convert_u','setlocal 4']),14)
    # the heart of the compact strip has the card's accent, as on the full card
    t=M['hzBuildCompact'];a=re.search(r'"heart"\ngetlex (.*"HZ_GREEN"\))\n',t);E['hzBuildCompact']=t[:a.start(1)]+a[1].replace('HZ_GREEN','HZ_ACCENT')+t[a.end(1):]
    # health and oxygen beside the scanner
    E['hz41VitCol']=re.sub(r'getlex .*"(HZ_GREEN|HZ_O2_BLUE)"\)','pushint %d\nconvert_u'%0xF7E2B6,M['hz41VitCol'])
    # oxygen on the digital watch, in the colour of the tube
    t=M['hz43Gauge'];O='getlex QName(PrivateNamespace("HUDMenu"),"HZ43_O2")';assert t.count(O)==2;E['hz43Gauge']=t.replace(O,'pushint %d\nconvert_u'%0xF7E2B6)
    # the boost pack: pale blue, as on Hearthlight's own HUD, also while it fills up again (the words and the bolt beside it tell). The red warning stays. Without glass the liquid has to be blue itself
    own='getlex QName(PrivateNamespace("HUDMenu"),"%s")';blue='pushint %d\nconvert_u'%(0x8CC8F0 if plain else 0xDDF1FF)
    for f,n in(('hzOnJetpack',2),('hz41VitCol',1),('hzJ19Sync',1)):
        t=E.get(f,M[f]);assert t.count(own%'HZ_ACCENT')==n,f;t=t.replace(own%'HZ_ACCENT',blue);E[f]=t.replace(own%'HZ_AMB',blue,1) if f=='hzJ19Sync' else t
    import cards;E.update(cards.hudscanner(M))
    import signs
    if not plain:signs.hud(M,E)
    setmany(src,dst+'.1',{CLS:E})
    print('colours',look.warm(dst+'.1'));print('lettering',look.lettering(dst+'.1'))
    print('pieces',look.add(dst+'.1',dst,plain,signs=None if plain else (signs.HUD,signs.SCALES)));os.remove(dst+'.1')
if __name__=='__main__':build(sys.argv[1],sys.argv[2],'plain' in sys.argv);print(os.path.getsize(sys.argv[2])>>10,'KB')
