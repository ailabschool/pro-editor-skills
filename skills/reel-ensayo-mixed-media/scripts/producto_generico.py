#!/usr/bin/env python3
"""Dibuja un producto de marcador (frasco, botella o caja) con el nombre de la marca, en PNG transparente,
para maquetar el giro a la marca antes de tener fotos reales del producto. No sustituye la foto final.

Uso:
  python producto_generico.py --marca "CASA ÓRBITA" --linea "mezcla de especias" --tipo frasco --color "#B5361C" -o producto.png
  python producto_generico.py ... --logo -o logo.png      # sólo el logotipo (texto + aro) para la tarjeta final
"""
import argparse, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")


def f(nombre, px):
    return ImageFont.truetype(os.path.join(FONTS, nombre), px)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--marca", required=True); ap.add_argument("--linea", default="")
    ap.add_argument("--tipo", choices=["frasco", "botella", "caja"], default="frasco")
    ap.add_argument("--color", default="#B5361C"); ap.add_argument("--etiqueta", default="#F3E9D2")
    ap.add_argument("--logo", action="store_true"); ap.add_argument("-o", "--out", required=True)
    a = ap.parse_args()
    if a.logo:
        im = Image.new("RGBA", (900, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse([410, 10, 490, 90], outline=(247, 248, 251, 255), width=6)
        d.ellipse([436, 36, 464, 64], fill=(247, 248, 251, 255))
        d.text((450, 200), a.marca.upper(), font=f("BricolageGrotesque-Bold.ttf", 110), fill=(247, 248, 251, 255), anchor="mm")
        if a.linea:
            d.text((450, 300), a.linea.upper(), font=f("BricolageGrotesque-Bold.ttf", 34), fill=(247, 248, 251, 200), anchor="mm")
        im.save(a.out); print(a.out); return
    W, H = 900, 1400
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = a.color
    if a.tipo == "frasco":
        d.rounded_rectangle([180, 330, 720, 1320], 70, fill=c)
        d.rounded_rectangle([230, 200, 670, 360], 30, fill="#2A2420")
        for y in range(215, 350, 22):
            d.line([(240, y), (660, y)], fill="#3A322C", width=6)
        d.rectangle([180, 620, 720, 1080], fill=a.etiqueta)
    elif a.tipo == "botella":
        d.rounded_rectangle([250, 480, 650, 1330], 90, fill=c)
        d.polygon([(330, 500), (570, 500), (510, 260), (390, 260)], fill=c)
        d.rounded_rectangle([370, 140, 530, 280], 20, fill="#2A2420")
        d.rectangle([250, 720, 650, 1120], fill=a.etiqueta)
    else:
        d.rectangle([120, 300, 780, 1300], fill=c)
        d.polygon([(120, 300), (230, 200), (890, 200), (780, 300)], fill="#00000040")
        d.rectangle([160, 640, 740, 1060], fill=a.etiqueta)
    cx = W // 2
    y0 = {"frasco": 850, "botella": 920, "caja": 850}[a.tipo]
    pal = a.marca.upper().split()
    fz = 120 if max(len(p) for p in pal) <= 6 else 92
    for i, p in enumerate(pal[:2]):
        d.text((cx, y0 - 60 + i * (fz + 6) - (fz // 2 if len(pal) > 1 else 0)), p, font=f("BarlowCondensed-ExtraBold.ttf", fz), fill=c, anchor="mm")
    if a.linea:
        d.text((cx, y0 + 150), a.linea, font=f("PlayfairDisplay-SemiBoldItalic.ttf", 50), fill="#2A2420", anchor="mm")
    # brillo
    hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(hl).rounded_rectangle([230, 380, 290, 1260], 30, fill=(255, 255, 255, 60))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(8)))
    im.save(a.out); print(a.out)


if __name__ == "__main__":
    main()
