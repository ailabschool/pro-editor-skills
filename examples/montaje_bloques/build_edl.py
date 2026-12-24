"""Ejemplo «montaje por bloques»: une tres skills de papel con sus piezas de apoyo usando kit/bloques.py.

    python3 build_edl.py [--formato 16:9|9:16]   →  edl_169.json / edl.json y edl_916.json
Usa los ejemplos papel_rojo, collage_papel y cuaderno_mapa (deben estar junto a esta carpeta). El plan está en montaje_papel.json.
montaje_oscuro.json es otro plan, con tarjetas, cabeza parlante y archivo: corre
    python3 ../../kit/bloques.py montaje_oscuro.json --formato 16:9
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "kit"))
import bloques

if __name__ == "__main__":
    fs = [sys.argv[sys.argv.index("--formato") + 1]] if "--formato" in sys.argv else ["16:9", "9:16"]
    m = bloques.lee(os.path.join(HERE, "montaje_papel.json"))
    for f in fs:
        e, avisos, planos, med = bloques.arma(m, HERE, HERE, f)
        for n in (["edl_169.json", "edl.json"] if f == "16:9" else ["edl_916.json"]):
            with open(os.path.join(HERE, n), "w", encoding="utf-8") as fh:
                json.dump(e, fh, ensure_ascii=False, indent=1)
        bloques.informe(planos, avisos, e["fps"], med)
