import sys;sys.path.insert(0,'/work/fireside')
from props import *
import props,bmesh
from cam2 import cam_blender
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
OPT=dict(a.split('=') for a in sys.argv[1:] if '=' in a);W0=int(OPT.get('w',960));SPP=int(OPT.get('spp',32));OUT=OPT.get('out','/work/fireside/p.exr')
import old
from old import stonemat,logmat,cutmat
mats();H=2.93;XR=6.3;YF=-8.6
wal=wood('wal',(.098,.043,.0215),1.0,1,(.24,.44),.22,.42,.18,ct=1.75,fine=.33);walD=wood('walD',(.056,.0245,.0125),1.0,1,(.27,.46),.22,.32,.14,ct=1.75,fine=.33)

def plastermat(name,c,k=.10):
    m,t,p=nt(name);L=t.links;tc=nd(t,'ShaderNodeTexCoord');n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.7;n.inputs['Detail'].default_value=7;n.inputs['Roughness'].default_value=.60;L.new(tc.outputs['Object'],n.inputs[0]);q=nd(t,'ShaderNodeMapRange');q.inputs['From Min'].default_value=.3;q.inputs['From Max'].default_value=.7;q.inputs['To Min'].default_value=1-k;q.inputs['To Max'].default_value=1+k;L.new(n.outputs[0],q.inputs[0]);h=nd(t,'ShaderNodeHueSaturation');h.inputs['Color'].default_value=(*c,1);L.new(q.outputs[0],h.inputs['Value']);L.new(h.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.93;p.inputs['Specular IOR Level'].default_value=.25;pr=None
    for sc,di,st,s_ in((5,.006,.30,(1,1,.55)),(34,.0022,.42,(1,1,.5)),(210,.0007,.35,(1,1,1))):
        mp=nd(t,'ShaderNodeMapping');mp.inputs['Scale'].default_value=s_;mp.inputs['Rotation'].default_value=(0,.5,0);L.new(tc.outputs['Object'],mp.inputs[0]);nn=nd(t,'ShaderNodeTexNoise');nn.inputs['Scale'].default_value=sc;nn.inputs['Detail'].default_value=7;nn.inputs['Distortion'].default_value=.6;L.new(mp.outputs[0],nn.inputs[0]);bu=nd(t,'ShaderNodeBump');bu.inputs['Strength'].default_value=st;bu.inputs['Distance'].default_value=di;L.new(nn.outputs[0],bu.inputs['Height'])
        if pr:L.new(pr.outputs[0],bu.inputs['Normal'])
        pr=bu
    L.new(pr.outputs[0],p.inputs['Normal']);return m
plaster=plastermat('plasterW',(.345,.218,.146));ceilM=plastermat('ceilW',(.46,.335,.245),.06);brickM=stonemat('brickM',(.150,.062,.036),.55,1.0);slate=stonemat('slate',(.052,.050,.050),.18,.5);mortar=flat('mortar',(.050,.034,.026),.95)
iron=noisy('iron',[(.012,.012,.013),(.022,.021,.021)],20,.42,.3,.001,metal=.6);cast=noisy('cast',[(.0085,.009,.0105),(.016,.0165,.018)],9,.56,.35,.0015,bscale=90);lead=flat('leadM',(.030,.026,.022),.36,.85)
U,Wz,N=(1,0,0),(0,0,1),(0,-1,0);WU,WN=(0,1,0),(1,0,0)
# richer mouldings: (inwards, off the wall)
BOL=[(0,0),(0,.014),(.004,.020),(.012,.026),(.022,.027),(.031,.022),(.036,.016),(.038,.0165),(.041,.018),(.046,.013),(.052,.006),(.060,.003),(.064,0)]
CROWN=[(0,.175),(.022,.175),(.026,.168),(.032,.160),(.050,.152),(.072,.134),(.090,.108),(.104,.086),(.112,.078),(.122,.076),(.126,.066),(.150,.064),(.156,.058),(.168,.046),(.186,.040),(.196,.040),(.200,.030),(.262,.028),(.268,.022),(.280,.012),(.292,.010),(.296,0)]
RAIL=[(0,0),(0,.040),(.010,.044),(.018,.044),(.024,.036),(.030,.026),(.044,.020),(.058,.018),(.062,.010),(.066,0)]
BASEP=[(0,0),(0,.012),(.010,.016),(.020,.024),(.030,.026),(.034,.030),(.170,.030),(.170,0)]
def fbox(b,O,U,Wv,N,u0,w0,u1,w1,z0,z1,**k):
    O,U,Wv,N=map(Vector,(O,U,Wv,N));b.box((u0,w0,z0),(u1,w1,z1),Matrix(((U.x,Wv.x,N.x,O.x),(U.y,Wv.y,N.y,O.y),(U.z,Wv.z,N.z,O.z),(0,0,0,1))),**k)
def frame(b,O,U,Wv,N,w,h,L,z=.022,field=.010):
    """framework of w x h with openings L=[(u0,w0,u1,w1)], each with a bold moulding and a raised field"""
    us=sorted({0,w}|{q for r in L for q in(r[0],r[2])});ws=sorted({0,h}|{q for r in L for q in(r[1],r[3])})
    inn=lambda a,c:any(r[0]-1e-6<=a and a<=r[2]+1e-6 and r[1]-1e-6<=c and c<=r[3]+1e-6 for r in L)
    for i in range(len(us)-1): # stiles run through, rails sit between them
        mu=(us[i]+us[i+1])/2;col=[(ws[j],ws[j+1]) for j in range(len(ws)-1) if not inn(mu,(ws[j]+ws[j+1])/2)];m=[]
        for a,c in col:
            if m and abs(m[-1][1]-a)<1e-6:m[-1]=(m[-1][0],c)
            else:m.append((a,c))
        for a,c in m:fbox(b,O,U,Wv,N,us[i]+.0004,a+.0004,us[i+1]-.0004,c-.0004,-.01,z-(.0009 if len(m)>1 else 0))
    O_,U_,W_,N_=map(Vector,(O,U,Wv,N))
    for u0,w0,u1,w1 in L:
        rect_mould(b,O_+U_*(u0-.012)+W_*(w0-.012)+N_*(z-.004),U,Wv,N,u1-u0+.024,w1-w0+.024,BOL);fbox(b,O,U,Wv,N,u0,w0,u1,w1,-.012,.0015);m=.085
        if 0:
            rect_mould(b,O_+U_*(u0+m)+W_*(w0+m),U,Wv,N,u1-u0-2*m,w1-w0-2*m,[(0,.0012),(.004,.0050),(.045,field+.004),(.047,field+.0065)]);k=m+.0465;fbox(b,O,U,Wv,N,u0+k,w0+k,u1-k,w1-k,0,field+.0062)
def shell():
    r2=math.sqrt(.5);w=.122;n=6;b=B();ang=math.pi/4
    for k in range(-75,75):
        for m in range(-14,15):
            ox,oy=k+m*n,k-m*n
            for lo,hi in(((ox,oy),(ox+n,oy+1)),((ox+n,oy+1-n),(ox+n+1,oy+1))):
                cx,cy=(lo[0]+hi[0])/2*w,(lo[1]+hi[1])/2*w;x=(cx-cy)*r2+3;y=(cx+cy)*r2-4
                if -.5<x<6.6 and -8.4<y<.35:
                    M=Matrix.Translation((3,-4,0))@Matrix.Rotation(ang,4,'Z');g=.0014;b.box((lo[0]*w+g,lo[1]*w+g,-.02),(hi[0]*w-g,hi[1]*w-g,R.uniform(-.0006,.0004)),M)
    fl=b.obj('floor',props.M['floor']);bevel(fl,.0013,1);mesh('sub',[(-.3,YF,-.012),(XR,YF,-.012),(XR,.3,-.012),(-.3,.3,-.012)],[[0,1,2,3]],mat=flat('gap',(.008,.004,.003),1))
    b=B();b.box((-.3,YF,H),(XR,.3,H+.1),tint=0);b.obj('ceil',ceilM)
    b=B();b.box((XR,YF,0),(XR+.1,.3,H),tint=0);b.box((-.3,YF-.1,0),(XR,YF,H),tint=0);b.box((-.32,YF,0),(-.02,-4.55,H),tint=0);b.obj('far',walD)
# ------------------------------------------------ the window wall (x=0, room at x>0). t runs away from the corner
LIGHTS=[(.55,.95),(1.07,2.08),(2.25,2.62)];Z0,Z1=.17,2.635
def lattice(o0,U,Wv,w,h,nd_,Hd,rad,mt,mb,bar=False,rb=.019,edge=True):
    """crossed bars over a w x h opening, a boss at each crossing"""
    o0,U,Wv=map(Vector,(o0,U,Wv));N_=U.cross(Wv);D=w/nd_;off=(h%Hd)/2-Hd/2;sl=Hd/D
    for sg in(1,-1):
        k=-40
        while k<40:
            c=off+k*Hd # z = c + sg*sl*u
            us=[0,w]+[((q-c)/(sg*sl)) for q in(0,h)];us=sorted(u for u in us if -1e-6<=u<=w+1e-6 and -1e-6<=c+sg*sl*u<=h+1e-6)
            if len(us)>=2 and us[-1]-us[0]>.02:tube('lat',[o0+U*q+Wv*(c+sg*sl*q)+N_*(.004*sg) for q in(us[0],us[-1])],rad,mt,10)
            k+=1
    if bar:tube('lat',[o0+U*w/2,o0+U*w/2+Wv*h],rad*1.1,mt,10)
    for i in range(0,2*nd_+1):
        for j in range(-4,60):
            z=off+j*Hd/2
            if (i+j)%2==0 and .03<z<h-.03:
                e=i in(0,2*nd_)
                if e and not edge:continue
                lathe('boss',[(0,rb*.62),(rb*.45,rb*.52),(rb*.75,rb*.32),(rb*.82,rb*.12),(rb,rb*.05),(rb,-rb*.3),(0,-rb*.3)],mb,(0,0,0),20,Matrix.Translation(o0+U*(i*D/2)+Wv*z+N_*rad)@N_.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Scale(.62 if e else 1,4))
def windows():
    b=B();Lm=B()
    # frame: mullions, head, sill; the light openings step back to the lattice
    ts=[(.0,.55),(.95,1.07),(2.08,2.25),(2.62,2.90)]
    for a,c in ts:b.box((-.15,-c,Z0-.03),(.0,-a,Z1+.02),grain=2)
    b.box((-.15,-2.90,Z1+.0204),(.0,0,H),grain=1);b.box((-.15,-2.90,-.02),(.0,0,Z0-.0304),grain=1)
    for a,c in LIGHTS:
        rect_mould(b,(0,-c-.030,Z0-.030),WU,Wz,WN,c-a+.060,Z1-Z0+.060,[(0,.0005),(0,.016),(.006,.022),(.016,.024),(.024,.018),(.028,.006),(.032,-.004),(.034,-.040),(.040,-.046),(.048,-.048),(.050,-.090)]) # inner edge lies .02 inside
        q=.021;rect_mould(Lm,(0,-c+q,Z0+q),WU,Wz,WN,c-a-2*q,Z1-Z0-2*q,[(-.004,-.070),(.012,-.070),(.014,-.074),(.014,-.10),(-.004,-.10)])
    b.box((.0,-2.90,Z0-.115),(.075,-.03,Z0-.062));b.box((.0,-2.90,.0),(.030,-.03,Z0-.1154)) # sill board and skirting
    for a,c in((.95,1.07),(2.08,2.25)): # slim half columns on the mullions
        m=-(a+c)/2;hw=(c-a)/2-.034
        line_mould(b,(.0,m-hw,Z0-.06),(.0,m-hw,Z1+.03),(0,1,0),WN,[(0,0),(0,.012),(hw*.35,.026),(hw*.8,.032),(hw,.033),(hw*1.2,.032),(hw*1.65,.026),(hw*2,.012),(hw*2,0)])
    # broad pilaster between the window and the panelling
    P=[(0,0),(0,.050),(.006,.056),(.022,.056),(.028,.050),(.034,.044),(.046,.042),(.050,.036)]
    b.box((.0,-2.865,.0),(.052,-2.655,.30));b.box((.0,-2.860,.3004),(.046,-2.660,H-.29))
    for q in(-2.835,-2.79,-2.745,-2.70):b.box((.046,q-.015,.36),(.056,q+.015,H-.36))
    # entablature and crown over the whole wall
    line_mould(b,(0,-4.6,H),(0,.0,H),(0,0,-1),WN,CROWN);line_mould(b,(0,-4.6,H-.292),(0,0,H-.292),(0,0,-1),WN,[(0,.004),(0,.022),(.006,.028),(.016,.028),(.022,.020),(.030,.008),(.036,0)])
    o=b.obj('winwood',wal,.0022);Lm.obj('sash',lead)
    for a,c in LIGHTS:
        wide=c-a>.6;lattice((-.085,-c+.02,Z0+.02),(0,1,0),(0,0,1),c-a-.04,Z1-Z0-.04,2 if wide else 1,.60,.0068 if wide else .0062,lead,props.M['brD'],bar=wide)
def panelling():
    b=B();T0,T1=2.90,4.60;w=T1-T0;O=(0,-T1,0) # u=0 at the far left
    X=[(.10,.53),(.64,1.17-.0)] ;X=[(w-.555-.0,w-.03-.0),(w-1.20,w-.665),(w-1.70+.02,w-1.31)]
    L=[]
    for a,c in X:L+=[(a,.17,c,.58),(a,.74,c,2.20),(a,2.31,c,2.62)]
    frame(b,O,WU,Wz,WN,w,H-.05,L,.020);b.box((0,-T1,0),(.034,-T0,.13));line_mould(b,(.020,-T1,.70),(.020,-T0,.70),(0,0,-1),WN,[(0,0),(0,.020),(.008,.026),(.016,.026),(.022,.018),(.034,.010),(.040,0)]);b.obj('panels',walD,.0018)
# ------------------------------------------------ the fireplace wall (y=0, room at y<0)
OX0,OX1,OZ0,OZ1=2.12,3.52,.26,1.04;SX0,SX1,SZ1=2.00,3.64,1.16
def firewall():
    # plaster, with the hole for the fire
    b=B()
    for lo,hi in(((1.86,-.0,0),(SX0+.05,.12,H)),((SX1-.05,0,0),(XR,.12,H)),((SX0+.05,0,SZ1-.05),(SX1-.05,.12,H)),((SX0+.05,0,0),(SX1-.05,.12,OZ0-.08))):b.box(lo,hi,tint=0)
    b.obj('plaster',plaster);b=B()
    line_mould(b,(1.86,0,H),(XR,0,H),(0,0,-1),N,CROWN)
    # pilasters
    def pil(x0,x1,fl=4,dep=.055):
        b.box((x0,-dep,0),(x1,.05,H-.20),grain=2);b.box((x0-.012,-dep-.016,0),(x1+.012,-dep+.02,.27));line_mould(b,(x0-.016,-dep,.27),(x1+.016,-dep,.27),(0,0,1),N,[(0,.018),(.008,.022),(.018,.020),(.026,.012),(.040,.004),(.046,0)])
        line_mould(b,(x0-.016,-dep,.97),(x1+.016,-dep,.97),(0,0,-1),N,RAIL)
        w=(x1-x0);p=(w-.05)/fl
        for i in range(fl):
            c=x0+.025+p*(i+.5)
            for z0,z1 in((.36,.86),(1.03,H-.40)):b.box((c-p*.34,-dep-.011,z0),(c+p*.34,-dep+.004,z1),grain=2)
        line_mould(b,(x0-.012,-dep,H-.33),(x1+.012,-dep,H-.33),(0,0,-1),N,[(0,0),(0,.020),(.008,.024),(.014,.018),(.022,.006),(.028,0)])
    pil(1.51,1.86);pil(.02,.27,3)
    # frieze and crown over the case
    b.box((.0,-.030,2.505),(1.88,.05,H));line_mould(b,(0,-.03,H),(1.88+.02,-.03,H),(0,0,-1),N,CROWN);cap=[(1.90,-.03-z,H-d) for d,z in CROWN]+[(1.90,.02,H-.296),(1.90,.02,H)];mesh('cap',cap,[list(range(len(cap)))],[(p[1]*2,p[2]*2) for p in cap],[0],wal)
    b.box((.27,-.052,2.44),(1.51,.02,2.5046));line_mould(b,(.0,-.03,2.62),(1.88,-.03,2.62),(0,0,-1),N,[(0,0),(0,.050),(.010,.056),(.020,.052),(.030,.038),(.044,.030),(.060,.028),(.066,.016),(.080,.008),(.086,0)])
    # low panelling beside the fire
    for x0,x1,L in((1.86,SX0,[]),(SX1,XR,[(.07,.17,.60,.80),(.72,.17,1.25,.80),(1.37,.17,1.90,.80)])):
        if L:frame(b,(x0,-.012,0),U,Wz,N,x1-x0,.93,L,.016)
        else:b.box((x0,-.028,0),(x1,.01,.93),grain=2)
        line_mould(b,(x0,-.026,.965),(x1,-.026,.965),(0,0,-1),N,RAIL);b.box((x0,-.045,.0),(x1,.0,.13));b.box((x0,-.030,.9652),(x1,.0,.975))
    b.obj('fwood',wal,.002)
    # the stepped iron surround
    b=B();P=[(0,.0),(0,.058),(.006,.064),(.026,.064),(.031,.058),(.034,.050),(.038,.048),(.060,.046),(.064,.040),(.068,.030),(.074,.028),(.098,.026),(.102,.020),(.108,.012),(.120,.010),(.1205,-.10)]
    rect_mould(b,(SX0,0,.14),U,Wz,N,SX1-SX0,SZ1-.14,P);b.box((SX0-.010,-.078,0),(SX1+.010,.05,.138));b.obj('surround',cast,.0025)
    # slate hearth
    b=B();x=SX0-.14;xs=np.linspace(SX0-.14,SX1+.14,5)
    for a,c in zip(xs,xs[1:]):b.box((a+.0015,-.42,.0),(c-.0015,-.02,.016),tint=R.uniform(-1,1))
    b.obj('hearth',slate,.004,2)
def firebox():
    global r;r=random.Random(4);b=B();bw,bh=.225,.068;yB=.52;FCx=(OX0+OX1)/2;sp=.15
    VV=[];FF=[];TT=[];nn=[0]
    def bricks(P0,P1,zz0,zz1):
        P0=np.array([*P0,0.]);P1=np.array([*P1,0.]);L=np.linalg.norm(P1-P0);U_=(P1-P0)/L;N_=np.array([U_[1],-U_[0],0]);j=0;z=zz0
        while z<zz1:
            hh=bh+r.uniform(-.004,.004);s=-(j%2)*bw/2+r.uniform(-.012,.012)
            while s<L:
                w=bw*r.uniform(.88,1.12);a,c=max(s,0)+.0035,min(s+w,L)-.0035
                if c-a>.02:
                    nx,nz=max(6,int((c-a)/.0042)),int(hh/.0042);gu,gv=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,nz+1),indexing='ij');x=a+(c-a)*gu;zz=z+.0035+(hh-.007)*gv;e=np.minimum.reduce([gu*(c-a),(1-gu)*(c-a),gv*(hh-.007),(1-gv)*(hh-.007)]);k=r.random()*99
                    q=np.stack([x*1.0+k,zz*1.0,0*x+k*2],-1);n1=nz3(q,26,3,3).reshape(x.shape);n2=nz3(q,92,4,3).reshape(x.shape);chip=np.clip(nz3(q,17,6,2).reshape(x.shape)-1.0,0,1)
                    rd=.010*(1+.5*n1);f=1-np.clip(1-e/np.maximum(rd,.003),0,1)**2;d=.0045*n1+.0019*n2-.012*chip*np.clip(1.4-e/.02,0,1)+r.uniform(-.005,.007);D=-.020+(.020+.0)*f+d;tl=r.uniform(-.02,.02);D=D+tl*(gu-.5)*(c-a)
                    P=P0+U_*x[...,None]+N_*D[...,None];P[...,2]=zz+.0016*n1*(e>.002);VV.append(P.reshape(-1,3));FF.append(gridF(nx+1,nz+1)+nn[0]);nn[0]+=P.shape[0]*P.shape[1];mp=P0+U_*((a+c)/2);soot=max(0,1.15-math.hypot((mp[0]-FCx)/.60,(z-.78)/.55,(mp[1]-yB)/.45));TT.append(np.full(x.size,r.uniform(-.55,.85)-1.0*soot)+.25*n1.ravel())
                s+=w
            z+=hh;j+=1
    bricks((OX0+sp,yB),(OX1-sp,yB),OZ0,1.45);bricks((OX0-.02,.03),(OX0+sp,yB),OZ0,1.45);bricks((OX1-sp,yB),(OX1+.02,.03),OZ0,1.45);fmesh('firebrick',np.concatenate(VV),np.concatenate(FF),brickM,attrs={'tint':np.concatenate(TT)})
    b=B();b.box((OX0-.1,yB+.016,.1),(OX1+.1,yB+.05,1.6),tint=0);
    for sg,x0,x1 in((-1,OX0-.02,OX0+sp),(1,OX1+.02,OX1-sp)):
        d_=Vector((x1-x0,yB-.03,0));L_=d_.length;d_.normalize();n_=Vector((d_.y,-d_.x,0))*(-sg)
        if n_.x*sg<0:n_=-n_
        b.box((0,-.045,OZ0-.1),(L_,.0-.027,1.46),Matrix(((d_.x,-n_.x,0,x0),(d_.y,-n_.y,0,.03),(0,0,1,0),(0,0,0,1))),tint=0)
    b.obj('fbm',mortar);b=B();b.box((OX0-.1,.02,1.42),(OX1+.1,yB+.05,1.46),tint=0);b.obj('fbtop',flat('sootM',(.012,.010,.009),.95))
    b=B()
    for i in range(7):
        for k in range(3):xa=OX0+(OX1-OX0)*i/7;ya=.0+(yB)*k/3;b.box((xa+.003,ya+.003,.12),(xa+(OX1-OX0)/7-.003,ya+yB/3-.003,OZ0+r.uniform(-.002,.002)),tint=r.uniform(-1.2,-.3))
    b.obj('fbfloor',brickM,.003)
