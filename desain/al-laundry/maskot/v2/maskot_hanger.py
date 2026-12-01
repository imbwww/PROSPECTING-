"""Logo maskot hanger (gantungan baju) Al-Laundry, gaya kartun dengan badge.
Jalankan: python3 maskot_hanger.py  ->  maskot_hanger.svg / .png
"""
import cairosvg
from komponen import *


def kilau(x, y, s=1.0):
    """Bintang kilau kecil: tanda bersih."""
    return (f'<path transform="translate({x} {y}) scale({s})" d="M0 -26 Q4 -4 26 0 Q4 4 0 26 Q-4 4 -26 0 Q-4 -4 0 -26 Z" '
            f'fill="{YEL}" stroke="{NAVY}" stroke-width="5" stroke-linejoin="round"/>')


def hanger():
    tri = "M150 470 L400 250 L650 470 Z"
    hook = "M400 228 L400 180 C400 122 466 118 470 162 C472 186 452 196 436 188"
    return f'''
<!-- kait besi -->
<path d="{hook}" fill="none" stroke="{NAVY}" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/>
<path d="{hook}" fill="none" stroke="{STEEL}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M394 208 L394 180 C394 154 408 140 424 136" fill="none" stroke="{WHITE}" stroke-width="5" stroke-linecap="round"/>
<!-- handuk tersampir di batang bawah: bagian belakang -->
<path d="M338 470 L462 470 L466 572 L334 572 Z" fill="{STEEL_L}" stroke="{NAVY}" stroke-width="{OL}" stroke-linejoin="round"/>
<!-- rangka hanger plastik -->
<path d="{tri}" fill="none" stroke="{NAVY}" stroke-width="62" stroke-linejoin="round"/>
<path d="{tri}" fill="none" stroke="{YEL}" stroke-width="42" stroke-linejoin="round"/>
<path d="M172 458 L400 256 L628 458" fill="none" stroke="{YEL_D}" stroke-width="10" stroke-linejoin="round" transform="translate(0 14)" opacity=".55"/>
<path d="M186 448 L300 348" fill="none" stroke="{WHITE}" stroke-width="8" stroke-linecap="round" opacity=".9"/>
<path d="M206 470 L290 470" fill="none" stroke="{WHITE}" stroke-width="8" stroke-linecap="round" opacity=".9"/>
<!-- takik bahu (lekukan untuk tali baju) -->
<circle cx="237" cy="393" r="9" fill="{NAVY}"/>
<circle cx="563" cy="393" r="9" fill="{NAVY}"/>
<!-- handuk: bagian depan -->
<path d="M334 476 Q400 492 466 476 L472 598 Q455 610 438 598 Q419 610 400 598 Q381 610 362 598 Q345 610 328 598 Z"
      fill="{WHITE}" stroke="{NAVY}" stroke-width="{OL}" stroke-linejoin="round"/>
<path d="M331 562 Q400 576 469 562" fill="none" stroke="{AQUA}" stroke-width="10"/>
<path d="M330 580 Q400 594 470 580" fill="none" stroke="{AQUA}" stroke-width="5"/>
<path d="M350 498 L348 548" stroke="{STEEL_L}" stroke-width="8" stroke-linecap="round"/>
<!-- pelat tengah tempat wajah -->
<ellipse cx="400" cy="300" rx="98" ry="80" fill="{YEL}" stroke="{NAVY}" stroke-width="{OL}"/>
<path d="M316 328 A94 76 0 0 0 484 328" fill="none" stroke="{YEL_D}" stroke-width="12" opacity=".5"/>
<path d="M330 262 A86 70 0 0 1 382 230" fill="none" stroke="{WHITE}" stroke-width="9" stroke-linecap="round" opacity=".9"/>
<g transform="translate(400 300) scale(.78) translate(-400 -300)">{wajah(400, 300)}</g>
'''


W = H = 800
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
{badge(400, 372, 300)}
{kilau(236, 196, 1.0)}
{kilau(586, 186, 0.75)}
{kilau(592, 566, 0.6)}
{lengan(164, 456, 100, 440, 106, 334)}
{lengan(636, 456, 700, 440, 694, 334)}
{hanger()}
{jempol(106, 334, rot=-6)}
{jempol(694, 334, rot=6, flip=True)}
{nama(400, 712, "AL-LAUNDRY")}
{pita(400, 728, "Cucian beres, wangi seharian")}
</svg>'''

if __name__ == "__main__":
    open("maskot_hanger.svg", "w").write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to="maskot_hanger.png", output_width=1600)
    print("maskot_hanger.svg, maskot_hanger.png")
