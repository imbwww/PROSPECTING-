"""Logo modern Riska Laundry: dua arah yang berbeda jenis.
A. Wordmark "riska" bergradasi; titik huruf i diganti gelembung naik.
B. Ikon mesin cuci gaya app-icon (gradasi, pusaran air) + nama.
Jalankan: python3 buat_logo.py
"""
import cairosvg
from fontTools.ttLib import TTFont
from PIL import Image

FONTDIR = "/home/user/PROSPECTING-/.claude/skills/canvas-design/canvas-fonts"
BOLD = TTFont(f"{FONTDIR}/BricolageGrotesque-Bold.ttf")
REG = TTFont(f"{FONTDIR}/BricolageGrotesque-Regular.ttf")

BLUE, CYAN, NAVY, CORAL, WHITE = "#2B59FF", "#19D3E6", "#0B1F4A", "#FF5C5C", "#FFFFFF"
GRAD = f'''<linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="{BLUE}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>'''


def lebar(teks, font, size):
    cm, hm = font.getBestCmap(), font["hmtx"]
    return sum(hm[cm[ord(c)]][0] for c in teks) / font["head"].unitsPerEm * size


# ---------- A. wordmark ----------
def wordmark(c_text="url(#g)", c_sub=NAVY, c_acc=CORAL):
    S, x0, base = 280, 150, 330
    x_i = x0 + (lebar("r", BOLD, S) + lebar("ı", BOLD, S) / 2)
    w_riska = lebar("rıska", BOLD, S)
    w_sub = lebar("laundry", REG, 92)
    x_end = x0 + w_riska - 8
    return f'''
<text x="{x0}" y="{base}" font-family="Bricolage Grotesque" font-weight="bold" font-size="{S}" fill="{c_text}" letter-spacing="-6">rıska</text>
<circle cx="{x_i - 16:.1f}" cy="{base - 0.67 * S:.1f}" r="{0.068 * S:.1f}" fill="{c_acc}"/>
<circle cx="{x_i + 14:.1f}" cy="{base - 0.67 * S - 46:.1f}" r="12" fill="none" stroke="{c_acc}" stroke-width="6"/>
<circle cx="{x_i - 6:.1f}" cy="{base - 0.67 * S - 80:.1f}" r="7" fill="{c_acc}"/>
<path d="M{x0 + 10} 412 C{x0 + 60} 386 {x0 + 100} 386 {x0 + 150} 412 S{x0 + 240} 438 {x0 + 290} 412"
      fill="none" stroke="{c_acc}" stroke-width="12" stroke-linecap="round"/>
<text x="{x_end:.1f}" y="440" text-anchor="end" font-family="Bricolage Grotesque" font-size="92" fill="{c_sub}" letter-spacing="-1">laundry</text>
'''


# ---------- B. ikon + nama ----------
def ikon(x, y, s=1.0, body="url(#g)", door_in=NAVY, swirl1=CYAN, swirl2=WHITE):
    return f'''<g transform="translate({x} {y}) scale({s})">
  <rect x="0" y="0" width="250" height="272" rx="62" fill="{body}"/>
  <circle cx="46" cy="44" r="11" fill="{WHITE}"/>
  <circle cx="80" cy="44" r="11" fill="{WHITE}" opacity=".6"/>
  <path d="M118 44 H204" stroke="{WHITE}" stroke-width="12" stroke-linecap="round" opacity=".45"/>
  <circle cx="125" cy="164" r="86" fill="{WHITE}"/>
  <circle cx="125" cy="164" r="68" fill="{door_in}"/>
  <clipPath id="air"><circle cx="125" cy="164" r="68"/></clipPath>
  <g clip-path="url(#air)">
    <path d="M50 168 C78 146 102 148 126 166 C150 184 174 184 200 160 L200 240 L50 240 Z" fill="{swirl1}"/>
    <path d="M50 196 C80 178 104 184 128 198 C152 212 176 210 200 192 L200 240 L50 240 Z" fill="{swirl2}" opacity=".35"/>
  </g>
  <circle cx="104" cy="132" r="9" fill="{swirl2}"/>
  <circle cx="128" cy="118" r="5" fill="{swirl2}"/>
</g>'''


def lockup(c_nama=NAVY, c_sub=CORAL, **kw):
    return (ikon(70, 74, **kw) +
            f'<text x="372" y="236" font-family="Bricolage Grotesque" font-weight="bold" font-size="176" fill="{c_nama}" letter-spacing="-5">Riska</text>'
            f'<text x="378" y="320" font-family="Bricolage Grotesque" font-size="76" fill="{c_sub}" letter-spacing="-1">laundry</text>')


def svg(body, w, h, bg=WHITE):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs>{GRAD}</defs><rect width="{w}" height="{h}" fill="{bg}"/>{body}</svg>')


def simpan(nama, s, width):
    open(nama + ".svg", "w").write(s)
    cairosvg.svg2png(bytestring=s.encode(), write_to=nama + ".png", output_width=width)
    return Image.open(nama + ".png").convert("RGB")


a1 = simpan("A_wordmark", svg(wordmark(), 1000, 520), 2000)
a2 = simpan("A_wordmark_latar_warna", svg(wordmark(WHITE, WHITE, CORAL), 1000, 520, "url(#g)"), 2000)
b1 = simpan("B_ikon_nama", svg(lockup(), 1060, 420), 2120)
b2 = simpan("B_ikon_nama_latar_gelap", svg(lockup(WHITE, CYAN), 1060, 420, NAVY), 2120)
b3 = simpan("B_ikon_saja", svg(ikon(25, 14, 1.0), 300, 300, "#00000000"), 1200)

# lembar presentasi
pad = 60
rows = [(a1, a2), (b1.resize((2000, int(2000 * 420 / 1060))), b2.resize((2000, int(2000 * 420 / 1060))))]
H = sum(max(r[0].size[1], r[1].size[1]) for r in rows) + pad * 3
sheet = Image.new("RGB", (4000 + pad * 3, H), (236, 239, 244))
y = pad
for left, right in rows:
    sheet.paste(left, (pad, y))
    sheet.paste(right, (pad * 2 + 2000, y))
    y += left.size[1] + pad
sheet.save("lembar_logo_modern.png", optimize=True)
print("selesai")
