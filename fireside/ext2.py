import sys;sys.path.insert(0,'/work/fireside')
from props import *
from cam2 import cam_blender,C as PC_,f as Fv,r as Rv
from scipy.ndimage import gaussian_filter
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
OPT=dict(a.split('=') for a in sys.argv[1:] if '=' in a);W0=int(OPT.get('w',1920));SPP=int(OPT.get('spp',32));OUT=OPT.get('out','/work/fireside/e.exr')
def snowmat():
    m,t,p=nt('snow');L=t.links;tc=nd(t,'ShaderNodeTexCoord');p.inputs['Base Color'].default_value=(.78,.82,.88,1);p.inputs['Roughness'].default_value=.62;p.inputs['Specular IOR Level'].default_value=.35;pr=None
    for sc,di,st in((9,.02,.4),(60,.006,.7),(330,.0020,.8)):
        n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=5;L.new(tc.outputs['Object'],n.inputs[0]);b=nd(t,'ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=di;L.new(n.outputs[0],b.inputs['Height'])
        if pr:L.new(pr.outputs[0],b.inputs['Normal'])
        pr=b
    L.new(pr.outputs[0],p.inputs['Normal']);return m
SN=snowmat();ND=noisy('needle',[(.010,.020,.014),(.022,.038,.022)],3,.6,.0,.001);BK=noisy('bark',[(.018,.013,.010),(.05,.036,.026)],12,.95,.8,.01)
from scipy import ndimage as ndi
def whole(f,lo,res):
    """snow as unbroken cushions: holes seen from above are filled at the height of the snow around them, loose crumbs taken away"""
    m=(f<0).any(2);lab,n=ndi.label(m);sz=ndi.sum(m,lab,np.arange(1,n+1));keep=np.isin(lab,1+np.where(sz>260)[0]);k=max(1,int(round(.016/res)));disk=np.hypot(*np.mgrid[-k:k+1,-k:k+1])<=k
    c=np.pad(keep,k+2);c=ndi.binary_closing(c,disk)[k+2:-k-2,k+2:-k-2];c=ndi.binary_fill_holes(c);c=ndi.binary_opening(c,np.hypot(*np.mgrid[-2:3,-2:3])<=2.2)
    z=np.arange(f.shape[2]);ins=f<0;w=ins.sum(2).astype('f4');zc=np.where(w>0,(ins*z).sum(2)/np.maximum(w,1),0);g=lambda a:ndi.gaussian_filter(a.astype('f4'),5);W=g((w>0)*1.);zf=g(zc*(w>0))/np.maximum(W,1e-3)
    add=c&(w==0);zz=zf;th=.014/res;sl=(np.abs(z[None,None]-zz[...,None])-th)*res;f=np.where(c[...,None],np.minimum(f,sl),f);f=np.where(c[...,None],f,np.maximum(f,.01));return ndi.gaussian_filter(f.astype('f4'),(1.1,1.1,.8))
def bough(seed,L_=1.0):
    """one snow-laden spruce branch along +x, about a metre long; needles and the snow lying on it"""
    r=np.random.default_rng(seed);ax=lambda u:np.stack([u*L_,.05*np.sin(2.2*u+seed)*u,.05*np.sin(2.6*u)-.26*u**2.0],-1);tw=[(ax(np.linspace(0,1,24)),1.0)]
    n=22
    for i in range(n):
        u=.10+.88*i/(n-1);p=ax(np.array([u]))[0]
        for s in(-1,1):
            l=(.40*(1-u)**.75+.055)*r.uniform(.72,1.15);a=math.radians(r.uniform(42,60));t=np.linspace(0,1,12);q=np.stack([p[0]+l*t*math.cos(a),p[1]+s*l*t*math.sin(a),p[2]-.45*l*t**1.8+r.uniform(-.01,.01)],-1);tw.append((q,.8))
            if l>.20:
                for k in(.35,.62):
                    b=q[int(k*11)]
                    for s2 in(-1,1):l2=l*.36*r.uniform(.7,1.2);a2=a*s+s2*math.radians(42);tw.append((np.stack([b[0]+l2*t*math.cos(a2),b[1]+l2*t*math.sin(a2),b[2]-.35*l2*t**1.6],-1),.7))
    V=[];F=[]
    for q,k in tw:
        d=np.diff(q,axis=0);s=np.r_[0,np.cumsum(np.linalg.norm(d,axis=1))];m=int(s[-1]*760);u=np.sort(r.uniform(0,s[-1],m));P=np.stack([np.interp(u,s,q[:,i]) for i in range(3)],1);D=np.stack([np.interp(u,s,np.r_[d[:,i],d[-1:,i]]) for i in range(3)],1);D/=np.linalg.norm(D,axis=1)[:,None]
        a=r.uniform(0,2*np.pi,m);up=np.array([0,0,1.]);e1=np.cross(D,up);e1/=np.linalg.norm(e1,axis=1)[:,None];e2=np.cross(e1,D);dr=D*.62+(e1*np.cos(a)[:,None]+e2*np.sin(a)[:,None]*.75)*.85;dr/=np.linalg.norm(dr,axis=1)[:,None];ln=(.036*k*r.uniform(.7,1.25,m))[:,None];w=np.cross(dr,r.normal(size=(m,3)));w/=np.linalg.norm(w,axis=1)[:,None];w*=.0017;n0=sum(len(v) for v in V);V.append(np.stack([P-w,P+w,P+dr*ln+w*.3,P+dr*ln-w*.3],1).reshape(-1,3));F.append(n0+np.arange(4*m).reshape(-1,4))
        tube_=q
    nb=fmesh('nb%d'%seed,np.concatenate(V),np.concatenate(F),ND,smooth=False)
    # the snow: soft lumps resting along the twigs, eaten away here and there
    res=.0060;lo=np.array([-.05,-.50,-.42]);hi=np.array([1.12,.50,.17]);N_=np.ceil((hi-lo)/res).astype(int);f=np.full(N_,9.,'f4');gx=[lo[i]+res*np.arange(N_[i]) for i in range(3)]
    for q,k in tw:
        th=.0180*(1.15 if k==1 else .92)
        for j in range(0,len(q),1 if k==1 else 2):
            if r.random()<(.22 if k==1 else .40):continue
            rx=th*r.uniform(.75,1.5)*(1.0-.35*j/len(q));c=q[j]+np.array([0,0,.010+rx*.45]);R_=rx*2.4;i0=np.maximum(((c-R_-lo)/res).astype(int),0);i1=np.minimum(((c+R_-lo)/res).astype(int)+1,N_)
            if (i1<=i0).any():continue
            X,Y,Z=np.meshgrid(*[gx[i][i0[i]:i1[i]] for i in range(3)],indexing='ij');d=(np.sqrt(((X-c[0])/1.35)**2+((Y-c[1])/1.35)**2+((Z-c[2])/(.72))**2)-rx).astype('f4');sl=tuple(slice(i0[i],i1[i]) for i in range(3));f[sl]=smin(f[sl],d,.016)
    nz=gaussian_filter(r.normal(size=N_).astype('f4'),4.5)*.10+gaussian_filter(r.normal(size=N_).astype('f4'),1.5)*.024;f=np.minimum(f,.2)+nz;f=whole(f,lo,res);v,Fc,_,_=marching_cubes(f,0);sb=fmesh('sb%d'%seed,v*res+lo,Fc[:,::-1],SN)
    for o in(nb,sb):C.scene.collection.objects.unlink(o)
    return nb.data,sb.data
BG=[bough(i) for i in range(int(OPT.get('nb',7)))]
NI=0
def fir(x,y,z,h,rad,seed,dens=1.0):
    global NI;r=random.Random(seed);tube('trunk',[(x+.02*math.sin(k),y,z+h*k/12) for k in range(13)],[h*.016*(1-k/12.5)+.006 for k in range(13)],BK,10);zz=.10*h;a=r.uniform(0,6)
    while zz<h*.985:
        u=zz/h;l=rad*(1-u)**.82*r.uniform(.82,1.12)+.10;n=max(3,int((5.5 if u<.8 else 4)*dens*(.8+.5*l/rad)))
        for k in range(n):
            a+=2*math.pi/n+r.uniform(-.25,.25);nb,sb=r.choice(BG);pit=math.radians(-6-20*(1-u)+44*max(0,u-.62)/.38+r.uniform(-7,7));ll=l*r.uniform(.8,1.12);M_=Matrix.Translation((x,y,z+zz+r.uniform(-.04,.04)*h*.1))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-pit,4,'Y')@Matrix.Rotation(r.uniform(-.25,.25),4,'X')@Matrix.Diagonal((ll,ll*r.choice((-1,1))*r.uniform(.85,1.1),ll*r.uniform(.9,1.2),1))
            for d in(nb,sb):o=link(bpy.data.objects.new('i',d));o.matrix_world=M_;NI+=1
        a+=r.uniform(.3,1);zz+=max(.055,(.105*l+.050))/dens
