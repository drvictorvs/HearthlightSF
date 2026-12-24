from lib import *
import cv2
from skimage.measure import marching_cubes
D2='/work/fireside/'
def fmesh(name,V,F,mat,uv=None,smooth=True,attrs=None):
    """fast mesh from arrays; F is (n,3) or (n,4); uv per vertex"""
    V=np.asarray(V,'f4');F=np.asarray(F,'i4');k=F.shape[1];me=bpy.data.meshes.new(name);me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype='i4'))
    if uv is not None:l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',np.asarray(uv,'f4')[F.ravel()].ravel())
    for a,v in(attrs or {}).items():q=me.attributes.new(a,'FLOAT','POINT');q.data.foreach_set('value',np.asarray(v,'f4').ravel())
    me.materials.append(mat);me.polygons.foreach_set('use_smooth',np.full(len(F),smooth));me.update(calc_edges=True);me.validate();return link(bpy.data.objects.new(name,me))
def gridF(nu,nv,wrapu=False,flip=False):
    i,j=np.meshgrid(np.arange(nu if wrapu else nu-1),np.arange(nv-1),indexing='ij');a=i*nv+j;b=((i+1)%nu)*nv+j;F=np.stack([a,b,b+1,a+1],-1).reshape(-1,4);return F[:,::-1] if flip else F
def grid(name,P,mat,uv=None,wrapu=False,flip=False,attrs=None):
    nu,nv=P.shape[:2];return fmesh(name,P.reshape(-1,3),gridF(nu,nv,wrapu,flip),mat,None if uv is None else uv.reshape(-1,2),attrs=attrs)
def sdfmesh(name,f,lo,hi,res,mat,smooth=True):
    lo=np.array(lo,'f4');hi=np.array(hi,'f4');n=np.ceil((hi-lo)/res).astype(int)+1;ax=[lo[i]+res*np.arange(n[i]) for i in range(3)];X,Y,Z=np.meshgrid(*ax,indexing='ij');d=f(X.astype('f4'),Y.astype('f4'),Z.astype('f4'));v,F,_,_=marching_cubes(d,0);return fmesh(name,v*res+lo,F[:,::-1],mat,smooth=smooth)
