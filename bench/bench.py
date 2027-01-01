"""Run a whole menu outside the game: its own scripts, fed with sample data, drawn by Ruffle. For the preview pictures."""
import reorder as RO,urllib.parse,sys,os,re,json,struct,zlib,subprocess,textwrap,http.server,threading,hashlib,shutil,functools
sys.path[:0]=['/work/bench','/work/core/hl','/work/core/s1']
import pcode as P
import link as LK
from movie import unpack,tag,u16
ED={'core':os.environ.get('CORE','/work/core/pkg')+'/Interface/','full':os.environ.get('FULL','/work/pub/m')+'/Interface/'}      # CORE and FULL: other folders to look at
CACHE='/work/bench/cache/';os.makedirs(CACHE,exist_ok=True)
def table():
    T={}
    for f in('/work/core/pkg/Interface/translate_en.txt',):
        for l in open(f,'rb').read().decode('utf-16').split('\n'):
            q=l.rstrip('\r').split('\t',1)
            if len(q)==2 and q[0].startswith('$'):T.setdefault(q[0],q[1])
    return T
T=table()
EXTRA={}
def tr(s,F={}):
    if s in F:return F[s]
    if s in T:return T[s]
    if s.startswith('$$'):return s[1:] if False else s[2:]
    return None
def raw(p):
    b=open(p,'rb').read();return b
def body(b):return zlib.decompress(b[8:]) if b[:1]==b'C' else b[8:]
def u30(b,i):
    n=k=0
    while True:
        v=b[i];i+=1;n|=(v&127)<<k;k+=7
        if v<128:return n,i
def p30(n):
    o=b''
    while True:
        v=n&127;n>>=7
        if n:o+=bytes([v|128])
        else:return o+bytes([v])
def abc_strings(b,F):
    """swap the game's text keys for the English text, in place in the string pool"""
    i=b.index(b'\0',4)+1;s=i+4;i=s
    n,i=u30(b,i)
    for _ in range(max(n-1,0)):_x,i=u30(b,i)
    n,i=u30(b,i)
    for _ in range(max(n-1,0)):_x,i=u30(b,i)
    n,i=u30(b,i);i+=8*max(n-1,0);a=i;n,i=u30(b,i);out=[p30(n)]
    for _ in range(max(n-1,0)):
        l,i=u30(b,i);t=b[i:i+l];i+=l
        if t[:1]==b'$':
            q=tr(t.decode('utf8','replace'),F)
            if q is not None:t=q.encode('utf8')
        out.append(p30(len(t))+t)
    return b[:a]+b''.join(out)+b[i:]
def lenient(b):
    """the game's player lets a listener take fewer arguments than it is given; give every method the flag that allows it"""
    i=b.index(b'\0',4)+1+4;pos=[i];B=bytearray(b)
    def u():
        v,pos[0]=u30(b,pos[0]);return v
    def by():
        pos[0]+=1;return b[pos[0]-1]
    for _ in range(2):
        n=u();[u() for _ in range(max(n-1,0))]
    n=u();pos[0]+=8*max(n-1,0);n=u()
    for _ in range(max(n-1,0)):l=u();pos[0]+=l
    n=u()
    for _ in range(max(n-1,0)):by();u()
    n=u()
    for _ in range(max(n-1,0)):[u() for _ in range(u())]
    n=u()
    for _ in range(max(n-1,0)):
        k=by()
        if k in(7,13,9,14):u();u()
        elif k in(15,16,27,28):u()
        elif k in(17,18):pass
        elif k==29:u();[u() for _ in range(u())]
        else:raise ValueError(k)
    n=u();M=[]
    for _ in range(n):
        pc=u();u();[u() for _ in range(pc)];u();p=pos[0];fl=by();M.append((p,fl,pc))
        if fl&8:
            for _ in range(u()):u();by()
        if fl&128:[u() for _ in range(pc)]
    def traits():
        for _ in range(u()):
            u();k=by();t=k&15
            if t in(0,6):
                u();u()
                if u():by()
            else:u();u()
            if k&64:[u() for _ in range(u())]
    for _ in range(u()):u();[u() for _ in range(2*u())]
    nc=u()
    for _ in range(nc):
        u();u();fl=by()
        if fl&8:u()
        [u() for _ in range(u())];u();traits()
    for _ in range(nc):u();traits()
    for _ in range(u()):u();traits()
    for _ in range(u()):
        m=u();u();p=pos[0];lc=u();u();u();l=u();pos[0]+=l
        for _ in range(u()):[u() for _ in range(5)]
        traits();fp,fl,pc=M[m]
        if not fl&(1|4):
            if lc<pc+2:
                if lc>=126:continue
                B[p]=pc+2
            B[fp]=fl|1
    assert pos[0]==len(b);return bytes(B)
