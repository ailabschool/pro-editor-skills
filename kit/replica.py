#!/usr/bin/env python3
"""Rehace una de las 30 réplicas de hipercorte editorial, completa y con sonido, con el material que ya viene en el repo.

  python3 kit/replica.py --lista                       # las 30: número, tema, formato y duración
  python3 kit/replica.py 12                            # réplica 12 en su formato original, a 720p
  python3 kit/replica.py 12 --formato 16:9 --p 1080    # la misma edición en el otro formato, a 1080p
  python3 kit/replica.py 12 --hoja                     # solo una hoja de cuadros de todo el video (rápido, sin render)
  python3 kit/replica.py 12 --lib mi_carpeta           # con tu biblioteca de clips (misma forma que material/hipercorte)

Usa references/hipercorte-editorial (partitura, sonido y voz de muestra) y material/hipercorte (182 clips y fotos de dominio
público). La voz es de muestra: sirve para comprobar la edición, no para publicar. Para tu propio tema copia la partitura,
cambia sus textos y sigue skills/hipercorte-editorial-partituras. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg."""
import os, sys, json, glob, argparse, subprocess
KIT = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(KIT); REF = os.path.join(RAIZ, "references", "hipercorte-editorial")


def indice():
    return json.load(open(os.path.join(REF, "replicas.json"), encoding="utf-8"))


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("cual", nargs="?", help="número (1 a 30) o id"); a.add_argument("--lista", action="store_true")
    a.add_argument("--formato", help="16:9, 9:16 o 4:3; sin esto, el original"); a.add_argument("--p", type=int, default=720)
    a.add_argument("--lib", default=os.path.join(RAIZ, "material", "hipercorte")); a.add_argument("-o", "--salida"); a.add_argument("--hoja", action="store_true")
    a = a.parse_args(); I = indice()
    if a.lista or not a.cual:
        for r in I: print(f"{r['n']:>2}  {r['formato']:>4}  {r['dur']:>4} s  {r['planos']:>3} planos  {r['tema']}")
        return
    r = next((x for x in I if a.cual in (str(x["n"]), x["id"])), None)
    if not r: raise SystemExit("No existe esa réplica. Mira las 30 con: python3 kit/replica.py --lista")
    if not os.path.exists(os.path.join(a.lib, "indice.json")): raise SystemExit(f"Falta la biblioteca de material: {a.lib}/indice.json")
    f = a.formato or r["formato"]; sal = os.path.abspath(a.salida or os.path.join("salida", f"replica-{r['n']:02d}-{f.replace(':', 'x')}" + (".jpg" if a.hoja else ".mp4")))
    os.makedirs(os.path.dirname(sal), exist_ok=True); b = os.path.splitext(sal)[0]; edl, mudo = b + ".edl.json", b + ".mudo.mp4"
    ej = lambda *c: subprocess.run([sys.executable, *c], check=True)
    ej(os.path.join(KIT, "partitura.py"), os.path.join(REF, "partituras", r["id"] + ".json"), "--lib", os.path.abspath(a.lib), "--formato", f, "--p", str(a.p), "-o", edl)
    if a.hoja:
        ej(os.path.join(KIT, "proedit.py"), edl, "--sheet", sal, "--every", str(max(1, int(r["dur"] * r["fps"] / 36)))); os.remove(edl); print("hoja:", sal); return
    ej(os.path.join(KIT, "proedit.py"), edl, mudo)
    ej(os.path.join(KIT, "sonido_partitura.py"), edl, mudo, "-o", sal, "--voz", os.path.join(REF, "voces", r["id"] + ".mp3"), "--efectos", os.path.join(REF, "sonido", r["id"] + ".json"))
    os.remove(mudo); print("listo:", sal)


if __name__ == "__main__":
    main()
