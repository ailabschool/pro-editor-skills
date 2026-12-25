#!/usr/bin/env python3
"""Genera el EDL del mini-documental de filosofía con grabados (reconstrucción completa de DffQDSRx4Z5, 455 cuadros a 30 fps).

  python3 build_edl.py            -> edl.json        (16:9, 1280x720, mismos cortes que el original)
  python3 build_edl.py --ailab    -> edl_ailab.json  (9:16, 720x1280, versión AI Lab School)
  python3 build_edl.py --hd       -> 1920x1080 (o 1080x1920 con --ailab)
  python3 build_edl.py --formato 9:16            -> edl_916.json        (la versión base en vertical)
  python3 build_edl.py --ailab --formato 16:9    -> edl_ailab_169.json  (AI Lab School en horizontal)

Render:  python3 ../../kit/proedit.py edl.json salida.mp4      Cuadro suelto:  ... edl.json --still 180 cuadro.png
"""
import json, sys

AILAB = "--ailab" in sys.argv
HD = "--hd" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
assert FORMATO in (None, "16:9", "9:16"), "--formato 16:9 | 9:16"
VERT = (FORMATO == "9:16") if FORMATO else AILAB          # la composición depende del formato, no de la marca
if VERT:
    W, H = (1080, 1920) if HD else (720, 1280)
else:
    W, H = (1920, 1080) if HD else (1280, 720)

# ---------------------------------------------------------------- material (dominio público, ver CREDITS.md)
BUSTO = "src/busto_herakles_met252932.jpg"
BUSTO_A = "src/busto_barbado_met256323.jpg"
BUSTO_B = "src/busto_caligula_met248851.jpg"
EST_A = "src/estatua_manto_a_met257640.jpg"
EST_B = "src/estatua_manto_b_met257641.jpg"
GUERRERO = "src/estatua_guerrero_met251929.jpg"
NINFA = "src/m_ninfa.mp4"            # filmada: bronce y corona dorada a contraluz (Coverr)
CABALLO = "src/m_caballo.mp4"        # filmada: caballo dorado sobre su columna (Coverr)
TORSO = "src/torso_joven_met250556.jpg"
LAMINA = "src/lamina_durero_met336222.jpg"
HERCULES = "src/grabado_hercules_met343586.jpg"
ICARO = "src/grabado_icaro_met343580.jpg"
FAETON = "src/grabado_faeton_met343581.jpg"
TANTALO = "src/grabado_tantalo_met343579.jpg"
RIBERA = "src/pintura_ribera_met441971.jpg"
PAREJA = "src/pintura_pareja_met437869.jpg"
FORO = "src/grabado_foro_piranesi_met363420.jpg"
VELAZQUEZ = "src/pintura_velazquez_met437875.jpg"
CARRACCI = "src/pintura_carracci_met435852.jpg"
CABALLOS = "src/m_caballos.mp4"         # filmada: manada al galope (Coverr)
HURACAN = "src/huracan_nasa.jpg"
TIERRA = "src/tierra_nasa.jpg"

# ---------------------------------------------------------------- paleta y texto (propios)
if AILAB:
    PAPEL, CREMA, TINTA, ACENTO = "#ffffff", "#ffffff", "#0a0a0a", "#ff7a1a"
    TIT = dict(lineas=["EL ARTE DE", "PREGUNTAR"], fuente="montserrat_black", tam=[.034, .074] if VERT else [.026, .056], tracking=-.02, tracking_chica=.14, wght=None)
    SUB = dict(fuente="montserrat", tam=.04, y=.72 if VERT else .9)
    SUBS = ["La única ventaja real", "es saber qué preguntar"]
    LOGO_STOPS = ["#7a3306", "#ff7a1a", "#ffe9d6"]
    ETIQUETA = "Práctica"
else:
    PAPEL, CREMA, TINTA, ACENTO = "#fcf9fd", "#fef7f2", "#0b0b0b", "#ffffff"
    TIT = dict(lineas=["EL ARTE DE", "APRENDER"], tam=[.036, .072] if VERT else [.027, .054], tracking=.02, tracking_chica=.07, wght=600)
    SUB = dict(tam=.05 if VERT else .04, y=.72 if VERT else .905)
    SUBS = ["La única ventaja real", "es saber qué preguntar"]
    LOGO_STOPS = ["#2c0a4a", "#8a3fc0", "#f0d2fb"]
    ETIQUETA = "Práctica"

