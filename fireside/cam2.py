import numpy as np
C=np.array([4.945,-6.555,.95]);f=np.array([-.559193,.829037,0]);r=np.array([.829037,.559193,0]);u=np.array([0,0,1.]);FO=1886*2;HZ=1060.
def pj(p):
    d=np.array(p,float)-C;z=d@f;return 1920+FO*(d@r)/z,HZ-FO*(d@u)/z,z
def cam_blender(bpy,S,link):
    from mathutils import Matrix
    c=bpy.data.cameras.new('cam');o=link(bpy.data.objects.new('cam',c));S.camera=o
    o.matrix_world=Matrix(((r[0],0,-f[0],C[0]),(r[1],0,-f[1],C[1]),(0,1,0,C[2]),(0,0,0,1)));c.sensor_width=36;c.lens=FO/3840*36;c.shift_y=-(1080-HZ)/3840;c.clip_start=.05;c.clip_end=2000;return o
