import pygame as p
from pathlib import Path
import struct
from io import BytesIO

def icon():
    s=p.Surface((128,128),p.SRCALPHA)
    p.draw.rect(s,'#302055',s.get_rect(),border_radius=32)
    for r,c in [(55,'#fcaf52'),(49,'#7543c6'),(42,'#271a43')]:
        p.draw.circle(s,c,(64,64),r)
    p.draw.polygon(s,'#e6ffff',[(29,86),(46,47),(101,21),(76,78),(42,99)])
    p.draw.polygon(s,'#50ceff',[(101,21),(76,78),(42,99)])
    p.draw.line(s,'#ffb142',(20,108),(51,77),15)
    p.draw.line(s,'#ffdc83',(22,58),(70,106),10)
    p.draw.circle(s,'#ea4884',(46,82),10)
    return s

if __name__=='__main__':
    buf=BytesIO()
    p.image.save(icon(),buf,'icon.png')
    raw=buf.getvalue()
    Path('knife.ico').write_bytes(struct.pack('<HHHBBBBHHII',0,1,1,128,128,0,0,1,32,len(raw),22)+raw)
