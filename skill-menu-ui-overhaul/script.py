"""Skill Menu UI Overhaul calls Hearthlight's pieces after each part that it draws: python3 script.py in.swf out.swf (before pieces.py)
Fields of Expertise is built on that menu. Its own parts, the prestige pages, the log and the marks on the categories, are in fields().
Small additions to the menu's own methods, in P-code; nothing of its logic changes. A part that is not found stops the build."""
import sys,os,re;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1','/work/core/font']
import pcode as P,night as N
from benches import text
CLS='SkillsMenu';SK='HearthlightSkin'
SHORT=lambda l:re.sub(r'Q?Multiname(L?)\((?:"([^"]*)",)?\[[^\]]*\]\)',lambda m:'ML' if m[1] else 'M:'+m[2],re.sub(r'QName\((?:PackageNamespace|PrivateNamespace)\("([^"]*)"\),"([^"]*)"\)',lambda q:(q[1].replace('SkillsMenu','~')+':' if q[1] else '')+q[2],l.strip()))
class Method:
    def __init__(s,all_,name):
        s.name=name;s.t=text(all_,name).split('\n');s.all=all_
        s.t=[l for l in s.t if not re.match(r'\s*debug(file|line)?\b',l)]
        s.ns=next((m[1] for l in s.t for m in [re.search(r'Multiname\("[^"]*",(\[[^\]]*\])\)',l)] if m),None)
        s.priv=re.search(r'name "([^"]*)/private/',all_)
    def short(s):return [SHORT(l) for l in s.t]
    def find(s,seq,n=0,start=0):
        """index of the first line of the n-th place where these lines follow each other (* = any line)"""
        L=s.short();q=[x.strip() for x in seq.split('|')];hit=[i for i in range(start,len(L)-len(q)+1) if all(b=='*' or a==b for a,b in zip(L[i:],q))]
        if n<0:n+=len(hit)
        assert 0<=n<len(hit),(s.name,seq,len(hit));return hit[n]
    def full(s,l):
        l=l.strip();m=re.match(r'(\w+) (~:|M:)(\w+)(.*)$',l)
        if m:
            if m[2]=='~:':
                k='QName(PrivateNamespace("SkillsMenu"),"%s")'%m[3];assert k in s.all,k;return '%s %s%s'%(m[1],k,m[4])
            return '%s Multiname("%s",%s)%s'%(m[1],m[3],s.ns,m[4])
        m=re.match(r'(getproperty|callpropvoid|callproperty|getlex) (\w+)(.*)$',l)
        if m and m[2] not in ('MultinameL','Multiname','QName'):return '%s QName(PackageNamespace(""),"%s")%s'%(m[1],m[2],m[3])
        return l
    def put(s,i,code):
        s.t[i:i]=[s.full(l) for l in code.split('|') if l.strip()];return s
    def cut(s,i,n):
        assert not any(l.strip().endswith(':') for l in s.t[i:i+n]),(s.name,i,n);del s.t[i:i+n];return s
    def end(s):return s.find('returnvoid',-1)
    def done(s,stack):
        for i,l in enumerate(s.t):
            m=re.match(r'(\s*)maxstack (\d+)',l)
            if m:s.t[i]=m[1]+'maxstack %d'%(int(m[2])+stack);break
        return '\n'.join(s.t)