def V(h, v):
    """valor para 16:9 / valor para 9:16 (en vertical no hay empujes repetidos: zoom fijo)."""
    return v if VERT else h


shots = []


def S(scene, dur, **kw):
    d = {"scene": scene, "dur": dur, "clean": True}
    d.update(kw)
    shots.append(d)
    return d


def titulo(dur, **kw):
    a = dict(TIT); a.update(papel=PAPEL, tinta=TINTA); a.update(kw)
    return S("hf_titulo", dur, **a)


def blanco(dur):
    return S("hf_liso", dur, color=PAPEL)


def negro(dur):
    return S("hf_liso", dur, color="#000000")


# ================================================================ 0-25  título con manchas de tinta
titulo(1, escala=V(2.9, 1.2), caja="blanca", caja_w=V(.80, .9), caja_h=V(.86, .3))                 # 0   título grande en caja blanca
titulo(1, escala=V(1.15, 1.0), caja="negra", caja_w=V(.355, .78), caja_h=V(.38, .16))                  # 1   caja negra, título blanco
titulo(1)                                             # 2   título chico limpio
titulo(1, manchas=11, nivel="fuerte")                 # 3   salpicadura fuerte (1 cuadro)
titulo(4, manchas=12, nivel="leve")                   # 4-7 motas
titulo(3, manchas=13, nivel="media")                  # 8-10
titulo(4, manchas=14, nivel="media")                  # 11-14
titulo(4, manchas=15, nivel="media")                  # 15-18
titulo(2, manchas=16, nivel="fuerte")                 # 19-20
titulo(1, escala=1.3, negativo=True)                  # 21  negativo
titulo(2, escala=1.3)                                 # 22-23
titulo(1, escala=1.3, negativo=True)                  # 24
titulo(1, escala=1.3)                                 # 25

# ================================================================ 26-44  láminas sobre blanco y crema
S("hf_lamina", 4, src=BUSTO, modo="grabado", papel=PAPEL, alto=.68, cx=.502, cy=.488, asentar=1, lineas=90)   # 26-29 busto a buril
blanco(1)                                                                                                    # 30
S("hf_lamina", 2, src=LAMINA, modo="lleno", zoom=1.0, foco=[.5, .42])                                         # 31-32 lámina a cuadro
S("hf_lamina", 3, src=LAMINA, modo="hoja", papel=PAPEL, alto=.82, cy=.5)                                      # 33-35 la hoja chica
S("hf_lamina", 1, src=LAMINA, modo="hoja", papel=PAPEL, alto=.69, cy=.507, dx=-.19 if not VERT else -.3)     # 36    se va a la izquierda
ESP_HOJA = dict(vertical=True, flipy=True, grosor=.0016, color="#222222", margen=.03)
LAM_ESP = dict(src=HERCULES, modo="tinta", papel=CREMA, alto=.60, cy=.49, espiral=ESP_HOJA, marca=True, zona=[.04, .03, .96, .93])
S("hf_lamina", 3, **LAM_ESP)                                                                                 # 37-39 grabado + espiral áurea
S("hf_lamina", 1, negativo=True, **LAM_ESP)                                                                  # 40    negativo
S("hf_lamina", 4, **LAM_ESP)                                                                                 # 41-44

# ================================================================ 45-80  fuga de luz, grabado en B/N con etiqueta, pintura oscura
S("hf_fuga", 2, tipo="destello", seed=1)                                                                     # 45-46
S("hf_plano", 18, src=TANTALO, tono="bn_duro", zoom=V([1.12, 1.2], 1.0), foco=[.5, .5], pasos=4, desenfoque=1, sobre=[6, 8],
  etiqueta=dict(texto=ETIQUETA, x=.22 if not VERT else .3, y=.39, tam=.034))                                 # 47-64
