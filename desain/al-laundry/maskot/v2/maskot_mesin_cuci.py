"""Logo maskot mesin cuci Al-Laundry, gaya kartun dengan badge (versi 2).
Jalankan: python3 maskot_mesin_cuci.py  ->  maskot_mesin_cuci.svg / .png
Bagian badge, tangan, wajah dan nama dibuat sebagai fungsi agar bisa dipakai lagi
untuk maskot alat laundry lain (setrika, keranjang, dst).
"""
import math
import cairosvg

NAVY = "#0B2545"
AQUA = "#22C3E6"
AQUA_L = "#7FDDF2"
DEEP = "#0B6E99"
YEL = "#FFC93C"
YEL_D = "#E89B12"
WHITE = "#FFFFFF"
STEEL = "#B9CADB"
STEEL_L = "#E4ECF4"
PANEL = "#D7E3EE"
RED = "#E8505B"
OL = 10  # garis luar


def badge(cx, cy, r):
    rays = []
    for i in range(24):
        a0, a1 = math.radians(i * 15), math.radians(i * 15 + 7.5)
        rays.append(f"M{cx} {cy} L{cx + r * math.cos(a0):.1f} {cy + r * math.sin(a0):.1f} "
                    f"L{cx + r * math.cos(a1):.1f} {cy + r * math.sin(a1):.1f} Z")
    return f'''<circle cx="{cx}" cy="{cy}" r="{r + 16}" fill="{WHITE}" stroke="{NAVY}" stroke-width="{OL}"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="{AQUA}"/>
<clipPath id="bdg"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
<path d="{' '.join(rays)}" fill="{AQUA_L}" opacity=".45" clip-path="url(#bdg)"/>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{NAVY}" stroke-width="6"/>'''


def jempol(x, y, rot=0, flip=False):
    """Tangan sarung tangan putih, pose jempol. Titik (x, y) = pergelangan."""
    sx = -1 if flip else 1
    return f'''<g transform="translate({x} {y}) rotate({rot}) scale({sx} 1)" stroke="{NAVY}" stroke-width="{OL - 2}" stroke-linejoin="round" stroke-linecap="round">
  <rect x="-30" y="8" width="60" height="26" rx="11" fill="{WHITE}"/>
  <rect x="-36" y="-52" width="72" height="66" rx="24" fill="{WHITE}"/>
  <path d="M8 -36 H34 M8 -19 H36 M8 -2 H34" fill="none" stroke-width="6"/>
  <rect x="-32" y="-104" width="30" height="66" rx="15" fill="{WHITE}"/>
  <path d="M-26 -44 Q-12 -36 -4 -46" fill="none" stroke-width="5"/>
  <path d="M-27 -92 Q-22 -98 -14 -97" fill="none" stroke="{STEEL}" stroke-width="5"/>
</g>'''


def lengan(x1, y1, cx, cy, x2, y2):
    """Lengan selang fleksibel: garis navy lebar lalu isi abu-biru."""
    d = f"M{x1} {y1} Q{cx} {cy} {x2} {y2}"
    return (f'<path d="{d}" fill="none" stroke="{NAVY}" stroke-width="34" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{STEEL}" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{STEEL_L}" stroke-width="5" stroke-linecap="round" stroke-dasharray="2 14"/>')


def wajah(cx, cy):
    return f'''<g stroke-linecap="round">
  <path d="M{cx - 78} {cy - 50} Q{cx - 52} {cy - 66} {cx - 26} {cy - 52}" fill="none" stroke="{NAVY}" stroke-width="9"/>
  <path d="M{cx + 26} {cy - 52} Q{cx + 52} {cy - 66} {cx + 78} {cy - 50}" fill="none" stroke="{NAVY}" stroke-width="9"/>
  <ellipse cx="{cx - 50}" cy="{cy}" rx="27" ry="34" fill="{WHITE}" stroke="{NAVY}" stroke-width="7"/>
  <ellipse cx="{cx + 50}" cy="{cy}" rx="27" ry="34" fill="{WHITE}" stroke="{NAVY}" stroke-width="7"/>
  <circle cx="{cx - 42}" cy="{cy + 4}" r="17" fill="{NAVY}"/>
  <circle cx="{cx + 58}" cy="{cy + 4}" r="17" fill="{NAVY}"/>
  <circle cx="{cx - 36}" cy="{cy - 4}" r="6.5" fill="{WHITE}"/>
  <circle cx="{cx + 64}" cy="{cy - 4}" r="6.5" fill="{WHITE}"/>
  <circle cx="{cx - 47}" cy="{cy + 12}" r="3" fill="{WHITE}"/>
  <circle cx="{cx + 53}" cy="{cy + 12}" r="3" fill="{WHITE}"/>
  <ellipse cx="{cx - 92}" cy="{cy + 34}" rx="16" ry="10" fill="{RED}" opacity=".35"/>
  <ellipse cx="{cx + 92}" cy="{cy + 34}" rx="16" ry="10" fill="{RED}" opacity=".35"/>
  <path d="M{cx - 40} {cy + 38} Q{cx} {cy + 44} {cx + 40} {cy + 38} Q{cx + 34} {cy + 82} {cx} {cy + 84} Q{cx - 34} {cy + 82} {cx - 40} {cy + 38} Z"
        fill="{NAVY}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>
  <path d="M{cx - 18} {cy + 74} Q{cx} {cy + 60} {cx + 18} {cy + 74} Q{cx} {cy + 86} {cx - 18} {cy + 74} Z" fill="{RED}"/>
  <path d="M{cx - 30} {cy + 42} H{cx + 30} V{cy + 50} Q{cx} {cy + 54} {cx - 30} {cy + 50} Z" fill="{WHITE}"/>
</g>'''


