"""Ejemplo: «72 kilobytes a la Luna» (unos 12 s, 9:16 y 16:9). Cópialo y cambia las escenas.

Dato: la memoria fija de la computadora de guía del Apolo era de 36,864 palabras de 16 bits = 72 KB; 40 veces eso son unos 2.9 MB,
lo que pesa una foto común de celular. Material: NASA, de material/hipercorte (origen y licencia de cada clip en su CREDITS.md)."""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI))
from piezas import *
V = lambda vertical, horizontal: vertical if VERT else horizontal      # una medida por formato
# ═════ gancho: imagen fuerte desde el cuadro 0 ═════
def g0(c):       # Para llegar a la Luna,
    c.toma('cohete_02', i=.4, z=V((1.05, 1.2), (1.0, 1.12)), fo=(.42, .45), look='cine', luz=.84)
    c.ventana('computadora_03', *V((790, 420, 420, 330), (1450, 300, 560, 380)), t=.20, modo='y', z=(1.4, 1.15))
    c.ventana('foto_espacio_05', *V((250, 560, 360, 360), (1620, 760, 420, 420)), t=.52, modo='x', z=(1.3, 1.05), fijo=True)
    c.bloque(*V((84, 1130), (120, 560)), ['Para llegar', ('a la Luna,', 2.1, '300i', -4)], tam=92, inter=.95, col=HUE)
def g1(c):       # las naves Apolo
    c.f = cv2.convertScaleAbs(etalona(encuadra(fuente(ruta('foto_espacio_05'))(0), W, H, lerp(*V((1.0, 1.10), (.62, .70)), c.q), borde=cv2.BORDER_CONSTANT), 'frio'), alpha=.62)
    c.gigante('Apolo', W/2, H*.47, V(350, 520), est='200', t=max(0, c.v('Apolo')), modo='mascara', dur=.3); c.bloque(*V((96, 690), (300, 200)), ['las naves'], tam=78, est='500', col=HUE)
def g2(c):       # llevaban una computadora
    c.f = negro(); c.cam(z=(1.0, 1.07), y=(0, -20))
    c.ventana('computadora_04', *V((540, 560, 900, 620), (560, 540, 900, 760)), t=0, modo='y', i=2.2, z=(1.35, 1.1), dur=.25)
    c.ventana('computadora_03', *V((770, 1090, 460, 360), (1430, 330, 640, 380)), t=.22, modo='arriba', i=1., z=(1.7, 1.4), fo=(.3, .6))
    c.bloque(*V((112, 1330), (1110, 640)), [('llevaban una', 1, '500'), ('computadora', 1.75, '700', -4)], tam=V(74, 57), inter=.98)
