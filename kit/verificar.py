#!/usr/bin/env python3
"""Comprueba que esta máquina produce el mismo resultado que la referencia, antes de editar nada.

  python3 kit/verificar.py                      # instalación + todos los ejemplos que encuentre junto al kit
  python3 kit/verificar.py examples/tinta_particulas
  python3 kit/verificar.py --rapido             # solo instalación y material, sin renderizar

Revisa, en orden: Python y librerías, ffmpeg, fuentes, material del ejemplo y, por último, renderiza unos cuadros de
cada EDL y los compara con la huella guardada en `esperado.json`. Si todo dice OK, lo que renderices aquí se ve igual
que las imágenes de la skill. Si algo dice FALLA, el mensaje dice qué hacer.
"""
import os, sys, json, glob, shutil, subprocess, tempfile

KIT = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(KIT)
TOL = 7.0            # diferencia media permitida (0-255) entre la huella y tu cuadro
N_OK = N_MAL = 0


def ok(t):
    global N_OK; N_OK += 1; print("  OK     " + t)

def mal(t, que):
    global N_MAL; N_MAL += 1; print("  FALLA  " + t + "\n         → " + que)

def nota(t):
    print("  nota   " + t)


def instalacion():
    print("Instalación")
    v = sys.version_info
    (ok if v >= (3, 9) else lambda t: mal(t, "instala Python 3.9 o más nuevo"))(f"Python {v.major}.{v.minor}.{v.micro}")
    for mod, pip, para in (("cv2", "opencv-python", None), ("numpy", "numpy", None), ("PIL", "pillow", None),
                           ("mediapipe", "mediapipe", "recortar a la persona (texto detrás, siluetas, cabeza parlante)")):
        try:
            m = __import__(mod)
            ok(f"{pip} {getattr(m, '__version__', '')}")
        except Exception as x:
            if para:
                mal(f"{pip} no está instalado", f"pip install {pip}   (hace falta para {para}; sin él esas escenas fallan)")
            else:
                mal(f"{pip} no está instalado ({x})", f"pip install {pip}")
    if shutil.which("ffmpeg"):
        ok("ffmpeg en el PATH")
    else:
        mal("ffmpeg no está en el PATH", "instálalo (https://ffmpeg.org/download.html); sin él no se escribe el MP4")
    fs = glob.glob(os.path.join(KIT, "fonts", "*.ttf"))
    sis = glob.glob(os.path.join(KIT, "fonts", "sis", "*.?tf"))
    if fs:
        ok(f"fuentes del kit ({len(fs)} + {len(sis)} en fonts/sis)")
    else:
        mal("no encuentro kit/fonts", "copia la carpeta kit completa; sin sus fuentes el texto cambia de forma y de tamaño")
    try:
        sys.path.insert(0, KIT)
        import proedit
        proedit.load_plugins()
        ok(f"motor y {len(glob.glob(os.path.join(KIT, 'fx', '*.py')))} plugins cargan")
    except SystemExit as x:
        mal("el motor no carga", str(x))
    except Exception as x:
        mal("el motor no carga", f"{type(x).__name__}: {x}")
        return None
    return proedit


def huella(png):
    import cv2
    im = cv2.imread(png)
    if im is None:
        return None
    return cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (32, 32), interpolation=cv2.INTER_AREA).flatten().tolist()


def cuadros(base, edl, gs, tmp):
    """Renderiza varios cuadros de un EDL en un solo proceso -> ({cuadro: png}, mensaje de error)."""
    pngs = {g: os.path.join(tmp, f"{edl[:-5]}_{g}.png") for g in gs}
    args = [x for g, p in pngs.items() for x in ("--still", str(g), p)]
    r = subprocess.run([sys.executable, os.path.join(KIT, "proedit.py"), edl] + args, cwd=base, capture_output=True, text=True)
    err = [l for l in (r.stderr + r.stdout).splitlines() if l.strip() and not l.startswith(("W0000", "INFO", "WARNING"))]
    return pngs, "\n         ".join(err[-4:])


