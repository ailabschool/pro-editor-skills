"""Rehace las fotos recortadas del ejemplo desde los originales de la NASA (dominio público, images.nasa.gov).
  python3 hacer_recortes.py <carpeta con iss075e0263935.jpg, iss066e080432.jpg y las 16 fotos de AMANECERES (versión ~large)>
Escribe en src/: astronauta.jpg + astronauta_m.png (recorte con GrabCut y trazo guía), estacion_foto.jpg + estacion_m.png
(la estación sobre negro: basta la luz), horizonte_m.png (borde de la Tierra en amanece.mp4) y am_01..16.jpg."""
import os, sys
import cv2, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(AQUI, "src")
AMANECERES = ["iss073e0988954", "iss072e487315", "iss074e0779393", "iss073e1068530", "iss074e0796544", "iss071e001425", "iss066e152098", "iss074e0784492",
              "iss071e092499", "iss067e124188", "iss071e487194", "iss069e023948", "iss061e123468", "iss067e189024", "iss072e030246", "iss072e010164"]
ZOOM = {"iss074e0779393": .8, "iss074e0784492": .62, "iss071e487194": .42, "iss072e030246": .3, "iss072e010164": .8, "iss061e123468": .7, "iss071e092499": .32, "iss071e001425": .3, "iss072e487315": .4}
CONTORNO = [[790, 85], [930, 95], [1040, 125], [1090, 165], [1150, 250], [1165, 370], [1225, 430], [1225, 490], [1180, 515], [1240, 530], [1262, 560], [1220, 650],
            [1215, 720], [1240, 800], [1290, 860], [1330, 960], [1420, 1000], [1500, 1090], [1540, 1180], [1560, 1280], [460, 1280], [455, 1180], [470, 1080],
            [475, 980], [480, 850], [470, 760], [380, 745], [360, 690], [365, 600], [395, 575], [380, 480], [385, 330], [430, 250], [455, 212], [520, 205], [600, 140], [700, 100]]
INSIGNIAS = [[[1100, 505], [1290, 505], [1290, 670], [1090, 670]], [[1015, 510], [1065, 505], [1060, 605], [1010, 615]], [[495, 735], [665, 735], [665, 875], [495, 875]], [[670, 625], [745, 625], [745, 695], [670, 695]]]

def mayor(a):
    n, l, s, _ = cv2.connectedComponentsWithStats(a)
    return np.where(l == 1 + np.argmax(s[1:, 4]), 255, 0).astype(np.uint8)

def tapa(a, area):
    n, l, s, _ = cv2.connectedComponentsWithStats(255 - a)
    for i in range(1, n):
        if s[i, 4] < area:
            a[l == i] = 255
    return a

def astronauta(d):
    x = cv2.imread(os.path.join(d, "iss075e0263935.jpg")); h, w = x.shape[:2]
    g = np.zeros((h, w), np.uint8); cv2.fillPoly(g, [np.array(CONTORNO, np.int32)], 255)
    m = np.full((h, w), cv2.GC_BGD, np.uint8)
    m[cv2.dilate(g, np.ones((25, 25))) > 0] = cv2.GC_PR_BGD; m[g > 0] = cv2.GC_PR_FGD; m[cv2.erode(g, np.ones((41, 41))) > 0] = cv2.GC_FGD
    cv2.setRNGSeed(1); cv2.grabCut(x, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
    a = mayor(np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8))
    a = tapa(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((9, 9))), 6000)
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3))), (0, 0), 1.3)
    p = np.zeros((h, w), np.uint8)       # bandera y parches sin color: la persona no se identifica
    for q in INSIGNIAS:
        cv2.fillPoly(p, [np.array(q, np.int32)], 255)
    p = cv2.GaussianBlur(p, (0, 0), 5)[..., None] / 255.
    gris = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY)
    gris = cv2.merge([cv2.convertScaleAbs(cv2.max(gris, cv2.GaussianBlur(gris, (0, 0), 25)), alpha=.95)] * 3)
    x = (x * (1 - p) + gris * p).astype(np.uint8)
    # lienzo con aire a los lados y arriba: el mismo recorte sirve en 16:9 y en 9:16
    W, H = 1760, 1560
    fx, fm = np.zeros((H, W, 3), np.uint8), np.zeros((H, W), np.uint8)
    ox, oy = W // 2 - 850, H - h
    x0, x1 = max(0, -ox), min(w, W - ox)
    fx[oy:, ox + x0:ox + x1], fm[oy:, ox + x0:ox + x1] = x[:, x0:x1], a[:, x0:x1]
    fx[cv2.dilate(fm, np.ones((15, 15))) == 0] = 0
    cv2.imwrite(os.path.join(SRC, "astronauta.jpg"), fx, [1, 88]); cv2.imwrite(os.path.join(SRC, "astronauta_m.png"), fm)

def estacion(d):
    x = cv2.imread(os.path.join(d, "iss066e080432.jpg"))
    a = cv2.threshold(cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (0, 0), 1.2), 26, 255, cv2.THRESH_BINARY)[1]
    a = tapa(cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((13, 13))), 2500)
    n, l, s, _ = cv2.connectedComponentsWithStats(a)
    for i in range(1, n):
        if s[i, 4] < 400:
            a[l == i] = 0
    cv2.imwrite(os.path.join(SRC, "estacion_foto.jpg"), x, [1, 86]); cv2.imwrite(os.path.join(SRC, "estacion_m.png"), cv2.GaussianBlur(a, (0, 0), 1.2))

def horizonte():
    """Borde de la Tierra: por columna, donde termina la franja azul del aire y empieza el suelo; se ajusta una parábola."""
    c = cv2.VideoCapture(os.path.join(SRC, "amanece.mp4")); c.set(cv2.CAP_PROP_POS_MSEC, 1500); ok, f = c.read()
    h, w = f.shape[:2]; az = cv2.GaussianBlur(f[..., 0].astype(np.float32), (0, 0), 6)
    xs = np.arange(40, w - 40, 20); ys = [int(h * .35) + int(np.argmax(az[int(h * .35):int(h * .68), q])) for q in xs]
    p = np.polyfit(xs, ys, 2)
    for _ in range(3):                   # sin los puntos que se salen (ciudades muy claras)
        e = np.abs(np.polyval(p, xs) - ys); k = e < max(np.median(e) * 2.5, 3); p = np.polyfit(xs[k], np.array(ys)[k], 2)
    y = np.polyval(p, np.arange(w))[None] - 4
    m = np.clip((np.arange(h)[:, None] - y) / 16., 0, 1)
    cv2.imwrite(os.path.join(SRC, "horizonte_m.png"), (m * 255).astype(np.uint8))

def amaneceres(d):
    for i, n in enumerate(AMANECERES, 1):
        x = cv2.imread(os.path.join(d, n + ".jpg")); h, w = x.shape[:2]
        g = cv2.GaussianBlur(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (0, 0), 25)      # encuadre cerrado sobre lo más luminoso
        _, _, _, (cx, cy) = cv2.minMaxLoc(g); cw = int(w * ZOOM.get(n, .5)); ch = int(cw * .75)
        x0, y0 = min(max(cx - cw // 2, 0), w - cw), min(max(cy - ch // 2, 0), h - ch)
        x = cv2.resize(x[y0:y0 + ch, x0:x0 + cw], (560, 420), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(SRC, f"am_{i:02d}.jpg"), x, [1, 84])

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    astronauta(sys.argv[1]); estacion(sys.argv[1]); horizonte(); amaneceres(sys.argv[1])
    print("listo:", len(os.listdir(SRC)), "archivos en src/")
