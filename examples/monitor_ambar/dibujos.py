"""Dibuja las figuras del ejemplo (propias, en blanco sobre negro) en src/. Blanco = celdas encendidas.

  python3 dibujos.py

Para tus figuras no necesitas este archivo: cualquier PNG o JPG de alto contraste sirve (ilustración, logotipo propio,
foto recortada sobre negro). Los detalles oscuros dentro de una zona encendida deben medir al menos 1/45 del alto.
"""
import os, math
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
B, N = 255, 0


def lienzo(w=900, h=700):
    im = Image.new("L", (w, h), 0)
    return im, ImageDraw.Draw(im)


def guarda(im, nombre):
    im.save(os.path.join(HERE, "src", nombre))
    print("src/" + nombre)


def cabeza(d, cx, cy, s=1.0, boca=True):
    """Cabeza de autómata: casco redondeado, visor con dos ojos, rejilla y orejeras."""
    w, h = 170 * s, 190 * s
    d.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], radius=int(90 * s), fill=B)
    d.rectangle([cx - w - 34 * s, cy - 40 * s, cx - w + 4, cy + 50 * s], fill=B)            # orejeras
    d.rectangle([cx + w - 4, cy - 40 * s, cx + w + 34 * s, cy + 50 * s], fill=B)
    d.rectangle([cx - 9 * s, cy - h - 70 * s, cx + 9 * s, cy - h + 4], fill=B)              # antena
    d.ellipse([cx - 26 * s, cy - h - 112 * s, cx + 26 * s, cy - h - 60 * s], fill=B)
    d.rounded_rectangle([cx - 128 * s, cy - 78 * s, cx + 128 * s, cy + 12 * s], radius=int(30 * s), fill=N)   # visor
    for ex in (-62, 62):
        d.ellipse([cx + (ex - 30) * s, cy - 62 * s, cx + (ex + 30) * s, cy - 4 * s], fill=B)
        d.ellipse([cx + (ex - 10) * s, cy - 44 * s, cx + (ex + 10) * s, cy - 22 * s], fill=N)
    d.line([cx - 150 * s, cy - 118 * s, cx + 150 * s, cy - 118 * s], fill=N, width=int(14 * s))   # costura del casco
    if boca:
        for k in range(-2, 3):
            d.rectangle([cx + (k * 40 - 9) * s, cy + 70 * s, cx + (k * 40 + 9) * s, cy + 128 * s], fill=N)
        d.line([cx - 100 * s, cy + 99 * s, cx + 100 * s, cy + 99 * s], fill=N, width=int(12 * s))


def busto():
    im, d = lienzo()
    d.polygon([(110, 700), (190, 520), (710, 520), (790, 700)], fill=B)                    # hombros
    d.rectangle([390, 440, 510, 540], fill=B)                                              # cuello
    d.line([390, 490, 510, 490], fill=N, width=14)
    d.rounded_rectangle([330, 580, 570, 700], radius=24, fill=N)                           # panel del pecho
    d.ellipse([410, 600, 490, 680], fill=B)
    d.ellipse([436, 626, 464, 654], fill=N)
    cabeza(d, 450, 270, 1.0)
    for lado in (-1, 1):                                                                   # manos a los lados de la cabeza
        x = 450 + lado * 300
        d.polygon([(x - 70, 700), (x - 52, 330), (x + 52, 330), (x + 70, 700)], fill=B)
        d.rounded_rectangle([x - 78, 210, x + 78, 350], radius=34, fill=B)
        for k in range(-1, 2):
            d.line([x + k * 44, 222, x + k * 44, 300], fill=N, width=12)
        d.line([x - 70, 420, x + 70, 420], fill=N, width=14)
    guarda(im, "busto.png")


def emblema():
    im, d = lienzo(900, 800)
    cx = 450
    d.polygon([(cx, 20), (870, 780), (30, 780)], fill=B)                                   # delta
    d.polygon([(cx, 70), (826, 754), (74, 754)], fill=N)
    d.polygon([(cx, 108), (790, 734), (110, 734)], fill=B)
    d.polygon([(cx, 280), (650, 660), (250, 660)], fill=N)                                 # hueco con una figura dentro
    d.ellipse([cx - 46, 372, cx + 46, 464], fill=B)                                        # figura con los brazos en alto
    d.ellipse([cx - 14, 404, cx + 14, 432], fill=N)
    d.polygon([(cx - 62, 480), (cx + 62, 480), (cx + 40, 640), (cx - 40, 640)], fill=B)
    d.line([cx - 58, 500, cx - 128, 420], fill=B, width=26)
    d.line([cx + 58, 500, cx + 128, 420], fill=B, width=26)
    d.line([cx, 560, cx, 640], fill=N, width=14)
    for k in range(3):                                                                     # remaches del marco
        for lado in (-1, 1):
            x, y = cx + lado * (120 + k * 95), 250 + k * 170
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=N)
    guarda(im, "emblema.png")