# ═════ la idea dibujada: 72 cuadritos = 72 KB ═════
def _rejilla(c, x0, y0, l, cols, n, prendidos, col=NAR):
    for k in range(n):
        x, y = x0+(k % cols)*l, y0+(k//cols)*l; c.rect(x, y, l*.80, l*.80, col if k < prendidos else '#cfccd0', a=1. if k < prendidos else .55)
def m0(c):       # con setenta y dos kilobytes de memoria fija.
    c.f = papel(); c.cam(z=(1.0, 1.05)); c.registro(); t1 = c.v('kilobytes'); n = int(round(72*out(cl((c.t+.04)/t1))))
    l = V(88, 84); _rejilla(c, *V((186, 812), (1090, 260)), l, 9, 72, n)
    c.gigante(f'{n}', *V((76, 492), (110, 400)), V(520, 520), est='200', al='l', col='#121113', modo='corte')
    c.bloque(*V((90, 692), (130, 640)), [('kilobytes', 1.0, '700')], tam=V(76, 104), col='#121113'); c.bloque(*V((90, 1510), (130, 770)), ['de memoria fija.'], tam=V(66, 84), est='300i', col='#121113')
    c.micro(*V((650, 674), (134, 890)), ['36,864 palabras', 'de 16 bits'], px=30, est='mono', col='#4b484f', t=.35, vel=90)
def f0(c):       # Una foto de tu celular
    c.f = negro(); c.cam(z=(1.02, 1.10)); x, y, w, h = V((540, 720, 620, 1000), (1330, 540, 520, 860))
    c.rect(x, y, w+36, h+36, '#2a272d'); c.ventana('espacio_01', x, y, w, h, t=0, modo='c', i=1.0, z=(1.25, 1.08), fo=(.52, .5), look='nat', dur=.22); c.marco(x, y, w*.6, h*.42, 44, HUE, 4, t=.18)
    if c.t > c.v('celular')+.12 and c.t < c.v('celular')+.20: c.rect(x, y, w, h, '#ffffff', a=.8)
    c.bloque(*V((116, 1345), (185, 420)), ['Una foto', ('de tu celular', 1.4, '700', -3)], tam=V(84, 96), inter=1.0)
def f1(c):       # pesa cuarenta veces más.
    c.f = papel('#f0eeef', cuad=False); c.cam(z=(1.08, 1.0)); a, b = V((5, 8), (10, 4)); l = V(196, 176); x0, y0 = W/2-(a-1)*l/2, V(330, 250); t0 = c.v('cuarenta')
    for k in range(40):
        t = t0-.12+k*.012
        if k == 0 or c.t > t: e = expo((c.t-t+.05)/.2) if k else 1; c.rect(x0+(k % a)*l, y0+(k//a)*l, l*.93*e, l*.93*e, NAR if k == 0 else '#17161a')
    if c.t > t0+.40: c.rect(*V((x0+2*l, y0+4*l, 4.93*l, 2.93*l), (x0+3.5*l, y0+2*l, 7.93*l, 2.93*l)), '#17161a')      # tapa las juntas detrás del texto
    c.micro(x0-l*.36, y0-14, ['Apolo'], px=34, est='700', col='#121113', vel=999)
    c.bloque(*V((176, 960), (330, 424)), [('pesa', .9, '500'), ('cuarenta', 1.9, '700', -6), ('veces más.', 1.3, '300i')], tam=V(98, 104), inter=.96, col=HUE if c.t > t0+V(.16, .06) else '#121113')
# ═════ silencio y remate ═════
def s0(c): c.f = negro(); c.cam(z=(1, 1.03)); c.bloque(W/2, H*.47, ['No faltó memoria.'], tam=76, al='c', est='500')
def s1(c):       # Sobró ingenio.
    c.toma('espacio_01', i=2.6, z=V((1.05, 1.22), (1.0, 1.12)), fo=(.55, .5), look='bn', luz=.80); c.cam(z=(1, 1.06)); c.bloque(*V((96, 560), (150, 250)), ['Sobró'], tam=112, est='500', col=HUE)
    letra_video(c, 'ingenio', W/2, H*V(.42, .52), V(258, 470), [('cohete_02', 1.0, 'calido'), ('computadora_04', 3.0, 'cine'), ('cohete_05', 3.2, 'calido'), ('fuego_01', 1., 'calido')], cada=4, t=c.v('ingenio'))
    c.linea([V((96, 1010), (150, 860)), V((984, 1010), (1770, 860))], NAR, 6, t=c.v('ingenio')+.15, dur=.35)
# ═════ montaje: '@frase' = entra cuando se dice; '@frase-3' = 3 cuadros antes ═════
def arma():
    d = Doc('luna', AQUI); E = d.E
    E(0, g0); E('@las naves', g1, 'zoom'); E('@llevaban', g2, 'parches'); E('@con setenta', m0, ('latigo', {'eje': 'y', 'dir': 1})); E('@Una foto', f0, 'neg'); E('@pesa', f1, 'zoom'); E('@No faltó', s0); E('@Sobró', s1, 'flash')
    return d.cierra(.9)
