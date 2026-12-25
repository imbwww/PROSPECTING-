"""A3 imposition + shared helpers for QRIS machine stickers (10 WASH + 10 DRY + price labels).

Reads from $WORK: qrs.json (decode_qr.py), fonts/Inter-*.ttf (otf2ttf.py).
Reads from ../assets: qris.json (vector QRIS mark).
Env: OUTLET = outlet label for printer job text, e.g. "LAUNDRYTOWN COIN DASANA 1".
Normally driven by theme_red.py, which swaps in the sticker designs."""
import json, sys, math, os, re
import segno
from reportlab.pdfgen import canvas
from reportlab.lib.colors import CMYKColor, Color
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
WORK = os.environ.get("WORK", os.getcwd())
OUTLET = os.environ.get("OUTLET", "LAUNDRYTOWN COIN")
OUT = os.path.join(WORK, "stiker_qr.pdf")

for n in ["Black", "BlackItalic", "ExtraBold", "ExtraBoldItalic", "Bold", "SemiBold", "Medium"]:
    pdfmetrics.registerFont(TTFont(n, os.path.join(WORK, "fonts", f"Inter-{n}.ttf")))

PW, PH = 841.89, 1190.55

# ---------- brand palette (CMYK for print) ----------
NAVY   = CMYKColor(1.00, 0.85, 0.20, 0.35)   # ~ #0F2257
BLUE   = CMYKColor(0.85, 0.55, 0.00, 0.00)   # ~ #1F6FE0
AQUA   = CMYKColor(0.70, 0.00, 0.15, 0.00)   # ~ #1EC3DA
AQUA_L = CMYKColor(0.10, 0.00, 0.02, 0.00)   # very light aqua bg
AQUA_M = CMYKColor(0.28, 0.00, 0.06, 0.00)
SUN    = CMYKColor(0.00, 0.22, 0.90, 0.00)   # ~ #FFC52A
WHITE  = CMYKColor(0, 0, 0, 0)
INK    = CMYKColor(0, 0, 0, 1)
CUT    = CMYKColor(0, 1, 1, 0)               # red cut line (same as original)
QRISBLUE = CMYKColor(0.90, 0.65, 0.00, 0.10)
JOB    = Color(0.24, 0.25, 0.58)             # job label colour from original
NOTE   = Color(0.60, 0.50, 0.25)

QRIS = json.load(open(os.path.join(ASSETS, "qris.json")))
_QF = os.path.join(WORK, "qrs.json")
QRS = json.load(open(_QF)) if os.path.exists(_QF) else []

# map QR payloads to machine names (verified by merchant name suffix in the QRIS payload)
def merchant(t):
    i = 0
    while i < len(t):
        tag, l = t[i:i+2], int(t[i+2:i+4])
        if tag == "59":
            return t[i+4:i+4+l]
        i += 4 + l
PAY = {}
for q in QRS:
    m = merchant(q["text"])
    # Machine numbering convention seen in QRIS payloads: base merchant name = machine #1,
    # suffix -01..-09 = WASH-2..10, -10..-19 = DRY-1..10. CHECK this per outlet before trusting it.
    mm = re.search(r"-(\d+)$", m)
    idx = int(mm.group(1)) if mm else 0
    name = f"WASH-{idx+1}" if idx < 10 else f"DRY-{idx-9}"
    PAY[name] = q["text"]

# ---------- primitives ----------
def rrect(c, x, y, w, h, r, fill=None, stroke=None, lw=0.75, dash=None):
    c.saveState()
    if fill is not None: c.setFillColor(fill)
    if stroke is not None:
        c.setStrokeColor(stroke); c.setLineWidth(lw)
        if dash: c.setDash(*dash)
    c.roundRect(x, y, w, h, r, stroke=1 if stroke is not None else 0, fill=1 if fill is not None else 0)
    c.restoreState()

def circle(c, x, y, r, fill, alpha=1):
    c.saveState(); c.setFillColor(fill); c.setFillAlpha(alpha); c.circle(x, y, r, stroke=0, fill=1); c.restoreState()

