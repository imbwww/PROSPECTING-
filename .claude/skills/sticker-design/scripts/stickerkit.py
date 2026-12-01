"""stickerkit: build print-ready die-cut sticker artwork from a brand's logo, fonts and colours.

Everything is in millimetres. Text is always converted to outlines (no live fonts ever reach a
print file). Every sticker gets one die-cut contour with an even white border.

Main pieces
  Font(path, weight)           load TTF/OTF/WOFF/WOFF2 (variable fonts: pass weight)
  text(...)                    text -> outlined SVG path, returns (svg, width_mm, cap_height_mm)
  Logo(path)                   any SVG logo; knows its tight ink bounds; .place(cx, cy, h=..|w=..)
  lettering(...)               "funky" lettering block: outline + offset shadow, each line justified
  contour_sticker(...)         die-cut follows the artwork (backing grown around it)
  shape_sticker(...)           die-cut follows a geometric shape you supply (badge, circle, gear...)
  Sticker.save(outdir)         print PNG (600 dpi, transparent), artwork SVG, proof SVG/PDF with cut line
"""
from __future__ import annotations
import io, math, os, re
from dataclasses import dataclass, field

import numpy as np
import cairosvg
from PIL import Image
from skimage import measure
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

IN = 25.4
WHITE = "#FFFFFF"
CUT_COLOR = "#EC008C"     # conventional "CutContour" magenta
TRACE_RES = 20            # px per mm when tracing artwork for contours

# ----------------------------------------------------------------------------- fonts / text
class Font:
    def __init__(self, path: str, weight: int | None = None):
        f = TTFont(path)
        if "fvar" in f:
            from fontTools.varLib import instancer
            w = weight or 700
            f = instancer.instantiateVariableFont(f, {"wght": w})
        self.f = f
        self.gs = f.getGlyphSet()
        self.cmap = f.getBestCmap()
        self.upm = f["head"].unitsPerEm
        self.cap = getattr(f["OS/2"], "sCapHeight", 0) or int(self.upm * 0.7)

    def cap_mm(self, size): return self.cap / self.upm * size

    def _glyph(self, ch):
        g = self.cmap.get(ord(ch))
        if g is None:
            raise ValueError(f"font has no glyph for {ch!r}; choose a font that covers your text")
        return g


def text(s, x, y, size, font: Font, fill, anchor="start", tracking=0.0):
    """Outlined text. (x, y) = baseline start (or centre/end per anchor). size in mm (em size).
    'start' aligns the visible ink edge (not the advance box) to x. Returns (svg, width, cap)."""
    sc = size / font.upm
    glyphs = [font._glyph(c) for c in s]
    adv = [font.f["hmtx"][g][0] + tracking * font.upm for g in glyphs]
    width = (sum(adv) - tracking * font.upm) * sc
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    else:
        bp = BoundsPen(font.gs); font.gs[glyphs[0]].draw(bp)
        x -= (bp.bounds[0] if bp.bounds else 0) * sc
    pen = SVGPathPen(font.gs); cx = 0
    for g, a in zip(glyphs, adv):
        font.gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, x + cx * sc, y))); cx += a
    return f'<path d="{pen.getCommands()}" fill="{fill}"/>', width, font.cap_mm(size)


def width_of(s, size, font, tracking=0.0): return text(s, 0, 0, size, font, "#000", tracking=tracking)[1]


def fit_size(lines, font_for_line, max_w, start):
    """Largest size (<= start) at which every line fits max_w."""
    s = start
    while max(width_of(t, s, font_for_line(i)) for i, t in enumerate(lines)) > max_w and s > 1:
        s *= 0.97
    return s


def path_data(svg_fragment): return "".join(re.findall(r'd="([^"]*)"', svg_fragment))

