"""Genera las imágenes fijas procedurales del tramo c_dinero_tierra en assets/ (sin material externo)."""
import os, sys, importlib.util, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("cdt", os.path.join(HERE, "../../../kit/fx/c_dinero_tierra.py"))
sys.path.insert(0, os.path.join(HERE, "../../../kit")); import proedit
m = importlib.util.module_from_spec(spec); m.PE = proedit; spec.loader.exec_module(m)
os.makedirs(os.path.join(HERE, "assets"), exist_ok=True)
for name in ["billete_letras", "billete_ojo", "fajo", "boveda", "silueta", "pizarron", "aula", "manuscrito"]:
    if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
    cv2.imwrite(os.path.join(HERE, "assets", name + ".png"), getattr(m, "gen_" + name)())
    print(name)
