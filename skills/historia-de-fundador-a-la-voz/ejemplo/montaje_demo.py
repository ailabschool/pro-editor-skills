"""Ejemplo de 20 s con fotos de dominio público (NASA). Uso, desde esta carpeta:
   PROYECTO=. python3 montaje_demo.py info | hoja h.jpg 6 [v] | rinde h.mp4 | rinde v.mp4 v"""
import os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('PROYECTO', AQ); sys.path.insert(0, AQ+'/../scripts')
from montaje import *

L(0, [F('telelector', z=(1.0, 1.08), exp=.82, vin=.6), F('telelector', zb=1.25, zbv=1.12, suj=(.5, .4), enc=(.5, .36), encv=(.5, .45), exp=.82, vin=.6, en='persona')])
bloque(0, 'la', [('la computadora', .39), ('era una', .39), ('persona.', 1)], lado='c', ph=.150, pv=.17, yh=.66, yv=.62)
L(1, [F('oficina', mov='retro', z=(1.14, 1.0), exp=.75, vin=.6)])
a, b = bloque(1, 'trabajaban', [('unas 35', 1), ('mujeres', .39)], salta=('trabajaban',), lado='c', ph=.150, pv=.19, yh=.55, yv=.55)
FU(a, b, 'NASA, GRC-1957-C-43712')
L(2, [F('microscopio', z=(1.0, 1.07), exp=.8, vin=.6), F('regla', mov='golpe', exp=.8, vin=.6, en='Con'), F('regla', zb=1.25, zbv=1.08, enc=(.6, .62), encv=(.62, .6), mov='deriva', dx=.03, exp=.8, vin=.6, en='Línea')], y=.80 if not V else .70)
L(3, [F('gabinetes', mov='sube', dy=.05, exp=.75, vin=.6), F('gabinetes', zb=1.2, zbv=1.05, z=(1.0, 1.06), enc=(.65, .55), encv=(.72, .55), exp=.75, vin=.6, en='llenaba')], y=.80 if not V else .70)
L(4, [NEG(), F('chip', mov='empuje', z=(1.0, 1.22), exp=.8, vin=.6, tr='sol', en='el')], y=.80 if not V else .70)
L(5, [E('turno', numero='A 035', pregunta='¿Qué *tarea* sigues haciendo a mano?', cta='Coméntala y sigue a Ai Lab School.', entra=14)], sub=False)
G = g.fin()
if __name__ == '__main__': corre(G)