call=lambda name,args,n:'getlex %s|%s|callpropvoid %s, %d'%(SK,args,name,n)
def edits(all_,large=False):
    E={}
    def M(n):
        E[n]=Method(all_,n);return E[n]
    m=M('RdPanel');m.put(m.end(),call('panel','getlocal1|getlocal2|getlocal3|getlocal 4',4))
    m=M('RdDrawTree');i=m.find('getscopeobject 1|pushstring "Kopf"');m.put(i,call('head','getlocal0|getproperty ~:RdTree|getscopeobject 1|getslot 3|getlocal0|getproperty ~:RdCategory|getscopeobject 1|getslot 4',4))
    m=M('RdDrawBand');i=m.find('getlocal 7|getproperty graphics|callpropvoid endFill, 0')+3
    m.put(i,call('band','getlocal 7|getlocal 8|getlocal 6|getlocal3|getlocal0|callproperty ~:RdSearchActive, 0|getlocal1|getproperty M:color|convert_u',6))
    m=M('RdDrawRow');m.put(m.end(),call('row','getlocal2|getlocal1|getproperty M:cat|convert_i|getlocal3|getlocal1|getproperty M:hover|convert_b|getlocal0|getproperty ~:RdFocus|pushstring "list"|equals|getlocal 4|getlocal 13',7)+'|'+call('ticks','getlocal 5|getlocal 7|getlocal 6',3))
    m=M('RdLevelBox_Draw');m.put(m.end(),call('strip','getlocal0|getproperty ~:RdLevelBox|getlocal1|getlocal 6|getlocal 7|getlocal0|getproperty ~:RdXP',5))
    m=M('RdHeaderBox');m.put(m.find('getlocal 8|returnvalue'),call('points','getlocal1|getlocal 8',2))
    m=M('RdDrawSearch');i=m.find('callpropvoid ~:RdRing, 8')+1;m.put(i,call('search','getlocal0|getproperty ~:RdSearchBox|getlocal1|getlocal0|getproperty ~:RdSearchHover|getlocal0|getproperty ~:RdSearchOn',4))
    m=M('RdDrawExtButton');m.put(m.end(),call('arrow','getlocal0|getproperty ~:RdExtBtn|getlocal0|getproperty ~:RdExtBtnHover|getlocal0|getproperty ~:RdExt',3))
    # the page of one skill: its lines and marks lie on the piece
    m=M('CdBuild');pen='getlex %s|getlocal0|getproperty ~:CdSprite|callproperty pen, 1'%SK
    i=m.find('getlocal0|getproperty ~:CdSprite|getproperty graphics|coerce flash.display:Graphics|setlocal 4');m.cut(i,3).put(i,pen)
    i=m.find('getlocal 4|callpropvoid endFill, 0')+2;m.put(i,call('detail','getlocal0|getproperty ~:CdSprite|getlocal2|getlocal3|getlocal 12|getlocal1|getproperty M:uCategory|convert_i',5))
    i=m.find('getlocal2|pushbyte 2|subtract|getlocal 9|subtract');m.put(i+2,'pushbyte 14|add')                          # the ranks end inside the panel's tooled line
    m.cut(next(i for i,l in enumerate(m.t) if '"toUpperCase"' in l),1)     # "Novice", as everywhere in the theme
    # its flat header and the coloured bar beside the name give way to the painted ones
    for a in ('getlocal 4|getlex ~:RD_PAD|pushbyte 4|add|getlex ~:RD_PAD|pushbyte 4|add|pushbyte 4|pushbyte 44|callpropvoid drawRect, 4','getlocal 4|getlex ~:RD_PAD|getlex ~:RD_PAD|getlocal2|pushbyte 2|getlex ~:RD_PAD|multiply|subtract|getlex ~:RD_HEAD_H|pushbyte 2|getlex ~:RD_R_TILE|multiply|pushbyte 2|getlex ~:RD_R_TILE|multiply|callpropvoid drawRoundRect, 6'):
        m.cut(m.find(a),len(a.split('|')))
    a='findpropstrict ~:RdRing|getlocal 4|pushbyte -2|pushbyte -2|getlocal2|pushbyte 4|add|getlocal3|pushbyte 4|add|pushbyte 20|pushbyte 2|getlex ~:RD_RING_COLOR|callpropvoid ~:RdRing, 8';m.cut(m.find(a),len(a.split('|')))
    m=M('CdBuildStatus');i=m.find('getlocal0|getproperty ~:CdSprite|getproperty graphics|coerce flash.display:Graphics|setlocal 11');m.cut(i,3).put(i,pen)
    a='getlocal 11|getlocal2|getlocal 14|getlocal 4|pushbyte 4|callpropvoid drawRect, 4';m.cut(m.find(a),6)
    a='getlocal 11|getlocal2|getlocal 14|getlocal 4|getlocal 8|multiply|pushbyte 4|callpropvoid drawRect, 4';i=m.find(a);m.cut(i,8);m.put(i+2,call('status','getlocal0|getproperty ~:CdSprite|getlocal2|getlocal 14|getlocal 4|getlocal 8|getlocal 7',6))
    m=M('CdBuildRanks')
    for w in ('CdRankMark','CdLock'):i=m.find('findpropstrict ~:%s|getlocal 35|getproperty graphics'%w);m.cut(i+1,2).put(i+1,'getlex %s|getlocal 35|callproperty marks, 1'%SK)
    a='findpropstrict ~:RdRing|getlocal 33|pushbyte 3|pushbyte 3|getlocal 4|pushbyte 6|subtract|getlocal 25|pushbyte 6|subtract|pushbyte 6|pushbyte 3|pushint 16777215|callpropvoid ~:RdRing, 8';i=m.find(a);m.cut(i,len(a.split('|')))
    m.put(i,call('rank','getlocal 16|getlocal 10|getproperty ML|getlocal 4|getlocal 25',3).replace('getproperty ML',next(l.strip() for l in m.t if SHORT(l)=='getproperty ML')))
    m=M('CdBuildBuyButton');i=m.find('pushfalse|callpropvoid M:draw, 1')+2;m.put(i,call('buy','getscopeobject 1|getslot 6|getscopeobject 1|getslot 7|getscopeobject 1|getslot 8',3))
    i=m.find('pushbyte 17|pushint 16777215');m.t[i+1]='pushint %d'%0x2A1708
    m=M('RdShowHover');i=m.find('callpropvoid ~:RdRing, 8')+1;m.put(i,call('card','getlocal0|getproperty ~:RdHover|getlocal2|getlocal 5|getlocal1|getproperty M:data|getproperty M:uCategory|convert_i',4))
    m=M('RdNewPatch');i=m.find('getlocal3|returnvalue');m.put(i,call('badge','getlocal3',1))
    m=M('HnBuild');i=m.find('pushstring "SEARCH"');m.t[i]='pushstring "Search"'
    if large:                                                                                                              # the larger key hints stay above the frame's thin line
        for _ in range(m.short().count('pushbyte 14')):m.t[m.find('pushbyte 14')]='pushbyte 3'
    m=M('OskBuild');m.put(m.end(),call('card','getlocal0|getproperty ~:OskSprite|getlocal0|callproperty ~:OskWidth, 0|getlocal 8|pushbyte 26|add|pushbyte -1',4))
    m=M('OskDraw');m.put(m.end(),call('keys','getlocal0|getproperty ~:OskKeys|getlocal0|getproperty ~:OskSel',2))
    m=M('RdShowSel');m.put(m.end(),call('tiles','getlocal0|getproperty ~:RdTiles|getlocal0|getproperty ~:RdSel|getlocal0|getproperty ~:RdHoverTile|getlocal0|getproperty ~:RdTileSize|getlocal0|getproperty ~:RdFocus|pushstring "tree"|equals',5))
    if '"RdPrDraw"' in all_:fields(M)
    return E
