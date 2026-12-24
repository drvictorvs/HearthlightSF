import bpy, numpy as np, math, random
from mathutils import Vector, Matrix, Euler, noise
SRC='/work/art/src/'; GL='/work/fireside/gl/'
R=random.Random(7); C=bpy.context
def link(o,col=None): (col or C.scene.collection).objects.link(o); return o
def mesh(name,V,F,uv=None,tint=None,mat=None,smooth=False,mats=None,midx=None):
    me=bpy.data.meshes.new(name); V=np.asarray(V,'f4'); me.from_pydata(V.tolist(),[],[list(map(int,f)) for f in F])
    if uv is not None: l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.asarray(uv,'f4').ravel())
    if tint is not None:
        a=me.attributes.new('tint','FLOAT','FACE'); a.data.foreach_set('value',np.asarray(tint,'f4'))
    if mats:
        for m in mats: me.materials.append(m)
        if midx is not None: me.polygons.foreach_set('material_index',np.asarray(midx,'i4'))
    elif mat: me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.update(); return link(bpy.data.objects.new(name,me))
def bevel(o,w,seg=2,ang=40):
    m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(ang); m.harden_normals=False
    for p in o.data.polygons: p.use_smooth=True
    n=o.modifiers.new('w','WEIGHTED_NORMAL'); n.keep_sharp=False; return o
class B:
    """collects boxes and sweeps into one mesh, wood grain along the longest side"""
    def __init__(s): s.V=[];s.F=[];s.U=[];s.T=[]
    def face(s,idx,uv,t): s.F.append(idx);s.U+=uv;s.T.append(t)
    def box(s,lo,hi,M=None,tint=None,us=1.0,grain=None):
        lo=np.array(lo,float);hi=np.array(hi,float);d=hi-lo;g=int(np.argmax(d)) if grain is None else grain
        t=R.uniform(-1,1) if tint is None else tint; n=len(s.V)//1; ou,ov=R.random()*3,R.random()*3
        P=[(lo[0] if not i&1 else hi[0],lo[1] if not i&2 else hi[1],lo[2] if not i&4 else hi[2]) for i in range(8)]
        for f,(a,b) in (((0,2,3,1),(0,1)),((4,5,7,6),(0,1)),((0,1,5,4),(0,2)),((2,6,7,3),(0,2)),((0,4,6,2),(1,2)),((1,3,7,5),(1,2))):
            u,v=(a,b) if g==a else ((b,a) if g==b else (a,b)); k=.35 if g not in(a,b) else 1
            s.face([n+i for i in f],[((P[i][u]*us*k+ou),(P[i][v]*us+ov)) for i in f],t)
        s.V+=[tuple(M@Vector(p)) if M else p for p in P]
    def ring(s,pts_loops,closed_path=True,closed_prof=False,us=1.0,tint=None):
        """pts_loops: list of cross sections, each a list of points; joins them"""
        t=R.uniform(-1,1) if tint is None else tint;n=len(s.V);m=len(pts_loops[0]);k=len(pts_loops);ou,ov=R.random()*3,R.random()*3
        for L in pts_loops:s.V+=[tuple(p) for p in L]
        dist=[0]
        for i in range(k): dist.append(dist[-1]+(Vector(pts_loops[(i+1)%k][0])-Vector(pts_loops[i][0])).length)
        pd=[0]
        for j in range(m): pd.append(pd[-1]+(Vector(pts_loops[0][(j+1)%m])-Vector(pts_loops[0][j])).length)
        for i in range(k if closed_path else k-1):
            for j in range(m if closed_prof else m-1):
                a,b=n+i*m+j,n+i*m+(j+1)%m;c,d=n+((i+1)%k)*m+(j+1)%m,n+((i+1)%k)*m+j
                s.face([a,b,c,d],[(dist[i]*us+ou,pd[j]*us+ov),(dist[i]*us+ou,pd[j+1]*us+ov),(dist[i+1]*us+ou,pd[j+1]*us+ov),(dist[i+1]*us+ou,pd[j]*us+ov)],t)
    def obj(s,name,mat,bw=0,seg=2,smooth=False):
        o=mesh(name,s.V,s.F,s.U,s.T,mat,smooth)
        if bw: bevel(o,bw,seg)
        return o
# ---------- moulding helpers, wall plane given by origin and two axes
def rect_mould(b,O,U,W,N,w,h,prof,us=1.0):
    """profile (inward distance, height off the wall) swept round a rectangle, mitred"""
    O,U,W,N=map(Vector,(O,U,W,N));L=[]
    for sx,sy in((0,0),(1,0),(1,1),(0,1)):
        L.append([O+U*(d if sx==0 else w-d)+W*(d if sy==0 else h-d)+N*z for d,z in prof])
    for i in range(4): b.ring([L[i],L[(i+1)%4]],closed_path=False,us=us)
