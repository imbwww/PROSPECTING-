"""Red/white LaundryTown theme (approved design, Dec 2026). Usage: WORK=dir OUTLET="..." python3 theme_red.py out.pdf
Logo: $WORK/logo.png (transparent PNG)."""
import os, sys
import layout as B
from layout import place, qr, qris_logo, text, tw, rrect, circle, PAY, PW, PH
from reportlab.pdfgen import canvas
from reportlab.lib.colors import CMYKColor, Color
from reportlab.lib.utils import ImageReader

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(B.WORK, "stiker_qr.pdf")

# Brand colours from the partition sticker (RGB file); CMYK approximations for print
RED   = CMYKColor(0.00, 0.95, 0.90, 0.00)   # #E01F27 (main background red)
RED2  = CMYKColor(0.05, 1.00, 0.95, 0.02)   # #D7141F (accent red, text)
DARK  = CMYKColor(0.20, 1.00, 0.95, 0.40)   # #8E0B14 (wave / shadow)
WHITE = CMYKColor(0, 0, 0, 0)
INK   = CMYKColor(0, 0, 0, 1)
CUT   = CMYKColor(0, 1, 1, 0)
PINK  = CMYKColor(0.00, 0.10, 0.06, 0.00)   # very light tint for subtle bubbles on white

LOGO = ImageReader(os.path.join(B.WORK, "logo.png"))
LW, LH = LOGO.getSize()

BLEED, R_CUT = 0, 9
SHOW_CUT = True
WW, WH = 258.0, 286.0
DW, DH = 343.0, 250.0
PL_W, PL_H = 130.8, 54.6
PD_W, PD_H = 124.1, 52.0

def logo(c, x, y, h):
    w = h * LW / LH
    c.drawImage(LOGO, x, y, w, h, mask="auto")
    return w

def frame(c, w, h):
    p = c.beginPath(); p.roundRect(-BLEED, -BLEED, w + 2*BLEED, h + 2*BLEED, R_CUT + BLEED)
    c.clipPath(p, stroke=0, fill=0)

def cut_line(c, w, h, r=R_CUT):
    if not SHOW_CUT: return
    c.saveState(); c.setStrokeColor(CUT); c.setLineWidth(0.75)
    c.roundRect(0, 0, w, h, r, stroke=1, fill=0); c.restoreState()

def wave_header(c, x0, x1, ybase, amp=7):
    """White header above, red below; dark-red wave band in between (like the partition)."""
    w = x1 - x0
    def wave(dy):
        p = c.beginPath(); p.moveTo(x0 - BLEED, ybase + dy)
        p.curveTo(x0 + w*0.30, ybase + dy + amp*1.6, x0 + w*0.55, ybase + dy - amp*1.2, x1 + BLEED, ybase + dy + amp*0.6)
        return p
    # dark band
    p = wave(0); p.lineTo(x1 + BLEED, -BLEED - 400); p.lineTo(x0 - BLEED, -BLEED - 400); p.close()
    c.setFillColor(DARK); c.drawPath(p, stroke=0, fill=1)
    p = wave(-4.5); p.lineTo(x1 + BLEED, -BLEED - 400); p.lineTo(x0 - BLEED, -BLEED - 400); p.close()
    c.setFillColor(RED); c.drawPath(p, stroke=0, fill=1)

def bottom_wave(c, x0, x1, h=22):
    w = x1 - x0
    p = c.beginPath(); p.moveTo(x0 - BLEED, h*0.55)
    p.curveTo(x0 + w*0.3, h*1.05, x0 + w*0.6, h*0.05, x1 + BLEED, h*0.7)
    p.lineTo(x1 + BLEED, -BLEED); p.lineTo(x0 - BLEED, -BLEED); p.close()
    c.saveState(); c.setFillColor(DARK); c.setFillAlpha(0.55); c.drawPath(p, stroke=0, fill=1); c.restoreState()

def glossy_bubble(c, x, y, r):
    c.saveState(); c.setStrokeColor(WHITE); c.setStrokeAlpha(0.55); c.setLineWidth(0.7)
    c.setFillColor(WHITE); c.setFillAlpha(0.12); c.circle(x, y, r, stroke=1, fill=1)
    c.setFillAlpha(0.6); c.circle(x - r*0.35, y + r*0.35, r*0.22, stroke=0, fill=1); c.restoreState()

