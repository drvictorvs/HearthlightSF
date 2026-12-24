VL=C.view_layer;GROUPS=['fireL','fireM','fireR','coal','moon','lamp','spot','fill']
for g in GROUPS:VL.lightgroups.add(name=g)
def lg(o,g):o.lightgroup=g
def ell(name,c,r,col,s,g):
    V=[];F=[];n=16;m=24
    for i in range(n+1):
        for j in range(m):t_=math.pi*i/n;a=2*math.pi*j/m;V.append((c[0]+r[0]*math.sin(t_)*math.cos(a),c[1]+r[1]*math.sin(t_)*math.sin(a),c[2]+r[2]*math.cos(t_)))
    for i in range(n):
        for j in range(m):F.append([i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j])
    o=mesh(name,V,F,mat=emit(name,col,s),smooth=True);o.visible_camera=False;o.visible_shadow=False;lg(o,g);return o
def coll(name,objs,excl=False):
    c=bpy.data.collections.new(name)
    for o in objs:c.objects.link(o)
    if excl:
        for x in c.collection_objects:x.light_linking.link_state='EXCLUDE'
    return c
nm=lambda *p:[o for o in bpy.data.objects if o.type=='MESH' and any(o.name.split('.')[0]==q for q in p)]
INN=nm('firebrick','fbm','fbfloor','fbtop','log','coals','ash','gb','gc','gd','gf','gk','gl','surround');MID=nm('hearth','beam','beame','corbel','corbele')
FARW=nm('panels','winwood','lat','sash','boss');cOut=coll('cOut',INN+MID+FARW,True);cFar=coll('cFar',FARW);HOT=LOGS+[CO];cIn=coll('cIn',[o for o in INN if o not in HOT]);cHot=coll('cHot',HOT);cMid=coll('cMid',MID);FCOL=(1,.455,.125);fs=float(OPT.get('fire',250));FY=.18
for c_,k_,tag in((cOut,1,''),(cIn,float(OPT.get('inn',.050)),'i'),(cHot,.012,'k'),(cMid,float(OPT.get('mid',.16)),'m'),(cFar,float(OPT.get('far',.22)),'f')):
    for o in(ell('eL'+tag,(FC-.24,FY,OZ0+.33),(.10,.06,.12),FCOL,fs*.8*k_,'fireL'),ell('eM'+tag,(FC+.0,FY,OZ0+.40),(.11,.06,.17),FCOL,fs*k_,'fireM'),ell('eR'+tag,(FC+.23,FY,OZ0+.32),(.10,.06,.11),FCOL,fs*.8*k_,'fireR')):
        o.light_linking.receiver_collection=c_
        if tag in('','f'):o.visible_glossy=False
LEA=[o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0]==M['leather']];cOut2=coll('cOut2',INN+MID+FARW+LEA,True);cLea=coll('cLea',LEA)
for c_,k_,tag in((cOut2,1,'g'),(cFar,.3,'h'),(cLea,1.25,'w')): # what polished things see: a larger, calmer flame
    for o in(ell('eL'+tag,(FC-.24,FY,OZ0+.33),(.15,.08,.19),FCOL if tag!='w' else (1,.27,.035),fs*.8*k_*.27,'fireL'),ell('eM'+tag,(FC+.0,FY,OZ0+.42),(.16,.08,.27),FCOL if tag!='w' else (1,.27,.035),fs*k_*.27,'fireM'),ell('eR'+tag,(FC+.23,FY,OZ0+.32),(.15,.08,.18),FCOL if tag!='w' else (1,.27,.035),fs*.8*k_*.27,'fireR')):
        o.light_linking.receiver_collection=c_;o.visible_diffuse=False
for o in LOGS+[CO]:lg(o,'coal')
for o in bpy.data.objects: # inside the firebox the light sits low, among the embers, so the bricks fade upwards
    if o.name in('eLi','eMi','eRi'):
        for v in o.data.vertices:v.co.z=OZ0+.17+(v.co.z-(OZ0+.35))*.55
for x_,k_ in((-.27,.8),(0,1),(.27,.8)):
    o=ell('eC',(FC+x_,.20,OZ0+.085),(.11,.09,.030),(1,.215,.030),float(OPT.get('emb',34))*k_,'coal');o.light_linking.receiver_collection=cIn
def light(kind,name,loc,e,col,g,size=.1,rot=(0,0,0),sy=None,spread=None,cone=None,blend=.6):
    l=bpy.data.lights.new(name,kind);l.energy=e;l.color=col;o=link(bpy.data.objects.new(name,l));o.location=loc;o.rotation_euler=rot
    if kind=='AREA':
        l.shape='RECTANGLE';l.size=size;l.size_y=sy or size
        if spread:l.spread=spread
    elif kind=='SUN':l.angle=size
    else:l.shadow_soft_size=size
    if kind=='SPOT':l.spot_size=math.radians(cone);l.spot_blend=blend
    o.visible_camera=False;lg(o,g);return o
