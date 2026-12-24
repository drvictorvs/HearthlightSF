from lib import *
# taken from the first room
def stonemat(name,base,var=.3,bump=1.0):
    m,t,p=nt(name);L=t.links;tc=nd(t,'ShaderNodeTexCoord');ns=[]
    for sc,de,ro in((3.2,6,.55),(17,10,.68),(95,6,.7),(260,3,.6)):
        n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=de;n.inputs['Roughness'].default_value=ro;L.new(tc.outputs['Object'],n.inputs[0]);ns.append(n)
    r=nd(t,'ShaderNodeValToRGB');e=r.color_ramp;e.elements[0].position=.30;e.elements[1].position=.72;e.elements[0].color=(*[c*.45 for c in base],1);e.elements[1].color=(*[c*1.5 for c in base],1);x=e.elements.new(.5);x.color=(base[0]*1.02,base[1]*.97,base[2]*.86,1);L.new(ns[0].outputs[0],r.inputs[0])
    def mr(i,a,b,f0=.3,f1=.7):
        q=nd(t,'ShaderNodeMapRange');q.inputs['From Min'].default_value=f0;q.inputs['From Max'].default_value=f1;q.inputs['To Min'].default_value=a;q.inputs['To Max'].default_value=b;L.new(i,q.inputs[0]);return q.outputs[0]
    v1=mr(ns[1].outputs[0],.45,1.5);v2=mr(ns[2].outputs[0],.62,1.35);at=nd(t,'ShaderNodeAttribute',attribute_name='tint');v3=mr(at.outputs['Fac'],1-var,1+var,-1,1)
    a=nd(t,'ShaderNodeMath',operation='MULTIPLY');L.new(v1,a.inputs[0]);L.new(v2,a.inputs[1]);b_=nd(t,'ShaderNodeMath',operation='MULTIPLY');L.new(a.outputs[0],b_.inputs[0]);L.new(v3,b_.inputs[1]);hs=nd(t,'ShaderNodeHueSaturation');L.new(r.outputs[0],hs.inputs['Color']);L.new(b_.outputs[0],hs.inputs['Value']);L.new(hs.outputs[0],p.inputs['Base Color'])
    pr=None
    for n,st,di in((ns[1],.9*bump,.012),(ns[2],.8*bump,.0035),(ns[3],.5*bump,.0012)):
        bu=nd(t,'ShaderNodeBump');bu.inputs['Strength'].default_value=min(1,st);bu.inputs['Distance'].default_value=di;L.new(n.outputs[0],bu.inputs['Height'])
        if pr:L.new(pr.outputs[0],bu.inputs['Normal'])
        pr=bu
    L.new(pr.outputs[0],p.inputs['Normal']);p.inputs['Roughness'].default_value=.9;return m
def bookmat(name,rough,leather):
    m,t,p=nt(name);L=t.links;oi=nd(t,'ShaderNodeObjectInfo');tc=nd(t,'ShaderNodeTexCoord');se=nd(t,'ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],se.inputs[0])
    ns=nd(t,'ShaderNodeTexNoise');ns.inputs['Scale'].default_value=60;L.new(tc.outputs['Object'],ns.inputs[0]);hs=nd(t,'ShaderNodeHueSaturation');L.new(oi.outputs['Color'],hs.inputs['Color']);mr=nd(t,'ShaderNodeMapRange');mr.inputs['To Min'].default_value=.7;mr.inputs['To Max'].default_value=1.25;L.new(ns.outputs[0],mr.inputs[0]);L.new(mr.outputs[0],hs.inputs['Value'])
    ra=nd(t,'ShaderNodeValToRGB');e=ra.color_ramp;e.interpolation='CONSTANT';e.elements[0].color=(0,0,0,1);e.elements[1].position=.985;e.elements[1].color=(0,0,0,1)
    for a,bb in((.09,.10),(.115,.12),(.70,.71),(.725,.73),(.88,.89)):
        x=e.elements.new(a);x.color=(1,1,1,1);x=e.elements.new(bb);x.color=(0,0,0,1)
    L.new(se.outputs[2],ra.inputs[0]);gt=nd(t,'ShaderNodeMath',operation='GREATER_THAN');gt.inputs[1].default_value=.35;L.new(oi.outputs['Random'],gt.inputs[0]);mu=nd(t,'ShaderNodeMath',operation='MULTIPLY');L.new(ra.outputs[0],mu.inputs[0]);L.new(gt.outputs[0],mu.inputs[1])
    mx=nd(t,'ShaderNodeMix',data_type='RGBA');L.new(mu.outputs[0],mx.inputs[0]);L.new(hs.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.75,.50,.20,1);L.new(mx.outputs[2],p.inputs['Base Color']);L.new(mu.outputs[0],p.inputs['Metallic'])
    m2=nd(t,'ShaderNodeMapRange');m2.inputs['To Min'].default_value=rough;m2.inputs['To Max'].default_value=.35;L.new(mu.outputs[0],m2.inputs[0]);L.new(m2.outputs[0],p.inputs['Roughness']);bu=nd(t,'ShaderNodeBump');bu.inputs['Strength'].default_value=.25;bu.inputs['Distance'].default_value=.001;L.new(ns.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],p.inputs['Normal']);return m
