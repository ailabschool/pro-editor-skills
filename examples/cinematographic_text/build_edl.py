"""Texto cinematográfico (reel DgNl2dyTFm7): reconstrucción de 15 s (360 cuadros, 24 fps, 1080x1920).
Gancho completo con los cuadros exactos del original (0-247) + subtítulo pequeño posterior (243-360).
Solo se reconstruye la TIPOGRAFÍA; el fondo es material de dominio público (ver CREDITS.md) con looks de color.

Uso:  python3 build_edl.py            -> edl.json        (estilo del original: amarillo neón)
      python3 build_edl.py --ailab    -> edl_ailab.json  (Versión AI Lab School: Montserrat + naranja #ff7a1a)
      python3 build_edl.py --formato 16:9 [--ailab] -> edl_169.json / edl_ailab_169.json (1920x1080: misma letra respecto
                                                al lado corto, subtítulo pequeño abajo; lo resuelve el plugin)
      python3 ../../kit/proedit.py edl.json --still 80 still.png
      python3 ../../kit/proedit.py edl.json out.mp4
"""
import json, sys

# ------------------------------------------------------------------ ayudas para escribir el texto
def linea(estilo, texto, cuadros, **kw):
    """'la *mayor*' + [20, 24] -> una línea; *palabra* = acento (negrita cursiva). Un cuadro por palabra."""
    ws = texto.split()
    if isinstance(cuadros, int):
        cuadros = [cuadros] * len(ws)
    assert len(ws) == len(cuadros), (texto, cuadros)
    d = {"e": estilo, "p": [[w, f] for w, f in zip(ws, cuadros)]}; d.update(kw); return d

def golpe(palabra, f, fin):                      # una palabra GRANDE por golpe, al centro
    return {"t": "golpe", "fin": fin, "lineas": [linea("golpe", palabra, [f])]}

def golpes(palabras, cuadros, fin):              # serie de golpes: cada palabra sustituye a la anterior
    cs = list(cuadros) + [fin]
    return [golpe(w, cs[i], cs[i + 1]) for i, w in enumerate(palabras.split())]

def bloque(fin, *lineas, **kw):                  # bloque compuesto: serif chica + palabras grandes apiladas
    d = {"t": "bloque", "fin": fin, "lineas": list(lineas)}; d.update(kw); return d

def frase(texto, cuadros, fin, **kw):            # subtítulo neón: "renglón uno / renglón dos", una lista de cuadros
    out, k = [], 0
    for r in texto.split("/"):
        n = len(r.split()); out.append(linea("serif", r, list(cuadros[k:k + n]))); k += n
    d = {"t": "frase", "fin": fin, "lineas": out}; d.update(kw); return d

def sub(texto, f, fin):                          # subtítulo pequeño del resto del video: frase completa de golpe
    return {"t": "sub", "fin": fin, "lineas": [linea("sub", texto, f)]}

# ------------------------------------------------------------------ texto (cuadros medidos en el original)
PIEZAS = []
PIEZAS += golpes("ESTA ES", [2, 16], 20)                                   # THIS 14 c · IS 4 c
PIEZAS += [bloque(87,                                                      # el bloque se queda 49 c mientras el fondo corta 9 veces
                  linea("serif", "la *mayor*", [20, 24]),
                  linea("grande", "VENTAJA", [38]),
                  linea("grande", "LABORAL", [50]),
                  linea("serif", "de *esta* *década*", [59, 66, 72]))]
PIEZAS += golpes("AL MENOS", [92, 95], 103)                                # 5 c sin texto (87-91) · 3 c · 8 c
PIEZAS += [frase("eso creí / yo *también*", [103, 108, 110, 114], 121, esc=1.16)]
PIEZAS += [frase("cuando por *fin* / *aprendí* *a* usar *agentes* / de IA", [121, 123, 126, 133, 141, 143, 147, 156, 161], 175)]
PIEZAS += golpes("Y SI YA LO VISTE", [175, 177, 181, 184, 190], 200)       # 2 · 4 · 3 · 6 · 10 cuadros
PIEZAS += [frase("entonces ya *sabes* / *exactamente* por qué", [200, 203, 208, 220, 231, 231], 247)]
SUBS = [("Este es el episodio siete de", 243, 279), ("Aprende IA Sin Código", 279, 307), ("donde voy a repasar", 307, 323),
        ("diez herramientas reales", 323, 351), ("que cambiaron mi trabajo", 351, 360)]
PIEZAS += [sub(*s) for s in SUBS]

# ------------------------------------------------------------------ fondo: material PD con mapas de color saturados (como la película del original)
def lk(a, b, c, mix=1.0, gamma=1.0):
    return {"stops": [[0, a], [0.5, b], [1, c]], "mix": mix, "gamma": gamma}
ROJO, TEAL, VERDE = lk("#0a0204", "#7a1420", "#f0b090"), lk("#02080c", "#1c5a66", "#a8e0d8"), lk("#03100a", "#1f7a4c", "#d8e8a0")
NOCHE, MORADO, CLARO = lk("#04040c", "#2a3566", "#b8c4e8"), lk("#06020f", "#3a1f70", "#b888d8", gamma=1.25), lk("#3a4048", "#9aa4b0", "#f4f6fa", gamma=0.8)
def pl(src, t, dur, look, s=(1.0, 1.05), **kw):
    d = {"src": "src/" + src, "in": t, "dur": dur, "look": look, "cam": {"s": list(s)}}; d.update(kw); return d
