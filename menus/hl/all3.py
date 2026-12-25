from menus3 import *;import panels3 as P3,tabs3 as T3,tint3 as N3,hudbuild as HB,time,cards3 as C3,inlay3 as L3,icons3 as K3,meters3 as M3,loading3 as G3
PAGES='c2e47370 775a600d 0b3ede81 a7c1956a 39089707 9eeb6577 b48d1641 6dcb9a73 01f88aed 52e10643'.split()
t0=time.time();FR=frame();SH=inner_shadow()
for k in PAGES:
    p=glob.glob(TEX+k+'_*')[0];ART3[k]=np.clip(page(rd(p),FR,SH),0,255).round().astype(np.uint8)
L=lodge();L=np.clip(over(L,FR),0,255).round().astype(np.uint8);ART3['0cfe8032']=L;cv2.imwrite('/work/tmp/lodge_full.png',L)
ART3['d73cdb94']=rd(F+'m_survey.png')
for f in (sys.argv[1:] or os.listdir(NEW)):
    if os.path.exists(NEW+f):os.remove(NEW+f)
HB.refs.clear()
for s in('','_lrg'):
    f=f'playerhudcomponents{s}.gfx'
    if os.path.exists(LIVE+f):HB.rewrite_hud(LIVE+f,NEW+f)
tot={}
import traceback
ONLY=sys.argv[1:]
def one(f):
  global tot
  for f in [f]:
    if not f.endswith(('.swf','.gfx')) or f.startswith('fonts'):continue
    stem=f.rsplit('.',1)[0];src=open(LIVE+f,'rb').read()
    if stem in ROWS:r=menu(f)
    elif stem.startswith('playerhud'):
        # letters patch only, on top of the gauges
        r=open(NEW+f,'rb').read();hd,ts=unpack(r);out=[];n=0
        for t,b,h in ts:
            if t==82:
                A=avm.ABC(b);buf=bytearray(b)
                for m,p,l,st,ex in A.find('MinimalButton','UpdateColor'):
                    for i,j,nm in scancolor.hits(A,p,l):
                        if nm=='PCButtonInstance_mc':buf[i:j]=b'\x02'*(j-i);n+=1
                out.append(tag(82,bytes(buf)))
            else:out.append(h+b)
        r=pack(r,hd,out);log[f]={'letters':n,'gauges':1}
    else:r=convert(f)
    q,n=P3.reskin(r or src,f)
    if q is not None:r=q;log.setdefault(f,{})['panels']=n
    q,n=T3.apply(r or src,f)
    if q is not None:r=q;log.setdefault(f,{})['tabs']=n
    for nm,fn in(('untinted',N3.detint),('back',N3.back)):
        q,n=fn(r or src,f)
        if q is not None:r=q;log.setdefault(f,{})[nm]=n
    for nm,fn in(('headers',C3.headers),('scripts',C3.scripts)):
        q,n=fn(r or src,f)
        if q is not None:r=q;log.setdefault(f,{})[nm]=n
    q,st=L3.run(r or src,f)
    if q is not None:r=q;log.setdefault(f,{}).update({'inlay_'+k:v for k,v in st.items()})
    q,st=M3.run(r or src,f)
    if q is not None:r=q;log.setdefault(f,{}).update({'bar_'+k:v for k,v in st.items()})
    if stem.startswith('playerhudcomponents'):r,n=K3.run(r,f);log[f]['icons']=n
    if r is None:continue
    hh,tt=unpack(r);assert r[:4]==src[:4] and hh==unpack(src)[0];open(NEW+f,'wb').write(r)
for f in ONLY or sorted(os.listdir(LIVE)):
    try:one(f)
    except Exception as e:print('FAIL',f,repr(e)[:220]);traceback.print_exc(limit=-3)
json.dump(log,open('/work/core/log3.json','w'),indent=1)
print(len(os.listdir(NEW)),'files',sum(os.path.getsize(NEW+f) for f in os.listdir(NEW))//1048576,'MB','%.0fs'%(time.time()-t0))
S={}
for v in log.values():
    for a,b in v.items():S[a]=S.get(a,0)+b
print(S)