def ember():
    m,t,p=nt('log');L=t.links;tc=nd(t,'ShaderNodeTexCoord');at=nd(t,'ShaderNodeAttribute',attribute_name='glow')
    def N(sc,d,r_=.6,s=(1,1,1),dist=0):
        mp=nd(t,'ShaderNodeMapping');mp.inputs['Scale'].default_value=s;L.new(tc.outputs['Object'],mp.inputs[0]);n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=r_;n.inputs['Distortion'].default_value=dist;L.new(mp.outputs[0],n.inputs[0]);return n.outputs[0]
    def mt(op,a,b,c=None):
        q=nd(t,'ShaderNodeMath',operation=op)
        for k,v in enumerate((a,b,c)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[k].default_value=v
            else:L.new(v,q.inputs[k])
        return q.outputs[0]
    n1=N(9,8,.62,(1,1,1),.4);n2=N(44,7,.68);ao=nd(t,'ShaderNodeAmbientOcclusion',samples=8);ao.inputs['Distance'].default_value=.05;hid=mt('SUBTRACT',1,ao.outputs['AO'])
    T_=mt('ADD',mt('MULTIPLY',at.outputs['Fac'],.62),mt('MULTIPLY',mt('SUBTRACT',n1,.5),1.5));T_=mt('ADD',T_,mt('MULTIPLY',mt('SUBTRACT',n2,.5),.75));T_=mt('ADD',T_,mt('MULTIPLY',mt('SUBTRACT',hid,.55),.75))
    r=nd(t,'ShaderNodeValToRGB');e=r.color_ramp;e.elements[0].position=.20;e.elements[0].color=(0,0,0,1);e.elements[1].position=1;e.elements[1].color=(1,.34,.035,1)
    for q,c in((.38,(.045,.0012,.0)),(.55,(.30,.018,.0006)),(.75,(.75,.115,.006))):x=e.elements.new(q);x.color=(*c,1)
    L.new(T_,r.inputs[0]);L.new(r.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=float(OPT.get('glow',3.6));cr=nd(t,'ShaderNodeValToRGB');cr.color_ramp.elements[0].position=.35;cr.color_ramp.elements[0].color=(.0045,.0040,.0038,1);cr.color_ramp.elements[1].position=.78;cr.color_ramp.elements[1].color=(.075,.062,.055,1);L.new(N(26,9,.7,(.35,1,1)),cr.inputs[0]);L.new(cr.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.82
    b=nd(t,'ShaderNodeBump');b.inputs['Strength'].default_value=1;b.inputs['Distance'].default_value=.010;L.new(N(30,9,.7,(.30,1,1),.5),b.inputs['Height']);L.new(b.outputs[0],p.inputs['Normal']);return m
def grate_logs():
    global LOGS,CO,FC,gy0,gy1,ZL
    FC=(OX0+OX1)/2+.02;gy0,gy1=.07,.34;w=.50;zb=OZ0+.055
    for z,rr in((zb,.0095),(zb+.050,.0075)):tube('gb',[(FC-w,gy0-.02,z),(FC+w,gy0-.02,z)],rr,iron,10)
    for x in np.linspace(FC-w+.03,FC+w-.03,9):
        tube('gc',[(x,gy0-.02,zb-.005),(x,gy0-.022,zb+.080)],.0062,iron,8);lathe('gf',[(0,.020),(.005,.013),(.0085,.006),(.0065,0),(.0085,-.003),(0,-.004)],iron,(x,gy0-.022,zb+.081),12);tube('gd',[(x,gy0-.02,zb),(x,gy1,zb)],.007,iron,8)
    for x in(FC-w,FC+w):
        tube('gl',[(x,gy0-.02,OZ0),(x,gy0-.02,zb+.110)],.0105,iron,10);lathe('gk',[(0,.030),(.008,.022),(.014,.010),(.010,0),(.013,-.004),(0,-.006)],iron,(x,gy0-.02,zb+.112),16);tube('gl',[(x,gy1,OZ0),(x,gy1,zb)],.010,iron,8);tube('gl',[(x,gy0-.02,zb),(x,gy1,zb)],.010,iron,8)
    old.logM=ember();log=old.log;ZL=z0=zb+.020
    LOGS=[log((FC-.41,gy0+.07,z0+.060),(FC+.12,gy0+.05,z0+.066),.054,1,1.15),log((FC+.02,gy0+.045,z0+.055),(FC+.43,gy0+.09,z0+.072),.050,2,1.2),log((FC-.37,gy1-.05,z0+.066),(FC+.38,gy1-.03,z0+.070),.062,7,1),log((FC-.26,gy0+.08,z0+.150),(FC+.24,gy1-.05,z0+.168),.047,3,.95),log((FC+.36,gy0+.11,z0+.150),(FC-.02,gy1-.04,z0+.205),.040,4,.8)]
    V=[];F=[];G=[];rr=random.Random(5)
    for k in range(330):
        x=rr.gauss(FC,.25);y=rr.uniform(gy0-.045,gy1);
        if abs(x-FC)>.50:continue
        up=rr.random()<.55;z=(ZL-.012 if up else OZ0)+rr.uniform(.0,.045)*(1-abs(x-FC)/.6)+.004;s_=rr.uniform(.013,.036);rx,ry,rz=(rr.uniform(0,6.28) for _ in range(3));Rm=Euler((rx,ry,rz)).to_matrix();el_=(rr.uniform(.8,1.5),rr.uniform(.6,1),rr.uniform(.45,.8));n0=len(V);g=max(0,1.12-abs(x-FC)/.50)*rr.uniform(.45,1.25)*(1.25 if up else .9)
        for i in range(6):
            for j in range(8):
                a=2*math.pi*j/8;t_=math.pi*i/5;d_=Vector((math.sin(t_)*math.cos(a),math.sin(t_)*math.sin(a),math.cos(t_)));q=(abs(d_.x)**7+abs(d_.y)**7+abs(d_.z)**7)**(-1/7)*(1+.30*noise.noise(d_*1.9+Vector((k*1.7,0,0))));w_=Rm@Vector((d_.x*q*el_[0],d_.y*q*el_[1],d_.z*q*el_[2]))*s_*.75;V.append((x+w_.x,y+w_.y,z+w_.z));G.append(g)
        for i in range(5):
            for j in range(8):F.append([n0+i*8+j,n0+i*8+(j+1)%8,n0+(i+1)*8+(j+1)%8,n0+(i+1)*8+j])
    CO=fmesh('coals',V,F,old.logM,attrs={'glow':G},smooth=False)
    nx,ny=60,24;gx=np.linspace(-1,1,nx);gy=np.linspace(-1,1,ny);X,Y=np.meshgrid(gx,gy,indexing='ij');Z=OZ0+.003+.024*np.clip(1-X**2-Y**2,0,1)*(1+.5*nz3(np.stack([X,Y,0*X],-1),6,3).reshape(X.shape));grid('ash',np.stack([FC+X*.56,(gy0+gy1)/2-.03+Y*.20,Z],-1),noisy('ashm',[(.045,.042,.040),(.12,.11,.105)],20,.98,.8,.004))
# ------------------------------------------------ the beam and its words
def hewn():
    m,t,p=nt('hewn');L=t.links;tc=nd(t,'ShaderNodeTexCoord');at=nd(t,'ShaderNodeAttribute',attribute_name='h');cu=nd(t,'ShaderNodeAttribute',attribute_name='cut');im=nd(t,'ShaderNodeTexImage',image=img(T3+'beam_l.png','Non-Color'),interpolation='Cubic');L.new(tc.outputs['UV'],im.inputs[0])
    def N_(sc,d,rg=.6,s=(1,1,1),dist=0):
        mp=nd(t,'ShaderNodeMapping');mp.inputs['Scale'].default_value=s;L.new(tc.outputs['Object'],mp.inputs[0]);n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=d;n.inputs['Roughness'].default_value=rg;n.inputs['Distortion'].default_value=dist;L.new(mp.outputs[0],n.inputs[0]);return n.outputs[0]
    f=N_(260,6,.7,(.16,1,1),.3);big=N_(5,6,.6,(.6,1,1));mid=N_(38,7,.7,(.3,1,1),.4)
    def ma(a,k,c):
        q=nd(t,'ShaderNodeMath',operation='MULTIPLY_ADD');L.new(a,q.inputs[0]);q.inputs[1].default_value=k
        if isinstance(c,(int,float)):q.inputs[2].default_value=c
        else:L.new(c,q.inputs[2])
        return q.outputs[0]
    v=ma(im.outputs[0],.42,ma(f,.42,ma(mid,.40,ma(big,.45,ma(at.outputs['Fac'],.75,-.72)))));r=nd(t,'ShaderNodeValToRGB');e=r.color_ramp;e.elements[0].position=.16;e.elements[0].color=(.018,.0088,.0050,1);e.elements[1].position=.88;e.elements[1].color=(.66,.41,.255,1)
    for q,c in((.34,(.110,.051,.028)),(.50,(.235,.115,.063)),(.68,(.40,.215,.125))):x=e.elements.new(q);x.color=(*c,1)
    L.new(v,r.inputs[0]);mx=nd(t,'ShaderNodeMix',data_type='RGBA');L.new(cu.outputs['Fac'],mx.inputs[0]);L.new(r.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.0060,.0030,.0018,1);L.new(mx.outputs[2],p.inputs['Base Color'])
    ro=nd(t,'ShaderNodeMapRange');ro.inputs[1].default_value=.3;ro.inputs[2].default_value=.8;ro.inputs[3].default_value=.72;ro.inputs[4].default_value=.44;L.new(v,ro.inputs[0]);L.new(ro.outputs[0],p.inputs['Roughness']);pr=None
    for h,di,st in((im.outputs[0],.0055,.8),(mid,.0050,.55),(f,.0022,.8)):
        b1=nd(t,'ShaderNodeBump');b1.inputs['Strength'].default_value=st;b1.inputs['Distance'].default_value=di;L.new(h,b1.inputs['Height'])
        if pr:L.new(pr.outputs[0],b1.inputs['Normal'])
        pr=b1
    L.new(pr.outputs[0],p.inputs['Normal']);p.inputs['Coat Weight'].default_value=.10;p.inputs['Coat Roughness'].default_value=.30;return m
def hbeam(name,x0,x1,y0,y1,z0,z1,mat,seed,dx,nf,amp=1,words=False):
    """hewn timber. the loop runs bottom front -> top front -> back"""
    hz,dy=(z1-z0),(y1-y0);nt_=max(8,int(nf*.45));pts=[(y0,z0+hz*i/nf) for i in range(nf)]+[(y0+dy*i/nt_,z1) for i in range(nt_)]+[(y1,z1-hz*i/6) for i in range(6)]+[(y1-dy*i/nt_,z0) for i in range(nt_)]
    P=np.array(pts);nn=np.zeros_like(P);nn[:nf]=(-1,0);nn[nf:nf+nt_]=(0,1);nn[nf+nt_:nf+nt_+6]=(1,0);nn[nf+nt_+6:]=(0,-1);c=np.array([(y0+y1)/2,(z0+z1)/2])
    k=max(2,int(nf*.03));K=np.exp(-np.linspace(-2,2,2*k+1)**2);K/=K.sum();pad=lambda a:np.concatenate([a[-k:],a,a[:k]]);P=np.stack([np.convolve(pad(P[:,i]),K,'valid') for i in(0,1)],1);nn=np.stack([np.convolve(pad(nn[:,i]),K,'valid') for i in(0,1)],1);nn/=np.linalg.norm(nn,axis=1)[:,None]
    nx=int((x1-x0)/dx)+1;xs=np.linspace(x0,x1,nx);m=len(P);X=np.repeat(xs[:,None],m,1);Yy=np.repeat(P[None,:,0],nx,0);Zz=np.repeat(P[None,:,1],nx,0)
    per=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];Sg=np.repeat(per[None],nx,0);PH=np.load(T3+'beam_h.npy')
    import cv2
    def photo(sx,sy,ox=0,oy=0):return cv2.remap(PH,(((X/sx+ox)%1)*511).astype('f4'),(((Sg/sy+oy)%1)*511).astype('f4'),cv2.INTER_LINEAR)
    ph=photo(.62,.46,seed*.13,.2)*.7+photo(.31,.27,seed*.37,.6)*.3;ph=np.clip(ph,-2.6,2.2)
    big=nz3(np.stack([X*1.7,Yy*6,Zz*6],-1)+seed,1.0,seed+2,3).reshape(nx,m)
    # adze facets: every cut leaves a small tilted plane
    rg=np.random.default_rng(seed+77);cx,cy=.115,.058;gx_,gy_=X/cx,Sg/cy;ix,iy=np.floor(gx_).astype(int),np.floor(gy_).astype(int);J=rg.random((257,257,5));best=np.full(X.shape,9.);fac=np.zeros(X.shape)
    for dx_ in(-1,0,1):
        for dy_ in(-1,0,1):
            kx,ky=(ix+dx_)%257,(iy+dy_)%257;jx=ix+dx_+J[kx,ky,0];jy=iy+dy_+J[kx,ky,1];ux,uy=gx_-jx,gy_-jy;d_=np.hypot(ux,uy*.9);v_=(J[kx,ky,2]-.5)*.0062+((J[kx,ky,3]-.5)*ux*.010+(J[kx,ky,4]-.5)*uy*.013);s_=d_<best;best=np.where(s_,d_,best);fac=np.where(s_,v_,fac)
    fac=cv2.GaussianBlur(fac.astype('f4'),(0,0),1.3)
    sq=np.stack([X*1.1,Yy*17,Zz*17],-1)+seed*2;split=nz3(sq,1.0,seed+3,3).reshape(nx,m);msk=np.clip(nz3(sq*.33,1.0,seed+4,2).reshape(nx,m)*1.2+.55,0,1);crack=np.exp(-(split/(.030+.035*msk))**2)*msk;s2=nz3(np.stack([X*2.6,Yy*48,Zz*48],-1)+seed*5,1.0,seed+5,3).reshape(nx,m);thin=np.exp(-(s2/.07)**2)*np.clip(1.2-msk,0,1)
    h=amp*(.0034*ph+fac+.0085*big-.0120*crack-.0042*thin);att=np.clip(.50+.20*ph-.55*crack-.30*thin+fac*22,0,1);cut=np.zeros((nx,m))
    if words:
        import cv2;A=cv2.imread(T3+'letters.png',0).astype('f4')/5;TW=1.50;s=TW/A.shape[1];xc=(x0+x1)/2-.0;zc=(z0+z1)/2;px=((X-(xc-TW/2))/s).astype('f4');py=((zc+A.shape[0]*s/2-Zz)/s).astype('f4');A=cv2.GaussianBlur(A,(0,0),1.5);D=cv2.remap(A,px,py,cv2.INTER_LINEAR,borderValue=0);front=(np.arange(m)<nf)[None];D=D*front*s;q_=np.clip(D/.0012,0,1);halo=np.clip(cv2.GaussianBlur(q_.astype('f4'),(0,0),8)*2.4,0,1);h=h*(1-.95*halo)-np.minimum(D*1.9,.0110);cut=np.clip(D/.0008,0,1);att=np.clip(att*(1-.55*halo)+.62*.55*halo+.10*halo,0,1)
    en=np.minimum(xs-x0,x1-xs);rd=np.clip(1-en/.012,0,1)**2*.010;h=h-rd[:,None];h=h*(1-.80*np.clip(nn[None,:,1],0,1));Yy=Yy+nn[None,:,0]*h;Zz=Zz+nn[None,:,1]*h
    grid(name,np.stack([X,Yy,Zz],-1).transpose(1,0,2),mat,uv=np.stack([X/.62+seed*.13,-(Sg/.46+.2)],-1).transpose(1,0,2),wrapu=True,attrs={'h':att.T,'cut':cut.T})
    for i,sg in((0,-1),(-1,1)): # end grain, sawn a little out of true
        r0=np.stack([X[i],Yy[i],Zz[i]],1);cc=np.array([X[i,0],(y0+y1)/2,(z0+z1)/2]);n2=26;t=np.linspace(0,1,n2)[:,None,None];V=cc+(r0[None]-cc)*(1-t*.999);w=nz3(V*np.array([1,1,1]),22,seed+9,4).reshape(n2,m);V[:,:,0]+=sg*(.004*np.minimum(1,t[:,:,0]*8)*(1+w));ra=np.hypot(V[:,:,1]-cc[1]-.03,V[:,:,2]-cc[2]+.05);grid(name+'e',V.transpose(1,0,2),mat,wrapu=True,attrs={'h':(.42+.20*np.sin(ra*420+w*1.4)+.12*w).T,'cut':0*w.T})
def mantel():
    mt=hewn();q=float(OPT.get('fine',1));hbeam('beam',1.85,3.78,-.33,.01,1.335,1.572,mt,3,.0013*q,int(190/q),1,True)
    for x in(2.04,3.42):hbeam('corbel',x,x+.17,-.24,.01,1.175,1.332,mt,int(x*10),.004*q,int(60/q),.8);hbeam('corbel',x+.012,x+.158,-.15,.01,1.09,1.178,mt,int(x*10)+3,.004*q,int(40/q),.7)
    zt=1.572
    place(armillary(),Matrix.Translation((2.86,-.185,zt-.002))@Matrix.Rotation(math.radians(20),4,'Z')@Matrix.Scale(.93,4))
    place(duck(),Matrix.Translation((2.20,-.17,zt-.003))@Matrix.Rotation(math.radians(24),4,'Z')@Matrix.Scale(1.26,4));place(bottle(),Matrix.Translation((3.44,-.17,zt-.002))@Matrix.Scale(1.18,4))
# ------------------------------------------------ the bookcase
def globemat():
    m,t,p=nt('globeM');L=t.links;tc=nd(t,'ShaderNodeTexCoord');n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=11;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.6;L.new(tc.outputs['Object'],n.inputs[0]);r=nd(t,'ShaderNodeValToRGB');e=r.color_ramp;e.elements[0].position=.49;e.elements[0].color=(.050,.040,.024,1);e.elements[1].position=.70;e.elements[1].color=(.36,.19,.075,1)
    for q,c in((.505,(.030,.018,.008)),(.52,(.25,.115,.040))):x=e.elements.new(q);x.color=(*c,1)
    L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.34;p.inputs['Coat Weight'].default_value=.3;return m
def bookcase():
    X0,X1,ZB,ZT=.27,1.51,.63,2.44;yb=.33;b=B();mid=(X0+X1)/2
    b.box((X0-.03,yb,0),(X1+.03,yb+.02,ZT+.1),grain=2);b.box((X0-.03,.0,0),(X0,yb,ZT+.1));b.box((X1,.0,0),(X1+.03,yb,ZT+.1));b.box((mid-.012,.02,ZB),(mid+.012,yb,ZT),grain=2);b.box((X0,0,ZT),(X1,yb,ZT+.03))
    sh=[ZB+.012,1.005,1.345,1.690,2.045]
    for z in sh:b.box((X0,.012,z-.024),(X1,yb,z))
    b.obj('case',walD,.0022);b=B()
    frame(b,(X0,-.012,0),U,Wz,N,X1-X0,ZB-.012,[(.055,.17,.585,ZB-.075),(.655,.17,1.185,ZB-.075)],.018);b.box((X0,-.046,0),(X1,0,.13));line_mould(b,(X0,-.028,ZB+.004),(X1,-.028,ZB+.004),(0,0,-1),N,[(0,0),(0,.016),(.006,.022),(.014,.020),(.020,.010),(.026,0)])
    gl,t,p=nt('caseglass');t.nodes.remove(p);tr=nd(t,'ShaderNodeBsdfTransparent');gs=nd(t,'ShaderNodeBsdfGlossy');gs.inputs['Roughness'].default_value=.02;fr=nd(t,'ShaderNodeFresnel');fr.inputs[0].default_value=1.18;mx=nd(t,'ShaderNodeMixShader');t.links.new(fr.outputs[0],mx.inputs[0]);t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(gs.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],t.nodes['Material Output'].inputs[0])
    for a,c in((X0+.002,mid-.0015),(mid+.0015,X1-.002)): # doors
        st=.056
        for lo,hi,g in(((a,ZB+.008),(a+st,ZT-.004),2),((c-st,ZB+.008),(c,ZT-.004),2),((a+st,ZB+.008),(c-st,ZB+.008+st),0),((a+st,ZT-.004-st),(c-st,ZT-.004),0)):b.box((lo[0]+.0003,-.040,lo[1]+.0003),(hi[0]-.0003,-.006,hi[1]-.0003),grain=g)
        rect_mould(b,(a+st-.006,-.040,ZB+.008+st-.006),U,Wz,N,c-a-2*st+.012,ZT-ZB-.012-2*st+.012,[(0,.0004),(0,.005),(.004,.008),(.010,.007),(.016,0),(.018,-.014)]);w=c-a-2*st;h=ZT-ZB-.012-2*st
        mesh('glass',[(a+st,-.020,ZB+.008+st),(c-st,-.020,ZB+.008+st),(c-st,-.020,ZT-.004-st),(a+st,-.020,ZT-.004-st)],[[0,1,2,3]],mat=gl);lattice((a+st,-.030,ZB+.008+st),(1,0,0),(0,0,1),w,h,1,h/3,.0034,props.M['brD'],props.M['br'],rb=.0165,edge=False)
    b.obj('doors',wal,.0018)
    for sg in(-1,1): # lozenge pulls
        x=mid+sg*.030;z=1.42;o=lathe('pull',[(0,.012),(.010,.011),(.020,.007),(.026,.003),(.027,0),(0,0)],props.M['brG'],(0,0,0),4,Matrix.Translation((x,-.041,z))@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Diagonal((.72,1.45,1,1)));o.modifiers.clear();bevel(o,.0016,2,20);lathe('pullk',[(0,.030),(.007,.028),(.0095,.021),(.006,.014),(.006,.008)],props.M['brG'],(0,0,0),20,Matrix.Translation((x,-.041,z))@Matrix.Rotation(math.pi/2,4,'X'))
    pal=[(.080,.016,.011),(.060,.012,.009),(.095,.026,.015),(.070,.018,.011),(.022,.040,.026),(.030,.046,.026),(.016,.028,.022),(.075,.034,.016),(.11,.056,.024),(.045,.022,.014),(.020,.026,.034)]
    def row(x0,x1,z,top,seed):
        r=random.Random(seed);x=x0+.004;run=0
        while x<x1-.02:
            if run<=0:run=r.choice([1,2,3,4,6,8]);col_=r.choice(pal);h0=r.uniform(.70,.92)*min(top,.27);d0=r.uniform(.16,.21);t0=r.uniform(.022,.040);pr=r.choice(old.PR);same=run>2
            run-=1;th=t0 if same else r.uniform(.020,.046);h=min(h0*(1 if same else r.uniform(.92,1.05)),top*.95)
            if x+th>x1:break
            o=link(bpy.data.objects.new('book',pr));o.scale=(th*.97,d0,h);o.location=(x,.060+r.uniform(0,.012),z+.001);k=r.uniform(.75,1.2);o.color=(*[c*k for c in col_],1)
            if r.random()<.05 and not same:o.rotation_euler=(0,r.uniform(.06,.15),0);x+=.02
            x+=th
    tops=sh[1:]+[ZT]
    for i,z in enumerate(sh):
        top=tops[i]-z-.03
        for j,(a,c) in enumerate(((X0+.03,mid-.03),(mid+.03,X1-.03))):
            if (i,j)==(3,1):row(a,a+.17,z,top,70);row(c-.09,c,z,top,71);continue
            if (i,j)==(1,0):row(a,a+.33,z,top,72);continue
            if (i,j)==(4,0):row(a+.10,c,z,top,73);continue
            if (i,j)==(0,0):row(a,a+.40,z,top,74);continue
            row(a,c,z,top,50+i*7+j)
    for k,(w,h,cc) in enumerate(((.17,.032,(.12,.016,.012)),(.16,.028,(.10,.05,.02)))):b=B();z=sh[1]+.001+k*.033;b.box((mid-.225+.01*k,.05,z),(mid-.225+w,.23,z+h),tint=0);b.obj('lb',flat('lbk%d'%k,cc,.55),.004)
    gx,gz=mid+.03+.17+.13,sh[3];br=props.M['br'];ob=lathe('globe',[(.088*math.sin(math.pi*i/40),-.088*math.cos(math.pi*i/40)) for i in range(41)],globemat(),(gx,.16,gz+.145),56);bandring(.100,.012,.004,Matrix.Translation((gx,.16,gz+.145))@Matrix.Rotation(.41,4,'Y')@Matrix.Rotation(math.pi/2,4,'X'),br);lathe('gst',[(0,0),(.055,0),(.056,.006),(.040,.012),(.012,.018),(.008,.030),(.010,.040),(0,.044)],br,(gx,.16,gz),40)
# ------------------------------------------------ the picture, the firewood
def picture():
    x0,x1,z0,z1=3.93,5.05,1.36,2.32;b=B();w,h=x1-x0,z1-z0;rect_mould(b,(x0,0,z0),U,Wz,N,w,h,[(0,0),(0,.026),(.006,.034),(.016,.038),(.026,.034),(.034,.024),(.044,.022),(.050,.026),(.056,.024),(.060,.012)]);b.obj('pframe',walD);b=B()
    b2=.055;mm=.046;rect_mould(b,(x0+b2,0,z0+b2),U,Wz,N,w-2*b2,h-2*b2,[(0,.013),(mm,.013),(mm+.003,.009)]);b.obj('mat',noisy('matM',[(.66,.58,.45),(.74,.66,.52)],30,.9,.2,.0005,tintvar=.02));k=b2+mm+.002
    m=texmat('worldM','world.png',.22,val=1.25,sat=.60,coat=.2);mesh('canvas',[(x0+k,-.0085,z0+k),(x1-k,-.0085,z0+k),(x1-k,-.0085,z1-k),(x0+k,-.0085,z1-k)],[[0,1,2,3]],[(.235,.02),(1,.02),(1,.90),(.235,.90)],mat=m)
def vcol(o,name,c):
    a=o.data.attributes.new(name,'FLOAT_COLOR','POINT');c=np.concatenate([np.clip(c,0,1),np.ones((len(c),1))],1).astype('f4');a.data.foreach_set('color',c.ravel())
def logwood(name,rough,fine):
    """colour and relief come from the model; this adds what is smaller than a millimetre"""
    m,t,p=nt(name);L=t.links;at=nd(t,'ShaderNodeAttribute',attribute_name='col');tc=nd(t,'ShaderNodeTexCoord');pr=None;f=None
    for sc,s,k,di in fine:
        mp=nd(t,'ShaderNodeMapping');mp.inputs['Scale'].default_value=s;L.new(tc.outputs['Object'],mp.inputs[0]);n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=6;n.inputs['Roughness'].default_value=.68;L.new(mp.outputs[0],n.inputs[0]);q=nd(t,'ShaderNodeMapRange');q.inputs[1].default_value=.28;q.inputs[2].default_value=.72;q.inputs[3].default_value=1-k;q.inputs[4].default_value=1+k;L.new(n.outputs[0],q.inputs[0])
        if f:mu=nd(t,'ShaderNodeMath',operation='MULTIPLY');L.new(f,mu.inputs[0]);L.new(q.outputs[0],mu.inputs[1]);f=mu.outputs[0]
        else:f=q.outputs[0]
        b=nd(t,'ShaderNodeBump');b.inputs['Strength'].default_value=.8;b.inputs['Distance'].default_value=di;L.new(n.outputs[0],b.inputs['Height'])
        if pr:L.new(pr.outputs[0],b.inputs['Normal'])
        pr=b
    h=nd(t,'ShaderNodeHueSaturation');L.new(at.outputs['Color'],h.inputs['Color']);L.new(f,h.inputs['Value']);L.new(h.outputs[0],p.inputs['Base Color']);L.new(pr.outputs[0],p.inputs['Normal']);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.22;return m
def splitlog(kind,R_,L,seed,mE,mS,mB):
    """one piece of firewood along y, front end at -L/2. built round its pith at (0,0): bark on the arc, riven faces inside.
    returns the outline used for stacking"""
    rg=np.random.default_rng(seed);sp={'h':math.pi*rg.uniform(.92,1.06),'q':math.pi*rg.uniform(.46,.62),'t':math.pi*rg.uniform(.62,.80)}[kind];a0=math.pi/2-sp/2;tb=.0075*rg.uniform(.8,1.3);ds=.0014
    pith=np.array([rg.uniform(-.10,.10),rg.uniform(-.02,.10)])*R_ # the axe never meets the pith exactly
    th=np.linspace(a0,a0+sp,int(R_*sp/ds));rr=R_*(1+.045*nz3(np.stack([np.cos(th)*1.5,np.sin(th)*1.5,0*th],-1)+seed,1,seed,3)+.02*nz3(np.stack([np.cos(th)*5,np.sin(th)*5,0*th],-1)+seed,1,seed+1,2));arc=np.stack([rr*np.cos(th),rr*np.sin(th)],1)
    ap=np.array([rg.uniform(-.05,.05)*R_,rg.uniform(-.03,.06)*R_]);segs=[(arc[-1],arc[0])] if kind=='h' and rg.random()<.8 else [(arc[-1],ap),(ap,arc[0])];pts=[arc];typ=[np.zeros(len(arc))]
    for A,B_ in segs:
        l=np.linalg.norm(B_-A);n=max(8,int(l/ds));u=(np.arange(1,n)/n)[:,None];q=A+(B_-A)*u;nn=np.array([(B_-A)[1],-(B_-A)[0]])/l;w=.022*R_*nz3(np.stack([u[:,0]*3,0*u[:,0],0*u[:,0]],-1)+seed,1,seed+3,3)*np.minimum(1,np.minimum(u[:,0],1-u[:,0])*8);q=q+nn*w[:,None];pts.append(q);typ.append(np.ones(n-1))
    P=np.concatenate(pts);typ=np.concatenate(typ);m=len(P);dP=np.roll(P,-1,0)-np.roll(P,1,0);NN=np.stack([dP[:,1],-dP[:,0]],1);NN/=np.linalg.norm(NN,axis=1)[:,None]+1e-9;k_=np.exp(-np.linspace(-2,2,9)**2);k_/=k_.sum();NN=np.stack([np.convolve(np.r_[NN[-4:,i],NN[:,i],NN[:4,i]],k_,'valid') for i in(0,1)],1);NN/=np.linalg.norm(NN,axis=1)[:,None]+1e-9
    if (NN*(P-P.mean(0))).sum()<0:NN=-NN
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];ny=int(L/.0021);Y=np.linspace(-L/2,L/2,ny);S_,YY=np.meshgrid(s,Y,indexing='ij');sh=S_.shape;T_=np.repeat(typ[:,None],ny,1);Z3=lambda a,b_,o=0:np.stack([S_*a+o,YY*b_,0*S_+o*.37],-1)
    tone=rg.uniform(.60,1.12);warm=rg.uniform(-.12,.14)
    # ---- riven face: long torn fibres, steps where the split jumped, a few loose splinters
    f1=nz3(Z3(34,3.2,seed),1,seed+10,3).reshape(sh);f2=nz3(Z3(120,8,seed),1,seed+11,3).reshape(sh);f3=nz3(Z3(330,17,seed),1,seed+12,2).reshape(sh);st=np.tanh(nz3(Z3(20,1.6,seed),1,seed+13,2).reshape(sh)*5);tear=np.exp(-(nz3(Z3(70,4.5,seed),1,seed+14,2).reshape(sh)/.10)**2)
    dS=(.0020*f1+.0013*f2+.0006*f3+.0019*st-.0022*tear)*(.38+.62*np.clip((np.minimum(YY+L/2,L/2-YY))/.03,0,1));gr=np.clip(.52+.13*f1+.16*f2+.13*f3-.40*tear+.06*st,0,1)[...,None];cS=(np.array([.115,.058,.026])*(1-gr)+np.array([.50,.300,.150])*gr);str_=np.clip(nz3(Z3(15,1.0,seed),1,seed+15,2).reshape(sh)*.8-.25,0,1)[...,None];cS=cS*(1-.5*str_)+np.array([.150,.070,.032])*.5*str_
    # ---- bark: thick plates between deep, forking furrows that run with the log
    wx=.010*nz3(Z3(26,16,seed),1,seed+20,2).reshape(sh);W3=lambda a,b_,o:np.stack([(S_+wx)*a+o,YY*b_,0*S_+o*.3],-1)
    fu=np.exp(-(nz3(W3(52,11,seed),1,seed+21,2).reshape(sh)/.34)**2);fx=np.exp(-(nz3(W3(24,46,seed+3),1,seed+22,2).reshape(sh)/.16)**2)*.55;fur=np.clip(np.maximum(fu,fx),0,1);b1=nz3(Z3(150,70,seed),1,seed+23,3).reshape(sh);b2=nz3(Z3(420,200,seed),1,seed+24,2).reshape(sh)
    dB=.0030-.0068*fur+.0010*b1+.0005*b2;pl=np.clip(.45+.20*b1+.16*b2-.75*fur+.12*nz3(Z3(12,6,seed),1,seed+25,2).reshape(sh),0,1)[...,None];cB=np.array([.0065,.0045,.0032])*(1-pl)+np.array([.200,.148,.108])*pl;red=np.clip(nz3(Z3(30,14,seed),1,seed+26,2).reshape(sh)*.7-.35,0,1)[...,None]*(1-fur[...,None]);cB=cB*(1-.6*red)+np.array([.110,.050,.024])*.6*red
    e=np.minimum(YY+L/2,L/2-YY);ed=np.clip(1-e/.0045,0,1)**2;D=np.where(T_>.5,dS,dB)-.0016*ed*(1+.8*b1);tt=np.clip(np.minimum(np.abs(S_-s[len(arc)-1]),np.minimum(S_,s[-1]-S_))/.004,0,1);D=D*(.35+.65*tt)
    X=P[:,0][:,None]+NN[:,0][:,None]*D;Zz=P[:,1][:,None]+NN[:,1][:,None]*D;c=np.where(T_[...,None]>.5,cS*tone*np.array([1+warm,1,1-warm]),cB);o1=[]
    V=np.stack([X,YY,Zz],-1);na=len(arc);F=gridF(m,ny,True);cent=F[:,0]//ny;isb=cent<na-1
    for nm_,sel,mt_ in(('fwbark',isb,mB),('fwsplit',~isb,mS)):o=fmesh(nm_,V.reshape(-1,3),F[sel],mt_);vcol(o,'col',c.reshape(-1,3));o1.append(o)
    # ---- the sawn end: fine rings round the pith, rays, drying cracks, saw marks, a dark rim of bark
    for end in(0,-1):
        q0=np.stack([X[:,end],Zz[:,end]],1);cc=P.mean(0);nr=int(R_*.62/.00125);u=np.linspace(0,1,nr)[None,:,None];G=cc+(q0[:,None]-cc)*u;gx,gz=G[...,0],G[...,1];rx,rz=gx-pith[0],gz-pith[1];rho=np.hypot(rx,rz);phi=np.arctan2(rz,rx);U3=lambda a,o=0:np.stack([gx*a+o,gz*a,0*gx+o],-1);g_=gx.shape
        wob=.0042*nz3(U3(22,seed),1,seed+30,2).reshape(g_)+.0011*nz3(U3(95,seed),1,seed+31,2).reshape(g_);rp=(rho+wob)/R_;ringp=R_/.0056*(rp+.10*np.sin(rp*7+seed)+.05*np.sin(rp*19));fr=ringp%1;late=np.clip((fr-.55)/.40,0,1)**2*np.clip((1-fr)/.06,0,1);strg=np.clip(.55+.45*nz3(U3(30,seed+5),1,seed+32,2).reshape(g_),0,1)
        ray=nz3(np.stack([np.cos(phi)*34+seed,np.sin(phi)*34,rho*30],-1),1,seed+33,3).reshape(g_);pore=nz3(U3(560,seed),1,seed+34,2).reshape(g_);blot=nz3(U3(17,seed+9),1,seed+35,3).reshape(g_);sa=rg.uniform(-.5,.5)+(1.2 if rg.random()<.3 else 0);sw=(gx*math.sin(sa)+gz*math.cos(sa))+.05*(gx*math.cos(sa)-gz*math.sin(sa))**2*8;saw=np.sin(sw*2*np.pi/rg.uniform(.0034,.0085)+3.2*nz3(U3(14,seed),1,seed+36,2).reshape(g_))*np.clip(.4+.6*nz3(U3(11,seed+2),1,seed+37,2).reshape(g_),0,1)
        crk=np.zeros(g_);nc=rg.choice([1,1,2,2,3]);ac=rg.uniform(a0+.12*sp,a0+.88*sp,nc)
        for a_ in ac: # each drying crack opens towards the bark and wanders a little
            r0,r1=(rg.uniform(.02,.30)*R_,rg.uniform(.45,.97)*R_) if rg.random()<.6 else (rg.uniform(.45,.65)*R_,rg.uniform(.85,1.02)*R_);off=(phi-a_-.018*np.sin(rho*70+a_*7)-.010*np.sin(rho*230+a_*3))*rho;w0=rg.uniform(.00045,.00125);w=w0*np.clip((rho-r0)/(r1-r0)*1.5+.25,.2,1.3);crk=np.maximum(crk,np.exp(-(off/w)**2)*np.clip((rho-r0)/.006,0,1)*np.clip((r1-rho)/.004,0,1))
        for a_ in rg.uniform(a0,a0+sp,rg.integers(2,6)): # hairline checks near the bark
            r1=rg.uniform(.80,.97)*R_;r0=r1-rg.uniform(.10,.34)*R_;off=(phi-a_-.010*np.sin(rho*120+a_*5))*rho;crk=np.maximum(crk,.40*np.exp(-(off/.0005)**2)*np.clip((rho-r0)/.012,0,1)*np.clip((r1-rho)/.004,0,1))
        crk=np.clip(crk,0,1)
        ba=np.clip((tb-(R_*(1+.045*0)-np.hypot(gx,gz)))/.0014,0,1)*0;ia=np.minimum((np.arange(m)<na),1)[:,None];du=np.linalg.norm(q0-cc,axis=1)[:,None]*(1-u[...,0]);co=np.abs((NN*((q0-cc)/(np.linalg.norm(q0-cc,axis=1)[:,None]+1e-9))).sum(1))[:,None];dep=du*co;bk=np.clip((tb+.0016*nz3(U3(60,seed),1,seed+40,2).reshape(g_)-dep)/.0012,0,1)*ia;camb=np.exp(-((dep-tb-.0008)/.0011)**2)*ia
        heart=np.clip((.56+.07*blot-rp)/.10,0,1);val_=1-.50*late*strg+.045*ray+.11*pore+.15*blot+.030*saw;base=np.array([.500,.310,.160])*(1-.42*heart[...,None])+np.array([.340,.165,.072])*.42*heart[...,None];col=base*np.clip(val_,.3,1.5)[...,None]*tone*np.array([1+warm,1,1-warm]);grey=np.clip(nz3(U3(9,seed+7),1,seed+41,2).reshape(g_)*.6+.22,0,.70)[...,None];col=col*(1-grey)+np.array([.235,.175,.120])*np.clip(val_,.3,1.5)[...,None]*grey
        col=col*(1-.55*camb[...,None])+np.array([.10,.048,.020])*.55*camb[...,None];barkc=np.array([.040,.026,.017])*(1+.45*pore[...,None]+.35*ray[...,None]);col=col*(1-bk[...,None])+barkc*bk[...,None];col=col*(1-.96*crk[...,None])+np.array([.006,.0035,.002])*crk[...,None];rim=np.clip(1-dep/.0028,0,1)[...,None]*(1-ia[...,None]);col=col*(1-.35*rim)
        sg=-1 if end==0 else 1;dd=.0009*nz3(U3(130,seed+3),1,seed+43,3).reshape(g_)*np.clip(.5+.6*blot,0,1.2)+.0013*nz3(U3(40,seed),1,seed+42,2).reshape(g_)+.00016*saw+.00030*pore-.0007*late*strg+.0002*ray-.0070*crk-.0022*bk*(1+.6*pore);edge=np.clip(u[...,0],0,1);yy_=YY[0,end]+sg*dd*np.clip((1-edge)*40,0,1);yy_[:,-1]=YY[:,end]
        o=fmesh('fwend',np.stack([gx,yy_,gz],-1).reshape(-1,3),gridF(m,nr,True,flip=(end==0)),mE);vcol(o,'col',np.clip(col,.002,1).reshape(-1,3));o1.append(o)
    return o1
