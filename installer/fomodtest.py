"""Checks an installer folder: the format's own rules, then whole installs compared with the finished trees"""
import sys,os,glob;sys.path[:0]=['/work/core']
import pyfomod;from lxml import etree
from diffed import C,M,norm,tree
import fomod as F
def xsd(W):
    s=etree.XMLSchema(etree.parse(os.path.join(os.path.dirname(pyfomod.__file__),'fomod.xsd')));d=etree.parse(W+'fomod/ModuleConfig.xml');print('format rules:','passed' if s.validate(d) else s.error_log);return d
PLUGIN=('.esp','.esm','.esl')
def holds(q,present,anyfile):
    """the conditions in q, answered as Mod Organizer 2 does: without use_any_file only plugins can be found"""
    return all((x.get('state')!='Missing')==(x.get('file').lower() in present and(anyfile or x.get('file').lower().endswith(PLUGIN))) for x in q.iter('fileDependency'))
def install(d,W,pick,present=(),anyfile=True):
    """pick(step, group, plugin, type) -> bool; returns {target: source}. Higher priority wins, then the later one."""
    out={};n=0;todo=[]
    def add(node):
        nonlocal n
        for f in node:
            src=f.get('source').replace('\\','/');dst=(f.get('destination') or '').replace('\\','/');assert os.path.isdir(W+src),src;n+=1;todo.append((int(f.get('priority') or 0),n,src,dst))
    add(d.find('requiredInstallFiles'))
    present={x.lower() for x in present}|{F.ALWAYS.lower()}
    for st in d.iter('installStep'):
        v=st.find('visible')
        if v is not None and not holds(v,present,anyfile):continue
        for g in st.iter('group'):
            c=0
            for p in g.iter('plugin'):
                t=p.find('typeDescriptor/type')
                if t is None:
                    t=p.find('typeDescriptor/dependencyType/defaultType')
                    for q in p.iter('pattern'):
                        if holds(q,present,anyfile):t=q.find('type');break
                t=t.get('name');im=p.find('image')
                if im is not None:assert os.path.isfile(W+im.get('path').replace('\\','/')),im.get('path')
                if t=='Required' or pick(st.get('name'),g.get('name'),p.get('name'),t):c+=1;add(p.find('files'))
            if g.get('type')=='SelectExactlyOne':assert c==1,(g.get('name'),c)
    for _,_,s,dst in sorted(todo):
        for k,v in tree(W+s).items():out[(dst+'/' if dst else '')+k]=v
    return out
def same(o,T,skip=lambda k:False):
    a={k for k in o if not k.startswith('Docs/')};b={k for k in T if not k.startswith('Docs/')}
    return dict(missing=sorted(b-a),extra=sorted(a-b),different=sorted(k for k in a&b if norm(o[k])!=norm(T[k])))
if __name__=='__main__':
    W='/work/core/fomod/';d=xsd(W);fs=[f for p in F.PATCH for f in p[5]];assert len(fs)==len(set(fs)),'two patches share a file'
    patch=lambda s:s.startswith('Patches');video=lambda p:p not in('Keep the current video','Compact rows','Dark leather')
    print('everything but patches, against the finished tree:',same(install(d,W,lambda s,g,p,t:video(p) and(not patch(s) or p=='Transporter')),C))
    r=install(d,W,lambda s,g,p,t:video(p));bad=[f for f in fs if norm(r[f])!=norm(F.source(next(p for p in F.PATCH if f in p[5]),f))];print('every patch on top:',len(r),'files, wrong copies:',bad)
    o=install(d,W,lambda s,g,p,t:p not in('Keep the current video','The game\'s rows','Light paper'));print('compact rows, wrong copies:',[f for f in F.ROWS if norm(o['Interface/'+f])!=norm(F.LOW+f)])
    print('dark pages, wrong copies:',[f for f in F.PAGES if norm(o['Interface/'+f])!=norm(F.NIGHT+f)])
    pr={p[6].lower() for p in F.PATCH if p[6]}|{'sfse\\plugins\\liftoff.dll','sfse\\plugins\\osfui.dll'}
    for a in(True,False):
        n=[];install(d,W,lambda s,g,p,t:t=='Recommended' and not n.append(p),pr,a);print('Mod Organizer 2, use_any_file %s, every mod there. Ticked by itself:'%('on' if a else 'off (as it comes)'),n)
        print('   the page about the setting is shown:',any(holds(x,{F.ALWAYS.lower()},a) for x in d.iter('visible')))