aim=lambda a,b:(Vector(b)-Vector(a)).to_track_quat('-Z','Y').to_euler()
f=lambda k,d:float(OPT.get(k,d));WARM=(1,.60,.29)
light('AREA','sky',(-.75,-1.55,1.55),f('sky',18),(.28,.47,1),'moon',2.6,aim((-.75,-1.55,1.55),(1,-1.55,1.2)),2.5)
d=Vector((1,.10,-.62)).normalized();light('SUN','moonl',(-9,0,9),f('moon',.55),(.46,.64,1),'moon',.03,d.to_track_quat('-Z','Y').to_euler())
light('POINT','lampin',LPOS,f('lamp',10),(1,.64,.31),'lamp',.045)
for o in nm('shade'):lg(o,'lamp')
s=SPOTS;zc=H-.075
light('SPOT','sp1',(s[0][0],s[0][1],zc),f('sp1',60),WARM,'spot',.03,aim((s[0][0],s[0][1],zc),(.50,-.06,1.2)),cone=74,blend=.9)
light('SPOT','sp2',(s[1][0],s[1][1],zc),f('sp2',56),WARM,'spot',.035,aim((s[1][0],s[1][1],zc),(2.86,-.02,1.75)),cone=78,blend=.8)
light('SPOT','sp3',(s[2][0],s[2][1],zc),f('sp3',52),WARM,'spot',.035,aim((s[2][0],s[2][1],zc),(3.62,-4.45,.4)),cone=52,blend=1)
for o in nm('canl'):lg(o,'spot')
light('SPOT','sp4',(4.05,-1.25,zc),f('sp4',64),WARM,'spot',.05,aim((4.05,-1.25,zc),(4.35,-.05,1.45)),cone=70,blend=1)
light('AREA','case',(.89,-.0+.03,2.425),f('case',2.6),(1,.62,.33),'spot',1.05,aim((.89,.03,2.425),(.89,.12,1.0)),.03)
light('AREA','case2',(.89,.012,1.5),f('case2',1.6),(1,.62,.33),'spot',1.1,aim((.89,.012,1.5),(.89,.3,1.5)),1.6)
light('AREA','fill',(5.4,-7.4,2.5),f('fill',20),(1,.72,.50),'fill',3,aim((5.4,-7.4,2.5),(1.2,-1.2,1.0)),2)
light('AREA','fill2',(4.6,-3.2,2.86),f('fill2',10),(1,.70,.46),'fill',2.4,(0,0,0),2.4)
for n_ in('fill','fill2','case','case2'):bpy.data.objects[n_].visible_glossy=False # broad fill must not flatten the metal
for k_,(x_,y_,z_,e_) in enumerate(((1.15,-1.55,2.78,5),(3.95,-1.75,2.78,6),(2.45,-2.75,2.80,6),(4.95,-4.05,2.55,7),(2.55,-5.55,2.35,6),(4.35,-6.10,2.60,5))):light('POINT','glint%d'%k_,(x_,y_,z_),e_*f('glint',1),WARM,'spot',.022)
CARDS=(('cardA',(2.75,-5.75,1.75),(3.75,-4.7,.55),2.2,.55,.10),('cardB',(4.75,-3.35,1.55),(3.9,-4.5,.5),2.0,.10,.5),('cardC',(1.75,-1.35,2.55),(2.8,-.2,1.9),1.8,.45,.09),('cardD',(4.05,-1.15,2.05),(2.95,-.2,1.95),1.6,.08,.45),('cardF',(5.35,-7.05,2.25),(3.8,-4.7,.6),5.0,.95,.42),('cardG',(5.9,-5.2,1.35),(3.8,-4.7,.55),2.4,.12,.8),('cardE',(3.55,-3.05,1.95),(1.7,-1.75,.7),3.0,.75,.12))
SHINY=[o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('obrass')];cDull=coll('cDull',SHINY,True);cShiny=coll('cShiny',SHINY)
for n_,loc_,to_,e_,sx_,sy_ in CARDS:light('AREA',n_,loc_,e_,(1,.66,.36),'spot',sx_,aim(loc_,to_),sy_).light_linking.receiver_collection=cDull
for n_,loc_,to_,e_,sx_,sy_ in CARDS: # the same cards, warmer white, seen only by the brass; the one behind the viewer hangs lower
    if n_=='cardF':loc_,e_,sx_,sy_=(5.05,-7.15,1.76),5.2,1.10,.44
    light('AREA',n_+'s',loc_,e_,(1,.80,.54) if n_ in('cardA','cardB','cardF','cardG') else (1,.66,.36),'spot',sx_,aim(loc_,to_),sy_).light_linking.receiver_collection=cShiny