def firewood():
    global FWOOD;C.view_layer.update();ex=set(bpy.data.objects);x0,x1,y0,y1=3.86,4.66,-.42,-.09;zf=.125
    mE=logwood('fwE',.86,((420,(1,1,1),.16,.0007),(1300,(1,1,1),.10,.0003)));mS=logwood('fwS',.80,((260,(1,.06,1),.24,.0010),(900,(1,.10,1),.14,.0004)));mB=logwood('fwB',.92,((240,(1,.6,1),.30,.0016),(800,(1,1,1),.20,.0006)))
    # let the pieces fall into the rack and settle, so that they really rest on each other
    import pymunk
    sp=pymunk.Space();sp.gravity=(0,-9.8);sp.damping=.6;sp.iterations=60;K=10.
    for a,b_ in(((x0+.018,zf-.02),(x0+.018,1.6)),((x1-.018,zf-.02),(x1-.018,1.6)),((x0-.1,zf),(x1+.1,zf))):sg=pymunk.Segment(sp.static_body,(a[0]*K,a[1]*K),(b_[0]*K,b_[1]*K),.0);sg.friction=.9;sp.add(sg)
    rr=random.Random(int(OPT.get('fws',5)));Lg=[]
    for i in range(int(OPT.get('fwn',30))):
        kd=rr.choice('qqthqt');R_={'h':rr.uniform(.066,.084),'q':rr.uniform(.094,.122),'t':rr.uniform(.080,.100)}[kd];an={'h':math.pi,'q':math.pi*.54,'t':math.pi*.71}[kd];a0=math.pi/2-an/2;poly=[(R_*1.035*math.cos(a0+an*k/10),R_*1.035*math.sin(a0+an*k/10)) for k in range(11)]+([] if kd=='h' else [(0,0)]);ms=R_*R_*an*K*K;bd=pymunk.Body(ms,pymunk.moment_for_poly(ms,[(p[0]*K,p[1]*K) for p in poly]));bd.position=(rr.uniform(x0+.14,x1-.14)*K,(.75+.05*(i%3))*K);bd.angle=rr.uniform(-math.pi,math.pi);sh=pymunk.Poly(bd,[(p[0]*K,p[1]*K) for p in poly],radius=.012);sh.friction=.75;sp.add(bd,sh);Lg.append((kd,R_,bd))
        for _ in range(420):sp.step(1/240)
        if max(b_.position.y for _,_,b_ in Lg)/K>float(OPT.get('fwh',.60)):break
    for _ in range(2500):sp.step(1/240)
    print('logs',len(Lg),[(k,round(b_.position.x/K,2),round(b_.position.y/K,2)) for k,_,b_ in Lg])
    for i,(kd,R_,bd) in enumerate(Lg):
        L=.335+rr.uniform(-.018,.018);M_=Matrix.Translation((bd.position.x/K,(y0+y1)/2+rr.uniform(-.020,.016),bd.position.y/K))@Matrix.Rotation(-bd.angle,4,'Y')@Matrix.Rotation(rr.uniform(-.035,.035),4,'Z')
        for o in splitlog(kd,R_,L,40+i*17,mE,mS,mB):o.matrix_world=M_
    # a blacksmith's rack: square bar, bent shoulders, a rail along the foot
    fe=noisy('wrought',[(.014,.0138,.0142),(.050,.046,.043)],26,.40,.55,.0016,metal=.75)
    def sq(P,w,N_,name='rk'):
        """a square bar along P, one side always facing N_"""
        P=[Vector(p) for p in P];N_=Vector(N_).normalized();V=[];F=[];n=len(P)
        for i,p in enumerate(P):
            t_=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized();s_=t_.cross(N_).normalized();wv=w*(1+.035*noise.noise(p*14));
            for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1)):V.append(p+N_*a_*wv/2+s_*b_*wv/2)
        for i in range(n-1):
            for j in range(4):F.append([i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j])
        F+=[[0,3,2,1],[(n-1)*4+q for q in range(4)]];o=mesh(name,V,F,mat=fe);b=o.modifiers.new('b','BEVEL');b.width=w*.16;b.segments=3;b.limit_method='ANGLE';b.angle_limit=math.radians(50);return o
    ya,yb=y0+.035,y1-.030;ht=.66;rc=.055;w=.024
    for x in(x0,x1):
        P=[(x,ya,z) for z in np.linspace(0,ht-rc,24)]+[(x,ya+rc-rc*math.cos(a),ht-rc+rc*math.sin(a)) for a in np.linspace(.12,math.pi/2,12)]+[(x,y,ht) for y in np.linspace(ya+rc+.01,yb-rc-.01,8)]+[(x,yb-rc+rc*math.sin(a),ht-rc+rc*math.cos(a)) for a in np.linspace(0,math.pi/2-.12,12)]+[(x,yb,z) for z in np.linspace(ht-rc,0,24)];sq(P,w,(1,0,0))
        for y in np.linspace(ya,yb,5)[1:-1]:sq([(x,y,z) for z in np.linspace(.118,ht-.008,10)],.011,(1,0,0))
        sq([(x,y,.108) for y in np.linspace(ya,yb,8)],.018,(1,0,0))
        for y in(ya,yb):b=B();b.box((x-.019,y-.019,0),(x+.019,y+.019,.007),tint=0);b.obj('rkf',fe,.0018)
    for y in(ya,yb):sq([(x,y,.108) for x in np.linspace(x0,x1,16)],.020,(0,1,0));sq([(x,y,.050) for x in np.linspace(x0,x1,16)],.012,(0,1,0))
    for x in np.linspace(x0,x1,7)[1:-1]:sq([(x,y,.112) for y in np.linspace(ya,yb,5)],.010,(1,0,0))
    C.view_layer.update();FWOOD=[o for o in bpy.data.objects if o not in ex]