def machine_tag(c, xr, yc, kind, num, h=24):
    """Red pill with dark-red drop shadow: KIND in white + white disc with red number."""
    fs = h * 0.50
    kw = tw(kind, "BlackItalic", fs, 0.3)
    w = h*0.48 + kw + h*0.30 + h*0.86 + h*0.10
    x = xr - w; y = yc - h/2
    rrect(c, x + 1.3, y - 1.8, w, h, h/2, fill=DARK)
    rrect(c, x, y, w, h, h/2, fill=RED)
    text(c, kind, x + h*0.48, yc - fs*0.36, "BlackItalic", fs, WHITE, cs=0.3)
    dcx = xr - h*0.53
    circle(c, dcx, yc, h*0.38, WHITE)
    ns = str(num); nfs = h*0.50 if len(ns) == 1 else h*0.42
    text(c, ns, dcx, yc - nfs*0.36, "Black", nfs, RED2, anchor="c")

def scan_row(c, x, y, w, color=WHITE):
    qris_logo(c, x, y - 4.5, 15, color=color)
    text(c, "Scan  •  Bayar  •  Mesin Jalan", x + w, y + 1, "Bold", 7.4, color, anchor="r")

def price_slot(c, x, y, w, h):
    rrect(c, x + 1.2, y - 1.6, w, h, 7, fill=DARK)
    rrect(c, x, y, w, h, 7, fill=WHITE)
    rrect(c, x + 2.2, y + 2.2, w - 4.4, h - 4.4, 5.5, stroke=CMYKColor(0, 0.35, 0.25, 0), lw=0.8)
    c.saveState()
    c.setStrokeColor(CMYKColor(0, 0.35, 0.25, 0)); c.setLineWidth(0.8); c.setDash(3, 2)
    c.roundRect(x + 2.2, y + 2.2, w - 4.4, h - 4.4, 5.5, stroke=1, fill=0); c.restoreState()

def qr_card(c, x, y, size, payload, pad):
    rrect(c, x + 1.5, y - 2.2, size, size, 12, fill=DARK)
    rrect(c, x, y, size, size, 12, fill=WHITE)
    qr(c, payload, x + pad, y + pad, size - 2*pad)

# ---------------- stickers ----------------
def wash_sticker(c, num, payload=None):
    w, h = WW, WH
    c.saveState(); frame(c, w, h)
    c.setFillColor(WHITE); c.rect(-BLEED, -BLEED, w + 2*BLEED, h + 2*BLEED, stroke=0, fill=1)
    hh = 50
    wave_header(c, 0, w, h - hh, amp=4)
    bottom_wave(c, 0, w, 26)
    glossy_bubble(c, 22, 30, 7); glossy_bubble(c, 34, 46, 3.5)
    glossy_bubble(c, w - 22, 34, 6); glossy_bubble(c, w - 34, 20, 3)
    logo(c, 11, h - hh + 6, 39)
    machine_tag(c, w - 11, h - hh/2 + 2, "WASH", num)
    scan_row(c, 16, h - hh - 16, w - 32)
    card = 128; cx0 = (w - card)/2; cy0 = h - hh - 34 - card
    qr_card(c, cx0, cy0, card, payload or PAY[f"WASH-{num}"], 7.5)
    sw, sh = 136, 56
    price_slot(c, (w - sw)/2, 9, sw, sh)
    c.restoreState()
    cut_line(c, w, h)

def dry_sticker(c, num, payload=None, w=DW, h=DH):
    """Landscape dryer sticker. Default 343x250 pt; also scales to other sizes (e.g. 414x292)."""
    k = h / DH
    colx = w - (DW - 198)
    c.saveState(); frame(c, w, h)
    c.setFillColor(WHITE); c.rect(-BLEED, -BLEED, w + 2*BLEED, h + 2*BLEED, stroke=0, fill=1)
    hh = 48 * k
    wave_header(c, 0, colx, h - hh, amp=4)
    bottom_wave(c, 0, colx, 22 * k)
    # right column: solid red with dark divider
    c.setFillColor(RED); c.rect(colx, -BLEED, w - colx + BLEED, h + 2*BLEED, stroke=0, fill=1)
    c.setFillColor(DARK); c.rect(colx - 2.5, -BLEED, 2.5, h + 2*BLEED, stroke=0, fill=1)
    sw, sh, gap = 130, min(58.0, (h - 19 - 9) / 4), 3.0 + (h - DH) / 8
    top = h - (h - 4*sh - 3*gap)/2
    for i in range(4):
        price_slot(c, colx + (w - colx - sw)/2, top - (i+1)*sh - i*gap, sw, sh)
    logo(c, 9 * k, h - hh + 6 * k, 36 * k)
    machine_tag(c, colx - 9, h - hh/2 + 2, "DRY", num, h=21 * k)
    scan_row(c, 14, h - hh - 17, colx - 28)
    card = min(154 * k, h - hh - 34 - 15); cx0 = (colx - card)/2; cy0 = 15
    qr_card(c, cx0, cy0, card, payload or PAY[f"DRY-{num}"], 9 * k)
    c.restoreState()
    cut_line(c, w, h)

