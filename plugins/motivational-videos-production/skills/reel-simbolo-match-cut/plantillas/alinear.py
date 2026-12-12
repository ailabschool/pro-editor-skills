#!/usr/bin/env python3
"""Detección del símbolo en una imagen y transformación para que coincida entre planos.

Cada método devuelve un dict «geometría» en píxeles de la imagen original:
  {"cx", "cy", "tam", "angulo", "metodo", "bbox", "y_linea"?}
  tam    = diámetro equivalente (o alto/ancho de caja si medida lo pide)
  angulo = eje principal en grados (0 = horizontal); None si no aplica

Métodos:
  objeto   : separa el objeto del fondo (color del borde) -> componente mayor (fotos sobre fondo liso, recortes)
  alfa     : canal alfa del PNG (logotipos, recortes)
  circulo  : el círculo más grande y nítido (Hough) dentro de [r_min, r_max] (tazas, platos, lunas, anillos)
  color    : píxeles de un color (HSV) -> centroide y eje (hilo rojo, mancha de acento)
  linea    : línea de un color que cruza el cuadro -> altura en el centro y ángulo (hilo, horizonte de color)
  brillo   : zona clara (o oscura) dentro de una región, umbral Otsu (latte art sobre café, luna sobre cielo)
  manual   : valores escritos a mano (cx, cy, tam, angulo en fracciones 0..1 del ancho/alto)

CLI de depuración:  python3 alinear.py imagen.png metodo [clave=valor ...]  -> imprime y guarda imagen_debug.jpg
"""
import json, math, sys
import cv2
import numpy as np


