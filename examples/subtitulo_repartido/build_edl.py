"""Ejemplo «subtítulo repartido» (estilo de los reels DdNV-5dRAqI y Df_HqhsOl46) en 16:9, 9:16 y 1:1.

Genera, con la misma voz (palabras.json) y el mismo material:
  edl_169.json  edl_916.json  edl_11.json              subtítulo repartido (blanco, Inter 800)
  edl_ciclo_169.json  edl_ciclo_916.json               + palabra clave que cicla tipografías cada 2 cuadros
  edl_ailab_169.json  edl_ailab_916.json               versión AI Lab School (Montserrat, clave naranja que cicla)
  edl.json = edl_916.json
Uso:  python3 build_edl.py && python3 ../../kit/proedit.py edl_169.json --still 40 prueba.png
Otro formato: python3 build_edl.py --w 1080 --h 1350 --nombre edl_45.json
Material: src/ (NPS, dominio público; ver CREDITS.md). Texto propio.
"""
import json, os, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
FPS = 24

# voz de ejemplo: palabra, inicio y fin en segundos (en un video real sale de la transcripción por palabra)
TEXTO = [("Nadie", 0.08, 0.42), ("nace", 0.50, 0.66), ("sabiendo", 0.66, 0.96), ("usar", 0.96, 1.08), ("la", 1.08, 1.25),
         ("IA.", 1.25, 1.75),
         ("Todos", 2.10, 2.35), ("empezamos", 2.35, 2.80), ("con", 2.80, 2.92), ("una", 2.92, 3.04),
         ("pregunta", 3.04, 3.42), ("torpe,", 3.42, 3.85),
         ("un", 4.15, 4.25), ("error", 4.25, 4.60), ("y", 4.60, 4.68), ("otra", 4.68, 4.90), ("pregunta.", 4.90, 5.40),
         ("Así", 5.85, 6.10), ("se", 6.10, 6.20), ("aprende", 6.20, 6.60), ("de", 6.60, 6.70), ("verdad:", 6.70, 7.20),
         ("practicando", 7.50, 8.05), ("un", 8.05, 8.15), ("poco", 8.15, 8.40), ("cada", 8.40, 8.62), ("día.", 8.62, 9.05),
         ("Comenta", 9.45, 9.85), ("IA", 9.85, 10.15), ("y", 10.15, 10.22), ("síguenos.", 10.22, 10.85)]

# plano, cuadros (los cortes caen en el cuadro donde empieza una frase), sombras/medios/altas del etalonaje
PLANOS = [("src/acantilado_excursionistas.mp4", 50, "#0c0f01", "#b18f3f", "#eed088"),
          ("src/canon_cielo_bruma.mp4", 50, "#0b1815", "#7f7b4c", "#e6d69c"),
          ("src/rio_rapido_pinos.mp4", 40, "#04130f", "#756942", "#daddb9"),
          ("src/risco_redwall_sol.mp4", 40, "#0c1904", "#7c7d46", "#d9d0b7"),
          ("src/nubes_atardecer.mp4", 47, "#0b1815", "#8a7648", "#e8d3a0"),
          ("src/acantilado_excursionistas.mp4", 43, "#0c0f01", "#b18f3f", "#eed088")]

def edl(w, h, ciclo=False, ailab=False):
    shots = [{"src": s, "dur": d, "in": 0.0, "speed": 0.6, "look": "none", "clean": True,
              "cam": {"s": [1.0, 1.0], "x": [0, 0], "y": [0, 0]},
              "post": [{"type": "pv_pelicula", "shadows": a, "mids": b, "highs": c, "sat": 1.12, "soft": 0.35,
                        "halation": 0.16, "bloom": 0.1, "grain": 0.012, "vignette": 0.14}]}
             for s, d, a, b, c in PLANOS]
    total = sum(s["dur"] for s in shots)
    sub = {"type": "sr_subtitulo", "over_finish": True, "start": 0, "dur": total, "palabras": "palabras.json",
           "modo": "alternar", "xh": 0.068, "font": "sans_xb", "tracking": -0.065, "color": "auto", "serif": "serif",
           "shadow": [0.011, 0.25]}
    if ciclo or ailab:
        sub.update(cicla=["IA", "aprende"], cycle_frames=2)
    if ailab:
        sub.update(font="Montserrat-ExtraBold.ttf", tracking=-0.04, color="#ffffff", color_fuerte="#ff7a1a",
                   ciclo=["Montserrat-Black.ttf", "serif", "pixel", "Montserrat-BlackItalic.ttf", "slab", "mono"])
    return {"w": w, "h": h, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1},
            "shots": shots, "gfx": [sub]}

def guarda(nombre, e):
    json.dump(e, open(os.path.join(HERE, nombre), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(nombre, e["w"], "x", e["h"])

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--w", type=int)
    ap.add_argument("--h", type=int)
    ap.add_argument("--nombre", default="edl_propio.json")
    ap.add_argument("--ciclo", action="store_true")
    ap.add_argument("--ailab", action="store_true")
    a = ap.parse_args()
    json.dump([{"w": w, "s": s, "e": e} for w, s, e in TEXTO], open(os.path.join(HERE, "palabras.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)
    if a.w and a.h:
        guarda(a.nombre, edl(a.w, a.h, a.ciclo, a.ailab))
    else:
        for tag, (w, h) in {"169": (1920, 1080), "916": (1080, 1920), "11": (1080, 1080)}.items():
            guarda(f"edl_{tag}.json", edl(w, h))
            if tag != "11":
                guarda(f"edl_ciclo_{tag}.json", edl(w, h, ciclo=True))
                guarda(f"edl_ailab_{tag}.json", edl(w, h, ailab=True))
        guarda("edl.json", edl(1080, 1920))