def clock(c, cx, cy, r, color, bg):
    circle(c, cx, cy, r, color); circle(c, cx, cy, r*0.72, bg)
    c.saveState(); c.setStrokeColor(color); c.setLineWidth(r*0.22); c.setLineCap(1)
    c.line(cx, cy, cx, cy + r*0.5); c.line(cx, cy, cx + r*0.38, cy - r*0.1); c.restoreState()

_DEF = object()
def price_label(c, kind, w, h, price=None, mins=_DEF):
    """WASH: red band / DRY: dark-red band / EXTRA DRY: white band with red text.
    price/mins default to the Dasana values; pass what the source label says (mins=None for none)."""
    band = {"WASH": RED, "DRY": DARK, "EXTRA DRY": WHITE}[kind]
    tcol = RED2 if kind == "EXTRA DRY" else WHITE
    price = price or ("Rp 5.000" if kind == "EXTRA DRY" else "Rp 10.000")
    if mins is _DEF: mins = {"WASH": None, "DRY": "45 Min", "EXTRA DRY": "15 Min"}[kind]
    c.saveState()
    p = c.beginPath(); p.roundRect(0, 0, w, h, 7); c.clipPath(p, stroke=0, fill=0)
    c.setFillColor(RED); c.rect(-3, -3, w + 6, h + 6, stroke=0, fill=1)
    bh = h * 0.40
    c.setFillColor(band); c.rect(-3, h - bh, w + 6, bh + 3, stroke=0, fill=1)
    if kind == "EXTRA DRY":
        c.setFillColor(RED); c.rect(-3, h - bh - 0.1, w + 6, 1.2, stroke=0, fill=1)
    rrect(c, 3.2, 3.2, w - 6.4, h - bh - 4.4, 4.5, fill=WHITE)
    if mins:
        mw = tw(mins, "ExtraBold", bh*0.42); pw = mw + bh*0.95 + 6
        px = w - 6 - pw; py = h - bh + bh*0.16
        pill = RED if kind == "EXTRA DRY" else WHITE
        ink = WHITE if kind == "EXTRA DRY" else (DARK if kind == "DRY" else RED)
        rrect(c, px, py, pw, bh*0.68, bh*0.34, fill=pill)
        clock(c, px + bh*0.42, py + bh*0.34, bh*0.21, ink, pill)
        text(c, mins, px + bh*0.78, py + bh*0.19, "ExtraBold", bh*0.42, ink)
    else:
        px = w - 12 - bh*0.30
        circle(c, w - 12, h - bh/2, bh*0.30, WHITE); circle(c, w - 12, h - bh/2, bh*0.18, RED)
    kfs = bh*0.50
    while 8 + tw(kind, "BlackItalic", kfs, 0.3) > px - 4: kfs -= 0.1
    text(c, kind, 8, h - bh + (bh - kfs*0.72)/2, "BlackItalic", kfs, tcol, cs=0.3)
    bodyh = h - bh - 4.4
    text(c, price, w/2, 3.2 + bodyh*0.25, "Black", bodyh*0.62, RED2, anchor="c", cs=0.2)
    c.restoreState()
    cut_line(c, w, h, 7)

# inject into B so the A3 imposition in build.build() uses the new designs
B.wash_sticker, B.dry_sticker, B.price_label = wash_sticker, dry_sticker, price_label
B.OUT = OUT
B.JOB = Color(0.70, 0.08, 0.10); B.NOTE = Color(0.45, 0.45, 0.45)

if __name__ == "__main__":
    os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
    B.build()
    print("wrote", OUT)
