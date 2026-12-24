"""Reads finished menus and asks, for every picture, whether each way the game may draw it is in its own pipeline list"""
import sys,os,collections; sys.path[:0]=['/work/core','/work/hl','/work/core/s1','/work/core/rev']
import pics
from safe import HUD3D,RINGS,stem,OURS,foreign
from movie import *
import drawable as DR
K=DR.K
def can(fill,tint,batch,mask,d3):
    s=DR.sid(fill,0x20|(8 if tint else 0)|(16 if d3 else 0),batch);return DR.key(s,1,0,0,5 if mask else 1,0) in K
TAB={(t,b,m,d):can(6,t,b,m,d) for t in(0,1) for b in(0,1,2) for m in(0,1) for d in(0,1)}
if __name__=='__main__':
    print('picture, tint/mode/mask/3D that the game cannot draw:',[(('tinted' if t else 'plain'),('one','batch','instanced')[b],'masked' if m else 'open','3D' if d else '2D') for (t,b,m,d),v in TAB.items() if not v])
    n=0;c=collections.Counter()
    for D in sys.argv[1:]:
        for f in sorted(os.listdir(D)):
            if not f.endswith(('.swf','.gfx')) or f.startswith('fonts'):continue
            M,out=pics.scan(D+'/'+f);mine=foreign(open(D+'/'+f,'rb').read());s=stem(f);d3=s in HUD3D;both=s=='buttonclips'
            gr={u16(b) for t,b,_ in M.ts if t==78};sub={}
            put={obj(a,v)[0]:obj(a,v)[4] for a,v,_h in M.ts if a in(26,70)}
            used={obj(a,v)[0] for t_,b_ in M.db.values() if t_==39 for a,v,_h in tags(b_,4) if a in(26,70)}|set(put)
            raw=b''.join(b for t,b,_h in M.ts if t in(56,76))
            for k,ids,fl,box,res in out:
                if k not in used:c['unused',f]+=1;continue                    # no menu places it
                if k in put:res=res+[([],not pics.ident(put[k]),False)]
                res=[r for r in res if r[0] or k in put]
                own=any(mine(i) for i in ids)
                if own and any(x in gr for r in res for x,*_ in r[0]):print('PICTURE UNDER A NINE-SLICE GRID',f,k);n+=1
                for path,tint,mask in res:
                    # a list or an outer menu may put a mask over anything in 2D, so ask for the masked case always
                    ways=[(tint,b,m,d) for b in(0,1,2) for d in((0,1) if both else(1,) if d3 else(0,)) for m in((mask,) if d else(0,1))]
                    bad=[w for w in ways if not TAB[tuple(map(int,w))]]
                    if bad:
                        c['ours' if own else 'game',f]+=1
                        if own:
                            n+=1
                            if n<25:print('CAN CRASH',f,'shape',k,'pic',ids,box,'tint' if tint else 'plain','masked' if mask else 'open','/'.join(str(x[1] or x[0]) for x in path)[:90])
        print(D,'shapes no menu places:',sum(v for (a,_),v in c.items() if a=='unused'));print(D,'pictures of ours that could crash:',n);print('   the game\'s own untinted pictures, left alone:',sum(v for (a,_),v in c.items() if a=='game'),'in',len({f for (a,f) in c if a=='game'}),'files')