def ejemplo(base, proedit, rapido, crear):
    nombre = os.path.relpath(base, RAIZ)
    print(f"\nEjemplo {nombre}")
    edls = sorted(glob.glob(os.path.join(base, "edl*.json"))) or sorted(glob.glob(os.path.join(base, "borrador*.json")))
    if not edls:
        nota("no tiene edl*.json: corre primero `python3 build_edl.py` en esa carpeta")
        return
    falt = []
    for e in edls:
        try:
            for f in proedit.faltantes(json.load(open(e, encoding="utf-8")), base):
                if f not in falt:
                    falt.append(f)
        except Exception as x:
            mal(os.path.basename(e) + " no se puede leer", str(x))
    if falt:
        como = (f"python3 {os.path.join(KIT, 'material.py')} {base}   (baja y corta esos clips; necesita internet)"
                if os.path.exists(os.path.join(base, "material.json")) else "pon esos archivos en la carpeta o corrige la ruta en el EDL")
        mal(f"faltan {len(falt)} archivo(s) de material: " + ", ".join(os.path.basename(f) for f in falt[:6]), como)
        return
    ok("material completo")
    if rapido:
        return
    ep = os.path.join(base, "esperado.json")
    esp = {} if crear else (json.load(open(ep)) if os.path.exists(ep) else None)
    if esp is None:
        nota("sin esperado.json: no hay huella con qué comparar (el render no se comprobó)")
        return
    tmp = tempfile.mkdtemp()
    for e in edls:
        n = os.path.basename(e)
        if crear:
            j = json.load(open(e, encoding="utf-8"))
            tot = int(sum(s.get("dur", 0) for s in j.get("shots", [])))
            esp[n] = [{"cuadro": g} for g in sorted({max(0, int(tot * q)) for q in (0.3, 0.7)})]
        pngs, err = cuadros(base, n, [c["cuadro"] for c in esp[n]], tmp) if esp.get(n) else ({}, "")
        for c in esp.get(n, []):
            png = pngs[c["cuadro"]]
            if not os.path.exists(png):
                mal(f"{n} cuadro {c['cuadro']} no renderiza", err or "error sin mensaje")
                continue
            h = huella(png)
            if crear:
                c["huella"] = h
                continue
            d = sum(abs(a - b) for a, b in zip(h, c["huella"])) / len(h)
            if d <= TOL:
                ok(f"{n} cuadro {c['cuadro']} sale igual que la referencia (diferencia {d:.1f})")
            else:
                sal = os.path.join(base, f"verificar_{n[:-5]}_{c['cuadro']}.png")
                shutil.copyfile(png, sal)
                mal(f"{n} cuadro {c['cuadro']} sale distinto (diferencia {d:.1f}, tolerancia {TOL:.0f})",
                    f"compara {os.path.basename(sal)} con formatos.jpg de la skill. Causas usuales: cambiaste el material de src/, "
                    "falta una fuente o un modelo no se descargó (revisa los mensajes de arriba)")
    if crear:
        json.dump(esp, open(ep, "w"), separators=(",", ":"))
        print(f"  escrito {os.path.relpath(ep, RAIZ)}")
    shutil.rmtree(tmp, ignore_errors=True)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    rapido, crear = "--rapido" in sys.argv, "--crear" in sys.argv
    proedit = instalacion()
    if proedit is None:
        print("\nArregla la instalación y vuelve a correr esto.")
        sys.exit(1)
    bases = [os.path.abspath(x) for x in a] or sorted(
        os.path.dirname(p) for p in glob.glob(os.path.join(RAIZ, "examples", "*", "build_edl.py")) + glob.glob(os.path.join(RAIZ, "examples", "*", "*", "build_edl.py")))
    for b in bases:
        ejemplo(b, proedit, rapido, crear)
    print(f"\n{N_OK} OK, {N_MAL} con falla." + ("  Todo listo: esta máquina reproduce la referencia." if not N_MAL else
                                               "  Corrige lo marcado como FALLA antes de editar; si no, tu resultado no será el de la skill."))
    sys.exit(1 if N_MAL else 0)


if __name__ == "__main__":
    main()
