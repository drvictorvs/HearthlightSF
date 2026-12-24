"""Run the loading screen's own script in Ruffle with made-up game data. python3 lstest.py file.swf state[,state] [w h]"""
import sys,os,http.server,threading,functools,shutil
sys.path[:0]=['/work/core/hl']
import pcode as P
Q=lambda n:'QName(PrivateNamespace("LoadingMenu"),"%s")'%n
TIP="Some colony ships departed Earth long before the Grav Drive’s discovery, vanishing into the stars - lost and forgotten"
LONG="Attaching a silencer to a weapon makes it quieter, which lowers the chance that enemies notice you. Crouch, stay out of the light and wait for the detection meter to empty before you move on to the next room, and remember that heavy suits are loud."
OPT=dict(name=1,level=1,xp_bar=1,xp_numbers=1,tips=1,character=1,progress=1,save_stats=1,lifetime_enabled=1,page_count=2,hide_zero=1,clock=1,badge=106,spinner=2,background=106,badge_size=100,indicator_size=100)
STATS={'stat_counter_0':'312','stat_counter_4':'1,204,580','stat_counter_12':'418','stat_counter_17':'27','stat_counter_22':'96','stat_counter_46':'12','stat_counter_44':'3','stat_counter_48':'204'}
def st(level=36,xp=42,nxt=3030,name='Captain',tip=TIP,opt=(),snap=(),load=()):
    o=dict(OPT);o.update(dict(opt));s=dict(ready=False,character=name,pcTime12='6:50 PM',pcTime24='18:50',settingsReady=True,loadingMenuOpen=True,initialSaveLoad=False,awaitingConfirmation=False,settings=o);s.update(dict(snap))
    d=dict(uLevel=level,fLevelXP=xp,fNextLevelXP=nxt,sPlayerName=name,bSpinnerOnly=False,bMinimalMode=False,uScreenWidth=1920,uScreenHeight=1080,bPhotoModeScreen=False,sLoadText=tip,sTextureName='',ShowPipelineGenerationProgress=False,uTotalNumOfPipelinesToGenerate=1200,uNumOfRemainingPipelines=700);d.update(dict(load));return d,s
SAVE=dict(saveDate='12/22/2050',saveTime='6:41 PM',savePlaytime='86h 12m',saveLocation='MAST District, New Atlantis')
S={'his':st(),'saved':st(snap=SAVE),'stats':st(xp=1840,snap=dict(STATS,ready=True)),'long':st(tip=LONG,name='Constance Featherstonehaugh',xp=2900,snap=dict(STATS,ready=True)),
 'spin':st(xp=2200,opt=dict(spinner=106)),'cont':st(xp=2200,snap=dict(awaitingConfirmation=True)),'contstats':st(xp=2200,snap=dict(STATS,ready=True,awaitingConfirmation=True)),'bare':st(level=0,name='',opt=dict(clock=0)),
 'level':st(xp=2200,opt=dict(badge=0)),'own':st(xp=2200,opt=dict(badge=1,spinner=1,background=0)),'only':st(load=dict(bSpinnerOnly=True),opt=dict(spinner=106)),'shaders':st(load=dict(ShowPipelineGenerationProgress=True)),'full':st(xp=3030),'big':st(xp=1500,opt=dict(badge_size=150)),'small':st(xp=1500,opt=dict(badge_size=50))}
def lit(v):
    if isinstance(v,bool):return 'pushtrue' if v else 'pushfalse'
    if isinstance(v,dict):return obj(v)
    if isinstance(v,(int,float)):return 'pushdouble %s'%float(v)
    return 'pushstring "%s"'%str(v).replace('\\','\\\\').replace('"','\\"')