def maquina(brazos_arriba, nombre):
    im, d = lienzo(900, 700)
    cx = 450
    d.rounded_rectangle([cx - 250, 120, cx + 250, 620], radius=60, fill=B)                 # respaldo del sillón
    d.rounded_rectangle([cx - 210, 160, cx + 210, 620], radius=44, fill=N)
    d.rounded_rectangle([cx - 150, 330, cx + 150, 640], radius=50, fill=B)                 # torso
    d.ellipse([cx - 78, 420, cx + 78, 576], fill=N)                                        # carátula del pecho
    d.ellipse([cx - 56, 442, cx + 56, 554], fill=B)
    d.rectangle([cx - 8, 452, cx + 8, 500], fill=N)
    d.line([cx, 498, cx + 34, 524], fill=N, width=14)
    cabeza(d, cx, 230, .62)
    d.rectangle([cx - 290, 620, cx + 290, 700], fill=B)                                    # base
    for k in range(-3, 4):
        d.rectangle([cx + k * 80 - 8, 640, cx + k * 80 + 8, 700], fill=N)
    for lado in (-1, 1):
        hx = cx + lado * 150
        if brazos_arriba:
            d.line([hx, 380, hx + lado * 130, 300], fill=B, width=58)
            d.line([hx + lado * 130, 300, hx + lado * 150, 170], fill=B, width=50)
            mx, my = hx + lado * 152, 130
            d.ellipse([mx - 46, my - 46, mx + 46, my + 46], fill=B)
            for k in range(-1, 2):
                d.line([mx + k * 30, my - 30, mx + k * 36, my - 92], fill=B, width=18)
            d.ellipse([mx - 14, my - 14, mx + 14, my + 14], fill=N)
        else:
            d.line([hx, 380, hx + lado * 110, 470], fill=B, width=58)
            d.line([hx + lado * 110, 470, hx + lado * 120, 590], fill=B, width=50)
            mx, my = hx + lado * 122, 610
            d.rounded_rectangle([mx - 50, my - 36, mx + 50, my + 36], radius=20, fill=B)
            d.line([mx - 34, my, mx + 34, my], fill=N, width=12)
    guarda(im, nombre)


def ciudad():
    im, d = lienzo(1000, 640)
    d.rectangle([0, 600, 1000, 640], fill=B)
    torres = [(30, 250, 70), (120, 380, 90), (230, 200, 60), (310, 330, 110), (760, 300, 80), (860, 420, 100)]
    for x, y, w in torres:
        d.rectangle([x, y, x + w, 600], fill=B)
        d.polygon([(x, y), (x + w / 2, y - 50), (x + w, y)], fill=B)
        for yy in range(y + 30, 580, 46):
            for xx in range(x + 14, x + w - 14, 30):
                d.rectangle([xx, yy, xx + 12, yy + 24], fill=N)
    d.pieslice([430, 330, 750, 650], 180, 360, fill=B)                                     # cúpula
    d.pieslice([470, 370, 710, 610], 180, 360, fill=N)
    d.rectangle([584, 240, 596, 340], fill=B)
    d.ellipse([566, 200, 614, 248], fill=B)
    d.pieslice([170, 60, 330, 220], 200, 20, fill=B)                                       # antena de plato
    d.line([250, 140, 300, 60], fill=B, width=10)
    d.ellipse([820, 40, 940, 160], fill=B)                                                 # luna
    d.ellipse([850, 40, 960, 150], fill=N)
    guarda(im, "ciudad.png")


def proporcion():
    """Figura de proporciones dentro de un círculo y un cuadrado, en líneas (se usa con modo «lineas»)."""
    im, d = lienzo(900, 900)
    cx, cy = 450, 450
    g = 7
    d.ellipse([cx - 400, cy - 400, cx + 400, cy + 400], outline=B, width=g)
    d.rectangle([cx - 330, cy - 320, cx + 330, cy + 400], outline=B, width=g)
    d.ellipse([cx - 44, cy - 300, cx + 44, cy - 212], fill=B)                              # cabeza
    d.polygon([(cx - 74, cy - 200), (cx + 74, cy - 200), (cx + 50, cy + 40), (cx - 50, cy + 40)], fill=B)
    d.polygon([(cx - 40, cy - 190), (cx + 40, cy - 190), (cx, cy - 120)], fill=N)          # peto
    for lado in (-1, 1):
        d.line([cx + lado * 70, cy - 180, cx + lado * 326, cy - 180], fill=B, width=26)   # brazos en cruz
        d.line([cx + lado * 70, cy - 170, cx + lado * 300, cy - 300], fill=B, width=16)   # brazos en alto
        d.line([cx + lado * 30, cy + 30, cx + lado * 40, cy + 396], fill=B, width=30)     # piernas juntas
        d.line([cx + lado * 40, cy + 30, cx + lado * 230, cy + 330], fill=B, width=18)    # piernas abiertas
        for k in range(4):
            d.line([cx + lado * (326 + k * 0), cy - 180, cx + lado * (350), cy - 200 + k * 14], fill=B, width=6)
    for k in range(-3, 4):                                                                 # marcas de medida
        d.line([cx + k * 110, cy + 400, cx + k * 110, cy + 380], fill=B, width=g)
    guarda(im, "proporcion.png")


def rostro():
    im, d = lienzo(900, 700)
    d.polygon([(0, 700), (60, 520), (840, 520), (900, 700)], fill=B)
    d.polygon([(330, 700), (380, 560), (520, 560), (570, 700)], fill=N)
    cabeza(d, 450, 300, 1.55)
    guarda(im, "rostro.png")


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "src"), exist_ok=True)
    busto(); emblema(); maquina(False, "maquina_a.png"); maquina(True, "maquina_b.png"); ciudad(); proporcion(); rostro()
