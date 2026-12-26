#!/usr/bin/env python3
"""Métricas comparables de cuadro y de tubo. Imprime JSON.

  python3 medir.py img1 [img2 ...]
  python3 medir.py img --tubo x0,y0,x1,y1                     pantalla recta
  python3 medir.py img --tubo x0,y0,x1,y1,x2,y2,x3,y3         cuadrilátero (SI, SD, ID, II), se endereza
      [--renglon x0,y0,x1,y1,N]   caja de UN renglón con N caracteres (contando espacios), en la
                                  pantalla enderezada a 720 px de alto; se puede repetir
      [--salida r.png]            guarda la pantalla enderezada para leer esas cajas
  --recorte x0,y0,x1,y1           mide el cuadro solo dentro de esa caja (quita franjas o rótulos)

Todo va en luma BT.601 de 8 bits con gamma. Las longitudes del tubo van en % del alto del marco.
Requiere numpy y opencv-python."""
import sys, json, argparse
import numpy as np, cv2

ALTO = 720
hexa = lambda bgr: '#%02x%02x%02x' % tuple(int(round(float(c))) for c in bgr[::-1])
luma = lambda im: cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)

def paleta(px, k=8):
    """K-medias en Lab, semilla fija, sobre pixeles BGR (N,3)."""
    r = np.random.default_rng(7)
    if len(px) > 60000: px = px[r.choice(len(px), 60000, replace=False)]
    lab = cv2.cvtColor(px.reshape(-1, 1, 3).astype(np.float32) / 255, cv2.COLOR_BGR2Lab).reshape(-1, 3)
    cv2.setRNGSeed(7)
    _, e, _ = cv2.kmeans(lab, k, None, (3, 60, .1), 3, cv2.KMEANS_PP_CENTERS)
    e = e.ravel(); n = np.bincount(e, minlength=k)
    return [dict(hex=hexa(np.median(px[e == i], 0)), pct=round(100 * n[i] / len(px), 1)) for i in np.argsort(-n) if n[i]]

def cuadro(px):
    """px: pixeles BGR (N,3) uint8."""
    px = px.reshape(-1, 3); y = luma(px.reshape(-1, 1, 3)).ravel().astype(float)
    p5, p25, p50, p75, p95, p99 = np.percentile(y, [5, 25, 50, 75, 95, 99])
    lab = cv2.cvtColor(px.reshape(-1, 1, 3).astype(np.float32) / 255, cv2.COLOR_BGR2Lab).reshape(-1, 3)
    som, luz = y <= p25, y >= p95
    t = lambda m: dict(hex=hexa(px[m].mean(0)), a=round(float(lab[m, 1].mean()), 1), b=round(float(lab[m, 2].mean()), 1))
    S, L = t(som), t(luz)
    return dict(negro_pct=round(100 * (y < 40).mean(), 1), medios_40_110_pct=round(100 * ((y >= 40) & (y < 110)).mean(), 1), mediana=round(p50, 1), media=round(y.mean(), 1), p5=round(p5, 1),
                p95=round(p95, 1), p99=round(p99, 1), altas_luces_pct=round(100 * (y > 200).mean(), 2),
                contraste_p95_p50=round(p95 / max(p50, 1), 2), sombras=S, luces=L,
                separacion_b_luces_menos_sombras=round(L['b'] - S['b'], 1), paleta=paleta(px))

def endereza(im, q, H=ALTO):
    if len(q) == 4: x0, y0, x1, y1 = q; q = [x0, y0, x1, y0, x1, y1, x0, y1]
    q = np.float32(q).reshape(4, 2); n = np.linalg.norm
    h = (n(q[3] - q[0]) + n(q[2] - q[1])) / 2; w = (n(q[1] - q[0]) + n(q[2] - q[3])) / 2
    W = int(round(H * w / h)); M = cv2.getPerspectiveTransform(q, np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
    return cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_CUBIC), float(h), float(w)

def corridas(m):
    """Largos de las corridas horizontales verdaderas de una máscara."""
    p = np.pad(m.astype(np.int8), ((0, 0), (1, 1))); d = np.diff(p, axis=1)
    return np.argwhere(d == -1)[:, 1] - np.argwhere(d == 1)[:, 1]

def paso(perfil, lo, hi):
    """Periodo dominante de un perfil 1D por autocorrelación; devuelve (periodo, fuerza 0-1)."""
    p = perfil - cv2.GaussianBlur(perfil.reshape(1, -1).astype(np.float32), (0, 0), hi).ravel()
    f = np.fft.rfft(p, 2 * len(p)); a = np.fft.irfft(np.abs(f) ** 2)[:len(p)]; a /= max(a[0], 1e-9)
    c = [i for i in range(max(lo, 2), min(hi, len(a) - 1)) if a[i] >= a[i - 1] and a[i] > a[i + 1]]
    if not c: return None, 0.
    i = max(c, key=lambda j: a[j]); return i, round(float(a[i]), 2)

