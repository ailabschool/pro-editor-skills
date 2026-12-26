#!/usr/bin/env python3
"""Trae el material del ejemplo desde su fuente, lo corta igual que el original y comprueba que quedó bien.

  python3 scripts/material.py plantillas/ejemplos          # baja y corta lo que falte (material.json está en esa carpeta)
  python3 scripts/material.py plantillas/ejemplos --ver    # solo dice qué hay, qué falta y si cada archivo es el correcto

Los clips de Mixkit se pueden usar dentro de un video, también comercial, pero su licencia no permite repartirlos sueltos:
por eso no vienen con la skill y este comando los baja de su página. Solo necesita Python, ffmpeg e internet.
"""
import json, os, shutil, subprocess, sys


def huella(p, t):
    """8x8 grises del cuadro en el segundo t: sirve para saber si el corte es el mismo (no depende del códec)."""
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", str(t), "-i", p, "-frames:v", "1", "-vf", "scale=8:8:flags=area,format=gray",
                        "-f", "rawvideo", "-"], capture_output=True).stdout
    return list(r)


def medir(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", p],
                       capture_output=True, text=True).stdout
    d = json.loads(r); s = d["streams"][0]
    return s["width"], s["height"], float(d["format"]["duration"])


def revisar(p, e):
    """'' si el archivo es el que el ejemplo espera; si no, la razón."""
    try:
        w, h, d = medir(p)
    except Exception:
        return "no se puede leer"
    if [w, h] != e["tam"]:
        return f"mide {w}x{h} y debe medir {e['tam'][0]}x{e['tam'][1]}"
    if d < e["dur"] - 0.15:
        return f"dura {d:.2f} s y debe durar {e['dur']} s"
    if e.get("huella"):
        a = huella(p, e["dur"] / 2)
        if len(a) != 64 or sum(abs(x - y) for x, y in zip(a, e["huella"])) / 64 > 9:
            return "la imagen no es la misma (otro clip u otro segundo)"
    return ""


def traer(p, e):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-ss", str(e["ini"]), "-i", e["url"], "-t", str(e["dur"]),
                    "-vf", f"scale={e['tam'][0]}:{e['tam'][1]}:flags=lanczos,fps={e.get('fps', 30)}", "-an", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "18", "-g", "15", "-pix_fmt", "yuv420p", tmp], check=True)
    os.replace(tmp, p)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        raise SystemExit(__doc__)
    ver, anotar = "--ver" in sys.argv, "--anotar" in sys.argv   # --anotar: guarda la huella de lo que ya está (para quien arma el ejemplo)
    base = os.path.abspath(a[0]); mf = os.path.join(base, "material.json")
    M = json.load(open(mf, encoding="utf-8"))
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        raise SystemExit("faltan ffmpeg y ffprobe en el PATH: https://ffmpeg.org/download.html")
    mal = 0
    for e in M["archivos"]:
        p = os.path.join(base, e["a"])
        try:
            if not ver and not os.path.exists(p):
                print("  trayendo ", e["a"], flush=True); traer(p, e)
        except subprocess.CalledProcessError as x:
            print(f"  NO PUDE    {e['a']}: {e['url']} ({x})"); mal += 1; continue
        if not os.path.exists(p):
            print(f"  FALTA      {e['a']}   {e['pagina']}"); mal += 1; continue
        if anotar:
            e["huella"] = huella(p, e["dur"] / 2)
        r = revisar(p, e); mal += bool(r)
        print(f"  {'bien      ' if not r else 'DISTINTO  '} {e['a']}" + (f": {r}. Bórralo y vuelve a correr esto." if r else ""))
    if anotar:
        json.dump(M, open(mf, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Material completo." if not mal else f"Hay {mal} archivo(s) por resolver.\n  python3 {os.path.relpath(__file__)} {os.path.relpath(base)}")
    sys.exit(1 if mal else 0)


if __name__ == "__main__":
    main()