def nama(cx, y, teks, size=96):
    t = f'x="{cx}" y="{y}" text-anchor="middle" font-family="Erica One" font-size="{size}"'
    return f'''<text {t} transform="translate(0 9)" fill="{NAVY}" stroke="{NAVY}" stroke-width="26" stroke-linejoin="round">{teks}</text>
<text {t} fill="{WHITE}" stroke="{WHITE}" stroke-width="26" stroke-linejoin="round">{teks}</text>
<text {t} fill="{YEL}" stroke="{NAVY}" stroke-width="10" stroke-linejoin="round" paint-order="stroke">{teks}</text>'''


def pita(cx, y, teks, w=470):
    h = 54
    x0, x1 = cx - w / 2, cx + w / 2
    return f'''<path d="M{x0 - 46} {y + 10} L{x0 + 6} {y + 10} L{x0 + 6} {y + h + 10} L{x0 - 46} {y + h + 10} L{x0 - 26} {y + h / 2 + 10} Z" fill="{DEEP}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>
<path d="M{x1 + 46} {y + 10} L{x1 - 6} {y + 10} L{x1 - 6} {y + h + 10} L{x1 + 46} {y + h + 10} L{x1 + 26} {y + h / 2 + 10} Z" fill="{DEEP}" stroke="{NAVY}" stroke-width="7" stroke-linejoin="round"/>
<rect x="{x0}" y="{y}" width="{w}" height="{h}" rx="6" fill="{AQUA}" stroke="{NAVY}" stroke-width="7"/>
<text x="{cx}" y="{y + 37}" text-anchor="middle" font-family="Outfit" font-weight="bold" font-size="30" fill="{NAVY}">{teks}</text>'''