at=lambda px,Z:(PC_+Rv*((px-960)/1886*Z)+Fv*Z)[:2]
# ground: lies low at the house, swells of snow, a hill far off that carries the domes
def gz(X,Y):
    d=np.stack([X-PC_[0],Y-PC_[1]],-1);Zc=d@Fv[:2];Xc=d@Rv[:2];px=960+1886*Xc/np.maximum(Zc,1);h=.02+.20*np.sin(X*.9+1)*np.sin(Y*.8+.5)+.10*np.sin(X*2.3+Y*1.7)+.05*np.sin(X*5.1-Y*4.3+1);h=h+np.clip((Zc-9)/9,0,1)*.45
    s=np.clip((Zc-26)/75,0,1);s=s*s*(3-2*s);h=h*(1-s*.4)+s*(6.0+.9*np.sin(px*.012+.6)+.35*np.sin(px*.043)+.3*np.sin(Zc*.11+px*.01));return h+.9*np.clip((px-690)/300,0,1)*s
for nm_,(z0,z1,nz_,p0,p1,np_) in dict(near=(6.4,30,520,300,900,520),far=(29,150,420,300,900,420)).items():
    zs=z0*(z1/z0)**np.linspace(0,1,nz_);ps=np.linspace(p0,p1,np_);Zg,Pg=np.meshgrid(zs,ps,indexing='ij');Q=PC_[None,None]+Rv*((Pg-960)/1886*Zg)[...,None]+Fv*Zg[...,None];X,Y=Q[...,0],Q[...,1];h=gz(X,Y)+.022*nz3(np.stack([X*1.6,Y*1.6,0*X],-1),1,3,5).reshape(X.shape)*(Zg/9)**.5;grid('gr_'+nm_,np.stack([X,Y,h],-1),SN)