HIDE=[o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0]==M['leather']];cHide=coll('cHide',HIDE) # firelight sliding over the waxed leather
for n_,loc_,e_,sx_,sy_,g_ in(('fxA',(4.15,-.92,.62),8.0,.07,.55,'fireR'),('fxB',(3.60,-.55,.90),5.0,.35,.10,'fireM'),('fxC',(3.15,-.35,1.45),6.0,.30,.12,'fireL')):o=light('AREA',n_,loc_,e_*f('fx',1),(1,.27,.035),g_,sx_,aim(loc_,(1.75,-1.75,.62)),sy_);o.visible_diffuse=False;o.light_linking.receiver_collection=cHide
bpy.data.objects['lampin'].visible_glossy=False
# the plant gets its own, gentler share of the corner spot; the firewood a warm bounce off the hearth floor. nothing else sees either
cIvy=coll('cIvy',IVY);cNoIvy=coll('cNoIvy',IVY,True);cFw=coll('cFw',FWOOD);bpy.data.objects['sp1'].light_linking.receiver_collection=cNoIvy
light('SPOT','sp1i',(s[0][0]+.06,s[0][1]-.10,zc),f('ivy',20),(1,.72,.42),'spot',.05,aim((s[0][0]+.06,s[0][1]-.10,zc),(.24,-.20,2.10)),cone=80,blend=.9).light_linking.receiver_collection=cIvy
light('AREA','ivyk',(1.35,-1.55,2.05),f('ivyk',2.7),(1,.74,.46),'spot',.15,aim((1.35,-1.55,2.05),(.2,-.2,2.05)),.15).light_linking.receiver_collection=cIvy
light('AREA','fwk2',(3.7,-2.2,1.5),f('fwk2',.75),(1,.56,.25),'spot',.5,aim((3.7,-2.2,1.5),(4.05,-.35,.33)),.5).light_linking.receiver_collection=cFw
light('AREA','fwk',(3.12,-.86,1.02),f('fwk',1.55),(1,.54,.23),'spot',.10,aim((3.12,-.86,1.02),(4.05,-.42,.33)),.10).light_linking.receiver_collection=cFw
light('AREA','fwf',(3.05,-1.05,.12),f('fwf',1.5),FCOL,'fireR',.55,aim((3.05,-1.05,.12),(4.0,-.38,.30)),.12).light_linking.receiver_collection=cFw
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1);wd.node_tree.nodes['Background'].inputs[1].default_value=0
cam_blender(bpy,S,link)
S.render.engine='CYCLES';cy=S.cycles;cy.samples=SPP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=f('ad',.03);cy.max_bounces=7;cy.diffuse_bounces=4;cy.glossy_bounces=4;cy.transmission_bounces=6;cy.transparent_max_bounces=16;cy.caustics_reflective=False;cy.caustics_refractive=False;cy.sample_clamp_indirect=4;cy.use_denoising=False;cy.blur_glossy=.5;cy.device='CPU'
S.render.film_transparent=True;S.render.resolution_x=W0;S.render.resolution_y=W0*9//16;S.render.resolution_percentage=100;S.render.use_persistent_data=False
VL.use_pass_z=True;VL.use_pass_normal=True;VL.cycles.denoising_store_passes=True;S.view_settings.view_transform='Standard';S.render.filepath=OUT;im_=S.render.image_settings
try:im_.media_type='MULTI_LAYER_IMAGE'
except Exception as e:print('media',e)
im_.file_format='OPEN_EXR_MULTILAYER';im_.color_depth='16';im_.exr_codec='ZIP'
if OPT.get('crop'):
    x0,y0,x1,y1=eval(OPT['crop']);S.render.use_border=True;S.render.use_crop_to_border=bool(OPT.get('cb'));S.render.border_min_x=x0;S.render.border_max_x=x1;S.render.border_min_y=1-y1;S.render.border_max_y=1-y0
import time;t0=time.time()
if OPT.get('mask'):exec(open('/work/fireside/mask2.py').read())
elif OPT.get('tiles'):
    import os
    S.render.use_border=True;S.render.use_crop_to_border=True;CO_=4;RO_=3
    for k_ in range(CO_*RO_):
        i_,j_=k_%CO_,k_//CO_;fn='/work/fireside/tiles/t%02d@%d@%d.exr'%(k_,i_*960,j_*720)
        if os.path.exists(fn):continue
        S.render.border_min_x=i_/CO_;S.render.border_max_x=(i_+1)/CO_;S.render.border_min_y=1-(j_+1)/RO_;S.render.border_max_y=1-j_/RO_;S.render.filepath='/work/fireside/tiles/_w.exr';t1=time.time();bpy.ops.render.render(write_still=True);os.rename('/work/fireside/tiles/_w.exr',fn);print('TILE',k_,round(time.time()-t1),flush=True)
elif OPT.get('patch'):
    S.render.use_border=True;S.render.use_crop_to_border=True
    for n_,x0,y0,x1,y1 in eval(OPT['patch']):
        S.render.border_min_x=x0/3840;S.render.border_max_x=x1/3840;S.render.border_min_y=1-y1/2160;S.render.border_max_y=1-y0/2160;S.render.filepath='/work/fireside/%s_%s@%d@%d.exr'%(OPT.get('pre','patch'),n_,x0,y0);t1=time.time();bpy.ops.render.render(write_still=True);print('PATCH',n_,round(time.time()-t1),flush=True)
elif not OPT.get('dry'):bpy.ops.render.render(write_still=True)
print('TIME',round(time.time()-t0,1),'polys',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
