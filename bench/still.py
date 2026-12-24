"""picture runs only: hold the header at its last step and let plain rows be told to stop"""
import sys;sys.path[:0]=['/work/core','/work/core/hl','/work/core/s1']
import rack as RK
from rack import *
def still(src,dst):
    M=RK.Mov(src);k=M.cls['HUDRolloverHeader'];lb=[]
    def f(fr,lab,a,v,full,o):
        if o and (o[1]=='BGAnim1_mc' or o[2]==1):return put(o[0],o[2],(.981,1,0,15.2),SAFE,bool(v[0]&1),o[1] or '')
        if o and o[1] in('ResourceIcon_mc','RarityIcon_mc','Contraband_mc','Stealing_mc','Tagged_mc','DoorIcon_mc'):return cx_of(full,a,v,lambda c:NONE)
        if o and (o[1]=='BGAnim2_mc' or o[2]==4 or o[2] in(24,26)):return cx_of(full,a,v,lambda c:NONE)
    M.sprite(k,f)
    open(dst,'wb').write(M.out())
if __name__=='__main__':still(sys.argv[1],sys.argv[2])
