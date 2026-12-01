"""Sticker design families. Every design carries the logo, the brand name and the tagline
(except the pure logo die-cut), on the brand's dark colour, with one die-cut outline.

    python designs.py brand.json OUTDIR [--only badge,emblem,...]

Writes, per design: <name>.svg, <name>_print.png (600 dpi), <name>_proof.svg, <name>_with_cutline.pdf,
plus designs.json (the manifest used by export.py and picker.py).
"""
from __future__ import annotations
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stickerkit import (Font, Logo, text, width_of, lettering, arc_text, fit_arc, contour_sticker, shape_sticker,
                        rounded, gear, bubble, ribbon, poly_svg, tilt, path_data, WHITE, Point, box, unary_union)


class Brand:
    def __init__(self, cfg, base):
        p = lambda q: q if os.path.isabs(q) else os.path.join(base, q)
        self.name = cfg["name"]
        self.lead, self.punch = cfg["tagline"]
        self.url = cfg.get("url", "")
        c = cfg["colors"]
        self.dark, self.accent = c["dark"], c["accent"]
        self.accent2 = c.get("accent2", c["accent"])
        self.text, self.muted = c.get("text", WHITE), c.get("muted", "#C9D2E3")
        self.shadow = c.get("shadow", "#000000")
        self.ring = c.get("ring", c["dark"])
        self.logo_plate = cfg.get("logo_plate")          # colour of a disc behind the logo, or None
        f = cfg["fonts"]
        mk = lambda k, d=None: Font(p(f[k]["path"]), f[k].get("weight")) if k in f else d
        self.display = mk("display")
        self.display_light = mk("display_light", self.display)
        self.body = mk("body", self.display_light)
        self.body_bold = mk("body_bold", self.display)
        self.logo = Logo(p(cfg["logo"]), "lg")
        self.caps = cfg.get("uppercase_lettering", True)

    def U(self, s): return s.upper() if self.caps else s

    def logo_at(self, cx, cy, h):
        """Logo centred at (cx, cy), ink height h; optional plate behind it."""
        out = ""
        if self.logo_plate:
            r = max(h, self.logo.size_for(h=h)[0]) * 0.62
            out = f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="{r:.3f}" fill="{self.logo_plate}"/>'
        return out + self.logo.place(cx, cy, h=h)

    def logo_w(self, h): return self.logo.size_for(h=h)[0]


D = {}
def design(key, size):
    def wrap(fn): D[key] = (fn, size); return fn
    return wrap

# ---------------------------------------------------------------------------- shape-cut families
@design("logo_diecut", (3, 3))
def logo_diecut(b: Brand, name):
    h = 90; w = b.logo_w(h) + 20
    return contour_sticker(name, b.logo_at(w / 2, 55, h), w, 110, (3, 3), backing=b.dark, backing_pad=4.5)


@design("nameplate", (4, 3))
def nameplate(b: Brand, name):
    ns = 30; nm, nw, cap = text(b.name, 4, 96, ns, b.display, b.text)
    d = path_data(nm)
    plate = (f'<g transform="translate(1.4,1.8)"><path d="{d}" fill="{b.shadow}" stroke="{b.shadow}" stroke-width="6.4" stroke-linejoin="round"/></g>'
             f'<path d="{d}" fill="{b.dark}" stroke="{b.dark}" stroke-width="6.4" stroke-linejoin="round"/>' + nm)
    lh = 40; lw = b.logo_w(lh)
    lg = b.logo_at(4 + nw - lw / 2, 96 - cap - lh / 2 + 2, lh)   # logo sits on the end of the name
    return contour_sticker(name, plate + lg, 4 + nw + 12, 106, (4, 3), backing=b.dark, backing_pad=3.0)


@design("speech_bubble", (4, 3))
def speech_bubble(b: Brand, name):
    lh = 62; lw = b.logo_w(lh); lx = 4 + lw / 2; ly = 30 + lh / 2
    bx, by, bw, bh = lx + lw / 2 + 10, 2, 92, 54
    bub = bubble(bx, by, bw, bh, 12, (lx + lw * 0.32, ly - lh * 0.15), tail_base_side="left")
    s1 = 40
    while width_of(b.lead, s1, b.display_light) > (bw - 16) * 0.82: s1 *= 0.97
    s2 = s1 * 1.4
    while width_of(b.punch, s2, b.display) > bw - 14: s2 *= 0.97
    c1, c2 = b.display_light.cap_mm(s1), b.display.cap_mm(s2); g = s1 * 0.6
    y0 = by + (bh - (c1 + g + c2)) / 2; cx = bx + bw / 2
    t1 = text(b.lead, cx, y0 + c1, s1, b.display_light, b.dark, "middle")[0]
    t2 = text(b.punch, cx, y0 + c1 + g + c2, s2, b.display, b.dark, "middle")[0]
    art = b.logo_at(lx, ly, lh) + poly_svg(bub, b.accent) + t1 + t2
    return contour_sticker(name, art, bx + bw + 6, 100, (4, 3), backing=b.dark, backing_pad=4.0)

