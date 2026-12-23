import os
#!/usr/bin/env python3
"""hoja_cuadros.py video out.jpg t0 t1 step [cols] [width]  -> hoja de contactos con tiempo y n.º de cuadro."""
import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
v, out, t0, t1, step = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 8
W = int(sys.argv[7]) if len(sys.argv) > 7 else 180
cap = cv2.VideoCapture(v); fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
ts = np.arange(t0, min(t1, n / fps), step)
want = sorted(set(min(n - 1, int(round(t * fps))) for t in ts))
imgs = []; k = 0; idx = 0
font = ImageFont.truetype(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "fuentes", "Inter-Bold.otf"), 14)
wi = set(want)
while idx <= want[-1]:
    ok, f = cap.read()
    if not ok: break
    if idx in wi:
        h = int(f.shape[0] * W / f.shape[1])
        im = Image.fromarray(cv2.cvtColor(cv2.resize(f, (W, h)), cv2.COLOR_BGR2RGB))
        d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 18], fill=(0, 0, 0)); d.text((3, 1), f"{idx/fps:.2f}s f{idx}", fill=(255, 255, 0), font=font)
        imgs.append(im)
    idx += 1
h = imgs[0].height; rows = (len(imgs) + cols - 1) // cols
S = Image.new("RGB", (cols * (W + 3), rows * (h + 3)), (40, 40, 40))
for i, im in enumerate(imgs):
    S.paste(im, ((i % cols) * (W + 3), (i // cols) * (h + 3)))
S.save(out, quality=85)
print(out, len(imgs))
