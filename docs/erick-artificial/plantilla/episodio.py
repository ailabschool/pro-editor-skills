"""Plantilla de un corto de Erick Artificial. Corre tal cual con la voz de ejemplo del repo (20 s), para ver el orden de las escenas.

    python3 episodio.py edl                 lista de planos; no dibuja nada
    python3 episodio.py hoja hoja.jpg 12    todo el video en una hoja
    python3 episodio.py finales fin.jpg     último cuadro de cada escena de letra
    python3 episodio.py                     episodio/episodio.mp4

Para un episodio nuevo: copia esta carpeta fuera del repo, pon tu voz, tu palabras.json y tus clips, ajusta RAIZ, VOZ y LIB,
y cambia las frases. Una escena entra cuando la voz dice su frase; si la voz no la dice, el programa se detiene y avisa.
La marca sale de marca.json, en esta misma carpeta. Qué escena usar para cada frase: ../MAPA-DE-SKILLS.md; en qué orden: ../MONTAJES.md."""
import os, sys
RAIZ = os.environ.get("PRO_EDITOR") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
sys.path.insert(0, os.path.join(RAIZ, "kit", "terminal"))
from corto import *
import datos, trazo2        # las escenas de datos (v.dato) y las láminas (v.escena) del mapa

VOZ = os.path.abspath(os.path.join(RAIZ, "examples", "corto_neon"))        # carpeta con voz.flac y palabras.json
LIB = os.path.abspath(os.path.join(RAIZ, "material", "hipercorte"))        # carpeta con tus clips
v = Corto("episodio", voz=f"{VOZ}/voz.flac", palabras=f"{VOZ}/palabras.json", lib=LIB, golpe="veintiún")

# 1 · GANCHO (0 a 3 s): persona recortada con contorno naranja y palabra gigante detrás, ya formada en el cuadro 0
v.recorta(0, "veintiún", [(0, "retrato_05", .9)], [("CONTRASEÑA", -.2), ("AGUANTA", "aguanta")], [("Tu", .13, 124)])
v.cifra("veintiún", "Ocho letras", 0, 21, pie="SEGUNDOS", d=.42, t_pie="segundos", clip=("textura_02", 1., "ambar", .62), col="acento")

# 2 · QUÉ PASÓ: el dato, con una toma real en medio para que no sean tres negras seguidas
v.casillas("Ocho letras", "doscientos", "mariposa", t0=.05, d=.42, filas=[("Ocho letras son", .20, 124, "Ocho")], tin="latigo")
v.combinaciones("doscientos", "de combinaciones", "208", "MIL MILLONES", "doscientos", "mil millones")
v.clip("de combinaciones", "retrato_09", .6, BW, alt=[("telefono_08", .5, AMBER), ("calle_noche_02", 1., NIGHT)], paso=5, hasta=6.9, tin="glitch")

# 3 · LA SORPRESA, en modo terminal: relámpago, monitores y consola (nunca más de dos pantallas seguidas)
v.rafaga("Pero una", "prueba", [900001, "computadora_07", 900041], paso=5, looks=("none", TEAL, "none"))
v.muro("prueba", 8.6, [("codigo", 3), 900023, ("codigo", 8), "maquina_05", 900052, ("codigo", 5)], cols=2, cam=[(0, 1., 1.5, 1.8), (.75, 1., 1.5, 1.)], tin="canal", paso=.02)
v.consola(8.6, "Ahora junta", [("$", "probar --todas", 0), ("=", "avance", .3, (.9, 100)), ("B", "10 MIL", .45, (HU, "anton", .15)), ("B", "MILLONES", .55, (HU, "anton", .12)), ("W", "por segundo", "por segundo", 116), ("#", "supuesto del ejemplo", 1.05)], sz=62, titulo="consola · ejemplo")

# 4 · EL CONCEPTO: letra que se arma con la voz y el dato que se queda, en neón
v.rafaga("Ahora junta", "cinco", [900061, "manos_09", 900031], paso=5, looks=("none", AMBER, "none"))
v.bloque("cinco", "Noventa", [("s", "cinco palabras al azar"), ("A", "LLUVIA", .12), ("T", "trompo", .40), [("P", "cobija", .66), ("C", "NUBE", .92)]], alto=1340, y=.45)
v.neon("Noventa", "No la hagas", ["90", "AÑOS"], traza=.36, clip=(900083, 1., None, .7))

# 5 · TU NEGOCIO Y REMATE: una palabra que cicla tipografías y otra que crece. Sin `rompe`: nada se tacha
v.sec("No la hagas", "tension")
v.ciclo("No la hagas", "Hazla larga", "No la hagas", "RARA", "hagas", tin="bloques")
v.estira("Hazla larga", "¿Ya cambiaste", "Hazla", "LARGA", .04, d=.7, tin="latigo")

# 6 · CIERRE: pregunta → sígueme → (cursos → consultoría, si la voz los dice) → firma
v.cierre("¿Ya cambiaste", "Sígueme", [("s", "¿Ya cambiaste"), ("N", "la tuya?")], clip=("retrato_perfil_02", 1., "violeta", .42))
if any(w["w"].lower().startswith("consultor") for w in v.words):
    v.bloque("Los cursos", "y para consultoría", [("s", "Los cursos de"), ("A", "AI LAB SCHOOL", .5), ("T", "están en mi perfil")])
    v.bloque("y para consultoría", v.vend + .12, [("s", "y para consultoría"), ("N", "MENSAJE DIRECTO", "escríbeme")])
v.main()