G_=lambda p:float(gz(np.array([p[0]]),np.array([p[1]]))[0])
def GH(p):
    """height at which something far off just clears the snow in front of it"""
    d=np.array(p)-PC_[:2];Zc=float(d@Fv[:2]);k=np.linspace(.15,1.0,400)[:,None];q=PC_[:2]+d*k;h=gz(q[:,0],q[:,1]);return float(PC_[2]+((h-PC_[2])/k[:,0]).max())
def T_(px,Z,h,rad,seed,dens=1.0):p=at(px,Z);fir(p[0],p[1],G_(p)-.12,h,rad,seed,dens)
T_(385,9.6,8.2,1.30,1,.92);T_(806,10.6,7.6,1.22,2,.92)
T_(466,16.5,3.4,.85,3);T_(752,17.5,4.6,1.1,4);T_(300,17,8,1.9,11)
for px,Z,h,s in((455,24,4.4,5),(508,30,3.4,6),(700,27,5.0,7),(748,34,7,8),(668,40,4.0,9),(425,38,8.5,10),(486,52,5.6,12),(690,58,6.2,13),(720,70,8,14),(462,74,9,15),(528,82,3.8,16)):T_(px,Z,h,h*.27,s,.85)
# low bushes under snow by the house
for k,(px,Z,q) in enumerate(((520,9.2,.30),(602,8.9,.24),(660,9.4,.34),(560,11.5,.36),(640,12.6,.30))):
    p=at(px,Z);g=G_(p);n=70;u=np.linspace(0,1,n);a=np.linspace(0,2*np.pi,n+1)[:-1];Uu,Aa=np.meshgrid(u,a,indexing='ij');w=nz3(np.stack([np.cos(Aa)*Uu*2+k*3,np.sin(Aa)*Uu*2,0*Uu],-1),1.5,k,4).reshape(Uu.shape);rr=q*Uu*1.6*(1+.12*w);zz=q*np.sqrt(np.clip(1-Uu**2.4,0,1))*(1+.16*w);grid('bush',np.stack([p[0]+rr*np.cos(Aa),p[1]+rr*np.sin(Aa),g-.05+zz],-1).transpose(1,0,2),SN,wrapu=True)