def luces(dur, **kw):
    d = {"scene": "ct_fondo", "dur": dur, "look": "none", "cam": {"s": [1.0, 1.06]}}; d.update(kw); return d
SHOTS = [
    pl("consolas.mp4", 0.2, 2, ROJO, s=(1.25, 1.25)),            # 0-1 sin texto
    luces(18, semilla=1),                                        # 2-19  ESTA / ES (fondo generado: luces de ciudad)
    pl("consolas.mp4", 1.0, 18, ROJO, s=(1.3, 1.36)),            # 20-37 la mayor
    pl("fabrica.mp4", 0.5, 28, VERDE, s=(1.05, 1.1)),            # 38-65 VENTAJA / LABORAL / de
    pl("multitud.mp4", 0.5, 3, TEAL), pl("caballos.mp4", 1.0, 3, ROJO), pl("oceano.mp4", 0.5, 3, NOCHE),     # 66-86: 7 planos de 3 cuadros bajo el bloque fijo
    pl("cohete.mp4", 1.0, 3, CLARO), pl("consolas.mp4", 2.5, 3, ROJO), pl("tierra.mp4", 1.0, 3, MORADO), pl("fabrica.mp4", 2.5, 3, ROJO),
    pl("cohete.mp4", 1.3, 16, CLARO, s=(1.1, 1.2)),              # 87-102 fondo claro: AL / MENOS
    pl("oceano.mp4", 1.5, 18, TEAL),                             # 103-120 eso creí yo también
    pl("multitud.mp4", 1.5, 26, VERDE, s=(1.15, 1.2)),           # 121-146 cuando por fin…
    pl("fabrica.mp4", 1.5, 28, VERDE),                           # 147-174 …agentes de IA
    pl("nubes.mp4", 0.5, 12, CLARO),                             # 175-186 Y SI YA LO
    pl("caballos.mp4", 2.0, 2, ROJO), pl("nubes.mp4", 1.2, 2, CLARO), pl("caballos.mp4", 2.2, 2, ROJO),      # 187-199 alternancia de 2 cuadros bajo VISTE
    pl("nubes.mp4", 1.4, 2, CLARO), pl("caballos.mp4", 2.4, 5, ROJO),
    luces(20, semilla=4, paleta=["#ff3d6e", "#7a4cff", "#ffd08a"]),   # 200-219 entonces ya sabes
    pl("tierra.mp4", 2.0, 28, MORADO),                           # 220-247 exactamente por qué
    pl("tierra.mp4", 0.2, 66, MORADO, s=(1.2, 1.1), accent=["", "", "white", "white"]),   # 248-313 subtítulo pequeño
    pl("oceano.mp4", 2.5, 22, TEAL),                             # 314-335
    pl("consolas.mp4", 2.0, 22, ROJO, s=(1.3, 1.3)),             # 336-357
    luces(2, semilla=6),                                         # 358-359
]
assert sum(s["dur"] for s in SHOTS) == 360

# ------------------------------------------------------------------ Versión AI Lab School
AILAB = {"golpe":  {"fuente": "mont_black", "color": "#ff7a1a", "glow_color": "#ff7a1a", "alto": 0.058, "track": -0.01},
         "grande": {"fuente": "mont_black", "color": "#ffffff", "glow_color": "#ffb070", "alto": 0.050, "track": -0.01},
         "serif":  {"fuente": "mont_semi", "acento": "serif_it", "color": "#ffffff", "color_acento": "#ff7a1a", "glow_color": "#ff7a1a",
                    "alto": 0.0275, "esc_acento": 1.08, "track": -0.01},
         "sub":    {"fuente": "mont_semi", "acento": "serif_it", "color": "#ffffff", "alto": 0.0175, "track": -0.01}}

FORMATOS = {"9:16": (1080, 1920, ""), "16:9": (1920, 1080, "_169")}      # nativo 9:16

def edl(ailab=False, formato="9:16"):
    g = {"type": "ct_texto", "start": 0, "dur": 360, "piezas": PIEZAS, "over_finish": True}
    if ailab:
        g["estilos"] = AILAB
        g["piezas"] = PIEZAS[:-len(SUBS)] + [sub("Comenta AGENTE y síguenos" if i == len(SUBS) - 1 else s[0], s[1], s[2]) for i, s in enumerate(SUBS)]
    w, h, _ = FORMATOS[formato]
    return {"w": w, "h": h, "fps": 24,
            "finish": {"vignette": 0.25, "grain": 0.012, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0, "contrast": 1.05, "saturation": 1.1},
            "shots": SHOTS, "gfx": [g]}

if __name__ == "__main__":
    ail = "--ailab" in sys.argv
    fto = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else "9:16"
    out = ("edl_ailab" if ail else "edl") + FORMATOS[fto][2] + ".json"
    json.dump(edl(ail, fto), open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(out, "listo: 360 cuadros")
