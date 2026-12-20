"""Reconstrucción completa (12.8 s, 320 cuadros, 1080×1920, 25 fps) del formato «Storyboard vs Final Video» del reel
DfMzGyNBdUH con pares propios sobre aprender IA. El boceto de cada par se genera por código a partir del plano final
(kit/fx/bf_boceto_final.py → bf_boceto). Material: dominio público o generado (ver CREDITS.md).

Uso:  python3 build_edl.py            → edl.json        (réplica del formato, etiquetas en fuente pixel)
      python3 build_edl.py --ailab    → edl_ailab.json  (versión 9:16 AI Lab School: Montserrat, naranja/negro/blanco, CTA)
      python3 build_edl.py [--ailab] --formato 16:9  → edl_169.json / edl_ailab_169.json (1920×1080, tarjetas apaisadas)
      python3 ../../kit/proedit.py edl.json out.mp4      (o --still 60 s.png)
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
AILAB = "--ailab" in sys.argv
# --formato 16:9 → edl_169.json / edl_ailab_169.json (1920×1080). Los pares no cambian: el plugin pone las dos tarjetas
# apaisadas (boceto 768×432 a la izquierda, final 1027×578 a la derecha, bordes de abajo alineados), mide etiquetas y
# título con el lado corto y sube el título encima del boceto. Solo se ajusta aquí el texto dentro de las tarjetas.
H169 = "--formato" in sys.argv and sys.argv[sys.argv.index("--formato") + 1] == "16:9"
NARANJA = "#ff7a1a"
VUELO = ["src/pintura_segadores.jpg", "src/pintura_cielo.jpg", "src/mapa_monte.jpg", "src/grabado_imprenta.jpg",
         "src/manuscrito_2.jpg", "src/pintura_musicos.jpg"]

# Cada par: f = cuadro donde corta el FINAL; fb = cuadro donde corta el BOCETO (medido: casi siempre el mismo; +2 y +1 en
# los pares 2 y 3, −1 en el 8). clave = cuadro local del final del que se saca el boceto. Las duraciones son las del reel.
pares = [
    # 1 · 0–12: palabra que cambia de color cada 1–2 cuadros (gancho)
    {"f": 0, "clave": 5, "boceto": {"filas": [0.36, 0.64], "sombreado": 0.2, "rayado_fondo": 0},
     "planos": [{"gen": "palabra", "dur": 13, "texto": "Aprende", "cadencia": 0,
                 **({"pasos": [[2, "#0b0b0b", "#ffffff", 0.18], [1, "#0b0b0b", "#ffffff", 1], [2, "#0b0b0b", NARANJA, 1],
                               [2, "#0b0b0b", "#ffffff", 1], [2, NARANJA, "#0b0b0b", 1], [1, "#0b0b0b", NARANJA, 1],
                               [2, "#f2f2f2", "#0b0b0b", 1], [9, "#0b0b0b", NARANJA, 1]]} if AILAB else {})}]},
    # 2 · 13–43: archivo (mano en la consola SAGE, 1956) con empuje lento
    {"f": 13, "fb": 15, "clave": 10,
     "planos": [{"src": "src/manos_consola.mp4", "dur": 31, "in": 1.9, "cam": {"s": [1.0, 1.16]}, "look": "none"}]},
    # 3 · 44–86: pintura; a los 24 cuadros salta a un encuadre cerrado y entra la palabra en serif cursiva con arco punteado
    {"f": 44, "fb": 45, "clave": 30,
     "planos": [{"src": "src/pintura_musicos.jpg", "dur": 24, "cam": {"s": [1.0, 1.12], "x": [0.02, 0.02], "ease": "out"}, "look": "none"},
                {"src": "src/pintura_musicos.jpg", "dur": 19, "cam": {"s": [1.38, 1.46], "x": [0.10, 0.11], "y": [0.06, 0.06], "ease": "out"},
                 "look": "none", "textos": [{"t": "Práctica", "fuente": "serif", "size": 0.13, "x": 0.27, "y": 0.13, "en": 0,
                                             "fade": 4, "arco": [0.46, 0.34]}]}]},
    # 4 · 87–108: interfaz generada con barra de progreso
    {"f": 87, "clave": 10, "boceto": {"sombreado": 0.45},
     "planos": [{"gen": "terminal", "dur": 22, "lineas": ["ENTRENANDO", "TU MODELO"], "de": 40, "a": 62,
                 **({"fondo": "#f2f2f2", "puntos": "#dddddd", "relleno": "#0b0b0b"} if AILAB else {})}]},
    # 5 · 109–142: estallido de 5 cuadros (paleta nueva en 110, 112 y 113) y luego imágenes que salen volando
    {"f": 109, "clave": 27, "boceto": {"detalle": 0.8},
     "planos": [{"gen": "estallido", "dur": 5, "cadencia": 0, "texto": "¡LISTO!",
                 **({"paletas": [[1, NARANJA, "#0b0b0b", "#ffffff"], [2, "#ffffff", NARANJA, "#0b0b0b"],
                                 [1, NARANJA, "#ffffff", "#0b0b0b"], [1, "#0b0b0b", NARANJA, "#ffffff"]]} if AILAB else {})},
                {"gen": "vuelo", "dur": 29, "srcs": VUELO, "n": 14,
                 **({"abajo": "#3a1c06"} if AILAB else {})}]},
    # 6 · 143–178: archivo en primer plano (19 cuadros) y corte al botón que se oprime (17 cuadros)
    {"f": 143, "clave": 9,
     "planos": [{"src": "src/cohete.mp4", "dur": 19, "in": 0.6, "cam": {"s": [1.0, 1.14]}, "look": "none"},
                {"gen": "boton", "dur": 17, "texto": "Empezar hoy",
                 **({"color": "#e56a10", "color_on": NARANJA} if AILAB else {})}]},
    # 7 · 179–244: un mismo material con tres encuadres (cortes internos en 203 y 223); cada uno llega desenfocado y se asienta
    {"f": 179, "clave": 12,
     "planos": [{"src": "src/tierra.mp4", "dur": 24, "in": 0.2, "aterriza": 9, "cam": {"s": [1.12, 1.0], "ease": "out"}, "look": "none",
                 "textos": [{"t": "Datos", "fuente": "sans", "size": 0.085, "x": 0.70, "y": 0.30, "en": 6, "fade": 5, "deriva": -0.03}]},
                {"src": "src/tierra.mp4", "dur": 20, "in": 1.2, "aterriza": 7, "cam": {"s": [1.75, 1.6], "x": [0.22, 0.16], "y": [-0.1, -0.1], "ease": "out"},
                 "look": "none", "textos": [{"t": "Modelo", "fuente": "sans", "size": 0.085, "x": 0.28, "y": 0.28, "en": 3, "fade": 5, "deriva": 0.03}]},
                {"src": "src/tierra.mp4", "dur": 22, "in": 2.1, "aterriza": 7, "cam": {"s": [1.5, 1.32], "x": [-0.2, -0.14], "y": [0.12, 0.1], "ease": "out"},
                 "look": "none", "textos": [{"t": "Criterio", "fuente": "sans", "size": 0.085, "x": 0.68, "y": 0.20, "en": 3, "fade": 5, "deriva": -0.03}]}]},
    # 8 · 245–283: objeto generado casi quieto sobre degradado cálido (el boceto corta 1 cuadro antes)
    {"f": 245, "fb": 244, "clave": 20, "boceto": {"sombreado": 0.5, "rayado_fondo": 0.2},
     "planos": [{"gen": "objeto", "dur": 39, **({"centro": "#ff9a3d", "borde": "#d95f08"} if AILAB else {})}]},
    # 9 · 284–319: cierre negro con icono de píxeles; la palabra entra con el corte y el remate 8 pasos después
    {"f": 284, "clave": 30, "boceto": {"filas": [0.30, 0.74], "sombreado": 0.3, "rayado_fondo": 0},
     "planos": [{"gen": "cierre", "dur": 36,
                 **({"texto": "Comenta BOCETO", "remate": "y síguenos", "color_remate": NARANJA, "oro": NARANJA, "oro_luz": "#ffa257",
                     "oro_sombra": "#c95a0c", "fuente": "Montserrat-ExtraBold.ttf", "size": 0.082, "size_remate": 0.082}
                    if AILAB else {"texto": "Sigue", "remate": "APRENDIENDO"})}]},
]

escena = {"scene": "bf_comparativa", "dur": 320, "look": "none", "clean": True, "cam": {"s": [1.0, 1.0]}, "pares": pares,
          "etiquetas": {"boceto": "Boceto", "final": "Video final"}}
if AILAB:
    escena.update({
        "etiquetas": {"boceto": "Boceto", "final": "Video final", "fuente": "Montserrat-ExtraBold.ttf", "tracking": 0.0,
                      "size_boceto": 0.027, "size_final": 0.033, "dx_boceto": 0, "dx_final": 0},
        "borde": {"color": NARANJA, "px": 3}, "borde_boceto": {"color": "#ffffff", "px": 0},
        "fondo": {"color": "#0a0a0a", "panel": False, "reticula": {"paso": 0.0625, "color": "#161616"}},
        "titulo": {"t": ["De boceto a video", "con IA"], "colores": ["#ffffff", NARANJA], "hasta": 62, "y": 0.085, "size": 0.040},
    })
if H169:
    for par in pares:                       # textos sobre el material: un poco mayores en la tarjeta apaisada
        for pl in par["planos"]:
            for tx in pl.get("textos", []):
                tx["size"] = round(tx["size"] * 1.25, 4)
    if AILAB:
        escena["titulo"].update({"y": 0.10})
edl = {"w": 1920 if H169 else 1080, "h": 1080 if H169 else 1920, "fps": 25,
       "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
       "shots": [escena]}
out = os.path.join(HERE, ("edl_ailab" if AILAB else "edl") + ("_169" if H169 else "") + ".json")
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("escrito", out, "· cuadros:", sum(s["dur"] for s in edl["shots"]))