def line_mould(b,P0,P1,A,N,prof,us=1.0,tint=None):
    P0,P1,A,N=map(Vector,(P0,P1,A,N)); b.ring([[P0+A*d+N*z for d,z in prof],[P1+A*d+N*z for d,z in prof]],closed_path=False,us=us,tint=tint)
OGEE=[(0,0),(0,.018),(.006,.022),(.014,.022),(.02,.016),(.028,.008),(.036,.006),(.042,.006),(.045,0)]
def panel(b,O,U,W,N,w,h,stile=.09,raise_=.012):
    """frame and raised field"""
    O,U,W,N=map(Vector,(O,U,W,N)); f=.02
    def bx(u0,w0,u1,w1,z0,z1):
        M=Matrix((( U.x,W.x,N.x,O.x),(U.y,W.y,N.y,O.y),(U.z,W.z,N.z,O.z),(0,0,0,1))); b.box((u0,w0,z0),(u1,w1,z1),M)
    bx(0,0,stile,h,0,f);bx(w-stile,0,w,h,0,f);bx(stile,0,w-stile,stile,0,f);bx(stile,h-stile,w-stile,h,0,f)
    rect_mould(b,O+U*stile+W*stile+N*.001,U,W,N,w-2*stile,h-2*stile,OGEE)
    m=stile+.05;prof=[(0,.002),(.035,raise_),(.036,raise_+.002)]
    rect_mould(b,O+U*m+W*m,U,W,N,w-2*m,h-2*m,prof); k=m+.036; 
    M=Matrix((( U.x,W.x,N.x,O.x),(U.y,W.y,N.y,O.y),(U.z,W.z,N.z,O.z),(0,0,0,1))); b.box((k,k,0),(w-k,h-k,raise_+.002),M)
    b.box((stile,stile,-.002),(w-stile,h-stile,.003),M)
# ---------- materials
def nt(name):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;p=t.nodes['Principled BSDF'];return m,t,p
def nd(t,k,**kw):
    n=t.nodes.new(k)
    for a,b in kw.items():
        if a.startswith('i_'): n.inputs[a[2:].replace('_',' ')].default_value=b
        else: setattr(n,a,b)
    return n
IM={}
def img(p,cs='sRGB'):
    if (p,cs) not in IM: i=bpy.data.images.load(p,check_existing=False);i.colorspace_settings.name=cs;IM[p,cs]=i
    return IM[p,cs]
