"""Hearthlight for Horizon UI's other menus: python3 cards.py in out [plain]   (subtitles and notices, dialogue, quick menu, hand scanner, scope; which one is told by the name of the file)
The same pen as in hudmenu.py. A part that is not found stops the build."""
import sys,os,re;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,'/work/core','/work/core/hl','/work/core/s1','/work/core/font',H+'/../skill-menu-ui-overhaul']
from pmethods import *
import look
ALL=('',)
def route(t,fn='card',only=ALL,skip=()):
    """every use of .graphics whose receiver is one of 'only' gets the pen"""
    L=t.split('\n');o=[];n=0
    for i,l in enumerate(L):
        x='\n'.join(L[max(0,i-1):i])
        if G.match(l) and any(s in x for s in only) and not any(s in x for s in skip):o+=['getlex '+INK,'swap','callproperty '+PUB%fn+', 1'];n+=1
        else:o.append(l)
    assert n;return head('\n'.join(o),maxstack=int(re.search(r'(?m)^maxstack (\d+)',t)[1])+2)
def loose(t):
    """variables and parameters of the type Graphics take the pen as well"""
    return t.replace('param QName(PackageNamespace("flash.display"),"Graphics")','param null').replace('coerce QName(PackageNamespace("flash.display"),"Graphics")','coerce_a').replace('type QName(PackageNamespace("flash.display"),"Graphics")','type null')
def block(*a):return ['getlex '+INK]+[y for x in a for y in ([x] if isinstance(x,str) else x)]+['callpropvoid '+PUB%'block'+', 10']
def whole(t,code,ms=14):return body(t,'\n'.join(['getlocal0','pushscope',*code]),ms)
NO=['pushbyte -1'];Z=['pushbyte 0']
def me(cls):return lambda f,*a:['getlocal0',*a,'callproperty QName(PrivateNamespace("%s"),"%s"), %d'%(cls,f,len(a))]
GROUND='pushint %d'%0x161A1B
def messages(M):
    E={f:route(M[f]) for f in 'hzcShowLine hzcDrawSpeaker hzcTutDraw hzcToastDraw hzcV3Card hzcRxDraw'.split()}
    # (g,w,h,r,bg,acc,inset,sw)
    E['hzcCard']=whole(M['hzcCard'],['getlocal1','callpropvoid '+PUB%'clear'+', 0',*block('getlocal1',Z,Z,'getlocal2','getlocal3','getlocal 4',GROUND,'getlocal 5','getlocal 6',NO),'returnvoid']);return E
def dialogue(M):
    E={f:route(M[f]) for f in('hzdDrawSpeaker','hzdPmDraw','hzdChip','hzdBarDraw')}
    E['hzdDrawSpeaker']=route(M['hzdDrawSpeaker'],skip=('getlocal1',));E['hzdBarDraw']=route(M['hzdBarDraw'],skip=('getlocal1',))
    t=M['hzdDrawAt'];i=[l for l in t.split('\n')];k=[i[n-1] for n,l in enumerate(i) if G.match(l)]
    row=[x for x in dict.fromkeys(k) if x!='getlocal2'];print('hosts',k);E['hzdDrawAt']=route(t,'row',only=(row[-1],))
    # (p,w,h,r,bg,acc,inset,sw,fill) returns the card
    t=M['hzdCardBg'];a=t.index('getlocal1\ngetlocal 10\npushbyte 0\ncallpropvoid QName(PackageNamespace(""),"addChildAt"), 2\n');a=t.index('"addChildAt"), 2\n',a)+len('"addChildAt"), 2\n')
    new='\n'.join(block(['getlex '+INK,'getlocal 10','callproperty '+PUB%'card'+', 1'],Z,Z,'getlocal2','getlocal3','getlocal 4','getlocal 9','getlocal 5','getlocal 6',NO)+['getlocal 10','returnvalue'])+'\n'
    E['hzdCardBg']=head(t[:a]+new+t[t.index('end ; code'):],maxstack=14)
    # the gaps between the persuasion meter's steps are brass bands
    t=M['hzdPmMeterMarks'];t,n=re.subn(r'(?m)^callpropvoid [^\n]*"drawRect"[^\n]*, 4$','callpropvoid '+PUB%'notch'+', 4',t);assert n==1;E['hzdPmMeterMarks']=t
    # the parts that are put at the bottom later go over the card, and the fillings into its tube
    E['hzdPmPlace']=first(M['hzdPmPlace'],'\n'.join(['getlex '+INK,'getlocal0','getproperty QName(PrivateNamespace("DialogueMenu"),"hzdPm")','callpropvoid '+PUB%'sink'+', 1']),4);return E