# ------------------------------------------------ furniture
def rugs():
    RW,RD=3.41,3.05;a=math.radians(8);m=texmat('rugM','rug2.png',.95,'rugb.png',.6,.004,1.0,1.0,mul=(1,1,1),sheen=.0,spec=.06);nu,nv=220,200;gu=np.linspace(0,1,nu);gv=np.linspace(0,1,nv);A,Bv=np.meshgrid(gu,gv,indexing='ij');Z=.011+.0025*nz3(np.stack([A*4,Bv*4,0*A],-1),1,5,3).reshape(A.shape)
    o=grid('rug',np.stack([(A-.5)*RW,(Bv-.5)*RD,Z],-1),m,np.stack([Bv,A],-1) if 0 else np.stack([A,Bv],-1));o.modifiers.new('s','SOLIDIFY').thickness=.010;Mx=Matrix.Translation((2.87,-3.86,0))@Matrix.Rotation(a,4,'Z');o.matrix_world=Mx
    V=[];F=[];fr=random.Random(8);li=noisy('fringeM',[(.26,.20,.13),(.36,.29,.20)],8,.95,.5,.002,sheen=.2)
    for sd in(-1,1):
        for i in range(420):
            y=(i/419-.5)*RD;x=sd*RW/2;l=.055+fr.uniform(-.012,.012);dy=fr.uniform(-.012,.012);n0=len(V);V+=[Mx@Vector(q) for q in((x,y-.0024,.011),(x,y+.0024,.011),(x+sd*l*.5,y+dy*.4+.0021,.009),(x+sd*l*.5,y+dy*.4-.0021,.009),(x+sd*l,y+dy+.0016,.003),(x+sd*l,y+dy-.0016,.003))];F+=[[n0,n0+1,n0+2,n0+3],[n0+3,n0+2,n0+4,n0+5]]
    mesh('rfr',V,F,mat=li)
