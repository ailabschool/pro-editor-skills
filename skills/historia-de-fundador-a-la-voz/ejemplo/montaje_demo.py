"""Ejemplo de 21.5 s con fotos de dominio público (NASA). Uso, desde esta carpeta:
   python3 montaje_demo.py info | hoja h.jpg 6 [v] | rinde h.mp4 [v] | entrega h.mp4 [v]"""
import os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('PROYECTO', AQ); sys.path.insert(0, AQ+'/../scripts')
from montaje import *

SUB = dict(y=.80 if not V else .70)
TODAS = ['oficina', 'telelector', 'microscopio', 'regla', 'gabinetes', 'chip']
ZONA = {'encs': [(.3, .4), (.7, .4), (.5, .6), (.35, .65), (.65, .6), (.5, .35), (.2, .5), (.8, .5)], 'zs': [1.5, 1.8, 1.3, 1.6, 2.0, 1.4, 1.7, 1.9]}

# 0 · gancho: la contradicción en tres planos
L(0, [F('gabinetes', z=(1, 1.12), son=['golpe'], amb='sala'), F('telelector', z=(1.0, 1.1), en='la'), F('telelector', zb=1.3, zbv=1.15, enc=(.5, .36), encv=(.5, .45), mov='golpe', en='persona')])
bloque(0, 'la', [('la computadora', .39), ('era una', .39), ('persona.', 1)], lado='c', ph=.150, pv=.17, yh=.66, yv=.62)
# 1 · el dato, con su fuente, sobre un mosaico que se llena
L(1, [F('oficina', mov='retro', z=(1.16, 1.0), amb='sala'), E('collage', imgs=['microscopio', 'regla', 'telelector', 'gabinetes'], fondo='negro', forma='pila', paso=5, en='oficina', amb='sala'), E('mosaico', imgs=TODAS, cols=6, filas=4, colsv=4, filasv=7, llena=12, luz=.45, luz_en=4, **ZONA, en='unas', son=['golpe'], amb='sala')])
a, b = bloque(1, 'unas', [('unas 35', 1), ('mujeres', .39)], lado='c', ph=.150, pv=.19, yh=.55, yv=.55)
FU(a, b, 'NASA, GRC-1957-C-43712')
# 2 · ráfaga de detalles
L(2, [F('microscopio', z=(1.0, 1.1), tr='lat'), F('regla', zb=1.15, zbv=1.05, enc=(.4, .5), en='a'), F('regla', zb=1.45, zbv=1.2, enc=(.62, .6), encv=(.62, .6), mov='golpe', en='Con'),
      E('paneles', imgs=['microscopio', 'regla', 'telelector', 'oficina'], encs=[(.5, .4), (.6, .6), (.5, .4), (.5, .5)], paso=4, en='Línea')], por={0: dict(osc=0)}, **SUB)
# 3 · el tamaño: letras gigantes sobre la toma
L(3, [F('gabinetes', mov='sube', dy=.06, tr='flash'), E('letras', img='gabinetes', texto=['llenaba', 'un cuarto.'], alto=.30, altov=.17, ancho=.62, y=.62, yv=.60, finos=0, prof=2, delante=1, op=1, mov='empuje', z=(1.0, 1.1), en='llenaba', son=['golpe'])], **SUB)
# 4 · silencio, blanco y el giro
L(4, [NEG(son=['silencio']), F('chip', mov='empuje', z=(1.0, 1.25), tr='sol', en='el', son=['golpe']), E('blanco', obj='chip', en='cabe')], y=.93 if not V else .735)
# 5 · cierre
L(5, [E('turno', numero='A 035', pregunta='¿Qué *tarea* sigues haciendo a mano?', cta='Coméntala y sigue a Ai Lab School.', entra=14)], sub=False)
G = g.fin()
if __name__ == '__main__': corre(G)