def quick(M):
    c=me('FavoritesMenu');E={f:loose(route(M[f])) for f in 'hzqCard hzqHeader hzqInfo hzqExtDraw hzqExtFrameDraw'.split()};E['hzqExtSlotArt']=loose(M['hzqExtSlotArt'])
    t=E['hzqExtDraw'];a=t.index('pushbyte 0\ncallproperty QName(PackageNamespace(""),"getChildAt"), 1');t=t[:a]+'pushbyte 2'+t[a+10:]
    b=t.rindex('"numChildren")\npushbyte 0\n',0,a);E['hzqExtDraw']=t[:b]+t[b:].replace('pushbyte 0','pushbyte 2',1)
    # (g,x,y,w,h,r,mul)
    E['hzqPanel']=whole(M['hzqPanel'],[*block('getlocal1','getlocal2','getlocal3','getlocal 4','getlocal 5','getlocal 6',c('hzqPanelFill'),c('hzqPanelA')+['getlocal 7','multiply'],NO,NO),'returnvoid'])
    # the thin line round the slots, where a painted rim is
    E['hzqFilledBorder']=first(M['hzqFilledBorder'],'\n'.join(['getlocal 6','pushbyte 2','iflt hlthin','jump hlgo','hlthin:','getlex '+INK,'getlocal1','callproperty '+PUB%'rimmed'+', 1','iffalse hlgo','returnvoid','hlgo:']),3);return E
def scanner(M):
    E={f:route(M[f]) for f in('hzsHostClearSpr','hzsHostPaintTag','hzsHostPaintSocial')}
    # (p,w,h,r,col,a,stripe): white stands for no colour of its own
    E['hzsHostBox']=whole(M['hzsHostBox'],[*block(['getlex '+INK,'getlocal1','callproperty '+PUB%'card'+', 1'],Z,Z,'getlocal2','getlocal3','getlocal 4',GROUND,'pushdouble 0.9','getlocal 7',['getlocal 5','pushint 16777215','ifne hlcol','pushbyte -1','jump hlok','hlcol:','getlocal 5','hlok:','convert_i']),'returnvoid']);return E
def hudscanner(M):
    """the scanner's cards, which Horizon draws in the HUD's file"""
    c=me('HUDMenu');E={}
    for f in [f for f in M if re.match(r'hzsD[A-Z]|hzs(Section|Keycap|Clr|TPBegin|MeasSpr|ResRows|41Pulse)$|hzsDraw(CompassIfMoved|Ret|Marks)$',f)]:
        if re.search(r'(?m)'+G.pattern,M[f]):E[f]=route(M[f],skip=('getlocal2',) if f=='hzsDrawRet' else ())
    print(sorted(E))
    # (g,w,h,r,stripe,ring,ringA)
    E['hzsCard']=whole(M['hzsCard'],[*block('getlocal1',Z,Z,'getlocal2','getlocal3','getlocal 4',GROUND,c('hzsOpacity'),'getlocal 5',['getlocal 7','pushdouble 0.3','iflt hlno','getlocal 6','jump hlok','hlno:','pushbyte -1','hlok:','convert_i']),'returnvoid'])
    # the filled steps of a bar come without a track
    E['hzsSeg']=first(M['hzsSeg'],'\n'.join(['getlex '+INK,'getlocal1','getlocal3','getlocal 5','callpropvoid '+PUB%'steps'+', 3']),8)
    # the texts are counted from the first child: the pen has two
    t=E['hzsTPBegin'];a=t.rindex('pushbyte 0');E['hzsTPBegin']=t[:a]+'pushbyte 2'+t[a+10:];return E
