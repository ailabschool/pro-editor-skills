"""«Hazla larga»: 20 s sobre contraseñas. Un guion de escenas completo del estilo corto neón, de la voz al MP4.

    python3 demo.py hoja hoja.jpg            una hoja de todo el video, sin renderizar
    python3 demo.py                          demo_corto/demo_corto.mp4 (9:16, con sonido)
    python3 demo.py 16:9                     demo_corto_169/demo_corto_169.mp4, con su propia composición

Las cuentas: 26^8 = 208,827,064,576; entre 10,000 millones por segundo (supuesto) son 21 s.
Cinco palabras sorteadas de una lista de 7,776: 7,776^5 entre lo mismo son 90 años."""
import os, sys
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, os.path.join(RAIZ, "kit", "terminal"))
from corto import *

LIB = next(p for p in (os.path.join(RAIZ, "material", "hipercorte"), os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")) if os.path.exists(p))
v = Corto("demo_corto", voz="voz.flac", palabras="palabras.json", lib=LIB, golpe="veintiún")

# gancho: dos personas recortadas, la palabra detrás, y la cifra
v.recorta(0, "veintiún", [(0, "retrato_05", .9), ("aguanta", "retrato_03", 1.)], [("CONTRASEÑA", -.2), ("AGUANTA", "aguanta")], [("Tu", .13 if V else .16, 124)])
v.cifra("veintiún", "Ocho letras", 0, 21, pie="SEGUNDOS", d=.42, t_pie="segundos", clip=("textura_02", 1., "ambar", .62), col="acento")

# el dato: ocho letras → muro de combinaciones
v.casillas("Ocho letras", "doscientos", "mariposa", t0=.05, d=.42, filas=[("Ocho letras son", .20 if V else .25, 124, "Ocho")], nota=("26 opciones en cada una", .3), tin="latigo")
v.combinaciones("doscientos", "de combinaciones", "208", "MIL MILLONES", "doscientos", "mil millones")
v.cifra("de combinaciones", "Parecen", 0, 208827064576, d=.6, clip=("calle_noche_01", .5, "verde", .8), col="verde", filas=[("de combinaciones", .655 if V else .80, 124, "combinaciones")], sy=2.6 if V else 1.6, ancho_=.86, tin="bloques")
v.clip("Parecen", "retrato_09", .6, BW, alt=[("telefono_08", .5, AMBER), ("calle_noche_02", 1., NIGHT)], paso=5, hasta=6.9, tin="glitch")

# la máquina
v.rafaga("Pero una", "prueba", [900001, "computadora_07", 900041], paso=5, looks=("none", TEAL, "none"))
v.muro("prueba", 8.6, [("codigo", 3), 900023, ("codigo", 8), "maquina_05", 900052, ("codigo", 5), "computadora_02", ("codigo", 9)], cols=2 if V else 4, cam=[(0, 1., 1.5, 1.8), (.75, 1., 2., 1.)] if V else [(0, 1.5, 1., 1.9), (.75, 2., 1., 1.)], tin="canal", paso=.02)
v.consola(8.6, "Ahora junta", [("$", "probar --todas", 0), ("=", "avance", .3, (.9, 100)), ("B", "10 MIL", .45, (HU, "anton", .15 if V else .17)), ("B", "MILLONES", .55, (HU, "anton", .12 if V else .14)), ("W", "por segundo", "por segundo", 116), ("#", "supuesto del ejemplo", 1.05)], sz=62, titulo="consola · ejemplo", **({} if V else dict(y0=.17, y1=.93)))

# la salida: cinco palabras, letra que se arma
v.rafaga("Ahora junta", "cinco", [900061, "manos_09", 900031, "fuego_02"], paso=5, looks=("none", AMBER, "none", "none"))
PAL = [("A", "LLUVIA", .12), ("T", "trompo", .40), ("P", "cobija", .66), ("C", "NUBE", .92), ("F", "tamal", 1.12)]
v.bloque("cinco", "Noventa", [("s", "cinco palabras al azar")] + ([*PAL[:2], PAL[2:4], PAL[4]] if V else [PAL[:2], PAL[2:]]), **(dict(alto=1340, y=.45) if V else {}))
v.neon("Noventa", "No la hagas", ["90", "AÑOS"] if V else ["90 AÑOS"], traza=.36, clip=(900083, 1., None, .7), ancho_=None if V else .64)

# el consejo
v.sec("No la hagas", "tension")
v.ciclo("No la hagas", "Hazla larga", "No la hagas", "RARA", "hagas", rompe=.95, tin="rasgado")
v.estira("Hazla larga", "¿Ya cambiaste", "Hazla", "LARGA", .04, d=.7, tin="latigo")
v.cierre("¿Ya cambiaste", "Sígueme", [("s", "¿Ya cambiaste"), ("N", "la tuya?")], clip=("retrato_perfil_02", 1., "violeta", .42))
v.main()
