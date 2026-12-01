"""Make a logo PNG print-ready: white -> transparent (if no alpha), tight crop.
Usage: python3 prep_logo.py in.png out.png"""
import sys, numpy as np
from PIL import Image
a = np.array(Image.open(sys.argv[1]).convert("RGBA")).astype(float)
rgb, alpha = a[..., :3], a[..., 3]
whiteness = 255 - rgb.min(axis=2)
alpha = np.minimum(alpha, np.clip(whiteness * 255 / 60, 0, 255))
al = np.maximum(alpha, 1)[..., None] / 255
col = np.clip((rgb - 255 * (1 - al)) / al, 0, 255)
ys, xs = np.where(alpha > 20)
img = Image.fromarray(np.dstack([col, alpha]).astype(np.uint8), "RGBA")
img.crop((max(xs.min()-6, 0), max(ys.min()-6, 0), xs.max()+7, ys.max()+7)).save(sys.argv[2])
print("logo", img.size, "->", sys.argv[2])
