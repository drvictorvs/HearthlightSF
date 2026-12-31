"""Stand-ins for the photos of wood, brass, onyx and marble, made from noise: python3 standins.py. For the small pieces of icons.py, which only take
faint smudges and veins from them. Files that are there already are kept. The room light is the one that comes with Blender (interior.exr, Poly Haven)."""
import os,shutil,numpy as np,cv2
S='/work/art/src/';N=2048;r=np.random.default_rng(23)
def noise(sx,sy=None,oct=5,p=.55):
    """tiles, 0..1; sx, sy: size of the largest features in pixels"""
    sy=sy or sx;o=np.zeros((N,N),np.float32);a=1.
    for i in range(oct):
        w,h=max(2,int(N/sx*2**i)),max(2,int(N/sy*2**i));w,h=min(w,N),min(h,N);g=r.random((h,w)).astype(np.float32);g=np.pad(g,2,mode='wrap');k=(N/w,N/h)
        g=cv2.resize(g,(round((w+4)*k[0]),round((h+4)*k[1])),interpolation=cv2.INTER_CUBIC);x,y=round(2*k[0]),round(2*k[1]);o+=a*g[y:y+N,x:x+N];a*=p
    o-=o.min();return o/o.max()
def put(n,a):
    f=S+n+'.jpg'
    if not os.path.exists(f):cv2.imwrite(f,np.clip(a*255,0,255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,95]);print('made',f)
def tone(a,c0,c1):return (np.array(c0)+(np.array(c1)-np.array(c0))*a[...,None])/255.
if __name__=='__main__':
    os.makedirs(S,exist_ok=True);g=noise(700,26,6);put('wood_color',tone(np.clip(g*1.5-.25,0,1),(42,24,12),(128,82,44)))
    b=.6*noise(300)+.4*noise(90,14);put('brass_color',tone(b,(150,118,62),(214,178,110)));put('brass_roughness',tone(noise(220)*.7+noise(60,8)*.3,(50,50,50),(110,110,110)))
    w=noise(500,170,5);put('onyx_color',tone(.5+.5*np.sin(w*26),(70,60,52),(210,196,176)));m=noise(420,oct=6);v=np.exp(-(np.abs(m-.5)/.018)**1.2);put('marble',tone(np.clip(.35+.25*noise(260)+v*.6,0,1),(60,60,60),(240,240,240)))
    if not os.path.exists(S+'interior.exr'):
        import bpy;d=os.path.join(bpy.utils.resource_path('LOCAL'),'datafiles/studiolights/world/interior.exr');shutil.copy(d,S)
