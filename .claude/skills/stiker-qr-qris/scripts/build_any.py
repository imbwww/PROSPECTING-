"""Rebuild ANY LaundryTown QRIS sticker file in the red/white theme, keeping the source's own imposition.

Usage: WORK=dir python3 build_any.py SOURCE.pdf OUT.pdf "OUTLET TITLE" [PREVIEW.pdf]

How it reads the source:
- Cut boxes = red outlines (raster detection). Their size gives the type:
  WASH 258x286, DRY 343x250, DRY-L 414x292, price label L 130.8x54.6, S 124.1x52.
  Portrait/landscape vs. the design's own orientation gives the rotation (-90).
- QR codes are decoded; each sticker box gets the QR that sits inside it.
- Machine numbers: within each kind (WASH/DRY), order of the QRIS merchant-name suffix
  (no suffix = first). If the source has machine text such as "WASH-2" in a box, it must agree.
- Price labels: kind / price / minutes read from the text inside each label box.
- Title + notes are placed where the source had "Note:", else in free space.
"""
import os, re, sys, json
import numpy as np, pymupdf
from scipy import ndimage

SRC, OUT, TITLE = sys.argv[1], sys.argv[2], sys.argv[3]
PREVIEW = sys.argv[4] if len(sys.argv) > 4 else None
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from decode_qr import decode, tlv
import theme_red as T
from layout import text
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color

TYPES = {  # name: (w, h) of the design in its own orientation
    "WASH": (258.0, 286.0), "DRY": (343.0, 250.0), "DRYL": (414.0, 292.0),
    "LBL_L": (130.8, 54.6), "LBL_S": (124.1, 52.0),
}

def boxes(page, z=4):
    pix = page.get_pixmap(matrix=pymupdf.Matrix(z, z))
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[:, :, :3].astype(int)
    m = (a[:, :, 0] > 200) & (a[:, :, 1] < 90) & (a[:, :, 2] < 90)
    lab, _ = ndimage.label(m)
    out = []
    for s in ndimage.find_objects(lab):
        x, y = s[1].start / z, s[0].start / z
        w, h = (s[1].stop - s[1].start) / z, (s[0].stop - s[0].start) / z
        if w > 30 and h > 30:
            out.append((x, y, w, h))
    return out

def classify(w, h):
    for name, (tw_, th_) in TYPES.items():
        if abs(w - tw_) < 6 and abs(h - th_) < 6: return name, 0
        if abs(w - th_) < 6 and abs(h - tw_) < 6: return name, -90
    return None, None

def words_in(page, x, y, w, h):
    return [wd[4] for wd in page.get_text("words")
            if x <= (wd[0] + wd[2]) / 2 <= x + w and y <= (wd[1] + wd[3]) / 2 <= y + h]

def suffix(t):
    name = tlv(t).get("59", "")
    m = re.search(r"(\d+)\s*$", name)
    return int(m.group(1)) if m else -1, name

src = pymupdf.open(SRC)
qrs = decode(SRC)
pages = []
for pi, page in enumerate(src):
    items = []
    for (x, y, w, h) in boxes(page):
        kind, rot = classify(w, h)
        if kind is None:
            print(f"! unknown box p{pi+1} at {x:.0f},{y:.0f} {w:.0f}x{h:.0f} - skipped"); continue
        it = dict(kind=kind, rot=rot, x=x, y=y, w=w, h=h, page=pi)
        if kind in ("WASH", "DRY", "DRYL"):
            inside = [q for q in qrs if q["page"] == pi + 1 and x <= q["x"] + q["w"]/2 <= x + w and y <= q["y"] + q["h"]/2 <= y + h]
            assert len(inside) == 1, f"box p{pi+1} {x:.0f},{y:.0f} holds {len(inside)} QR"
            it["payload"] = inside[0]["text"]; it["suffix"], it["merchant"] = suffix(it["payload"])
            it["words"] = words_in(page, x, y, w, h)
        else:
            ws = words_in(page, x, y, w, h); j = " ".join(ws).upper()
            it["lkind"] = "EXTRA DRY" if "EXTRA" in j else ("DRY" if "DRY" in j else "WASH")
            pm = re.search(r"RP\.?\s*([\d.]+)", j); it["price"] = f"Rp {pm.group(1)}" if pm else None
            mm = re.search(r"(\d+)\s*MIN", j); it["mins"] = f"{mm.group(1)} Min" if mm else None
        items.append(it)
    note = page.search_for("Note:")
    pages.append(dict(w=page.rect.width, h=page.rect.height, items=items, note=note[0] if note else None))

# machine numbering
for fam, kinds in (("WASH", ("WASH",)), ("DRY", ("DRY", "DRYL"))):
    ms = sorted([it for p in pages for it in p["items"] if it["kind"] in kinds], key=lambda i: i["suffix"])
    for n, it in enumerate(ms, 1):
        it["num"], it["fam"] = n, fam
        named = [w for w in it["words"] if re.fullmatch(rf"{fam}-\d+", w, re.I)]
        if named and f"{fam}-{n}" not in [w.upper() for w in named]:
            sys.exit(f"MISMATCH: QR '{it['merchant']}' is numbered {fam}-{n} but its box says {named}")
        print(f"{fam}-{n:<2} <- {it['merchant']!r}  ({it['kind']}, p{it['page']+1} {it['x']:.0f},{it['y']:.0f}, rot {it['rot']})")
labels = [it for p in pages for it in p["items"] if it["kind"].startswith("LBL")]
from collections import Counter
print("labels:", dict(Counter((l["lkind"], l["price"], l["mins"]) for l in labels)))

