"""Logo maskot mesin cuci Al-Laundry, gaya kartun dengan badge (versi 2).
Jalankan: python3 maskot_mesin_cuci.py  ->  maskot_mesin_cuci.svg / .png
"""
import cairosvg
from komponen import *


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
