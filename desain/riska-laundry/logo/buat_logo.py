"""Tiga konsep logo datar Riska Laundry (simbol + nama).
Jalankan: python3 buat_logo.py  ->  logo_*.svg / .png, lembar_konsep.png, varian_*.png
Tagline masih contoh: ganti TAGLINE sebelum dipakai.
"""
import cairosvg
from PIL import Image

NAVY, BLUE, AQUA, DEEP, ORANGE, WHITE = "#0B2545", "#1677C9", "#22C3E6", "#0B6E99", "#F7931E", "#FFFFFF"
TAGLINE = "Cuci bersih, wangi, rapi"


def kilau(x, y, s, c):
    return (f'<path transform="translate({x} {y}) scale({s})" '
            f'd="M0 -20 Q3 -3 20 0 Q3 3 0 20 Q-3 3 -20 0 Q-3 -3 0 -20 Z" fill="{c}"/>')


def nama(y, c_nama=NAVY, c_sub=ORANGE, c_tag=BLUE):
    return (f'<text x="300" y="{y}" text-anchor="middle" font-family="Outfit" font-weight="bold" '
            f'font-size="96" fill="{c_nama}" letter-spacing="-1">Riska</text>'
            f'<text x="300" y="{y + 40}" text-anchor="middle" font-family="Outfit" font-weight="bold" '
            f'font-size="30" fill="{c_sub}" letter-spacing="9">LAUNDRY</text>'
            f'<text x="300" y="{y + 80}" text-anchor="middle" font-family="Outfit" font-size="25" '
            f'fill="{c_tag}">{TAGLINE}</text>')


# 1. Huruf R: lengkung R = pintu mesin cuci, kaki R = cipratan
def simbol_r(c_stem=BLUE, c_ring=BLUE, c_leg=ORANGE, c_w1=AQUA, c_w2=DEEP, c_in=WHITE, c_bub=WHITE):
    return f'''
<rect x="214" y="100" width="34" height="214" rx="17" fill="{c_stem}"/>
<circle cx="306" cy="168" r="70" fill="{c_in}"/>
<clipPath id="kaca"><circle cx="306" cy="168" r="52"/></clipPath>
<g clip-path="url(#kaca)">
  <path d="M250 170 C272 150 292 152 310 168 C328 184 348 184 362 164 L362 230 L250 230 Z" fill="{c_w1}"/>
  <path d="M250 190 C274 174 294 180 312 194 C330 208 348 206 362 190 L362 230 L250 230 Z" fill="{c_w2}"/>
  <circle cx="286" cy="146" r="8" fill="{c_bub}"/>
  <circle cx="306" cy="134" r="5" fill="{c_bub}"/>
</g>
<circle cx="306" cy="168" r="60" fill="none" stroke="{c_ring}" stroke-width="22"/>
<path d="M300 236 C320 262 346 290 384 312" fill="none" stroke="{c_leg}" stroke-width="30" stroke-linecap="round"/>
<circle cx="402" cy="276" r="9" fill="{c_leg}"/>
<circle cx="414" cy="250" r="6" fill="{c_leg}"/>
'''


# 2. Tetes air yang ujungnya melengkung jadi kait hanger, berisi kaos
def simbol_tetes_hanger():
    drop = "M300 118 C300 118 214 206 214 252 C214 300 252 328 300 328 C348 328 386 300 386 252 C386 206 300 118 300 118 Z"
    kaos = ("M276 214 L258 222 L240 244 L254 256 L264 248 L264 292 L336 292 L336 248 L346 256 L360 244 "
            "L342 222 L324 214 Q300 232 276 214 Z")
    return f'''
<path d="M300 122 L300 92 C300 58 340 56 342 82 C343 96 332 102 322 98" fill="none" stroke="{NAVY}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>
<path d="{drop}" fill="{BLUE}"/>
<path d="M226 228 C228 208 242 188 258 172" fill="none" stroke="{AQUA}" stroke-width="9" stroke-linecap="round"/>
<path d="{kaos}" fill="{WHITE}" stroke="{WHITE}" stroke-width="6" stroke-linejoin="round"/>
<path d="M264 270 L336 270" stroke="{AQUA}" stroke-width="7"/>
{kilau(404, 168, 0.9, ORANGE)}
<circle cx="214" cy="178" r="10" fill="none" stroke="{AQUA}" stroke-width="5"/>
<circle cx="196" cy="206" r="6" fill="{AQUA}"/>
'''