def obj(d):return '\n'.join('pushstring "%s"\n%s'%(k,lit(v)) for k,v in d.items())+'\nnewobject %d'%len(d)
def fake(path,out,state):
    d,s=S[state] if isinstance(state,str) else state
    b,A=P.bodies(path);e=P.export(path,'scaleform.gfx.Extensions','/work/ffdec/pe');i=e.index('trait getter QName(PackageNamespace(""),"visibleRect")');m=e[e.index('method\n',i):];m=m[:m.index('end ; method')+12]
    R='findpropstrict QName(PackageNamespace("flash.geom"),"Rectangle")\npushbyte 0\npushbyte 0\npushshort 1920\npushshort 1080\nconstructprop QName(PackageNamespace("flash.geom"),"Rectangle"), 4\nreturnvalue'
    j=m.index('findpropstrict');m='\n'.join(l.strip() for l in (m[:j]+R+m[m.index('end ; code'):].replace('end ; code','\nend ; code',1)).split('\n'))+'\n'
    call=lambda f,n:'getlocal0\n%scallpropvoid %s, %d'%('getlocal1\n' if n else '',Q(f),n)
    body='\n'.join(['method','name "LoadingMenu/private/PollLSCNative"','flag HAS_OPTIONAL','param QName(PackageNamespace("flash.events"),"TimerEvent")','optional Null()','returns QName(PackageNamespace(""),"void")','body','maxstack 160','localcount 3','initscopedepth 12','maxscopedepth 14','code',
     'getlocal0','pushscope','getlocal0','getproperty '+Q('LSCLoadEvents'),'pushbyte 0','ifne go','getlocal0','pushbyte 64','pushbyte 36','callpropvoid QName(PackageNamespace(""),"SetSafeRect"), 2','getlocal0','findpropstrict QName(PackageNamespace("Shared.AS3.Data"),"FromClientDataEvent")','findpropstrict QName(PackageNamespace("Shared.AS3.Data"),"UIDataFromClient")',obj(d),
     'constructprop QName(PackageNamespace("Shared.AS3.Data"),"UIDataFromClient"), 1','constructprop QName(PackageNamespace("Shared.AS3.Data"),"FromClientDataEvent"), 1','callpropvoid %s, 1'%Q('OnLoadingMenuDataUpdate'),'returnvoid',
     'go:',obj(s),'coerce_a','setlocal1',call('LSCReadOptions',1),call('LSCEnsureFullPanel',1),call('LSCUpdateTip',1),'getlocal0',lit(bool(s['awaitingConfirmation'])),'callpropvoid %s, 1'%Q('LSCUpdateConfirmationPrompt'),call('LSCDrawExtras',1),call('ApplyLSCInformation',0),'returnvoid','end ; code','end ; body','end ; method',''])
    P.replace(path,out+'.t','scaleform.gfx.Extensions',[(b[('Extensions$','get visibleRect')],m)]);T=P.export(path,'LoadingMenu','/work/ffdec/pc');w=lambda n:(b[('LoadingMenu',n)],P.method(T,'LoadingMenu/private/'+n).replace('"$$Level ','"Level ').replace('$$XP ','XP '))      # the game translates these
    P.replace(out+'.t',out,'LoadingMenu',[(b[('LoadingMenu','PollLSCNative')],body),w('OnLoadingMenuDataUpdate'),w('ApplyLSCInformation')]);os.remove(out+'.t')
def shoot(names,w=1920,h=1080,wait=7000,d='/work/ruffle'):
    from playwright.sync_api import sync_playwright
    H=functools.partial(http.server.SimpleHTTPRequestHandler,directory=d);http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start();port=srv.server_address[1]
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport={'width':w,'height':h});logs=[]
        pg.on('console',lambda m:logs.append(m.text))
        for o in names:
            logs.clear();open(d+'/ls/%s.html'%o,'w').write(f"<body style='margin:0;background:#000'><script>window.RufflePlayer={{config:{{autoplay:'on',unmuteOverlay:'hidden',splashScreen:false,preferredRenderer:'wgpu-webgl',logLevel:'info',base:'/ls/',fontSources:['/ls/corefonts.swf']}}}}</script><script src='/node_modules/@ruffle-rs/ruffle/ruffle.js'></script><script>addEventListener('load',()=>{{const r=window.RufflePlayer.newest().createPlayer();r.style.width='{w}px';r.style.height='{h}px';document.body.append(r);r.ruffle().load('/ls/{o}.swf')}})</script>")
            pg.goto(f'http://127.0.0.1:{port}/ls/{o}.html');pg.wait_for_timeout(wait);pg.screenshot(path=f'{d}/ls/{o}.png');print(o,[l[:220] for l in logs if 'rror' in l or 'trace' in l.lower() or 'arn' in l][:6])
        b.close()
if __name__=='__main__':
    f=sys.argv[1];N=sys.argv[2].split(',');w,h=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else(1920,1080)
    if N==['all']:N=list(S)
    for n in N:fake(f,'/work/ruffle/ls/%s.swf'%n,n)
    shoot(N,w,h)
