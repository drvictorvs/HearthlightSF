"""Prepares the pictures in art/ for the two passes over the menus.
art/x.z: the pixels as a movie stores them (alpha first, premultiplied, zlib). ../hl/tex: the same as PNG, named after their checksum, by which the second pass finds them in a movie."""
import zlib,hashlib,numpy as np
from pathlib import Path
from PIL import Image
S=Path(__file__).absolute().parent;T=S.parent/'hl/tex';T.mkdir(parents=True,exist_ok=True)
for p in sorted((S/'art').glob('*.png')):
    a=np.asarray(Image.open(p).convert('RGBA')).astype(np.uint32);al=a[...,3:];c=(a[...,:3]*al+127)//255
    raw=np.dstack([al,c]).astype(np.uint8);b=raw.tobytes();p.with_suffix('.z').write_bytes(zlib.compress(b,9))
    Image.fromarray(np.dstack([c,al]).astype(np.uint8)).save(T/('%s_%dx%d.png'%(hashlib.md5(b).hexdigest()[:8],a.shape[1],a.shape[0])))
