"""Lower rows for the mission log and the crew list, so that more of them fit: positions and sizes on the timelines, three calls in one script.
The lists put a row under the row before it by the height of its Border_mc, so nothing else has to know.
python3 compact.py mergedDir outDir. Run before resize.py: it cuts the row pictures for the new sizes."""
import sys,os,re,textwrap;sys.path[:0]=['/work/core','/work/core/hl','/work/hl','/work/core/s1']
from movie import *
from tools22 import mat
from rack import Mov
import pcode as P
from tint3 import pack
from meters3 import WriteBits,signed
FILES=('missionmenu.swf','missionmenu_lrg.swf','shipcrewmenu.swf','shipcrewmenu_lrg.swf')
def setmat(a,v,full,m):
    """the same placement with another matrix; m = scale x, scale y, x, y in units, or a function of the old one"""
    o=obj(a,v);assert o[3],'placement has no matrix of its own'
    i=3 if a==26 else 4
    if a==70 and(v[1]&8 or v[1]&16 and v[0]&2):i=v.index(b'\0',i)+1
    if v[0]&2:i+=2
    old,e=matrix(v,i);old=(old[0],old[1],o[3][4],o[3][5]);n=m(*old) if callable(m) else m;return tag(a,v[:i]+mat(n[0],n[1],round(n[2]*20),round(n[3]*20))+v[e:])
def field(b,x1=None,h=None,size=None,single=False):
    """a text field with a new right edge, height, lettering size, or one line only"""
    n=b[2]>>3;s=''.join(format(q,'08b') for q in b[2:20]);g=[int(s[5+k*n:5+k*n+n],2) for k in range(4)];g=[q-(1<<n) if q>>(n-1) else q for q in g];i=2+(5+4*n+7)//8
    if x1 is not None:g[1]=round(x1*20)
    if h is not None:g[3]=g[2]+round(h*20)
    w=WriteBits();w.group(*g);f1,f2=b[i],b[i+1];rest=b[i+2:]
    if single:f1&=~0x60
    j=0
    if f1&1:j+=2
    if f2&128:j=rest.index(b'\0',j)+1
    if size:
        old=u16(rest,j)//20;rest=rest[:j]+w16(round(size*20))+rest[j+2:];rest,c=re.subn(rb'size="%d"'%old,b'size="%d"'%size,rest);assert c==1 or not f2&2          # f2&2: the text carries its own markup, with the size in it
    return b[:2]+w.done()+bytes([f1,f2])+rest
def rows(H):return lambda x,y,tx,ty:(x,H/28.249,tx,ty)         # the plain bar is 28.249 units high at scale 1
def missions(M,lrg):
    H,O=(52.,38.) if lrg else (42.,34.);h,o_=(70.65,48.4) if lrg else (60.54,48.4);k=M.cls['MissionsListEntry'];names={}
    for a,v,_ in tags(M.db[k][1],4):
        if a in(26,70):
            q=obj(a,v)
            if q[1]:names[q[1]]=q[2]
    host={q[1]:q[0] for a,v,_ in tags(M.db[k][1],4) if a in(26,70) for q in[obj(a,v)] if q[0] is not None};mv,ov=host['MissionVisuals_mc'],host['ObjectiveVisuals_mc'];D={d:n for n,d in names.items()}
    def entry(fr,lab,a,v,full,o):
        if not o or not o[3]:return
        n=D.get(o[2]);R=H if lab=='Mission' else O
        if n=='Border_mc':return setmat(a,v,full,rows(R))
        if n=='LocationSpacer_mc':return setmat(a,v,full,lambda x,y,tx,ty:(x,R/28,tx,ty))
        if n is None and lab=='Divider':return setmat(a,v,full,lambda x,y,tx,ty:(x,y,tx,ty-(o_-O)/2))
        if n=='CollapseIcon_mc':        # turned by a quarter: keep the turn, move it
            i=v.index(b'\0',4)+1 if a==70 and v[1]&8 else(3 if a==26 else 4);i+=2 if v[0]&2 else 0;_,e=matrix(v,i);y=round((R/2+.4)*20);return tag(a,v[:i]+shifted(v[i:e],round(o[3][4]*20),y)+v[e:])
    M.sprite(k,entry)
    s=dict(label=.7,value=.85,ly=4.5,vy=23.,right=986.9,icon=1.15,name=12.6) if lrg else dict(label=.78,value=.89,ly=4.3,vy=19.4,right=973.9,icon=.85,name=10.7)
    def visuals(fr,lab,a,v,full,o):
        if not o or not o[3]:return
        n=o[1] or {q[2]:q[1] for x,y,_ in tags(M.db[mv][1],4) if x in(26,70) for q in[obj(x,y)] if q[1]}.get(o[2]);R=lambda z:s['right']-693.8*z
        return setmat(a,v,full,{None:lambda x,y,tx,ty:(x,H/28.249,tx,ty),'TextField_tf':(1,1,o[3][4],s['name']),'TimeRemaining_tf':(s['value'],s['value'],R(s['value']),s['vy']),'TimeRemainingLabel_tf':(s['label'],s['label'],R(s['label']),s['ly']),
            'FactionSymbols_mc':(s['icon'],s['icon'],o[3][4],H/2),'TrackIndicator_mc':lambda x,y,tx,ty:(x,H/60,tx,ty)}[n])
    M.sprite(mv,visuals)
    N={q[2]:q[1] for x,y,_ in tags(M.db[ov][1],4) if x in(26,70) for q in[obj(x,y)] if q[1]}
    def objective(fr,lab,a,v,full,o):
        if not o or not o[3]:return
        n=N.get(o[2])
        if n=='TextField_tf':return setmat(a,v,full,lambda x,y,tx,ty:(x,y,tx,ty-(48.2-O)/2))
        if n=='TrackIndicator_mc':z=.8 if not lrg else .9;return setmat(a,v,full,(z,z,24-15*z,O/2-15*z))
        return setmat(a,v,full,lambda x,y,tx,ty:(x,O/48.23,tx,ty))
    M.sprite(ov,objective)