# the observatory on its hill
met=flat('dome',(.16,.18,.22),.42,.35);wall=noisy('obw',[(.05,.055,.07),(.085,.09,.11)],2,.85,.2,.004);AM=emit('amb',(1,.36,.085),6);AMs=emit('ambs',(1,.34,.08),16)
def dome(px,Z,R_,hw,slit=0,lit=3,seed=0):
    p=at(px,Z);g=GH(p)-.1;v=(PC_[:2]-p);base=math.atan2(v[1],v[0]);lathe('ow',[(R_*1.04,g-1),(R_*1.04,g+hw),(R_*1.12,g+hw+.03),(R_*1.12,g+hw+.11),(R_*1.0,g+hw+.13)],wall,(p[0],p[1],0),64);lathe('od',[(R_*math.cos(t),g+hw+.13+R_*math.sin(t)) for t in np.linspace(0,math.pi/2,40)],met,(p[0],p[1],0),72)
    lathe('os',[(R_*1.012*math.cos(t),g+hw+.13+R_*1.02*math.sin(t)+.03) for t in np.linspace(math.radians(38),math.pi/2,24)],SN,(p[0],p[1],0),60)
    for k in range(7):t0=base+math.radians(-75+25*k);tube('rib',[(p[0]+R_*1.006*math.cos(t)*math.cos(t0),p[1]+R_*1.006*math.cos(t)*math.sin(t0),g+hw+.13+R_*1.006*math.sin(t)) for t in np.linspace(0,1.0,18)],R_*.012,met,6)
    r=random.Random(seed)
    for k in range(lit):
        t0=base+math.radians(-46+92*(k+.5)/lit+r.uniform(-6,6));M_=Matrix.Translation((p[0]+R_*1.045*math.cos(t0),p[1]+R_*1.045*math.sin(t0),g+hw*.55))@Matrix.Rotation(t0,4,'Z');b=B();b.box((-.02,-R_*.055,-hw*.16),(.02,R_*.055,hw*.18),M_);b.obj('ol',AM)
    if slit:
        t0=base+math.radians(slit);V=[];F=[]
        for i,t in enumerate(np.linspace(.12,1.12,16)):
            for s in(-1,1):q=Vector((R_*1.015*math.cos(t)*math.cos(t0)-s*.10*R_*math.sin(t0),R_*1.015*math.cos(t)*math.sin(t0)+s*.10*R_*math.cos(t0),R_*1.015*math.sin(t)));V.append((p[0]+q.x,p[1]+q.y,g+hw+.13+q.z))
        F=[[2*i,2*i+1,2*i+3,2*i+2] for i in range(15)];mesh('slit',V,F,mat=emit('sl',(1,.42,.12),1.3))
dome(640,104,1.30,1.05,-24,4,1);dome(588,97,1.06,1.30,0,3,2);dome(613,113,.80,2.2,0,2,3)
p0,p1=at(566,100),at(664,106)
for k in range(5):
    q=p0+(p1-p0)*(k+.2)/5;g=GH(q);b=B();b.box((q[0]-.5,q[1]-.5,g-.4),(q[0]+.5,q[1]+.5,g+.42+.16*(k%2)));b.obj('ob',wall);b=B();b.box((q[0]-.56,q[1]-.56,g+.42+.16*(k%2)),(q[0]+.56,q[1]+.56,g+.50+.16*(k%2)));b.obj('obs',SN,.03)
    if k!=2:v=(PC_[:2]-q);v/=np.linalg.norm(v);e=np.array([-v[1],v[0]]);c=q+v*.76;M_=Matrix.Translation((c[0],c[1],g+.16))@Matrix.Rotation(math.atan2(v[1],v[0]),4,'Z');b=B();b.box((-.02,-.14,-.07),(.02,.10,.09),M_);b.obj('ol',AM)
