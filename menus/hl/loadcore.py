"""Core edition: the loading screen on the game's own movie. Same tray, dish and card; the game has no XP bar, clock or statistics here."""
import sys,re;sys.path[:0]=['/work/core/hl','/work/art']
import loading3 as G
from loading3 import *
CARD=(650,823,1158,118);TEXT=(676,1100);ROOM=334;ICON=(3.2,0.,.98)
def by_trait(text,name):
    """the game's listing has no method names, so go by the class member"""
    import textwrap
    L=text.split('\n');i=next(i for i,l in enumerate(L) if l.strip().startswith('trait method') and '"%s")'%name in l)
    s=next(j for j in range(i,len(L)) if L[j].strip()=='method');ind=len(L[s])-len(L[s].lstrip());e=next(j for j in range(s,len(L)) if L[j].strip()=='end ; method' and len(L[j])-len(L[j].lstrip())==ind)
    return textwrap.dedent('\n'.join(L[s:e+1]))+'\n'
class Ed(Edit):
    def __init__(s,text,name):s.name=name;s.t='\n'.join(l.strip() for l in by_trait(text,name).split('\n'));s.n=0
def script(path,out):
    b,A=PC.bodies(path);T=PC.export(path,'LoadingMenu','/work/ffdec/pc');E={}
    NS=re.search(r'Multiname\("LoadScreenText_tf",(\[[^\n]*\])\)',T).group(1);MN=lambda n:'Multiname("%s",%s)'%(n,NS)
    def m(n,full):E[n]=Ed(T,n);return E[n]
    # name and level start at the same place whatever the coin measures
    e=m('OnLoadingMenuDataUpdate','LoadingMenu/private/OnLoadingMenuDataUpdate');e.re(r'getlocal0\ngetproperty QName\(PackageNamespace\(""\),"LeftText_mc"\)\ngetproperty Multiname\("Player_Level_Icon"[^\n]*\ngetproperty Multiname\("width"[^\n]*\ngetlex [^\n]*LEVEL_ICON_START_WIDTH"\)\nsubtract\n','pushbyte 0\n',2)
    # the tip sits in the middle of the card, smaller if it is a long one
    tf='getlocal0\ngetproperty QName(PackageNamespace(""),"LeftText_mc")\ngetproperty '+MN('LoadScreenText_tf')+'\n'
    big=lambda n,size:[tf+'getproperty '+MN('textHeight'),num(CARD[3]-14),'ifngt fits%d'%n,tf+tf+'callproperty '+MN('getTextFormat')+', 0','dup','pushbyte %d'%size,'setproperty '+MN('size'),'callpropvoid '+MN('setTextFormat')+', 1','fits%d:'%n]
    nm='getlocal0\ngetproperty QName(PackageNamespace(""),"LeftText_mc")\ngetproperty '+MN('PlayerName_mc')+'\n';wide=nm+'getproperty '+MN('text_tf')+'\ngetproperty '+MN('textWidth')
    name=[nm+'pushbyte 1\nsetproperty '+MN(a) for a in('scaleX','scaleY')]+[wide,'pushshort %d'%ROOM,'ifngt short']+[nm+'pushshort %d\n'%ROOM+wide+'\ndivide\nsetproperty '+MN(a) for a in('scaleX','scaleY')]+['short:']
    tip=name+big(1,20)+big(2,17)+[tf.rstrip('\n'),num(ry(CY)-2),tf+'getproperty '+MN('textHeight'),'pushbyte 2','divide','subtract','setproperty '+MN('y'),'returnvoid']
    e=m('SetLoadingText','LoadingMenu/SetLoadingText');n0=e.t.count('returnvoid\n');assert n0==1,n0;e.re(r'returnvoid\n',lambda _:'\n'.join(tip)+'\n')
    ms=int(re.search(r'maxstack (\d+)',e.t).group(1));e.t=re.sub(r'maxstack \d+','maxstack %d'%max(ms,6),e.t)
    PC.replace(path,out,'LoadingMenu',[(b[('LoadingMenu',n)],e.t) for n,e in E.items()]);return sum(e.n for e in E.values())
