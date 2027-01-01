"""Sentence case for text that is all capitals, in any language the game has text for.
Each word takes the form that the language's own running text gives it in the middle of a sentence, so German nouns, names and acronyms keep their capitals and a
capital SS becomes ß again where it is one."""
import re,collections
TAG=re.compile(r'(<[^>]*>|\{[^}]*\}|%[a-zA-Z]|\$\w+)')
WORD=re.compile(r"[^\W_]+(?:['’][^\W_]+)*")
cased=lambda s:[c for c in s if c.lower()!=c.upper()]
def caps(s):
    "true if every letter outside of tags and placeholders is a capital"
    c=cased(TAG.sub(' ',s));return len(c)>=2 and all(x.isupper() for x in c)
ENDS='.!?…:\n\r"“”„«»¿¡•*=—–-('
edge=lambda n:re.compile((r'(?<!\w)' if n[0].isalnum() else '')+re.escape(n)+(r'(?!\w)' if n[-1].isalnum() else ''),re.I)
class Case:
    def __init__(s,running,nouns=False,names=(),keep=()):
        "nouns: the language writes all nouns with a capital. names: words and phrases with a fixed form, or WRONG=right; longer ones win. keep: words that stay capitals"
        s.nouns=nouns;s.names=[(edge(n.split('=')[0]),n.split('=')[-1]) for n in sorted(names,key=len)];s.keep=set(keep)
        s.n=collections.defaultdict(collections.Counter)
        if isinstance(running,dict):s.n=running;running=()               # counted before
        for t in running:
            t=TAG.sub(' ',t)
            if caps(t) or ' ' not in t:continue
            for m in WORD.finditer(t):
                b=t[:m.start()].rstrip(' ')
                if not b or b[-1] in ENDS:continue
                w=m.group();s.n[w.upper()][w]+=1
    def word(s,w):
        "-> form, sure"
        c=s.n.get(w)
        if c:
            (f,k),*_=c.most_common(1)
            if f==w and len(w)>4:                         # only ever shouted
                c=collections.Counter({x:y for x,y in c.items() if x!=w})
                if not c:return w.lower(),False
                (f,k),*_=c.most_common(1)
            a=sum(c.values());low=c.get(w.lower(),0)
            if not s.nouns and f!=w and low and low>=.05*a:return w.lower(),True           # a word that is a name only here and there: Motor, Colônias
            return f,k>=3 and k>=.75*a
        if "'" in w or '’' in w:                     # l'eau, dell'arma
            q=re.split("(['’])",w);r=[(x.lower(),True) if i==0 and len(x)==1 else s.word(x) if i%2==0 and x else (x,True) for i,x in enumerate(q)];return ''.join(x for x,_ in r),all(y for _,y in r)
        if any(c.isdigit() for c in w):return w,True
        if s.nouns:                                   # a compound takes the case of its last part: SEMESTERARBEIT, Arbeit
            for i in range(2,len(w)-3):
                f=s.n.get(w[i:])
                if f and sum(f.values())>2:
                    f=f.most_common(1)[0][0];h=w[:i].lower()
                    return (h[0].upper()+h[1:] if f[0].isupper() else h)+f.lower(),False
        return (w if len(w)<4 else w.lower()),False
    def text(s,t,label=False):
        "-> text, words that the running text doesn't settle. label: a full stop is an abbreviation's"
        out=[];doubt=[];start=True;last=''
        for i,part in enumerate(TAG.split(t)):
            if i%2:out.append(part);continue
            p=0
            for m in WORD.finditer(part):
                gap=part[p:m.start()];out.append(gap);w=m.group();next=part[m.end():m.end()+1];p=m.end()
                if re.search(r'[!?…]["”»)]?\s|[\r\n]',gap) or re.match(r'\.["”»)]?\s',gap) and not last and not label or gap.endswith('\\'):start=True      # "Cap. carga" isn't a new sentence, and \n must not appear in WATER\NECTAR
                if start and not out[:-1] and gap.lstrip().startswith(','):start=False            # goes on after a button
                if re.search(r'(?<![^\W\d_])(?:[^\W\d_]\.){2,}$',part[:p+1]) or len(w)==1 and next=='.' and re.match(r'\.[^\W\d_]\.',part[p:]):f,ok=w,True            # V.A.T.S.
                elif w in s.keep or re.fullmatch('[IVX]{2,}',w) or re.match(r'-\d',part[p:]):f,ok=w,True
                elif len(w)==1 and gap.endswith('(') and part[m.start()-2:m.start()-1].isalpha():f,ok=w.lower(),True             # DIA(S)
                else:
                    f,ok=s.word(w)
                    if not ok and next=='.':f=f.lower()
                last='' if ok and len(w)>1 else w
                if not ok:doubt.append(f)
                if start and f==f.lower():f=f[0].upper()+f[1:]
                out.append(f);start=False
            out.append(part[p:])
        r=''.join(out)
        for a,n in s.names:
            def put(m,n=n):
                b=TAG.sub('',r[:m.start()]);first=not re.search(r'\w',b) or re.search(r'[!?…]["”»)]?\s+$|[\r\n]$' if label else r'[.!?…]["”»)]?\s+$|[\r\n]$',b)
                return n[0].upper()+n[1:] if first else n
            r=a.sub(put,r)
        return r,doubt