def tubo(im, q, renglones=()):
    r, h, w = endereza(im, q); H, W = r.shape[:2]; pc = 100 / H
    y = luma(r).astype(np.float32); fondo = float(np.percentile(y, 20)); pico = float(np.percentile(y, 99))
    loc = cv2.GaussianBlur(y, (0, 0), 45)
    u, _ = cv2.threshold(y.astype(np.uint8), 0, 255, cv2.THRESH_OTSU)
    tinta = y > max(u, fondo + .35 * (pico - fondo)); tinta[:3] = tinta[-3:] = False
    c = corridas(tinta[:, 3:-3]); c = c[(c >= 2) & (c < .03 * H)]
    trazo = float(np.median(c)) if len(c) else float('nan')
    # video inverso: lo que sobrevive a una apertura de 2.6 trazos, cerrado para incluir la letra calada
    k = max(int(round(2.6 * trazo)), 5) if trazo == trazo else 9
    bloque = cv2.morphologyEx(tinta.astype(np.uint8), cv2.MORPH_OPEN, np.ones((k, k), np.uint8))
    bloque = cv2.morphologyEx(bloque, cv2.MORPH_CLOSE, np.ones((3 * k, 3 * k), np.uint8))
    # halo: luma mediana según la distancia al borde de la tinta, sobre el valle lejano
    d = cv2.distanceTransform((~tinta).astype(np.uint8), cv2.DIST_L2, 5); n = int(max(40, 8 * (trazo if trazo == trazo else 5)))
    E = np.array([np.median(y[(d > i - .5) & (d <= i + .5)]) if ((d > i - .5) & (d <= i + .5)).sum() > 200 else np.nan for i in range(1, n)])
    E = E[~np.isnan(E)]; valle = E.min() if len(E) else fondo; ex = (E - valle) / max(E[0] - valle, 1e-6)
    med = lambda f: next((round((i + 1) / trazo, 2) for i, v in enumerate(ex) if v < f), None)
    din = cv2.distanceTransform(tinta.astype(np.uint8), cv2.DIST_L2, 5); col = lambda m: hexa(np.median(r[m], 0)) if m.sum() > 50 else None
    nuc = tinta & (y >= np.percentile(y[tinta], 90)); cue = tinta & (din >= 1.5) & ~nuc
    cerca = (d > .5 * trazo) & (d <= 1.0 * trazo); lejos = d > 4 * trazo
    # barrido y rejilla: solo fuera de la tinta
    lib = (d > 1.0 * trazo).astype(np.float32); yy = y * lib
    pf = lambda ax: yy.sum(ax) / np.maximum(lib.sum(ax), 1)
    esc = H / h
    bar = paso(pf(1), 2, max(6, int(5 * esc))) if h >= 300 else (None, 0.)
    rx, ry = paso(pf(0), int(.015 * H), int(.12 * H)), paso(pf(1), int(.015 * H), int(.12 * H))
    out = dict(alto_px_origen=round(h, 1), proporcion=round(w / h, 3), trazo_pct=round(trazo * pc, 2), trazo_px_origen=round(trazo / esc, 2),
               tinta_pct=round(float(100 * tinta.mean()), 1), inverso_pct=round(float(100 * bloque.mean()), 1), fondo_luma=round(fondo, 1), pico_luma=round(pico, 1),
               fondo_sobre_pico=round(fondo / pico, 3), negro_pct=round(100 * (y < 40).mean(), 1),
               halo_media_distancia_en_trazos=med(.5), halo_decima_en_trazos=med(.1),
               halo_a_1_trazo_sobre_pico=round(float(E[min(max(int(round(trazo)) - 1, 0), len(E) - 1)]) / pico, 3) if len(E) else None,
               color=dict(nucleo=col(nuc), cuerpo=col(cue), halo=col(cerca), fondo=col(lejos)),
               rejilla=dict(x_pct=rx[0] and round(rx[0] * pc, 2), x_fuerza=rx[1], y_pct=ry[0] and round(ry[0] * pc, 2), y_fuerza=ry[1]),
               barrido=dict(periodo_px_origen=bar[0] and round(bar[0] / esc, 2), fuerza=bar[1]), renglones=[])
    for x0, y0, x1, y1, N in renglones:
        s = y[int(y0):int(y1), int(x0):int(x1)]; orilla = np.concatenate([s[:2].ravel(), s[-2:].ravel()]); inv = np.median(orilla) > (np.percentile(s, 3) + np.percentile(s, 97)) / 2; s = 255 - s if inv else s
        lo, hi = np.percentile(s, 15), np.percentile(s, 97); m = s > (lo + hi) / 2
        fy = m.mean(1); fx = m.mean(0); iy = np.where(fy > .25 * fy.max())[0]; ix = np.where(fx > 0.04)[0]
        cap = iy[-1] - iy[0] + 1; av = (ix[-1] - ix[0] + 1) / (N - .15); cc = corridas(m); cc = cc[(cc >= 2) & (cc < .45 * av)]
        out['renglones'].append(dict(caja=[x0, y0, x1, y1], n=int(N), inverso=bool(inv), mayuscula_pct=round(cap * pc, 2), avance_pct=round(av * pc, 2),
             columnas_en_ancho=round(W / av, 1), trazo_pct=round(float(np.median(cc)) * pc, 2) if len(cc) else None,
             trazo_sobre_mayuscula=round(float(np.median(cc)) / cap, 3) if len(cc) else None))
    return out, r

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('img', nargs='+'); a.add_argument('--tubo'); a.add_argument('--renglon', action='append', default=[])
    a.add_argument('--recorte'); a.add_argument('--salida'); a = a.parse_args(); nums = lambda s: [float(v) for v in s.split(',')]
    R = {}
    for f in a.img:
        im = cv2.imread(f)
        if im is None: R[f] = dict(error='no se pudo abrir'); continue
        z = im
        if a.recorte: x0, y0, x1, y1 = map(int, nums(a.recorte)); z = im[y0:y1, x0:x1]
        R[f] = dict(tam=[im.shape[1], im.shape[0]], cuadro=cuadro(z))
        if a.tubo:
            q = nums(a.tubo)
            if len(q) not in (4, 8): sys.exit('--tubo lleva 4 u 8 números')
            R[f]['tubo'], r = tubo(im, q, [nums(s) for s in a.renglon])
            if a.salida: cv2.imwrite(a.salida, r)
    print(json.dumps(R, ensure_ascii=False, indent=1, default=float))
