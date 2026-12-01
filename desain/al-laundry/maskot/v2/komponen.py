"""Komponen bersama logo maskot Al-Laundry: warna, badge, tangan jempol, lengan, wajah, nama, pita."""
import math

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