def draw_item(c, it, PH, show_cut=True):
    T.SHOW_CUT = show_cut
    dw, dh = TYPES[it["kind"]]
    vw, vh = (dw, dh) if it["rot"] == 0 else (dh, dw)
    x = it["x"] + (it["w"] - vw) / 2; ytop = it["y"] + (it["h"] - vh) / 2
    c.saveState()
    if it["rot"] == 0: c.translate(x, PH - ytop - dh)
    else: c.translate(x, PH - ytop); c.rotate(-90)
    k = it["kind"]
    if k == "WASH": T.wash_sticker(c, it["num"], it["payload"])
    elif k in ("DRY", "DRYL"): T.dry_sticker(c, it["num"], it["payload"], dw, dh)
    else: T.price_label(c, it["lkind"], dw, dh, price=it["price"], mins=it["mins"])
    c.restoreState()

def notes(c, p):
    PH = p["h"]
    if p["note"] is not None:
        x, y = p["note"].x0, p["note"].y0 - 52
    else:
        bottom = max(it["y"] + it["h"] for it in p["items"]); x, y = 16, bottom + 30
    L = TITLE.split(" "); half = (len(L) + 1) // 2
    c.setFillColor(Color(0.70, 0.08, 0.10)); c.setFont("Black", 27)
    c.drawString(x, PH - y - 22, " ".join(L[:half])); c.drawString(x, PH - y - 54, " ".join(L[half:]))
    c.setFillColor(Color(0.45, 0.45, 0.45)); c.setFont("Bold", 13)
    for i, s in enumerate(["Note:", "- bahan : stiker vinyl glossy", "- finishing cutting sesuai line merah di file",
                           "- qty : 1 lembar A3", "- kisscut"]):
        c.drawString(x, PH - y - 77 - i * 17.5, s)

c = canvas.Canvas(OUT, pagesize=(pages[0]["w"], pages[0]["h"]))
c.setTitle("Stiker QR " + TITLE.title())
note_done = False
for p in pages:
    c.setPageSize((p["w"], p["h"]))
    for it in p["items"]: draw_item(c, it, p["h"])
    if p["note"] is not None or (p is pages[-1] and not note_done):
        notes(c, p); note_done = True
    c.showPage()
c.save()
print("wrote", OUT)

if PREVIEW:
    machines = [it for p in pages for it in p["items"] if it.get("num") == 1]
    kinds = []
    for l in labels:
        key = (l["lkind"], l["price"], l["mins"])
        if key not in [(k["lkind"], k["price"], k["mins"]) for k in kinds]: kinds.append(l)
    wash = next(m for m in machines if m["fam"] == "WASH"); dry = next(m for m in machines if m["fam"] == "DRY")
    dw, dh = TYPES[dry["kind"]]
    W = 28 + 258 + 28 + dw + 28; H = 60 + max(286, dh) + 40 + 70 + 50
    pc = canvas.Canvas(PREVIEW, pagesize=(W, H))
    pc.setFillColor(Color(0.93, 0.93, 0.94)); pc.rect(0, 0, W, H, stroke=0, fill=1)
    g = Color(0.30, 0.30, 0.32)
    def shadow(x, y, w, h, r):
        pc.saveState(); pc.setFillColor(Color(0, 0, 0))
        for i, a in enumerate((0.05, 0.05, 0.06)):
            pc.setFillAlpha(a); e = 3 - i; pc.roundRect(x - e + 1.5, y - e - 2.5, w + 2*e, h + 2*e, r + e, stroke=0, fill=1)
        pc.restoreState()
    def at(x, y, w, h, r, fn):
        shadow(x, y, w, h, r); pc.saveState(); pc.translate(x, y); fn(pc); pc.restoreState()
    T.SHOW_CUT = False
    text(pc, "Desain Stiker QRIS Mesin \u2014 " + os.environ.get("OUTLET_DISPLAY", TITLE.title()), 28, H - 34, "Black", 15, Color(0.70, 0.08, 0.10))
    top = H - 58
    at(28, top - 286, 258, 286, 9, lambda cc: T.wash_sticker(cc, 1, wash["payload"]))
    text(pc, "Stiker mesin cuci (WASH-1)  \u2022  9,1 x 10,1 cm", 28, top - 286 - 16, "SemiBold", 9, g)
    dx = 28 + 258 + 28
    at(dx, top - dh, dw, dh, 9, lambda cc: T.dry_sticker(cc, 1, dry["payload"], dw, dh))
    text(pc, f"Stiker mesin pengering (DRY-1)  \u2022  {dw/72*2.54:.1f} x {dh/72*2.54:.1f} cm".replace(".", ","), dx, top - dh - 16, "SemiBold", 9, g)
    ly = 48; lx = 28
    for l in kinds:
        lw, lh = TYPES[l["kind"]]
        at(lx, ly, lw, lh, 7, lambda cc, l=l, lw=lw, lh=lh: T.price_label(cc, l["lkind"], lw, lh, price=l["price"], mins=l["mins"]))
        lx += lw + 18
    text(pc, "Stiker harga (ditempel di kotak putih)", 28, 28, "SemiBold", 9, g)
    nw = max(m["num"] for p in pages for m in p["items"] if m.get("fam") == "WASH")
    nd = max(m["num"] for p in pages for m in p["items"] if m.get("fam") == "DRY")
    text(pc, f"Tiap mesin punya QR sendiri (WASH 1\u2013{nw}, DRY 1\u2013{nd})", W - 28, 28, "SemiBold", 9, g, anchor="r")
    pc.save()
    print("wrote", PREVIEW)