def hex2bgr(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return b, g, r


def _geo_de_mascara(m, medida="diametro"):
    m = (m > 0).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    if n <= 1:
        return None
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    comp = (lab == k).astype(np.uint8)
    mo = cv2.moments(comp, binaryImage=True)
    cx, cy = mo["m10"] / mo["m00"], mo["m01"] / mo["m00"]
    mu20, mu02, mu11 = mo["mu20"] / mo["m00"], mo["mu02"] / mo["m00"], mo["mu11"] / mo["m00"]
    ang = 0.5 * math.degrees(math.atan2(2 * mu11, mu20 - mu02))
    x, y, w, h = st[k, :4]
    area = st[k, cv2.CC_STAT_AREA]
    tam = {"diametro": 2 * math.sqrt(area / math.pi), "alto": h, "ancho": w, "caja": max(w, h)}[medida]
    return {"cx": float(cx), "cy": float(cy), "tam": float(tam), "angulo": float(ang), "bbox": [int(x), int(y), int(w), int(h)], "mascara": comp}


def detectar(img, metodo="objeto", **p):
    """img: BGR o BGRA (np.uint8). Devuelve geometría o None."""
    H, W = img.shape[:2]
    medida = p.get("medida", "diametro")
    if metodo == "manual":
        return {"cx": p["cx"] * W, "cy": p["cy"] * H, "tam": p["tam"] * W, "angulo": p.get("angulo"), "metodo": "manual"}
    if metodo == "alfa":
        if img.shape[2] < 4:
            raise ValueError("la imagen no tiene alfa")
        m = (img[..., 3] > p.get("umbral", 40)).astype(np.uint8)
        if p.get("rellenar", True):  # un anillo cuenta como disco (contiene al resto del logotipo)
            cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            m = np.zeros_like(m)
            cv2.drawContours(m, cnts, -1, 1, -1)
        g = _geo_de_mascara(m, medida)
    elif metodo == "objeto":
        bgr = img[..., :3].astype(np.int16)
        b = max(2, int(min(H, W) * 0.02))
        borde = np.concatenate([bgr[:b].reshape(-1, 3), bgr[-b:].reshape(-1, 3), bgr[:, :b].reshape(-1, 3), bgr[:, -b:].reshape(-1, 3)])
        fondo = np.median(borde, 0)
        dist = np.sqrt(((bgr - fondo) ** 2).sum(2)).astype(np.float32)
        dist = cv2.GaussianBlur(dist, (0, 0), max(1, W / 400))
        thr = p.get("tol") or max(18.0, cv2.threshold(np.clip(dist, 0, 255).astype(np.uint8), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[0])
        m = (dist > thr).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        # rellenar huecos: el símbolo es la silueta completa
        cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        m2 = np.zeros_like(m)
        cv2.drawContours(m2, cnts, -1, 1, -1)
        g = _geo_de_mascara(m2, medida)
    elif metodo == "circulo":
        gray = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2GRAY)
        esc = 640 / max(H, W)
        sm = cv2.resize(gray, (int(W * esc), int(H * esc)))
        sm = cv2.medianBlur(sm, 5)
        rmin = int(p.get("r_min", 0.12) * min(sm.shape))
        rmax = int(p.get("r_max", 0.48) * min(sm.shape))
        cs = cv2.HoughCircles(sm, cv2.HOUGH_GRADIENT, dp=1.2, minDist=10, param1=p.get("canny", 90), param2=p.get("votos", 40),
                              minRadius=rmin, maxRadius=rmax)
        if cs is None:
            return None
        cs = cs[0]
        cx0, cy0 = sm.shape[1] / 2, sm.shape[0] / 2
        # «votos» (por defecto): el círculo con más evidencia (OpenCV los devuelve ordenados);
        # «centro»: el más cercano al centro; «mayor»: el más grande entre los primeros candidatos.
        # concentrico = interior | exterior: entre los círculos con el mismo centro que el elegido, toma el menor/mayor.
        el = p.get("elegir", "votos")
        if el == "centro":
            c = min(cs, key=lambda c: math.hypot(c[0] - cx0, c[1] - cy0) - 0.2 * c[2])
        elif el == "mayor":
            c = max(cs[: p.get("candidatos", 6)], key=lambda c: c[2])
        else:
            c = cs[0]
        if p.get("concentrico"):
            mismos = [d for d in cs if math.hypot(d[0] - c[0], d[1] - c[1]) < 0.06 * c[2] + 3]
            c = (min if p["concentrico"] == "interior" else max)(mismos, key=lambda d: d[2])
        g = {"cx": float(c[0] / esc), "cy": float(c[1] / esc), "tam": float(2 * c[2] / esc), "angulo": None}
    elif metodo in ("color", "linea"):
        hsv = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2HSV)
        tono = p.get("tono")
        if tono is None:
            col = np.uint8([[hex2bgr(p.get("color", "#C8141E"))]])
            tono = int(cv2.cvtColor(col, cv2.COLOR_BGR2HSV)[0, 0, 0])
        dt = p.get("tol_tono", 9)
        dh = np.abs(hsv[..., 0].astype(int) - tono)
        dh = np.minimum(dh, 180 - dh)
        m = ((dh <= dt) & (hsv[..., 1] >= p.get("sat_min", 120)) & (hsv[..., 2] >= p.get("val_min", 70))).astype(np.uint8)
        if metodo == "color":
            g = _geo_de_mascara(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), medida)
        else:
            ys, xs = np.nonzero(m)
            if len(xs) < W * 0.2:
                return None
            # por columna, mediana de y; ajuste robusto de recta
            cols = {}
            for x, y in zip(xs[:: max(1, len(xs) // 20000)], ys[:: max(1, len(xs) // 20000)]):
                cols.setdefault(x // 4, []).append(y)
            px = np.array([k * 4 + 2 for k in cols])
            py = np.array([np.median(v) for v in cols.values()])
            a, b = np.polyfit(px, py, 1)
            res = np.abs(py - (a * px + b))
            ok = res < max(4, np.percentile(res, 70))
            a, b = np.polyfit(px[ok], py[ok], 1)
            grosor = m[:, int(W / 2)].sum() if m[:, int(W / 2)].sum() > 0 else 6
            g = {"cx": W / 2, "cy": float(a * W / 2 + b), "tam": float(max(grosor, 2)), "angulo": math.degrees(math.atan(a)),
                 "y_linea": float(a * W / 2 + b)}
    elif metodo == "brillo":
        gray = cv2.cvtColor(img[..., :3], cv2.COLOR_BGR2GRAY)
        roi = p.get("region")  # [x, y, w, h] en fracciones; p. ej. el interior de la taza
        mask_roi = np.zeros_like(gray)
        if roi:
            x, y, w, h = int(roi[0] * W), int(roi[1] * H), int(roi[2] * W), int(roi[3] * H)
            cv2.ellipse(mask_roi, (x + w // 2, y + h // 2), (w // 2, h // 2), 0, 0, 360, 255, -1) if p.get("roi_eliptica", True) \
                else cv2.rectangle(mask_roi, (x, y), (x + w, y + h), 255, -1)
        else:
            mask_roi[:] = 255
        vals = gray[mask_roi > 0]
        t, _ = cv2.threshold(vals.reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        m = (gray > t) if not p.get("oscuro") else (gray < t)
        m = (m & (mask_roi > 0)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        g = _geo_de_mascara(m, medida)
    else:
        raise ValueError("método desconocido: " + metodo)
    if g:
        g["metodo"] = metodo
    return g


def matriz(src, dst, rotar=False):
    """Similitud 2×3 que lleva el símbolo src (geometría en px de la imagen) a dst (px del lienzo)."""
    s = dst["tam"] / max(src["tam"], 1e-6)
    a = 0.0
    if rotar and src.get("angulo") is not None and dst.get("angulo") is not None:
        a = dst["angulo"] - src["angulo"]
        a = (a + 90) % 180 - 90  # el eje no tiene sentido: elige el giro más corto
    M = cv2.getRotationMatrix2D((src["cx"], src["cy"]), -a, s)
    M[0, 2] += dst["cx"] - src["cx"]
    M[1, 2] += dst["cy"] - src["cy"]
    return M


def depurar(img, g, ruta):
    out = img[..., :3].copy()
    if g:
        c = (int(g["cx"]), int(g["cy"]))
        r = int(g["tam"] / 2)
        cv2.circle(out, c, max(3, r), (0, 255, 255), max(2, out.shape[1] // 300))
        cv2.drawMarker(out, c, (0, 0, 255), cv2.MARKER_CROSS, out.shape[1] // 15, max(2, out.shape[1] // 300))
        if g.get("angulo") is not None:
            a = math.radians(g["angulo"])
            L = r or out.shape[1] // 4
            cv2.line(out, (int(c[0] - L * math.cos(a)), int(c[1] - L * math.sin(a))), (int(c[0] + L * math.cos(a)), int(c[1] + L * math.sin(a))), (255, 0, 255), 2)
    cv2.imwrite(ruta, out)


if __name__ == "__main__":
    ruta, metodo = sys.argv[1], sys.argv[2]
    kw = {}
    for a in sys.argv[3:]:
        k, v = a.split("=", 1)
        try:
            v = json.loads(v)
        except Exception:
            pass
        kw[k] = v
    img = cv2.imread(ruta, cv2.IMREAD_UNCHANGED)
    if img.ndim == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    g = detectar(img, metodo, **kw)
    if g:
        g.pop("mascara", None)
    print(json.dumps(g, indent=1))
    depurar(img, g, ruta.rsplit(".", 1)[0] + "_debug.jpg")
