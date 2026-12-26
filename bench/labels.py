"""Bench only: the game reads frame labels without regard to case, the test player does not. labels.py in out"""
import sys;sys.path[:0]=['/work/bench','/work/core','/work/core/hl']
from rack import Mov,tag
def go(a,b):
    M=Mov(a)
    if 'ResearchMenu' in M.cls:M.sprite(M.cls['LandingEntry'],lambda fr,lab,t,v,full,o:tag(43,b'SelectedClose\0') if t==43 and lab=='selectedClose' else None);open(b,'wb').write(M.out());return
    for k,x in M.db.items():
        if x[0]==39:M.sprite(k,lambda fr,lab,t,v,full,o:tag(43,(lab[0].upper()+lab[1:]).encode()+b'\0') if t==43 and lab in('selected','unselected') and k==M.cls.get('TabTextButton') else None)
    open(b,'wb').write(M.out())
if __name__=='__main__':go(*sys.argv[1:3])
