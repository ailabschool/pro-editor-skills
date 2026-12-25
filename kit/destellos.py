#!/usr/bin/env python3
"""Cuenta los destellos por segundo de un video, para no lastimar a quien es fotosensible.

  python3 kit/destellos.py final.mp4
  python3 kit/destellos.py examples/rectangulos_revelado/edl_169.json     # antes de renderizar: dibuja los cuadros en chico
  python3 kit/destellos.py final.mp4 --area 0.25 --max 3

Un destello es subir y bajar (o bajar y subir) la luz al menos 10 % del máximo, con el lado oscuro por debajo de 80 %, en
una cuarta parte del cuadro o más. También cuenta el rojo saturado que prende y apaga. Es la regla de «tres destellos» de
WCAG 2.2 (criterio 2.3.1) aplicada a una rejilla de 32×18. Sale con error si algún segundo pasa del máximo.
No sustituye a un análisis certificado (Harding); sirve para corregir en la mesa de edición."""
import argparse, json, os, sys
import cv2, numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
_x = np.arange(256) / 255.0
LINEAL = np.where(_x <= .04045, _x / 12.92, ((_x + .055) / 1.055) ** 2.4).astype(np.float32)


def cuadros(ruta):
    """Generador de (fps, cuadro BGR chico)."""
    if ruta.lower().endswith(".json"):
        sys.path.insert(0, AQUI)
        import proedit as PE
        e = json.load(open(ruta, encoding="utf-8"))
        w, h = PE.FORMATOS[e["formato"]] if "formato" in e and "w" not in e else (e.get("w", 1920), e.get("h", 1080))
        k = 240 / max(w, h)
        e["w"], e["h"] = int(w * k) // 2 * 2, int(h * k) // 2 * 2
        r = PE.Render(e, os.path.dirname(os.path.abspath(ruta)))
        for g in range(r.total):
            yield r.fps, r.frame(g)
    else:
        v = cv2.VideoCapture(ruta)
        if not v.isOpened():
            raise SystemExit(f"no puedo abrir {ruta}")
        fps = v.get(cv2.CAP_PROP_FPS) or 24
        while True:
            ok, f = v.read()
            if not ok:
                break
            yield fps, f


def cambios(serie, umbral, techo):
    """Por celda, los cuadros donde la serie termina de cambiar al menos `umbral` en sentido contrario al cambio anterior.
    Devuelve una matriz (cuadros, celdas) de -1, 0, 1."""
    n, m = serie.shape
    ext, sent = serie[0].copy(), np.zeros(m, np.int8)
    out = np.zeros((n, m), np.int8)
    for i in range(1, n):
        s = serie[i]
        d = s - ext
        ok = np.minimum(s, ext) < techo
        sube, baja = (d >= umbral) & ok & (sent <= 0), (d <= -umbral) & ok & (sent >= 0)
        out[i][sube], out[i][baja] = 1, -1
        sent = np.where(sube, 1, np.where(baja, -1, sent)).astype(np.int8)
        ext = np.where(sube | baja, s, np.where(sent > 0, np.maximum(ext, s), np.where(sent < 0, np.minimum(ext, s), ext)))
    return out


def medir(ruta, area=.25):
    L, RJ, fps = [], [], 24
    for fps, f in cuadros(ruta):
        h, w = f.shape[:2]
        q = cv2.resize(f, (32, 18) if w >= h else (18, 32), interpolation=cv2.INTER_AREA)
        b, g, r = (LINEAL[q[..., c]].ravel() for c in range(3))
        L.append(.2126 * r + .7152 * g + .0722 * b)
        s = r + g + b
        RJ.append(np.where(r >= .8 * np.maximum(s, 1e-4), np.maximum(r - g - b, 0), 0))
    tr = {}
    for nombre, serie, um, techo in (("luz", L, .10, .80), ("rojo", RJ, 20 / 320, 9)):
        c = cambios(np.array(serie, np.float32), um, techo)
        # el cambio cuenta para la pantalla si lo hace a la vez (en dos cuadros) al menos `area` del cuadro, en el mismo sentido
        ev, ult = [], 0
        for i in range(1, len(c)):
            for sg in (1, -1):
                if ((c[i] == sg) | (c[i - 1] == sg)).mean() >= area and sg != ult:
                    ev.append(i); ult = sg
                    break
        tr[nombre] = ev
    return fps, len(L), tr


def por_segundo(ev, fps, n):
    """(máximo de destellos en un segundo, cuadro donde empieza, cuadros que caen en segundos pasados de 3)."""
    ev = np.array(ev)
    cta = [int(((ev >= i) & (ev < i + fps)).sum()) // 2 for i in range(max(n, 1))] if len(ev) else [0]
    k = int(np.argmax(cta))
    return cta[k], k, cta


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--area", type=float, default=.25); ap.add_argument("--max", type=int, default=3)
    a = ap.parse_args()
    fps, n, tr = medir(a.video, a.area)
    mal = False
    for nombre, ev in tr.items():
        m, k, cta = por_segundo(ev, fps, n)
        print(f"  {nombre:5} {len(ev) // 2:3} destellos en {n / fps:.1f} s; lo más junto: {m} en un segundo (desde {k / fps:.2f} s, cuadro {k})")
        if m > a.max:
            mal = True
            ini = [i for i in range(len(cta)) if cta[i] > a.max]
            print(f"         pasa de {a.max} por segundo entre {ini[0] / fps:.2f} y {(ini[-1] + fps) / fps:.2f} s: quita alternancias, acércales la luz a las dos tomas o reduce la ventana")
    print("  Dentro del límite." if not mal else "  FALLA: hay segundos con demasiados destellos.")
    sys.exit(1 if mal else 0)


if __name__ == "__main__":
    main()