def text(c, s, x, y, font, size, color, anchor="l", cs=0):
    c.saveState(); c.setFillColor(color)
    t = c.beginText(); t.setFont(font, size); t.setCharSpace(cs)
    w = pdfmetrics.stringWidth(s, font, size) + cs * (len(s) - 1)
    if anchor == "c": x -= w / 2
    elif anchor == "r": x -= w
    t.setTextOrigin(x, y); t.textOut(s); c.drawText(t); c.restoreState()
    return w

def tw(s, font, size, cs=0):
    return pdfmetrics.stringWidth(s, font, size) + cs * (len(s) - 1)

def qris_logo(c, x, y, h, color=QRISBLUE):
    """Draw QRIS mark (vector, from the original file) with bottom-left at x,y and height h."""
    s = h / QRIS["h"]
    c.saveState(); c.translate(x, y + h); c.scale(s, -s); c.setFillColor(color)
    for pth in QRIS["paths"]:
        p = c.beginPath(); last = None
        for k, pts in pth["items"]:
            if k == "l":
                (a, b) = pts
                if last is None or abs(last[0]-a[0]) > 1e-3 or abs(last[1]-a[1]) > 1e-3:
                    if last is not None: p.close()
                    p.moveTo(*a)
                p.lineTo(*b); last = b
            elif k == "c":
                a, b1, b2, b = pts
                if last is None or abs(last[0]-a[0]) > 1e-3 or abs(last[1]-a[1]) > 1e-3:
                    if last is not None: p.close()
                    p.moveTo(*a)
                p.curveTo(*b1, *b2, *b); last = b
            elif k == "re":
                (a, b) = pts
                if last is not None: p.close()
                p.rect(a[0], a[1], b[0]-a[0], b[1]-a[1]); last = None
            elif k == "qu":
                if last is not None: p.close()
                p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close(); last = None
        p.close()
        c.drawPath(p, stroke=0, fill=1, fillMode=0)
    c.restoreState()
    return QRIS["w"] * s

def qr(c, payload, x, y, size):
    q = segno.make(payload, error="q", micro=False, boost_error=False)
    m = q.matrix; n = len(m); u = size / n
    c.saveState(); c.setFillColor(INK)
    for r, row in enumerate(m):
        cc = 0
        while cc < n:
            if row[cc]:
                s = cc
                while cc < n and row[cc]: cc += 1
                c.rect(x + s*u, y + size - (r+1)*u, (cc-s)*u + 0.02, u + 0.02, stroke=0, fill=1)
            else:
                cc += 1
    c.restoreState()
    return n

def clock(c, cx, cy, r, color, bg):
    circle(c, cx, cy, r, color)
    circle(c, cx, cy, r*0.72, bg)
    c.saveState(); c.setStrokeColor(color); c.setLineWidth(r*0.22); c.setLineCap(1)
    c.line(cx, cy, cx, cy + r*0.5); c.line(cx, cy, cx + r*0.38, cy - r*0.1); c.restoreState()

def drop(c, cx, cy, r, color):
    p = c.beginPath(); p.moveTo(cx, cy + r*1.6)
    p.curveTo(cx + r*0.3, cy + r*0.9, cx + r, cy + r*0.55, cx + r, cy)
    p.curveTo(cx + r, cy - r*0.6, cx + r*0.55, cy - r, cx, cy - r)
    p.curveTo(cx - r*0.55, cy - r, cx - r, cy - r*0.6, cx - r, cy)
    p.curveTo(cx - r, cy + r*0.55, cx - r*0.3, cy + r*0.9, cx, cy + r*1.6); p.close()
    c.saveState(); c.setFillColor(color); c.drawPath(p, stroke=0, fill=1); c.restoreState()

