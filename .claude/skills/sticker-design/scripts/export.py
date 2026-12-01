"""Review sheets and print packages for stickers built by designs.py.

  python export.py contact OUTDIR                 -> OUTDIR/contact_sheet.png (all designs)
  python export.py package OUTDIR [--pick a,b,c] [--vendor brand.json] [--a4]
        -> OUTDIR/final/ + OUTDIR/final.zip with, per picked sticker:
           PNG_print/          600 dpi transparent PNG   (what most online printers want)
           SVG/                original vector artwork
           SVG_flat/           fully flattened: no text, no transforms, no strokes, no overlaps,
                               cubic-only absolute paths, gradients baked  (safe for old CorelDRAW,
                               Illustrator, Cricut/Silhouette, RIP software)
           SVG_flat_cutline/   same + magenta CutContour path
           EPS_cutline/        EPS from the flat SVG (best for CorelDRAW X7 and older)
           PDF_cutline/        PDF from the flat SVG
         plus All_Stickers.pdf (one page per sticker at true size), ORDER_SHEET.txt,
         overview.png and, with --a4, A4_sheet_vector.pdf / A4_sheet_images.pdf / A4_sheet.eps.
"""
from __future__ import annotations
import argparse, glob, io, json, os, re, shutil, subprocess, sys, zipfile
import numpy as np
import cairosvg
from PIL import Image

NUM = r'-?\d*\.?\d+(?:e-?\d+)?'

# ----------------------------------------------------------------------------- flattening
def _r3(v):
    s = f"{float(v):.3f}".rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s


def _cubic(d):
    """Absolute M/L/Q/C/Z path -> absolute M/L/C/Z with 3-dp coordinates."""
    toks = re.findall(r'[MLQCZmlqcz]|' + NUM, d); out = []; i = 0; cmd = None
    cx = cy = sx = sy = 0.0
    def take(n):
        nonlocal i; v = [float(t) for t in toks[i:i + n]]; i += n; return v
    while i < len(toks):
        if toks[i].isalpha(): cmd = toks[i]; i += 1
        if cmd in "Zz": out.append("Z"); cx, cy = sx, sy; continue
        if cmd == "M": x, y = take(2); out.append(f"M{_r3(x)} {_r3(y)}"); cx, cy = sx, sy = x, y; cmd = "L"
        elif cmd == "L": x, y = take(2); out.append(f"L{_r3(x)} {_r3(y)}"); cx, cy = x, y
        elif cmd == "C": a = take(6); out.append("C" + " ".join(map(_r3, a))); cx, cy = a[4], a[5]
        elif cmd == "Q":
            qx, qy, x, y = take(4)
            out.append("C" + " ".join(map(_r3, (cx + 2/3*(qx-cx), cy + 2/3*(qy-cy), x + 2/3*(qx-x), y + 2/3*(qy-y), x, y)))); cx, cy = x, y
        else: raise ValueError(f"unexpected path command {cmd}")
    return " ".join(out)


def _bake_gradients(svg):
    def fix(m):
        tag = m.group(0); g = re.search(r'gradientTransform="matrix\(([^)]*)\)"', tag)
        if not g: return tag
        a, b, c, d, e, f = [float(v) for v in re.split(r"[ ,]+", g.group(1).strip())]
        vals = {}
        for k in ("x1", "y1", "x2", "y2"):
            mm = re.search(rf' {k}="({NUM})"', tag); vals[k] = float(mm.group(1)) if mm else 0.0
        for px, py in (("x1", "y1"), ("x2", "y2")):
            x, y = vals[px], vals[py]; vals[px], vals[py] = a*x + c*y + e, b*x + d*y + f
        tag = re.sub(r'\s*gradientTransform="[^"]*"', "", tag)
        for k, v in vals.items():
            tag = re.sub(rf' {k}="{NUM}"', f' {k}="{_r3(v)}"', tag) if f' {k}="' in tag else tag.replace("<linearGradient", f'<linearGradient {k}="{_r3(v)}"', 1)
        return tag
    return re.sub(r"<linearGradient[^>]*>", fix, svg)