from movie import rect
def align(v):
    """the game knows more text alignments than the test player"""
    _,i=rect(v,2);f1,f2=v[i],v[i+1];i+=2
    if f1&1:i+=2
    if f2&0x80:i=v.index(b'\0',i)+1
    if f1&1 or f2&0x80:i+=2
    if f1&4:i+=4
    if f1&2:i+=2
    if f2&0x20 and v[i]>3:v=v[:i]+b'\0'+v[i+1:]
    return v
def localize(b,F={}):
    r=body(b);src=b'FWS'+b[3:4]+struct.pack('<I',len(r)+8)+r;hd,ts=unpack(src);o=[]
    for t,v,h in ts:
        if t==37:
            w=align(v)
            if w!=v:v=w;h=tag(37,w)[:-len(w)]
        if t==82:n=RO.unseal(RO.reorder(lenient(abc_strings(v,F))));o.append(tag(t,n) if n!=v else h+v)
        elif t==37 and b'$' in v:
            q0=rect(v,2)[1]+2;n=v[:q0]+re.sub(rb'\$[A-Za-z][A-Za-z0-9_ \-:/\'!?.]*',lambda m:(tr(m[0].decode(),F) or m[0].decode()).encode('utf8') if tr(m[0].decode(),F) else m[0],v[q0:]);o.append(tag(t,n) if n!=v else h+v)
        else:o.append(h+v)
    q=hd[8:] if len(hd)>8 and hd[:3] in(b'FWS',b'CWS') else hd
    d=q+b''.join(o);return b'FWS'+b[3:4]+struct.pack('<I',len(d)+8)+d
def ver(b,v=20):
    r=body(b);n=(5+4*(r[0]>>3)+7)//8+4                       # a .gfx movie has no attributes tag; without one the player takes it for the old script engine
    if r[n:n+2]!=b'\x44\x11':r=r[:n]+b'\x44\x11\x08\0\0\0'+r[n:]
    return b'FWS'+bytes([v])+struct.pack('<I',len(r)+8)+r
# ---- script hooks
def method_text(t,name,kind='trait method'):
    L=t.split('\n');i=next(i for i,l in enumerate(L) if l.strip().startswith(kind) and '"%s")'%name in l);s=next(j for j in range(i,len(L)) if L[j].strip()=='method');ind=len(L[s])-len(L[s].lstrip());e=next(j for j in range(s,len(L)) if L[j].strip()=='end ; method' and len(L[j])-len(L[j].lstrip())==ind)
    return textwrap.dedent('\n'.join(L[s:e+1]))+'\n'
WIDE=max(float(os.environ.get('WIDE') or 0),16/9);EDGE=round((1080*WIDE-1920)/2)      # WIDE=2.3889: the stage of a 3440x1440 screen, 330 units more on each side
RECT='getlocal0\npushscope\nfindpropstrict QName(PackageNamespace("flash.geom"),"Rectangle")\npushshort %d\npushbyte 0\npushshort %d\npushshort 1080\n'%(-EDGE,1920+2*EDGE)+'constructprop QName(PackageNamespace("flash.geom"),"Rectangle"), 4\nreturnvalue'
def newcode(m,code,ms=8,lc=None):
    x=[l.strip() for l in m.split('\n')];c=x.index('code');e=next(j for j in range(c,len(x)) if x[j].startswith('end ; code'));h='\n'.join(x[:c+1]);h=re.sub(r'maxstack \d+','maxstack %d'%ms,h)
    if lc:h=re.sub(r'localcount \d+','localcount %d'%lc,h)
    h=re.sub(r'maxscopedepth \d+','maxscopedepth 14',h)
    return h+'\n'+code+'\n'+'\n'.join(x[e:])+'\n'
