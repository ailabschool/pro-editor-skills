"""Ejemplo «ensayo visual de objetos + tipografía» (estilo del reel DUpVZZSDI-L, 12 fps, 1348x1080).

Genera:
  edl.json        reconstrucción con los tiempos EXACTOS del original (13 tramos, 404 cuadros = 33.7 s a 12 fps)
  edl_ailab.json  misma estructura en versión AI Lab School (Montserrat ExtraBold + serif cursiva, naranja #ff7a1a, CTA)
Uso:  python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 90 prueba.png
      python3 build_edl.py --formato 16:9   -> edl_169.json y edl_ailab_169.json (1920x1080)
      python3 build_edl.py --formato 9:16   -> edl_916.json y edl_ailab_916.json (1080x1920, recompuesto: ver VERTICAL)
      (sin argumento o --formato nativo: el 1348x1080 del original)
Todo el material se dibuja por código (kit/fx/vo_objetos_tipo.py): no hay carpeta src/. Textos propios en español.
Cada tramo anota entre paréntesis los cuadros del original que reproduce (cuadro = segundo × 12).
"""
import json, os, sys, copy

HERE = os.path.dirname(os.path.abspath(__file__))
FORMATO = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "nativo"
TAM = {"nativo": (1348, 1080, ""), "16:9": (1920, 1080, "_169"), "9:16": (1080, 1920, "_916")}
if FORMATO not in TAM:
    raise SystemExit("--formato nativo | 16:9 | 9:16")
W, H, SUF = TAM[FORMATO]
FPS = 12

# 9:16: el plugin mide todo contra el ANCHO (unidad U = ancho / 1.248) y centra la composición en el área segura.
# Aquí se aprovecha el alto: "u" agranda la unidad del plano (objeto y texto juntos) y algunos bloques se recolocan.
# Clave = número de plano (0-12). "textos" = cambios por bloque, en orden.
VERTICAL = {
    0: {"u": 1.3}, 1: {"u": 1.45}, 2: {"u": 1.5},
    4: {"u": 1.3, "desliza": [21, 24, .5, .72]},
    5: {"lado": .5},
    6: {"u": 1.35}, 7: {"u": 1.1},
    8: {"u": 1.7}, 9: {"u": 1.6, "textos": [{"x": .16}]},
    10: {"u": 1.2}, 11: {"u": 1.25},
    12: {"u": 1.6, "textos": [{"y": .37}]},
}
NEGRO = "#101010"

def plano(scene, dur, **kw):
    s = {"scene": scene, "dur": dur, "look": "none", "clean": True, "post": [{"type": "vo_acabado"}]}
    s.update(kw)
    return s

