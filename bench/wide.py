"""Inventory, container and trade on any screen shape, with sample data: WIDE=2.3889 python3 wide.py core|star inventory|container|barter out.png [folder with the movies] [large] [list|quantity|pad|legend] [stay]
WIDE is the screen's width divided by its height (2.3889 for 3440x1440, 3.5556 for 5120x1440, none for 16:9). core: the game's menus. star: StarUI Inventory's."""
import sys,os;sys.path.insert(0,'/work/bench')
from bench import *;import data as D,lax
MOD=os.environ.get('STARUI','/work/input/mods/StarUI Inventory/Interface')
P0=D.INV['PlayerInventoryData']
def box(n,coin=0,skip=0,delay=900):
    it=P0['aItems'][skip::2];return dict(P0,aItems=it,aCategories=[c for c in P0['aCategories'] if any(i['iFilterFlag']&c['iFilterFlags'] for i in it)],uCoin=coin,sContainerName=n,bInitialized=True,__d=delay)
BASE={k:D.INV[k] for k in('ControlMapData','PlatformData','ListWrapData')};NOEV=D.INV['FireForgetEventData']
def data(what):
    if what=='inventory':return D.INV
    d=dict(BASE,FireForgetEventData=NOEV,PlayerContainerInventoryData=dict(P0,__d=700))
    if what=='container':d.update(ContainerMenuData=dict(bInitialized=True,uMode=0,bIsMannequin=False,uTransferDirection=0,sContainerTitle='Weapon Case',bShipFirst=False,bDataMenuIsOpen=False,__d=500),PlayerShipContainerInventoryData=box('Frontier',delay=800),ContainerInventoryData=box('Weapon Case'))
    else:d.update(ContainerInventoryData=box('Trade Authority',5000),ShipInventoryData=box('Frontier',delay=800),BuyBackContainerInventoryData=dict(aItems=[],aCategories=[],bInitialized=True,__d=1000))
    return d
def go(ed,what,out,folder='',big=False,steps=(),bg=os.environ.get('BG','#454f5c'),wait=7000,size=(2560,1440)):
    f={'inventory':'inventorymenu','container':'containermenu','barter':'bartermenu'}[what]+('_lrg' if big else '')+'.swf';e='full' if ed=='star' else 'core'
    over={q:os.path.join(folder,q) for q in(os.listdir(folder) if folder else ()) if q.endswith('.swf')}
    if ed=='star':                                     # the game lets a colour be set to nothing, the test player doesn't
        p='/work/bench/_wide.swf';q=over.get(f) or ED[e]+f;lax.edit(q,p,FIX(q));opened(p);shown(p);over[f]=p
        for n,q in(('starui inventory (default).ini',MOD+'/StarUI Inventory (default).ini'),('starui inventory.ini',os.path.join(folder or ED[e],'StarUI Inventory.ini'))):      # a colour without an opacity reads as invisible in the test player
            if os.path.exists(q):z='/work/bench/_'+n;t=re.sub(r'(?m)^(sInventory\w+Color = )\d+, *\d+, *\d+',r'\g<1>255, 240, 217',raw(q).decode('utf-8','replace'));open(z,'w',newline='').write(re.sub(r'(?m)^(s\w*Color\w* = \d+, *\d+, *\d+)[ \t]*(\r?)$',r'\1, 100\2',t));over[n]=z
    m=Menu(e,f,data(what),'wide_%s_%s'%(ed,what),over=over,texts={'$ItemRarity_':'','$WeaponRarityAndType_':''},size=size,bg=bg,wait=wait,extra=[MOD] if ed=='star' else (),first=ed=='star')
    m.shoot(steps,out)
    if os.environ.get('LOG'):[print(l[:700]) for l in m.logs if 'at ' in l]
    return m
def shown(path):
    """StarUI colours parts of the menu while they fade in, and in the test player that ends the fade: here they are there from the start"""
    from meters3 import with_cx
    s=raw(path);r=body(s);hd,ts=unpack(b'FWS'+s[3:4]+struct.pack('<I',len(r)+8)+r);from movie import tags,obj
    o=[]
    for t,v,h in ts:
        if t==39 and b'CategoryList_mc\0' in v and b'ItemCard_mc\0' in v:
            q=[]
            for a,b,c in tags(v[4:],0):
                if a in(26,70) and obj(a,b)[4] and obj(a,b)[2]>3:b=with_cx(a,b,lambda c:((*c[0][:3],256),c[1]));c=tag(a,b)[:-len(b)]
                q.append(c+b)
            v=v[:4]+b''.join(q);h=tag(39,v)[:-len(v)]
        o.append(h+v)
    d=(hd[8:] if hd[:3]==b'FWS' else hd)+b''.join(o);open(path,'wb').write(b'FWS'+s[3:4]+struct.pack('<I',len(d)+8)+d)