smin=lambda a,b,k:np.minimum(a,b)-np.maximum(k-np.abs(a-b),0)**2/(4*k)
smax=lambda a,b,k:-smin(-a,-b,k)
def ellip(X,Y,Z,c,r):p=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2);q=np.sqrt(((X-c[0])/r[0]**2)**2+((Y-c[1])/r[1]**2)**2+((Z-c[2])/r[2]**2)**2);return p*(p-1)/np.maximum(q,1e-6)
def caps(X,Y,Z,a,b,ra,rb):
    a,b=np.array(a),np.array(b);d=b-a;t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d),0,1);return np.sqrt((X-a[0]-t*d[0])**2+(Y-a[1]-t*d[1])**2+(Z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
def rot(p,a):c,s=math.cos(a),math.sin(a);return c*p[0]-s*p[1],s*p[0]+c*p[1]
def nz3(P,sc,seed,o=4,ridged=False):
    """noise on many points, by smooth random sines (fast)"""
    r=np.random.default_rng(seed);P=np.asarray(P).reshape(-1,3)*sc;v=np.zeros(len(P));a=1
    for k in range(o):
        w=np.zeros(len(P))
        for _ in range(7):d=r.normal(size=3);w+=np.sin(P@d*(2**k)*1.1+r.uniform(0,6.28))
        w/=2.6;v+=a*((1-2*np.abs(np.tanh(w))) if ridged else w);a*=.5
    return v
def place(objs,M):
    for o in objs:o.matrix_world=M@o.matrix_world
    return objs
class Rec:
    """collects every object made inside, so a whole prop can be moved at once"""
    def __enter__(s):s.a=set(bpy.data.objects);return s
    def __exit__(s,*e):C.view_layer.update();s.o=[o for o in bpy.data.objects if o not in s.a]
# ------------------------------------------------ materials
_wood=wood
def wood(name,mul,sat,val,rough,bump,coat,var,ct=1.9,fine=.30,**k):
    """the first room's wood with a stronger figure: contrast in the photo and fine dark pores along the grain"""
    m=_wood(name,mul,sat,val,rough,bump,coat,var,**k);t=m.node_tree;L=t.links;hs=next(n for n in t.nodes if n.type=='HUE_SAT');l=hs.inputs['Color'].links[0];src=l.from_socket;im=l.from_node;uv=im.inputs[0].links[0].from_socket
    bw=nd(t,'ShaderNodeRGBToBW');L.new(src,bw.inputs[0]);g=nd(t,'ShaderNodeMath',operation='POWER');g.inputs[1].default_value=ct;dv=nd(t,'ShaderNodeMath',operation='MULTIPLY');dv.inputs[1].default_value=1/.0575;L.new(bw.outputs[0],dv.inputs[0]);L.new(dv.outputs[0],g.inputs[0]);k_=1.0;mu=nd(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');mu.inputs[0].default_value=1;L.new(g.outputs[0],mu.inputs[6])
    mp=nd(t,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(3,150,1);L.new(uv,mp.inputs[0]);n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=5;n.inputs['Roughness'].default_value=.62;L.new(mp.outputs[0],n.inputs[0]);mp2=nd(t,'ShaderNodeMapping');mp2.inputs['Scale'].default_value=(.8,13,1);L.new(uv,mp2.inputs[0]);n2=nd(t,'ShaderNodeTexNoise');n2.inputs['Scale'].default_value=1;n2.inputs['Detail'].default_value=4;n2.inputs['Distortion'].default_value=.7;L.new(mp2.outputs[0],n2.inputs[0])
    a=nd(t,'ShaderNodeMapRange');a.inputs['From Min'].default_value=.30;a.inputs['From Max'].default_value=.62;a.inputs['To Min'].default_value=1-1.6*fine;a.inputs['To Max'].default_value=1+.5*fine;L.new(n.outputs[0],a.inputs[0]);b=nd(t,'ShaderNodeMapRange');b.inputs['From Min'].default_value=.3;b.inputs['From Max'].default_value=.7;b.inputs['To Min'].default_value=(1-1.1*fine)*k_;b.inputs['To Max'].default_value=(1+1.1*fine)*k_;L.new(n2.outputs[0],b.inputs[0]);c=nd(t,'ShaderNodeMath',operation='MULTIPLY');L.new(a.outputs[0],c.inputs[0]);L.new(b.outputs[0],c.inputs[1]);L.new(c.outputs[0],mu.inputs[7]);L.new(mu.outputs[2],hs.inputs['Color']);return m
T3='/work/fireside/tx/'
def crease(P,sc,w,seed,cover=.0):
    """long thin wandering lines: where a smooth noise passes through zero. broken up by a second, slower noise"""
    P=np.asarray(P);sh=P.shape[:-1];Q=P.reshape(-1,3)*np.array(sc);n=nz3(Q,1.0,seed,3);m=nz3(Q*.23+5,1.0,seed+50,2);return (np.exp(-(n/w)**2)*np.clip(m*1.1+.35+cover,0,1)).reshape(sh)
def leather():
    m,t,p=nt('leather');L=t.links;tc=nd(t,'ShaderNodeTexCoord');at=nd(t,'ShaderNodeAttribute',attribute_name='h');ac=nd(t,'ShaderNodeAttribute',attribute_name='cr')
    def N(sc,d,r=.6,s=(1,1,1),dist=0):
        mp=nd(t,'ShaderNodeMapping');mp.inputs['Scale'].default_value=s;L.new(tc.outputs['Object'],mp.inputs[0]);n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r;n.inputs['Distortion'].default_value=dist;L.new(mp.outputs[0],n.inputs[0]);return n.outputs[0]
    def mt(op,a,b,c=None):
        q=nd(t,'ShaderNodeMath',operation=op)
        for k,v in enumerate((a,b,c)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[k].default_value=v
            else:L.new(v,q.inputs[k])
        return q.outputs[0]
    def mr(i,a,b,c,d):q=nd(t,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');q.inputs[1].default_value=a;q.inputs[2].default_value=b;q.inputs[3].default_value=c;q.inputs[4].default_value=d;L.new(i,q.inputs[0]);return q.outputs[0]
    def line(sc,w,mask_sc,s=(1,1,1)): # hair-thin creases between the big ones
        n=N(sc,2.5,.5,s,.9);d=mt('ABSOLUTE',mt('SUBTRACT',n,.5),0);k=mr(d,0,w,1,0);return mt('MULTIPLY',k,mr(N(mask_sc,2),.46,.62,0,1))
    im=nd(t,'ShaderNodeTexImage',image=img(T3+'grain.png','Non-Color'),projection='BOX',projection_blend=.25);mp=nd(t,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(5.2,5.2,5.2);L.new(tc.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],im.inputs[0]);g=im.outputs[0]
    fine=line(9,.010,4,(1,1,2.6));C=mt('MINIMUM',mt('ADD',ac.outputs['Fac'],mt('MULTIPLY',fine,.14)),1.0)
    # wear: high places rubbed light, creases and hollows dark
    W=mt('ADD',mt('MULTIPLY',at.outputs['Fac'],.80),mt('MULTIPLY',mt('SUBTRACT',N(6.5,9,.68),.5),1.25));W=mt('ADD',W,mt('MULTIPLY',mt('SUBTRACT',N(38,7,.72),.5),.75));W=mt('SUBTRACT',W,mt('MULTIPLY',C,.62));W=mt('ADD',W,mt('MULTIPLY',mt('SUBTRACT',g,.5),.42))
    r=nd(t,'ShaderNodeValToRGB');e=r.color_ramp;e.elements[0].position=.04;e.elements[0].color=(.0085,.0022,.0012,1);e.elements[1].position=1;e.elements[1].color=(.38,.165,.070,1)
    for q,c in((.22,(.034,.0062,.0027)),(.42,(.098,.0185,.0070)),(.60,(.180,.040,.0140)),(.80,(.285,.088,.031))):x=e.elements.new(q);x.color=(*c,1)
    L.new(W,r.inputs[0]);L.new(r.outputs[0],p.inputs['Base Color']);ro=mt('ADD',mr(W,.2,.9,.36,.21),mt('MULTIPLY',mt('SUBTRACT',.5,g),.30));ro=mt('ADD',ro,mt('MULTIPLY',C,.18));L.new(ro,p.inputs['Roughness'])
    ch=None
    for h,di,st in((mt('MULTIPLY',C,-1),.0030,.75),(N(15,8,.62,(1,1,1.0),.8),.0085,.50),(N(70,5,.6),.0014,.30),(g,.0011,.16)):
        b=nd(t,'ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=di;L.new(h,b.inputs['Height'])
        if ch:L.new(ch.outputs[0],b.inputs['Normal'])
        ch=b
    L.new(ch.outputs[0],p.inputs['Coat Normal'])
    pr=None
    for h,di,st in((mt('MULTIPLY',C,-1),.0030,.55),(N(15,8,.62,(1,1,1.0),.8),.0065,.34),(g,.0011,.55)):
        b=nd(t,'ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=di;L.new(h,b.inputs['Height'])
        if pr:L.new(pr.outputs[0],b.inputs['Normal'])
        pr=b
    L.new(pr.outputs[0],p.inputs['Normal']);L.new(mr(W,.15,.75,.30,.95),p.inputs['Coat Weight']);L.new(mt('ADD',mr(W,.2,.9,.22,.10),mt('MULTIPLY',mt('SUBTRACT',N(26,6),.5),.18)),p.inputs['Coat Roughness']);p.inputs['Coat IOR'].default_value=1.55;p.inputs['Specular IOR Level'].default_value=.13;p.inputs['Specular Tint'].default_value=(1,.70,.48,1);return m
def oldbrass(name='obrass',dark=.45,rough=(.16,.34),tint=(.82,.60,.26),ticks=0,pat=.5,bs=.30):
    """pat: how much of the surface is still tarnished"""
    m,t,p=nt(name);L=t.links;tc=nd(t,'ShaderNodeTexCoord');g=nd(t,'ShaderNodeNewGeometry')
    def N(sc,d,r=.6,s=(1,1,1)):
        mp=nd(t,'ShaderNodeMapping');mp.inputs['Scale'].default_value=s;L.new(tc.outputs['Object'],mp.inputs[0]);n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r;L.new(mp.outputs[0],n.inputs[0]);return n.outputs[0]
    def mt(op,a,b,c=None):
        q=nd(t,'ShaderNodeMath',operation=op)
        for k,v in enumerate((a,b,c)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[k].default_value=v
            else:L.new(v,q.inputs[k])
        return q.outputs[0]
    def mr(i,a,b,c,d):q=nd(t,'ShaderNodeMapRange');q.inputs[1].default_value=a;q.inputs[2].default_value=b;q.inputs[3].default_value=c;q.inputs[4].default_value=d;L.new(i,q.inputs[0]);return q.outputs[0]
    pt=mr(g.outputs['Pointiness'],.44,.56,0,1);n1=N(17,9,.68);n2=N(95,7,.7);ao=nd(t,'ShaderNodeAmbientOcclusion',samples=6);ao.inputs['Distance'].default_value=.035;occ=mr(ao.outputs['AO'],.25,.95,0,1)
    k=mt('ADD',mt('MULTIPLY',mt('SUBTRACT',n1,.5),2.1),mt('MULTIPLY',mt('SUBTRACT',n2,.5),1.1));k=mt('ADD',k,mt('MULTIPLY',mt('SUBTRACT',pt,.5),2.0));k=mt('ADD',k,mt('MULTIPLY',mt('SUBTRACT',occ,.75),1.3));k=mt('ADD',k,1-pat)
    r=nd(t,'ShaderNodeValToRGB');e=r.color_ramp;e.elements[0].position=.0;e.elements[0].color=(tint[0]*.055,tint[1]*.045,tint[2]*.045,1);e.elements[1].position=1;e.elements[1].color=(*[min(1,c*1.10) for c in tint],1)
    for q,f in((.30,(.22,.18,.13)),(.58,(.62,.56,.47))):x=e.elements.new(q);x.color=(*[c*z for c,z in zip(tint,f)],1)
    L.new(k,r.inputs[0]);col_=r.outputs[0];hb=mt('ADD',mt('MULTIPLY',n1,.6),mt('MULTIPLY',n2,.4))
    if ticks: # engraved scale: fine marks, a longer one every fifth, and two lines round the edge
        uv=nd(t,'ShaderNodeTexCoord');se=nd(t,'ShaderNodeSeparateXYZ');L.new(uv.outputs['UV'],se.inputs[0])
        def mark(n,w,hh):f=mt('ABSOLUTE',mt('SUBTRACT',mt('FRACT',mt('MULTIPLY',se.outputs[0],n),0),.5),0);return mt('MULTIPLY',mt('LESS_THAN',f,w),mt('LESS_THAN',mt('ABSOLUTE',mt('SUBTRACT',mt('FRACT',mt('MULTIPLY',se.outputs[1],2),0),.25),0),hh))
        E=mt('MAXIMUM',mark(ticks*3,.15,.10),mark(ticks*.6,.045,.19));mx=nd(t,'ShaderNodeMix',data_type='RGBA');L.new(mt('MULTIPLY',E,.92),mx.inputs[0]);L.new(col_,mx.inputs[6]);mx.inputs[7].default_value=(.012,.007,.003,1);col_=mx.outputs[2];hb=mt('SUBTRACT',hb,mt('MULTIPLY',E,1.2))
    L.new(col_,p.inputs['Base Color']);L.new(mr(k,.05,.85,rough[1]+.16,rough[0]),p.inputs['Roughness']);p.inputs['Metallic'].default_value=1;bu=nd(t,'ShaderNodeBump');bu.inputs['Strength'].default_value=bs;bu.inputs['Distance'].default_value=.0012;L.new(hb,bu.inputs['Height']);L.new(bu.outputs[0],p.inputs['Normal']);return m
def texmat(name,f,rough=.6,bump=None,bs=.4,bd=.002,val=1,sat=1,coat=0,sheen=0,spec=.5,mul=(1,1,1)):
    m,t,p=nt(name);im=nd(t,'ShaderNodeTexImage',image=img(D2+f),interpolation='Cubic');hs=nd(t,'ShaderNodeHueSaturation');hs.inputs['Value'].default_value=val;hs.inputs['Saturation'].default_value=sat;t.links.new(im.outputs[0],hs.inputs['Color']);mx=nd(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');mx.inputs[0].default_value=1;mx.inputs[7].default_value=(*mul,1);t.links.new(hs.outputs[0],mx.inputs[6]);t.links.new(mx.outputs[2],p.inputs['Base Color']);p.inputs['Roughness'].default_value=rough;p.inputs['Coat Weight'].default_value=coat;p.inputs['Sheen Weight'].default_value=sheen;p.inputs['Specular IOR Level'].default_value=spec
    if bump:ib=nd(t,'ShaderNodeTexImage',image=img(D2+bump,'Non-Color'));bu=nd(t,'ShaderNodeBump');bu.inputs['Strength'].default_value=bs;bu.inputs['Distance'].default_value=bd;t.links.new(ib.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],p.inputs['Normal'])
    return m
M={}
def mats():
    M.update(leather=leather(),br=oldbrass(pat=.52),brT=oldbrass('obrassT',ticks=60,pat=.40),brD=oldbrass('obrassD',rough=(.26,.44),tint=(.62,.40,.15),pat=.75),brG=oldbrass('obrassG',rough=(.10,.24),tint=(.93,.68,.28),pat=.24,bs=.07),brP=oldbrass('obrassP',rough=(.15,.34),tint=(.72,.47,.18),pat=.58),brM=oldbrass('obrassM',rough=(.16,.32),tint=(.80,.56,.22),ticks=60,pat=.72),brB=oldbrass('obrassB',rough=(.20,.38),tint=(.84,.57,.22),pat=.46),brGT=oldbrass('obrassGT',rough=(.12,.26),tint=(.93,.68,.28),ticks=36,pat=.24,bs=.07),
      walnut=wood('walnutR',(.105,.046,.023),1.0,1,(.24,.46),.20,.45,.22,ct=1.9,fine=.42),walnutD=wood('walnutRD',(.066,.029,.0145),1.0,1,(.26,.48),.20,.4,.2,ct=1.9,fine=.42),tabletop=wood('tabletop',(.140,.058,.0275),1.0,1,(.20,.40),.16,.55,.20,ct=1.9,fine=.34),floor=wood('floorR',(.078,.034,.0180),.95,1,(.17,.36),.22,.22,.50,ct=2.2,fine=.42),
      black=flat('black',(.012,.012,.013),.30),glaze=flat('glaze',(.011,.011,.013),.24,Coat_Weight=.5),coffee=flat('coffee',(.022,.008,.003),.05))
    return M
# ------------------------------------------------ the chair
def chair():
    with Rec() as r_:
        L=M['leather']
        # back: a profile rolled over at the top, buttoned
        nu,nv=760,940;u=np.linspace(-1,1,nu)
        P0=[];y0,z0=.175,.36;y1,z1=.285,.815;R=.082
        for t in np.linspace(0,1,60)[:-1]:P0.append((y0+(y1-y0)*t-.028*math.sin(math.pi*t),z0+(z1-z0)*t))
        a0=math.atan2(z1-z0,y1-y0);cy,cz=y1+R*math.sin(a0),z1-R*math.cos(a0)
        for t in np.linspace(0,1,70):a=(math.pi/2+a0)-t*math.radians(222);P0.append((cy+R*math.cos(a),cz+R*math.sin(a)))
        ye,ze=P0[-1];P0+=[(ye-.012+.03*t,ze-(ze-.10)*t) for t in np.linspace(.03,1,50)]
        P0=np.array(P0);s=np.r_[0,np.cumsum(np.hypot(*np.diff(P0,axis=0).T))];sv=np.linspace(0,s[-1],nv);py=np.interp(sv,s,P0[:,0]);pz=np.interp(sv,s,P0[:,1]);ty,tz=np.gradient(py),np.gradient(pz);k=np.hypot(ty,tz);ny,nz_=-tz/k,ty/k
        HW=.445;U,S=np.meshgrid(u*HW,sv,indexing='ij')
        pu,pv=.170,.126;s0=.070;q=(S-s0)/pv;top=3 # rows of buttons at q=0..3 staggered
        a=U/pu+q/2;b=U/pu-q/2;f=lambda x:np.abs(np.sin(np.pi*x))
        dia=(np.maximum(f(a)*f(b),0))**.36;pleat=lambda row:np.maximum(f(U/pu+row/2),0)**.42
        sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));w1=sm((q-top)/.16+.0);w0=sm((-q)/.16);H=dia*(1-w1)*(1-w0)+w1*pleat(top)*1.0+w0*pleat(0)
        nb=np.zeros_like(H);BT=[]
        for row in range(0,top+1):
            for kx in range(-4,5):
                x=(kx+(row%2)*.5)*pu
                if abs(x)<HW-.045:d2=((U-x)/.020)**2+((S-s0-row*pv)/.020)**2;nb=np.maximum(nb,np.exp(-d2));BT.append((x,s0+row*pv))
        roll=sm((S-s0-3*pv-.01)/.13);amp=.048*(1-roll)+.006*roll;edge=sm((HW-np.abs(U))/.05);fade=sm(S/.05);wr=nz3(np.stack([U*1.0,S*1.6,0*U],-1),16,3,4).reshape(U.shape)
        disp=((H-.55)*amp*edge*fade-nb*.020*(1-roll)+.0022*wr*(.4+.6*H)+(1-edge)*-.012)
        ar=1-.075*np.abs(U/HW)**3.2;bow=-.075*np.abs(U/HW)**2.6*np.clip((pz-.30)/.4,0,1)
        Y=py+bow+ny*disp;Zz=(z0+(pz-z0)*np.where(pz>z0,ar,1))+nz_*disp;X=U*(1+.02*np.clip((pz-.4)/.5,0,1))
        rgb=np.random.default_rng(5);CR=np.zeros_like(H)
        for (bx,bs) in BT:
            i0,i1=np.searchsorted(u*HW,[bx-.10,bx+.10]);j0,j1=np.searchsorted(sv,[bs-.10,bs+.10]);dx=U[i0:i1,j0:j1]-bx;ds=S[i0:i1,j0:j1]-bs;rr=np.hypot(dx,ds);th=np.arctan2(ds,dx);q=0
            for k in range(11):a_=2*math.pi*(k+rgb.uniform(-.3,.3))/11;ln=rgb.uniform(.018,.050);dth=np.angle(np.exp(1j*(th-a_-.9*rgb.uniform(-1,1)*rr/.05)));q=q+rgb.uniform(.4,1)*np.exp(-(rr*np.sin(dth)/(.0011+.016*rr))**2)*(np.cos(dth)>0)*np.exp(-(rr/ln)**1.6)*np.clip((rr-.007)/.006,0,1)
            CR[i0:i1,j0:j1]=np.maximum(CR[i0:i1,j0:j1],np.clip(q,0,1))
        PS=np.stack([U,S,0*U],-1);cw=crease(PS,(15,5,1),.035,61,-.1)*.5+crease(PS,(9,22,1),.035,63,-.2)*.35;CR=np.clip(CR+cw*np.clip(H*1.3,0,1),0,1);dc=-.0021*CR;Y=Y+ny*dc;Zz=Zz+nz_*dc
        att=.16+.78*np.clip(H,0,1)**1.25*(1-roll)+roll*(.66)-.5*nb+.12*wr
        grid('back',np.stack([X,Y,Zz],-1),L,flip=True,attrs={'h':att,'cr':CR})
        for (bx,bs) in BT:
            j=int(np.argmin(np.abs(sv-bs)));i=int(np.argmin(np.abs(u*HW-bx)));c=Vector((X[i,j],Y[i,j]+.001,Zz[i,j]));n=Vector((0,ny[j],nz_[j]));o=lathe('btn',[(0,.0075),(.005,.0068),(.0095,.0035),(.0108,-.002),(.010,-.006)],L,(0,0,0),20,Matrix.Translation(c)@n.to_track_quat('Z','Y').to_matrix().to_4x4());o.modifiers.clear()
        def welt(P,r=.0050):
            P=np.asarray(P);q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];n_=max(8,int(q[-1]/.006));P=np.stack([np.interp(np.linspace(0,q[-1],n_),q,P[:,d]) for d in range(3)],1);o=tube('welt',P,r,L,12);a_=o.data.attributes.new('h','FLOAT','POINT');a_.data.foreach_set('value',np.full(len(o.data.vertices),.80,'f4'));return o
        for sg in(-1,1):
            i=0 if sg<0 else -1;pts=np.stack([X[i],Y[i],Zz[i]],1);j=pts[::6];c=j.mean(0);V=[tuple(c+np.array([sg*.012,0,0]))]+[tuple(p) for p in j]+[tuple(c+(p-c)*.93+np.array([sg*.012,0,0])) for p in j];n=len(j);F=[[1+n+a_,1+n+a_+1,0] for a_ in range(n-1)]+[[1+a_,2+a_,2+n+a_,1+n+a_] for a_ in range(n-1)];mesh('bside',V,F,mat=L,smooth=True)
            m_=j[(j[:,2]>.42)];welt(m_+np.array([sg*.004,0,0]),.0052)
        # arms: rolled outwards
        AR=.080;xi,zi=.350,.36;zc=.575;xc=xi+AR+.004;prof=[(xi,z) for z in np.linspace(.102,zc,48)[:-1]]
        prof+=[(xc+AR*math.cos(a),zc+AR*math.sin(a)) for a in np.linspace(math.pi,-math.radians(48),70)];xe,ze=prof[-1];prof+=[(xe-.030*min(1,t*6),ze-(ze-.10)*t) for t in np.linspace(.02,1,40)]
        prof=np.array(prof);s=np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))];na=560;sa=np.linspace(0,s[-1],na);ax_=np.interp(sa,s,prof[:,0]);az=np.interp(sa,s,prof[:,1]);tx,tz=np.gradient(ax_),np.gradient(az);k=np.hypot(tx,tz);nx,nzz=-tz/k,tx/k
        yf,yb=-.415,.27;Ya=np.linspace(yf,yb,460);SS,YY=np.meshgrid(sa,Ya,indexing='ij')
        for sg in(-1,1):
            w=nz3(np.stack([SS*2.2,YY*5+sg*3,0*SS+sg],-1),9,11+sg,4).reshape(SS.shape);cr=np.zeros_like(SS)
            for (yc,amp,ph) in((-.27,.0065,.3),(-.12,.0055,1.4),(-.02,.008,.8),(.09,.007,2.2),(.17,.0085,0)):cr-=amp*np.exp(-((YY-yc-.012*np.sin(SS*9+ph))/.0085)**2)
            PS=np.stack([SS,YY+sg*2,0*SS],-1);CR=np.clip(crease(PS,(5,26,1),.045,71+sg,-.05)*.55,0,1);top_=np.exp(-((SS-sa[na//2]*.92)/.19)**2);CR=np.clip(CR*(.45+.75*top_),0,1);d=-.0019*CR+.0035*w+cr*top_+.006*np.sin(np.pi*np.clip((YY-yf)/(yb-yf),0,1));XX=(ax_[:,None]+nx[:,None]*d);ZZ=(az[:,None]+nzz[:,None]*d)-.018*np.clip((YY+.1)/.4,0,1)*np.clip((az[:,None]-.35)/.3,0,1)
            grid('arm',np.stack([sg*XX,YY,ZZ],-1),L,flip=(sg>0),attrs={'h':.40+.13*w+cr*16*top_+.30*top_,'cr':CR})
            # front panel following the roll
            j=np.stack([sg*ax_,np.full(na,yf),az],1)[::7];c=np.array([sg*(xi+.075),yf,.38]);n=len(j)
            def ins(k,yy):
                q=j.copy();n2=np.stack([sg*nx,0*nx,nzz],1)[::7];q=q-n2*k;q[:,1]=yy;return q
            R0,R1,R2,R3=ins(0,yf),ins(-.004,yf-.010),ins(.010,yf-.016),ins(.017,yf-.012);V=[tuple(p) for a_ in(R0,R1,R2,R3) for p in a_];F=[[a_*n+i,a_*n+i+1,(a_+1)*n+i+1,(a_+1)*n+i] for a_ in range(3) for i in range(n-1)];m0=len(V);h=n//2
            F+=[[3*n+i,3*n+i+1,3*n+n-2-i,3*n+n-1-i] for i in range(h-1)];o=mesh('apan',V,F,mat=L,smooth=True);welt(ins(.0035,yf-.0135)[1:-1],.0056);welt(ins(.030,yf-.0125)[2:-3],.0034)
        # seat cushion
        nx_,ny_=560,520;gx=np.linspace(-1,1,nx_);gy=np.linspace(-1,1,ny_);GX,GY=np.meshgrid(gx,gy,indexing='ij');sx,sy=.348,.335;e=(1-np.abs(GX)**9)*(1-np.abs(GY)**9);w=nz3(np.stack([GX*1.2,GY*1.6,0*GX],-1),3.4,21,5,True).reshape(GX.shape);w2=nz3(np.stack([GX*2.2,GY,0*GX],-1),9,25,4,True).reshape(GX.shape);crown=(1-GX**2)*(1-GY**2);PS=np.stack([GX*sx,GY*sy,0*GX],-1);front=np.clip((-GY-.2)/.8,0,1);CR=np.clip(crease(PS,(30,7,1),.050,81,.05)*(.35+.65*front)+crease(PS,(10,34,1),.045,83,-.05)*.55*(1-.6*front)+crease(PS,(62,14,1),.05,85,-.05)*.35,0,1)*np.clip(e*3,0,1)
        for up in(1,-1):
            Z=.372+up*(.066*np.clip(e,0,1)**.30+.026*crown)+(.0036*w+.0009*w2)*np.clip(e,0,1)*(up>0)-.0022*CR*(up>0);grid('seat',np.stack([GX*sx*(1-.012*np.abs(GY)**6),-.085+GY*sy+(-.012*(GY<0)*(1-GX**2)*GY**2),Z],-1),L,flip=(up<0),attrs={'h':.40+.13*w+.03*w2+.22*crown+.10*front,'cr':CR})
        for zz in(.372+.040,.372-.040):
            Q=[]
            for a in np.linspace(0,2*math.pi,161)[:-1]:c,s_=math.cos(a),math.sin(a);k=(abs(c)**9+abs(s_)**9)**(-1/9);Q.append((c*k*sx*1.004,-.085+s_*k*sy*1.004,zz))
            o=tube('pipe',Q,.0052,L,8,True);q=o.data.attributes.new('h','FLOAT','POINT');q.data.foreach_set('value',np.full(len(o.data.vertices),.62,'f4'))
        # front below the cushion
        gx=np.linspace(-1,1,420);gz=np.linspace(0,1,150);A,Bz=np.meshgrid(gx,gz,indexing='ij');w=nz3(np.stack([A*1.2,Bz*.8,0*A],-1),4,31,3).reshape(A.shape);PS=np.stack([A*.35,Bz*.215,0*A],-1);CR=0*A;w=w+.9*nz3(np.stack([A*2.6,Bz*.9,0*A],-1),1.7,97,3).reshape(A.shape);grid('front',np.stack([A*.352,-.392-.020*np.sin(np.pi*Bz)**.6-.0025*w,.115+Bz*.215],-1),L,flip=True,attrs={'h':.44+.05*w,'cr':CR});welt([(-.348,-.398,.128),(0,-.402,.128),(.348,-.398,.128)],.0050)
        b=B();b.box((-.44,-.38,.10),(.44,.42,.13),tint=0);b.obj('base',M['walnutD'],.006)
        for x in(-.39,.39):
            for y in(-.36,.36):lathe('foot',[(0,0),(.016,0),(.020,.006),(.019,.02),(.030,.055),(.034,.075),(.027,.088),(.034,.096),(.034,.112),(0,.112)],M['walnutD'],(x,y,0),28)
    for o in r_.o:
        if o.data.materials and o.data.materials[0]==M['leather'] and 'h' not in o.data.attributes:q=o.data.attributes.new('h','FLOAT','POINT');q.data.foreach_set('value',np.full(len(o.data.vertices),.50,'f4'))
    return r_.o,(ax_,az,nx,nzz,sa)
def woolmat():
    m=texmat('plaid','plaid.png',.95,'plaidb.png',1.0,.0042,.66,1.35,sheen=.35,spec=.10);t=m.node_tree;L=t.links;p=t.nodes['Principled BSDF'];l=p.inputs['Base Color'].links[0].from_socket;tc=nd(t,'ShaderNodeTexCoord');f=None
    for sc,s,k in((90,(1,.25,1),.9),(420,(1,1,1),.7)):
        mp=nd(t,'ShaderNodeMapping');mp.inputs['Scale'].default_value=s;L.new(tc.outputs['UV'],mp.inputs[0]);n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=4;L.new(mp.outputs[0],n.inputs[0]);q=nd(t,'ShaderNodeMapRange');q.inputs[1].default_value=.3;q.inputs[2].default_value=.7;q.inputs[3].default_value=1-k*.6;q.inputs[4].default_value=1+k*.6;L.new(n.outputs[0],q.inputs[0])
        if f:mu=nd(t,'ShaderNodeMath',operation='MULTIPLY');L.new(f,mu.inputs[0]);L.new(q.outputs[0],mu.inputs[1]);f=mu.outputs[0]
        else:f=q.outputs[0]
    h=nd(t,'ShaderNodeHueSaturation');L.new(l,h.inputs['Color']);L.new(f,h.inputs['Value']);L.new(h.outputs[0],p.inputs['Base Color']);return m
def throw(arm,sg=-1,y0=-.36,y1=.06):
    ax_,az,nx,nzz,sa=arm
    with Rec() as r_:
        i0=int(np.argmin(np.abs(sa-.17)));i1=int(np.argmin(np.abs(sa-(sa[-1]-.045))));n=420;S=np.linspace(sa[i0],sa[i1],n);px=np.interp(S,sa,ax_);pz=np.interp(S,sa,az);px=np.maximum.accumulate(px);kk=np.exp(-np.linspace(-2.2,2.2,41)**2);kk/=kk.sum();sm_=lambda a:np.convolve(np.pad(a,20,'edge'),kk,'valid');px,pz=sm_(px),sm_(pz);tx_,tz_=np.gradient(px),np.gradient(pz);k_=np.hypot(tx_,tz_);qx,qz=-tz_/k_,tx_/k_;nw=260;W=np.linspace(0,1,nw);SS,WW=np.meshgrid(np.linspace(0,1,n),W,indexing='ij');hang=np.clip((SS-.52)/.48,0,1)
        ph=2*math.pi*(3.4*WW+.25*np.sin(3*SS+1)+.10*np.sin(9*WW));fold=(.5+.5*np.sin(ph))**1.2;amp=.006+.034*hang**.8+.010*np.exp(-((SS-.12)/.12)**2);bias=nz3(np.stack([SS*3,WW*3,0*SS],-1),2.2,41,3).reshape(SS.shape)*.004;d=.018+fold*amp+np.abs(bias)
        squeeze=1-.16*hang;yc=(y0+y1)/2;Y=yc+(WW-.5)*(y1-y0)*squeeze+.018*np.cos(ph)*hang+.02*(SS-.5)*1.0;X=sg*(px[:,None]+qx[:,None]*d);Z=pz[:,None]+qz[:,None]*d-.012*hang*np.sin(2.2*WW+1)
        P=np.stack([X,Y,Z],-1);uv=np.stack([WW*.82,SS*.98],-1);mt=woolmat();o=grid('throw',P,mt,uv,flip=(sg<0));so=o.modifiers.new('s','SOLIDIFY');so.thickness=.005;so.offset=-1
        lm=noisy('fringe',[(.30,.19,.12),(.42,.33,.23)],30,.95,.4,.001,sheen=.2);r=random.Random(4);e=P[-1]
        for k in range(46):
            w=(k+.5)/46*(nw-1);j=int(w);p=Vector(e[j]);l=r.uniform(.060,.085);pts=[p+Vector((sg*(.002*math.sin(q*3+k)+r.uniform(-.002,.002)),.004*math.sin(q*2.4+k*1.7),-l*q/6)) for q in range(7)];tube('fr',pts,[.0028,.0030,.0026,.0027,.0026,.0022,.0012],lm,6)
    return r_.o
# ------------------------------------------------ brass instruments
def bandring(R,wid,th,Mx,mat,off=0,n=160,flatr=False,rnd=.16):
    """a flat band bent into a ring. flatr: it lies flat like a washer"""
    V=[];U=[]
    for i in range(n+1):
        a=2*math.pi*i/n;c,s=math.cos(a),math.sin(a)
        for k,(p,q) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1),(-1,-1))):
            r,z=(R+p*wid/2,off+q*th/2) if flatr else (R+q*th/2,off+p*wid/2);V.append((r*c,r*s,z));U.append((i/n,k/4))
    V=np.array(V).reshape(n+1,5,3);o=grid('band',V,mat,np.array(U).reshape(n+1,5,2));o.matrix_world=Mx;e=o.modifiers.new('e','EDGE_SPLIT');e.split_angle=.6;b=o.modifiers.new('b','BEVEL');b.width=min(wid,th)*rnd;b.segments=2 if rnd<.3 else 5;return o
def armillary():
    with Rec() as r_:
        br,bt,bd=M['br'],M['brT'],M['brD'];Rx=lambda a:Matrix.Rotation(a,4,'X');Ry=lambda a:Matrix.Rotation(a,4,'Y');Rz=lambda a:Matrix.Rotation(a,4,'Z');zc=.485;Cc=Matrix.Translation((0,0,zc))
        bandring(.318,.042,.012,Cc,bt,flatr=True,rnd=.42);bandring(.297,.0045,.013,Cc,br,flatr=True);bandring(.340,.0055,.014,Cc,br,flatr=True)
        bandring(.276,.020,.016,Cc@Rx(math.pi/2),M['brM'],flatr=True,rnd=.46);bandring(.262,.0042,.015,Cc@Rx(math.pi/2),br,flatr=True);bandring(.290,.0042,.015,Cc@Rx(math.pi/2),br,flatr=True);bandring(.274,.013,.006,Cc@Rz(math.pi/2)@Rx(math.pi/2),br,flatr=True)
        T_=Cc@Rz(math.radians(-14))@Ry(math.radians(31));R=.226
        for off,w in((0,.017),(R*math.sin(math.radians(23.5)),.011),(-R*math.sin(math.radians(23.5)),.011),(R*math.sin(math.radians(62)),.010),(-R*math.sin(math.radians(62)),.010)):bandring(math.sqrt(R*R-off*off),w,.0050,T_,M['brB'],off)
        for a in(.25,.25+math.pi/3,.25+math.pi*2/3):bandring(R*1.0,.0115,.0090,T_@Rz(a)@Rx(math.pi/2),M['brB'],flatr=True,rnd=.46)
        bandring(R*.965,.034,.0045,T_@Rx(math.radians(23.5))@Rz(.4),bt)
        ax=T_@Vector((0,0,1))-Cc@Vector((0,0,0));c0=Vector((0,0,zc));tube('axis',[c0-ax*.266,c0+ax*.266],.0055,br,14)
        for s in(-1,1):lathe('ps',[(0,.020),(.009,.017),(.012,.008),(.008,0),(.012,-.008),(0,-.012)],br,(0,0,0),20,Matrix.Translation(c0+ax*s*.262)@ax.to_track_quat('Z','Y').to_matrix().to_4x4())
        lathe('orb',[(.078*math.sin(math.pi*i/48),-.078*math.cos(math.pi*i/48)) for i in range(49)],M['br'],c0,96);bandring(.0795,.006,.003,T_,br)
        lathe('fin',[(0,.072),(.004,.066),(.009,.052),(.006,.040),(.012,.030),(.016,.018),(.010,.006),(.018,-.002),(.018,-.010),(0,-.012)],br,(0,0,zc+.284),28)
        lathe('stem',[(0,0),(.205,0),(.208,.005),(.208,.016),(.200,.022),(.190,.024),(.187,.030),(.187,.052),(.192,.057),(.192,.064),(.180,.070),(.150,.074),(.105,.079),(.066,.088),(.042,.102),(.030,.118),(.028,.126),(.042,.133),(.045,.141),(.041,.149),(.029,.156),(.027,.163),(.037,.172),(.041,.184),(.034,.196),(.026,.203),(.030,.209),(.028,.216),(0,.218)],br,(0,0,0),96)
    return r_.o
def duck():
    def f(X,Y,Z): # beak towards -x
        b=ellip(X,Y,Z,(.012,0,.052),(.098,.054,.050));ch=ellip(X,Y,Z,(-.052,0,.058),(.048,.044,.046));b=smin(b,ch,.04)
        tl=caps(X,Y,Z,(.070,0,.062),(.150,0,.100),.032,.0055);b=smin(b,tl,.035);nk=caps(X,Y,Z,(-.070,0,.075),(-.083,0,.135),.029,.0215);b=smin(b,nk,.030);hd=ellip(X,Y,Z,(-.092,0,.158),(.034,.0265,.028));b=smin(b,hd,.016)
        bk=ellip(X,Y,Z,(-.134,0,.1505),(.034,.0150,.0100));tip=ellip(X,Y,Z,(-.158,0,.1475),(.018,.0165,.0068));b=smin(b,smin(bk,tip,.010),.012)
        for s in(-1,1):
            w=ellip(X,Y-s*.040,Z,(.026,0,.066),(.078,.019,.031));u_=(X+.05)*1.0+(Z-.066)*.9;v_=(Z-.066)-(X-.02)*.22;fe=np.abs(((v_*62+.35*np.sin(u_*60))%1)-.5);w=w-.0019*np.clip((fe-.36)/.14,0,1)**1.0*-1*np.clip((X+.035)/.03,0,1);b=smin(b,w,.0025);e=np.sqrt((X+.103)**2+(Y-s*.0245)**2+(Z-.164)**2)-.0042;b=smin(b,e,.0015)
        gr=np.abs(np.abs(Y)-.0)-.0;return smax(b,-(Z-.004),.004)
    with Rec() as r_:sdfmesh('duck',f,(-.19,-.07,-.002),(.165,.07,.20),.0010,M['brP'])
    return r_.o
def bottle():
    m,t,p=nt('teal');L=t.links;tc=nd(t,'ShaderNodeTexCoord');n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=60;n.inputs['Detail'].default_value=10;L.new(tc.outputs['Object'],n.inputs[0]);r=nd(t,'ShaderNodeValToRGB');e=r.color_ramp;e.elements[0].position=.60;e.elements[0].color=(.004,.070,.088,1);e.elements[1].position=.66;e.elements[1].color=(.42,.25,.07,1);x=e.elements.new(.45);x.color=(.010,.135,.160,1);x=e.elements.new(.3);x.color=(.004,.05,.055,1);L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.22;p.inputs['Coat Weight'].default_value=.7
    with Rec() as r_:lathe('bottle',[(0,0),(.034,0),(.040,.005),(.043,.03),(.045,.07),(.043,.105),(.036,.135),(.025,.160),(.017,.182),(.0145,.215),(.0145,.232),(.018,.236),(.0185,.244),(.015,.248),(.011,.246),(.011,.20)],m,(0,0,0),56)
    return r_.o
def sextant():
    R=.152;h=math.radians(33)
    def frame(X,Y,Z): # plane x-z, apex at 0,0, arc below
        r=np.hypot(X,Z);a=np.arctan2(X,-Z);band=np.maximum(np.abs(r-R)-.0095,(np.abs(a)-h)*R)
        def bar(p,q,w):p,q=np.array(p),np.array(q);d=q-p;t=np.clip(((X-p[0])*d[0]+(Z-p[1])*d[1])/(d@d),0,1);return np.hypot(X-p[0]-t*d[0],Z-p[1]-t*d[1])-w
        A=(0,0);l=(-R*math.sin(h*.94),-R*math.cos(h*.94));rr=(R*math.sin(h*.94),-R*math.cos(h*.94));d=smin(band,bar(A,l,.0062),.008);d=smin(d,bar(A,rr,.0062),.008);mm=(0,-.088);d=smin(d,np.abs(np.hypot(X,Z+.088)-.025)-.0042,.006);d=smin(d,bar((-.022,-.076),(-.050,-.074),.0038),.006);d=smin(d,bar((.022,-.076),(.050,-.074),.0038),.006);d=smin(d,bar((-.016,-.108),(-.036,-R),.0038),.006);d=smin(d,bar((.016,-.108),(.036,-R),.0038),.006);d=smin(d,bar((0,-.062),(0,0),.0045),.006);d=smin(d,np.hypot(X,Z)-.020,.006);return smax(d,np.abs(Y)-.0052,.0050)
    with Rec() as r_:
        g=M['brG'];sdfmesh('sxf',frame,(-.105,-.0066,-.170),(.105,.0066,.026),.0008,g)
        V=[];U=[];n=90
        for i in range(n+1):
            a=-h+2*h*i/n
            for k,(rr,yy) in enumerate(((R-.0068,-.0044),(R-.0068,-.0062),(R+.0068,-.0062),(R+.0068,-.0044))):V.append((rr*math.sin(a),yy,-rr*math.cos(a)));U.append((i/n,(k-.5)/2.2))
        o=grid('limb',np.array(V).reshape(n+1,4,3),M['brGT'],np.array(U).reshape(n+1,4,2));o.modifiers.new('e','EDGE_SPLIT').split_angle=.5
        t=math.radians(17);A=Matrix.Rotation(-t,4,'Y');b=B();b.box((-.0070,-.0100,-R-.020),(.0070,-.0062,.012),A);b.box((-.017,-.0150,-R-.016),(.017,-.0060,-R+.012),A);b.box((.013,-.021,-R-.012),(.026,-.007,-R+.004),A);b.obj('index',g,.0012)
        lathe('drum',[(0,0),(.0115,0),(.0125,.002),(.0125,.012),(.010,.014),(.006,.015),(.006,.020),(.009,.022),(.009,.027),(0,.028)],g,(0,0,0),36,A@Matrix.Translation((.025,-.014,-R-.004))@Matrix.Rotation(math.pi/2,4,'Y'))
        tl=Matrix.Translation((-.052,-.030,-.026))@Matrix.Rotation(math.radians(90-8),4,'Y');lathe('scope',[(0,-.004),(.0085,-.004),(.0095,0),(.0095,.012),(.0070,.015),(.0070,.034),(.0088,.036),(.0088,.082),(.0102,.085),(.0132,.100),(.0140,.112),(.0140,.120),(.0125,.120),(.0118,.112)],g,(0,0,0),40,tl);b=B();b.box((-.004,-.024,-.040),(.004,-.003,-.018));b.obj('scm',g,.001)
        mir=flat('mirror',(.85,.86,.88),.03,1);b=B();b.box((-.018,-.030,-.004),(.018,-.027,.026),Matrix.Rotation(-.5,4,'Z'));b.obj('mir',g,.001);b=B();b.box((-.0155,-.0268,-.001),(.0155,-.0262,.023),Matrix.Rotation(-.5,4,'Z'));b.obj('mir2',mir);b=B();b.box((-.020,-.030,-.0055),(.020,-.003,-.0025));b.obj('mirb',g,.0008)
        for k,cl in enumerate(((.25,.02,.01),(.02,.09,.03),(.20,.10,.01))):
            Mx=Matrix.Translation((.046+.0075*k,-.022,-.040+.004*k))@Matrix.Rotation(math.pi/2+.25*k,4,'Y');lathe('sh',[(.0095,-.0012),(.0118,-.0012),(.0118,.0012),(.0095,.0012),(.0095,-.0012)],g,(0,0,0),30,Mx);lathe('shg',[(0,0),(.0097,0)],flat('shade%d'%k,cl,.08,Transmission_Weight=.6),(0,0,0),30,Mx)
        lathe('hub',[(0,.008),(.008,.007),(.011,.003),(.012,-.003),(0,-.003)],g,(0,0,0),32,Matrix.Translation((0,-.011,0))@Matrix.Rotation(math.pi/2,4,'X'))
        b=B();b.box((-.012,.012,-.135),(.012,.034,-.045));b.obj('sxh',M['walnut'],.007,4)
        for z in(-.128,-.052):tube('sxp',[(0,0,z),(0,.016,z)],.004,g,12)
        lathe('sfoot',[(0,0),(.034,0),(.036,.003),(.035,.007),(.020,.010),(.010,.014),(.009,.020),(0,.020)],g,(0,.004,-R-.0275),40)
    return r_.o,R+.0275
# ------------------------------------------------ lamp, clock
def lamp():
    with Rec() as r_:
        br=M['br'];lathe('lbase',[(0,0),(.098,0),(.100,.004),(.099,.010),(.092,.014),(.088,.015),(.085,.021),(.066,.029),(.040,.037),(.028,.046),(.022,.055),(.029,.062),(.031,.069),(.027,.076),(.021,.081),(.0235,.092),(.0265,.13),(.0265,.18),(.0235,.222),(.021,.236),(.028,.243),(.030,.250),(.027,.257),(.016,.262),(.012,.275),(.012,.33),(0,.33)],br,(0,0,0),72)
        zr=.305;Hh=.165;Rr=.200;n=240;m=70;V=np.zeros((n+1,m,3));U=np.zeros((n+1,m,2))
        for i in range(n+1):
            a=2*math.pi*i/n
            for j in range(m):t=j/(m-1);ph=.17+t*(math.pi/2*1.05-.17);rr=Rr*math.sin(ph)**.92;z=zr+Hh*(math.cos(ph)+.075)/1.0;V[i,j]=(rr*math.cos(a),rr*math.sin(a),z);U[i,j]=(i/n,1-t)
        mt,t,p=nt('shade');L=t.links;im=nd(t,'ShaderNodeTexImage',image=img(D2+'shade.png'),interpolation='Cubic');ld=nd(t,'ShaderNodeTexImage',image=img(D2+'shade_lead.png','Non-Color'),interpolation='Cubic');dk=nd(t,'ShaderNodeMix',data_type='RGBA');L.new(ld.outputs[0],dk.inputs[0]);L.new(im.outputs[0],dk.inputs[6]);dk.inputs[7].default_value=(.014,.010,.007,1);L.new(dk.outputs[2],p.inputs['Base Color'])
        g=nd(t,'ShaderNodeGamma');g.inputs[1].default_value=1.9;L.new(im.outputs[0],g.inputs[0]);L.new(g.outputs[0],p.inputs['Emission Color']);uv=nd(t,'ShaderNodeTexCoord');se=nd(t,'ShaderNodeSeparateXYZ');L.new(uv.outputs['UV'],se.inputs[0]);cr=nd(t,'ShaderNodeValToRGB');e=cr.color_ramp;e.elements[0].position=0;e.elements[0].color=(.75,.75,.75,1);e.elements[1].position=1;e.elements[1].color=(.55,.55,.55,1);x=e.elements.new(.45);x.color=(1,1,1,1);L.new(se.outputs[1],cr.inputs[0]);iv=nd(t,'ShaderNodeMath',operation='SUBTRACT');iv.inputs[0].default_value=1;L.new(ld.outputs[0],iv.inputs[1]);mu=nd(t,'ShaderNodeMath',operation='MULTIPLY');L.new(iv.outputs[0],mu.inputs[0]);L.new(cr.outputs[0],mu.inputs[1]);m2=nd(t,'ShaderNodeMath',operation='MULTIPLY');m2.name='power';m2.inputs[1].default_value=1.15;L.new(mu.outputs[0],m2.inputs[0]);L.new(m2.outputs[0],p.inputs['Emission Strength']);p.inputs['Roughness'].default_value=.18;p.inputs['Coat Weight'].default_value=.4
        bu=nd(t,'ShaderNodeBump');bu.inputs['Strength'].default_value=.6;bu.inputs['Distance'].default_value=.0022;L.new(ld.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],p.inputs['Normal']);o=grid('shade',V,mt,U);o.visible_shadow=False
        zt=V[0,0,2];rt=V[0,0,0];lathe('lcap',[(rt*1.04,-.004),(rt*1.10,.001),(rt*1.04,.006),(rt*.7,.010),(rt*.35,.013),(.007,.019),(.010,.026),(.012,.033),(.008,.041),(.004,.047),(.006,.053),(0,.058)],br,(0,0,zt),48);bandring(Rr,.007,.004,Matrix.Translation((0,0,V[0,-1,2])),br)
    return r_.o,(0,0,zr+.05)
def clock():
    with Rec() as r_:
        br=M['brG'];Mx=Matrix.Translation((0,0,.060))@Matrix.Rotation(math.pi/2,4,'X');lathe('cc',[(0,-.012),(.040,-.012),(.046,-.008),(.048,0),(.048,.010),(.050,.013),(.049,.018),(.044,.020),(.041,.016),(.041,.013)],br,(0,0,0),64,Mx)
        V=[(0,0,.0132)]+[(.0415*math.cos(2*math.pi*i/64),.0415*math.sin(2*math.pi*i/64),.0132) for i in range(64)];F=[[0,1+i,1+(i+1)%64] for i in range(64)];uv=[];[uv.extend([(.5,.5)]+[(.5+.47*math.cos(2*math.pi*q/64),.5+.47*math.sin(2*math.pi*q/64)) for q in(i,i+1)]) for i in range(64)];o=mesh('dial',V,F,uv,mat=texmat('dial','dial.png',.5,val=.8));o.matrix_world=Mx
        for a,l,w in((.9,.030,.0014),(2.5,.022,.002)):b=B();b.box((-w,-.004,.0145),(w,l,.0152),Mx@Matrix.Rotation(a,4,'Z'));b.obj('hand',M['black'])
        lathe('cft',[(0,0),(.034,0),(.035,.004),(.026,.008),(.012,.011),(.010,.016),(0,.016)],br,(0,0,0),40);bandring(.012,.004,.004,Matrix.Translation((0,0,.120))@Matrix.Rotation(math.pi/2,4,'X'),br,n=40)
    return r_.o
# ------------------------------------------------ atlas, mug, ship
def atlas():
    with Rec() as r_:
        w,d=.330,.430;edge=noisy('pedge',[(.30,.23,.14),(.50,.41,.27)],4,.9,.5,.0006,bscale=6);n=90;x=np.linspace(0,1,n)
        ht=lambda x,k=1:.0065+(.030*k)*(np.clip(x/.20,0,1)**.55*np.clip(1-(x-.16)/1.55,0,1)**1.4)
        cov=flat('cover',(.018,.012,.012),.55)
        b=B();b.box((-w-.012,-d/2-.010,0),(w+.012,d/2+.010,.0042),tint=0);b.obj('cov',cov,.0018)
        for sg in(-1,1):
            z=ht(x,1.0 if sg<0 else .86);Y=np.linspace(-d/2,d/2,40);X,YY=np.meshgrid(x,Y,indexing='ij');Z=np.repeat(z[:,None],40,1)+.0012*np.sin(X*5+YY*9);P=np.stack([sg*X*w*(1-.02*(Z-.01)/.03),YY,Z],-1);uv=np.stack([X if sg>0 else 1-X,(YY+d/2)/d],-1);grid('page',P,texmat('page%d'%(sg>0),'./tx/page%d.png'%(sg>0),.72,val=1.0,spec=.10),uv,flip=(sg<0))
            q=60;L_=np.linspace(0,1,q) # the block of leaves under it, with fine lines
            for yy,fl in((-d/2,sg<0),(d/2,sg>0)):Q=np.stack([np.repeat(P[:,0,0][:,None],q,1),np.full((n,q),yy)+np.sin(L_*190)[None]*.0005*(1 if yy>0 else -1),.0042+(Z[:,0]-.0042)[:,None]*L_[None]],-1);grid('block',Q,edge,flip=not fl)
            Q=np.stack([np.full((40,q),P[-1,0,0])+np.sin(L_*190)[None]*.0005*sg+sg*.003*(1-L_)[None],np.repeat(Y[:,None],q,1),.0042+(Z[-1]-.0042)[:,None]*L_[None]],-1);grid('blocke',Q,edge,flip=(sg<0))
        # a leaf on its way over
        t=np.linspace(0,1,70);X=.02+.30*t;Zl=.040+.030*np.sin(t*2.6)**1.2*(1-t*.55);Y=np.linspace(-d/2+.002,d/2-.002,30);P=np.stack([np.repeat(X[:,None],30,1),np.repeat(Y[None],70,0),np.repeat(Zl[:,None],30,1)+.002*np.sin(Y*14)[None]*t[:,None]],-1)
    return r_.o
def mug():
    with Rec() as r_:
        g=M['glaze'];lathe('saucer',[(0,0),(.052,0),(.058,.002),(.060,.006),(.058,.009),(.050,.0085),(0,.008)],M['walnutD'],(0,0,0),64);lathe('mug',[(0,.012),(.036,.009),(.041,.013),(.0425,.03),(.0425,.098),(.0412,.1015),(.0388,.099),(.0382,.03),(.034,.020),(0,.019)],g,(0,0,0),64);lathe('cof',[(0,.0865),(.0384,.0865)],M['coffee'],(0,0,0),48)
        tube('mh',[(.041+.030*math.sin(math.pi*i/20)**.8,0,.026+.060*i/20) for i in range(21)],[.0062]*21,g,14)
    return r_.o
def ship():
    with Rec() as r_:
        hm=texmat('hull','hull.png',.42,val=.78,coat=.15);dk=flat('shipdk',(.03,.03,.032),.35,.7);n=150;m=96;L_=.300;u=np.linspace(0,1,n);a=np.linspace(0,2*math.pi,m+1)
        r=np.interp(u,[0,.02,.06,.14,.26,.40,.58,.74,.88,.96,1],[.0015,.0065,.0125,.0205,.0280,.0320,.0325,.0300,.0245,.0200,.0185]);r=np.convolve(np.pad(r,4,'edge'),np.ones(9)/9,'valid')
        P=np.zeros((n,m+1,3));UV=np.zeros((n,m+1,2))
        for i in range(n):
            for j in range(m+1):c,s=math.cos(a[j]),math.sin(a[j]);k=(abs(c)**2.5+abs(s)**2.5)**(-1/2.5);P[i,j]=(-L_/2+L_*u[i],1.18*r[i]*k*s,.94*r[i]*k*c+.004*math.sin(u[i]*3));UV[i,j]=(u[i],j/m)
        grid('hull',P,hm,UV,flip=True)
        cg=flat('canopy',(.008,.012,.016),.05,Coat_Weight=1);sdfmesh('canopy',lambda X,Y,Z:ellip(X,Y,Z,(-.062,0,.0225),(.044,.0175,.0165)),(-.11,-.02,.004),(-.015,.02,.041),.0011,cg)
        for x in(-.085,-.066,-.046):tube('cr',[(x,.0178*math.sqrt(max(0,1-((x+.062)/.044)**2))*math.sin(t),.0225+.0168*math.sqrt(max(0,1-((x+.062)/.044)**2))*math.cos(t)) for t in np.linspace(-1.5,1.5,16)],.0011,hm,6)
        def nac(y,z,rr,x0,x1):
            lathe('nac',[(0,x0),(rr*.55,x0),(rr*.85,x0+.004),(rr,x0+.014),(rr,x1-.03),(rr*.92,x1-.024),(rr*.92,x1-.018),(rr*.80,x1-.014),(rr*.95,x1),(rr*.84,x1),(rr*.6,x1-.012),(0,x1-.012)],hm,(0,0,0),40,Matrix.Translation((0,y,z))@Matrix.Rotation(math.pi/2,4,'Y'));lathe('nr',[(rr*1.05,0),(rr*1.05,.006),(rr*.98,.006)],dk,(0,0,0),40,Matrix.Translation((x1-.034,y,z))@Matrix.Rotation(math.pi/2,4,'Y'))
        for s in(-1,1):nac(s*.043,-.006,.0145,.030,.158)
        nac(0,.002,.0165,.120,.172)
        def fin(P,th):
            P=[Vector(p) for p in P];nn=(P[1]-P[0]).cross(P[2]-P[0]).normalized()*th/2;V=[p+nn for p in P]+[p-nn for p in P];k=len(P);o=mesh('fin',V,[list(range(k)),list(range(k,2*k))[::-1]]+[[i,i+k,(i+1)%k+k,(i+1)%k] for i in range(k)],mat=hm,uv=[(.5+p.x*2,.12+p.z*3) for p in P]+[(.5+p.x*2,.12+p.z*3) for p in P[::-1]]+[(.6,.1)]*(4*k));bevel(o,.0009,2)
        for s in(-1,1):
            fin([(.070,s*.012,.028),(.122,s*.014,.028),(.158,s*.040,.066),(.140,s*.040,.066)],.0038);fin([(.012,s*.034,-.004),(.105,s*.034,-.006),(.128,s*.098,-.016),(.098,s*.098,-.016)],.0040);tube('tip',[(.084,s*.099,-.0162),(.136,s*.099,-.0162)],.0036,hm,12);fin([(.060,s*.020,-.026),(.110,s*.018,-.026),(.140,s*.034,-.050),(.122,s*.034,-.050)],.0034)
        for x,y in((-.01,.0),(.03,.0)):b=B();b.box((x-.012,-.007,.028),(x+.012,.007,.0335),tint=0);b.obj('gre',dk,.0012)
        tube('ant',[(-.030,.004,.030),(-.022,.004,.050)],.0006,dk,6)
        b=B();b.box((-.050,-.034,-.098),(.050,.034,-.088),tint=0);b.obj('sb',M['black'],.004,3);tube('sst',[(.010,0,-.089),(.012,0,-.060),(.004,0,-.024)],[.0065,.0048,.0060],M['black'],16);b=B();b.box((-.022,-.0352,-.0958),(.022,-.0336,-.0905),tint=0);b.obj('sp',M['brD'],.0004)
    return r_.o,.098
