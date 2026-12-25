from movie import *
import re,hashlib,json
from collections import Counter
import resolve,lettering
ROOT=Path(__file__).absolute().parent
ART=ROOT/'art'
INVENTORY={'inventorymenu','bartermenu','containermenu'}
CRAFT={x+'craftingmenu' for x in ['food','drugs','armor','weapons','industrial']}
TITLES={'mainmenu_mainpanel','mainpanel'}
BASE=INVENTORY|CRAFT|TITLES|set("""
console loadingmenu fadermenu commsrelaydevice buttonclips crossplatformbuttons transportercomponent transportercountdown transporter_sf_countdown osfsettingsmenu genesisterminalmenu terminalassetlibrary
alertmessage almanacmenu bookmenu boundarymenu chargenmenu datamenu datamenusharedcomponents dataslatebuttons dataslatemenu dialoguecrewskillswidget dialoguemenu digikeypanel
factionbounty fanfaremenu favoritesmenu galaxy2dmap galaxymarkermenu galaxystarmapmenu gravjumpcomponent gravjumpcomponentstarborn hailcomponent helppanel
hudcrewbuffs hudmenu hudmessagesmenu hudrolloveractivationwidget hudrolloverwidget inspectmenu installedcontentpanel invitemcard iteminfocard jumpdatapanel
loadpanel locationspage mainmenu mainmenu_largebuttons mainmenu_loadpanel mainmenu_settingspanel messageboxmenu metersshared missionboard missionmenu monoclemenu
pausebackgroundassets pausemenu photogallerymenu photomodemenu pickpocketmenu planetinfocard playerhudcomponents powerallocationcomponent powersmenu quantitycomponent
recipespage researchmenu resourcepage savepanel securitymenu settingspanel shieldthrottlecomponent shipcrewassignmenu shipcrewmenu shipdialoguemenu shiphudquickcontainer
shiprefuelmenu sitwaitmenu skillsmenu sleepwaitmenu spaceshipeditormenu spaceshipeditormenu_assetlibrary spaceshipeditormenu_assetlibrary2 spaceshiphudmenu spaceshipinfomenu
spaceshipiteminfocard spaceshippowergrid starbornselectpanel starmaptemplate statusmenu surfacemap systeminfopanel systemview takeoffmenu targetpanel textinputmenu
weapongroupassignmentmenu workshopbuildermenu workshopmenu workshoppage workshopquickmenu workshopsharedassets workshoptargetmenu""".split())
BASE.update("shiphudshared genesisterminalkiosk_assetlibrary creationslibrarypanel logindialog creditsmenu endgamecreditsmenu bethesdanetlogin docacceptmenu marketplacemenu widgetoverlay streaminginstallmenu".split())
ACCENTS={'weaponscraftingmenu':('b3552c','eca665'),'armorcraftingmenu':('95997b','d8c298'),
 'industrialcraftingmenu':('25a4ba','8fc8c8'),'foodcraftingmenu':('409056','b2c290'),'drugscraftingmenu':('b7b7b7','ead2bc')}