LISTS={q:b'Scrolling' for q in(b'M8r.Starfield.Component.ColumnedList:CList',b'M8r.Starfield.Component:InvList',b':InvItem_List',b':InvCategory_List',b'InvItem_List',b'InvCategory_List',b'M8r.Starfield.Inventory:LeftCatList')}
def opened(path):
    """the game lets StarUI call protected methods from outside; here they all become public"""
    s=raw(path);r=body(s);hd,ts=unpack(b'FWS'+s[3:4]+struct.pack('<I',len(r)+8)+r);o=[]
    for t,v,h in ts:
        if t==82:
            i=v.index(b'\0',4)+1;b=v[i:];j=4
            for _ in range(2):
                n,j=u30(b,j)
                for _ in range(max(n-1,0)):_x,j=u30(b,j)
            n,j=u30(b,j);j+=8*max(n-1,0);n,j=u30(b,j);S=[None]
            for _ in range(max(n-1,0)):l,j=u30(b,j);S.append(b[j:j+l]);j+=l
            a=j;n,j=u30(b,j);N=[]
            for _ in range(max(n-1,0)):k=b[j];x,j=u30(b,j+1);N.append((k,x))
            e=S.index(b'');v=v[:i]+b[:a]+p30(n)+b''.join(bytes([0x16])+p30(e) if k in(0x18,0x1a) and b'Scrolling' in (S[x] or b'')+LISTS.get(S[x],b'') else bytes([k])+p30(x) for k,x in N)+b[j:];h=tag(82,v)[:-len(v)]
        o.append(h+v)
    d=(hd[8:] if hd[:3]==b'FWS' else hd)+b''.join(o);open(path,'wb').write(b'FWS'+s[3:4]+struct.pack('<I',len(d)+8)+d)
def FIX(path):
    """every method of the mod that sets a colour to nothing"""
    C='M8r.Starfield.';R=[]
    for c in('Component.ColumnedList.CellBase','Component.InvCardReplacer','Component.MassPanel','Inventory.InventoryModsBase'):
        t=P.export(path,C+c,'/work/ffdec/fx')
        L=t.split('\n');n=None;hit=[]
        for i,l in enumerate(L):
            q=re.match(r'\s*trait method QName\(.*,"([^"]+)"\)\s*$',l)
            if q:n=q[1]
            if 'setproperty' in l and '"colorTransform"' in l and any(x.strip()=='pushnull' for x in L[max(0,i-4):i]) and n and n not in hit:hit.append(n)
        R+=[(C+c,h,only) for h in hit]
    return R+[('M8r.Debug.Debug','error',told),(C+'Inventory.InventoryModsBase','updateInventoryMass',quiet)]
def quiet(m):
    """a protected method that the test player doesn't let others call; it only redraws the list"""
    return re.sub(r'callpropvoid [^\n]*"InvalidateData"[^\n]*','pop',m)
def told(m):
    i=m.index('pushscope\n')+10;return re.sub(r'maxstack (\d+)',lambda q:'maxstack %d'%(int(q[1])+3),m[:i]+'findpropstrict QName(PackageNamespace(""),"trace")\ngetlocal1\ncallproperty QName(PackageNamespace(""),"getStackTrace"), 0\ncallpropvoid QName(PackageNamespace(""),"trace"), 1\n'+m[i:])
def only(m):
    """a colour set to nothing becomes one that changes nothing"""
    L=m.split('\n')
    for i,l in enumerate(L):
        if '"colorTransform"' in l and 'setproperty' in l:
            for j in range(i-1,max(0,i-5),-1):
                if L[j].strip()=='pushnull':L[j]=lax.CT;break
    return re.sub(r'maxstack (\d+)',lambda q:'maxstack %d'%(int(q[1])+2),'\n'.join(L))
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if x not in('large','list','quantity','pad','legend')];K=[x for x in sys.argv[1:] if x not in a];y=250 if a[0]=='core' else 215
    import bench;x=250-min(bench.EDGE,440)                # the list goes to the left edge of the page
    st=[] if not K or K==['large'] else [(x,y,'move'),.6,(x,y,'click'),2,(x+10,330 if a[0]=='core' else 200,'move'),1.5]
    r=min(bench.EDGE,440)                                  # the buttons go to the right edge
    if 'quantity' in K:st=[(x,416,'move'),.6,(x,416,'click'),2,(x+10,170,'move'),1.5,(1648+r,1010,'move'),.5,(1648+r,1010,'click'),2]
    if 'legend' in K:st+=[(880+r,1010,'move'),.5,(880+r,1010,'click'),2]
    m=go(a[0],a[1],a[2],a[3] if len(a)>3 else '','large' in K,st);errs(m,10)