def flatten_svg(svg_text, w_mm, h_mm, cut_d=None):
    """Bake transforms, turn strokes into fills, merge overlapping contours, cubic-only paths."""
    import pathops
    from picosvg.svg import SVG
    from picosvg.svg_pathops import skia_path, svg_commands
    from picosvg.svg_types import SVGPath
    flat = SVG.fromstring(svg_text).topicosvg(allow_text=False).tostring(pretty_print=False)
    def merge(m):
        tag = m.group(0); d = re.search(r' d="([^"]*)"', tag)
        if not d: return tag
        fr = "evenodd" if 'fill-rule="evenodd"' in tag else "nonzero"
        p = pathops.simplify(skia_path(SVGPath(d=d.group(1)).as_cmd_seq(), fr), fix_winding=True, keep_starting_points=False)
        nd = _cubic(SVGPath.from_commands(svg_commands(p)).d)
        return re.sub(r' fill-rule="[^"]*"', "", tag.replace(d.group(0), f' d="{nd}"'))
    flat = re.sub(r"<path [^>]*?/>", merge, flat)
    flat = _bake_gradients(flat).replace("<defs/>", "")
    flat = re.sub(r"<svg ([^>]*?)>", lambda m: '<svg version="1.1" ' + re.sub(r'\s(width|height)="[^"]*"', "", m.group(1))
                  + f' width="{w_mm:.3f}mm" height="{h_mm:.3f}mm">', flat, count=1)
    if cut_d:
        flat = flat.replace("</svg>", f'<g id="CutContour"><path d="{_cubic(cut_d)}" fill="none" stroke="#EC008C" stroke-width="0.25"/></g></svg>')
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + flat


def render(svg_text, width_px):
    return np.asarray(Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg_text.encode(), output_width=width_px))).convert("RGBA")).astype(int)


def same_render(a_svg, b_svg, width_px=600, tol=40):
    a, b = render(a_svg, width_px), render(b_svg, width_px)
    return (np.abs(a - b).max(axis=2) > tol).mean() * 100

