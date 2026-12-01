"""Logo maskot karakter petugas laundry untuk Riska Laundry (gaya: karakter + lingkaran air + nama tebal).
Jalankan: python3 buat_maskot.py  ->  maskot_riska.svg / .png
"""
import math
import cairosvg

NAVY, BLUE, BLUE_L, SKY, CORAL, WHITE = "#0B2545", "#1E7BD6", "#5FC9F3", "#E3F5FD", "#FF5C5C", "#FFFFFF"
SKIN, SKIN_D, HAIR, HAIR_L = "#F6C9A8", "#E9A985", "#2B2135", "#4B3D5C"
TAN, TAN_D = "#E2AE63", "#B97C34"
OL = 6
TAGLINE = "CUCI BERSIH, WANGI, RAPI"
CX, CY, R = 400, 330, 262


def cincin_air():
    """Lingkaran air bergelombang dengan buih dan cipratan."""
    pts_out, pts_in = [], []
    for i in range(361):
        a = math.radians(i)
        ro = R + 34 + 12 * math.sin(a * 12)
        pts_out.append(f"{CX + ro * math.cos(a):.1f} {CY + ro * math.sin(a):.1f}")
        pts_in.append(f"{CX + (R - 6) * math.cos(-a):.1f} {CY + (R - 6) * math.sin(-a):.1f}")
    ring = "M" + " L".join(pts_out) + " Z M" + " L".join(pts_in) + " Z"
    foam = []
    for i in range(0, 360, 15):
        a = math.radians(i + 7)
        ro = R + 40 + 12 * math.sin(math.radians(i + 7) * 12)
        rr = 9 + (i % 45) / 5
        foam.append(f'<circle cx="{CX + ro * math.cos(a):.1f}" cy="{CY + ro * math.sin(a):.1f}" r="{rr:.1f}" '
                    f'fill="{WHITE}" stroke="{BLUE_L}" stroke-width="3"/>')
    drops = []
    for ang, dist, s in [(-150, 345, 1.0), (-128, 352, .7), (-40, 348, .9), (-60, 360, .6), (200, 340, .7), (-15, 335, .6)]:
        a = math.radians(ang)
        x, y = CX + dist * math.cos(a), CY + dist * math.sin(a)
        drops.append(f'<path transform="translate({x:.1f} {y:.1f}) rotate({ang + 90}) scale({s})" '
                     f'd="M0 -22 C8 -8 14 0 14 8 C14 16 8 22 0 22 C-8 22 -14 16 -14 8 C-14 0 -8 -8 0 -22 Z" '
                     f'fill="{BLUE_L}" stroke="{BLUE}" stroke-width="4"/>')
    bubbles = "".join(
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="{WHITE}" fill-opacity=".55" stroke="{BLUE_L}" stroke-width="3"/>'
        f'<circle cx="{x - r * .35:.1f}" cy="{y - r * .35:.1f}" r="{r * .25:.1f}" fill="{WHITE}"/>'
        for x, y, r in [(238, 214, 18), (214, 268, 10), (566, 236, 16), (590, 290, 9), (252, 420, 12), (560, 410, 14), (300, 150, 9)])
    return f'''
<defs><linearGradient id="air" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="{BLUE_L}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient></defs>
<circle cx="{CX}" cy="{CY}" r="{R}" fill="{SKY}"/>
<path d="{ring}" fill="url(#air)" fill-rule="evenodd" stroke="{NAVY}" stroke-width="5"/>
{''.join(foam)}
{''.join(drops)}
{bubbles}'''


