import sys,importlib.util,struct;sys.path.insert(0,'/work/core/s1');from movie import *
sp=importlib.util.spec_from_file_location('avm','/work/core/hl/abc.py');avm=importlib.util.module_from_spec(sp);sp.loader.exec_module(avm)
U1={0x08,0x09,0x04,0x05,0x06,0x53,0x40,0x41,0x42,0x49,0x55,0x56,0x57,0x58,0x59,0x5a,0x5d,0x5e,0x60,0x61,0x62,0x63,0x65,0x66,0x68,0x6a,0x6c,0x6d,0x6e,0x6f,0x80,0x86,0x92,0x94,0xb2,0xc2,0xc3,0xf0,0xf1,0x2c,0x2d,0x2e,0x2f,0x31,0x25}
MN={0x66:'getprop',0x61:'setprop',0x68:'initprop',0x60:'getlex',0x5d:'findstrict',0x5e:'findprop',0x46:'callprop',0x4f:'callvoid',0x4a:'construct',0x80:'coerce',0x4c:'callproplex',0x6a:'delprop',0x04:'getsuper'}
def dis(A,p,l):
    b=A.b;i=p;out=[]
    def u():
        nonlocal i;n=k=0
        while True:
            v=b[i];i+=1;n|=(v&127)<<k;k+=7
            if v<128:return n
    while i<p+l:
        s=i;o=b[i];i+=1
        if o in(0x46,0x4f,0x4a,0x4c,0x45,0x4e):m=u();c=u();out.append((s-p,MN.get(o,hex(o)),A.mn[m][0],c))
        elif o==0x2c:out.append((s-p,'str',A.str[u()]))
        elif o==0x24:out.append((s-p,'byte',struct.unpack('b',b[i:i+1])[0]));i+=1
        elif o==0x25:out.append((s-p,'short',u()))
        elif 0x0c<=o<=0x1a or o==0x10:out.append((s-p,'jmp'+hex(o),int.from_bytes(b[i:i+3],'little',signed=True)+i+3-p));i+=3
        elif o in(0x43,0x44):u();u();out.append((s-p,hex(o)))
        elif o==0x32:u();u()
        elif o==0x1b:
            i+=3;c=u();i+=3*(c+1)
        elif o==0xef:i+=1;u();i+=1;u()
        elif o in U1:
            v=u();out.append((s-p,MN.get(o,hex(o)),A.mn[v][0] if o in MN else v))
        else:out.append((s-p,{0xd0:'this',0xd1:'L1',0xd2:'L2',0xd3:'L3',0x2a:'dup',0x48:'retv',0x47:'ret',0xa0:'+',0xa1:'-',0xa2:'*',0xa3:'/',0x26:'true',0x27:'false',0x20:'null',0x96:'not'}.get(o,hex(o))))
    return out
if __name__=='__main__':
    h,ts=unpack(open(sys.argv[1],'rb').read());pat=sys.argv[2:]
    for t,b,_ in ts:
        if t==82:
            A=avm.ABC(b)
            for m,(c,n) in A.methods.items():
                if m in A.body:
                    p,l,*_=A.body[m]
                    try:d=dis(A,p,l)
                    except Exception:continue
                    tx=' '.join(str(x[2]) for x in d if len(x)>2)
                    if all(q in tx for q in pat):print('==',c,n,l);l<900 and print(' '.join(':'.join(map(str,x[1:])) for x in d)[:2600])