TB=dict(x=3.524,y=-4.51,w=1.25,d=.92,h=.42)
def table():
    x0,x1,y0,y1=TB['x']-TB['w']/2,TB['x']+TB['w']/2,TB['y']-TB['d']/2,TB['y']+TB['d']/2;h=TB['h'];e=.115;b=B();tt=props.M['tabletop'];n=5;q=np.linspace(y0+.0,y1,n+1)
    for i in range(n):b.box((x0+e+.0006,q[i]+.0005,h-.042),(x1-e-.0006,q[i+1]-.0005,h),tint=R.uniform(-.7,.7),grain=0)
    for a,c in((x0,x0+e),(x1-e,x1)):b.box((a,y0-.003,h-.043),(c,y1+.003,h+.0006),tint=R.uniform(-.6,.2),grain=1)
    o=b.obj('ttop',tt,.0045,3);b=B()
    for x in(x0+e/2,x1-e/2):
        for y in(y0+.10,TB['y'],y1-.10):b.box((x-.0095,y-.0095,h-.01),(x+.0095,y+.0095,h+.0009),tint=-1,grain=2)
    b.obj('pegs',props.M['walnutD'],.0016);b=B();k=.05
    for y in(y0+k,y1-k):b.box((x0+k+.03,y-.011,h-.135),(x1-k-.03,y+.011,h-.0425))
    for x in(x0+k,x1-k):b.box((x-.011,y0+k+.03,h-.135),(x+.011,y1-k-.03,h-.0425))
    for x in(x0+k,x1-k):
        for y in(y0+k,y1-k):b.box((x-.039,y-.039,0),(x+.039,y+.039,h-.0425),grain=2)
    b.obj('tlegs',props.M['walnut'],.004,3)
    T_=lambda x,y,a:Matrix.Translation((x,y,h+.0012))@Matrix.Rotation(math.radians(a),4,'Z')
    place(atlas(),T_(3.275,-4.50,11));o,hh=sextant();place(o,T_(3.79,-4.775,31)@Matrix.Translation((0,0,hh*1.10*.975))@Matrix.Rotation(math.radians(-15),4,'X')@Matrix.Scale(1.10,4))
    place(mug(),T_(3.765,-4.375,8));o,hh=ship();place(o,T_(4.005,-4.375,40)@Matrix.Translation((0,0,hh*.86))@Matrix.Scale(.86,4))
