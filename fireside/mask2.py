# where the scene lies in depth, for the flames: behind the front bars, behind the front logs, inside the opening
m=bpy.data.materials.new('msk');m.use_nodes=True;t=m.node_tree;t.nodes.clear();g=nd(t,'ShaderNodeNewGeometry');sx=nd(t,'ShaderNodeSeparateXYZ');t.links.new(g.outputs['Position'],sx.inputs[0]);cb=nd(t,'ShaderNodeCombineColor')
for k,(a,b_) in enumerate(((.225,.300),(.062,.080),(-.012,.004))):
    q=nd(t,'ShaderNodeMapRange');q.inputs['From Min'].default_value=a;q.inputs['From Max'].default_value=b_;t.links.new(sx.outputs[1],q.inputs[0]);t.links.new(q.outputs[0],cb.inputs[k])
e=nd(t,'ShaderNodeEmission');t.links.new(cb.outputs[0],e.inputs[0]);o=nd(t,'ShaderNodeOutputMaterial');t.links.new(e.outputs[0],o.inputs[0]);VL.material_override=m
for o_ in list(bpy.data.objects):
    if o_.type=='LIGHT' or o_.name.startswith(('eL','eM','eR')):bpy.data.objects.remove(o_)
cy.samples=32;cy.use_adaptive_sampling=False;cy.max_bounces=0;S.render.resolution_x=3840;S.render.resolution_y=2160
from cam2 import *
bpy.ops.render.render(write_still=True)