def color(col,screen,text=False):
    c=col.hex();r,g,b=col
    if screen in ('genesisterminalmenu','terminalassetlibrary'):
        swatches={'3f5259':'3f4946','ebecec':'e8dcc6','b0bdc1':'d2c5ae','f4faf8':'f4ead3','ebf8f3':'ffedcf','6397a4':'588685','bed7d9':'dfc89f','98bfc3':'d6bc91','cccccc':'d1c1a7'}
        if c in swatches:return bytes.fromhex(swatches[c])
    if screen in ACCENTS and c==ACCENTS[screen][0]:return bytes.fromhex(ACCENTS[screen][1])
    if screen.startswith('workshop') and c=='c9b561':return bytes.fromhex('e9bb7e')
    if screen=='dataslatemenu':
        q={'b1bcc2':'d7c8ac','535f5d':'384342','111a20':'25201d','d7ded7':'ffebc9','d3d3d3':'ffebc9','d3dbde':'ffebc9','b0bdc1':'f2d6a6'}
        if c in q:return bytes.fromhex(q[c])
    if screen=='researchmenu' and c in ('c5cbc6','c3cac5','b1bcc2'):return bytes.fromhex('d9cbb2')
    if text and c in ('d7ded7','e1e1df','d3dedc','f2f4f4','e0e0da','f0f0ed','e6e4de'):return bytes.fromhex('f6e4c7')
    if max(col)-min(col)<=max(6,int(r*.072)) and max(col)>4:
        if r<115:
            v=round((r+g+b)/3)
            return bytes((int(1.19*v)+2,int(.995*v),int(.77*v)))

        if text:
            if r>=230:return bytes.fromhex('ffecd0')
            if r>=176:return bytes.fromhex('e7cfa9')
            return bytes((min(211,r+27),r+15,r-3))
        if r>=225:return bytes.fromhex('ffe7bd')
        if r>=176:return bytes.fromhex('d8b782')
        return bytes((min(198,r+21),r+6,r-10))
    if not text and c in ('0c111d','071821','0e141f','101620','0f1f30','0c1b24','0c1c24','0d1417','031e2a','111721','010f14'):return bytes.fromhex('142128')
    return col
