import ctypes as ct,numpy as np,glob,os
P='/usr/local/lib/python3.13/dist-packages/bpy/lib/'
for x in sorted(glob.glob(P+'libtbb*')): 
    try: ct.CDLL(x,ct.RTLD_GLOBAL)
    except OSError: pass
L=ct.CDLL(P+'libOpenImageDenoise.so.2');V=ct.c_void_p
L.oidnNewDevice.restype=V;L.oidnNewDevice.argtypes=[ct.c_int];L.oidnCommitDevice.argtypes=[V];L.oidnNewFilter.restype=V;L.oidnNewFilter.argtypes=[V,ct.c_char_p]
L.oidnSetSharedFilterImage.argtypes=[V,ct.c_char_p,V,ct.c_int]+[ct.c_size_t]*5;L.oidnSetFilterBool.argtypes=[V,ct.c_char_p,ct.c_bool];L.oidnSetFilterInt.argtypes=[V,ct.c_char_p,ct.c_int];L.oidnCommitFilter.argtypes=[V];L.oidnExecuteFilter.argtypes=[V];L.oidnGetDeviceError.argtypes=[V,ct.POINTER(ct.c_char_p)];L.oidnReleaseFilter.argtypes=[V]
D=L.oidnNewDevice(1);L.oidnCommitDevice(D)
def run(c,alb=None,nrm=None,clean=False,hdr=True):
    c=np.ascontiguousarray(c,'f4');o=np.empty_like(c);h,w=c.shape[:2];f=L.oidnNewFilter(D,b'RT');keep=[c,o]
    for n,a in((b'color',c),(b'albedo',alb),(b'normal',nrm),(b'output',o)):
        if a is None:continue
        a=a if a is o else np.ascontiguousarray(a,'f4');keep.append(a);L.oidnSetSharedFilterImage(f,n,a.ctypes.data_as(V),3,w,h,0,0,0)
    if n:L.oidnSetFilterBool(f,b'hdr',hdr)
    if clean:L.oidnSetFilterBool(f,b'cleanAux',True)
    L.oidnSetFilterInt(f,b'maxMemoryMB',2500);L.oidnCommitFilter(f);L.oidnExecuteFilter(f);e=ct.c_char_p()
    if L.oidnGetDeviceError(D,ct.byref(e)):print('OIDN',e.value)
    L.oidnReleaseFilter(f);return o
def aux(ch):
    g=lambda s:np.dstack([ch[f'ViewLayer.{s}.{x}'] for x in('RGB' if 'Albedo' in s else 'XYZ')]).astype('f4')
    a=np.clip(g('Denoising Albedo')+g('Denoising Specular Albedo'),0,1);n=g('Denoising Normal');return a,n