leatherB=bookmat('leatherB',.5,1);clothB=bookmat('clothB',.85,0);page=noisy('page',[(.40,.33,.22),(.52,.44,.31)],3,.9,.6,.001,bscale=200)
def bookproto(mat,hubs):
    # unit book: x thickness, y depth (spine at y=0), z height
    prof=[];n=9
    for i in range(n):a=math.pi*i/(n-1);prof.append((.5-.5*math.cos(a),-.16*math.sin(a)*.35))
    pts=prof+[(1,1),(0,1)];V=[];F=[];zs=[0,1]
    if hubs:zs=sorted([0,1]+[h+q for h in(.2,.36,.52,.68,.84) for q in(-.012,-.006,.006,.012)])
    for z in zs:
        hb=hubs and any(abs(z-h)<.008 for h in(.2,.36,.52,.68,.84))
        for x,y in pts:V.append((x,(y-(.025 if hb and y<=0 and 0<x<1 else 0)),z))
    m=len(pts)
    for k in range(len(zs)-1):
        for i in range(m):F.append([k*m+i,k*m+(i+1)%m,(k+1)*m+(i+1)%m,(k+1)*m+i])
    F+=[list(range(m))[::-1],[(len(zs)-1)*m+i for i in range(m)]];o=mesh('bp',V,F,mat=mat,smooth=True);C.scene.collection.objects.unlink(o);return o.data