def hook(path,out,data,delay=300):
    """provider data from JSON, a real stage rectangle"""
    data={k:dict(v,__d=v.get('__d',delay)) for k,v in data.items()}
    key=hashlib.sha1(raw(path)+json.dumps(data,sort_keys=True).encode()+b'%d5'%delay+(b'w%d'%EDGE if EDGE else b'')).hexdigest();c=CACHE+key+'.swf'
    if not os.path.exists(c):
        w='/work/bench/w_'+key[:8]+'.swf';open(w,'wb').write(raw(path));b,A=P.bodies(w);D='Shared.AS3.Data.BSUIDataManager';t=P.export(w,D,'/work/ffdec/pq'+key[:6]);ns=re.search(r'QName\((PrivateNamespace\([^)]*\)),"GetInstance"\)',t)[1]
        g=method_text(t,'GetDataFromClient');J=json.dumps(data,ensure_ascii=True).replace('\\','\\\\').replace('"','\\"')
        UD='QName(PackageNamespace("Shared.AS3.Data"),"UIDataFromClient")';GI='getlex QName(PackageNamespace("Shared.AS3.Data"),"BSUIDataManager")\ncallproperty QName(%s,"GetInstance"), 0\ngetproperty QName(%s,"m_Providers")\n'%(ns,ns);RT='MultinameL([PackageNamespace("")])'
        code='getlocal0\npushscope\n'+GI+'setlocal 4\ngetlocal 4\ngetlocal1\ngetproperty '+RT+'\niftrue have\n'+'getlex QName(PackageNamespace(""),"JSON")\npushstring "%s"\ncallproperty QName(PackageNamespace(""),"parse"), 1\ngetlocal1\ngetproperty %s\ncoerce_a\nsetlocal 5\ngetlocal 5\npushnull\nstrictequals\nnot\nsetlocal 7\ngetlocal 5\niftrue got\nfindpropstrict QName(PackageNamespace(""),"Object")\nconstructprop QName(PackageNamespace(""),"Object"), 0\ncoerce_a\nsetlocal 5\npushfalse\nsetlocal 7\ngot:\n'%(J,RT)
        code+='findpropstrict %s\ngetlocal 5\nconstructprop %s, 1\ncoerce %s\nsetlocal 6\ngetlocal 4\ngetlocal1\ngetlocal 6\nsetproperty %s\ngetlocal 7\niffalse have\nfindpropstrict QName(PackageNamespace("flash.utils"),"setTimeout")\ngetlocal 6\ngetproperty QName(PackageNamespace(""),"SetReady")\ngetlocal 5\ngetproperty QName(PackageNamespace(""),"__d")\npushtrue\ncallpropvoid QName(PackageNamespace("flash.utils"),"setTimeout"), 3\nhave:\n'%(UD,UD,UD,RT)
        code+='getlocal 4\ngetlocal1\ngetproperty %s\ncoerce %s\nreturnvalue'%(RT,UD)
        k=('BSUIDataManager$','GetDataFromClient');k=k if k in b else('BSUIDataManager','GetDataFromClient');P.replace(w,w+'.1',D,[(b[k],newcode(g,code,9,8))])
        E='scaleform.gfx.Extensions';e=P.export(w,E,'/work/ffdec/pe'+key[:6]);m=method_text(e,'visibleRect','trait getter');P.replace(w+'.1',c,E,[(b[('Extensions$','get visibleRect')],newcode(m,RECT,6))])
        if ('Debug','log') in b:                          # StarUI hides its messages: print them
            t=P.export(c,'M8r.Debug.Debug','/work/ffdec/pd'+key[:6]);m=method_text(t,'log');i=m.index('pushscope\n')+10
            P.replace(c,c+'.2','M8r.Debug.Debug',[(b[('Debug','log')],m[:i]+'findpropstrict QName(PackageNamespace(""),"trace")\ngetlocal1\ncallpropvoid QName(PackageNamespace(""),"trace"), 1\n'+m[i:])]);os.replace(c+'.2',c)
        for f in(w,w+'.1'):os.remove(f)
    shutil.copyfile(c,out)
