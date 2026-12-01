"""Tiga contoh logo maskot Al-Laundry (vektor). Jalankan: python3 buat_maskot.py
Hasil: maskot_*.svg, maskot_*.png dan lembar_maskot.png
"""
import cairosvg
from PIL import Image

NAVY, AQUA, DEEP, WHITE, FILM, CHEEK = "#0B2545", "#22C3E6", "#0B6E99", "#FFFFFF", "#E3F6FB", "#8EE3F5"
S = 10  # tebal garis luar


def wajah(cx, cy, gap=30):
    return f'''<ellipse cx="{cx - gap}" cy="{cy}" rx="9" ry="12" fill="{NAVY}"/>
<ellipse cx="{cx + gap}" cy="{cy}" rx="9" ry="12" fill="{NAVY}"/>
<circle cx="{cx - gap + 3}" cy="{cy - 4}" r="3" fill="{WHITE}"/>
<circle cx="{cx + gap + 3}" cy="{cy - 4}" r="3" fill="{WHITE}"/>
<ellipse cx="{cx - gap - 14}" cy="{cy + 20}" rx="9" ry="6" fill="{CHEEK}"/>
<ellipse cx="{cx + gap + 14}" cy="{cy + 20}" rx="9" ry="6" fill="{CHEEK}"/>
<path d="M{cx - 14} {cy + 16} Q{cx} {cy + 32} {cx + 14} {cy + 16}" fill="none" stroke="{NAVY}" stroke-width="6" stroke-linecap="round"/>'''


def nama(y=440):
    return (f'<text x="200" y="{y}" text-anchor="middle" font-family="Outfit" font-weight="bold" '
            f'font-size="54" fill="{NAVY}">Al-Laundry</text>')


# A. Si Bungkus: bungkusan laundry kiloan, baju terlipat dalam plastik yang diikat
bungkus = f'''
<!-- kaki -->
<ellipse cx="160" cy="378" rx="26" ry="13" fill="{NAVY}"/>
<ellipse cx="240" cy="378" rx="26" ry="13" fill="{NAVY}"/>
<!-- tumpukan baju terlipat -->
<rect x="112" y="186" width="176" height="80" rx="14" fill="{WHITE}"/>
<path d="M176 186 L200 214 L224 186" fill="none" stroke="{CHEEK}" stroke-width="7" stroke-linejoin="round"/>
<rect x="108" y="268" width="184" height="44" rx="12" fill="{AQUA}"/>
<rect x="104" y="314" width="192" height="44" rx="12" fill="{DEEP}"/>
<line x1="124" y1="290" x2="276" y2="290" stroke="{WHITE}" stroke-width="4" stroke-dasharray="14 10" opacity=".7"/>
<!-- plastik -->
<path d="M150 150 C120 156 96 168 94 200 L90 340 C90 362 104 368 124 368 L276 368 C296 368 310 362 310 340
         L306 200 C304 168 280 156 250 150 C236 146 224 158 200 158 C176 158 164 146 150 150 Z"
      fill="{FILM}" fill-opacity=".35" stroke="{NAVY}" stroke-width="{S}" stroke-linejoin="round"/>
<path d="M118 206 L114 300" stroke="{WHITE}" stroke-width="9" stroke-linecap="round" opacity=".9"/>
<!-- ikatan plastik di atas -->
<path d="M196 150 C170 120 128 104 120 76 C150 70 182 98 198 136 Z" fill="{FILM}" stroke="{NAVY}" stroke-width="{S - 2}" stroke-linejoin="round"/>
<path d="M204 150 C230 120 272 104 280 76 C250 70 218 98 202 136 Z" fill="{FILM}" stroke="{NAVY}" stroke-width="{S - 2}" stroke-linejoin="round"/>
<ellipse cx="200" cy="148" rx="20" ry="14" fill="{AQUA}" stroke="{NAVY}" stroke-width="{S - 2}"/>
<!-- tangan: kiri melambai, kanan memegang nota -->
<path d="M92 262 Q62 248 58 206" fill="none" stroke="{NAVY}" stroke-width="{S + 6}" stroke-linecap="round"/>
<circle cx="58" cy="198" r="15" fill="{WHITE}" stroke="{NAVY}" stroke-width="{S - 2}"/>
<path d="M308 276 Q336 292 344 318" fill="none" stroke="{NAVY}" stroke-width="{S + 6}" stroke-linecap="round"/>
<g transform="rotate(12 352 300)">
  <rect x="330" y="262" width="46" height="62" rx="5" fill="{WHITE}" stroke="{NAVY}" stroke-width="6"/>
  <line x1="340" y1="280" x2="366" y2="280" stroke="{DEEP}" stroke-width="5" stroke-linecap="round"/>
  <line x1="340" y1="294" x2="366" y2="294" stroke="{DEEP}" stroke-width="5" stroke-linecap="round"/>
  <line x1="340" y1="308" x2="356" y2="308" stroke="{AQUA}" stroke-width="5" stroke-linecap="round"/>
</g>
<circle cx="344" cy="320" r="15" fill="{WHITE}" stroke="{NAVY}" stroke-width="{S - 2}"/>
{wajah(200, 228)}
'''

