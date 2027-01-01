"""A conversation with sample data: python3 dialogue.py talk|persuade out.png [movie] [large] [folder with the movie's ini files]      Without a movie, the theme's own."""
import sys,os;sys.path.insert(0,'/work/bench')
from bench import *;import data as D
L=lambda *t:[dict(sChoiceText=x.lstrip('~!'),bCanBeChosen=x[0]!='!',bWasAlreadySaid=x[0]=='~',bIsSpeechChallenge=False,sResponseText='',uEntryID=i) for i,x in enumerate(t)]
TALK=L('I found the Artifact where you said it would be.','~What can you tell me about the Lodge?','!I can pay the fine. [Not enough credits]','How did Constellation start, and who was there when the first Artifact turned up on that moon?','[Persuade] There must be something that you can spare.','I should go.')
ASK=[dict(sChoiceText=t,bCanBeChosen=True,bWasAlreadySaid=False,sResponseText='',uEntryID=i,iPersuasionPointsGained=p,uDifficulty=c) for i,(t,p,c) in enumerate((('We both know how this ends.',1,0),('Think about what you owe the people on board.',3,1),('Hand it over, and nobody has to hear of this.',5,2)))]
BASE=dict(ControlMapData=D.KEYS,PlatformData=D.PLAT,DialogueData=dict(bCanExitDialogueState=True,bAutoSkip=False,CrewmemberData=None,sSpeakerName='Walter Stroud',bClosingMenu=False,__d=600))
NONE=dict(aChoices=[]);OFF=dict(uMaxPersuasionScore=0)
def data(what):
    if what=='talk':return dict(BASE,DialogueListData=dict(aChoices=TALK,__d=1600),PersuasionListData=NONE,PersuasionPointsData=OFF)
    return dict(BASE,DialogueListData=NONE,PersuasionListData=dict(aChoices=ASK,__d=1600),PersuasionPointsData=dict(uMaxPersuasionScore=6,uTurnsLeft=3,uPersuasionScore=2,uPrevAttemptedChoiceValue=0,uChallengeResult=0,fAutoSuccessPct=.6,__d=1400))
def margins(src):
    """Enhanced Dialogue Interface: the game counts a text's margins as part of its width, the test player doesn't (judged by the pictures on the mod's page)"""
    sys.path.append('/work/core');from benches import text
    b,_=P.bodies(src);k=next((c for c in b if c[1]=='drawTextContainer'),None)
    if not k:return src
    C='Seb263.DialogueEntryUtil';m=text(P.export(src,C,'/work/ffdec/dialogue_b'+str(os.getpid())),k[1]).split('\n');i=[i for i,l in enumerate(m) if '"textWidth"' in l][1];assert m[i+5].strip()=='convert_d' and m[i+6].strip()=='setlocal 5' and '"Math"' in m[i-2]
    del m[i-2:i+7];o='/work/bench/_dialogue%d.swf'%os.getpid();P.replace(src,o,C,[(b[k],'\n'.join(m))])
    import importlib.util as U;q=U.spec_from_file_location('bench_wide','/work/bench/wide.py');W=U.module_from_spec(q);q.loader.exec_module(W)                                       # the mod reads protected members from outside, which the game allows
    class Rows(dict):
        def get(s,n,d=b''):return b'Scrolling' if n and re.search(rb'Entry(Base)?$',n) else d
    W.LISTS=Rows();W.opened(o);return o
def go(what,out,movie=None,big=False,ini='',steps=(1,),bg='#454f5c'):
    f='dialoguemenu%s.swf'%('_lrg' if big else '');over={f:margins(movie)} if movie else {}
    for q in(os.listdir(ini) if ini else ()):
        if q.endswith('.ini'):over[q.lower()]=os.path.join(ini,q)
    m=Menu('core',f,data(what),'dialogue_'+os.path.basename(out).split('.')[0],over=over,size=(1920,1080),bg=bg,wait=5000,extra=['/work/bench/van'],first=True);m.shoot(list(steps),out);errs(m,6);return m
if __name__=='__main__':
    a=sys.argv[3:];big='large' in a;a=[x for x in a if x!='large'];go(sys.argv[1],sys.argv[2],a[0] if a else None,big,a[1] if len(a)>1 else '',steps=eval(os.environ.get('STEPS','(1,)')))