class Menu:
    def __init__(s,ed,entry,data,name,over={},texts={},bg='#000',size=(2560,1440),delay=300,wait=3500,extra=(),first=False):
        size=(round(size[1]*WIDE),size[1]) if EDGE else size;s.ed,s.entry,s.name,s.bg,s.size,s.wait,s.over,s.texts=ed,entry,name,bg,size,wait,over,texts;s.gfx=entry.endswith('.gfx');s.data=data;s.delay=delay;s.extra=extra;s.first=first;s.dir='/work/bench/run_%s/'%name;shutil.rmtree(s.dir,ignore_errors=True);os.makedirs(s.dir)
        hook(over.get(entry) or ED[ed]+entry,s.dir+entry.replace('.gfx','.swf'),data,delay)
    def serve(s):
        M=s;base=ED[s.ed];low={f.lower():base+f for f in os.listdir(base)};low={**{f.lower():os.path.join(d,f) for x in s.extra for d,_,F in os.walk(x) for f in F if f.lower() not in low},**low}
        def load(n):
            n=n.lower();c=s.dir+n if os.path.exists(s.dir+n) else s.over.get(n) or(low.get(n.replace('.swf','.gfx')) if s.gfx else None) or low.get(n) or low.get(n.replace('.swf','.gfx'))
            if not c:return None
            if b'Shared/AS3/Data/BSUIDataManager\0' in body(raw(c)):      # helper movies with one script block a class: leave these two to the other movies
                q=raw(c);r=body(q);hd,ts=unpack(b'FWS'+q[3:4]+struct.pack('<I',len(r)+8)+r);d=(hd[8:] if hd[:3]==b'FWS' else hd)+b''.join(h+v for t,v,h in ts if not(t==82 and v[4:v.index(b'\0',4)] in(b'Shared/AS3/Data/BSUIDataManager',b'scaleform/gfx/Extensions')));return localize(b'FWS'+q[3:4]+struct.pack('<I',len(d)+8)+d,s.texts)
            if b'BSUIDataManager' in body(raw(c)) and not c.startswith(s.dir):h=s.dir+'h_'+n.replace('.gfx','.swf');hook(c,h,s.data,s.delay);c=h
            return localize(raw(c),s.texts)
        s.joined,o=LK.join(load,s.entry.replace('.gfx','.swf'),first=s.first);s.joined=ver(s.joined);print('joined with',o)
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self,*a):pass
            def do_GET(self):
                p=urllib.parse.unquote(self.path.split('?')[0]).lstrip('/');f=p.split('/')[-1].lower();q=None;ct='application/octet-stream'
                if p.startswith('node_modules/'):q=raw('/work/ruffle/'+p);ct='text/javascript' if p.endswith('.js') else 'application/wasm' if p.endswith('.wasm') else ct
                elif p.startswith('abs/'):q=raw('/'+p[4:]);ct='image/png'
                elif f=='index.html':
                    q=("<body style='margin:0;overflow:hidden;background:%s'><script>window.RufflePlayer={config:{autoplay:'on',unmuteOverlay:'hidden',splashScreen:false,contextMenu:'off',wmode:'transparent',quality:'high',preferredRenderer:'webgl',logLevel:'info',base:'/i/',letterbox:'off',fontSources:['/i/__fonts.swf'],openUrlMode:'deny'}}</script><script src='/node_modules/@ruffle-rs/ruffle/ruffle.js'></script><script>addEventListener('load',()=>{const r=window.RufflePlayer.newest().createPlayer();r.style.width='%dpx';r.style.height='%dpx';document.body.append(r);window.R=r;r.ruffle().load('/i/%s')})</script>"%(M.bg,*M.size,M.entry.replace('.gfx','.swf'))).encode();ct='text/html'
                elif f=='__fonts.swf':q=raw('/work/ruffle/ls/corefonts.swf' if M.ed=='core' else '/work/ruffle/ls/hlfonts.swf')
                else:
                    c=M.dir+f
                    if not os.path.exists(c):c=M.over.get(f) or low.get(f) or low.get(f.replace('.swf','.gfx')) or low.get(f.replace('.gfx','.swf'))
                    M.asked.append((p,bool(c)))
                    if f==M.entry.replace('.gfx','.swf').lower():q=M.joined
                    elif c and f.endswith(('.swf','.gfx')):q=ver(localize(raw(c),M.texts))
                    elif c:q=raw(c)
                if q is None:self.send_response(404);self.end_headers();return
                self.send_response(200);self.send_header('Content-Type',ct);self.send_header('Content-Length',str(len(q)));self.end_headers();self.wfile.write(q)
        s.asked=[];s.srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=s.srv.serve_forever,daemon=True).start();return s.srv.server_address[1]
    def shoot(s,steps=(),out=None):
        """steps: callables(page) or (x,y,'move'|'click') in stage units, or seconds"""
        from playwright.sync_api import sync_playwright
        port=s.serve();k=s.size[1]/1080;s.logs=[]
        with sync_playwright() as p:
            b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);pg=b.new_page(viewport=dict(width=s.size[0],height=s.size[1]));pg.on('console',lambda m:s.logs.append(m.text));pg.goto(f'http://127.0.0.1:{port}/index.html');pg.wait_for_timeout(s.wait)
            for q in steps:
                if callable(q):q(pg)
                elif isinstance(q,str):pg.screenshot(path=q,omit_background=s.bg=='transparent')
                elif isinstance(q,(int,float)):pg.wait_for_timeout(int(q*1000))
                else:
                    pg.mouse.move((q[0]+EDGE)*k,q[1]*k,steps=3)
                    if len(q)>2 and q[2]=='click':pg.wait_for_timeout(250);pg.mouse.down();pg.wait_for_timeout(120);pg.mouse.up()
                    pg.wait_for_timeout(400)
            pg.screenshot(path=out or '/work/bench/%s.png'%s.name,omit_background=s.bg=='transparent');b.close()
        s.srv.shutdown();return s
def errs(m,n=12):
    import collections
    c=collections.Counter(re.sub(r'\s+',' ',l)[:330] for l in m.logs if 'rror' in l or 'arn' in l)
    for l,k in c.most_common(n):print(k,l)
    print('missing files:',sorted({f for f,ok in m.asked if not ok}))