# ---------- brand mark ----------
def brand_icon(c, x, y, s):
    """Laundrytown icon: rounded tile with a 'town' roof over a washer porthole. Bottom-left x,y, size s."""
    rrect(c, x, y, s, s, s*0.26, fill=AQUA)
    cx, cy = x + s/2, y + s*0.40
    # porthole
    circle(c, cx, cy, s*0.27, WHITE)
    circle(c, cx, cy, s*0.185, NAVY)
    # water wave inside porthole
    c.saveState()
    p = c.beginPath(); p.circle(cx, cy, s*0.185); c.clipPath(p, stroke=0, fill=0)
    w = c.beginPath(); r = s*0.185
    w.moveTo(cx - r, cy - r*0.05)
    w.curveTo(cx - r*0.5, cy + r*0.35, cx - r*0.1, cy - r*0.45, cx + r*0.35, cy - r*0.05)
    w.curveTo(cx + r*0.6, cy + r*0.15, cx + r*0.85, cy + r*0.05, cx + r, cy - r*0.05)
    w.lineTo(cx + r, cy - r); w.lineTo(cx - r, cy - r); w.close()
    c.setFillColor(AQUA); c.drawPath(w, stroke=0, fill=1)
    c.restoreState()
    # roof chevron
    c.saveState(); c.setStrokeColor(SUN); c.setLineWidth(s*0.085); c.setLineCap(1); c.setLineJoin(1)
    p = c.beginPath(); p.moveTo(x + s*0.20, y + s*0.71); p.lineTo(cx, y + s*0.87); p.lineTo(x + s*0.80, y + s*0.71)
    c.drawPath(p, stroke=1, fill=0); c.restoreState()
    # bubbles
    circle(c, x + s*0.80, y + s*0.25, s*0.055, WHITE)
    circle(c, x + s*0.86, y + s*0.38, s*0.035, WHITE)

def brand(c, x, y, s, dark=True, tagline=True):
    """Icon + wordmark. y is baseline area bottom. s = icon size. Returns width."""
    brand_icon(c, x, y, s)
    fs = s * 0.60
    tx = x + s * 1.22
    ty = y + s * (0.40 if tagline else 0.30)
    w1 = text(c, "Laundry", tx, ty, "Black", fs, WHITE if dark else NAVY, cs=-0.2)
    w2 = text(c, "town", tx + w1, ty, "Black", fs, SUN if dark else BLUE, cs=-0.2)
    if tagline:
        text(c, "SELF SERVICE LAUNDRY", tx + 0.6, y + s*0.06, "Bold", s*0.205, AQUA if dark else BLUE, cs=s*0.045)
    return s*1.22 + w1 + w2

def machine_tag(c, xr, ycenter, kind, num, h=22):
    """Yellow pill: KIND + navy disc with number. Right-aligned at xr."""
    fs = h * 0.50
    kw = tw(kind, "BlackItalic", fs, 0.3)
    w = kw + h*0.55 + h*0.96 + h*0.12
    x = xr - w; y = ycenter - h/2
    rrect(c, x, y, w, h, h/2, fill=SUN)
    text(c, kind, x + h*0.45, ycenter - fs*0.36, "BlackItalic", fs, NAVY, cs=0.3)
    dcx = xr - h*0.5
    circle(c, dcx, ycenter, h*0.40, NAVY)
    ns = str(num)
    nfs = h*0.52 if len(ns) == 1 else h*0.44
    text(c, ns, dcx, ycenter - nfs*0.36, "Black", nfs, WHITE, anchor="c")
    return w

def bubbles_bg(c, w, h, seed):
    import random
    rnd = random.Random(seed)
    for _ in range(9):
        r = rnd.uniform(6, 26)
        circle(c, rnd.uniform(0, w), rnd.uniform(0, h*0.85), r, WHITE, alpha=rnd.uniform(0.35, 0.7))
    for _ in range(6):
        r = rnd.uniform(2, 5)
        circle(c, rnd.uniform(0, w), rnd.uniform(0, h*0.85), r, AQUA, alpha=0.25)

def wave_bottom(c, w, h, x0=0):
    p = c.beginPath(); p.moveTo(x0 - 4, 0 - 4); p.lineTo(x0 - 4, h*0.55)
    p.curveTo(x0 + w*0.25, h*0.95, x0 + w*0.45, h*0.15, x0 + w*0.7, h*0.5)
    p.curveTo(x0 + w*0.85, h*0.7, x0 + w*0.95, h*0.6, x0 + w + 4, h*0.45)
    p.lineTo(x0 + w + 4, -4); p.close()
    c.saveState(); c.setFillColor(AQUA_M); c.setFillAlpha(0.7); c.drawPath(p, stroke=0, fill=1); c.restoreState()

def price_slot(c, x, y, w, h):
    rrect(c, x, y, w, h, 7, fill=WHITE)
    rrect(c, x + 2.2, y + 2.2, w - 4.4, h - 4.4, 5.5, stroke=AQUA_M, lw=0.8, dash=(3, 2))