def fields(M):
    """the parts that only Fields of Expertise has"""
    END='callpropvoid endFill, 0';me=lambda n:'getlocal0|getproperty ~:'+n
    m=M('RdRowFx');i=m.find('getlocal 1|getproperty M:clip|getproperty graphics');m.cut(i,3).put(i,'getlex %s|getlocal1|getproperty M:clip|callproperty fresh, 1'%SK)
    m.t[m.find('getlocal 4|pushbyte 13|subtract')+1]='pushbyte 11';m.t[m.find('getlocal 4|pushbyte 8|subtract')+1]='pushbyte 10'                                                       # as far from the edge as the coloured bar on the left
    L=m.short();i=next(i for i,l in enumerate(L) if l=='getlocal 9' and L[i+1]=='pushbyte 1' and L[i+2].startswith('iflt'))
    m.t[i+1]='pushbyte 99'                                                                                              # its own flat bar is never drawn
    m.put(i,call('metal','getlocal1|getproperty M:clip|getlocal 9|getlocal 16|getlocal 17|getlocal 18',5))
    m.put(m.find('callpropvoid ~:RdBadge, 1')+1,call('level',me('RdBadges')+'|getlocal3',2))
    m=M('RdDrawSummary');a=m.find('getlocal 10|findpropstrict ~:RdMix');z=m.find(END,3);ML=next(l.strip() for l in m.t if SHORT(l)=='getproperty ML')
    m.cut(a,z+1-a).put(a,call('gauge',me('RdSum')+'|pushbyte 90|pushbyte 17|getlocal 11|pushshort 130|subtract|getlocal0|getlocal0|getproperty ~:RdCategory|pushbyte 10|add|pushbyte 0|callproperty SkillsCatGetPoints, 2|getlex ~:RD_CAT_COLOR|getlocal0|getproperty ~:RdCategory|'+ML+'|convert_u',6))
    PAGE='|getlex ~:RD_DET_W|getlex ~:RD_TOP|getlex ~:RD_HEIGHT|add|getlex ~:RD_STRIP_Y|subtract|getlocal3'
    m=M('RdBonusDraw');m.t[m.find('pushshort 376')]='pushshort 368'                                                     # the values stay clear of the panel's tooled line
    m.put(m.find(END,1)+1,call('icon',me('RdBonusBtn')+'|'+me('RdBonusHover')+'|convert_b|'+me('RdBonusOn')+'|convert_b|pushfalse',4));m.put(m.find(END,4)+1,call('page',me('RdBonusPanel')+PAGE,4))
    m=M('RdLogDraw');m.put(m.find(END,1)+1,call('icon',me('RdLogBtn')+'|'+me('RdLogHover')+'|convert_b|'+me('RdLogOn')+'|convert_b|pushtrue',4)+'|'+call('beside',me('RdBonusBtn')+'|'+me('RdLogBtn'),2));m.put(m.find(END,4)+1,call('page',me('RdLogPanel')+PAGE,4))
    m=M('RdPrDraw');m.put(m.find(END,4)+1,call('page',me('RdPrCard')+PAGE,4))
    ML=next(l.strip() for l in m.t if SHORT(l)=='getproperty ML');opt=lambda n:me('RdPrOpts')+'|pushbyte %d|'%n+ML
    over=lambda x:me('RdPrHover')+'|'+x+'|equals'
    m.put(m.find('findpropstrict ~:RdRing',-1)+11,call('action',opt(13)+'|pushshort 230|pushbyte 2|'+over(opt(13)),4)+'|'+call('action',opt(12)+'|pushshort 230|'+me('RdPrSel')+'|pushbyte 0|lessthan|convert_i|'+over(opt(12)),4))
    m.put(m.find('getlocal0|getlocal0|getproperty ~:RdPrFields|getlocal 2|pushbyte 2|multiply|pushbyte 3|add'),call('option','getlocal 10|pushshort 472|getlocal0|getproperty ~:RdPrSel|getlocal2|equals|'+over('getlocal 10'),4))
    m.put(m.find('callpropvoid ~:RtSet, 2')+1,call('action',me('RdPrBtn')+'|pushshort 472|'+me('RdPrPending')+'|getlocal3|equals|convert_i|'+over(me('RdPrBtn')),4))