# ----------------------------------------------------------------------------- logos
class Logo:
    """An SVG logo. Ink bounds are measured by rendering, so padding in the file doesn't matter."""
    def __init__(self, path: str, uid: str = "logo"):
        s = open(path).read()
        vb = re.search(r'viewBox="([^"]+)"', s)
        if vb:
            self.vb = [float(v) for v in re.split(r"[ ,]+", vb.group(1).strip())]
        else:
            w = float(re.search(r'width="([\d.]+)', s).group(1)); h = float(re.search(r'height="([\d.]+)', s).group(1))
            self.vb = [0, 0, w, h]
        body = re.search(r"<svg[^>]*>(.*)</svg>", s, re.S).group(1)
        self.body = re.sub(r"<title.*?</title>|<desc.*?</desc>|<metadata.*?</metadata>", "", body, flags=re.S)
        self.uid = uid
        self._n = 0
        png = cairosvg.svg2png(bytestring=s.encode(), output_width=800)
        a = np.array(Image.open(io.BytesIO(png)).convert("RGBA"))[:, :, 3] > 10
        ys, xs = np.nonzero(a); k = self.vb[2] / a.shape[1]
        self.ink = (self.vb[0] + xs.min() * k, self.vb[1] + ys.min() * k, self.vb[0] + (xs.max() + 1) * k, self.vb[1] + (ys.max() + 1) * k)

    @property
    def aspect(self):  # ink width / ink height
        x0, y0, x1, y1 = self.ink; return (x1 - x0) / (y1 - y0)

    def place(self, cx, cy, h=None, w=None):
        """Place so the ink box is centred on (cx, cy) with ink height h (or width w)."""
        x0, y0, x1, y1 = self.ink
        s = (h / (y1 - y0)) if h else (w / (x1 - x0))
        self._n += 1; u = f"{self.uid}{self._n}_"
        body = self.body.replace('id="', f'id="{u}').replace("url(#", f"url(#{u}").replace('href="#', f'href="#{u}')
        tx = cx - (x0 + x1) / 2 * s; ty = cy - (y0 + y1) / 2 * s
        return f'<g transform="translate({tx:.4f},{ty:.4f}) scale({s:.6f})">{body}</g>'

    def size_for(self, h=None, w=None):
        """(width, height) of the placed ink box."""
        return (h * self.aspect, h) if h else (w, w / self.aspect)

# ----------------------------------------------------------------------------- geometry helpers
def rounded(x, y, w, h, r):
    return box(x + r, y + r, x + w - r, y + h - r).buffer(r, resolution=32)


def gear(cx, cy, r_out, r_in, teeth, round_=1.2):
    n = teeth * 4; pts = []
    for i in range(n):
        a = 2 * math.pi * i / n; rr = r_out if (i % 4) in (1, 2) else r_in
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return Polygon(pts).buffer(round_, join_style=1).buffer(-round_, join_style=1)


def bubble(x, y, w, h, r, tail_tip, tail_base_side="right", tail_w=12):
    """Speech bubble polygon; tail points at tail_tip."""
    b = box(x + r, y + r, x + w - r, y + h - r).buffer(r, resolution=32)
    by = y + h * 0.7
    if tail_base_side == "right":
        tail = Polygon([(x + w - r - tail_w, y + h - 1), (x + w - 2, by), tail_tip])
    else:
        tail = Polygon([(x + 2, by - tail_w / 2), (x + 2, by + tail_w / 2), tail_tip])
    return unary_union([b, tail]).buffer(0.8, join_style=1).buffer(-0.8, join_style=1)


def ribbon(cx, y, w, h):
    r = Polygon([(0, 0), (w, 0), (w - 4, h / 2), (w, h), (0, h), (4, h / 2)])
    return affinity.translate(r, cx - w / 2, y)


def poly_svg(geom, fill, extra=""):
    gs = getattr(geom, "geoms", [geom]); d = []
    for g in gs:
        for ring in [g.exterior] + list(g.interiors):
            d.append("M" + " L".join(f"{x:.3f} {y:.3f}" for x, y in ring.coords) + " Z")
    return f'<path d="{" ".join(d)}" fill="{fill}" fill-rule="evenodd"{extra}/>'