# ----------------------------------------------------------------------------- sheets
def grid_sheet(pngs, out, cols=4, cell=520, gap=36, bg="#C9CBD3", labels=None):
    from PIL import ImageDraw, ImageFont
    try: font = ImageFont.load_default(size=22)
    except TypeError: font = ImageFont.load_default()
    ims = []
    for p in pngs:
        im = Image.open(p).convert("RGBA"); im = im.crop(im.getbbox()); im.thumbnail((cell, cell), Image.LANCZOS); ims.append(im)
    rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
    lab = 40 if labels else 0
    H = sum(max(i.height for i in r) + gap + lab for r in rows) + gap
    sheet = Image.new("RGB", (cols * (cell + gap) + gap, H), bg); d = ImageDraw.Draw(sheet); y = gap; k = 0
    for r in rows:
        rh = max(i.height for i in r); x = gap
        for im in r:
            sheet.paste(im, (x + (cell - im.width) // 2, y + (rh - im.height) // 2), im)
            if labels: d.text((x, y + rh + 8), labels[k], fill="#1E2433", font=font)
            x += cell + gap; k += 1
        y += rh + gap + lab
    sheet.save(out); return out


def _pack(items, PW, PH, M=8, GAP=5):
    """Shelf-pack (path, w_mm, h_mm) onto a page; returns scale (<=1) and placements centred."""
    def attempt(s):
        x, y, rowh, pos, rows = M, M, 0, [], [[]]
        for it in sorted(items, key=lambda t: -t[2]):
            w, h = it[1] * s, it[2] * s
            if x + w > PW - M + 1e-6: x, y, rowh = M, y + rowh + GAP, 0; rows.append([])
            pos.append([it, x, y, w, h]); rows[-1].append(pos[-1]); x += w + GAP; rowh = max(rowh, h)
        return y + rowh <= PH - M, pos, rows, y + rowh
    lo, hi = 0.2, 1.0
    if attempt(1.0)[0]: lo = 1.0
    else:
        for _ in range(40):
            mid = (lo + hi) / 2; lo, hi = (mid, hi) if attempt(mid)[0] else (lo, mid)
    ok, pos, rows, bottom = attempt(lo); dy = (PH - M - bottom) / 2
    for r in rows:
        rw = sum(p[3] for p in r) + GAP * (len(r) - 1); dx = (PW - 2 * M - rw) / 2
        for p in r: p[1] += dx; p[2] += dy
    return lo, pos


def a4_sheets(final_dir, entries):
    """A4 page with every sticker + cut line: image-only PDF, fully vector PDF and EPS."""
    from reportlab.pdfgen import canvas
    from reportlab.lib.units import mm
    PW, PH = 210, 297
    tmp = os.path.join(final_dir, ".a4"); os.makedirs(tmp, exist_ok=True)
    items = []
    for e in entries:
        s = open(os.path.join(final_dir, "SVG_flat_cutline", e["id"] + ".svg")).read()
        im = Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode(), dpi=600))).convert("RGBA")
        bx = im.getbbox(); crop = im.crop(bx)
        flatbg = Image.new("RGB", crop.size, "white"); flatbg.paste(crop, (0, 0), crop)
        p = os.path.join(tmp, e["id"] + ".png"); flatbg.save(p)
        k = 25.4 / 600
        items.append((p, crop.width * k, crop.height * k, s, bx[0] * k, bx[1] * k))
    scale, pos = _pack(items, PW, PH)
    c = canvas.Canvas(os.path.join(final_dir, "A4_sheet_images.pdf"), pagesize=(PW * mm, PH * mm))
    for it, x, y, w, h in pos: c.drawImage(it[0], x * mm, (PH - y - h) * mm, w * mm, h * mm)
    c.save()
    groups = []
    for i, (it, x, y, w, h) in enumerate(pos):
        inner = re.search(r"<svg[^>]*>(.*)</svg>", it[3], re.S).group(1)
        inner = inner.replace('id="', f'id="a{i}_').replace("url(#", f"url(#a{i}_")
        groups.append(f'<g transform="translate({x - it[4]*scale:.4f},{y - it[5]*scale:.4f}) scale({scale:.6f})">{inner}</g>')
    doc = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW} {PH}" width="{PW}" height="{PH}"><rect width="{PW}" height="{PH}" fill="#FFFFFF"/>{"".join(groups)}</svg>'
    flat = flatten_svg(doc, PW, PH)
    open(os.path.join(final_dir, "A4_sheet_vector.svg"), "w").write(flat)
    cairosvg.svg2pdf(bytestring=flat.encode(), write_to=os.path.join(final_dir, "A4_sheet_vector.pdf"))
    cairosvg.svg2eps(bytestring=flat.encode(), write_to=os.path.join(final_dir, "A4_sheet.eps"))
    shutil.rmtree(tmp)
    return scale