S("hf_fuga", 2, tipo="humo", seed=2)                                                                         # 65-66
blanco(3)                                                                                                    # 67-69
S("hf_plano", 11, src=RIBERA, tono="bn_pintura", zoom=V([1.0, 1.05], 1.0), foco=[.45, .36], gain=[.85, 1.2])  # 70-80

# ================================================================ 81-193  ventana de película, bustos y esculturas
VENT = dict(w=.681, h=.728) if not VERT else dict(w=.9, h=.3)
S("hf_plano", 21, src=CABALLOS, tono="bn_suave", ventana=VENT, zoom=1.0, foco=[.5, .45], **{"in": 0.0})       # 81-101
S("hf_plano", 7, src=BUSTO_A, tono="calido", encaje="alto", zoom=V(1.75, 1.15), foco=[.5, .5], temblor=.0015)                        # 102-108
S("hf_plano", 9, src=BUSTO_B, tono="calido", encaje="alto", zoom=V(2.1, 1.3), foco=[.5, .42], temblor=.004)                           # 109-117
S("hf_plano", 17, src=CABALLO, tono="museo", zoom=V([3.0, 3.12], [2.35, 2.45]), foco=V([.70, .44], [.71, .43]), speed=1.0)                              # 118-134 escultura FILMADA
S("hf_plano", 59, src=NINFA, tono="museo", zoom=V([1.25, 1.36], [1.12, 1.2]), foco=V([.26, .52], [.13, .5]), speed=1.0)   # 135-193 escultura FILMADA, limpia: nada pegado encima

# ================================================================ 194-209  ráfaga de la espiral áurea (16 cuadros)
CAJA = [.06, .03, .96, .97] if not VERT else None
def esp(**kw):
    e = dict(caja=CAJA) if CAJA else dict(alto=.86, vertical=True, cy=.5)
    e.update(kw)
    return e
BR = dict(estilo="brillo", grosor=.004, color=ACENTO)
S("hf_lamina", 2, src=ICARO, modo="tinta", papel="#aeb296", alto=V(1.25, 1.0), cy=.56, espiral=esp(pegada=False, grosor=.0022))        # 194-195 grabado sobre verde crema
S("hf_plano", 1, fondo="#151e25", espiral=esp(cuadros=False, **BR))                                                           # 196 espiral luminosa sobre azul noche
S("hf_plano", 2, fondo="#151e25", espiral=esp(cuadros=False, grosor=.0014, color="#c9ced4"))                                  # 197-198 línea fina
S("hf_plano", 1, src=HURACAN, tono="nube", zoom=V(1.05, 1.25), foco=V([.5, .5], [.667, .584]), espiral=esp(grosor=.0024, color="#0c0c0c"))                                          # 199 huracán, línea negra
S("hf_plano", 2, src=HURACAN, tono="nube", zoom=V(1.05, 1.25), foco=V([.5, .5], [.667, .584]), espiral=esp(**BR))                                                                   # 200-201 huracán, línea luminosa
S("hf_plano", 2, src=VELAZQUEZ, rot=90, zoom=1.25, foco=[.38, .5], espiral=esp(**BR))                                         # 202-203 pintura girada
S("hf_lamina", 1, src=FAETON, modo="tinta", papel=CREMA, alto=V(.92, .62), cx=V(.42, .5), espiral=esp(pegada=False, grosor=.0022, flipx=True), marca=False)   # 204
S("hf_plano", 1, src=TIERRA, tono="cosmos", zoom=1.2, espiral=esp(grosor=.003, color="#f2c230" if not AILAB else ACENTO))                    # 205 línea amarilla
S("hf_plano", 1, src=TIERRA, tono="cosmos", zoom=1.2, mezcla=dict(src=FAETON, alpha=.62, zoom=.9), espiral=esp(**BR))                        # 206 mezcla
S("hf_lamina", 1, src=FAETON, modo="tinta", papel=CREMA, alto=V(.92, .62), cx=V(.42, .5), espiral=esp(pegada=False, grosor=.0022, flipx=True), marca=False)   # 207
S("hf_plano", 1, src=CARRACCI, rot=270, zoom=1.2, foco=[.5, .5], espiral=esp(**BR))                                           # 208
S("hf_lamina", 1, src=FAETON, modo="tinta", papel=CREMA, alto=V(.92, .62), cx=V(.42, .5), espiral=esp(pegada=False, grosor=.0022, flipx=True), marca=False)   # 209

