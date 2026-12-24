import sys;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1']
from swfdraw import Movie
from movie import *
def sh(M,k):
    t,b=M.db.get(k,(0,b''))
    if t in(2,22,32,83):
        box,fs,_=shape(t,b);return 'shape %s %s'%([round(x/20,1) for x in box],[(hex(a),u16(b,j+1) if a>=64 else b[j+1:j+5].hex()) for a,j,e,c in fs][:4])
    return {39:'clip',37:'text',0:'import/class'}.get(t,str(t))
def tl(M,k,ind=0,mx=2,maxf=9):
    inv={v:n for n,v in M.cls.items()};t,b=M.db[k];pad='  '*ind;fr=1;sub=[]
    print(pad+'[%d %s] frames %d'%(k,inv.get(k,''),u16(b,2)))
    for a,v,_ in tags(b,4):
        if a==43:print(pad+' f%d label %s'%(fr,v[:v.index(b"\0")].decode()))
        elif a==1:fr+=1
        elif a in(26,70) and fr<=maxf:
            o=obj(a,v);n=''
            if a==70 and v[1]&8:n='class '+v[4:v.index(b'\0',4)].decode()
            print(pad+' f%d d%d %s %s m=%s c=%s%s%s'%(fr,o[2],('%d %s'%(o[0],sh(M,o[0])+' '+inv.get(o[0],'')) if o[0] is not None else 'move'),(o[1] or '')+' '+n,tuple(round(x,3) for x in o[3]) if o[3] else None,o[4],' CLIP' if v[0]&64 else '',' F' if a==70 and v[1]&1 else ''))
            if o[0] is not None and o[0] not in sub:sub.append(o[0])
        elif a in(5,28) and fr<=maxf:print(pad+' f%d remove d%d'%(fr,u16(v,2) if a==5 else u16(v)))
    if mx>0:
        for s in sub:
            if s in M.db and M.db[s][0]==39:tl(M,s,ind+1,mx-1,maxf)
if __name__=='__main__':
    M=Movie(sys.argv[1]);k=sys.argv[2];tl(M,int(k) if k.isdigit() else M.cls[k],0,int(sys.argv[3]) if len(sys.argv)>3 else 0,int(sys.argv[4]) if len(sys.argv)>4 else 9)
