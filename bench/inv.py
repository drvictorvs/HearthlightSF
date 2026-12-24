import sys;sys.path.insert(0,'/work/bench')
from bench import *;import data as D
X={'$ItemRarity_':'','$WeaponRarityAndType_':''}
ed=sys.argv[1] if len(sys.argv)>1 else 'core'
m=Menu(ed,'inventorymenu.swf',D.INV,'inv_'+ed,texts=X,size=(2560,1440),bg='transparent',wait=7000,extra=['/work/input/mods/StarUI Inventory/Interface'] if ed=='full' else (),first=ed=='full')
if ed=='core':S=[(250,250,'move'),.5,(250,250,'click'),1.5,(260,330,'move'),1.2]
else:S=[(250,215,'move'),.6,(250,215,'click'),2,'/work/bench/inv_full_2.png',(260,200,'move'),1.2]
m.shoot(S,'/work/bench/inv_%s_a.png'%ed);errs(m,18);print(m.asked)
import collections
print('--',len(m.logs));[print(k,re.sub(r'\s+',' ',l)[:300]) for l,k in collections.Counter(m.logs).most_common(25)]
