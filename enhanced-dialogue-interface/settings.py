"""Hearthlight's settings for Enhanced Dialogue Interface: python3 settings.py OUTDIR
The mod reads "Enhanced Dialogue Interface - Preset.ini" after its own settings and before the player's "My Edits" file, and doesn't bring one itself.
So this file changes the look without replacing anything, and the player's own edits still win. It works with the mod's own menu too, as plain colours."""
import sys,os
CREAM,INK='#FFEFD2','#33261A';LINE,REFUSED='#D9A55C','#6E3A2C'          # the last two are also in as3/HearthlightDialogue.as, where each one stands for a plate
GOLD='#E3B068'
def shadow(k):return [('fShadowStrength',2.0),('fShadowDistance',2.0),('sShadowColor','#140C06'),('fShadowOpacity',k)]
def ground(c,o):return [('sBackgroundColor',c),('fBackgroundOpacity',o),('fBorderRadius',10.0)]
def text(c,o=100.0,i=0):return [('sTextColor',c),('fTextOpacity',o),('bTextItalic',i)]
S=[('Scroller',[('sColor',GOLD),('fOpacity',90.0)]),
 ('DialogueEntryBase',[('fHorizontalPadding',24.0)]),
 ('DialogueEntry',text(CREAM)+shadow(85.0)+ground('#1C130D',0.0)),
 ('DialogueEntryHover',text(INK)+shadow(0.0)+ground(LINE,100.0)),
 ('DialogueEntryInvalid',text('#D9A48C')+shadow(70.0)+ground(REFUSED,55.0)),
 ('DialogueEntryInvalidHover',text('#F2C9B4')+shadow(70.0)+ground(REFUSED,100.0)),
 ('DialogueEntryAlreadySaid',text('#C9B594',90.0,0)+shadow(75.0)+ground('#1C130D',0.0)),
 ('DialogueEntryAlreadySaidHover',text('#5A442E')+shadow(0.0)+ground(LINE,90.0))]
def ini():
    o=['# Hearthlight\'s colors for Enhanced Dialogue Interface by Seb263 (nexusmods.com/starfield/mods/871)','# The mod reads this file by itself. To change something, use "Enhanced Dialogue Interface - My Edits.ini", which wins over it.',
       '# With Hearthlight\'s patch for the mod, the background colors %s and %s stand for painted plates. Any other color is drawn by the mod as a plain box.'%(LINE,REFUSED)]
    for n,L in S:o+=['','[%s]'%n]+['%s = %s'%q for q in L]
    return '\r\n'.join(o)+'\r\n'
if __name__=='__main__':
    os.makedirs(sys.argv[1],exist_ok=True);open(os.path.join(sys.argv[1],'Enhanced Dialogue Interface - Preset.ini'),'w',encoding='utf-8',newline='').write(ini())
