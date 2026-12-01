"""Tiga konsep logo datar Al-Laundry (simbol + nama), dipelajari dari referensi logo laundry.
Jalankan: python3 buat_logo.py  ->  logo_*.svg / .png, lembar_konsep.png, varian_hanger_a.png
"""
import cairosvg
from PIL import Image

NAVY, BLUE, AQUA, DEEP, GREEN, WHITE, STEEL = "#0B2545", "#1677C9", "#22C3E6", "#0B6E99", "#5DBB46", "#FFFFFF", "#9FB3C8"
TAGLINE = "Cucian beres, wangi seharian"


def kilau(x, y, s, c):
    return (f'<path transform="translate({x} {y}) scale({s})" '
            f'd="M0 -20 Q3 -3 20 0 Q3 3 0 20 Q-3 3 -20 0 Q-3 -3 0 -20 Z" fill="{c}"/>')


def nama(y, c_nama=NAVY, c_tag=BLUE, size=78):
    return (f'<text x="300" y="{y}" text-anchor="middle" font-family="Outfit" font-weight="bold" '
            f'font-size="{size}" fill="{c_nama}" letter-spacing="-1">Al-Laundry</text>'
            f'<text x="300" y="{y + 46}" text-anchor="middle" font-family="Outfit" font-size="27" '
            f'fill="{c_tag}">{TAGLINE}</text>')


# 1. Huruf A dari hanger
def simbol_hanger_a(c_a=BLUE, c_bar=AQUA, c_hook=NAVY, c_acc=GREEN, c_bub=AQUA):
    return f'''
<path d="M300 132 L300 104 C300 70 340 68 342 94 C343 108 332 114 322 110" fill="none" stroke="{c_hook}" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M216 306 L300 140 L384 306" fill="none" stroke="{c_a}" stroke-width="30" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M232 288 L368 288" stroke="{c_bar}" stroke-width="22" stroke-linecap="round"/>
<circle cx="372" cy="128" r="11" fill="none" stroke="{c_bub}" stroke-width="5"/>
<circle cx="394" cy="104" r="7" fill="none" stroke="{c_bub}" stroke-width="4"/>
<circle cx="386" cy="158" r="5" fill="{c_bub}"/>
{kilau(232, 150, 1.0, c_acc)}
{kilau(206, 196, 0.55, c_acc)}
'''


# 2. Drum dengan pusaran air
def simbol_drum():
    return f'''
<clipPath id="kaca"><circle cx="300" cy="200" r="92"/></clipPath>
<circle cx="300" cy="200" r="92" fill="{WHITE}"/>
<g clip-path="url(#kaca)">
  <path d="M200 206 C236 168 268 172 300 200 C332 228 364 230 400 192 L400 300 L200 300 Z" fill="{AQUA}"/>
  <path d="M200 236 C240 206 272 214 304 236 C336 258 366 256 400 230 L400 300 L200 300 Z" fill="{BLUE}"/>
</g>
<circle cx="300" cy="200" r="104" fill="none" stroke="{BLUE}" stroke-width="18"/>
<path d="M176 262 A134 134 0 0 0 362 330" fill="none" stroke="{GREEN}" stroke-width="16" stroke-linecap="round"/>
<path d="M424 148 A134 134 0 0 0 330 72" fill="none" stroke="{AQUA}" stroke-width="10" stroke-linecap="round"/>
<circle cx="266" cy="160" r="13" fill="{AQUA}"/>
<circle cx="296" cy="140" r="8" fill="{AQUA}"/>
<circle cx="322" cy="162" r="5" fill="{AQUA}"/>
'''


# 3. Tetes air berisi pintu mesin cuci
def simbol_tetes():
    drop = "M300 70 C300 70 206 176 206 230 C206 284 248 318 300 318 C352 318 394 284 394 230 C394 176 300 70 300 70 Z"
    return f'''
<ellipse cx="300" cy="338" rx="70" ry="8" fill="{NAVY}" opacity=".12"/>
<path d="{drop}" fill="{AQUA}"/>
<path d="M236 214 C238 182 262 150 282 126" fill="none" stroke="{WHITE}" stroke-width="9" stroke-linecap="round" opacity=".8"/>
<circle cx="300" cy="236" r="58" fill="{WHITE}"/>
<clipPath id="pintu"><circle cx="300" cy="236" r="44"/></clipPath>
<circle cx="300" cy="236" r="44" fill="{NAVY}"/>
<g clip-path="url(#pintu)">
  <path d="M252 240 C272 222 290 226 304 238 C318 250 336 250 350 234 L350 290 L252 290 Z" fill="{BLUE}"/>
  <circle cx="284" cy="216" r="7" fill="{WHITE}"/>
  <circle cx="300" cy="206" r="4" fill="{WHITE}"/>
</g>
<rect x="352" y="224" width="9" height="24" rx="4.5" fill="{NAVY}"/>
{kilau(358, 150, 0.8, GREEN)}
'''


def svg(body, w=600, h=560, bg=WHITE):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="{bg}"/>{body}</svg>')


def simpan(nama_file, s, width=1200):
    open(nama_file + ".svg", "w").write(s)
    cairosvg.svg2png(bytestring=s.encode(), write_to=nama_file + ".png", output_width=width)
    return Image.open(nama_file + ".png").convert("RGB")


konsep = {
    "logo_1_hanger_a": simbol_hanger_a() + nama(430),
    "logo_2_drum": simbol_drum() + nama(430),
    "logo_3_tetes": simbol_tetes() + nama(430),
}
tiles = [simpan(k, svg(v)) for k, v in konsep.items()]

# lembar perbandingan 3 konsep
pad = 50
w, h = tiles[0].size
sheet = Image.new("RGB", (3 * w + 4 * pad, h + 2 * pad), (232, 236, 241))
for i, t in enumerate(tiles):
    sheet.paste(t, (pad + i * (w + pad), pad))
sheet.save("lembar_konsep.png", optimize=True)

# varian konsep 1: horizontal, satu warna, latar gelap
horiz = (f'<g transform="translate(-140 10) scale(.82)">{simbol_hanger_a()}</g>'
         f'<text x="250" y="196" font-family="Outfit" font-weight="bold" font-size="92" fill="{NAVY}" letter-spacing="-1">Al-Laundry</text>'
         f'<text x="254" y="244" font-family="Outfit" font-size="30" fill="{BLUE}">{TAGLINE}</text>')
v1 = simpan("logo_1_horizontal", svg(horiz, 820, 320), 1640)
mono = simbol_hanger_a(NAVY, NAVY, NAVY, NAVY, NAVY) + nama(430, NAVY, NAVY)
v2 = simpan("logo_1_satu_warna", svg(mono), 1200)
dark = simbol_hanger_a(AQUA, WHITE, WHITE, GREEN, AQUA) + nama(430, WHITE, AQUA)
v3 = simpan("logo_1_latar_gelap", svg(dark, bg=NAVY), 1200)

row_h = v2.size[1]
v1s = v1.resize((int(v1.size[0] * row_h / v1.size[1]), row_h))
var = Image.new("RGB", (v1s.size[0] + v2.size[0] + v3.size[0] + 4 * pad, row_h + 2 * pad), (232, 236, 241))
x = pad
for im in (v1s, v2, v3):
    var.paste(im, (x, pad))
    x += im.size[0] + pad
var.save("varian_hanger_a.png", optimize=True)
print("selesai")