def scan_row(c, x, y, w):
    """QRIS logo + short instruction, baseline y, from x to x+w."""
    lw = qris_logo(c, x, y - 1.5, 11.5)
    s = "Scan  •  Bayar  •  Mesin Jalan"
    text(c, s, x + w, y + 1, "Bold", 7.4, NAVY, anchor="r")

BLEED = 4
R_CUT = 9

def frame(c, w, h):
    """Clip to cut shape + bleed, returns nothing. Caller restores."""
    p = c.beginPath(); p.roundRect(-BLEED, -BLEED, w + 2*BLEED, h + 2*BLEED, R_CUT + BLEED)
    c.clipPath(p, stroke=0, fill=0)

def cut_line(c, w, h):
    c.saveState(); c.setStrokeColor(CUT); c.setLineWidth(0.75)
    c.roundRect(0, 0, w, h, R_CUT, stroke=1, fill=0); c.restoreState()

# ---------- stickers (local coords: origin bottom-left of cut shape) ----------
WW, WH = 258.0, 286.0     # WASH sticker
DW, DH = 343.0, 250.0     # DRY sticker (landscape)
PL_W, PL_H = 130.8, 54.6  # WASH price label
PD_W, PD_H = 124.1, 52.0  # DRY / EXTRA DRY price label

def wash_sticker(c, num):
    w, h = WW, WH
    c.saveState(); frame(c, w, h)
    c.setFillColor(AQUA_L); c.rect(-BLEED, -BLEED, w + 2*BLEED, h + 2*BLEED, stroke=0, fill=1)
    bubbles_bg(c, w, h, num * 7)
    wave_bottom(c, w, 46)
    # header
    hh = 40
    c.setFillColor(NAVY); c.rect(-BLEED, h - hh, w + 2*BLEED, hh + BLEED, stroke=0, fill=1)
    c.setFillColor(AQUA); c.rect(-BLEED, h - hh - 2.2, w + 2*BLEED, 2.2, stroke=0, fill=1)
    brand(c, 13, h - hh + 9, 23)
    machine_tag(c, w - 12, h - hh/2, "WASH", num)
    # scan row
    scan_row(c, 15, h - 56, w - 30)
    # QR card
    card = 152; cx0 = (w - card) / 2; cy0 = h - 64 - card
    rrect(c, cx0 + 1.2, cy0 - 1.8, card, card, 12, fill=AQUA_M)
    rrect(c, cx0, cy0, card, card, 12, fill=WHITE)
    pad = 9
    qr(c, PAY[f"WASH-{num}"], cx0 + pad, cy0 + pad, card - 2*pad)
    # price slot (for the WASH price label 130.8 x 54.6)
    sw, sh = 136, 58
    price_slot(c, (w - sw)/2, 12, sw, sh)
    # side drops
    drop(c, 26, 38, 6.5, AQUA); drop(c, 38, 26, 3.6, BLUE)
    drop(c, w - 28, 40, 5, BLUE); drop(c, w - 40, 26, 3.4, AQUA)
    c.restoreState()
    cut_line(c, w, h)

def dry_sticker(c, num):
    w, h = DW, DH
    c.saveState(); frame(c, w, h)
    c.setFillColor(AQUA_L); c.rect(-BLEED, -BLEED, w + 2*BLEED, h + 2*BLEED, stroke=0, fill=1)
    bubbles_bg(c, 200, h, 100 + num * 11)
    wave_bottom(c, 200, 40)
    # right column for price labels
    colx = 198
    c.setFillColor(NAVY); c.rect(colx, -BLEED, w - colx + BLEED, h + 2*BLEED, stroke=0, fill=1)
    c.setFillColor(AQUA); c.rect(colx - 2.2, -BLEED, 2.2, h + 2*BLEED, stroke=0, fill=1)
    sw, sh, gap = 130, 55.5, 3.0
    top = h - (h - 4*sh - 3*gap)/2
    for i in range(4):
        y = top - (i + 1) * sh - i * gap
        price_slot(c, colx + (w - colx - sw)/2, y, sw, sh)
    # header over QR column
    hh = 40
    c.setFillColor(NAVY); c.rect(-BLEED, h - hh, colx + BLEED, hh + BLEED, stroke=0, fill=1)
    c.setFillColor(AQUA); c.rect(-BLEED, h - hh - 2.2, colx + BLEED - 2.2, 2.2, stroke=0, fill=1)
    brand(c, 11, h - hh + 10, 20.5)
    # machine tag sits just above the QR card, right of scan row
    machine_tag(c, colx - 9, h - hh/2, "DRY", num, h=20)
    scan_row(c, 13, h - 56, colx - 26)
    card = 176; cx0 = (colx - card)/2; cy0 = 11
    rrect(c, cx0 + 1.2, cy0 - 1.8, card, card, 13, fill=AQUA_M)
    rrect(c, cx0, cy0, card, card, 13, fill=WHITE)
    pad = 9.5
    qr(c, PAY[f"DRY-{num}"], cx0 + pad, cy0 + pad, card - 2*pad)
    c.restoreState()
    cut_line(c, w, h)

