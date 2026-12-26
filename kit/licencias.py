#!/usr/bin/env python3
"""¿Puedo usar comercialmente los clips de este video? Revisa licencias de Mixkit, repetidos y vetados ANTES de renderizar.

    python3 kit/licencias.py 41650 7284                 la licencia de esos clips
    python3 kit/licencias.py --audita edl.json video.py  todos los clips que nombra cada archivo: licencia, repetidos y vetados
    opciones: --memoria licencias.json (lo ya comprobado; por defecto .cache/licencias.json) · --vetados vetados.json {"id": "por qué no"} · --sin-red

Mixkit tiene DOS licencias. La «Stock Video Free License» permite uso comercial; la «Restricted License» es solo de uso personal y no sirve para una marca.
Se ven igual en el buscador. Señal: el clip libre se puede bajar en 1080; el restringido solo en 720 (1080 responde 403). Es una señal, no un contrato:
se comprobó con 12 clips cuya ficha dice la licencia. Si el video es importante o la señal es dudosa («?»), abre la ficha del clip y lee la licencia.
Sale con error si hay algo que corregir, para que un script de render se detenga."""
import argparse, collections, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

def consulta(i):
    c = subprocess.run(["curl", "-s", "-o", os.devnull, "-m", "25", "-A", "Mozilla/5.0", "-I", "-w", "%{http_code}", f"https://assets.mixkit.co/videos/{i}/{i}-1080.mp4"], capture_output=True, text=True).stdout
    return i, {"200": "libre", "403": "restringida"}.get(c, "?")

def licencias(ids, memoria, red=True):
    M = json.load(open(memoria)) if os.path.exists(memoria) else {}
    falta = [i for i in dict.fromkeys(ids) if i not in M]
    if falta and red:
        with ThreadPoolExecutor(4) as ex: M.update({i: r for i, r in ex.map(consulta, falta) if r != "?"})
        os.makedirs(os.path.dirname(os.path.abspath(memoria)), exist_ok=True); json.dump(M, open(memoria, "w"), indent=0, sort_keys=True)
    return {i: M.get(i, "?") for i in ids}

# un clip aparece como mk/123.mp4, mixkit-123.mp4, mixkit-algo-123-large.mp4 o en su dirección /videos/123/
PATRON = re.compile(r"(?:\bmk/|/videos/|mixkit-(?:[a-z0-9]+-)*?)(\d{2,6})(?=[-./@\"'])")
def clips(archivo):
    """ids de Mixkit que nombra un EDL o un guion de escenas, en orden y con repeticiones"""
    s = open(archivo, encoding="utf-8").read()
    if not archivo.endswith(".json"): return PATRON.findall(s)
    out = []
    def rec(o):
        if isinstance(o, dict): [rec(v) for v in o.values()]
        elif isinstance(o, list): [rec(v) for v in o]
        elif isinstance(o, str): out.extend(PATRON.findall(o + '"'))
    rec(json.loads(s)); return out

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("que", nargs="+"); ap.add_argument("--audita", action="store_true"); ap.add_argument("--memoria", default=".cache/licencias.json"); ap.add_argument("--vetados"); ap.add_argument("--sin-red", action="store_true")
    a = ap.parse_args(); V = json.load(open(a.vetados)) if a.vetados else {}; mal = 0
    for f in (a.que if a.audita else [None]):
        I = clips(f) if f else a.que; L = licencias(I, a.memoria, not a.sin_red); rep = [i for i, n in collections.Counter(I).items() if n > 1] if f else []
        if not f: [print(i, L[i], V.get(i, "")) for i in L]; mal += sum(x != "libre" for x in L.values()); continue
        no = {i: x for i, x in L.items() if x != "libre"}; ve = {i: V[i] for i in L if i in V}
        print(f"{f}: {len(L)} clips · repetidos: {rep or 'ninguno'} · no libres: {no or 'ninguno'} · vetados: {ve or 'ninguno'}"); mal += len(rep) + len(no) + len(ve)
    sys.exit(1 if mal else 0)

if __name__ == "__main__": main()
