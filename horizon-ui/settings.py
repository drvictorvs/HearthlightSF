"""Horizon's own settings files with the game's lettering to start with, which is Hearthlight's: python3 settings.py HORIZON_FOLDER OUT
Everything else in them stays. What a player sets in F11 is in a file of its own (HorizonUI.user.ini) and wins over them."""
import sys,os
FILES={'HorizonUI.default.ini':[('FontFace=1','FontFace=0')],'HorizonShipBuilder.default.ini':[('Font=Exo2','Font=Game')]}
def main(src,out):
    done=set()
    for r,_,F in os.walk(src):
        for f in F:
            if f not in FILES or f in done:continue
            t=open(os.path.join(r,f),'rb').read();n=b'\r\n' if b'\r\n' in t else b'\n';L=t.split(n)
            for a,b in FILES[f]:
                assert L.count(a.encode())==1,(f,a);i=L.index(a.encode());L[i:i+1]=[b'; Hearthlight starts with the game\'s lettering. The mod itself has %s here.'%a.encode(),b.encode()]
            p=os.path.join(out,f);os.makedirs(out,exist_ok=True);open(p,'wb').write(n.join(L));done.add(f);print(p)
    assert done==set(FILES),done
if __name__=='__main__':main(*sys.argv[1:3])
