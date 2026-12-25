"""Manager preview (no cut lines): WASH-1, DRY-1, 3 price labels. Usage: python3 preview_jpg.py out.pdf"""
import sys
import theme_red as T
from layout import text, OUTLET
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color
T.SHOW_CUT = False
W,H=720,470
c=canvas.Canvas(sys.argv[1],pagesize=(W,H))
c.setFillColor(Color(0.93,0.93,0.94)); c.rect(0,0,W,H,stroke=0,fill=1)
g=Color(0.30,0.30,0.32)
def shadow(x,y,w,h,r):
    c.saveState(); c.setFillColor(Color(0,0,0))
    for i,a in enumerate((0.05,0.05,0.06)):
        c.setFillAlpha(a); e=3-i; c.roundRect(x-e+1.5,y-e-2.5,w+2*e,h+2*e,r+e,stroke=0,fill=1)
    c.restoreState()
def at(x,y,w,h,r,fn):
    shadow(x,y,w,h,r); c.saveState(); c.translate(x,y); fn(c); c.restoreState()
text(c,"Desain Stiker QRIS Mesin — " + __import__("os").environ.get("OUTLET_DISPLAY", OUTLET.title()),28,H-30,"Black",15,Color(0.70,0.08,0.10))
at(28,140,T.WW,T.WH,9,lambda cc:T.wash_sticker(cc,1)); text(c,"Stiker mesin cuci (WASH-1)  •  9,1 x 10,1 cm",28,122,"SemiBold",9,g)
at(342,176,T.DW,T.DH,9,lambda cc:T.dry_sticker(cc,1)); text(c,"Stiker mesin pengering (DRY-1)  •  12,1 x 8,8 cm",342,158,"SemiBold",9,g)
y=44
at(28,y,T.PL_W,T.PL_H,7,lambda cc:T.price_label(cc,"WASH",T.PL_W,T.PL_H))
at(178,y+1.3,T.PD_W,T.PD_H,7,lambda cc:T.price_label(cc,"DRY",T.PD_W,T.PD_H))
at(318,y+1.3,T.PD_W,T.PD_H,7,lambda cc:T.price_label(cc,"EXTRA DRY",T.PD_W,T.PD_H))
text(c,"Stiker harga (ditempel di kotak putih)",28,24,"SemiBold",9,g)
text(c,"Tiap mesin punya QR sendiri (WASH 1–10, DRY 1–10)",W-28,24,"SemiBold",9,g,anchor="r")
c.save()