# ----------------------------------------------------------------------------- package
def package(outdir, pick=None, vendor=None, a4=False):
    man = json.load(open(os.path.join(outdir, "designs.json")))
    entries = [e for e in man if not pick or e["id"] in pick or e["design"] in pick]
    if pick:
        order = {k: i for i, k in enumerate(pick)}
        entries.sort(key=lambda e: order.get(e["id"], order.get(e["design"], 999)))
    if not entries: sys.exit("nothing picked")
    fd = os.path.join(outdir, "final"); shutil.rmtree(fd, ignore_errors=True)
    for sub in ("PNG_print", "SVG", "SVG_flat", "SVG_flat_cutline", "EPS_cutline", "PDF_cutline"):
        os.makedirs(os.path.join(fd, sub))
    pages, report = [], []
    for n, e in enumerate(entries, 1):
        pre = f"{n:02d}_{e['id']}"; e["pre"] = pre
        src = open(os.path.join(outdir, e["svg"])).read()
        W, H = e["size_in"][0] * 25.4, e["size_in"][1] * 25.4
        shutil.copy(os.path.join(outdir, e["print_png"]), os.path.join(fd, "PNG_print", pre + ".png"))
        shutil.copy(os.path.join(outdir, e["svg"]), os.path.join(fd, "SVG", pre + ".svg"))
        flat = flatten_svg(src, W, H); flat_cut = flatten_svg(src, W, H, e["cut_d"])
        open(os.path.join(fd, "SVG_flat", pre + ".svg"), "w").write(flat)
        open(os.path.join(fd, "SVG_flat_cutline", pre + ".svg"), "w").write(flat_cut)
        cairosvg.svg2eps(bytestring=flat_cut.encode(), write_to=os.path.join(fd, "EPS_cutline", pre + ".eps"))
        cairosvg.svg2pdf(bytestring=flat_cut.encode(), write_to=os.path.join(fd, "PDF_cutline", pre + ".pdf"))
        page = os.path.join(fd, ".p_" + pre + ".pdf"); cairosvg.svg2pdf(bytestring=flat.encode(), write_to=page); pages.append(page)
        diff = same_render(src, flat)
        report.append((pre, diff))
        if diff > 2.5: print(f"WARNING {pre}: flattened file differs from original on {diff:.2f}% of pixels; inspect it")
    try:
        subprocess.run(["qpdf", "--empty", "--pages", *pages, "--", os.path.join(fd, "All_Stickers.pdf")], check=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        from pypdf import PdfWriter
        w = PdfWriter(); [w.append(p) for p in pages]; w.write(os.path.join(fd, "All_Stickers.pdf"))
    for p in pages: os.remove(p)
    for e in entries:
        os.rename(os.path.join(fd, "SVG_flat_cutline", e["pre"] + ".svg"), os.path.join(fd, "SVG_flat_cutline", e["id"] + ".svg"))
    if a4:
        s = a4_sheets(fd, entries); print(f"A4 sheet at {s*100:.0f}% of print size")
    for e in entries:
        os.rename(os.path.join(fd, "SVG_flat_cutline", e["id"] + ".svg"), os.path.join(fd, "SVG_flat_cutline", e["pre"] + ".svg"))
    v = json.load(open(vendor)).get("vendor", {}) if vendor else {}
    lines = [f"Order: {v.get('product', 'Die-cut stickers')} | material: {v.get('material', 'opaque white vinyl')} | min qty: {v.get('min_qty', '?')} each",
             "Upload PNG_print/<file>.png per line. Use the cut-line files only if the printer's prepress asks for a cut path.", ""]
    lines += [f"{e['pre']}  |  {e['size_in'][0]} x {e['size_in'][1]} in  |  PNG_print/{e['pre']}.png" for e in entries]
    open(os.path.join(fd, "ORDER_SHEET.txt"), "w").write("\n".join(lines) + "\n")
    open(os.path.join(fd, "README.txt"), "w").write(README_FINAL)
    grid_sheet([os.path.join(fd, "PNG_print", e["pre"] + ".png") for e in entries], os.path.join(fd, "overview.png"))
    z = os.path.join(outdir, "final.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(fd):
            for f in files: zf.write(os.path.join(root, f), os.path.relpath(os.path.join(root, f), outdir))
    for pre, d in report: print(f"{pre:45s} flatten diff {d:.3f}%")
    print("->", z); return z


README_FINAL = """How to use these files

Online printers (most):   upload PNG_print/*.png, one design per order line, at the size in ORDER_SHEET.txt.
                          Choose opaque/white vinyl. Transparent vinyl cannot print white.
Printer asks for vector:  PDF_cutline/*.pdf or EPS_cutline/*.eps (artwork + magenta CutContour line).
CorelDRAW (esp. X7/older): File > Import the .eps (or .pdf, "text as curves"). Avoid raw SVG in old Corel.
Cricut / Silhouette:      SVG_flat/*.svg (no overlaps, so nothing gets punched out).
Make the cut a spot colour: select the magenta line, set its outline to a spot colour named "CutContour".
All_Stickers.pdf: every sticker on its own page at true size. A4_sheet_*: proof sheet, not for ordering.
"""

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("contact"); c.add_argument("outdir")
    p = sp.add_parser("package"); p.add_argument("outdir"); p.add_argument("--pick"); p.add_argument("--vendor"); p.add_argument("--a4", action="store_true")
    a = ap.parse_args()
    if a.cmd == "contact":
        man = json.load(open(os.path.join(a.outdir, "designs.json")))
        print(grid_sheet([os.path.join(a.outdir, e["print_png"]) for e in man], os.path.join(a.outdir, "contact_sheet.png"),
                         labels=[f"{e['design']}  {e['size_in'][0]}x{e['size_in'][1]} in" for e in man]))
    else:
        package(a.outdir, [s.strip() for s in a.pick.split(",")] if a.pick else None, a.vendor, a.a4)