# ================================================================ 210-257  torso en B/N, ojos, letras doradas, inscripción
S("hf_fuga", 2, tipo="destello", seed=3)                                                                     # 210-211
negro(2)                                                                                                     # 212-213
S("hf_plano", 16, src=TORSO, tono="bn_negro", encaje="alto", zoom=V([2.3, 2.4], 1.9), foco=[.5, V(.3, .26)], gain=[.85, 1.15])   # 214-229
S("hf_fuga", 2, tipo="humo", seed=4, tinte="#9fb0b8", nivel=40)                                              # 230-231
blanco(3)                                                                                                    # 232-234
OJOS = dict(src=PAREJA, tono="oscuro", foco=[.425, .30])
ZO = 4.2 if not VERT else 2.6
S("hf_plano", 2, zoom=ZO, gain=1.9, **OJOS)                                                                 # 235-236
S("hf_plano", 2, zoom=ZO, gain=1.2, **OJOS)                                                                   # 237-238
S("hf_letras", 1, seed=1)                                                                                    # 239
S("hf_plano", 1, zoom=ZO, gain=1.2, **OJOS)                                                                   # 240
S("hf_letras", 1, seed=1)                                                                                    # 241
S("hf_plano", 1, zoom=ZO, gain=1.2, **OJOS)                                                                   # 242
S("hf_letras", 2, seed=1)                                                                                    # 243-244
S("hf_plano", 6, zoom=ZO, gain=1.3, inscripcion=dict(seed=4), **OJOS)                                         # 245-250 inscripción en piedra mezclada
S("hf_plano", 3, zoom=ZO, gain=1.2, **OJOS)                                                                   # 251-253
S("hf_plano", 1, zoom=ZO * 1.25, gain=2.1, **OJOS)                                                          # 254
S("hf_fuga", 1, tipo="destello", seed=5, trazo=[-.2, .1, .05, .9], nivel=70)                                 # 255
negro(2)                                                                                                     # 256-257

# ================================================================ 258-378  grabado sepia + emblema + subtítulo
S("hf_emblema", 121, src=FORO, tono="sepia", zoom=V(1.25, 1.45), foco=[.5, V(.55, .45)], diam=.365,
  color="#ffffff" if not AILAB else ACENTO, parpadeo=[1, 0, 1, 0, 1, 1, 0, 1, 0], alpha=[.3, 1.0, 30], sub=SUB,
  subs=[dict(desde=28, hasta=80, texto=SUBS[0]), dict(desde=80, hasta=121, texto=SUBS[1], entra=1)])

# ================================================================ 379-454  negro y logotipo
negro(20)                                                                                                    # 379-398
LG = dict(diam=.646, escala=[1.145, 1.0], asienta=15, entra=3, stops=LOGO_STOPS)
if AILAB:
    LG.update(diam=.5, cy=.42, escala=[1.0, 1.0], textos=[
        dict(texto="AI LAB SCHOOL", tam=.05, y=V(.775, .66), fuente="montserrat_black", tracking=.04, desde=4),
        dict(texto="Comenta IDEA y síguenos", tam=.032, y=V(.865, .72), fuente="montserrat_medium", color="#ff7a1a", desde=14)])
elif VERT:
    LG.update(diam=.56, cy=.47)                             # en vertical el logo queda dentro del área segura
S("hf_logo", 56, **LG)                                                                                       # 399-454

edl = {"w": W, "h": H, "fps": 30, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}, "shots": shots}
out = "edl_ailab" if AILAB else "edl"
if VERT != AILAB:                                           # formato distinto al nativo de la variante
    out += "_916" if VERT else "_169"
out += ".json"
json.dump(edl, open(out, "w"), ensure_ascii=False, indent=1)
print(out, sum(s["dur"] for s in shots), "cuadros,", len(shots), "planos,", f"{W}x{H}")
