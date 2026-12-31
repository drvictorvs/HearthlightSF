"""Relief workshop: 2D designs become height fields, materials come from CC0 scans, light comes from Cycles."""
import numpy as np,cv2,math,os,time
import cairocffi as cairo
SRC='/work/art/src/'
_c={}
def tex(n):
    if n not in _c:_c[n]=cv2.imread(SRC+n+'.jpg').astype(np.float32)[...,::-1]/255
    return _c[n]
def lin(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a):a=np.clip(a,0,1);return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def hexl(s):return lin(np.array([int(s[i:i+2],16) for i in(0,2,4)],np.float32)/255)
def smooth(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def blur(a,s):return cv2.GaussianBlur(a.astype(np.float32),(0,0),s,borderType=cv2.BORDER_REFLECT)
class Piece:
    """W x H logical pixels, R samples per logical pixel."""
    def __init__(s,W,H,R=4,seed=1):
        s.W,s.H,s.R=W,H,R;s.w,s.h=int(round(W*R)),int(round(H*R));s.rng=np.random.default_rng(seed)
        y,x=np.mgrid[0:s.h,0:s.w].astype(np.float32);s.x=(x+.5)/R;s.y=(y+.5)/R
        s.z=np.zeros((s.h,s.w),np.float32);s.col=np.zeros((s.h,s.w,3),np.float32)+.02
        s.rough=np.full((s.h,s.w),.5,np.float32);s.metal=np.zeros_like(s.z);s.coat=np.zeros_like(s.z);s.alpha=np.ones_like(s.z)
    def noise(s,scale,seed=0,oct=3,ax=1.,ay=1.):
        r=np.random.default_rng(seed+77);out=np.zeros_like(s.z);amp=1;tot=0
        for o in range(oct):
            gw=max(2,int(s.W/scale*ax*2**o)+3);gh=max(2,int(s.H/scale*ay*2**o)+3)
            g=r.random((gh,gw)).astype(np.float32)
            out+=amp*cv2.remap(g,(s.x/scale*ax*2**o+.5).astype(np.float32),(s.y/scale*ay*2**o+.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);tot+=amp;amp*=.5
        return out/tot
    def sample(s,t,u,v):
        th,tw=t.shape[:2]
        return cv2.remap(t,np.mod(u,tw-1).astype(np.float32),np.mod(v,th-1).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    def mask(s,fn,ss=1):
        c=cairo.ImageSurface(cairo.FORMAT_A8,s.w,s.h);g=cairo.Context(c);g.scale(s.R,s.R);g.set_source_rgba(1,1,1,1);fn(g)
        st=c.get_stride();return np.frombuffer(bytes(c.get_data()),np.uint8).reshape(s.h,st)[:,:s.w].astype(np.float32)/255
    # materials: each returns nothing, painting where m>0
    def put(s,m,col,rough,metal=0.,coat=0.):
        m3=m[...,None];s.col=s.col*(1-m3)+col*m3;s.rough=s.rough*(1-m)+rough*m;s.metal=s.metal*(1-m)+metal*m;s.coat=s.coat*(1-m)+coat*m
    def wood(s,m,vert=None,k=4.5,ou=0,ov=0,tint='6b3416',dark=.55,relief=.10,coat=.7,contrast=2.1):
        """vert: 0..1 field, where the grain runs vertically"""
        def one(u,v):
            c=s.sample(tex('wood_color'),u,v);l=c.mean(2);return (l-.27)/.27
        wob=(s.noise(60,5)-.5)*46
        gh=one(s.x*k+ou,s.y*k*1.15+ov+wob);g=gh
        if vert is not None:
            gv=one(s.y*k+ou+611,s.x*k*1.15+ov+307+wob);g=gh*(1-vert)+gv*vert
        fine=(s.noise(1.6,9,2,ax=.10,ay=1.)-.5) if vert is None else ((s.noise(1.6,9,2,ax=.10,ay=1.)-.5)*(1-vert)+(s.noise(1.6,19,2,ax=1.,ay=.10)-.5)*vert)
        g=np.clip(g*contrast+fine*.55,-1.2,1.4)
        base=hexl(tint);c=base*(np.exp(g*.78)[...,None]);c=c*np.array([1,.93,.86])**(np.clip(-g,0,2)[...,None]*1.6)
        big=s.noise(90,31,2)-.5;c=c*np.exp(big*.55)[...,None]
        c=c*(1-dark*.0)
        s.put(m,c.astype(np.float32),np.clip(.42-.10*g,.25,.6),0,coat)
        s.z+=m*relief*(np.clip(g,-1,1)*.5+fine*.6)
        s._g=g
    def brass(s,m,k=5.,ou=0,ov=0,tint='d3ab66',rough=.24,wear=.35):
        c=s.sample(tex('brass_color'),s.x*k+ou,s.y*k+ov).mean(2);r=s.sample(tex('brass_roughness'),s.x*k+ou,s.y*k+ov).mean(2)
        cl=(c-c.mean())/max(c.std(),1e-3);base=hexl(tint)
        s.put(m,(base*np.exp(np.clip(cl,-3,2)*wear*.42)[...,None]).astype(np.float32),np.clip(rough+(r-r.mean())*.9-cl*.02,.09,.75),1.,0)
        s.z+=m*cl*.012
    def leather(s,m,tint='1c3038',cell=1.15,depth=.10,gloss=.42,grain=.50):
        from scipy.spatial import cKDTree
        n=int(s.W*s.H/(cell*cell)*1.15);p=s.rng.random((n,2))*[s.W+8,s.H+8]-4
        wx=(s.noise(14,41)-.5)*5;wy=(s.noise(14,42)-.5)*5
        q=np.stack([(s.x+wx).ravel(),((s.y+wy)*1.18).ravel()],1);p[:,1]*=1.18
        d,_=cKDTree(p).query(q,k=2,workers=2);f=(d[:,1]-d[:,0]).reshape(s.h,s.w).astype(np.float32)/cell
        pebble=smooth(0,.62,f);crease=1-smooth(0,.20,f)
        v=s.noise(46,43,3)-.5;w=s.noise(5,44,2)-.5
        c=hexl(tint)*np.exp((pebble-.6)*grain+v*1.5+w*grain)[...,None]
        s.put(m,c.astype(np.float32),np.clip(gloss+.18*crease-.12*(pebble-.5)-v*.2,.2,.9),0,.12)
        s.z+=m*depth*(pebble*(.75+.6*w)-.4)
    def gild(s,m,depth=-.22,tint='dcb468',worn=.55,seed=3):
        """Gold tooling pressed into the surface, rubbed thin in places"""
        k=s.noise(3.2,seed,3)*.6+s.noise(18,seed+5,2)*.4
        keep=m*(1-worn*smooth(.52,.80,k)*.9)
        s.brass(keep,k=4,ou=seed*200,tint=tint,rough=.27,wear=.4);s.z+=blur(m,.35*s.R/2)*depth
        return keep
    def patina(s,r=1.6,amt=1.1,edge=.55,col='1b0e07',grime=.8):
        c=blur(s.z,r*s.R)-s.z;c2=blur(s.z,.45*s.R)-s.z
        k=np.clip(c*amt+c2*amt*1.4,0,1);n=.65+.7*s.noise(6,71,3);k=np.clip(k*n,0,.93)*grime
        s.col=s.col*(1-k[...,None])+hexl(col)*k[...,None]*.6;s.rough=s.rough+(.78-s.rough)*k*.8;s.metal=s.metal*(1-k*.75);s.coat*=1-k*.8
        e=np.clip(-c2*edge*3,0,1)[...,None];s.col=s.col*(1+e*.55);s.rough=np.clip(s.rough*(1-.35*e[...,0]),.08,1)
# --- geometry helpers
def poly_field(p,pts):
    """distance inside a convex polygon (clockwise on screen), index of the nearest edge, run along it, edge length"""
    best=np.full(p.z.shape,1e9,np.float32);idx=np.zeros(p.z.shape,np.int32);run=np.zeros_like(best);ln=np.zeros_like(best)
    n=len(pts)
    for i in range(n):
        (ax,ay),(bx,by)=pts[i],pts[(i+1)%n];L=math.hypot(bx-ax,by-ay);tx,ty=(bx-ax)/L,(by-ay)/L
        d=(-(p.x-ax)*ty+(p.y-ay)*tx);r=(p.x-ax)*tx+(p.y-ay)*ty;m=d<best
        best=np.where(m,d,best);idx=np.where(m,i,idx);run=np.where(m,r,run);ln=np.where(m,L,ln)
    return best,idx,run,ln
def octagon(x,y,w,h,c):
    return [(x+c,y),(x+w-c,y),(x+w,y+c),(x+w,y+h-c),(x+w-c,y+h),(x+c,y+h),(x,y+h-c),(x,y+c)]
def profile(d,pts):
    """pts: (distance,height,kind) kind of the segment that ends here: l line, o ogee, q convex quarter, c cove, k convex falling"""
    z=np.full_like(d,pts[0][1])
    for (a,ha,_),(b,hb,k) in zip(pts,pts[1:]):
        t=np.clip((d-a)/(b-a),0,1)
        f={'l':t,'o':t*t*(3-2*t),'q':np.sqrt(np.clip(1-(1-t)**2,0,1)),'c':1-np.sqrt(np.clip(1-t*t,0,1))}[k]
        z=np.where(d>=a,ha+(hb-ha)*f,z)
    return z
def beads(d,run,ln,c,r,period,tan=.414):
    L=ln-2*c*tan;n=np.maximum(np.round(L/period),1);p=np.maximum(L/n,.1);u=(run-c*tan)/p
    ds=(u-np.floor(u)-.5)*p;q=r*r-(ds*ds+(d-c)**2);return np.sqrt(np.clip(q,0,None))*((u>0)&(u<n))
# --- the renderer
_ready=False
def render(p,out,scale=2,spp=96,key=1.,env=.55,stage=None,ssr=2,post=None,exposure=1.,zs=1.,crop=None,warm=1.,save=True):
    import bpy;t0=time.time()
    if not np.isfinite(p.z).all():raise ValueError('z')
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';cy.samples=spp;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.012
    cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_input_passes='RGB_ALBEDO_NORMAL';cy.denoising_prefilter='ACCURATE'
    cy.max_bounces=5;cy.diffuse_bounces=3;cy.glossy_bounces=3;cy.transmission_bounces=0;cy.caustics_reflective=False;cy.sample_clamp_indirect=4
    sc.render.threads_mode='FIXED';sc.render.threads=2
    h,w=p.z.shape;R=p.R
    me=bpy.data.meshes.new('m');n=w*h
    co=np.empty((n,3),np.float32);co[:,0]=p.x.ravel();co[:,1]=-p.y.ravel();co[:,2]=(p.z*zs).ravel()
    a=(np.arange(h-1)[:,None]*w+np.arange(w-1)[None]).ravel().astype(np.int32)
    quad=np.stack([a,a+w,a+w+1,a+1],1).ravel();me.vertices.add(n);me.vertices.foreach_set('co',co.ravel())
    me.loops.add(len(quad));me.loops.foreach_set('vertex_index',quad);me.polygons.add(len(a));me.polygons.foreach_set('loop_start',np.arange(0,len(quad),4,dtype=np.int32))
    uv=me.uv_layers.new(name='uv');U=np.empty((len(quad),2),np.float32);U[:,0]=((quad%w)+.5)/w;U[:,1]=1-((quad//w)+.5)/h;uv.data.foreach_set('uv',U.ravel())
    me.update(calc_edges=True);me.shade_smooth()
    ob=bpy.data.objects.new('o',me);sc.collection.objects.link(ob)
    mt=bpy.data.materials.new('x');mt.use_nodes=True;nt=mt.node_tree;bs=nt.nodes['Principled BSDF']
    def img(nm,arr):
        im=bpy.data.images.new(nm,w,h,alpha=False,float_buffer=True);im.colorspace_settings.name='Non-Color'
        b=np.ones((h,w,4),np.float32);b[...,:3]=arr if arr.ndim==3 else arr[...,None];im.pixels.foreach_set(b[::-1].ravel());im.update()
        nd=nt.nodes.new('ShaderNodeTexImage');nd.image=im;nd.interpolation='Linear';nd.extension='EXTEND';return nd
    nt.links.new(img('c',np.clip(p.col,0.0004,1)).outputs[0],bs.inputs['Base Color'])
    sp=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(img('r',np.dstack([np.clip(p.rough,.05,1),np.clip(p.metal,0,1),np.clip(p.coat,0,1)])).outputs[0],sp.inputs[0])
    nt.links.new(sp.outputs[0],bs.inputs['Roughness']);nt.links.new(sp.outputs[1],bs.inputs['Metallic']);nt.links.new(sp.outputs[2],bs.inputs['Coat Weight'])
    bs.inputs['Coat Roughness'].default_value=.16;bs.inputs['Coat IOR'].default_value=1.36;bs.inputs['Specular IOR Level'].default_value=.16
    me.materials.append(mt)
    wd=bpy.data.worlds.new('w');sc.world=wd;wd.use_nodes=True;wn=wd.node_tree;bg=wn.nodes['Background'];e=wn.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(SRC+'interior.exr')
    mp=wn.nodes.new('ShaderNodeMapping');tc=wn.nodes.new('ShaderNodeTexCoord');mp.inputs['Rotation'].default_value=(math.radians(62),0,math.radians(150))
    wn.links.new(tc.outputs['Generated'],mp.inputs[0]);wn.links.new(mp.outputs[0],e.inputs[0]);wn.links.new(e.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=env
    D=max(p.W,p.H);cx,cy_=p.W/2,-p.H/2
    if stage:cx,cy_,D=stage
    def area(x,y,z,sz,sy,pw,col):
        l=bpy.data.lights.new('l','AREA');l.shape='RECTANGLE';l.size=sz;l.size_y=sy;l.energy=pw;l.color=col;o=bpy.data.objects.new('l',l);sc.collection.objects.link(o);o.location=(x,y,z)
        import mathutils;o.rotation_euler=(mathutils.Vector((cx,cy_,0))-o.location).to_track_quat('-Z','Y').to_euler()
    q=D*D
    area(cx-D*.55,cy_+D*1.0,D*.95,D*.55,D*.16,q*15*key,(1,.80,.56))          # library lamp, from the upper left
    area(cx+D*.9,cy_+D*.35,D*.7,D*.5,D*.5,q*2.0*key,(.62,.80,1))               # cool window fill
    area(cx+D*.10,cy_+D*.42,D*1.5,D*.95,D*.13,q*3.6*key,(1,.90,.76))          # long soft box for polished edges
    ca=bpy.data.cameras.new('c');ca.type='ORTHO';co=bpy.data.objects.new('c',ca);sc.collection.objects.link(co);sc.camera=co
    x0,y0,x1,y1=crop or(0,0,p.W,p.H);cw,ch=x1-x0,y1-y0
    co.location=((x0+x1)/2,-(y0+y1)/2,300);ca.ortho_scale=max(cw,ch);ca.clip_end=2000
    sc.render.resolution_x=int(round(cw*scale*ssr));sc.render.resolution_y=int(round(ch*scale*ssr));sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Raw';sc.render.image_settings.file_format='OPEN_EXR';sc.render.image_settings.color_depth='32';f='/work/tmp/forge%d.exr'%os.getpid();sc.render.filepath=f
    sc.cycles.pixel_filter_type='BLACKMAN_HARRIS';bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(f);im.colorspace_settings.name='Non-Color';A=np.empty(len(im.pixels),np.float32);im.pixels.foreach_get(A);H2,W2=im.size[1],im.size[0];A=A.reshape(H2,W2,-1)[::-1,:,:3]*exposure
    A=cv2.resize(A,(int(round(cw*scale)),int(round(ch*scale))),interpolation=cv2.INTER_AREA)
    # filmic shoulder, then sRGB
    A=np.maximum(A,0);l=A.max(2,keepdims=True)+1e-6;t=l*(1+l/6.)/(1+l*.82);B=A/l*t;B=B+(np.clip(t-.72,0,1)*.45)*(t-B)
    B=srgb(B)
    al=cv2.resize(p.alpha,(p.w,p.h));al=al[int(y0*R):int(y1*R),int(x0*R):int(x1*R)];al=cv2.resize(al,(B.shape[1],B.shape[0]),interpolation=cv2.INTER_AREA)
    o=np.dstack([B,al]).astype(np.float32)
    if post:o=post(o)
    if save:cv2.imwrite(out,cv2.cvtColor((np.clip(o,0,1)*255+.5).astype(np.uint8),cv2.COLOR_RGBA2BGRA))
    print(os.path.basename(out),o.shape,'%.1fs'%(time.time()-t0),flush=True);return o

def outside(p,pts):
    """distance outside a convex polygon with true mitres; run is measured from the middle of the side"""
    best=np.full(p.z.shape,-1e9,np.float32);idx=np.zeros(p.z.shape,np.int32);run=np.zeros_like(best);ln=np.zeros_like(best);n=len(pts)
    for i in range(n):
        (ax,ay),(bx,by)=pts[i],pts[(i+1)%n];L=math.hypot(bx-ax,by-ay);tx,ty=(bx-ax)/L,(by-ay)/L
        d=((p.x-ax)*ty-(p.y-ay)*tx);r=(p.x-ax)*tx+(p.y-ay)*ty-L/2;m=d>best
        best=np.where(m,d,best);idx=np.where(m,i,idx);run=np.where(m,r,run);ln=np.where(m,L,ln)
    return best,idx,run,ln
def window(x0,y0,w,h,R,seed=1):
    """a Piece that looks at part of a larger design"""
    p=Piece(w,h,R,seed);p.x+=x0;p.y+=y0;p.ox,p.oy=x0,y0
    m0=p.mask
    def mask(fn):
        def g2(g):g.translate(-x0,-y0);fn(g)
        return m0(g2)
    p.mask=mask;return p
def unshift(p):p.x-=p.ox;p.y-=p.oy;return p
