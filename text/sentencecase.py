"""The game's text and interface labels in sentence case, for every language with letter case:
  python3 sentencecase.py GAME OUT [language...]
GAME: folder with the game's Strings and Interface/translate_*.txt, taken out of its "... - Localization.ba2" and "Starfield - Interface.ba2" (names in lower case).
Only text that is all capitals changes. Japanese and Chinese have no letter case. The result contains the game's text: don't commit it."""
import os,re,sys,struct
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from truecase import Case,caps,cased,WORD
import strings
LANGS='en de es fr it pl ptbr'.split();FILES='starfield constellation oldmars blueprintships-starfield'.split();EXT='strings dlstrings ilstrings'.split()
KEEP='OK KB MB GB TB PC DLSS DLAA CAS FSR2 FSR3 XP HUD COOH'.split()
ABBR={'en':['ID'],'es':['ID','PA'],'ptbr':['ID','PA'],'fr':['ID'],'it':['ID'],'de':['ID']}        # not the words they look like
# labels that English keeps in capitals too: abbreviations
SHORT={'$ABBREVIATED_ELECTROMAGNETIC','$InvCompareLabel_Dmg','$InvCompareLabel_DR','$ItemInfo_AR','$ItemInfo_CND','$ItemInfo_DMG','$ACCURACY_LRG','$ROF_LRG','$Settings_UpscalingPreset_DLAA','$UniversalTime_Suffix','$GSTime_Suffix','$ASCENDING','$(KG)','$List View'}|{'$'+x for x in 'AP CAS DLSS DMG DPS DTI ELC EM ENG ET FSR2 FSR3 GB GRV GST HP HUD KB KG KM LY MB OK PC SHD THR UT VATS XP'.split()}
LOWER='outposts','ship'        # two English labels that the game has without any capital
def names(l):
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'names',l+'.txt')
    return [x.split('#')[0].strip().replace('\\r','\r').replace('\\n','\n').replace('~','\xa0') for x in open(p,encoding='utf-8') if x.split('#')[0].strip()] if os.path.isfile(p) else []
def labels(p):return open(p,'rb').read().decode('utf-16')
def table(t):return {l.split('\t',1)[0]:l.split('\t',1)[1] for l in t.split('\r\n') if '\t' in l}
def code(v,en):
    "ship part, skill and model codes, and test text that was never translated"
    w=WORD.findall(v)
    return (len(w)==1 and len(w[0])<4) or '_' in v and '*' in v or v==en and all(len(x)<4 or any(c.isdigit() for c in x) for x in w)
def one(C,v,en,key=None,l=''):
    if not caps(v):return (v.capitalize() if l=='en' and v in LOWER else v),[]
    if key in('$LY','$KM','$KG'):return v,[]
    if key in SHORT and len(cased(v))<=5 and (v==en or len(cased(v))<4 or not C.word(v.strip(' .()'))[1]):return v,[]
    named=v.strip().lower() in [n.lower() for _,n in C.names]
    if key is None and code(v,en) and not named:return v,[]
    t,d=C.text(v,key is not None)
    return (v,[]) if key is None and d and not named and ' ' not in v.strip() and (v==en and l!='en' and v[-1]!='!' or len(cased(v))<5) else (t,d)
def rewrite(src,out,f):
    "same table, same order, same offsets where the length allows; a text that grows or shrinks moves the ones behind it"
    d,ents,T=strings.load(src);il=not src.endswith('.strings');new=bytearray();at={};ids={}
    for i,o in ents:ids.setdefault(o,i)
    for o in sorted(T):
        b=T[o];z=b[len(b.rstrip(b'\0')):];s=b[:len(b)-len(z)].decode('utf-8','surrogateescape');t=f(ids[o],s).encode('utf-8','surrogateescape')+z if s else b
        at[o]=len(new);new+=(struct.pack('<I',len(t)) if il else b'')+t
    open(out,'wb').write(struct.pack('<II',len(ents),len(new))+b''.join(struct.pack('<II',i,at[o]) for i,o in ents)+bytes(new))
def running(S,l):return [v for e in('ilstrings','dlstrings') for v in strings.texts(S+f'starfield_{l}.{e}').values()]
def go(a):
    G,O,l=a;log=[];S=G+'/strings/';I=G+'/interface/'
    C=Case(running(S,l),l=='de',names(l),KEEP+ABBR.get(l,[]))
    os.makedirs(O+'/Strings',exist_ok=True);os.makedirs(O+'/Interface',exist_ok=True)
    for p in FILES:
        for e in EXT:
            en=strings.texts(S+f'{p}_en.{e}')
            def f(i,v):
                t,d=one(C,v,en.get(i),l=l)
                if caps(v):log.append((e,i,v,t,d))
                return t
            rewrite(S+f'{p}_{l}.{e}',O+f'/Strings/{p}_{l}.{e}',f)
    t=labels(I+f'translate_{l}.txt');en=table(labels(I+'translate_en.txt'));r=[]
    for x in t.split('\r\n'):
        if '\t' in x:
            k,v=x.split('\t',1);n,d=one(C,v,en.get(k),k,l)
            if caps(v):log.append(('ui',k,v,n,d))
            x=k+'\t'+n
        r.append(x)
    open(O+f'/Interface/translate_{l}.txt','wb').write('\r\n'.join(r).encode('utf-16-le') if t[0]=='\ufeff' else b'\xff\xfe'+'\r\n'.join(r).encode('utf-16-le'))
    return l,log
def run(G,O,ls=None):
    with ProcessPoolExecutor(4) as x:return dict(x.map(go,[(G,O,l) for l in ls or LANGS]))
if __name__=='__main__':
    for l,g in run(sys.argv[1],sys.argv[2],sys.argv[3:]).items():print(l,len(g),'texts in capitals,',sum(a[2]!=a[3] for a in g),'changed')