def mesin_cuci():
    L, R, T, B = 262, 538, 128, 588  # depan
    dx, dy = 40, -22                  # kedalaman sisi kanan & atas
    door_cx, door_cy = 400, 478
    return f'''
<!-- bayangan lantai -->
<ellipse cx="420" cy="618" rx="190" ry="20" fill="{NAVY}" opacity=".25"/>
<!-- kaki -->
<rect x="{L + 26}" y="{B - 10}" width="50" height="34" rx="10" fill="{NAVY}"/>
<rect x="{R - 76}" y="{B - 10}" width="50" height="34" rx="10" fill="{NAVY}"/>
<!-- sisi atas & kanan (3D) -->
<path d="M{L + 30} {T} L{L + 30 + dx} {T + dy} L{R + dx - 6} {T + dy} Q{R + dx} {T + dy} {R + dx} {T + dy + 8} L{R} {T + 22} Z"
      fill="{STEEL_L}" stroke="{NAVY}" stroke-width="{OL}" stroke-linejoin="round"/>
<path d="M{R - 4} {T + 24} L{R + dx} {T + dy + 8} L{R + dx} {B + dy - 14} Q{R + dx} {B + dy - 6} {R + dx - 8} {B + dy - 2} L{R - 4} {B - 4} Z"
      fill="{STEEL}" stroke="{NAVY}" stroke-width="{OL}" stroke-linejoin="round"/>
<!-- badan depan -->
<rect x="{L}" y="{T}" width="{R - L}" height="{B - T}" rx="34" fill="{WHITE}" stroke="{NAVY}" stroke-width="{OL}"/>
<clipPath id="depan"><rect x="{L}" y="{T}" width="{R - L}" height="{B - T}" rx="34"/></clipPath>
<g clip-path="url(#depan)">
  <rect x="{L}" y="{T}" width="{R - L}" height="84" fill="{PANEL}"/>
  <rect x="{R - 40}" y="{T}" width="40" height="{B - T}" fill="{STEEL_L}"/>
  <rect x="{L}" y="{B - 34}" width="{R - L}" height="34" fill="{STEEL_L}"/>
</g>
<line x1="{L}" y1="{T + 84}" x2="{R}" y2="{T + 84}" stroke="{NAVY}" stroke-width="7"/>
<path d="M{L + 18} {T + 120} L{L + 18} {B - 60}" stroke="{WHITE}" stroke-width="0"/>
<!-- panel: laci deterjen, layar, tombol, kenop -->
<rect x="{L + 22}" y="{T + 20}" width="92" height="52" rx="9" fill="{WHITE}" stroke="{NAVY}" stroke-width="6"/>
<rect x="{L + 44}" y="{T + 52}" width="48" height="10" rx="5" fill="{STEEL}" stroke="{NAVY}" stroke-width="4"/>
<rect x="{L + 128}" y="{T + 26}" width="66" height="38" rx="7" fill="{NAVY}"/>
<text x="{L + 161}" y="{T + 54}" text-anchor="middle" font-family="Outfit" font-weight="bold" font-size="24" fill="{AQUA}">40°</text>
<circle cx="{L + 210}" cy="{T + 34}" r="7" fill="{AQUA}" stroke="{NAVY}" stroke-width="4"/>
<circle cx="{L + 210}" cy="{T + 58}" r="7" fill="{YEL}" stroke="{NAVY}" stroke-width="4"/>
<circle cx="{R - 46}" cy="{T + 47}" r="29" fill="{STEEL_L}" stroke="{NAVY}" stroke-width="7"/>
<circle cx="{R - 46}" cy="{T + 47}" r="17" fill="{WHITE}" stroke="{NAVY}" stroke-width="4"/>
<line x1="{R - 46}" y1="{T + 47}" x2="{R - 46}" y2="{T + 31}" stroke="{NAVY}" stroke-width="6" stroke-linecap="round"/>
<!-- wajah -->
{wajah(400, T + 148)}
<!-- pintu -->
<circle cx="{door_cx}" cy="{door_cy}" r="104" fill="{STEEL}" stroke="{NAVY}" stroke-width="{OL}"/>
<circle cx="{door_cx - 4}" cy="{door_cy - 4}" r="96" fill="none" stroke="{STEEL_L}" stroke-width="8"/>
<circle cx="{door_cx}" cy="{door_cy}" r="82" fill="#2B4C73" stroke="{NAVY}" stroke-width="6"/>
<clipPath id="kaca"><circle cx="{door_cx}" cy="{door_cy}" r="68"/></clipPath>
<circle cx="{door_cx}" cy="{door_cy}" r="68" fill="{AQUA}"/>
<g clip-path="url(#kaca)">
  <path d="M{door_cx - 70} {door_cy + 4} C{door_cx - 40} {door_cy - 22} {door_cx - 14} {door_cy - 18} {door_cx + 8} {door_cy + 2}
           C{door_cx + 30} {door_cy + 22} {door_cx + 52} {door_cy + 18} {door_cx + 72} {door_cy - 6} L{door_cx + 72} {door_cy + 72} L{door_cx - 72} {door_cy + 72} Z" fill="{DEEP}"/>
  <!-- baju & kaus kaki berputar -->
  <path d="M{door_cx - 44} {door_cy - 6} l14 -14 l12 8 l14 -2 l10 -12 l16 10 l-8 14 l-8 -4 l-2 26 l-34 0 l2 -24 l-8 6 Z"
        fill="{YEL}" stroke="{NAVY}" stroke-width="4" stroke-linejoin="round" transform="rotate(-18 {door_cx - 20} {door_cy})"/>
  <path d="M{door_cx + 22} {door_cy + 18} l10 -26 l14 4 l-6 18 q8 6 2 14 l-22 -2 Z" fill="{RED}" stroke="{NAVY}" stroke-width="4" stroke-linejoin="round"/>
  <circle cx="{door_cx - 30}" cy="{door_cy + 38}" r="8" fill="{WHITE}" opacity=".9"/>
  <circle cx="{door_cx + 6}" cy="{door_cy + 48}" r="5" fill="{WHITE}" opacity=".9"/>
  <circle cx="{door_cx + 46}" cy="{door_cy + 34}" r="10" fill="{WHITE}" opacity=".9"/>
</g>
<path d="M{door_cx - 52} {door_cy - 30} A60 60 0 0 1 {door_cx - 10} {door_cy - 58}" fill="none" stroke="{WHITE}" stroke-width="10" stroke-linecap="round" opacity=".85"/>
<circle cx="{door_cx}" cy="{door_cy}" r="68" fill="none" stroke="{NAVY}" stroke-width="5"/>
<rect x="{door_cx + 92}" y="{door_cy - 24}" width="18" height="48" rx="9" fill="{STEEL_L}" stroke="{NAVY}" stroke-width="6"/>
'''


W = H = 800
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
{badge(400, 372, 300)}
{lengan(266, 400, 196, 404, 176, 300)}
{lengan(534, 400, 604, 404, 624, 300)}
{mesin_cuci()}
{jempol(176, 300, rot=-8)}
{jempol(624, 300, rot=8, flip=True)}
{nama(400, 712, "AL-LAUNDRY")}
{pita(400, 728, "Cucian beres, wangi seharian")}
</svg>'''

open("maskot_mesin_cuci.svg", "w").write(svg)
cairosvg.svg2png(bytestring=svg.encode(), write_to="maskot_mesin_cuci.png", output_width=1600)
print("maskot_mesin_cuci.svg, maskot_mesin_cuci.png")
