#!/usr/bin/env python3
"""Trae el material de un ejemplo desde su fuente pública y lo corta igual que el original.

  python3 kit/material.py examples/cabeza_cortes        # baja y corta lo que falte de ese ejemplo
  python3 kit/material.py examples/cabeza_cortes --ver   # solo dice qué hay y qué falta
  python3 kit/material.py --todo                         # todos los ejemplos que tengan material.json

Cada ejemplo trae `material.json` con sus archivos: de qué ficha de archive.org sale cada uno, desde qué segundo, cuánto
dura y a qué tamaño. Lo que ya existe no se toca. Necesita ffmpeg e internet; los mates de persona necesitan además
mediapipe. Antes de publicar un video hecho con este material lee el CREDITS.md del ejemplo: algunas fichas no traen
una marca explícita de dominio público, por eso esos clips no vienen dentro del repo.
"""
import os, sys, json, glob, subprocess, urllib.request, urllib.parse, shutil

KIT = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(KIT)
MODELOS = os.path.join(RAIZ, "models")
SEG_URL = "https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite"
_meta = {}


def seg(t):
    if isinstance(t, (int, float)):
        return float(t)
    p = [float(x) for x in str(t).split(":")]
    return sum(v * 60 ** i for i, v in enumerate(reversed(p)))


def meta(item):
    if item not in _meta:
        with urllib.request.urlopen(f"https://archive.org/metadata/{item}", timeout=60) as r:
            _meta[item] = json.load(r)
    return _meta[item]


def url_de(e):
    """URL del archivo fuente: el que diga "fuente" o, si no, el mp4 h.264 de la ficha (el derivado de 640 px)."""
    if e.get("url"):
        return e["url"]
    item = e["item"]
    nombre = e.get("fuente")
    if not nombre:
        fs = meta(item)["files"]
        pref = [f for f in fs if f.get("format") == "h.264" and f["name"].lower().endswith(".mp4")]
        otros = [f for f in fs if f["name"].lower().endswith((".mp4", ".mpeg", ".mpg", ".mov", ".ogv"))]
        if not (pref or otros):
            raise SystemExit(f"la ficha {item} no tiene un video que pueda usar; pon \"fuente\" en material.json")
        nombre = sorted(pref or otros, key=lambda f: -int(f.get("width") or 0))[0]["name"]
    return f"https://archive.org/download/{item}/" + urllib.parse.quote(nombre)


def modelo():
    p = os.path.join(MODELOS, "selfie_segmenter.tflite")
    if not os.path.exists(p):
        os.makedirs(MODELOS, exist_ok=True)
        print("  bajando el modelo de recorte de persona (una sola vez)…")
        urllib.request.urlretrieve(SEG_URL, p)
    return p


def hacer(base, e):
    out = os.path.join(base, e["a"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp = out + ".tmp" + os.path.splitext(out)[1]
    if e.get("script"):                                     # imágenes dibujadas por código: las genera su propio script
        subprocess.run([sys.executable, os.path.join(base, e["script"])], check=True, cwd=base)
        return
    if e.get("copia_de"):                                   # el mismo archivo ya está en otro ejemplo del repo
        shutil.copyfile(os.path.join(RAIZ, e["copia_de"]), out)
        return
    if e.get("mate_de"):                                    # silueta de la persona, calculada del clip ya bajado
        src = os.path.join(base, e["mate_de"])
        cmd = [sys.executable, os.path.join(base, e.get("con", "hacer_matte.py")), src, tmp]
        env = dict(os.environ, SA_MODELOS=os.path.dirname(modelo()), KT_MODELO=modelo())
        if e.get("args", True):
            cmd += [modelo()] + ([str(e["seg"])] if e.get("seg") else [])
        subprocess.run(cmd, check=True, env=env)
        os.replace(tmp, out)
        return
    u = url_de(e)
    if out.lower().endswith((".jpg", ".jpeg", ".png")):
        vf = [f"scale={e['ancho']}:-2"] if e.get("ancho") else []
        cmd = ["ffmpeg", "-y", "-v", "error"] + (["-ss", str(seg(e["ini"]))] if e.get("ini") else []) + ["-i", u] + (["-vf", ",".join(vf)] if vf else []) + ["-frames:v", "1", "-q:v", "2", tmp]
    else:
        vel = float(e.get("vel", 1))
        vf = ([f"setpts={1 / vel}*PTS"] if vel != 1 else []) + ([f"scale={e['tam'][0]}:{e['tam'][1]}:flags=lanczos"] if e.get("tam") else [])
        cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(seg(e["ini"])), "-i", u, "-t", str(float(e["dur"]) / vel if vel != 1 else e["dur"])]
        if vel != 1:
            cmd = ["ffmpeg", "-y", "-v", "error", "-ss", str(seg(e["ini"])), "-t", str(e["dur"]), "-i", u]
        cmd += (["-vf", ",".join(vf)] if vf else []) + ["-an", "-r", str(e.get("fps", 24)), "-c:v", "libx264", "-crf", "18",
                                                        "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp]
    subprocess.run(cmd, check=True)
    os.replace(tmp, out)


def ejemplo(base, solo_ver=False):
    mf = os.path.join(base, "material.json")
    if not os.path.exists(mf):
        print(f"{base}: no tiene material.json (su material ya viene completo en src/)")
        return 0
    m = json.load(open(mf, encoding="utf-8"))
    faltan = 0
    for e in m["archivos"]:
        out = os.path.join(base, e["a"])
        if os.path.exists(out) and os.path.getsize(out) > 0:
            print(f"  ya está   {e['a']}")
            continue
        if solo_ver:
            print(f"  FALTA     {e['a']}   ({e.get('item') or e.get('mate_de') or e.get('copia_de') or e.get('script') or e.get('url')})")
            faltan += 1
            continue
        print(f"  trayendo  {e['a']} …", flush=True)
        try:
            hacer(base, e)
        except Exception as x:
            faltan += 1
            print(f"  NO PUDE   {e['a']}: {x}\n            {e.get('ayuda', 'revisa tu conexión y que ffmpeg esté instalado; el origen está en CREDITS.md')}")
    if m.get("aviso") and not solo_ver:
        print("  aviso:", m["aviso"])
    return faltan


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    ver = "--ver" in sys.argv
    if "--todo" in sys.argv:
        a = sorted(os.path.dirname(p) for p in glob.glob(os.path.join(RAIZ, "examples", "*", "material.json")))
    if not a:
        raise SystemExit(__doc__)
    if not ver and not shutil.which("ffmpeg"):
        raise SystemExit("falta ffmpeg en el PATH: instálalo (https://ffmpeg.org/download.html) y vuelve a correr esto.")
    total = 0
    for base in a:
        print(os.path.relpath(base))
        total += ejemplo(os.path.abspath(base), ver)
    print("material completo" if not total else f"faltan {total} archivo(s)")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