# ---------------------------------------------------------------------------- lettering families
def _lines(b: Brand, style):
    L, P = b.U(b.lead), b.U(b.punch)
    if style == "stack":
        words = P.split(); mid = max(1, len(words) // 2)
        return [(L, b.display_light, b.text), (" ".join(words[:mid]), b.display, b.accent), (" ".join(words[mid:]), b.display, b.text)] \
            if len(words) > 1 else [(L, b.display_light, b.text), (P, b.display, b.accent)]
    if style == "name":
        return [(b.U(b.name), b.display, b.accent), (L, b.display_light, b.text), (P, b.display, b.text)]
    if style == "hero":
        words = P.split(); last = words[-1]; rest = " ".join([L] + words[:-1])
        return [(rest, b.display_light, b.accent), (last, b.display, b.text)]
    raise ValueError(style)


def _lettering_with_logo(b, name, lines, rot, logo_side, size=(4, 4), light=False):
    LW = 112
    outline, shadow, back = (WHITE, b.accent, WHITE) if light else (b.dark, b.shadow, b.dark)
    if light:
        lines = [(t, f, b.dark if c == b.text else c) for t, f, c in lines]
    g, h = lettering(lines, LW, outline, shadow)
    lh = 58
    if logo_side == "left":
        lw = b.logo_w(lh); xo = lw + 12; top = 10
        lg = b.logo_at(lw / 2 + 2, top + h / 2, lh); W, H = xo + LW + 12, top + h + 14
    else:  # top
        xo = 10; top = lh + 2
        lg = b.logo_at(10 + LW / 2, lh / 2 + 2, lh); W, H = LW + 22, top + h + 12
    let = tilt(f'<g transform="translate({xo},{top})">{g}</g>', xo + LW / 2, top + h / 2, rot)
    return contour_sticker(name, let + lg, W, H, size, backing=back, backing_pad=2.5)


@design("lettering_logo_left", (4, 4))
def lettering_logo_left(b, name): return _lettering_with_logo(b, name, _lines(b, "stack"), 5, "left")


@design("lettering_logo_top", (4, 4))
def lettering_logo_top(b, name): return _lettering_with_logo(b, name, _lines(b, "stack"), -4, "top")


@design("lettering_name", (4, 4))
def lettering_name(b, name): return _lettering_with_logo(b, name, _lines(b, "name"), -5, "left")


@design("lettering_hero", (4, 4))
def lettering_hero(b, name): return _lettering_with_logo(b, name, _lines(b, "hero"), -6, "top")


@design("lettering_light", (4, 4))
def lettering_light(b, name): return _lettering_with_logo(b, name, _lines(b, "stack"), -5, "left", light=True)


@design("lettering_ribbon", (4, 4))
def lettering_ribbon(b, name):
    LW = 112; g, h = lettering(_lines(b, "stack"), LW, b.dark, b.shadow)
    lh = 48; top = lh + 2; xo = 10
    rib_w = max(60, width_of(b.name, 10, b.display) + 22); ry = top + h + 4
    r = ribbon(xo + LW / 2, ry, rib_w, 16)
    nm = text(b.name, xo + LW / 2, ry + 8 + b.display.cap_mm(10) / 2, 10, b.display, b.dark, "middle")[0]
    body = tilt(f'<g transform="translate({xo},{top})">{g}</g>' + poly_svg(r, b.accent) + nm, xo + LW / 2, top + h / 2, -5)
    return contour_sticker(name, body + b.logo_at(xo + LW / 2, lh / 2 + 1, lh), LW + 22, ry + 26, (4, 4),
                           backing=b.dark, backing_pad=2.5)

# ---------------------------------------------------------------------------- geometric families
def _name_tag_block(b, x, ycenter, ns, ts, anchor="start", rule=True):
    """Name + accent rule + two-line tagline, vertically centred on ycenter. Returns (svg, width)."""
    cn = b.display.cap_mm(ns); c1 = b.body.cap_mm(ts); c2 = b.body_bold.cap_mm(ts)
    g1, g2 = 5.6, 3.4; blk = cn + g1 + c1 + g2 + c2; y0 = ycenter - blk / 2
    n, nw, _ = text(b.name, x, y0 + cn, ns, b.display, b.text, anchor)
    a, aw, _ = text(b.lead, x, y0 + cn + g1 + c1, ts, b.body, b.muted, anchor)
    p, pw, _ = text(b.punch, x, y0 + cn + g1 + c1 + g2 + c2, ts, b.body_bold, b.accent, anchor)
    r = ""
    if rule:
        rx = x if anchor == "start" else x - 6
        r = f'<rect x="{rx:.2f}" y="{y0 + cn + 2.3:.2f}" width="12" height="0.7" rx="0.35" fill="{b.accent}"/>'
    return n + r + a + p, max(nw, aw, pw)


@design("badge", (4, 2))
def badge(b, name):
    h = 56; lh = 44; lw = b.logo_w(lh); tx = 5 + lw + 6
    blk, bw = _name_tag_block(b, tx, h / 2, 17, 6.6)
    w = tx + bw + 9; shape = rounded(0, 0, w, h, 10)
    return shape_sticker(name, shape, b.dark, b.logo_at(5 + lw / 2, h / 2, lh) + blk, (4, 2))


@design("statement", (4, 2))
def statement(b, name):
    h = 56; lh = 44; lw = b.logo_w(lh); tx = 5 + lw + 6
    s1 = 11; c1 = b.display.cap_mm(s1); c2 = b.display.cap_mm(s1 * 1.08); cf = b.body.cap_mm(4.8)
    g1, g2 = s1 * 0.55, 5.4; blk = c1 + g1 + c2 + (g2 + cf if b.url else 0); y0 = (h - blk) / 2
    a, aw, _ = text(b.lead, tx, y0 + c1, s1, b.display, b.text)
    p, pw, _ = text(b.punch, tx, y0 + c1 + g1 + c2, s1 * 1.08, b.display, b.accent)
    u = text(b.url, tx, y0 + blk, 4.8, b.body, b.muted)[0] if b.url else ""
    w = tx + max(aw, pw) + 9; shape = rounded(0, 0, w, h, 10)
    return shape_sticker(name, shape, b.dark, b.logo_at(5 + lw / 2, h / 2, lh) + a + p + u, (4, 2))


@design("pill", (4, 2))
def pill(b, name):
    H = 46; disc = H - 8
    blk, bw = _name_tag_block(b, 4 + disc + 6, H / 2, 16, 6.4)
    W = 4 + disc + 6 + bw + 12
    shape = unary_union([box(H / 2, 0, W - H / 2, H), Point(H / 2, H / 2).buffer(H / 2, resolution=96), Point(W - H / 2, H / 2).buffer(H / 2, resolution=96)])
    ring = (f'<circle cx="{4 + disc/2}" cy="{H/2}" r="{disc/2}" fill="{b.ring}"/>'
            f'<circle cx="{4 + disc/2}" cy="{H/2}" r="{disc/2 - .8}" fill="none" stroke="{b.accent}" stroke-width="0.45"/>')
    return shape_sticker(name, shape, b.dark, ring + b.logo_at(4 + disc / 2, H / 2, disc * 0.62) + blk, (4, 2))


@design("circle", (3, 3))
def circle(b, name):
    R = 40; shape = Point(R, R).buffer(R, resolution=128)
    lh = 34; ns = 11
    while width_of(b.name, ns, b.display) > 58: ns *= 0.97
    ts = 5.8
    while max(width_of(b.lead, ts, b.body), width_of(b.punch, ts, b.body_bold)) > 60: ts *= 0.97
    y = 7 + lh + 7 + b.display.cap_mm(ns)
    art = b.logo_at(R, 7 + lh / 2, lh) + text(b.name, R, y, ns, b.display, b.text, "middle")[0]
    art += text(b.lead, R, y + 7.5, ts, b.body, b.accent, "middle")[0] + text(b.punch, R, y + 14, ts, b.body_bold, b.accent, "middle")[0]
    return shape_sticker(name, shape, b.dark, art, (3, 3))


def _emblem(b, name, outline):
    R = 40
    shape = {"circle": Point(0, 0).buffer(R, resolution=128), "gear": gear(0, 0, R + 4.2, R + 0.6, 18)}[outline]
    parts = [f'<circle cx="0" cy="0" r="{R-1.6}" fill="{b.ring}"/>',
             f'<circle cx="0" cy="0" r="{R-2.6}" fill="none" stroke="{b.accent}" stroke-width="0.45"/>',
             f'<circle cx="0" cy="0" r="25.2" fill="{b.dark}"/>',
             f'<circle cx="0" cy="0" r="25.2" fill="none" stroke="{b.accent}" stroke-width="0.45"/>',
             f'<circle cx="-31.9" cy="0" r="1.3" fill="{b.accent2}"/><circle cx="31.9" cy="0" r="1.3" fill="{b.accent2}"/>']
    nm = b.name.upper(); ns = fit_arc(nm, b.display, 29, 128, 8.6, 0.1)
    parts.append(arc_text(nm, 0, 0, 29, ns, b.display, b.text, "top", 0.1)[0])
    tg = f"{b.lead} {b.punch}".upper().rstrip(".")
    ts = fit_arc(tg, b.body_bold, 35.6, 150, 4.6, 0.06)
    parts.append(arc_text(tg, 0, 0, 35.4, ts, b.body_bold, b.accent, "bottom", 0.06)[0])
    parts.append(b.logo_at(0, 0, 28))
    return shape_sticker(name, shape, b.dark, "".join(parts), (3, 3))


@design("emblem", (3, 3))
def emblem(b, name): return _emblem(b, name, "circle")


@design("gear_emblem", (3, 3))
def gear_emblem(b, name): return _emblem(b, name, "gear")


@design("tab_badge", (3, 3))
def tab_badge(b, name):
    W, H, dr = 76, 58, 15
    shape = unary_union([rounded(0, 14, W, H, 9), Point(W / 2, 16).buffer(dr + 2.2, resolution=96)])
    parts = [f'<circle cx="{W/2}" cy="16" r="{dr}" fill="{b.ring}"/>',
             f'<circle cx="{W/2}" cy="16" r="{dr - .8}" fill="none" stroke="{b.accent}" stroke-width="0.45"/>',
             b.logo_at(W / 2, 16, dr * 1.25)]
    ns = 13.5
    while width_of(b.name, ns, b.display) > W - 14: ns *= 0.97
    ts = 6.0
    while max(width_of(b.lead, ts, b.body), width_of(b.punch, ts, b.body_bold)) > W - 16: ts *= 0.97
    y = 16 + dr + 6 + b.display.cap_mm(ns)
    parts += [text(b.name, W / 2, y, ns, b.display, b.text, "middle")[0],
              f'<rect x="{W/2 - 6}" y="{y + 3.2:.2f}" width="12" height="0.7" rx="0.35" fill="{b.accent}"/>',
              text(b.lead, W / 2, y + 7 + b.body.cap_mm(ts), ts, b.body, b.muted, "middle")[0],
              text(b.punch, W / 2, y + 10.2 + 2 * b.body.cap_mm(ts), ts, b.body_bold, b.accent, "middle")[0]]
    return shape_sticker(name, shape, b.dark, "".join(parts), (3, 3))


def build(cfg_path, outdir, only=None):
    cfg = json.load(open(cfg_path)); b = Brand(cfg, os.path.dirname(os.path.abspath(cfg_path)))
    slug = "".join(ch for ch in b.name if ch.isalnum()) or "brand"
    os.makedirs(outdir, exist_ok=True); manifest = []
    for key, (fn, size) in D.items():
        if only and key not in only: continue
        name = f"{slug}_{key}"
        try:
            st = fn(b, name)
        except ValueError as e:
            print(f"SKIP {key}: {e}"); continue
        st.save(outdir)
        manifest.append({"id": name, "design": key, "size_in": list(st.size_in), "cut_mm": [st.meta["cut_w_mm"], st.meta["cut_h_mm"]],
                         "print_png": name + "_print.png", "svg": name + ".svg", "proof_svg": name + "_proof.svg",
                         "cutline_pdf": name + "_with_cutline.pdf", "cut_d": st.cut_d})
        print(f"ok  {name:40s} {st.size_in[0]} x {st.size_in[1]} in")
    json.dump(manifest, open(os.path.join(outdir, "designs.json"), "w"), indent=1)
    return manifest


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("config"); ap.add_argument("outdir")
    ap.add_argument("--only", help="comma-separated design keys: " + ",".join(D))
    a = ap.parse_args()
    build(a.config, a.outdir, set(a.only.split(",")) if a.only else None)