def lengan(x1, y1, xe, ye, x2, y2):
    d = f"M{x1} {y1} Q{xe} {ye} {x2} {y2}"
    return (f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="40" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{SKIN}" stroke-width="28" stroke-linecap="round"/>')


def karakter():
    return f'''
<!-- kuncir rambut di belakang -->
<path d="M462 196 C540 200 556 300 524 372 C516 330 500 290 470 262 Z" fill="{HAIR}" stroke="{NAVY}" stroke-width="{OL}" stroke-linejoin="round"/>
<!-- rambut belakang -->
<ellipse cx="400" cy="236" rx="94" ry="102" fill="{HAIR}" stroke="{NAVY}" stroke-width="{OL}"/>
<!-- leher -->
<rect x="376" y="312" width="48" height="56" fill="{SKIN}" stroke="{NAVY}" stroke-width="{OL}"/>
<path d="M378 330 Q400 346 422 330" fill="none" stroke="{SKIN_D}" stroke-width="8"/>
<!-- badan: kaos putih -->
<path d="M292 392 Q300 370 340 362 Q400 350 460 362 Q500 370 508 392 L520 620 L280 620 Z" fill="{WHITE}" stroke="{NAVY}" stroke-width="{OL}" stroke-linejoin="round"/>
<path d="M372 362 Q400 384 428 362" fill="none" stroke="{NAVY}" stroke-width="5"/>
<!-- celemek -->
<path d="M362 366 L352 400 M438 366 L448 400" stroke="{BLUE}" stroke-width="12" stroke-linecap="round"/>
<path d="M350 398 L450 398 L466 620 L334 620 Z" fill="{BLUE}" stroke="{NAVY}" stroke-width="{OL}" stroke-linejoin="round"/>
<rect x="364" y="410" width="72" height="34" rx="8" fill="{WHITE}"/>
<text x="400" y="434" text-anchor="middle" font-family="Outfit" font-weight="bold" font-size="20" fill="{BLUE}">RISKA</text>
<!-- lengan -->
{lengan(300, 400, 268, 470, 316, 538)}
{lengan(500, 400, 532, 470, 484, 538)}
<!-- tumpukan baju terlipat -->
<rect x="288" y="514" width="224" height="28" rx="10" fill="#7FD3F2" stroke="{NAVY}" stroke-width="5"/>
<rect x="294" y="489" width="212" height="28" rx="10" fill="#F7A1B5" stroke="{NAVY}" stroke-width="5"/>
<rect x="300" y="464" width="200" height="28" rx="10" fill="#FFD66B" stroke="{NAVY}" stroke-width="5"/>
<rect x="308" y="442" width="184" height="25" rx="9" fill="{WHITE}" stroke="{NAVY}" stroke-width="5"/>
<path d="M318 528 H360 M312 503 H350 M320 478 H356 M326 454 H352" stroke="{WHITE}" stroke-width="5" stroke-linecap="round" opacity=".8"/>
<path d="M470 528 H498 M462 503 H492 M456 478 H486" stroke="{NAVY}" stroke-width="3" stroke-linecap="round" opacity=".35"/>
<!-- keranjang -->
<path d="M264 556 L536 556 L514 646 L286 646 Z" fill="{TAN}" stroke="{NAVY}" stroke-width="{OL}" stroke-linejoin="round"/>
<path d="M268 584 H532 M274 614 H526" stroke="{TAN_D}" stroke-width="5"/>
<path d="M304 562 V640 M344 562 V640 M384 562 V640 M424 562 V640 M464 562 V640 M500 562 V640" stroke="{TAN_D}" stroke-width="4" opacity=".7"/>
<rect x="250" y="532" width="300" height="30" rx="15" fill="{TAN_D}" stroke="{NAVY}" stroke-width="{OL}"/>
<path d="M268 542 H352" stroke="{TAN}" stroke-width="6" stroke-linecap="round"/>
<!-- tangan di bibir keranjang -->
<ellipse cx="318" cy="540" rx="20" ry="16" fill="{SKIN}" stroke="{NAVY}" stroke-width="5"/>
<ellipse cx="482" cy="540" rx="20" ry="16" fill="{SKIN}" stroke="{NAVY}" stroke-width="5"/>
<!-- telinga & wajah -->
<ellipse cx="328" cy="264" rx="13" ry="18" fill="{SKIN}" stroke="{NAVY}" stroke-width="5"/>
<ellipse cx="472" cy="264" rx="13" ry="18" fill="{SKIN}" stroke="{NAVY}" stroke-width="5"/>
<ellipse cx="400" cy="252" rx="74" ry="84" fill="{SKIN}" stroke="{NAVY}" stroke-width="{OL}"/>
<!-- poni -->
<path d="M324 246 C322 176 364 146 410 148 C456 150 484 182 478 246 C466 214 446 196 418 188 C402 216 362 236 324 246 Z"
      fill="{HAIR}" stroke="{NAVY}" stroke-width="{OL}" stroke-linejoin="round"/>
<path d="M376 166 C396 158 424 158 444 168" fill="none" stroke="{HAIR_L}" stroke-width="7" stroke-linecap="round"/>
<!-- alis -->
<path d="M352 232 Q368 224 384 230" fill="none" stroke="{HAIR}" stroke-width="5" stroke-linecap="round"/>
<path d="M416 230 Q432 224 448 232" fill="none" stroke="{HAIR}" stroke-width="5" stroke-linecap="round"/>
<!-- mata -->
<g>
  <path d="M346 238 Q366 226 384 234" fill="none" stroke="{HAIR}" stroke-width="6" stroke-linecap="round"/>
  <path d="M416 234 Q434 226 454 238" fill="none" stroke="{HAIR}" stroke-width="6" stroke-linecap="round"/>
  <ellipse cx="368" cy="266" rx="19" ry="23" fill="{WHITE}" stroke="{NAVY}" stroke-width="3"/>
  <ellipse cx="432" cy="266" rx="19" ry="23" fill="{WHITE}" stroke="{NAVY}" stroke-width="3"/>
  <ellipse cx="369" cy="270" rx="14" ry="16" fill="#5A3624"/>
  <ellipse cx="431" cy="270" rx="14" ry="16" fill="#5A3624"/>
  <circle cx="369" cy="272" r="7" fill="#1A0F0A"/>
  <circle cx="431" cy="272" r="7" fill="#1A0F0A"/>
  <circle cx="363" cy="263" r="5" fill="{WHITE}"/>
  <circle cx="425" cy="263" r="5" fill="{WHITE}"/>
  <circle cx="374" cy="278" r="2.5" fill="{WHITE}"/>
  <circle cx="436" cy="278" r="2.5" fill="{WHITE}"/>
  <path d="M349 260 Q368 238 387 258" fill="none" stroke="{NAVY}" stroke-width="5" stroke-linecap="round"/>
  <path d="M413 258 Q432 238 451 260" fill="none" stroke="{NAVY}" stroke-width="5" stroke-linecap="round"/>
  <path d="M350 258 L343 254 M451 258 L458 254" stroke="{NAVY}" stroke-width="4" stroke-linecap="round"/>
</g>
<!-- hidung, pipi, mulut -->
<path d="M400 278 Q404 288 398 292" fill="none" stroke="{SKIN_D}" stroke-width="4" stroke-linecap="round"/>
<ellipse cx="346" cy="298" rx="14" ry="8" fill="#F28B9B" opacity=".5"/>
<ellipse cx="454" cy="298" rx="14" ry="8" fill="#F28B9B" opacity=".5"/>
<path d="M376 302 Q400 304 424 302 Q420 330 400 331 Q380 330 376 302 Z" fill="#8B2F3C" stroke="{NAVY}" stroke-width="4" stroke-linejoin="round"/>
<path d="M380 304 Q400 306 420 304 L418 311 Q400 313 382 311 Z" fill="{WHITE}"/>
<path d="M388 324 Q400 316 412 324 Q400 330 388 324 Z" fill="#F07A8A"/>
'''


def nama():
    from fontTools.ttLib import TTFont
    f = TTFont("/home/user/PROSPECTING-/.claude/skills/canvas-design/canvas-fonts/Outfit-Bold.ttf")
    cm, hm, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    size, ls = 88, 1
    w = lambda t: sum(hm[cm[ord(c)]][0] / upm * size + ls for c in t)
    total = w("RISKA LAUNDRY")
    x1 = 400 - total / 2
    x2 = x1 + w("RISKA ")
    out = []
    for x, teks, warna in ((x1, "RISKA", BLUE), (x2, "LAUNDRY", CORAL)):
        t = f'x="{x:.1f}" y="728" font-family="Outfit" font-weight="bold" font-size="{size}" letter-spacing="{ls}"'
        out.append((t, teks, warna))
    lap = lambda extra: "".join(f'<text {t} {extra(c)}>{teks}</text>' for t, teks, c in out)
    return (lap(lambda c: f'transform="translate(0 7)" fill="{NAVY}" stroke="{NAVY}" stroke-width="30" stroke-linejoin="round"')
            + lap(lambda c: f'fill="{WHITE}" stroke="{WHITE}" stroke-width="20" stroke-linejoin="round"')
            + lap(lambda c: f'fill="{c}"')
            + f'''<rect x="214" y="756" width="372" height="48" rx="24" fill="{BLUE}" stroke="{NAVY}" stroke-width="5"/>
<text x="400" y="789" text-anchor="middle" font-family="Outfit" font-weight="bold" font-size="24" fill="{WHITE}" letter-spacing="2">{TAGLINE}</text>''')


W, H = 800, 830
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
{cincin_air()}
{karakter()}
{nama()}
</svg>'''

if __name__ == "__main__":
    open("maskot_riska.svg", "w").write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to="maskot_riska.png", output_width=1600)
    print("maskot_riska.svg, maskot_riska.png")