def scope(M):
    return {'hzpDraw':route(M['hzpDraw']),'hzpBarDraw':route(M['hzpBarDraw'])}
def pictured(src,to):
    """the quick menu with the rendered icons of Hearthlight's own favorites menu (menus/iconsin.py). Horizon paints the flat ones itself, by slot and by what is chosen"""
    import shutil,glob;sys.path.insert(0,H+'/../menus');import iconsin as I
    a,b="""         if (icon != symbolInstance || !rendered)""","""      private function paint():void""";p=I.HERE+'HearthlightIcon.as';t=open(p).read();assert t.count(a)==1 and t.count(b)==1
    d='/work/tmp/horizon/favorites/';shutil.rmtree(d,ignore_errors=True);shutil.copytree(I.HERE,d);open(d+'HearthlightIcon.as','w').write(t.replace(a,'         if (false)').replace(b,'      public function get modelled():Boolean\n      {\n         return rendered && symbolInstance != null;\n      }\n\n'+b))
    I.HERE=d;shutil.copyfile(src,to);L=sorted(os.path.basename(x)[:-4] for g in('weapons','injector','food') for x in glob.glob(I.IC+g+'/*.npz'))+['P_'+I.POWER.get(n,n) for n in sorted(os.path.basename(x)[:-4] for x in glob.glob(I.IC+'powers/*.npz'))]
    I.favorites(to,L)
    a,b='/work/tmp/horizon/untinted/','/work/tmp/horizon/tinted/';[shutil.rmtree(x,ignore_errors=True) or os.makedirs(x) for x in(a,b)];n=os.path.basename(src);shutil.copyfile(to,a+n)
    import subprocess;subprocess.run([sys.executable,'/work/core/safe.py',a,b],check=True,cwd='/work/core',stdout=subprocess.DEVNULL);assert os.path.exists(b+n);shutil.copyfile(b+n,to)        # a tint on every picture: the game can't draw them without
    return to
KIND={'hudmessagesmenu':('HUDMessagesMenu',messages),'dialoguemenu':('DialogueMenu',dialogue),'favoritesmenu':('FavoritesMenu',quick),'monoclemenu':('MonocleMenu',scanner),'scopemenu':('ScopeMenu',scope)}
def build(src,dst,plain=False,kind=None):
    kind=kind or os.path.basename(src).split('.')[0].replace('_lrg','');cls,f=KIND[kind]
    import signs as sg
    own,table={'hudmessagesmenu':(sg.messages,(sg.MESSAGES,)),'dialoguemenu':(sg.dialogue,(sg.DIALOGUE,sg.DSCALES)),'monoclemenu':(sg.scanner,(sg.MARKS,sg.SCALES)),'favoritesmenu':(sg.quick,None)}.get(kind,(None,None)) if not plain else (None,None)
    M=methods(src,cls);E=f(M)
    if own:E=own(M,E)
    if kind=='favoritesmenu':src=pictured(src,dst+'.0')
    setmany(src,dst+'.1',{cls:E})
    if kind=='favoritesmenu':os.remove(src)
    if kind in('hudmessagesmenu','dialoguemenu','scopemenu'):print('shapes',look.sprites(dst+'.1'))
    print('colours',look.warm(dst+'.1'),'pieces',look.add(dst+'.1',dst,plain,least=.25 if kind=='scopemenu' else .6,signs=table));os.remove(dst+'.1')
if __name__=='__main__':build(sys.argv[1],sys.argv[2],'plain' in sys.argv);print(os.path.getsize(sys.argv[2])>>10,'KB')
