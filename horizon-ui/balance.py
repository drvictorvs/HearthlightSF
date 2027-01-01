"""balance.py FILES...: follows the stack through every method of the scripts in these menus, the way the game's player does before it runs one. A method is broken if two ways to one place bring a different number of values, if it takes more than there is, or if it needs more room than it asks for.
The player throws such a method away when it's called for the first time; the test bench doesn't always notice."""
import sys,os,re;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H,'/work/core','/work/core/hl','/work/core/s1','/work/core/font',H+'/../skill-menu-ui-overhaul']
from pmethods import *
# what an instruction takes from the stack and puts on it
FIX={}
for n,q in {(0,1):'getlocal0 getlocal1 getlocal2 getlocal3 getlocal getlex pushbyte pushshort pushint pushuint pushdouble pushstring pushtrue pushfalse pushnull pushundefined pushnan pushnamespace getscopeobject getglobalscope newactivation newcatch newfunction getglobalslot findproperty findpropstrict finddef hasnext2 getouterscope',
 (0,0):'debug debugline debugfile label nop kill inclocal inclocal_i declocal declocal_i popscope returnvoid jump dxns bkpt bkptline',
 (1,0):'pop setlocal0 setlocal1 setlocal2 setlocal3 setlocal pushscope pushwith iftrue iffalse lookupswitch returnvalue throw setglobalslot dxnslate',
 (1,1):'convert_s convert_i convert_u convert_d convert_b convert_o coerce coerce_s coerce_a coerce_i coerce_u coerce_d coerce_b coerce_o astype istype not negate negate_i increment increment_i decrement decrement_i bitnot typeof getslot checkfilter esc_xelem esc_xattr newclass sxi1 sxi8 sxi16 li8 li16 li32 lf32 lf64',
 (2,1):'add add_i subtract subtract_i multiply multiply_i divide modulo lshift rshift urshift bitand bitor bitxor equals strictequals lessthan lessequals greaterthan greaterequals instanceof istypelate astypelate in nextname nextvalue hasnext',
 (2,0):'ifeq ifne iflt ifle ifgt ifge ifnlt ifnle ifngt ifnge ifstricteq ifstrictne setslot si8 si16 si32 sf32 sf64',(1,2):'dup',(2,2):'swap'}.items():
    for x in q.split():FIX[x]=n
def names(a):
    """how many more values a name takes that is worked out at run time"""
    return 2 if 'RTQNameL' in a else 1 if re.search(r'MultinameL|RTQName',a) else 0
def effect(l):
    o,_,a=l.partition(' ');n=int(m[1]) if(m:=re.search(r'(\d+)$',a)) else 0
    if o in FIX:return FIX[o]
    if o in('callproperty','callproplex','callsuper'):return n+1+names(a),1
    if o in('callpropvoid','callsupervoid'):return n+1+names(a),0
    if o in('constructprop',):return n+1+names(a),1
    if o=='construct':return n+1,1
    if o=='constructsuper':return n+1,0
    if o=='call':return n+2,1
    if o in('callmethod','callstatic'):return n+1,1
    if o=='applytype':return n+1,1
    if o=='newobject':return 2*n,1
    if o=='newarray':return n,1
    if o in('getproperty','getsuper','deleteproperty','getdescendants'):return 1+names(a),1
    if o in('setproperty','initproperty','setsuper'):return 2+names(a),0
    raise KeyError(l[:80])
def check(t):
    """what is wrong with a method, or nothing"""
    if '\ncode\n' not in t:return
    c=t.split('\ncode\n',1)[1];c,rest=c.split('\nend ; code',1);L=[];at={}
    for l in c.split('\n'):
        l=l.strip()
        if not l:continue
        if m:=re.match(r'(\w+):$',l):at[m[1]]=len(L)
        else:L.append(l)
    top=int(re.search(r'(?m)^maxstack (\d+)',t)[1]);deep=int(re.search(r'(?m)^maxscopedepth (\d+)',t)[1])-int(re.search(r'(?m)^initscopedepth (\d+)',t)[1]);seen={};Q=[(0,0,0)]+[(at[x],1,0) for x in re.findall(r'(?m)^try .*? target (\w+)',rest)]
    handlers={q[0] for q in Q[1:]}
    while Q:
        i,d,s=Q.pop()
        while True:
            if i>=len(L):return 'runs past its end'
            if i in handlers:d,s=1,0
            if i in seen:
                if seen[i]!=(d,s):return '%d: %s comes with %s and with %s values'%(i,L[i][:60],seen[i],(d,s))
                break
            seen[i]=(d,s);l=L[i];o=l.split(' ',1)[0];a,b=effect(l)
            if d<a:return '%d: %s takes %d of %d'%(i,l[:60],a,d)
            d+=b-a
            if d>top:return '%d: %s needs room for %d, has %d'%(i,l[:60],d,top)
            if o in('pushscope','pushwith'):s+=1
            if o=='popscope':s-=1
            if s<0 or s>deep:return '%d: scopes %d of %d'%(i,s,deep)
            if o in('returnvoid','returnvalue','throw'):break
            go=[x for x in re.findall(r'\b\w+\b',l.split(' ',1)[1]) if x in at] if o[:2]=='if' or o in('jump','lookupswitch') else []
            if (o[:2]=='if' or o in('jump','lookupswitch')) and not go:return '%d: %s goes nowhere'%(i,l[:60])
            if o in('jump','lookupswitch'):Q+=[(at[x],d,s) for x in go];break
            Q+=[(at[x],d,s) for x in go];i+=1
if __name__=='__main__':
    bad=0
    for p in sys.argv[1:]:
        b,_=P.bodies(p);n=0;K={k[0].rstrip('$') for k in b if k[0]};k=os.path.basename(p).split('.')[0].replace('_lrg','')
        # the classes that get an edit here
        C={'hudmenu':['HUDMenu'],'hudmessagesmenu':['HUDMessagesMenu'],'favoritesmenu':['FavoritesMenu'],'dialoguemenu':['DialogueMenu'],'monoclemenu':['MonocleMenu'],'scopemenu':['ScopeMenu']}.get(k) or sorted(c for c in K if c.startswith(('Hsb','HorizonShipBuilder','SpaceshipEditorMenu')) and 'Probe' not in c)
        for c in C:
            M=methods(p,c)
            for f,t in M.items():
                n+=1;w=check(t)
                if w:bad+=1;print(os.path.basename(p),c,f,'-',w)
        print(os.path.basename(p),n,'methods')
    print('broken methods:',bad);sys.exit(bad>0)
