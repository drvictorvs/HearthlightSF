"""A subtitle in the HUD messages file: subs.py out.png file.gfx. The movie of Enhanced Subtitles is in the mod's archive; see README.md for what Ruffle needs."""
import sys;sys.path[:0]=['/work/bench']
from try_ import go
import data as D
E='/work/input/mods/Enhanced Subtitles/Interface/enhanced_subtitles.swf';MY='/work/core/pkg/Interface/Enhanced Subtitles - My Edits.ini'
sub=dict(bShouldDisplay=True,sSpeakerName='Sarah Morgan',sSubtitleText="We should keep an eye on that ridge. I'd rather not be surprised twice in one day.")
go('core','hudmessagesmenu.gfx',dict(CurrentSubtitleData=sub),sys.argv[1],over={'hudmessagesmenu.gfx':sys.argv[2],'enhanced_subtitles.swf':E,'enhanced_subtitles.gfx':E,'enhanced subtitles - my edits.ini':MY},wait=7000)