def price_label(c, kind, w, h):
    color = {"WASH": BLUE, "DRY": AQUA, "EXTRA DRY": SUN}[kind]
    tcol = NAVY if kind == "EXTRA DRY" else WHITE
    price = "Rp 5.000" if kind == "EXTRA DRY" else "Rp 10.000"
    mins = {"WASH": None, "DRY": "45 Min", "EXTRA DRY": "15 Min"}[kind]
    c.saveState()
    p = c.beginPath(); p.roundRect(-2.5, -2.5, w + 5, h + 5, 9); c.clipPath(p, stroke=0, fill=0)
    c.setFillColor(NAVY); c.rect(-3, -3, w + 6, h + 6, stroke=0, fill=1)
    bh = h * 0.40
    c.setFillColor(color); c.rect(-3, h - bh, w + 6, bh + 3, stroke=0, fill=1)
    # body
    rrect(c, 3.2, 3.2, w - 6.4, h - bh - 4.4, 4.5, fill=WHITE)
    if mins:
        mw = tw(mins, "ExtraBold", bh*0.42)
        pw = mw + bh*0.95 + 6
        px = w - 6 - pw; py = h - bh + bh*0.16
    else:
        px = w - 12 - bh*0.30
    kfs = bh*0.50
    while 8 + tw(kind, "BlackItalic", kfs, 0.3) > px - 4: kfs -= 0.1
    text(c, kind, 8, h - bh + (bh - kfs*0.72)/2, "BlackItalic", kfs, tcol, cs=0.3)
    if mins:
        rrect(c, px, py, pw, bh*0.68, bh*0.34, fill=NAVY)
        clock(c, px + bh*0.42, py + bh*0.34, bh*0.21, SUN, NAVY)
        text(c, mins, px + bh*0.78, py + bh*0.19, "ExtraBold", bh*0.42, WHITE)
    else:
        # washer icon dots
        bx = w - 12
        circle(c, bx, h - bh/2, bh*0.30, WHITE)
        circle(c, bx, h - bh/2, bh*0.18, NAVY)
    bodyh = h - bh - 4.4
    text(c, price, w/2, 3.2 + bodyh*0.25, "Black", bodyh*0.62, NAVY, anchor="c", cs=0.2)
    c.restoreState()
    c.saveState(); c.setStrokeColor(CUT); c.setLineWidth(0.75)
    c.roundRect(0, 0, w, h, 7, stroke=1, fill=0); c.restoreState()

# ---------- placement helpers (top-left page coords like Illustrator) ----------
def place(c, x, y_top, w, h, fn, rot=0):
    """Place a w x h object whose (unrotated) box sits at page top-left x,y_top. rot in {0, 90, -90}."""
    c.saveState()
    if rot == 0:
        c.translate(x, PH - y_top - h)
    elif rot == 90:   # rotate CCW: visual box becomes h wide, w tall
        c.translate(x + h, PH - y_top - w); c.rotate(90)
    elif rot == -90:  # rotate CW
        c.translate(x, PH - y_top); c.rotate(-90)
    fn(c)
    c.restoreState()

def job_text(c, s, x, y, size, rot):
    c.saveState(); c.translate(x, PH - y); c.rotate(rot)
    c.setFillColor(JOB); c.setFont("Black", size); c.drawString(0, 0, s); c.restoreState()

