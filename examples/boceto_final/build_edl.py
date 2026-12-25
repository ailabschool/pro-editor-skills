"""«Primero fue un rayón» (13.8 s, 345 cuadros a 25 fps): el formato «Storyboard vs Final Video» del reel DfMzGyNBdUH con
una banda de metales filmada a contraluz de color. El boceto de cada par sale por código del propio plano final
(kit/fx/bf_boceto_final.py → bf_boceto).

  python3 ../../kit/material.py .            # una vez: baja los clips de Mixkit (no se pueden repartir sueltos)
  python3 build_edl.py                       → edl.json (1080×1920)       · --formato 16:9 → edl_169.json (1920×1080)
  python3 build_edl.py --ailab               → edl_ailab.json             · --formato 16:9 → edl_ailab_169.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
AILAB = "--ailab" in sys.argv
H169 = "--formato" in sys.argv and sys.argv[sys.argv.index("--formato") + 1] == "16:9"
NARANJA = "#e07a2a"

def t(dur, h, v, look="none", **kw):
    """Toma del final. h y v = (clip, segundo, escala inicial, escala final, x, y): cada formato con su clip y su encuadre."""
    c, i, s0, s1, x, y = h if H169 else v
    return dict({"src": f"src/{c}.mp4", "dur": dur, "in": i, "cam": {"s": [s0, s1], "x": x, "y": y, "ease": "out"}, "look": look}, **kw)

def palabra(txt, h, v, fuente="serif", size=.12, **kw):
    x, y = h if H169 else v
    return dict({"t": txt, "fuente": fuente, "size": size * (1.2 if H169 else 1), "x": x, "y": y, "en": 4, "fade": 5}, **kw)

SIL = True if H169 else 34      # corte de negro de la silueta: en vertical se ve el piso, que es oscuro, y hay que dejarlo fuera
LUZ = {"sombreado": .5, "aclara": True, "detalle": .8}      # planos iluminados en penumbra

pares = [
    # 1 · el saxofón azul: el final deslumbra desde el primer cuadro
    {"clave": 8, "boceto": {"silueta": SIL}, "planos": [t(42, ("sax", .4, 1.0, 1.08, 0, 0), ("sax_v", .3, 1.0, 1.07, 0, 0))]},
    # 2 · trombón: dos encuadres bajo el mismo boceto
    {"clave": 8, "boceto": {"silueta": SIL}, "planos": [t(26, ("trombon", .3, 1.0, 1.06, 0, 0), ("trombon_v", .3, 1.12, 1.2, 0, -.02)),
                            t(20, ("frontal", 3.0, 1.0, 1.05, 0, 0), ("trombon_v", 3.0, 2.0, 2.12, 0, .42), aterriza=6)]},
    # 3 · la cara: la palabra en serif cursiva con su arco punteado (en vertical abre con la figura entera: el boceto se entiende)
    {"clave": 10, "boceto": LUZ if H169 else {"silueta": SIL},
     "planos": [t(26, ("cara", .5, 1.0, 1.05, 0, 0), ("lejos_v", .4, 1.15, 1.21, 0, 0)),
                t(22, ("cara", 2.4, 1.45, 1.52, .12, -.12), ("cara", 2.4, 1.25, 1.31, .08, -.12),
                  textos=[palabra("Aire", (.2, .2), (.2, .1), size=.15, en=0, arco=[.4, .55] if H169 else [.36, .5])])]},
    # 4 · el par largo: la tuba en tres encuadres que llegan desenfocados y se asientan
    {"clave": 10, "boceto": {"silueta": SIL}, "planos": [
        t(26, ("tuba", .3, 1.08, 1.0, 0, 0), ("tuba_v", .3, 1.12, 1.04, 0, 0), aterriza=8, textos=[palabra("Peso", (.78, .3), (.17, .07), deriva=-.02)]),
        t(22, ("tuba", 2.4, 1.75, 1.6, .1, .22), ("tuba_v", 2.2, 1.9, 1.75, .1, .3), aterriza=7, textos=[palabra("Pulso", (.24, .3), (.2, .1), deriva=.03)]),
        t(24, ("tuba", 4.6, 1.35, 1.24, -.14, -.05), ("tuba_v", 4.4, 1.4, 1.28, -.06, .05), aterriza=7, textos=[palabra("Calma", (.76, .24), (.18, .07), deriva=-.03)])]},
    # 5 · el metal de cerca (en vertical, la figura entera con la vara arriba)
    {"clave": 12, "boceto": LUZ if H169 else {"silueta": SIL}, "planos": [t(26, ("campana", .3, 1.0, 1.07, 0, 0), ("alto_v", .4, 1.12, 1.2, 0, 0))]},
    {"clave": 12, "boceto": LUZ, "planos": [t(26, ("vara", .3, 1.0, 1.06, 0, 0), ("vara", .3, 1.0, 1.06, .35, 0))]},
    # 6 · la banda completa: un color y su boceto cada 8 cuadros
] + [{"clave": 4, "boceto": {"silueta": SIL}, "planos": [q]} for q in (
    t(8, ("sax2", .3, 1.0, 1.04, 0, 0), ("sax_v", 3.2, 1.02, 1.05, 0, 0)), t(8, ("trombon", 1.8, 1.0, 1.04, 0, 0), ("trombon_v", 1.9, 1.12, 1.16, 0, -.02)),
    t(8, ("tuba", 5.8, 1.0, 1.04, 0, 0), ("tuba_v", 6.0, 1.05, 1.09, 0, 0)), t(8, ("sax", 1.9, 1.0, 1.04, 0, 0), ("sax_v", 4.0, 1.02, 1.05, 0, 0)),
    t(10, ("trombon", 2.6, 1.0, 1.04, 0, 0), ("trombon_v", 2.9, 1.12, 1.16, 0, -.02)))] + [
    # 7 · cierre: tarjeta negra con la frase
    {"clave": 30, "boceto": {"filas": [.33, .67], "sombreado": .2, "rayado_fondo": 0},
     "planos": [{"src": "black", "color": "#0b0b0b", "dur": 47, "look": "none", "textos":
                 ([{"t": "Comenta “BOCETO” y síguenos", "fuente": "serif", "size": .082 if not H169 else .105, "x": .5, "y": .5, "en": 0, "fade": 1}] if AILAB else
                  [{"t": "Primero fue", "fuente": "serif", "size": .13, "x": .5, "y": .46 if not H169 else .42, "en": 0, "fade": 1},
                   {"t": "un rayón.", "fuente": "serif", "size": .13, "x": .5, "y": .545 if not H169 else .57, "en": 9, "fade": 1}])}]},
]
f = 0
for p in pares:
    p["f"] = f; f += sum(x["dur"] for x in p["planos"])

escena = {"scene": "bf_comparativa", "dur": f, "look": "none", "clean": True, "cam": {"s": [1.0, 1.0]}, "pares": pares,
          "etiquetas": {"boceto": "Boceto", "final": "Video final"}}
if AILAB:                                                    # la marca, en el filo; lo demás igual que la base
    escena["borde"] = {"color": NARANJA, "px": 3}
edl = {"w": 1920 if H169 else 1080, "h": 1080 if H169 else 1920, "fps": 25,
       "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0}, "shots": [escena]}
out = os.path.join(HERE, ("edl_ailab" if AILAB else "edl") + ("_169" if H169 else "") + ".json")
json.dump(edl, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("escrito", os.path.basename(out), "· cuadros:", f, "· cortes de par:", [p["f"] for p in pares])
