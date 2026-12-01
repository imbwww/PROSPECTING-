"""Make a self-contained selection page (one HTML file, no server, no external requests).

    python picker.py OUTDIR [--title "Sticker picks"]  ->  OUTDIR/picker.html

The reviewer ticks designs and writes change notes; picks persist in their browser. "Copy picks"
copies a block like:

    PICK: Orbitly_badge,Orbitly_emblem
    Orbitly_badge: make the logo bigger

Paste it back to the assistant; the PICK line feeds `export.py package --pick ...`.
"""
import argparse, base64, html, io, json, os
from PIL import Image

PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>__TITLE__</title>
<style>
:root{--bg:#E8EAEF;--tile:#F8F9FB;--ink:#141A2B;--muted:#5D6578;--line:#D3D7E0;--pick:#3C55D9}
@media (prefers-color-scheme:dark){:root{--bg:#151A24;--tile:#1E2431;--ink:#E9ECF3;--muted:#9AA3B6;--line:#2E3647;--pick:#7C93FF}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:24px max(16px,env(safe-area-inset-left)) 110px}
h1{margin:0 0 4px;font-size:28px}.sub{color:var(--muted);margin:0 0 18px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px}
.card{display:flex;flex-direction:column;gap:8px}
.tile{all:unset;cursor:pointer;background:var(--tile);border:1px solid var(--line);border-radius:10px;padding:12px;display:flex;flex-direction:column;gap:8px;position:relative}
.tile:focus-visible{outline:2px solid var(--pick);outline-offset:2px}
.tile[aria-pressed=true]{border-color:var(--pick);box-shadow:0 0 0 2px var(--pick)}
.art{aspect-ratio:4/3;display:grid;place-items:center}.art img{max-width:92%;max-height:92%;object-fit:contain}
.meta{display:flex;justify-content:space-between;gap:8px;font-size:13px}.meta b{font-weight:600}.meta span{color:var(--muted)}
.mark{position:absolute;top:8px;right:8px;width:24px;height:24px;border-radius:50%;border:1.5px solid var(--line);background:var(--tile)}
.tile[aria-pressed=true] .mark{background:var(--pick);border-color:var(--pick)}
textarea{width:100%;min-height:56px;font:14px system-ui;color:var(--ink);background:var(--tile);border:1px solid var(--line);border-radius:8px;padding:8px}
.tray{position:fixed;left:0;right:0;bottom:0;background:var(--ink);color:var(--bg);padding:12px 16px}
.tray div{max-width:1180px;margin:0 auto;display:flex;gap:12px;align-items:center;flex-wrap:wrap}
.tray b{font-size:18px}.tray span{flex:1;opacity:.8;font-size:13px}
button.b{border:0;border-radius:8px;padding:9px 14px;font-weight:600;cursor:pointer;background:var(--bg);color:var(--ink)}
pre{white-space:pre-wrap;background:var(--tile);border:1px solid var(--line);border-radius:8px;padding:10px}
</style></head><body><div class="wrap"><h1>__TITLE__</h1>
<p class="sub">Tap a sticker to pick it. Write any changes under a pick. Then "Copy picks" and paste the text back.</p>
<div class="grid" id="g"></div><pre id="out" hidden></pre></div>
<div class="tray"><div><b id="n">0 picked</b><span id="st">Picks are kept in this browser.</span>
<button class="b" id="clr">Clear</button><button class="b" id="cp">Copy picks</button></div></div>
<script>
const ITEMS=__ITEMS__;const K="stickerpicker:"+document.title;
let S={ids:[],notes:{}};try{S=JSON.parse(localStorage.getItem(K))||S}catch(e){}
const save=()=>{try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}};
function draw(focusId){const g=document.getElementById("g");g.textContent="";
 for(const it of ITEMS){const on=S.ids.includes(it.id);const c=document.createElement("div");c.className="card";
  const t=document.createElement("button");t.className="tile";t.setAttribute("aria-pressed",on);
  t.innerHTML='<span class="mark"></span><div class="art"><img alt=""></div><div class="meta"><b></b><span></span></div>';
  t.querySelector("img").src=it.src;t.querySelector("img").alt=it.label;t.querySelector("b").textContent=it.label;t.querySelector(".meta span").textContent=it.size;
  t.onclick=()=>{S.ids=on?S.ids.filter(x=>x!==it.id):[...S.ids,it.id];if(on)delete S.notes[it.id];save();draw(on?null:it.id)};c.append(t);
  if(on){const ta=document.createElement("textarea");ta.placeholder="Changes for this one (optional)";ta.value=S.notes[it.id]||"";
   ta.oninput=()=>{ta.value.trim()?S.notes[it.id]=ta.value:delete S.notes[it.id];save();count()};c.append(ta);if(focusId===it.id)ta.dataset.f=1}
  g.append(c)}const f=g.querySelector("textarea[data-f]");if(f)f.focus({preventScroll:true});count()}
function count(){const k=S.ids.filter(i=>(S.notes[i]||"").trim()).length;document.getElementById("n").textContent=S.ids.length+" picked"+(k?" · "+k+" with notes":"")}
function text(){const order=ITEMS.map(i=>i.id).filter(i=>S.ids.includes(i));
 return ["PICK: "+order.join(","),...order.filter(i=>(S.notes[i]||"").trim()).map(i=>i+": "+S.notes[i].trim().replace(/\n+/g," "))].join("\n")}
document.getElementById("cp").onclick=async()=>{const t=text();const o=document.getElementById("out");
 try{await navigator.clipboard.writeText(t);document.getElementById("st").textContent="Copied. Paste it back to the assistant."}
 catch(e){o.hidden=false;o.textContent=t;document.getElementById("st").textContent="Copy blocked here; select the text above the bar."}};
document.getElementById("clr").onclick=()=>{S={ids:[],notes:{}};save();draw()};draw();
</script></body></html>"""


def build(outdir, title):
    man = json.load(open(os.path.join(outdir, "designs.json"))); items = []
    for e in man:
        im = Image.open(os.path.join(outdir, e["print_png"])).convert("RGBA"); im = im.crop(im.getbbox()); im.thumbnail((520, 520))
        b = io.BytesIO(); im.save(b, "WEBP", quality=85)
        items.append({"id": e["id"], "label": e["design"].replace("_", " "), "size": f'{e["size_in"][0]} x {e["size_in"][1]} in',
                      "src": "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()})
    out = os.path.join(outdir, "picker.html")
    open(out, "w").write(PAGE.replace("__TITLE__", html.escape(title)).replace("__ITEMS__", json.dumps(items)))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("outdir"); ap.add_argument("--title", default="Sticker picks")
    a = ap.parse_args(); print(build(a.outdir, a.title))
