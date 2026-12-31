"""The marks of afflictions, treatments and hazards in the menus, as the cut stones the HUD has (hl/icons3.py): python3 conditions.py DIR|FILE...     (in place)
The inventory, the item card (which containers, trade and StarUI Inventory's Treat column take them from), the data menu, the status page, the pharmaceutical
lab and the notices. A file without such marks, or one that has them already, stays as it is."""
import sys,os,glob
sys.path[:0]=['/work/core/hl','/work/core/s1','/work/core']
import icons3 as K
ROOTS=K.PRE+('BioCondition','envAlertIcon','TreatmentIcon')
NAMES=('inventorymenu','invitemcard','datamenu','statusmenu','drugscraftingmenu','fanfaremenu')
def shapes(p):
    """how many of a file's marks are there, and how many are pictures already"""
    M=K.Movie(p);W=[k for k in K.targets(M,ROOTS) if not K.blank(M,k)];return len(W),sum('b' in {f[0] for f in M.shape(k)[0]} for k in W)
def todo(a):
    for p in a:
        if os.path.isdir(p):yield from(f for n in NAMES for x in('','_lrg') for e in('swf','gfx') for f in glob.glob(f'{p}/{n}{x}.{e}'))
        else:yield p
if __name__=='__main__':
    for p in todo(sys.argv[1:]):
        n,d=shapes(p)
        if d==n:print(os.path.basename(p),'none left');continue
        r,m=K.run(open(p,'rb').read(),'',ROOTS,.5);assert m==n and not d,(p,m,n,d);open(p,'wb').write(r);print(os.path.basename(p),m,'marks')