def tilt(svg, cx, cy, deg): return f'<g transform="rotate({deg} {cx:.3f} {cy:.3f})">{svg}</g>'

# ----------------------------------------------------------------------------- lettering
def lettering(lines, width, outline, shadow, stroke=3.4, shadow_offset=(1.6, 2.2), gap=0.15):
    """Funky lettering block. lines = [(text, Font, fill), ...]; each line is scaled to `width`.
    Returns (svg, height). Draw the block with tilt() for the classic sticker look."""
    y = 0; fills = []
    for t, font, fill in lines:
        size = 10 * width / width_of(t, 10, font)
        y += font.cap_mm(size)
        fills.append(text(t, 0, y, size, font, fill)[0])
        y += size * gap
    h = y - size * gap
    d = "".join(path_data(f) for f in fills)
    sx, sy = shadow_offset
    shad = f'<g transform="translate({sx},{sy})"><path d="{d}" fill="{shadow}" stroke="{shadow}" stroke-width="{stroke*2}" stroke-linejoin="round"/></g>'
    out = f'<path d="{d}" fill="{outline}" stroke="{outline}" stroke-width="{stroke*2}" stroke-linejoin="round"/>'
    return shad + out + "".join(fills), h


def arc_text(s, cx, cy, r, size, font: Font, fill, where="top", tracking=0.08):
    """Text set along a circle (top arc reads left-to-right clockwise, bottom arc counter-clockwise)."""
    sc = size / font.upm; parts = []; glyphs = []
    for ch in s:
        g = font._glyph(ch); adv = font.f["hmtx"][g][0] * sc + tracking * size
        pen = SVGPathPen(font.gs); font.gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, 0, 0)))
        glyphs.append((pen.getCommands(), adv))
    total = sum(a for _, a in glyphs) - tracking * size
    span = math.degrees(total / r)
    a = -span / 2 if where == "top" else 180 + span / 2
    for d, adv in glyphs:
        da = math.degrees(adv / r); ac = a + (da / 2 if where == "top" else -da / 2)
        x = cx + r * math.sin(math.radians(ac)); y = cy - r * math.cos(math.radians(ac))
        rot = ac if where == "top" else ac - 180
        parts.append(f'<path d="{d}" fill="{fill}" transform="translate({x:.3f},{y:.3f}) rotate({rot:.3f}) translate({-(adv - tracking*size)/2:.3f},0)"/>')
        a += da if where == "top" else -da
    return "".join(parts), span


def fit_arc(s, font, r, max_deg, size, tracking=0.08):
    while size > 1:
        if math.degrees(sum(font.f["hmtx"][font._glyph(c)][0] * size / font.upm + tracking * size for c in s) / r) <= max_deg:
            return size
        size *= 0.97
    return size

# ----------------------------------------------------------------------------- stickers
@dataclass
class Sticker:
    name: str
    art: str            # print artwork SVG (transparent outside cut)
    proof: str          # artwork + magenta cut line
    cut_d: str          # cut path in final coordinates (mm)
    W: float; H: float  # canvas mm (= vendor size)
    meta: dict = field(default_factory=dict)

    @property
    def size_in(self): return (round(self.W / IN), round(self.H / IN))

    def save(self, outdir, dpi=600):
        os.makedirs(outdir, exist_ok=True)
        b = os.path.join(outdir, self.name)
        open(b + ".svg", "w").write(self.art)
        open(b + "_proof.svg", "w").write(self.proof)
        cairosvg.svg2png(bytestring=self.art.encode(), write_to=b + "_print.png", dpi=dpi)
        cairosvg.svg2pdf(bytestring=self.proof.encode(), write_to=b + "_with_cutline.pdf")
        return b + "_print.png"


def _mask(svg_doc, w, h):
    png = cairosvg.svg2png(bytestring=svg_doc.encode(), output_width=int(w * TRACE_RES), output_height=int(h * TRACE_RES))
    a = np.array(Image.open(io.BytesIO(png)).convert("RGBA"))[:, :, 3] > 20
    a = np.pad(a, 2); polys = []
    for c in measure.find_contours(a.astype(float), 0.5):
        p = Polygon([((x - 2) / TRACE_RES, (y - 2) / TRACE_RES) for y, x in c])
        if not p.is_valid: p = p.buffer(0)
        if p.area > 0.5: polys.append(p)
    return unary_union(polys)