# the menu's own colours, in the theme's
CREAM=0xFFEFD2
COLOURS={16777215:CREAM,15592941:0xF3E3C4,15527148:0xE9DCC2,14540253:0xE0D2B6,13421772:0xD8CAAC,12107976:0xC4B492,11579568:0xB8A888,10066329:0xCDBD98,9079434:0xE6BC87,4491519:0xFFC562,15247162:0xE89A4A,8115081:0xA9CB86,6094714:0x9BE27E,
 4281449:0xA9804A,2371393:0x2A1D14,1450034:0x1E140E,2964045:0x34261B,3952745:0x5A3C22,1185832:0x1C130D,4015706:0x5E4226,
 10957101:8731949,2321037:3434357,7296394:6637925,4218432:5269064,11570018:11236405,9209518:8813915,3359565:0x4D5A5E,1851978:0x2D565A,2501714:0x474566,3750700:0x55523C}
WORDS={a.encode():b.encode() for a,b in (('SEARCH...','Search...'),('SEARCH: ','Search: '),('CLEAR SEARCH','Clear search'),('EXPAND','Expand'),('COLLAPSE','Collapse'),('SWITCH PANEL','Switch panel'),('  ·  RANK ','  ·  Rank '),
 *((w,w.capitalize()) for w in ('COMBAT','SCIENCE','TECH','PHYSICAL','SOCIAL','STARBORN','AETHER')))}
FIELD_WORDS={a.encode():b.encode() for a,b in ((w,w[:1]+w[1:].lower()) for w in ('PRESTIGE','PRESTIGE ','CONFIRM','CANCEL','PIPS on a category card count its prestiges:','BAR on the right edge: how much of all its bonuses is filled:'))}
FIELD_WORDS.update({a.encode():b.encode() for a,b in (('PRESTIGES  ·  NOVICE ','Prestiges  ·  Novice '),('  ·  ADVANCED ','  ·  Advanced '),('  ·  EXPERT ','  ·  Expert '),('  ·  MASTER ','  ·  Master '),('QUEUED  ·  CLOSE THE MENU TO APPLY','Queued  ·  Close the menu to apply'),
 ('XP LOG  ·  NEWEST FIRST  ·  LAST 20 GAINS','XP log  ·  Newest first  ·  Last 20 gains'),(' ROW(S)  ·  +',' row(s)  ·  +'),('% TO ONE BONUS  ·  ','% to one bonus  ·  '),(' SKILL POINTS LOST',' skill points lost'))})
def run(src,dst):
    b,A=P.bodies(src);t=P.export(src,CLS,'/work/ffdec/skillmenu');E=edits(t,'_lrg' in os.path.basename(src));items=[]
    for n,m in E.items():
        k=[c for c in b if c[1]==n and c[0] in (CLS,CLS+'$')];assert len(k)==1,(n,k);items.append((b[k[0]],m.done(8)))
    P.replace(src,dst,CLS,items);n=N.constants(dst,COLOURS);d=open(dst,'rb').read();from tint3 import unpack,pack
    hd,ts=unpack(d);r=[];w=0
    for c,x,h in ts:
        if c==82:
            for a,z in {**WORDS,**(FIELD_WORDS if 'RdPrDraw' in E else {})}.items():
                q=bytes([len(a)])+a;assert x.count(q)==1,a;w+=x.count(q);x=x.replace(q,bytes([len(z)])+z)
            h=None
        r.append(h+x if h is not None else N.tag(c,x))
    open(dst,'wb').write(pack(d,hd,r));return len(items),n,w
if __name__=='__main__':print('%d methods, %d colours, %d words'%run(*sys.argv[1:3]))
