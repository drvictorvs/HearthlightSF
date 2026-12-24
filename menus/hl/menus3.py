from parts3 import *
import re
GOLD=(246,205,130)
OLD=bytes.fromhex('00000000ff00000000000000000fc9000000000100800023')
# drop shadow turned to the upper left: the cut edge of the wood, not a second word
NEWF=bytes.fromhex('00'+'1a0a03ff'+'00000000'+'00000000')+w32(round(3.927*65536))+w32(round(.95*65536))+bytes.fromhex('e00023')
assert len(NEWF)==len(OLD)
def mul(c):return (tuple(min(256,round(256*a/b)) for a,b in zip(c,GOLD))+(256,),(0,0,0,0))
STATE={'unselected':(220,184,124),'selected':GOLD,'unselectedDisabled':(138,115,80),'selectedDisabled':(192,156,100)}
def entry(b,ref_swap={}):
    """list row: letters are tinted by multiplying, which leaves their shadow dark"""
    out=[b[:4]];fr='unselected';n=0
    for a,v,h in tags(b,4):
        if a==43:fr=name(v,0)[0]
        if a==26:
            r,nm,d,m,c,mask,s,e=obj(a,v)
            if r in ref_swap:v=v[:3]+w16(ref_swap[r])+v[5:];r=ref_swap[r]
            if nm=='Text_mc':depth=d
            if n>=0 and (nm=='Text_mc' or ('depth' in locals() and d==depth)):
                v=bytes([v[0]|8])+v[1:s]+cxform(*mul(STATE[fr]))+v[e:];n+=1
        out.append(tag(a,v) if a==26 else h+v)
    assert n==4,n;return b''.join(out)
def handler(rows):
    """rows: class name -> row art size; the first one uses the movie's own bitmaps, others get copies"""
    state={}
    def f(k,b,ts,sy):
        cl=sy.get(k,'').split('.')[-1]
        if OLD in b:return [tag(39,b[:4]+b''.join(tag(a,v.replace(OLD,NEWF)) if a==70 else h+v for a,v,h in tags(b,4)))]
        if cl in rows:
            sz=rows[cl];extra=[];sw={}
            if sz!=rows[list(rows)[0]]:
                used={u16(x) for t,x,_ in ts if len(x)>1};nid=max(7000,max(q for q in used if q<60000)+1);db={u16(x):x for t,x,_ in ts if t==39}
                for a,v,_ in tags(b,4):
                    if a==26:
                        r,nm,*_=obj(a,v)
                        if nm in('Fill_mc','Border_mc'):
                            assert not used&{nid,nid+1,nid+2};ref,raw=lossless(nid,F+f'row_{sz}_{int(nm=="Border_mc")}.png');extra+=[raw,box_shape(nid+1,ref,0,0,100,100),tag(39,w16(nid+2)+w16(1)+placement(nid+1,1)+tag(1,b'')+tag(0,b''))];sw[r]=nid+2;nid+=3
                assert len(sw)==2
            return extra+[tag(39,entry(b,sw))]
    return f
ROWS={'mainpanel':{'MainPanelListEntry':'std'},'mainpanel_lrg':{'MainPanelListEntry':'big'},'mainmenu_mainpanel':{'MainPanelListEntryLarge':'title','MainPanelListEntryStandard':'std'}}
for s,r in ROWS.items():B.TEXTMENUS[s]=handler(r)
def recolour(src):
    """base letter colour of the list rows"""
    hd,ts=unpack(src);sy,rf,ms=symbols(ts);tx=set()
    for t,b,_ in ts:
        if t==39 and ('MainPanelListEntry' in sy.get(u16(b),'')):
            for a,v,_ in tags(b,4):
                if a==26 and obj(a,v)[1]=='Text_mc':tx.add(obj(a,v)[0])
    fields={obj(a,v)[0] for t,b,_ in ts if t==39 and u16(b) in tx for a,v,_ in tags(b,4) if a in(26,70)}-{None};out=[]
    for t,b,h in ts:
        if t==37 and u16(b) in fields:i,_=txtpos(b);assert b[i:i+3].hex()=='ffecd0';b=b[:i]+bytes(GOLD)+b[i+3:];b,m=re.subn(rb'(?i)#ffecd0',b'#'+bytes(GOLD).hex().encode(),b);assert m==1,(m,b[-160:]);out.append(tag(37,b))
        else:out.append(h+b)
    return pack(src,hd,out),len(fields)
def menu(f):
    stem=f.rsplit('.',1)[0];sz=list(ROWS[stem].values())[0];B._enc.clear();ART3.update({'4ded8d87':rd(F+f'row_{sz}_0.png'),'24ea69f5':rd(F+f'row_{sz}_1.png')})
    r=convert(f);r,n=recolour(r);B._enc.clear();[ART3.pop(q) for q in('4ded8d87','24ea69f5')];log[f]['fields']=n;return r
if __name__=='__main__':
    for f in('mainpanel.swf','mainpanel_lrg.swf','mainmenu_mainpanel.swf'):
        r=menu(f);open(NEW+f,'wb').write(r);print(f,len(r),log[f])
