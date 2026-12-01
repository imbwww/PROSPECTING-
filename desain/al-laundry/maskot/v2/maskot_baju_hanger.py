"""Logo maskot kaos bersih yang tergantung di hanger, gaya kartun dengan badge.
Jalankan: python3 maskot_baju_hanger.py  ->  maskot_baju_hanger.svg / .png
"""
import cairosvg
from komponen import *
from maskot_hanger import kilau

KAOS = ("M340 236 L310 246 L206 290 L236 362 L278 342 L272 590 Q400 604 528 590 "
        "L522 342 L564 362 L594 290 L490 246 L460 236 Q400 290 340 236 Z")
HOOK = "M400 256 L400 196 C400 138 466 134 470 178 C472 202 452 212 436 204"


def baju_hanger():
    return f'''
<!-- bagian dalam kerah (punggung kaos) -->
<path d="M332 238 Q400 214 468 238 Q400 296 332 238 Z" fill="{STEEL}" stroke="{NAVY}" stroke-width="{OL}" stroke-linejoin="round"/>
<!-- kait hanger -->
<path d="{HOOK}" fill="none" stroke="{NAVY}" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/>
<path d="{HOOK}" fill="none" stroke="{STEEL}" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M394 232 L394 196 C394 170 408 156 424 152" fill="none" stroke="{WHITE}" stroke-width="5" stroke-linecap="round"/>
<!-- bahu hanger yang mengintip di balik kerah -->
<path d="M352 244 L400 226 L448 244" fill="none" stroke="{NAVY}" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M352 244 L400 226 L448 244" fill="none" stroke="{YEL}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>
<!-- kaos -->
<path d="{KAOS}" fill="{WHITE}" stroke="{NAVY}" stroke-width="{OL}" stroke-linejoin="round"/>
<clipPath id="kaos"><path d="{KAOS}"/></clipPath>
<g clip-path="url(#kaos)">
  <path d="M470 300 L540 300 L540 600 L486 600 Q500 450 470 300 Z" fill="{STEEL_L}"/>
  <path d="M560 280 L620 280 L620 380 L566 368 Z" fill="{STEEL_L}"/>
  <path d="M272 556 Q400 572 528 556" fill="none" stroke="{AQUA}" stroke-width="14"/>
  <path d="M272 576 Q400 590 528 576" fill="none" stroke="{AQUA}" stroke-width="6"/>
  <path d="M218 284 L248 356" stroke="{AQUA}" stroke-width="14"/>
  <path d="M582 284 L552 356" stroke="{AQUA}" stroke-width="14"/>
</g>
<path d="{KAOS}" fill="none" stroke="{NAVY}" stroke-width="{OL}" stroke-linejoin="round"/>
<!-- lipatan ketiak -->
<path d="M282 352 Q296 372 290 396" fill="none" stroke="{NAVY}" stroke-width="5" stroke-linecap="round"/>
<path d="M518 352 Q504 372 510 396" fill="none" stroke="{NAVY}" stroke-width="5" stroke-linecap="round"/>
<!-- kerah rib -->
<path d="M340 236 Q400 290 460 236" fill="none" stroke="{NAVY}" stroke-width="28" stroke-linecap="round"/>
<path d="M340 236 Q400 290 460 236" fill="none" stroke="{AQUA}" stroke-width="14" stroke-linecap="round"/>
<!-- kilap kain -->
<path d="M296 420 L294 520" stroke="{STEEL_L}" stroke-width="10" stroke-linecap="round"/>
<g transform="translate(400 410) scale(.86) translate(-400 -410)">{wajah(400, 410)}</g>
'''


W = H = 800
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
{badge(400, 372, 300)}
{kilau(250, 170, 1.0)}
{kilau(560, 186, 0.7)}
{kilau(610, 520, 0.65)}
{baju_hanger()}
{jempol(200, 322, rot=-14)}
{jempol(600, 322, rot=14, flip=True)}
{nama(400, 712, "AL-LAUNDRY")}
{pita(400, 728, "Cucian beres, wangi seharian")}
</svg>'''

if __name__ == "__main__":
    open("maskot_baju_hanger.svg", "w").write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to="maskot_baju_hanger.png", output_width=1600)
    print("maskot_baju_hanger.svg, maskot_baju_hanger.png")
