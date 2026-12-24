"""Ejemplo «recetas de ritmo»: un montaje base de 6 planos (base.json) y el mismo montaje después de aplicarle, en
cadena, las recetas de kit/ritmo.py: ráfaga de una idea → parpadeo de dos planos → contraplano relámpago → segunda
vuelta en eco → cierre en eco del gancho. 30 fps.

    python3 build_edl.py [--formato 16:9|9:16]   →  base*.json y edl.json / edl_169.json / edl_916.json
"""
import json, os, sys, copy, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("ritmo", os.path.join(HERE, "..", "..", "kit", "ritmo.py"))
ritmo = importlib.util.module_from_spec(sp); sp.loader.exec_module(ritmo)

def plano(c, dur, ini=0.3):
    return {"src": "src/%s.mp4" % c, "dur": dur, "in": ini, "look": "none", "clean": True,
            "cam": {"s": [1.0, 1.06], "x": [0, 0], "y": [0, 0], "ease": "linear"}}

def base(formato):
    W, H = (1920, 1080) if formato == "16:9" else (1080, 1920)
    shots = [plano("nubes_atardecer", 48), plano("canon_aereo_desert_view", 54), plano("rio_rapido_pinos", 60),
             plano("risco_redwall_cielo", 54), plano("acantilado_excursionistas", 90), plano("canon_cielo_bruma", 60)]
    caps = [{"f": 4, "w": "Un", "new": True}, {"f": 10, "w": "montaje"}, {"f": 18, "w": "base"},
            {"f": 106, "w": "seis", "new": True}, {"f": 114, "w": "planos"}, {"f": 122, "w": "largos"}, {"f": 150, "clear": True}]
    return {"w": W, "h": H, "fps": 30, "finish": {"vignette": 0.1, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": shots, "captions": caps, "gfx": []}

def con_recetas(formato):
    e = base(formato)
    ritmo.rafaga(e, 1, ["src/rio_vuelo_canon.mp4", "src/risco_redwall_sol.mp4", "src/canon_cielo_bruma.mp4",
                        "src/rio_rapido_detalle.mp4", "src/risco_redwall_cielo.mp4", "src/nubes_atardecer.mp4"], dura=5)
    k = len(e["shots"]) - 4                    # el río (rio_rapido_pinos) y el risco: parpadeo entre los dos
    ritmo.parpadeo(e, k, k + 1, cuadros=16, paso=2)
    k = next(n for n, s in enumerate(e["shots"]) if s["src"].endswith("acantilado_excursionistas.mp4"))
    ritmo.contraplano(e, k, "src/rio_rapido_detalle.mp4", cada=22, dura=5)
    ritmo.eco(e, 0, 0, giro=11, negativos=2)
    ritmo.cierre(e, [0, 1, 2], dura=8, final=45)
    return e

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, e):
        json.dump(e, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1)
        print(nombre, len(e["shots"]), "planos", sum(s["dur"] for s in e["shots"]), "cuadros")
    if fm in (None, "16:9"):
        escribe("base.json", base("16:9")); escribe("edl.json", con_recetas("16:9")); escribe("edl_169.json", con_recetas("16:9"))
    if fm in (None, "9:16"):
        escribe("base_916.json", base("9:16")); escribe("edl_916.json", con_recetas("9:16"))