def construir(m):
    """m = estilo: fuentes, acento y textos."""
    S, I, A = m["sans"], m["ital"], m["acento"]
    def T(text, size, x, y, peso=None, **kw):
        t = {"text": text, "size": size, "x": x, "y": y, "font": S(peso) if callable(S) else S, "ifont": I, "tracking": m["tracking"]}
        t.update(kw)
        return t
    blanco = {"color": "#ffffff"}
    shots = [
        # 1 (ref 8-35) celular que gira, texto gris detrás, anillo, empuje al botón
        plano("vo_celular", 28, acento=A, textos=[T(m["t1"], .28, .10, .055, 700, color="#a9a9a9", leading=.93, capa="detras", ev=m["ev1"])]),
        # 2 (ref 36-51) luz de color que barre desde el punto, una receta por cuadro
        plano("vo_luz", 16, **({"paleta": m["paleta"]} if m.get("paleta") else {})),
        # 3 (ref 52-65) contador con resplandor + pelota
        plano("vo_contador", 14, font=S(500), **m.get("contador", {})),
        # 4 (ref 66-85) titular negro enorme en minúsculas + objeto pequeño que se acomoda abajo a la derecha
        plano("vo_titular", 20, bg="#f0f0f0",
              obj={"tipo": "foco", "h": .2, "acento": m.get("foco", "#f2c230"),
                   "path": [[0, .57, .52, -50], [1, .67, .55, -30], [2, .77, .58, -15], [3, .86, .61, -6], [4, .88, .66, 0], [6, .82, .775, 0]]},
              textos=[T(m["t4"], .215, .085, .085, 900, leading=.82, tracking=m["tracking"] - .01, ev=[1, 2, 3, 4, 5, 6])]),
        # 5 (ref 86-129 + 130-153) rollo que cae, texto a máquina, «+0.25», pausa gigante
        plano("vo_rollo", 68, pausa=44, acento=m.get("rollo", "#e9e032"), etiqueta="IA  12 EXP",
              maquina={"start": 12, "text": m["t5"], "size": .034, "font": S(500)},
              mas={"ev": [23, 34], "text": m["mas"], "color": m["mas_color"]}),
        # 6 (ref 173-199) fotos impresas que caen sobre la mesa + corte al plano inclinado
        plano("vo_mesa", 27, corte=11,
              pie=T(m["t6"], .062, 0, 0, 500, leading=.9, ev=[0, 0, 4, 7], enter="none")),
        # 7 (ref 200-247) cámara instantánea: gira, imprime, flash, desenfoque + texto con brillo
        plano("vo_camara", 48, acento=m.get("boton", "#c0392b"),
              textos=[T(m["t7"], .075, .5, .42, 500, anchor="c", leading=.95, ev=[28, 30, 32, 34], out=[44, 45, 46, 99], ital_at=37,
                        glow={"r": .03, "a": .9, "decay": 8, "start": 28, "min": .4}, **blanco)]),
        # 8 (ref 248-270) la misma cámara simplificada sobre claro + texto arriba a la izquierda con una palabra en cursiva
        plano("vo_titular", 23, bg={"grad": ["#ededed", "#e4e4e4", "#ededed"]}, piso=.53,
              obj={"tipo": "camara", "h": .6, "plana_desde": 2, "path": [[0, .69, .6, 0], [1, .71, .63, 0], [2, .73, .7, 0]],
                   "flash": [[0, 0], [2, 0], [3, .9], [9, .9], [10, 0]]},
              textos=[T(m["t8"], .16, .04, .04, 500, leading=1.0, ev=[2, 4, 5, 6, 7], ital_at=10)]),
        # 9 (ref 271-291) cortina a negro + texto blanco chico centrado con resplandor que se apaga
        plano("vo_titular", 21, bg=NEGRO, tin={"type": "vo_cortina", "frames": 2},
              textos=[T(m["t9"], .058, .5, .435, 400, anchor="c", leading=.9, ev=[1, 2, 3, 5, 7], out=[19, 21, 21, 21, 21],
                        glow={"r": .085, "a": 1.5, "decay": 9, "start": 1}, **blanco)]),
        # 10 (ref 313-335) negro, asterisco + texto pequeño arriba a la derecha (entra de gris a blanco)
        plano("vo_titular", 23, bg=NEGRO,
              textos=[T(m["t10"], .066, .585, .2, 400, leading=.92, ev=m["ev10"], enter="fade", aster=True, **blanco)]),
        # 11 (ref 336-375) pila de fotos que se duplica en diagonal + texto mono alineado a la derecha
        plano("vo_estela", 40,
              textos=[{"text": m["t11"], "size": .052, "x": .325, "y": 0, "sigue": True, "dy": .085, "anchor": "r", "font": "vt323", "tracking": 0,
                       "leading": .62, "space": .42, "color": "#e6e6e6", "enter": "none", "ev": m["ev11"]}]),
        # 12 (ref 393-444) brazo en nube de puntos, celular que estalla, texto chico arriba y grande abajo
        plano("vo_brazo", 52, dim=[49, 4, .35],
              textos=[T(m["t12a"], .05, .05, .06, 400, leading=.9, tracking=m["tracking"] - .02, ev=m["ev12a"], enter="none", **blanco),
                      T(m["t12b"], .115, .946, .735, 400, anchor="r", leading=.9, ev=[19, 20, 21, 23, 24], **blanco)]),
        # 13 (ref 446-469) cierre: dos líneas blancas centradas con cursivas, resplandor al entrar, fundido
        plano("vo_titular", 24, bg=NEGRO, dim=[17, 8, .3],
              textos=[T(m["t13"], .062, .5, .44, 400, anchor="c", leading=.97, ev=m["ev13"],
                        glow={"r": .05, "a": .9, "decay": 6, "start": 0}, **blanco)]),
    ]
    if FORMATO == "9:16":
        for n, cambios in VERTICAL.items():
            for k_, v in dict(cambios, **m.get("vertical", {}).get(n, {})).items():
                if k_ == "textos":
                    for t, c in zip(shots[n]["textos"], v):
                        t.update(c)
                else:
                    shots[n][k_] = v
        shots[7]["obj"]["path"] = [[0, .52, .6, 0], [1, .54, .63, 0], [2, .55, .7, 0]]   # la cámara clara cabe entera
    return {"w": W, "h": H, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1}, "shots": shots}

