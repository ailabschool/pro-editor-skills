"""Las nueve láminas y una toma de cada familia de planos propios, 2.6 s cada una. kit/piezas.py lo corta para el README.
    python3 muestrario.py hoja hoja.jpg   ·   python3 muestrario.py   → muestrario_laminas/muestrario_laminas.mp4 (los planos tardan ~2 min cada uno la primera vez)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "terminal"))
from terminal import *
v = Term("muestrario_laminas"); D = 2.6
w = lambda s, t, d=.16, nar="": [(x, round(t + d * j, 2)) + (({"col": NA_},) if x in nar.split() else ()) for j, x in enumerate(s.split())]
F = lambda s, nar="", y=.212, z=96: [(w(s, .1, nar=nar), y, z)]
L = [
    (trazo2.rayos, (F("así se dobla la luz", "luz"), .05, 1.4), {}), (trazo2.elo, (F("ganarle al fuerte vale más", "fuerte", z=84), .1, .7, 1.5), {}),
    (trazo2.pista, (F("misma pista, mismo coche", "misma", z=88), .5), {}), (trazo2.margen, (100, [("costo", 45, .3), ("envío", 20, .8), ("comisión", 15, 1.3)], F("lo que te queda", "queda")), {}),
    (trazo2.candados, ([("solo puede leer", "datos reales", .2), ("viven en otro lado", "respaldos · otra llave", .7), ("pide permiso", "para borrar", 1.2)], F("tres candados", "tres")), {}),
    (trazo2.medida, (F("la medida se vuelve meta", "meta", z=88), 1.), {}), (trazo2.llavero, (.9, F("solo la llave que toca", "llave", z=92)), {}),
    (trazo2.dos_caminos, ("hacer la tarea", "copiar", F("mismo premio", "premio"), .2, .9), {}), (trazo2.expendedora, (F("suelta y cuenta", "cuenta"), [.3, .7, 1.1, 1.5]), {}),
]
for i, (f, a, k) in enumerate(L): v.escena(round(i * D, 2), round((i + 1) * D, 2), f, *a, **k)
n = len(L); v.hoyo(round(n * D, 2), round((n + 1) * D, 2), [(w("calculado rayo por rayo", .2, nar="rayo"), .13, 92)], zoom=(1.9, 2.4)); n += 1
for q in (900001, 900011, 900021, 900031, 900041, 900051, 900061, 900071, 900081, 900091): v.clip(round(n * D, 2), q, .3, "none"); n += 1
v.fin(n * D); v.main()