def run(src,tmp='/work/core/_ls'):
    open(tmp+'0.swf','wb').write(src);n=script(tmp+'0.swf',tmp+'1.swf');hd,ts=unpack(open(tmp+'1.swf','rb').read());hd0,ts0=unpack(src)
    assert hd==hd0 and len(ts)==len(ts0) and all(a[:2]==b[:2] for a,b in zip(ts,ts0) if a[0]!=82)
    M=Movie(tmp+'0.swf');used={u16(b) for t,b,_ in ts if len(b)>1}|set(M.db);ids=(i for i in range(9100,60000) if i not in used)
    root=[k for k,(t,b) in M.db.items() if t==39 and b'LeftText_mc\0' in b and b'Gradient_mc\0' in b];assert len(root)==1;root=root[0]
    kid=lambda k:{o[1]:o for a,v,_ in tags(M.db[k][1],4) if a in(26,70) for o in[obj(a,v)] if o[1]}
    R=kid(root);left=R['LeftText_mc'][0];C=kid(left);new={};rep={}
    def pic(host,arr,box):
        r=lossless(next(ids),arr=arr);s=next(ids);new.setdefault(host,[]).extend([r[1],box_shape(s,r[0],*box)]);return s
    panel,pb=shadowed([(rd('ls_tray_core'),*TRAY[:2]),(rd('ls_dish'),*DISH[:2])]);panel=pic(left,panel,(rx(pb[0]),ry(pb[1]),pb[2],pb[3]))
    sp,sq=shadowed([(cut('panel',352,66,scale=SC),-176,-30)],m=22,sig=8);lab=L3.LIGHT;q=[M.db[left][1][:4]]
    spot={'PlayerName_mc':(rx(NAME_X+13.4),ry(847),lab),'PlayerLevel_mc':(rx(NAME_X+13.4),ry(890),None),'LoadScreenText_tf':(rx(TEXT[0]),ry(CARD[1]+4),None)};q.append(put(panel,2));seen=set()
    for a,v,h in tags(M.db[left][1],4):
        if a not in(26,70):q.append(h+v);continue
        o=obj(a,v)
        if not o[1]:continue                                                   # the game's divider line
        seen.add(o[1])
        if o[1] in spot:x,y,F_=spot[o[1]];q.append(put(o[0],4*o[2],o[1],x,y,F_=F_))
        elif o[1]=='Player_Level_Icon':q.append(put(o[0],4*o[2],o[1],rx(CX)+ICON[0]*ICON[2],ry(CY)+ICON[1]*ICON[2],ICON[2]))
        else:raise ValueError(o[1])
    assert seen==set(spot)|{'Player_Level_Icon'};rep[left]=b''.join(q)
    lv=C['PlayerLevel_mc'][0];rep[lv]=under(M,lv,[],F_=L3.LIGHT);bu=R['BuildingShaders_mc'][0];s=pic(bu,sp,sq);rep[bu]=under(M,bu,[put(s,1)])
    tf=C['LoadScreenText_tf'][0];rep[tf]=field(M.db[tf][1],(0,TEXT[1],-2,CARD[3]-6),23,(52,31,15));q=[M.db[root][1][:4]]
    for a,v,h in tags(M.db[root][1],4):
        o=obj(a,v) if a in(26,70) else None
        if o and o[1]=='Gradient_mc':q.append(put(o[0],o[2],o[1],o[3][4],o[3][5],cx=((256,256,256,140),(0,)*4)))
        elif o and o[1]=='Spinner_mc':q.append(put(o[0],o[2],o[1],SPIN[0],SPIN[1],1.0))
        else:q.append(h+v)
    rep[root]=b''.join(q);out=[]
    for t,b,h in ts:
        k=u16(b) if t in(2,22,32,83,39,37) else None
        if k in new:out+=new.pop(k)
        out.append(tag(t,rep[k]) if k in rep else h+b)
    assert not new
    from tint3 import pack
    return pack(src,hd,out),n
if __name__=='__main__':
    src=open(sys.argv[1],'rb').read();r,n=run(src);open(sys.argv[2],'wb').write(r);print(n,'script changes',len(src),'->',len(r))