def wood(name,mul=(.5,.46,.42),sat=.8,val=1.0,rough=(.32,.55),bump=.12,coat=.25,var=.28,scale=1.0):
    m,t,p=nt(name);L=t.links;uv=nd(t,'ShaderNodeTexCoord');mp=nd(t,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(scale,scale,1);L.new(uv.outputs['UV'],mp.inputs['Vector'])
    im=nd(t,'ShaderNodeTexImage',image=img(SRC+'wood_color.jpg'));L.new(mp.outputs[0],im.inputs[0]);ro=nd(t,'ShaderNodeTexImage',image=img(SRC+'wood_roughness.jpg','Non-Color'));L.new(mp.outputs[0],ro.inputs[0])
    hs=nd(t,'ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=sat;L.new(im.outputs[0],hs.inputs['Color'])
    at=nd(t,'ShaderNodeAttribute',attribute_name='tint');mr=nd(t,'ShaderNodeMapRange');mr.inputs['From Min'].default_value=-1;mr.inputs['To Min'].default_value=val*(1-var);mr.inputs['To Max'].default_value=val*(1+var);L.new(at.outputs['Fac'],mr.inputs['Value']);L.new(mr.outputs[0],hs.inputs['Value'])
    mx=nd(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');mx.inputs[0].default_value=1;L.new(hs.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*mul,1);L.new(mx.outputs[2],p.inputs['Base Color'])
    rr=nd(t,'ShaderNodeMapRange');rr.inputs['To Min'].default_value=rough[0];rr.inputs['To Max'].default_value=rough[1];L.new(ro.outputs[0],rr.inputs['Value']);L.new(rr.outputs[0],p.inputs['Roughness'])
    bu=nd(t,'ShaderNodeBump');bu.inputs['Strength'].default_value=bump;bu.inputs['Distance'].default_value=.002;L.new(im.outputs[0],bu.inputs['Height']);L.new(bu.outputs[0],p.inputs['Normal'])
    p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.22;return m
def noisy(name,cols,scale=6,rough=.8,bump=.3,dist=.004,detail=8,bscale=None,metal=0,tintvar=.2,coord='Object',sheen=0,w=None):
    m,t,p=nt(name);L=t.links;tc=nd(t,'ShaderNodeTexCoord');n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail;L.new(tc.outputs[coord],n.inputs['Vector'])
    r=nd(t,'ShaderNodeValToRGB');e=r.color_ramp;e.elements[0].position=.3;e.elements[1].position=.7;e.elements[0].color=(*cols[0],1);e.elements[1].color=(*cols[-1],1)
    for i,c in enumerate(cols[1:-1]): x=e.elements.new(.3+.4*(i+1)/(len(cols)-1));x.color=(*c,1)
    L.new(n.outputs['Fac'],r.inputs[0]);hs=nd(t,'ShaderNodeHueSaturation');L.new(r.outputs[0],hs.inputs['Color']);at=nd(t,'ShaderNodeAttribute',attribute_name='tint');mr=nd(t,'ShaderNodeMapRange');mr.inputs['From Min'].default_value=-1;mr.inputs['To Min'].default_value=1-tintvar;mr.inputs['To Max'].default_value=1+tintvar;L.new(at.outputs['Fac'],mr.inputs['Value']);L.new(mr.outputs[0],hs.inputs['Value']);L.new(hs.outputs[0],p.inputs['Base Color'])
    n2=nd(t,'ShaderNodeTexNoise');n2.inputs['Scale'].default_value=bscale or scale*6;n2.inputs['Detail'].default_value=10;L.new(tc.outputs[coord],n2.inputs['Vector']);bu=nd(t,'ShaderNodeBump');bu.inputs['Strength'].default_value=bump;bu.inputs['Distance'].default_value=dist;L.new(n2.outputs['Fac'],bu.inputs['Height']);L.new(bu.outputs[0],p.inputs['Normal'])
    p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Sheen Weight'].default_value=sheen;p.inputs['Sheen Roughness'].default_value=.4;return m
def brass(name='brass',mul=(1,.95,.85),rough=.28):
    m,t,p=nt(name);L=t.links;tc=nd(t,'ShaderNodeTexCoord');mp=nd(t,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(3,3,3);L.new(tc.outputs['Object'],mp.inputs[0]);im=nd(t,'ShaderNodeTexImage',image=img(SRC+'brass_color.jpg'),projection='BOX',projection_blend=.3);L.new(mp.outputs[0],im.inputs[0])
    mx=nd(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');mx.inputs[0].default_value=1;L.new(im.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*mul,1);L.new(mx.outputs[2],p.inputs['Base Color']);p.inputs['Metallic'].default_value=1;p.inputs['Roughness'].default_value=rough;return m
def flat(name,c,rough=.6,metal=0,**k):
    m,t,p=nt(name);p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    for a,b in k.items():p.inputs[a.replace('_',' ')].default_value=b
    return m
def emit(name,c,s):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();e=nd(t,'ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=s;o=nd(t,'ShaderNodeOutputMaterial');t.links.new(e.outputs[0],o.inputs[0]);return m
def lathe(name,prof,mat,loc,n=48,M=None):
    V=[];F=[];U=[]
    for i in range(n):
        a=2*math.pi*i/n
        for r,z in prof:V.append((r*math.cos(a),r*math.sin(a),z))
    m=len(prof)
    for i in range(n):
        for j in range(m-1):
            F.append([i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+j+1,i*m+j+1]);U+=[(i/n*2,prof[j][1]),((i+1)/n*2,prof[j][1]),((i+1)/n*2,prof[j+1][1]),(i/n*2,prof[j+1][1])]
    o=mesh(name,V,F,U,[0]*len(F),mat,True);o.location=loc
    if M:o.matrix_world=M
    e=o.modifiers.new('e','EDGE_SPLIT');e.split_angle=math.radians(38);return o
def tube(name,pts,r,mat,n=12,closed=False):
    P=[Vector(p) for p in pts];V=[];F=[];U=[];k=len(P);up=Vector((0,0,1))
    for i,p in enumerate(P):
        d=(P[(i+1)%k]-P[i-1]) if closed or 0<i<k-1 else (P[1]-P[0] if i==0 else P[-1]-P[-2]);d.normalize();a=d.cross(up if abs(d.z)<.95 else Vector((1,0,0))).normalized();b=d.cross(a);rr=r[i] if hasattr(r,'__len__') else r
        for j in range(n):V.append(p+a*rr*math.cos(2*math.pi*j/n)+b*rr*math.sin(2*math.pi*j/n))
    for i in range(k if closed else k-1):
        for j in range(n):F.append([i*n+j,i*n+(j+1)%n,((i+1)%k)*n+(j+1)%n,((i+1)%k)*n+j]);U+=[(i*.1,j/n),(i*.1,(j+1)/n),(i*.1+.1,(j+1)/n),(i*.1+.1,j/n)]
    if not closed:F+=[list(range(n))[::-1],list(range((k-1)*n,k*n))];U+=[(0,0)]*(2*n)
    return mesh(name,V,F,U,[0]*len(F),mat,True)
def load(f,parent_scale=1,loc=(0,0,0),rot=0,drop=()):
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=GL+f);new=[o for o in bpy.data.objects if o not in old];C.view_layer.update()
    M=Matrix.Translation(loc)@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(parent_scale,4);out=[]
    for o in new:
        if o.type=='MESH' and not any(d in o.name for d in drop):
            w=o.matrix_world.copy();o.parent=None;o.animation_data_clear();o.matrix_world=M@w;out.append(o)
    for o in new:
        if o not in out:bpy.data.objects.remove(o)
    return out