class WriteBits:
    def __init__(self):self.bits=''
    def num(self,n,v):
        if n:
            assert -(1<<(n-1))<=v<(1<<n)
            self.bits+=format(v&((1<<n)-1),f'0{n}b')
    def group(self,*vals):
        n=max(signed(v) for v in vals)
        self.num(5,n)
        for v in vals:self.num(n,v)
    def done(self):
        s=self.bits+'0'*(-len(self.bits)%8)
        return int(s,2).to_bytes(len(s)//8,'big')
def signed(v):return (v if v>=0 else ~v).bit_length()+1
def mat(sx=1.,sy=1.,x=0,y=0):
    w=WriteBits();sc=sx!=1 or sy!=1;w.num(1,int(sc))
    if sc:w.group(round(sx*65536),round(sy*65536))
    w.num(1,0);w.group(round(x),round(y));return w.done()
def cxform(mult,add):
    w=WriteBits();a=any(add);n=max(signed(v) for v in mult+add);w.num(1,int(a));w.num(1,1);w.num(4,n)
    for v in mult+(add if a else ()):w.num(n,v)
    d=w.done();assert xform(d,0)[0]==(mult,add)
    return d
def placement(k,depth,m=b'\0'):
    return tag(26,b'\x06'+w16(depth)+w16(k)+m)
def image_fill(tex,ref,box):
    k,w,h=ref
    x0,x1,y0,y1=box
    return b'\x41'+w16(k)+mat((x1-x0)/w,(y1-y0)/h,x0,y0)
def image_shape(k,tex,ref,w,h):
    # SWF Shape3, four axis-aligned edges, a single bitmap fill on the right.
    bits=WriteBits();bits.group(0,w,0,h);box=bits.done()
    edges=WriteBits();edges.num(4,1);edges.num(4,0)
    edges.num(6,4);edges.num(1,1)
    for v,vertical in [(w,0),(h,1),(-w,0),(-h,1)]:
        n=signed(v);assert n<=17
        edges.num(2,3);edges.num(4,n-2);edges.num(1,0);edges.num(1,vertical);edges.num(n,v)
    edges.num(6,0)
    return tag(32,w16(k)+box+b'\x01'+image_fill(tex,ref,(0,w,0,h))+b'\0'+edges.done())
def display(key,large):return {
 'datamenu':'hub','missionmenu':'journalLarge' if large else 'journal','skillsmenu':'atlas','statusmenu':'registryLarge' if large else 'registry',
 'shipcrewmenu':'crew','almanacmenu':'atlas','spaceshipeditormenu':'machine',
 'pausebackgroundassets':'lodge','powersmenu':'machine',**dict.fromkeys(INVENTORY,'stores'),**dict.fromkeys(CRAFT,'bench')}.get(key)
def material(menu,t,b,box,fs,desc):
    if len(fs)!=1 or fs[0][0]!=0:return None
    x0,x1,y0,y1=box;w=(x1-x0)/20;h=(y1-y0)/20
    j=fs[0][1]+1;c=b[j:j+3];dark=max(c)<78
    if w<110 or h<19 or len(b)>168:return None
    if t<32 and c.hex() in ('b7b7b7','ffffff','ededed') and 19<=h<=100:
        if menu in INVENTORY and re.search('InvItem$|InvCategory$|BarterItem$|ContainerItem$|ButtonBackground_mc',desc):return 'choice'
        if menu=='skillsmenu' and 'Tab_Category' in desc:return 'choice'

    if menu in INVENTORY and 'ItemHeader' in desc and c.hex()=='b7b7b7':return 'head'
    if t>=32 and b[j+3]<61:return None
    if re.search('mask|slider|catcher|hidden|border_mc|boundclip|spacer|preview|hider|holder_3d|sizer|screenborderframe|reticle|ClickRect|MeterBar|HealthBar|turnsholder',desc,re.I):return None
    if menu=='spaceshipinfomenu' and 'MenuBackground_mc' in desc and abs(w-1920)<5:return 'machine'
    if w>1320 or h>1040:return None
    if menu in ('loadingmenu','fadermenu') and 'LSCCard' in desc and c.hex()=='08141b':return 'head'
    if menu=='genesisterminalmenu' and c.hex()=='ebecec' and w>800 and h>520:return 'vellum'
    if menu=='terminalassetlibrary' and c.hex()=='f4faf8' and w>850 and h>550:return 'vellum'
    if menu=='dataslatemenu' and c.hex()=='b1bcc2' and w>600:return 'vellum'
    if menu=='dataslatemenu' and 'MainHeader' in desc:return 'strip'
    if menu=='researchmenu' and 'LandingEntry' in desc and c.hex()=='5f6e70':return 'head'
    if menu=='favoritesmenu' and 'CenterClip' in desc and dark and 250<w<260:return 'dial'
    if menu in {'invitemcard','fanfaremenu'}|CRAFT:
        if 'Header_' in desc and 342<w<410 and 76<h<133 and c.hex() in ('b7b7b7','363636','943821','353932','194855','173b1a','3c3c3c'):return 'strip'
    if menu=='dialoguemenu' and 'Base_mc/BG_mc' in desc:return 'band'
    if not dark:return None
    if menu in ('dialoguemenu','shipdialoguemenu'):
        if 'PersuasionData' in desc or 'PersuasionList' in desc or 'Precognition' in desc:return 'band' if h<99 else 'leaf'
        if 'ShipDialogueList' in desc:return 'band'
    if menu in ('hudmessagesmenu','commsrelaydevice','hudrolloveractivationwidget','shiphudquickcontainer','monoclemenu'):
        if h<90:return 'band'
        return 'leaf' if h<410 else None
    if menu in ('hudmenu','playerhudcomponents','spaceshiphudmenu','shieldthrottlecomponent','powerallocationcomponent','shiphudshared','gravjumpcomponent','targetpanel','securitymenu','photomodemenu','chargenmenu'):return None
    if menu in ('invitemcard','iteminfocard','fanfaremenu','spaceshipiteminfocard') or 'ContentBackground' in desc:return 'leaf'
    if menu=='missionmenu' and 'MissionInfo' in desc:return 'leaf' if h>140 else 'strip'
    if menu in ('quantitycomponent','boundarymenu','bookmenu','messageboxmenu','textinputmenu','sleepwaitmenu','sitwaitmenu','shiprefuelmenu','weapongroupassignmentmenu','shipcrewassignmenu'):
        return 'panel' if h>135 else 'band'
    if menu=='missionboard' and 'MissionEntry' in desc:return 'band'
    if menu=='powersmenu':return None
    if menu=='shipcrewmenu' and 'TabTextButton' in desc:return 'band'
    if menu=='skillsmenu':return 'head' if h>95 else 'band'
    if menu in ('pickpocketmenu','inspectmenu','systeminfopanel','planetinfocard','galaxystarmapmenu','spaceshipinfomenu','workshopsharedassets','spaceshipeditormenu_assetlibrary2','spaceshipeditormenu','spaceshipeditormenu_assetlibrary','loadpanel','savepanel','mainmenu_loadpanel','settingspanel','mainmenu_settingspanel','helppanel','workshopbuildermenu','workshoppage') or menu in INVENTORY|CRAFT:
        if 'ButtonBackground' in desc or 'Button_BG' in desc:return None
        if 'TabText' in desc or 'BG_mc' in desc or 'Background' in desc or 'InfoCard' in desc or 'Popup' in desc or 'Confirm' in desc or 'Rename' in desc or 'Footer' in desc or 'Header' in desc or 'Panel' in desc:
            return 'panel' if h>141 else 'band' if h<63 else 'head'
    return None
def fixtext(menu,b,desc):
    i,_=txtpos(b)
    if i is None or 'Debug' in desc:return b
    def change(col):
        if menu=='spaceshiphudmenu' and col.hex() in ('208c94','a7dadb'):return bytes.fromhex('45949a' if col.hex()=='208c94' else 'f6d9a4')
        return color(col,menu,True)
    old=b[i:i+3];new=change(old)
    if new!=old and re.search('Title|Header|MenuName|CategoryName|Faction_mc|MissionName|ItemName|Heading',desc) and min(old)>153:new=bytes.fromhex('ffda99')
    def swap(m):
        src=bytes.fromhex(m[2].decode());out=new if src==old else change(src)
        return m[1]+out.hex().encode() if src!=out else m[0]
    if b'<font' in b[i+4:].lower():b=b[:i+4]+lettering.markup(b[i+4:])
    return b[:i]+new+re.sub(rb'(color\s*=\s*["\x27]#)([A-Fa-f0-9]{6})',swap,b[i+3:],flags=re.I)
def tint(c,menu):
    if not c:return None
    mult,add=c
    if max(mult[:3])==0 and min(add[:3])>=0 and max(add[:3])<=255:
        return mult,tuple(color(bytes(add[:3]),menu,True))+(add[3],)
    return c
def stroke(data,t,i,menu):
    n=data[i];i+=1
    if n==255:n=u16(data,i);i+=2
    for _ in range(n):
        i+=2
        if t==83:
            f=data[i];i+=2
            if f&8:break  # A complex fill needs its own reader
            if (f>>4)&3==2:i+=2
        if t<32 or data[i+3]>0:data[i:i+3]=color(bytes(data[i:i+3]),menu)
        i+=4 if t>=32 else 3
def rewrite(src,file):
    head,ts=unpack(src);menu=Path(file).stem.removesuffix('_lrg');large='_lrg.' in file
    sy,rf,ms=symbols(ts);counts=Counter();tex={};extra=[];out=[];layer=display(menu,large)
    assets={u16(b) for t,b,h in ts if t in (2,6,7,10,11,14,20,21,22,32,33,34,35,36,37,39,46,48,60,75,83,84,87,90,91)}
    for t,b,h in ts:
        if t in (57,71):
            _,j=name(b,0);j+=2 if t==71 else 0
            for _ in range(u16(b,j)):
                if _==0:j+=2
                assets.add(u16(b,j));_,j=name(b,j+2)
    used=assets|set(sy)|set(rf);next_id=max(used-{65535})+1
    def reserve():
        nonlocal next_id
        k=next_id;next_id+=1;assert k<65535 and k not in used
        return k
    def texture(key):
        if key not in tex:
            k=reserve();w,h=struct.unpack_from('>II',(ART/(key+'.png')).read_bytes(),16)
            tex[key]=(k,w,h);extra.append(tag(36,w16(k)+b'\x05'+w16(w)+w16(h)+(ART/(key+'.z')).read_bytes()))
        return tex[key]
    # Propagate clip masks through their sprite dependencies. Never paint them.
    masks=set(ms)
    while True:
        n=len(masks)
        masks.update(k for k in rf if any(r[0] in masks for r in rf[k]))
        if len(masks)==n:break
    targets={};boost={}
    # Only the main menu list text. Keep the confirmation prompt, button
    # hints and pause menu independent. Both font sizes use this layout.
    title_text=set()
    if menu=='mainmenu_mainpanel':
        title_text={child for child,uses in rf.items()
                    if any(n=='Text_mc' and 'MainPanelListEntry' in sy.get(parent,'')
                           for parent,n,*_ in uses)}
        assert len(title_text)==2
    # Shared source sprites are used for control surfaces, measuring clips and masks.
    # Clone only passive single-shape clips at the named interactive placement.
    dictionary={u16(b):(t,b) for t,b,h in ts if t in (2,22,32,83,39)}
    clones={}
    def wide(ref,m):
        if not m or ref not in dictionary:return False
        x,y=m[:2]
        t,raw=dictionary[ref]
        if t==39:
            sub=list(tags(raw,4))
            if len(sub)!=3 or sub[0][0]!=26:return False
            r,nam,_,ma,co,mk,*_=obj(26,sub[0][1])
            if not ma or r not in dictionary:return False
            t,raw=dictionary[r]
            if t==39:return False
            x*=ma[0];y*=ma[1]
        x0,x1,y0,y1=rect(raw,2)[0]
        w,h=(x1-x0)*x/20,(y1-y0)*y/20
        return w>=95 and 16<=h<=142 and w>2*h
    def clone(ref,skin):
        if (ref,skin) in clones:return clones[ref,skin]
        if ref not in dictionary or ref in sy:return None
        t,bb=dictionary[ref]
        if t==39:
            sub=list(tags(bb,4))
            if len(sub)!=3 or sub[0][0]!=26 or sub[1][0]!=1 or sub[2][0]!=0:return None
            a,d,hd=sub[0]
            r,nam,depth,m,c,mask,j,e=obj(a,d)
            if not r or nam or mask or c or r not in dictionary or dictionary[r][0]==39:return None
            child=clone(r,skin)
            if not child:return None
            payload=bb[2:4]+tag(a,d[:3]+w16(child)+d[5:])+b''.join(h+v for _,v,h in sub[1:])
        else:
            box,fs,i=shape(t,bb)
            if len(bb)>98 or len(fs)!=1 or fs[0][0]!=0:return None
            _,start,end,_=fs[0]
            co=bb[start+1:start+4]
            if max(co)-min(co)>12 or max(co)<90 or (t>=32 and bb[start+4]<140):return None
            payload=bb[2:start]+image_fill(skin,texture(skin),box)+bb[end:]
        nn=reserve();extra.append(tag(t,w16(nn)+payload));clones[ref,skin]=nn
        return nn
    if layer:
        if menu in CRAFT:targets={k:(0,0,1,1,2) for k,v in sy.items() if 'MenuBackgroundCut_' in v}
        elif menu=='pausebackgroundassets':targets={6:(0,0,1,1,4)}
        elif menu=='powersmenu':targets={k:(0,0,1,1,10) for k,v in sy.items() if 'HologramBG_' in v}
        else:
            imgs={u16(b) for t,b,h in ts if t==36 and u16(b,3)==960 and u16(b,5) in (540,600)}
            for t,b,h in ts:
                if t not in (2,22,32,83):continue
                _,fs,i=shape(t,b)
                if not any(a>=64 and u16(b,j+1) in imgs for a,j,e,cs in fs):continue
                inner=rf[u16(b)][0][0];group=rf[inner][0][0]
                assert len(rf[inner])==4
                parent,n,d,m,_,_=rf[group][0]
                if menu in ('missionmenu','shipcrewmenu'):
                    o=(0,-55/.9,1,1/.9,9)
                elif menu in ('skillsmenu','spaceshipeditormenu'):o=(-960,-540,1,1,9)
                else:o=(0,0,1,1,9)
                targets[group]=o;boost[parent,d]=group
        assert len(targets)==1,(file,targets)
    for t,b,h in ts:
        old=b;k=u16(b) if len(b)>=2 else -1
        if t==82:
            b,nn=lettering.preserve_case(b)
            if nn:counts['case_calls']+=nn
        if t==37:
            b=fixtext(menu,b,ancestry(k,sy,rf))
            if lettering.markup(old)!=old and b!=old:counts['labels']+=1
            if b!=old:counts['fields']+=1
        if t in (2,22,32,83) and k not in masks:
            box,fs,i=shape(t,b);desc=ancestry(k,sy,rf)
            skin=material(menu,t,b,box,fs,desc)
            # Title surfaces use separate materials at each named placement.
            if skin:
                a,j,e,cs=fs[0];assert a==0
                b=b[:j]+image_fill(skin,texture(skin),box)+b[e:];counts['fills']+=1
            elif not re.search('Mask|ClickRect|Logo|HitArea|PreviewSceneRect|Tens_|SkillPatch|Placeholder|Catch|Flash|Fade',desc,re.I):
                data=bytearray(b)
                for typ,j,e,cols in fs:
                    for ci in cols:
                        if t>=32 and b[ci+3]==0:continue
                        raw=b[ci:ci+3];clr=color(raw,menu)
                        if typ and menu=='datamenu' and raw.hex()=='b3d1e0':clr=bytes.fromhex('f0be76')
                        if raw!=clr:data[ci:ci+3]=clr
                stroke(data,t,i,menu)
                b=bytes(data)
                if b!=old:counts['vectors']+=1
        if t==39 and k not in masks:
            stream=[];added=False;busy=set();slots={};frame=''
            cl=sy.get(k,'').split('.')[-1]
            main=menu in TITLES and 'MainPanelListEntry' in cl
            entry=('Entry' in cl or 'CategoryTab' in cl or 'TabButton' in cl or cl in ('FlightCheckTab','MyShipsTab'))
            selectable=any(a==43 and (b'select' in v.lower() or b'hover' in v.lower()) for a,v,_ in tags(b,4))
            for a,v,hd in tags(b,4):
                orig=v
                if a==43:frame=name(v,0)[0].lower()
                if a in (26,70,94):
                    ref,n,d,m,c,mask,j,e=obj(a,v);busy.add(d)
                    if ref:slots[d]=n
                    slot=slots.get(d,'')
                    new=tint(c,menu)
                    if k in title_text and n=='textField':
                        # PlaceObject3 FILTERLIST, one black one-pixel drop shadow.
                        # Remove it before the parent color transform can tint it.
                        shadow=bytes.fromhex('0100000000ff00000000000000000fc9000000000100800023')
                        assert a==70 and v[:2]==b'\x26\x01' and v.endswith(shadow)
                        assert v[e:-len(shadow)]==b'textField\0'
                        v=v[:1]+b'\0'+v[2:-len(shadow)]
                        counts['removed_label_shadows']+=1
                    if (k,d) in boost and c and c[0][:3]==(256,256,256) and 0<c[0][3]<=128 and (not ref or ref==boost[k,d]):
                        new=((256,256,256,round(c[0][3]*1.80)),c[1])
                    generic=(selectable and n in ('','BG1_mc','ItemButton_BG','ButtonBackground_mc','border')) or (menu=='missionmenu' and ref==6 and n in ('','Border_mc'))
                    if a==26 and ref and not mask and ((entry and n in ('Fill_mc','Border_mc','Highlight_mc','PEOFill_mc','PEOBorder_mc')) or (generic and wide(ref,m))):
                        skin=('idle' if 'Fill' in n else 'select') if main else ('band' if 'Fill' in n else 'choice')
                        r=clone(ref,skin)
                        if r:
                            v=v[:3]+w16(r)+v[5:];counts[skin+'_placements']+=1
                            slots[d]='*'+n
                            if c and 'Fill' in n:new=((256,256,256,245 if main else 192),c[1])
                        elif main:raise AssertionError((file,ref,n))
                    if c and slots.get(d,'').startswith('*') and c[0][:3]==(0,0,0) and max(c[1][:3])-min(c[1][:3])<5:
                        amount=256 if max(c[1][:3])>=145 else 158
                        new=((amount,amount,amount,c[0][3]),(0,0,0,c[1][3]))
                    if main and c and slot in ('Text_mc','NewContentNotification_mc'):
                        rgb=(255,237,202) if frame=='selected' else (201,164,124) if frame=='selecteddisabled' else (172,144,113)
                        if menu=='mainmenu_mainpanel' and slot=='Text_mc' and frame=='selected':
                            rgb=(246,199,144)  # champagne brass in Composite.hlsl
                            counts['inlaid_labels']+=1
                        new=((0,0,0,c[0][3]),rgb+(c[1][3],))
                    if menu=='dialoguemenu' and c and n=='Base_mc' and c[1][:3]==(183,183,183) and not mask:
                        # The animated wipe shares its black source square with a mask.
                        # Replace the fill only on the visible selection instance.
                        if a==26 and ref in dictionary and dictionary[ref][0]==39 and ref not in sy:
                            tt,clip=dictionary[ref]
                            subt=list(tags(clip,4))
                            if len(subt)==3 and subt[0][0]==26:
                                v0=subt[0][1];u=obj(26,v0)[0]
                                if u in dictionary and dictionary[u][0]==2:
                                    t0,sh=dictionary[u];box,fs,i=shape(t0,sh)
                                    if len(fs)==1 and fs[0][0]==0 and box[1]>6000:
                                        _,j0,e0,_=fs[0];pic=reserve();wrapper=reserve()
                                        extra.append(tag(2,w16(pic)+sh[2:j0]+image_fill('choice',texture('choice'),box)+sh[e0:]))
                                        extra.append(tag(39,w16(wrapper)+clip[2:4]+tag(26,v0[:3]+w16(pic)+v0[5:])+tag(1,b'')+tag(0,b'')))
                                        v=v[:3]+w16(wrapper)+v[5:];new=((256,256,256,c[0][3]),(0,0,0,0));counts['dialogue']+=1
                    if new!=c:
                        v=v[:j]+cxform(*new)+v[e:];counts['states']+=1
                if k in targets and a==1 and not added:
                    x,y,sx,sy1,dep=targets[k];pic=reserve();ref=texture(layer)
                    extra.append(image_shape(pic,layer,ref,38400,21600))
                    stream.append(placement(pic,dep,mat(sx,sy1,x*20,y*20)));added=True;counts['layer']+=1
                stream.append(hd+v if v==orig else tag(a,v))
            if k in targets:
                assert targets[k][-1] not in busy and added,(file,k,busy)
            b=b[:4]+b''.join(stream)
        if t not in (69,9,86,77,1000,41,65):
            out.extend(extra);extra.clear()
        out.append(h+b if b==old else tag(t,b))
    assert not layer or counts['layer']==1
    if title_text:assert counts['removed_label_shadows']==counts['inlaid_labels']==2
    if not counts:return None,{},{}
    body=head+b''.join(out)
    result=src[:4]+w32(8+len(body))+(zlib.compress(body,6) if src[:1]==b'C' else body)
    return result,dict(counts),tex
