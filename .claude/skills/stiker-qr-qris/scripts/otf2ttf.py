import sys
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
def conv(src,dst):
    f=TTFont(src); gs=f.getGlyphSet(); glyf={}
    for n in f.getGlyphOrder():
        p=TTGlyphPen(gs); gs[n].draw(Cu2QuPen(p,1.0,reverse_direction=True)); glyf[n]=p.glyph()
    f['loca']=newTable('loca'); g=f['glyf']=newTable('glyf'); g.glyphOrder=f.getGlyphOrder(); g.glyphs=glyf
    del f['CFF ']; 
    if 'VORG' in f: del f['VORG']
    f['maxp']=newTable('maxp'); m=f['maxp']; m.tableVersion=0x00010000
    for k in ('maxZones','maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements','maxSizeOfInstructions','maxComponentElements'): setattr(m,k,0)
    m.maxZones=1; f['head'].glyphDataFormat=0; f['post'].formatType=2.0; f['post'].extraNames=[]; f['post'].mapping={}
    f['post'].glyphOrder=f.getGlyphOrder()
    f.sfntVersion='\x00\x01\x00\x00'; f.save(dst)
for w in sys.argv[2:]: conv(f'/usr/share/fonts/opentype/inter/{w}.otf', f'{sys.argv[1]}/{w}.ttf')
