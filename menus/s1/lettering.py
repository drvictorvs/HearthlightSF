"""Transform English display values. Keys, tokens and operator logic stay intact."""
from movie import *
import re,hashlib,json
ROOT=Path(__file__).absolute().parent
KEEP=set("""AMD AP AR ACC ASC CAS CND DLC DLAA DLSS DMG DPS DR DTI ELC EM ET EULA FOV FSR FSR2 FSR3 GB GRV GST GTAO HDR HP HR HUD ID KB KG KM LY MB NASA NPC O2 CO2 OK PC POV PS5 PWR QTY RAD ROF SHD THR TV UI UC US UT VATS VRS XP RGB CPU GPU SSD FSR4 AF AA LAS MAST AEGIS MSL PAR BAL ENG SYS RCS SOS FSC OMC PIP CF PDA FPS KEYCODE PTS UTC CQC INI VRAM EBM TMD UCV FOV WASD LGBTQ FSS BGS EGS SFSE ESP TAA SSNN YMCA LOD FSR3.1""".split())
PROPER={x.upper():x for x in "Starfield Bethesda Constellation Jemison Cydonia Akila Atlantis Sol Mars Freestar Crimson Fleet Vanguard Ryujin Neon Andreja Sarah Barrett Sam Coe Walter Vasco Lodge Tracker Trackers Unity Terrormorph Chunks Starborn StarUI Earth Paradiso United Colonies Mantis Altair GalBank Reliant Medical Ecliptic Deimos Stroud Eklund Aegis DLC Creations Creation Xbox Microsoft PlayStation Steam NVIDIA Intel Radeon Windows English Shattered Space Bluetooth DualSense Bethesda.net AutoHDR NewGamePlus".split()}
PROPER.update({'STARUI':'StarUI','V-SYNC':'V-Sync','BETHESDA.NET':'Bethesda.net','FPS':'FPS','XBOX':'Xbox','HAB':'Hab','MAC':'Mac','KG':'kg','KM':'km','MODS':'Mods'})
tokens=re.compile(r'<[^>]*>|\{[^}]*\}|%[0-9]*\$?[a-zA-Z]|&[a-zA-Z]+;|\$[^\s]+|[A-Z0-9]+(?:[.\x27-][A-Z0-9]+)*')
def label(s):
    if not s.isupper() or '$' in s or '_' in s or '\\' in s or '://' in s:return s
    first=True
    def change(m):
        nonlocal first
        w=m[0]
        if not w[0].isalnum() or not w.isupper():return w
        start=first or s[:m.start()].rstrip().endswith(('?','!','.',':',' /',' -'))
        first=False
        if w=='A' and not start and m.end()<len(s) and s[m.end()]==' ':return 'a'
        if w in KEEP or len(w)==1 or any(c.isdigit() for c in w) or re.fullmatch('[A-Z](?:[.][A-Z])+',w):return w
        if w in PROPER and (start or w not in {'NEW','SPACE','FLEET','CREATION','MEDICAL','UNITED','MODS','TRACKER','TRACKERS'}):return PROPER[w]
        return w.capitalize() if start else w.lower()
    return tokens.sub(change,s)
def translations(b):
    enc='utf-16' if b[:2]==b'\xff\xfe' else 'utf-8-sig' if b.startswith(b'\xef\xbb\xbf') else 'utf-8'
    src=b.decode(enc);assert src.encode(enc)==b
    changes=[]
    def sub(m):
        v=m[2];new=label(v)
        if v!=new:changes.append((m[1],v,new))
        return m[1]+new
    dst=re.sub(r'(?m)^(\$[^\t\r\n]+\t)([^\r\n\t]+)',sub,src)
    assert re.findall(r'(?m)^\$[^\t\r\n]+\t',src)==re.findall(r'(?m)^\$[^\t\r\n]+\t',dst)
    assert re.findall(r'\{[^}]*\}|%[0-9]*\$?[a-zA-Z]|<[^>]*>',src)==re.findall(r'\{[^}]*\}|%[0-9]*\$?[a-zA-Z]|<[^>]*>',dst)
    return dst.encode(enc),changes
def markup(b):
    def change(m):
        val=m[1].decode('utf8')
        return b'>'+label(val).encode('utf8')+b'<'
    return re.sub(b'>([^<>\\x00]+)<',change,b)
def index_calls():
    from resolve import scan,fetch
    st=scan();out={}
    for line in (ROOT/'calls.tsv').read_text(encoding='latin1').splitlines():
        f,_,off,n,ctx,hexcode=line.split('\t');off=int(off);n=int(n)
        if not re.fullmatch(r'iffalse pop getlocal([12]) pushbyte callproperty.charAt pushstring.\$ equals not iffalse getlocal\1 callproperty.toUpperCase coerce_s setlocal\1 getlocal[01] ',ctx):continue
        raw=bytes.fromhex(hexcode)
        assert raw[off]==0x46 and raw[off+n-1]==0
        src=fetch(st[f][-1]);tagslist=unpack(src)[1]
        loc=[b for t,b,h in tagslist if t==82 and raw in b]
        assert len(loc)==1 and loc[0].count(raw)==1
        bb=loc[0];k=hashlib.sha256(bb).hexdigest()
        out.setdefault(k,[]).append([bb.index(raw)+off,n])
    for k in out:out[k]=sorted([list(v) for v in set(map(tuple,out[k]))])
    (ROOT/'display.json').write_text(json.dumps(out))
    print(len(out),'distinct ABCs with display conversions')
if __name__=='__main__':index_calls()
CALLS=json.loads((ROOT/'display.json').read_text()) if (ROOT/'display.json').is_file() else {}
def preserve_case(b):
    # The receiver is already a String, immediately followed by coerce_s.
    # No-op a zero-argument display conversion without shifting branches, exception
    # ranges or stack depths. Exact ABC hash + JPEXS operand and offset checks.
    spans=CALLS.get(hashlib.sha256(b).hexdigest(),[])
    for i,n in spans:
        assert b[i]==0x46 and b[i+n-1]==0 and b[i+n]==0x85
        b=b[:i]+b'\x02'*n+b[i+n:]
    return b,len(spans)