def shifted(m,x,y):
    """a matrix record with only its move changed (twips)"""
    s=''.join(format(q,'08b') for q in m);i=0
    for _ in range(2):
        i+=1
        if s[i-1]=='1':i+=5+2*int(s[i:i+5],2)
    n=max(signed(x),signed(y));t=s[:i]+format(n,'05b')+format(x&(1<<n)-1,'0%db'%n)+format(y&(1<<n)-1,'0%db'%n);t+='0'*(-len(t)%8);return int(t,2).to_bytes(len(t)//8,'big')
def crew(M,lrg):
    k=M.cls['CrewListEntry'];at={}
    for a,v,_ in tags(M.db[k][1],4):
        if a in(26,70) and obj(a,v)[0] is not None:q=obj(a,v);at[q[2]]=(q[1] or None,q[0])
    who={n:c for n,c in at.values() if n};text=lambda c:next(obj(a,v)[0] for a,v,_ in tags(M.db[c][1],4) if a in(26,70))
    # row height, two storeys of it, the icon's square, its scale; where the texts and the skills go
    H,D,ix,iz,nx,new,ay,ly,sy=(84.,164.,12.,.85,92.,(1.333,1.333,556.,30.),4.5,45.5,14.) if lrg else (62.,62.,9.,.64,68.,(1,1,399.,22.),2.5,31.5,31-34.35)
    iy=(H-74.9*iz)/2;top=lambda lab:D if 'double' in lab else H
    def entry(fr,lab,a,v,full,o):
        if not o or not o[3]:return
        n,c=at[o[2]];S=top(lab)
        if n=='Border_mc':return setmat(a,v,full,lambda x,y,tx,ty:(x,H/515,tx,ty))
        if n=='BG1_mc':return setmat(a,v,full,lambda x,y,tx,ty:(x,S/H,tx,ty))
        if n is None and o[3][4]>300:return setmat(a,v,full,lambda x,y,tx,ty:(x,S/115,tx,ty))
        if n is None:return setmat(a,v,full,(iz,iz,ix,iy))
        if n=='Icon_mc':return setmat(a,v,full,lambda x,y,tx,ty:(iz,iz,ix+(tx-20.1)*iz,iy+(ty-20.1)*iz))
        if n=='New_mc':return setmat(a,v,full,new)
        if n=='NameAndAssignmentType_mc':return setmat(a,v,full,(1,1,nx,0))
        if n=='Assignment_mc':return setmat(a,v,full,lambda x,y,tx,ty:(x,y,tx,ay))
        if n=='Location_mc':return setmat(a,v,full,lambda x,y,tx,ty:(x,y,tx,ly))
        if n=='SkillHolder_mc':return setmat(a,v,full,lambda x,y,tx,ty:(x,y,tx,sy))
        raise SystemExit(('unknown part of a crew row',n))
    M.sprite(k,entry)
    M.sprite(who['BG1_mc'],lambda fr,lab,a,v,full,o:setmat(a,v,full,lambda x,y,tx,ty:(x,H/2.8,tx,ty)) if o else None)
    # one line for names, shrunk by the game when they are longer than their column
    w=new[2]-nx-10;name=text(who['NameAndAssignmentType_mc']);M.db[name][1]=field(M.db[name][1],x1=w,h=45 if lrg else 33,single=True);M.db[name][2]=None
    for c,x1,h in((who['Assignment_mc'],386 if lrg else 296,45 if lrg else 33),(who['Location_mc'],386 if lrg else 296,36 if lrg else 27)):t=text(c);M.db[t][1]=field(M.db[t][1],x1=x1,h=h,single=True);M.db[t][2]=None
    hold=who['SkillHolder_mc'];sk=next(obj(a,v)[0] for a,v,_ in tags(M.db[hold][1],4) if a in(26,70))
    if lrg:
        M.sprite(hold,lambda fr,lab,a,v,full,o:setmat(a,v,full,lambda x,y,tx,ty:(x,y,tx,ty if ty<100 else 28+80)) if o else None)
        M.sprite(sk,lambda fr,lab,a,v,full,o:setmat(a,v,full,lambda x,y,tx,ty:(x,y*.95,tx,ty*.95)) if o and o[2]==1 else setmat(a,v,full,lambda x,y,tx,ty:(x,y,tx,ty+1)) if o and o[3] and o[2]==12 else setmat(a,v,full,lambda x,y,tx,ty:(x,y,tx,ty-.6)) if o and o[3] and o[2]==2 else None)
    else:
        z=.76;x0,x1,mid=36,300,184                      # the whole skill at three quarters, its label wider and set larger to stay the size it was
        M.sprite(hold,lambda fr,lab,a,v,full,o:setmat(a,v,full,lambda x,y,tx,ty:(z,z,tx,ty)) if o else None)
        def skill(fr,lab,a,v,full,o):
            if not o:return
            if o[2]==1:sx=(x1-x0)/(180 if fr==1 else 308);sy_=72/(57 if fr==1 else 2.8);return setmat(a,v,full,(sx,sy_,x0-(45*sx if fr==1 else 0),-36+(28*sy_ if fr==1 else 0)))
            if o[3] and o[1]=='Rank_mc':return setmat(a,v,full,(1.2,1.2,mid,19.7))
            if o[3] and o[1]=='Name_mc':return setmat(a,v,full,(1,1,mid-111,-30.7))
        M.sprite(sk,skill);t=text(next(obj(a,v)[0] for a,v,_ in tags(M.db[sk][1],4) if a in(26,70) and obj(a,v)[1]=='Name_mc'));M.db[t][1]=field(M.db[t][1],x1=205.95,h=43,size=20);M.db[t][2]=None
def around(path,cls,word):
    """the text of the one method that holds a word"""
    L=P.export(path,cls,'/work/ffdec/cp').split('\n');i=next(i for i,l in enumerate(L) if word in l);s=next(j for j in range(i,0,-1) if L[j].strip()=='method');ind=len(L[s])-len(L[s].lstrip());e=next(j for j in range(i,len(L)) if L[j].strip()=='end ; method' and len(L[j])-len(L[j].lstrip())==ind)
    return textwrap.dedent('\n'.join(L[s:e+1]))+'\n'
def centred(path):
    """skill names stand in the middle of their space at both text sizes; the game does it for large text only"""
    m=around(path,'SkillClip','"setVerticalAlign"');n,c=re.subn(r'("LargeTextMode"\)\n\s*)iffalse \S+\n',r'\1pop\n',m);assert c==1;swap(path,'SkillClip',P.bodies(path)[0]['SkillClip','SetActive'],n)
def swap(path,cls,i,text):
    P.replace(path,path+'.t.swf',cls,[(i,text)]);x,y=open(path,'rb').read(),open(path+'.t.swf','rb').read();os.remove(path+'.t.swf');hd,ts=unpack(x);abc=next(q for t,q,_ in unpack(y)[1] if t==82)       # only the script comes from the tool
    open(path,'wb').write(pack(x,hd,[tag(82,abc) if t==82 else h+q for t,q,h in ts]))
def shrink(path):
    """the row asks for a kind of growing the game has no name for; ask for shrinking to fit instead"""
    m=around(path,'CrewListEntry','"TEXTAUTOSZ_FIT"');n,c=re.subn('"setVerticalAutoSize"','"setTextAutoSize"',m);n,d=re.subn('"TEXTAUTOSZ_FIT"','"TEXTAUTOSZ_SHRINK"',n);assert c==d==3,(c,d)
    swap(path,'CrewListEntry',P.bodies(path)[0]['CrewListEntry','<init>'],n)
if __name__=='__main__':
    A,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
    for f in FILES:
        M=Mov(A+'/'+f);lrg='_lrg' in f;(missions if f[0]=='m' else crew)(M,lrg);p=O+'/'+f;open(p,'wb').write(M.out())
        if f[0]=='s':shrink(p);centred(p)
        print(f,len(M.raw),'->',os.path.getsize(p))
