#!/usr/bin/env python3
"""Baja de su fuente pública el material filmado del ejemplo, lo corta igual que el original y comprueba que sea el mismo.

  python3 scripts/bajar_material.py            # baja y corta lo que falte (queda en plantillas/material/)
  python3 scripts/bajar_material.py --ver      # no baja nada: dice qué hay, qué falta y si cada archivo es el correcto
  python3 scripts/bajar_material.py otra/material.json

La lista vive en plantillas/material.json: de dónde sale cada archivo ("url"), su ficha ("pagina"), su licencia, desde qué
segundo ("ini"), cuánto dura ("dur") y su "huella" (8 x 8 grises del cuadro de en medio) para saber que es la misma toma.
Los clips NO vienen en el repo porque su licencia deja usarlos dentro de un video, pero no repartirlos sueltos.
Necesita internet y ffmpeg. Si se corta la descarga, vuelve a correrlo: sigue donde se quedó.
"""
import json, os, shutil, subprocess, sys, time, urllib.request
import cv2, numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
IMG = (".jpg", ".jpeg", ".png")


def medio(ruta):
    """Cuadro de en medio de un video (o la imagen)."""
    if ruta.lower().endswith(IMG):
        return cv2.imread(ruta)
    v = cv2.VideoCapture(ruta); n = int(v.get(7)); v.set(1, n // 2); ok, f = v.read()
    return f if ok else None


def huella(ruta):
    f = medio(ruta)
    if f is None:
        return None
    return [int(x) for x in cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (8, 8), interpolation=cv2.INTER_AREA).ravel()]


def revisar(base, e):
    """'' si el archivo está y es el correcto; si no, qué le pasa."""
    p = os.path.join(base, e["a"])
    if not os.path.exists(p):
        return "falta"
    h = huella(p)
    if h is None:
        return "no se puede leer"
    if e.get("huella") and np.abs(np.array(h) - np.array(e["huella"])).mean() > 6:
        return "es otra toma u otro corte (borra el archivo y vuelve a bajarlo)"
    return ""


def bajar(url, dst):
    for intento in range(12):
        hay = os.path.getsize(dst) if os.path.exists(dst) else 0
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (material de ejemplo)", **({"Range": f"bytes={hay}-"} if hay else {})})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                parcial = r.status == 206
                total = int(r.headers.get("Content-Length") or 0) + (hay if parcial else 0)
                with open(dst, "ab" if parcial else "wb") as fh:
                    shutil.copyfileobj(r, fh, 1 << 18)
            if not total or os.path.getsize(dst) >= total:
                return
        except Exception as x:
            if getattr(x, "code", 0) == 416:
                return
            if getattr(x, "code", 0) in (403, 404):
                raise
            print(f"    se cortó ({x}); sigo donde iba"); time.sleep(3 + 2 * intento)
    raise RuntimeError("la descarga no terminó")


def hacer(base, e, guardados):
    out = os.path.join(base, e["a"]); os.makedirs(os.path.dirname(out), exist_ok=True)
    if e["url"] not in guardados:
        crudo = out + ".crudo"; bajar(e["url"], crudo); guardados[e["url"]] = crudo
    crudo = guardados[e["url"]]; tmp = out + ".tmp" + os.path.splitext(out)[1]
    esc = [f"scale={e['ancho']}:-2:flags=lanczos"] if e.get("ancho") else []
    if out.lower().endswith(IMG):
        cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error"] + (["-ss", str(e["ini"])] if e.get("ini") else []) + ["-i", crudo] + (["-vf", ",".join(esc)] if esc else []) + ["-frames:v", "1", "-q:v", "2", tmp]
    else:
        cmd = ["ffmpeg", "-nostdin", "-y", "-v", "error", "-ss", str(e.get("ini", 0)), "-i", crudo, "-t", str(e["dur"]), "-an"] + (["-vf", ",".join(esc)] if esc else []) + \
              ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp]
    subprocess.run(cmd, check=True); os.replace(tmp, out)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    lista = os.path.abspath(a[0] if a else os.path.join(AQUI, "..", "plantillas", "material.json"))
    base = os.path.dirname(lista); m = json.load(open(lista, encoding="utf-8")); faltan = 0; guardados = {}
    if "--huellas" in sys.argv:  # para quien arma una lista nueva: anota la huella de cada archivo
        for e in m["archivos"]:
            e["huella"] = huella(os.path.join(base, e["a"]))
        json.dump(m, open(lista, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("huellas anotadas"); return
    if "--ver" not in sys.argv and not shutil.which("ffmpeg"):
        raise SystemExit("falta ffmpeg en el PATH (https://ffmpeg.org/download.html)")
    for e in m["archivos"]:
        r = revisar(base, e)
        if r and "--ver" not in sys.argv:
            print(f"  trayendo  {e['a']} …", flush=True)
            try:
                hacer(base, e, guardados); r = revisar(base, e)
            except Exception as x:
                r = f"no pude bajarlo: {x}. Ficha: {e.get('pagina')}"
        print(f"  {'listo   ' if not r else 'REVISA  '}  {e['a']}" + (f"  → {r}" if r else "")); faltan += bool(r)
    for c in guardados.values():
        os.path.exists(c) and os.remove(c)
    print("material completo" if not faltan else f"faltan {faltan} archivo(s)" + ("; bájalos con: python3 scripts/bajar_material.py" if "--ver" in sys.argv else ""))
    sys.exit(1 if faltan else 0)


if __name__ == "__main__":
    main()