for px,Z,h in((605,92,.55),(664,96,.5),(622,94,.45)):p=at(px,Z);g=GH(p);tube('lp',[(p[0],p[1],g),(p[0],p[1],g+h)],.02,wall,6);lathe('lq',[(0,.05),(.035,.03),(.045,0),(.03,-.03),(0,-.04)],AMs,(p[0],p[1],g+h+.04),12);l=bpy.data.lights.new('lpl','POINT');l.energy=7;l.color=(1,.5,.18);l.shadow_soft_size=.05;o=link(bpy.data.objects.new('lpl',l));o.location=(p[0]+.0,p[1],g+h+.12)
pm=at(604,110);gm=GH(pm);tube('mast',[(pm[0],pm[1],gm),(pm[0],pm[1],gm+3.6)],[.045,.015],wall,6);lathe('mq',[(0,.05),(.04,0),(0,-.05)],emit('red',(1,.16,.05),18),(pm[0],pm[1],gm+3.62),10)
# light: a blue evening sky, the moon from the upper left, and a little of the room's warmth on the nearest snow
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;t=wd.node_tree;bg=t.nodes['Background'];tc=nd(t,'ShaderNodeTexCoord');se=nd(t,'ShaderNodeSeparateXYZ');t.links.new(tc.outputs['Generated'],se.inputs[0]);cr=nd(t,'ShaderNodeValToRGB');e=cr.color_ramp;e.elements[0].position=0;e.elements[0].color=(.052,.085,.19,1);e.elements[1].position=1;e.elements[1].color=(.045,.092,.245,1);t.links.new(se.outputs[2],cr.inputs[0]);t.links.new(cr.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=float(OPT.get('world',.70))
dl=(-(Rv*(-.75))*1.0+Fv*(.35)*1.0);dl=Vector((dl[0],dl[1],-.72)).normalized();l=bpy.data.lights.new('moon','SUN');l.energy=float(OPT.get('sun',1.0));l.color=(.56,.72,1);l.angle=.05;o=link(bpy.data.objects.new('moon',l));o.rotation_euler=dl.to_track_quat('-Z','Y').to_euler()
l=bpy.data.lights.new('room','AREA');l.shape='RECTANGLE';l.size=2;l.size_y=2.2;l.energy=float(OPT.get('room',2.2));l.color=(1,.50,.20);o=link(bpy.data.objects.new('room',l));o.location=(-.4,-1.6,1.5);o.rotation_euler=Vector((-1,.35,-.25)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False
cam_blender(bpy,S,link);VL=C.view_layer
S.render.engine='CYCLES';cy=S.cycles;cy.samples=SPP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.max_bounces=4;cy.diffuse_bounces=3;cy.glossy_bounces=2;cy.caustics_reflective=False;cy.sample_clamp_indirect=3;cy.use_denoising=False;cy.device='CPU'
S.render.film_transparent=True;S.render.resolution_x=W0;S.render.resolution_y=W0*9//16;S.render.resolution_percentage=100;VL.use_pass_z=True;VL.use_pass_normal=True;VL.cycles.denoising_store_passes=True;S.view_settings.view_transform='Standard';S.render.filepath=OUT;im_=S.render.image_settings;im_.media_type='MULTI_LAYER_IMAGE';im_.file_format='OPEN_EXR_MULTILAYER';im_.color_depth='16';im_.exr_codec='ZIP'
S.render.use_border=True;S.render.use_crop_to_border=True;S.render.border_min_x=704/3840;S.render.border_max_x=1600/3840;S.render.border_max_y=1;S.render.border_min_y=1-1580/2160
import time;t0=time.time();bpy.ops.render.render(write_still=True);print('TIME',round(time.time()-t0,1),'instances',NI,'bough faces',[len(a.polygons)+len(b.polygons) for a,b in BG])
