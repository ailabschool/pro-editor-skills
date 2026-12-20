"""Reconstrucción completa (175 cuadros, 23.976 fps) del reel DfSJ2P5hE-3 «portal en el iris» -> edl.json.
Tiempos, radios y cadencia medidos cuadro a cuadro (references/DfSJ2P5hE-3/analisis.md).

  python3 build_edl.py            # reconstrucción fiel (sin borde ni texto)
  python3 build_edl.py --ailab    # versión AI Lab School: aro naranja #ff7a1a + una palabra en Montserrat en el gancho
  python3 build_edl.py --formato 9:16 [--ailab]   # vertical 1080×1920 -> edl_916.json / edl_ailab_916.json
  python3 ../../kit/proedit.py edl.json --still 44 cuadro.png
  python3 ../../kit/proedit.py edl.json salida.mp4
"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__))
AILAB = "--ailab" in sys.argv
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "16:9"
assert FORMATO in ("16:9", "9:16"), "--formato 16:9 | 9:16"
V = FORMATO == "9:16"       # en vertical el plugin mide radios y barrido contra el ancho (lado corto): RADIO y PAN no cambian

# ---- cámara: radio de la pupila/ventana en altos de cuadro (escala del ojo = r / 0.117)
RADIO = [[0, .117], [8, .117], [22, .118], [23, .119], [32, .131],                       # espera con respiración (+1 %)
         [36, .212], [38, .272], [40, .320], [42, .372], [44, .420], [46, .455], [48, .523], [52, .616], [54, .675],
         [56, .694], [57, .745], [59, .764], [60, .780],                                # empuje: ~+0.0235 H por cuadro
         [118, .820], [120, .790], [122, .763], [124, .717], [126, .690], [128, .651], [130, .617], [132, .567],
         [134, .535], [136, .502], [138, .464], [140, .423], [142, .386], [144, .345], [146, .314], [147, .296],
         [148, .277], [149, .256], [150, .238], [151, .207], [152, .180], [153, .161], [154, .145], [155, .130],
         [156, .117], [174, .117]]                                                      # regreso: ~-0.0185 H por cuadro
# ---- látigo vertical (en altos de cuadro): piel/ceja arriba -> ojo en 5 cuadros, y de vuelta al final
PAN = [[0, 1.5], [3, 1.47], [4, 1.2], [5, .62], [6, .30], [7, .08], [8, 0], [166, 0], [167, .08], [168, .30], [169, .62],
       [170, 1.2], [171, 1.47], [174, 1.5]]

def tres(f, item, vars_=("pos", "neg", "pos"), paso=2, zs=(1, 1, 1)):
    """Un plano de la ráfaga = 3 variantes × 2 cuadros."""
    return [[f + j * paso, dict(item, var=v, **({"z": zs[j]} if zs[j] != 1 else {}))] for j, v in enumerate(vars_)]

S = "src/"
VENAS_A = {"gen": "venas", "seed": 3}
VENAS_B = {"gen": "venas", "seed": 8, "raices": [[-.05, .1, .45]], "grosor": .09}
MULT = {"gen": "multitud"}
TUNEL = {"gen": "tunel"}
COSTILLAS = {"gen": "imagen", "src": S + "cma_140473.jpg", "recorte": [.0, .05, .55, .95], "espejo": True}
DESNUDOS = {"gen": "imagen", "src": S + "cma_143142.jpg", "recorte": [.05, .08, .95, .92]}
ESQUELETOS = {"gen": "imagen", "src": S + "cma_157194.jpg", "recorte": [.02, .05, .98, .9], "inv": True}

C = []
# -- entrada: la pupila parpadea blanco/negro/blanco y se vuelve ventana (cada imagen dura 2 cuadros)
C += [[23, {"gen": "blanco"}], [24, {"gen": "negro"}], [25, {"gen": "blanco"}]]
C += [[26, {"gen": "marmol", "seed": 1}], [28, {"gen": "marmol", "seed": 1, "var": "neg"}], [30, {"gen": "marmol", "seed": 4}]]
C += tres(32, VENAS_A)
C += tres(38, {"gen": "nube"})
C += tres(44, MULT) + [[50, dict(MULT, seed=5)], [52, dict(MULT, seed=5, var="neg")], [54, dict(MULT, seed=5)]]
C += [[56, {"gen": "ojo_ascii"}], [57, {"gen": "ojo_ascii", "var": "neg"}], [59, {"gen": "ojo_ascii"}]]
# -- ráfaga a cuadro completo (61-117): 6 cuadros por plano = positivo / negativo (o gris) / positivo, 2 cuadros cada uno
C += [[61, {"gen": "ojo_puntos"}], [63, {"gen": "ojo_puntos", "var": "neg"}], [65, {"gen": "ojo_puntos", "z": 1.25}], [66, {"gen": "ojo_puntos", "z": 1.5}]]
C += [[67, {"gen": "malla", "z": 1.18}], [68, {"gen": "malla", "z": 1.05}], [69, {"gen": "malla", "var": "neg"}], [71, {"gen": "malla", "z": .97}]]
C += [[73, {"gen": "manos_lineas", "z": 1.3, "blur": .004}], [74, {"gen": "manos_lineas"}], [75, {"gen": "manos_lineas", "var": "neg"}], [77, {"gen": "manos_lineas"}]]
C += tres(79, {"gen": "figura_ondas"})
C += [[85, dict(ESQUELETOS, recorte=[.3, .05, .8, .6])],                                   # 7 cuadros: disolvencia y simetría
      [86, dict(ESQUELETOS, recorte=[.3, .05, .8, .6], mezcla=[dict(COSTILLAS, duotono=["#4a0f1e", "#f2ecec"]), .6])],
      [87, dict(COSTILLAS, duotono=["#4a0f1e", "#f2ecec"])], [88, COSTILLAS], [89, dict(COSTILLAS, bulto=.2)],
      [90, dict(COSTILLAS, var="neg", z=1.25)], [91, dict(COSTILLAS, var="neg")]]
C += [[92, dict(DESNUDOS, duotono=["#d8402a", "#1a2230"], inv=True)], [94, dict(DESNUDOS, var="osc")], [96, dict(DESNUDOS, pct=[20, 99])]]
ACC = [[.3, .5, .42, "#b3261e", .85], [.72, .4, .4, "#3f6fb5", .8]]
C += [[98, dict(ESQUELETOS, acentos=ACC)], [100, ESQUELETOS], [102, dict(ESQUELETOS, var="osc")]]
C += [[104, TUNEL], [106, dict(TUNEL, var="gris")], [108, dict(TUNEL, var="neg")]]
C += [[110, {"gen": "termico"}], [112, {"gen": "termico", "var": "osc"}], [114, {"gen": "termico", "var": "negc"}]]
C += [[116, {"gen": "rayosx"}]]
# -- regreso: la imagen vuelve a ser ventana (118) y encoge dentro de la pupila
C += [[118, {"gen": "rayosx", "var": "gris"}], [120, {"gen": "rayosx", "var": "negc"}]]
f = 122
for base in (VENAS_A, VENAS_B, VENAS_A, VENAS_B):
    C += tres(f, base, ("pos", "neg", "pos") if base is VENAS_A else ("pos", "neg", "pos")); f += 6
C += [[146, TUNEL], [148, dict(TUNEL, var="gris")], [150, {"gen": "termico", "var": "osc"}]]

shot = {"scene": "ip_portal", "dur": 175, "look": "none",
        "ojo": {}, "radio": RADIO, "pan": PAN, "ventana": [23, 152], "lleno": [61, 118], "contenido": C, "dentado": .018,
        "finish": {"vignette": 0, "grain": .012, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}}
edl = {"w": 1920, "h": 1080, "fps": 23.976, "finish": {"vignette": 0, "grain": .012, "bloom": 0, "soft": 0, "ca": 0, "cap": 1},
       "shots": [shot]}
if AILAB:
    shot["borde"] = {"color": "#ff7a1a", "px": .007, "brillo": .5}
    # una sola palabra, solo en el gancho (cuadros 8-22, antes de que la pupila se abra)
    shot["gfx"] = [{"type": "title", "text": "MIRA", "size": .15, "weight": "Black", "color": "#ffffff", "x": .5, "y": .8,
                    "start": 8, "dur": 15, "fade_in": 2, "fade_out": 0, "tracking": -.02, "shadow": .06}]
if V:
    edl["w"], edl["h"] = 1080, 1920
    for g in shot.get("gfx", []):                          # el título del motor va en fracción del alto: mitad de tamaño y dentro del área segura
        g.update(size=.085, y=.7)
out = os.path.join(D, ("edl_ailab" if AILAB else "edl") + ("_916" if V else "") + ".json")
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("escrito", out, "| cambios de contenido:", len(C))