REF = {  # tipografía del original: grotesca apretada (Inter Tight, OFL) con cursiva de la MISMA familia
    "sans": lambda w: f"intertight:{w or 800}", "ital": "intertight-italic:700", "tracking": -0.06, "acento": "#e9f01a",
    "t1": "Hoy ya\nusaste\nla IA", "ev1": [8, 11, 13, 18, 18],
    "t4": "casi nunca\nlo piensas\ndos veces.",
    "t5": "Imagina que\ncada prompt\ncostara\nalgo", "mas": "+$0.25", "mas_color": "#2f7d32",
    "t6": "Cada respuesta\nvaldría más.",
    "t7": "La estética\nimporta, *obvio.*",
    "t8": "También pone\nun *límite* sano.",
    "t9": "Ahí nadie\ndispara por disparar",
    "t10": "con la IA\nes instantáneo.", "ev10": [5, 5, 6, 13, 17],
    "t11": "Algo\npasa y ya\nlo pediste", "ev11": [2, 5, 5, 11, 14, 17],
    "t12a": "Dejaríamos de pedirle\ntodo a la máquina\ncada vez que algo\npasa", "ev12a": [0, 0, 4, 10, 10, 14, 17, 22, 22, 25, 25, 29],
    "t12b": "Mejor piensa\ntú primero",
    "t13": "No dejes de *usar* *la* *IA,* claro.\nSolo úsala con más *intención.*", "ev13": [0, 1, 1, 2, 3, 3, 4, 5, 6, 7, 8, 9],
}

AILAB = dict(REF)
AILAB.update({  # Versión AI Lab School: Montserrat ExtraBold apretada + serif cursiva, naranja en luces y contadores, CTA al cierre
    "sans": lambda w: "montserrat:ExtraBold" if (w or 800) >= 600 else "montserrat:SemiBold", "ital": "instrument-italic", "tracking": -0.07,
    "vertical": {0: {"u": 1.08}, 7: {"u": 1.0}},      # Montserrat es más ancha: en 9:16 estos dos planos crecen menos
    "acento": "#ff7a1a", "paleta": ["#ff7a1a", "#ffb060", "#ffffff", "#ff4d00"], "foco": "#ff7a1a", "rollo": "#ff7a1a", "boton": "#ff7a1a",
    "contador": {"pelota": {"start": 9, "color": "#ff7a1a", "path": [[0, -.02, .80], [1, .03, .75], [2, .10, .69], [3, .2, .61], [4, .33, .58]]},
                 "simbolos": ["+", "+", "+", "×", "×", "÷", "÷", "−", "−", "+", "$", "$", "$", "$"]},
    "mas_color": "#ff7a1a",
    "t13": "Comenta *INTENCIÓN* y te mando la guía.\nSíguenos: *AI* *Lab* *School.*", "ev13": [0, 1, 2, 3, 3, 4, 4, 5, 6, 7, 8, 9],
})

if FORMATO == "9:16":      # el cierre de dos líneas largas se parte en cuatro (mismas palabras, mismos tiempos)
    REF["t13"] = "No dejes de *usar*\n*la* *IA,* claro.\nSolo úsala con\nmás *intención.*"
    AILAB["t13"] = "Comenta *INTENCIÓN*\ny te mando la guía.\nSíguenos:\n*AI* *Lab* *School.*"

if __name__ == "__main__":
    for name, m in (("edl%s.json" % SUF, REF), ("edl_ailab%s.json" % SUF, AILAB)):
        json.dump(construir(m), open(os.path.join(HERE, name), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("listo: edl%s.json, edl_ailab%s.json" % (SUF, SUF))
