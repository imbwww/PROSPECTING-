"""Render the README images (banner, gallery, picker screenshot) from a design run.

    python designs.py ../examples/brand.example.json out
    python picker.py out --title "Pick your stickers"
    python docs_images.py out ../docs        # needs: pip install playwright && playwright install chromium
"""
import base64, io, json, os, sys
from PIL import Image
from export import grid_sheet


def _data_url(path, box=600):
    im = Image.open(path).convert("RGBA"); im = im.crop(im.getbbox()); im.thumbnail((box, box))
    b = io.BytesIO(); im.save(b, "PNG")
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


BANNER = [("lettering_logo_top", 700, 40, 250, -6), ("emblem", 975, 60, 225, 8), ("speech_bubble", 680, 330, 280, 4),
          ("gear_emblem", 995, 320, 210, -8), ("pill", 770, 505, 240, -3)]

TITLE = '''<div style="position:absolute;left:64px;top:118px;width:560px">
<div style="font:600 18px sans-serif;letter-spacing:.14em;color:#FF9A4D;text-transform:uppercase">Agent skill + Python toolkit</div>
<div style="font:800 76px/1.0 sans-serif;margin-top:16px;letter-spacing:-.02em">sticker-design</div>
<div style="font:500 30px/1.3 sans-serif;margin-top:22px;color:#D6DCE8">Brand kit in. Print-ready<br>die-cut stickers out.</div>
<div style="font:500 19px/1.6 sans-serif;margin-top:26px;color:#9FAAC0">16 designs · auto cut lines · flattened SVG · EPS/PDF with CutContour · works with Claude Code, Cricut &amp; CorelDRAW</div></div>'''


def banner_html(imgs):
    st = "".join(f'<img src="{imgs[k]}" style="position:absolute;left:{x}px;top:{y}px;width:{w}px;transform:rotate({r}deg);'
                 'filter:drop-shadow(0 10px 14px rgba(0,0,0,.45))">' for k, x, y, w, r in BANNER if k in imgs)
    return ('<html><body style="margin:0"><div style="width:1280px;height:640px;position:relative;overflow:hidden;'
            'background:radial-gradient(circle at 78% 45%,#24324f 0,#111a2e 45%,#0a0f1d 100%);color:#fff;font-family:sans-serif">'
            '<div style="position:absolute;inset:0;background-image:linear-gradient(rgba(255,255,255,.04) 1px,transparent 1px),'
            'linear-gradient(90deg,rgba(255,255,255,.04) 1px,transparent 1px);background-size:32px 32px"></div>'
            f'{TITLE}{st}</div></body></html>')


def main(outdir, docs):
    from playwright.sync_api import sync_playwright
    os.makedirs(docs, exist_ok=True)
    man = json.load(open(os.path.join(outdir, "designs.json")))
    imgs = {e["design"]: _data_url(os.path.join(outdir, e["print_png"])) for e in man}

    gal = os.path.join(outdir, "_gallery.png")
    grid_sheet([os.path.join(outdir, e["print_png"]) for e in man], gal,
               labels=[f'{e["design"]}  {e["size_in"][0]}x{e["size_in"][1]} in' for e in man])
    g = Image.open(gal).convert("RGB"); g.thumbnail((1080, 1600)); g.save(os.path.join(docs, "gallery.jpg"), quality=82)

    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1280, "height": 640})
        pg.set_content(banner_html(imgs)); pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(outdir, "_banner.png"))
        picker = os.path.abspath(os.path.join(outdir, "picker.html"))
        if os.path.exists(picker):
            pick = {"ids": [e["id"] for e in man if e["design"] in ("lettering_logo_left", "badge", "emblem")], "notes": {}}
            if pick["ids"]:
                pick["notes"][pick["ids"][-1]] = "make the logo a bit bigger"
            pg = br.new_page(viewport={"width": 960, "height": 600}, color_scheme="light")
            pg.goto("file://" + picker)
            pg.evaluate("p => localStorage.setItem('stickerpicker:'+document.title, JSON.stringify(p))", pick)
            pg.reload(); pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(outdir, "_picker.png"))
        br.close()
    Image.open(os.path.join(outdir, "_banner.png")).convert("RGB").save(os.path.join(docs, "banner.jpg"), quality=85)
    if os.path.exists(os.path.join(outdir, "_picker.png")):
        Image.open(os.path.join(outdir, "_picker.png")).convert("RGB").save(os.path.join(docs, "picker.jpg"), quality=85)
    print("wrote", docs)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "docs")
