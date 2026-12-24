"""The loading screen of the game's own menus and of the Transit Report patch, with made-up data"""
import sys;sys.path[:0]=['/work/core/hl']
import lstest as T,lscore as C
SH=open('/work/core/hl/lstest.py').read();SH=SH[SH.index('def shoot'):SH.index("if __name__")]
SH=SH.replace("background:#000","background:transparent").replace("preferredRenderer:'wgpu-webgl'","preferredRenderer:'webgl',wmode:'transparent'").replace("pg.screenshot(path=","pg.screenshot(omit_background=True,path=")
import functools,http.server,threading;exec(SH,globals())
T.S['cap']=T.st(name='Captain',xp=1840);C.fake('/work/core/pkg/Interface/loadingmenu.swf','/work/ruffle/ls/qcore.swf','cap')
T.fake('/work/pub/m/Interface/loadingmenu.swf','/work/ruffle/ls/qtr.swf',T.st(name='Captain',xp=1840,snap=dict(T.STATS,ready=True)))
C.fake('/work/core/pkg/Interface/loadingmenu.swf','/work/ruffle/ls/qonly.swf','only')
shoot(['qcore','qtr','qonly'],2560,1440,9000)