def corner():
    o,a=chair();o+=throw(a);place(o,Matrix.Translation((1.60,-1.70,0))@Matrix.Rotation(math.radians(74),4,'Z')@Matrix.Scale(1.04,4))
    X,Y,h,rr=1.193,-2.452,.445,.30;wd=props.M['walnut'];lathe('sttop',[(0,h),(rr-.02,h),(rr-.006,h-.002),(rr,h-.008),(rr+.001,h-.016),(rr-.006,h-.024),(rr-.018,h-.028),(0,h-.028)],props.M['tabletop'],(X,Y,0),96)
    V=[];n=96;b=B();L=[]
    for i in range(n):a_=2*math.pi*i/n;L.append([(X+q*math.cos(a_),Y+q*math.sin(a_),z) for q,z in((rr-.045,h-.028),(rr-.045,h-.100),(rr-.040,h-.104),(rr-.040,h-.112),(rr-.065,h-.112))])
    b.ring(L)
    for k in range(4):
        a_=math.radians(34+45+90*k);M_=Matrix.Translation((X+(rr-.062)*math.cos(a_),Y+(rr-.062)*math.sin(a_),0))@Matrix.Rotation(a_,4,'Z');b.box((-.021,-.021,0),(.021,.021,h-.030),M_,grain=2)
    b.obj('stleg',wd,.0025);books=((.235,.165,.034,(.115,.018,.013),10),(.215,.155,.030,(.10,.045,.018),4));z=h+.001;D_=lambda dx,dz:(X+dx*.829-dz*.559,Y+dx*.559+dz*.829) # dx to the right in view, dz away
    pg=old.page
    def book(cx,cy,z,w,d,t,c,a_):
        Mx=Matrix.Translation((cx,cy,z))@Matrix.Rotation(math.radians(34+a_),4,'Z');b=B();b.box((-w/2,-d/2,0),(w/2,d/2,.0035),Mx,tint=0);b.box((-w/2,-d/2,t-.0035),(w/2,d/2,t),Mx,tint=0);b.box((-w/2,-d/2-.002,.0),(w/2,-d/2+.004,t),Mx,tint=0);b.obj('tbk',flat('tb%d'%int(c[0]*1e4+t*1e4),c,.45,Coat_Weight=.2),.0016,2);b=B();b.box((-w/2+.006,-d/2+.004,.0035),(w/2-.006,d/2-.006,t-.0035),Mx,tint=0);b.obj('tbp',pg);br=B()
        for q in(-.36,.36,.30,-.30):br.box((w*q-.0022,-d/2-.0026,.002),(w*q+.0022,-d/2+.001,t-.002),Mx)
        br.obj('tbg',props.M['brG'])
    cx,cy=D_(-.055,-.035);book(cx,cy,z,.255,.175,.036,(.105,.017,.012),-4);book(cx,cy,z+.0365,.235,.165,.031,(.085,.038,.016),5);zl=z+.0365+.0315;o,LP_=lamp();place(o,Matrix.Translation((cx,cy,zl))@Matrix.Scale(1.12,4))
    kx,ky=D_(.165,-.075);book(kx,ky,z,.150,.110,.030,(.11,.020,.014),-10);place(clock(),Matrix.Translation((kx,ky,z+.0305))@Matrix.Rotation(math.radians(26),4,'Z')@Matrix.Scale(1.12,4));return (cx,cy,zl+.40)
