"""Banner promo Al-Laundry, 3 x 1 m. Satuan kanvas = milimeter.

Jalankan: python3 buat_banner.py  ->  banner.svg, banner.pdf (ukuran asli), banner_preview.png
Teks promo, nomor WA dan alamat di bawah ini masih CONTOH: ganti sebelum cetak.
"""
import cairosvg

W, H = 3000, 1000
NAVY, RING, AQUA, DEEP, WHITE, SOFT = "#0B2545", "#13345E", "#22C3E6", "#0B6E99", "#FFFFFF", "#CFE8F3"

TEKS = {
    "nama": "Al-Laundry",
    "promo": "DISKON 20%",
    "sub": "untuk cucian kiloan pertama Anda",
    "layanan": ["Cuci kering", "Setrika", "Antar-jemput"],
    "wa": "WhatsApp 08xx-xxxx-xxxx",
    "alamat": "Jl. Alamat Anda No. 00",
}

X0 = 150  # margin kiri


def logo(x, y, s):
    """Logo mesin cuci (viewBox 120) di posisi x, y dengan sisi s mm."""
    k = s / 120
    return f'''<g transform="translate({x} {y}) scale({k})">
  <rect x="14" y="10" width="92" height="104" rx="16" fill="{WHITE}"/>
  <rect x="24" y="20" width="44" height="10" rx="5" fill="{NAVY}"/>
  <circle cx="82" cy="25" r="5" fill="{AQUA}"/>
  <circle cx="60" cy="72" r="32" fill="{NAVY}"/>
  <circle cx="60" cy="72" r="25" fill="{AQUA}"/>
  <path d="M35 74 C42 66 50 66 57 72 C64 78 72 78 85 70 L85 74 A25 25 0 0 1 35 74 Z" fill="{DEEP}"/>
  <circle cx="52" cy="60" r="5" fill="{WHITE}"/>
  <circle cx="64" cy="55" r="3" fill="{WHITE}"/>
</g>'''


def drum(cx, cy):
    """Pintu drum besar, dipotong tepi kanan kanvas."""
    r = 300
    wave = (f"M{cx - r} {cy + 20} C{cx - 180} {cy - 70} {cx - 60} {cy - 70} {cx + 30} {cy + 10} "
            f"C{cx + 120} {cy + 90} {cx + 220} {cy + 80} {cx + r} {cy - 10} "
            f"L{cx + r} {cy + 20} A{r} {r} 0 0 1 {cx - r} {cy + 20} Z")
    return f'''<circle cx="{cx}" cy="{cy}" r="560" fill="{RING}"/>
<circle cx="{cx}" cy="{cy}" r="470" fill="{WHITE}"/>
<circle cx="{cx}" cy="{cy}" r="380" fill="{NAVY}"/>
<clipPath id="kaca"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
<circle cx="{cx}" cy="{cy}" r="{r}" fill="{AQUA}"/>
<path d="{wave}" fill="{DEEP}" clip-path="url(#kaca)"/>
<circle cx="{cx - 120}" cy="{cy - 130}" r="54" fill="{WHITE}"/>
<circle cx="{cx - 20}" cy="{cy - 185}" r="28" fill="{WHITE}"/>'''


def gelembung():
    """Gelembung naik di antara teks dan drum, mengecil ke atas."""
    out = []
    pts = [(1890, 640, 46), (1985, 520, 36), (1880, 420, 28), (1960, 320, 21),
           (1895, 235, 15), (1950, 160, 10), (1905, 105, 6)]
    for x, y, r in pts:
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{AQUA}" stroke-width="6"/>')
    return "\n".join(out)


def chips(y):
    out, x = [], X0
    for t in TEKS["layanan"]:
        w = len(t) * 25 + 80
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="84" rx="42" fill="none" stroke="{AQUA}" stroke-width="5"/>')
        out.append(f'<text x="{x + w / 2}" y="{y + 57}" text-anchor="middle" font-family="Outfit" '
                   f'font-size="46" fill="{WHITE}">{t}</text>')
        x += w + 28
    return "\n".join(out)


svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="{NAVY}"/>
{drum(2560, 430)}
{gelembung()}
{logo(X0 - 16, 70, 140)}
<text x="{X0 + 170}" y="190" font-family="Outfit" font-weight="bold" font-size="112" fill="{WHITE}">{TEKS["nama"]}</text>
<text x="{X0 - 8}" y="560" font-family="Big Shoulders" font-weight="bold" font-size="340" fill="{AQUA}">{TEKS["promo"]}</text>
<text x="{X0}" y="650" font-family="Work Sans" font-size="62" fill="{SOFT}">{TEKS["sub"]}</text>
{chips(700)}
<rect x="0" y="860" width="{W}" height="140" fill="{WHITE}"/>
<rect x="0" y="860" width="{W}" height="10" fill="{AQUA}"/>
<text x="{X0}" y="955" font-family="Work Sans" font-weight="bold" font-size="60" fill="{NAVY}">{TEKS["wa"]}</text>
<text x="{W - X0}" y="955" text-anchor="end" font-family="Work Sans" font-size="60" fill="{NAVY}">{TEKS["alamat"]}</text>
</svg>'''

open("banner.svg", "w").write(svg)
cairosvg.svg2pdf(bytestring=svg.encode(), write_to="banner.pdf")
cairosvg.svg2png(bytestring=svg.encode(), write_to="banner_preview.png", output_width=3000)
print("banner.svg, banner.pdf, banner_preview.png")