def _single(geom, name):
    if geom.geom_type != "Polygon":
        raise ValueError(f"{name}: artwork splits into {len(geom.geoms)} separate pieces. "
                         "Move elements closer, increase backing_pad, or join them with a backing shape.")
    return Polygon(geom.exterior)


def _finish(name, parts, cut: Polygon, size_in, meta):
    minx, miny, maxx, maxy = cut.bounds; cw, ch = maxx - minx, maxy - miny
    W, H = size_in[0] * IN, size_in[1] * IN
    s = min(W / cw, H / ch)
    ox = (W - cw * s) / 2 - minx * s; oy = (H - ch * s) / 2 - miny * s
    cut_d = "M" + " L".join(f"{ox + x * s:.3f} {oy + y * s:.3f}" for x, y in cut.exterior.coords) + " Z"
    g = f'<g transform="translate({ox:.4f},{oy:.4f}) scale({s:.6f})">{"".join(parts)}</g>'
    head = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.2f}mm" height="{H:.2f}mm" viewBox="0 0 {W:.3f} {H:.3f}">'
    art = head + g + "</svg>"
    proof = head + g + f'<g id="CutContour"><path d="{cut_d}" fill="none" stroke="{CUT_COLOR}" stroke-width="0.25"/></g></svg>'
    meta = dict(meta or {}, cut_w_mm=round(cw * s, 1), cut_h_mm=round(ch * s, 1))
    return Sticker(name, art, proof, cut_d, W, H, meta)


def contour_sticker(name, art, w, h, size_in, backing=None, backing_pad=3.0, border=2.0, smooth=1.2, meta=None):
    """Die-cut that follows the artwork. art is drawn in a w x h mm canvas.
    backing: colour of a solid backing grown `backing_pad` mm around the art (None = no backing)."""
    doc = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">{art}</svg>'
    shape = _mask(doc, w, h)
    parts = []
    base = shape
    if backing:
        base = _single(shape.buffer(backing_pad + smooth, join_style=1).buffer(-smooth, join_style=1), name)
        parts.append(poly_svg(base.simplify(0.02), backing))
    cut = _single(base.buffer(border + 1.0, join_style=1).buffer(-1.0, join_style=1), name).simplify(0.03)
    return _finish(name, [poly_svg(cut, WHITE)] + parts + [art], cut, size_in, meta)


def shape_sticker(name, shape, fill, art, size_in, border=2.0, meta=None):
    """Die-cut that follows a shapely geometry you supply (badge, circle, gear, chip...)."""
    cut = _single(shape.buffer(border, resolution=64, join_style=1), name)
    return _finish(name, [poly_svg(cut, WHITE), poly_svg(shape, fill), art], cut, size_in, meta)

# ----------------------------------------------------------------------------- QA
def boxes_clear(rects, gap=1.5):
    """Raise if any two (x0,y0,x1,y1) content boxes are closer than gap mm."""
    for i in range(len(rects)):
        for j in range(i + 1, len(rects)):
            a, b = rects[i], rects[j]
            sep = max(b[0] - a[2], a[0] - b[2], b[1] - a[3], a[1] - b[3])
            if sep < gap: raise ValueError(f"content blocks {i} and {j} are only {sep:.2f} mm apart")


def corner_clear(points, W, H, radius, margin=0.5):
    """Check points stay inside a rounded-corner trim of `radius` mm (for round-corner cutting)."""
    bad = []
    for px, py in points:
        cx = radius if px < radius else (W - radius if px > W - radius else px)
        cy = radius if py < radius else (H - radius if py > H - radius else py)
        if (px, py) != (cx, cy) and math.hypot(px - cx, py - cy) > radius - margin: bad.append((px, py))
    return bad