# B. Si Jepit: jepitan jemuran
jepit = f'''
<!-- tali jemuran -->
<path d="M20 120 Q200 150 380 120" fill="none" stroke="{DEEP}" stroke-width="6" stroke-linecap="round"/>
<!-- tangan memegang handuk kecil -->
<path d="M140 250 Q96 262 84 300" fill="none" stroke="{NAVY}" stroke-width="{S + 6}" stroke-linecap="round"/>
<path d="M260 250 Q306 236 318 196" fill="none" stroke="{NAVY}" stroke-width="{S + 6}" stroke-linecap="round"/>
<circle cx="318" cy="188" r="15" fill="{WHITE}" stroke="{NAVY}" stroke-width="{S - 2}"/>
<path d="M62 304 C62 290 106 290 106 304 L110 366 Q99 374 88 366 Q77 374 66 366 Q60 362 58 356 Z" fill="{WHITE}" stroke="{NAVY}" stroke-width="{S - 2}" stroke-linejoin="round"/>
<line x1="62" y1="340" x2="108" y2="340" stroke="{AQUA}" stroke-width="7"/>
<line x1="62" y1="352" x2="108" y2="352" stroke="{AQUA}" stroke-width="4"/>
<circle cx="84" cy="302" r="15" fill="{WHITE}" stroke="{NAVY}" stroke-width="{S - 2}"/>
<!-- dua bilah jepitan -->
<path d="M196 112 L150 112 C138 112 132 120 132 132 L132 300 C132 330 150 360 168 384 L196 384 Z"
      fill="{AQUA}" stroke="{NAVY}" stroke-width="{S}" stroke-linejoin="round"/>
<path d="M204 112 L250 112 C262 112 268 120 268 132 L268 300 C268 330 250 360 232 384 L204 384 Z"
      fill="{AQUA}" stroke="{NAVY}" stroke-width="{S}" stroke-linejoin="round"/>
<path d="M150 130 L150 290" stroke="{WHITE}" stroke-width="8" stroke-linecap="round" opacity=".8"/>
<!-- per besi -->
<rect x="122" y="262" width="156" height="34" rx="17" fill="{WHITE}" stroke="{NAVY}" stroke-width="{S}"/>
<line x1="152" y1="266" x2="146" y2="292" stroke="{DEEP}" stroke-width="6" stroke-linecap="round"/>
<line x1="176" y1="266" x2="170" y2="292" stroke="{DEEP}" stroke-width="6" stroke-linecap="round"/>
<line x1="200" y1="266" x2="194" y2="292" stroke="{DEEP}" stroke-width="6" stroke-linecap="round"/>
<line x1="224" y1="266" x2="218" y2="292" stroke="{DEEP}" stroke-width="6" stroke-linecap="round"/>
<line x1="248" y1="266" x2="242" y2="292" stroke="{DEEP}" stroke-width="6" stroke-linecap="round"/>
{wajah(200, 182, gap=34)}
'''

# C. Pilihan aman: mesin cuci berwajah
mesin = f'''
<ellipse cx="150" cy="384" rx="26" ry="12" fill="{NAVY}"/>
<ellipse cx="250" cy="384" rx="26" ry="12" fill="{NAVY}"/>
<path d="M100 250 Q60 232 58 190" fill="none" stroke="{NAVY}" stroke-width="{S + 6}" stroke-linecap="round"/>
<circle cx="58" cy="182" r="15" fill="{WHITE}" stroke="{NAVY}" stroke-width="{S - 2}"/>
<path d="M300 250 Q340 268 342 308" fill="none" stroke="{NAVY}" stroke-width="{S + 6}" stroke-linecap="round"/>
<circle cx="342" cy="316" r="15" fill="{WHITE}" stroke="{NAVY}" stroke-width="{S - 2}"/>
<rect x="100" y="90" width="200" height="290" rx="34" fill="{WHITE}" stroke="{NAVY}" stroke-width="{S}"/>
<line x1="100" y1="176" x2="300" y2="176" stroke="{NAVY}" stroke-width="6"/>
<circle cx="270" cy="133" r="11" fill="{AQUA}"/>
{wajah(176, 128, gap=26)}
<circle cx="200" cy="282" r="74" fill="{NAVY}"/>
<clipPath id="kaca"><circle cx="200" cy="282" r="58"/></clipPath>
<circle cx="200" cy="282" r="58" fill="{AQUA}"/>
<path d="M136 290 C160 262 184 266 204 284 C224 302 248 300 268 278 L268 360 L136 360 Z" fill="{DEEP}" clip-path="url(#kaca)"/>
<circle cx="180" cy="256" r="11" fill="{WHITE}"/>
<circle cx="204" cy="244" r="6" fill="{WHITE}"/>
'''

MASKOT = {"a_si_bungkus": bungkus, "b_si_jepit": jepit, "c_mesin_cuci": mesin}

tiles = []
for key, body in MASKOT.items():
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 470" width="400" height="470">{body}{nama()}</svg>'
    open(f"maskot_{key}.svg", "w").write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=f"maskot_{key}.png", output_width=1200, background_color=WHITE)
    tiles.append(Image.open(f"maskot_{key}.png").convert("RGB"))

pad = 60
w, h = tiles[0].size
sheet = Image.new("RGB", (3 * w + 4 * pad, h + 2 * pad), (226, 230, 236))
for i, t in enumerate(tiles):
    sheet.paste(t, (pad + i * (w + pad), pad))
sheet.save("lembar_maskot.png", optimize=True)
print("selesai:", ", ".join(f"maskot_{k}" for k in MASKOT), "+ lembar_maskot.png")