# 3. Monogram R dalam lingkaran air dengan busur putar
def simbol_monogram():
    return f'''
<clipPath id="bulat"><circle cx="300" cy="210" r="100"/></clipPath>
<circle cx="300" cy="210" r="100" fill="{AQUA}"/>
<g clip-path="url(#bulat)">
  <path d="M190 232 C230 202 262 208 298 230 C334 252 368 250 410 222 L410 320 L190 320 Z" fill="{BLUE}"/>
  <path d="M190 268 C232 244 266 252 300 270 C334 288 370 284 410 262 L410 320 L190 320 Z" fill="{DEEP}"/>
</g>
<text x="300" y="250" text-anchor="middle" font-family="Outfit" font-weight="bold" font-size="130" fill="{WHITE}">R</text>
<path d="M172 176 A132 132 0 0 1 336 82" fill="none" stroke="{ORANGE}" stroke-width="14" stroke-linecap="round"/>
<path d="M432 236 A132 132 0 0 1 300 342" fill="none" stroke="{BLUE}" stroke-width="10" stroke-linecap="round"/>
<circle cx="356" cy="86" r="8" fill="{ORANGE}"/>
'''


def svg(body, w=600, h=600, bg=WHITE):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="{bg}"/>{body}</svg>')


def simpan(nama_file, s, width=1200):
    open(nama_file + ".svg", "w").write(s)
    cairosvg.svg2png(bytestring=s.encode(), write_to=nama_file + ".png", output_width=width)
    return Image.open(nama_file + ".png").convert("RGB")


konsep = {
    "logo_1_huruf_r": simbol_r() + nama(440),
    "logo_2_tetes_hanger": simbol_tetes_hanger() + nama(440),
    "logo_3_monogram": simbol_monogram() + nama(440),
}
tiles = [simpan(k, svg(v)) for k, v in konsep.items()]

pad = 50
w, h = tiles[0].size
sheet = Image.new("RGB", (3 * w + 4 * pad, h + 2 * pad), (232, 236, 241))
for i, t in enumerate(tiles):
    sheet.paste(t, (pad + i * (w + pad), pad))
sheet.save("lembar_konsep.png", optimize=True)

# varian konsep 1: horizontal, satu warna, latar gelap
horiz = (f'<g transform="translate(-150 -10) scale(.8)">{simbol_r()}</g>'
         f'<text x="250" y="176" font-family="Outfit" font-weight="bold" font-size="104" fill="{NAVY}" letter-spacing="-1">Riska</text>'
         f'<text x="254" y="222" font-family="Outfit" font-weight="bold" font-size="34" fill="{ORANGE}" letter-spacing="10">LAUNDRY</text>'
         f'<text x="254" y="262" font-family="Outfit" font-size="26" fill="{BLUE}">{TAGLINE}</text>')
v1 = simpan("logo_1_horizontal", svg(horiz, 720, 300), 1440)
mono = simbol_r(NAVY, NAVY, NAVY, WHITE, NAVY, WHITE, NAVY) + nama(440, NAVY, NAVY, NAVY)
v2 = simpan("logo_1_satu_warna", svg(mono), 1200)
dark = simbol_r(AQUA, AQUA, ORANGE, AQUA, BLUE, NAVY, WHITE) + nama(440, WHITE, ORANGE, AQUA)
v3 = simpan("logo_1_latar_gelap", svg(dark, bg=NAVY), 1200)

row_h = v2.size[1]
v1s = v1.resize((int(v1.size[0] * row_h / v1.size[1]), row_h))
var = Image.new("RGB", (v1s.size[0] + v2.size[0] + v3.size[0] + 4 * pad, row_h + 2 * pad), (232, 236, 241))
x = pad
for im in (v1s, v2, v3):
    var.paste(im, (x, pad))
    x += im.size[0] + pad
var.save("varian_huruf_r.png", optimize=True)
print("selesai")