def build():
    assert len(PAY) == 20, f"fixed Dasana layout expects 20 machine QRs, got {sorted(PAY)}; use build_any.py"
    L1, L2 = (OUTLET.split(" ", 1) + [""])[:2]
    c = canvas.Canvas(OUT, pagesize=(PW, PH))
    c.setTitle("Stiker QR " + OUTLET.title())
    c.setAuthor("Laundrytown")
    c.setSubject("QRIS machine stickers - kiss cut, vinyl glossy, A3")

    # ---- PAGE 1: WASH-1..9 grid, WASH-10 rotated, DRY-10 ----
    xs = [22.4, 291.9, 561.4]; ys = [12.6, 314.9, 617.4]
    n = 1
    for yy in ys:
        for xx in xs:
            place(c, xx, yy, WW, WH, lambda cc, k=n: wash_sticker(cc, k)); n += 1
    place(c, 96.2, 915.6, WW, WH, lambda cc: wash_sticker(cc, 10), rot=-90)
    place(c, 396.4, 923.9, DW, DH, lambda cc: dry_sticker(cc, 10))
    L1, L2 = (OUTLET.split(" ", 1) + [""])[:2]
    job_text(c, L1, 48, 1180, 21, 90); job_text(c, L2, 72, 1180, 21, 90)
    job_text(c, L1, 812, 930, 19, -90); job_text(c, L2, 789, 930, 19, -90)
    c.showPage()

    # ---- PAGE 2: DRY-1..9 rotated (same order as original), price labels row ----
    order = [[7, 4, 1], [8, 5, 2], [9, 6, 3]]
    xs = [33.4, 296.2, 558.6]; ys = [24.9, 380.6, 736.4]
    for r, yy in enumerate(ys):
        for col, xx in enumerate(xs):
            place(c, xx, yy, DW, DH, lambda cc, k=order[r][col]: dry_sticker(cc, k), rot=-90)
    for i in range(3):
        job_text(c, OUTLET, 18, 352 + i*356, 9.5, 90)
        job_text(c, OUTLET, 823, 30 + i*356, 9.5, -90)
    row = [("WASH", PL_W, PL_H, 15.0, 1109.2), ("DRY", PD_W, PD_H, 156.2, 1110.5), ("EXTRA DRY", PD_W, PD_H, 290.0, 1110.5),
           ("WASH", PL_W, PL_H, 428.3, 1109.2), ("DRY", PD_W, PD_H, 569.4, 1110.5), ("EXTRA DRY", PD_W, PD_H, 703.3, 1110.5)]
    for k, w, h, x, y in row:
        place(c, x, y, w, h, lambda cc, k=k, w=w, h=h: price_label(cc, k, w, h))
    c.showPage()

    # ---- PAGE 3: price labels sheet + notes ----
    xsw = [16.7, 166.1, 315.6, 465.1, 614.6]; xsd = [20.0, 169.5, 319.0, 468.5, 618.0]
    for y in (10.2, 73.2):
        for x in xsw: place(c, x, y, PL_W, PL_H, lambda cc: price_label(cc, "WASH", PL_W, PL_H))
    for y in (136.2, 196.7):
        for x in xsd: place(c, x, y, PD_W, PD_H, lambda cc: price_label(cc, "DRY", PD_W, PD_H))
    for y in (257.3, 317.8):
        for x in xsd: place(c, x, y, PD_W, PD_H, lambda cc: price_label(cc, "EXTRA DRY", PD_W, PD_H))
    job_text(c, "HARGA " + L1, 783, 20, 16, -90); job_text(c, L2, 762, 20, 16, -90)
    c.setFillColor(JOB); c.setFont("Black", 27)
    c.drawString(16, PH - 450, L1); c.drawString(16, PH - 482, L2)
    c.setFillColor(NOTE); c.setFont("Bold", 13)
    for i, s in enumerate(["Note:", "- bahan : stiker vinyl glossy", "- finishing cutting sesuai line merah di file",
                           "- qty : 1 lembar A3", "- kisscut"]):
        c.drawString(16, PH - 505 - i*17.5, s)
    c.showPage()
    c.save()