PR=[bookproto(leatherB,True),bookproto(leatherB,False),bookproto(clothB,False),bookproto(clothB,False)]
def logmat(OPT):
    m,tt,p=nt('log');Lk=tt.links;tc=nd(tt,'ShaderNodeTexCoord');mp=nd(tt,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(3,14,14);Lk.new(tc.outputs['Object'],mp.inputs[0]);n1=nd(tt,'ShaderNodeTexNoise');n1.inputs['Scale'].default_value=2.2;n1.inputs['Detail'].default_value=9;Lk.new(mp.outputs[0],n1.inputs[0]);cr=nd(tt,'ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.35;cr.color_ramp.elements[0].color=(.010,.008,.007,1);cr.color_ramp.elements[1].position=.75;cr.color_ramp.elements[1].color=(.085,.055,.037,1);Lk.new(n1.outputs[0],cr.inputs[0]);Lk.new(cr.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.95
    vo=nd(tt,'ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE');vo.inputs['Scale'].default_value=1.0;mp2=nd(tt,'ShaderNodeMapping');mp2.inputs['Scale'].default_value=(9,17,17);nz=nd(tt,'ShaderNodeTexNoise');nz.inputs['Scale'].default_value=9;Lk.new(tc.outputs['Object'],nz.inputs[0]);ad=nd(tt,'ShaderNodeMix',data_type='VECTOR');ad.inputs[0].default_value=.12;Lk.new(tc.outputs['Object'],ad.inputs[4]);Lk.new(nz.outputs[1],ad.inputs[5]);Lk.new(ad.outputs[1],mp2.inputs[0]);Lk.new(mp2.outputs[0],vo.inputs[0])
    rg=nd(tt,'ShaderNodeMapRange');rg.inputs['From Min'].default_value=.032;rg.inputs['From Max'].default_value=0.0;Lk.new(vo.outputs[0],rg.inputs[0]);at=nd(tt,'ShaderNodeAttribute',attribute_name='glow');mu=nd(tt,'ShaderNodeMath',operation='MULTIPLY');pn=nd(tt,'ShaderNodeTexNoise');pn.inputs['Scale'].default_value=13;pn.inputs['Detail'].default_value=7;pn.inputs['Roughness'].default_value=.68;Lk.new(tc.outputs['Object'],pn.inputs[0]);pr_=nd(tt,'ShaderNodeMapRange');pr_.inputs['From Min'].default_value=.50;pr_.inputs['From Max'].default_value=.80;pr_.inputs['To Max'].default_value=.95;Lk.new(pn.outputs[0],pr_.inputs[0]);cs=nd(tt,'ShaderNodeMath',operation='MULTIPLY_ADD');cs.inputs[1].default_value=.42;Lk.new(rg.outputs[0],cs.inputs[0]);Lk.new(pr_.outputs[0],cs.inputs[2]);Lk.new(cs.outputs[0],mu.inputs[0]);Lk.new(at.outputs['Fac'],mu.inputs[1]);pw_=nd(tt,'ShaderNodeMath',operation='POWER');pw_.inputs[1].default_value=1.6;Lk.new(mu.outputs[0],pw_.inputs[0]);ms=nd(tt,'ShaderNodeMath',operation='MULTIPLY');ms.inputs[1].default_value=float(OPT.get('glow',9));Lk.new(pw_.outputs[0],ms.inputs[0]);p.inputs['Emission Color'].default_value=(1,.20,.028,1);Lk.new(ms.outputs[0],p.inputs['Emission Strength'])
    bu=nd(tt,'ShaderNodeBump');bu.inputs['Strength'].default_value=.9;bu.inputs['Distance'].default_value=.008;Lk.new(n1.outputs[0],bu.inputs['Height']);Lk.new(bu.outputs[0],p.inputs['Normal']);logM=m
    return logM
logM=None
def log(P0,P1,rad,seed,glow=1):
    P0,P1=Vector(P0),Vector(P1);L=(P1-P0).length;n=90;m=40;V=[];F=[];G=[]
    for i in range(n+1):
        x=L*i/n;bend=.02*math.sin(i/n*math.pi+seed)
        for j in range(m):
            a=2*math.pi*j/m;q=Vector((x*4,math.cos(a)*1.6+seed*3,math.sin(a)*1.6));rr=rad*(1+.16*noise.fractal(q,1,2,5)+.10*noise.noise(q*.6)+.05*noise.ridged_multi_fractal(Vector((x*2.5,a*3,seed)),1,2,4,1,2)-.05);rr*=.985 if i in(0,n) else 1;V.append((x-L/2,rr*math.cos(a),rr*math.sin(a)+bend))
            u=i/n;G.append(glow*max(0,min(1,1.25-abs(u-.5)*2.6+.35*noise.noise(q*.8)))*max(0,min(1,.62-.75*math.sin(a)+.45*noise.noise(q*1.3+Vector((9,0,0))))))
    for i in range(n):
        for j in range(m):F.append([i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j])
    F+=[list(range(m))[::-1],[n*m+j for j in range(m)]];o=mesh('log',V,F,mat=logM,smooth=True);A_=o.data.attributes.new('glow','FLOAT','POINT');A_.data.foreach_set('value',np.array(G,'f4'))
    d=(P1-P0).normalized();o.matrix_world=Matrix.Translation((P0+P1)/2)@d.to_track_quat('X','Z').to_matrix().to_4x4();return o
def cutmat():
    m,t,p=nt('cut');L=t.links;uv=nd(t,'ShaderNodeTexCoord');n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=22;n.inputs['Detail'].default_value=6;L.new(uv.outputs['UV'],n.inputs[0]);l=nd(t,'ShaderNodeVectorMath',operation='LENGTH');L.new(uv.outputs['UV'],l.inputs[0])
    a=nd(t,'ShaderNodeMath',operation='MULTIPLY_ADD');a.inputs[1].default_value=.012;L.new(n.outputs[0],a.inputs[0]);L.new(l.outputs['Value'],a.inputs[2]);sn=nd(t,'ShaderNodeMath',operation='MULTIPLY');sn.inputs[1].default_value=950;L.new(a.outputs[0],sn.inputs[0]);si=nd(t,'ShaderNodeMath',operation='SINE');L.new(sn.outputs[0],si.inputs[0])
    r=nd(t,'ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.10,.055,.028,1);r.color_ramp.elements[1].color=(.27,.17,.09,1);q=nd(t,'ShaderNodeMapRange');q.inputs['From Min'].default_value=-1;L.new(si.outputs[0],q.inputs[0]);L.new(q.outputs[0],r.inputs[0])
    e=nd(t,'ShaderNodeMapRange');e.inputs['From Min'].default_value=.040;e.inputs['From Max'].default_value=.056;e.inputs['To Min'].default_value=1;e.inputs['To Max'].default_value=.45;L.new(l.outputs['Value'],e.inputs[0]);n2=nd(t,'ShaderNodeTexNoise');n2.inputs['Scale'].default_value=60;L.new(uv.outputs['UV'],n2.inputs[0]);w_=nd(t,'ShaderNodeMath',operation='MULTIPLY');L.new(e.outputs[0],w_.inputs[0]);q2=nd(t,'ShaderNodeMapRange');q2.inputs['To Min'].default_value=.5;q2.inputs['To Max'].default_value=1.5;L.new(n2.outputs[0],q2.inputs[0]);L.new(q2.outputs[0],w_.inputs[1])
    hs=nd(t,'ShaderNodeHueSaturation');L.new(r.outputs[0],hs.inputs['Color']);L.new(w_.outputs[0],hs.inputs['Value']);L.new(hs.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.85;return m
