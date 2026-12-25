"""Decode every QR in a sticker PDF, verify QRIS CRC, list merchant names.
Usage: python3 decode_qr.py in.pdf out.json
Output: list of {page,x,y,w,h,text,...} in page points, sorted by page/y/x."""
import sys, json, pymupdf, zxingcpp
from PIL import Image

def tlv(s):
    i, r = 0, {}
    while i + 4 <= len(s):
        t, l = s[i:i+2], int(s[i+2:i+4]); r[t] = s[i+4:i+4+l]; i += 4 + l
    return r

def crc_ok(s):
    c = 0xFFFF
    for b in s[:-4].encode():
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return "%04X" % c == s[-4:].upper()

def decode(path, zoom=6):
    d = pymupdf.open(path); out = []
    for pi, page in enumerate(d):
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
        img = Image.frombytes("RGB", (pix.w, pix.h), pix.samples)
        for r in zxingcpp.read_barcodes(img):
            p = r.position
            xs = [p.top_left.x, p.top_right.x, p.bottom_left.x, p.bottom_right.x]
            ys = [p.top_left.y, p.top_right.y, p.bottom_left.y, p.bottom_right.y]
            out.append(dict(page=pi+1, x=min(xs)/zoom, y=min(ys)/zoom, w=(max(xs)-min(xs))/zoom,
                            h=(max(ys)-min(ys))/zoom, ec=r.ec_level, text=r.text))
    out.sort(key=lambda o: (o["page"], o["y"], o["x"]))
    return out

if __name__ == "__main__":
    qs = decode(sys.argv[1])
    for q in qs:
        f = tlv(q["text"])
        print(f'p{q["page"]} ({q["x"]:.0f},{q["y"]:.0f}) {q["w"]:.0f}pt EC={q["ec"]} CRC={"OK" if crc_ok(q["text"]) else "BAD"} merchant={f.get("59")!r}')
    print("total", len(qs))
    if len(sys.argv) > 2:
        json.dump(qs, open(sys.argv[2], "w"), indent=1)