def leafmat(v):
    m,t,p=nt('ivyM%d'%v);L=t.links;T4='/work/fireside/tx/';im=nd(t,'ShaderNodeTexImage',image=img(T4+'leaf%d.png'%v),interpolation='Cubic');ih=nd(t,'ShaderNodeTexImage',image=img(T4+'leafh%d.png'%v,'Non-Color'),interpolation='Cubic');age=nd(t,'ShaderNodeAttribute',attribute_name='age');val=nd(t,'ShaderNodeAttribute',attribute_name='val');g=nd(t,'ShaderNodeNewGeometry')
    # age 0: old and dark, 1: young, thin, yellow green
    yo=nd(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');yo.inputs[0].default_value=1;L.new(im.outputs[0],yo.inputs[6]);yo.inputs[7].default_value=(3.0,2.15,1.5,1);mx=nd(t,'ShaderNodeMix',data_type='RGBA');L.new(age.outputs['Fac'],mx.inputs[0]);L.new(im.outputs[0],mx.inputs[6]);L.new(yo.outputs[2],mx.inputs[7])
    hs=nd(t,'ShaderNodeHueSaturation');L.new(mx.outputs[2],hs.inputs['Color']);L.new(val.outputs['Fac'],hs.inputs['Value'])
    un=nd(t,'ShaderNodeMix',data_type='RGBA');L.new(g.outputs['Backfacing'],un.inputs[0]);L.new(hs.outputs[0],un.inputs[6]);pal=nd(t,'ShaderNodeMix',data_type='RGBA');pal.inputs[0].default_value=.55;L.new(hs.outputs[0],pal.inputs[6]);pal.inputs[7].default_value=(.085,.115,.050,1);L.new(pal.outputs[2],un.inputs[7]);L.new(un.outputs[2],p.inputs['Base Color'])
    b=nd(t,'ShaderNodeBump');b.inputs['Strength'].default_value=.95;b.inputs['Distance'].default_value=.0045;L.new(ih.outputs[0],b.inputs['Height']);n=nd(t,'ShaderNodeTexNoise');n.inputs['Scale'].default_value=420;tc=nd(t,'ShaderNodeTexCoord');L.new(tc.outputs['Object'],n.inputs[0]);b2=nd(t,'ShaderNodeBump');b2.inputs['Strength'].default_value=.25;b2.inputs['Distance'].default_value=.0006;L.new(n.outputs[0],b2.inputs['Height']);L.new(b.outputs[0],b2.inputs['Normal']);L.new(b2.outputs[0],p.inputs['Normal'])
    p.inputs['Roughness'].default_value=.46;p.inputs['Specular IOR Level'].default_value=.35;p.inputs['Coat Weight'].default_value=.85;p.inputs['Coat Roughness'].default_value=.13;p.inputs['Coat IOR'].default_value=1.50;L.new(b.outputs[0],p.inputs['Coat Normal'])
    tl=nd(t,'ShaderNodeBsdfTranslucent');tcx=nd(t,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY');tcx.inputs[0].default_value=1;L.new(hs.outputs[0],tcx.inputs[6]);tcx.inputs[7].default_value=(2.6,2.4,.9,1);L.new(tcx.outputs[2],tl.inputs[0]);L.new(b.outputs[0],tl.inputs['Normal']);ms=nd(t,'ShaderNodeMixShader');ms.inputs[0].default_value=.24;L.new(p.outputs[0],ms.inputs[1]);L.new(tl.outputs[0],ms.inputs[2]);L.new(ms.outputs[0],t.nodes['Material Output'].inputs[0]);return m
def ivy():
    global IVY;C.view_layer.update();ex=set(bpy.data.objects);rng=random.Random(23);SHP=np.load('/work/fireside/tx/leafshape.npy');na,nr=72,11;TH=np.linspace(0,2*np.pi,na+1)[:-1];Q=np.linspace(0,1,nr)**.9;VV=[[] for _ in range(4)];UV=[[] for _ in range(4)];AG=[[] for _ in range(4)];VA=[[] for _ in range(4)];CNT=[0]*4
    F0=np.array([[i*nr+j,i*nr+j+1,((i+1)%na)*nr+j+1,((i+1)%na)*nr+j] for i in range(na) for j in range(nr-1)])
    nr_=np.random.default_rng(4)
    def leaf(p,dirn,nn,s,age,val):
        """p: where the stalk meets the blade. dirn: towards the tip. nn: the glossy side"""
        v=rng.randrange(4);R=np.interp(TH,np.linspace(0,2*np.pi,361),SHP[v]);x=(np.sin(TH)*R)[:,None]*Q[None];y=(np.cos(TH)*R)[:,None]*Q[None];r2=x*x+y*y
        fold=rng.uniform(.14,.50);curl=rng.uniform(.20,.95);side=rng.uniform(-.10,.30);ph=rng.uniform(0,6.28);w=rng.uniform(.03,.075)
        z=fold*np.sqrt(x*x+.004)-curl*np.clip(y,0,2)**2*.55-side*x*x-.22*np.clip(-y,0,1)**2+w*np.sin(3*TH[:,None]+ph)*r2+.5*w*np.sin(7*TH[:,None]+ph*2)*r2*np.sqrt(r2)+rng.uniform(-.10,.10)*x*y
        xx=dirn.cross(nn).normalized();B3=np.array([[*xx],[*dirn],[*nn]]);P=np.stack([x,y,z],-1).reshape(-1,3)*s@B3+np.array(p);VV[v].append(P);UV[v].append(np.stack([(x+.85)/1.7,(y+.55)/1.7],-1).reshape(-1,2));AG[v].append(np.full(na*nr,age));VA[v].append(np.full(na*nr,val));CNT[v]+=1
    stemO=noisy('stemO',[(.052,.030,.014),(.105,.066,.032)],40,.8,.5,.0015);stemY=noisy('stemY',[(.060,.070,.022),(.120,.085,.034)],40,.55,.3,.001);top=Vector((.205,-.20,2.40))
    potm=oldbrass('obrassPot',rough=(.22,.42),tint=(.78,.47,.22),pat=.62);b=B();b.box((.06,-.29,2.318),(.35,-.05,2.340));b.obj('ivsh',wal,.004)
    lathe('pot',[(0,0),(.052,0),(.060,.003),(.074,.030),(.088,.072),(.096,.104),(.099,.108),(.103,.110),(.105,.116),(.103,.122),(.097,.123),(.092,.116),(.088,.104),(0,.098)],potm,(top.x,top.y,2.341),64);lathe('soil',[(0,.108),(.091,.104)],noisy('soilM',[(.010,.007,.005),(.035,.024,.016)],60,.95,1,.004),(top.x,top.y,2.341),40)
    LIGHT_=Vector((.42,-.50,.76)).normalized()
    def vine(p0,d0,ln,grav,seed,s0,s1,dens,th=.0034):
        r=random.Random(seed);pts=[p0.copy()];v=d0.normalized();st=.012;tot=0;pt=p0.copy();wob=r.uniform(0,6.28)
        while tot<ln:
            tot+=st;v=v+Vector((.045*math.sin(tot*23+wob)+r.gauss(0,.035),.035*math.cos(tot*19+wob*1.7)+r.gauss(0,.03),-grav*(1.0 if v.z>-.92 else .10)));v.normalize();pt=pt+v*st
            if pt.y>-.070:pt.y=-.070;v.y=min(v.y,-.03)
            if pt.x<.022:pt.x=.022;v.x=max(v.x,.03)
            pts.append(pt.copy())
        n=len(pts);tube('vine',pts,[max(.0010,th*(1-.72*i/n)) for i in range(n)],stemO if ln>.25 else stemY,7)
        i=r.uniform(1,3);side_=1
        while i<n-1:
            k=int(i);u=k/n;tp=(pts[min(k+1,n-1)]-pts[k-1]).normalized();sz=(s0+(s1-s0)*u)*r.uniform(.62,1.22);sz=max(sz,.020)
            # stalks leave the stem left and right in turn and lift the blade towards the light, the tip hangs
            o=tp.cross(Vector((0,1,0)));o=o.normalized() if o.length>.1 else Vector((1,0,0));a=r.uniform(-.9,.55);out=(o*side_*math.cos(a)+Vector((0,-1,0))*(.55+.6*r.random())+Vector((0,0,r.uniform(-.15,.55)))).normalized();sl=sz*r.uniform(.45,.95)
            q=pts[k]+out*sl+Vector((0,0,-.10*sl));
            if q.y>-.066:q.y=-.066-r.uniform(0,.012)
            if q.x<.024:q.x=.024
            mid=(pts[k]+q)/2+Vector((0,0,.16*sl));tube('stalk',[pts[k],(pts[k]*2+mid)/3+Vector((0,0,.03*sl)),mid,(mid+q*2)/3+Vector((0,0,.05*sl)),q],[.0014,.0012,.0011,.0011,.0013],stemY,6)
            nn=(LIGHT_*.62+Vector((0,-1,.10))*.42+out*.80+Vector((r.gauss(0,.50),r.gauss(0,.36),r.gauss(0,.42)))).normalized()
            if r.random()<.06:nn=-nn
            dirn=(Vector((0,0,-1))*r.uniform(.55,1.0)+out*r.uniform(.25,.85)+Vector((r.gauss(0,.22),0,0)));dirn=(dirn-nn*dirn.dot(nn)).normalized();ag=min(1,max(0,(u-.60)/.40*.75+r.gauss(.02,.10)));leaf(q,dirn,nn,sz,ag,r.uniform(.72,1.30));side_*=-1;i+=dens*(.8+.5*r.random())*(sz/.055)**.6
    # the crown: short shoots that rise and spill over the rim all round
    for k in range(46):
        a=2.39996*k+rng.uniform(-.2,.2);ra=rng.uniform(.01,.075);d=Vector((math.cos(a),math.sin(a)*.8-.18,rng.uniform(.35,1.25)));vine(top+Vector((ra*math.cos(a),ra*math.sin(a),.045)),d,rng.uniform(.10,.24),rng.uniform(.07,.13),100+k,.070,.040,2.3,.0026)
    # trailing strands, no two of a length, hanging apart so that they read one by one
    for k,(x,y,ln,s0) in enumerate(((-.62,-.75,.60,.074),(-.25,-.95,.93,.078),(.12,-1.0,.50,.080),(.45,-.90,1.05,.076),(.85,-.60,.72,.074),(1.0,-.15,.42,.070),(-.95,-.35,.36,.070),(.02,-.85,.76,.070),(.68,-.80,.34,.078),(-.45,-.90,.30,.080),(.28,-.95,.28,.080),(-.80,-.55,.80,.070),(.30,-.70,.62,.066),(-.10,-1.0,.40,.080),(.95,-.40,.88,.066),(.60,-.95,.52,.074))):
        d=Vector((x,y,.55));vine(top+Vector((x*.06,y*.055,.05)),d,ln,.085,300+k,s0,.030,2.35)
    for v in range(4):
        n=CNT[v];Fv=np.concatenate([F0+i*na*nr for i in range(n)]);fmesh('ivy',np.concatenate(VV[v]),Fv,leafmat(v),uv=np.concatenate(UV[v]),attrs={'age':np.concatenate(AG[v]),'val':np.concatenate(VA[v])})
    print('leaves',sum(CNT));C.view_layer.update();IVY=[o for o in bpy.data.objects if o not in ex]
def spots():
    global SPOTS;SPOTS=[(.62,-.52),(2.86,-.72),(3.60,-4.0)]
    for x,y in SPOTS:lathe('can',[(.052,H+.01),(.052,H-.062),(.050,H-.066),(.046,H-.064),(.044,H-.050)],flat('canM',(.020,.017,.015),.4,.5),(x,y,0),40);o=lathe('canl',[(0,H-.052),(.0435,H-.052)],emit('spotE',(1,.74,.46),14),(x,y,0),32);o.name='canl'
shell();windows();panelling();firewall();firebox();grate_logs();mantel();bookcase();picture();firewood();rugs();table();LPOS=corner();ivy();spots()
exec(open('/work/fireside/light2.py').read())
