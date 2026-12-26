"""Arma src/vc_plata.png (con transparencia): la videocámara plateada vista desde atrás, con su pantallita abierta.

  python3 arma_camara.py

El cuerpo sale de una fotografía libre (src/camara_foto.jpg, ver CREDITS.md): se recorta del fondo blanco, se le quitan marcas,
se endereza como la ve quien graba y se pasa de plástico negro a plata. El marco de la pantalla se modela por código, con su
canto, su junta negra, el seguro y la bisagra. Imprime las 4 esquinas del vidrio, que van en build_edl.py."""
import cv2, numpy as np, os
AQUI = os.path.dirname(os.path.abspath(__file__))
W, H = 1720, 1300
rng = np.random.default_rng(7)

f = cv2.imread(os.path.join(AQUI, "src/camara_foto.jpg"))
g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
fondo = (cv2.GaussianBlur(g, (0, 0), 1.2) > 204).astype(np.uint8) * 255        # el papel blanco del estudio
flot = np.zeros((g.shape[0] + 2, g.shape[1] + 2), np.uint8)
for p in ((5, 5), (640, 760)):
    cv2.floodFill(fondo, flot, p, 128)
fondo = cv2.dilate((fondo == 128).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
fondo[200:255, 985:1065] = False                                               # el botón cromado no es fondo
f[cv2.dilate(fondo.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 30
g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)

# 1 · marcas y rótulos fuera: lo más claro que su alrededor dentro de cada caja
m = np.zeros_like(g)
base = cv2.medianBlur(g, 41)
base[540:670, 830:945] = cv2.medianBlur(g, 151)[540:670, 830:945]
for x0, y0, x1, y1 in ((600, 98, 712, 160), (700, 118, 800, 182), (808, 165, 905, 212), (897, 232, 950, 268), (1062, 238, 1128, 285), (925, 272, 1000, 305),
                       (868, 316, 930, 350), (776, 362, 822, 396), (822, 372, 892, 426), (778, 442, 820, 474), (708, 446, 756, 492), (700, 490, 745, 545),
                       (768, 556, 840, 604), (855, 580, 932, 655), (1130, 465, 1202, 520), (1090, 565, 1202, 640), (1055, 360, 1110, 402), (1055, 445, 1090, 480),
                       (1050, 528, 1090, 595), (1030, 630, 1076, 680), (636, 414, 664, 448), (1155, 415, 1178, 440), (1220, 440, 1262, 500)):
    d = np.abs(g[y0:y1, x0:x1].astype(int) - base[y0:y1, x0:x1]) > 11
    m[y0:y1, x0:x1] |= (d * 255).astype(np.uint8)
m = cv2.dilate(m, np.ones((5, 5), np.uint8))
liso = cv2.GaussianBlur(base, (0, 0), 6).astype(np.float32) + rng.normal(0, 4.5, g.shape)
k = cv2.GaussianBlur(m, (0, 0), 1.5).astype(np.float32) / 255
g = np.clip(g * (1 - k) + liso * k, 0, 255).astype(np.float32) / 255

# 2 · silueta del cuerpo (sin la pantalla de la foto): polígono a mano, afinado con el blanco del fondo
poly = np.int32([(556, 232), (575, 215), (482, 206), (478, 180), (492, 140), (520, 108), (560, 88), (600, 83), (690, 100), (800, 140), (905, 180),
                 (930, 192), (1010, 212), (1060, 232), (1165, 268), (1205, 290), (1240, 340), (1262, 380), (1266, 440), (1252, 500), (1215, 560), (1190, 610),
                 (1062, 672), (1040, 690), (1010, 712), (985, 706), (800, 640), (640, 545), (600, 538), (558, 520), (552, 400)])
a = np.zeros(g.shape, np.uint8)
cv2.fillPoly(a, [poly], 255, cv2.LINE_AA)
a[fondo] = 0
a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (0, 0), .8)

# 3 · de negro a plata: se levantan las sombras y se conserva el brillo
s = np.clip(.05 + 1.12 * np.power(g, .56), 0, 1)
s = s + (g - cv2.GaussianBlur(g, (0, 0), 3)) * .25
plata = np.dstack([s * 1.03, s * 1.0, s * .975])

# 4 · a la vista de quien graba: gira y se acuesta sobre la bisagra
bis = (560, 385)
M = cv2.getRotationMatrix2D(bis, 24, 1.62)
M[:, 2] += (815 - bis[0], 640 - bis[1])
cuerpo = cv2.warpAffine(plata.astype(np.float32), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
ac = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32) / 255
cuerpo = cv2.GaussianBlur(cuerpo, (0, 0), 1.0)
cuerpo = np.clip(cuerpo + rng.normal(0, .012, (H, W, 1)), 0, 1)

# el flash pega junto a la bisagra y arriba; hacia la derecha y abajo el cuerpo se hunde, y queda fuera de foco
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
luz = .10 + 1.12 * np.exp(-(((xx - 850) / 330) ** 2 + ((yy - 250) / 240) ** 2)) + .26 * np.exp(-(((xx - 1000) / 420) ** 2 + ((yy - 560) / 260) ** 2))
cuerpo = np.clip(cv2.GaussianBlur(cuerpo, (0, 0), 1.7) ** 1.5 * 1.18 * luz[:, :, None] + rng.normal(0, .010, (H, W, 1)), 0, 1).astype(np.float32)

# 5 · el marco de la pantalla


def caja(x0, y0, x1, y1, r):
    """distancia con signo a un rectángulo de esquinas redondas (negativa adentro)"""
    dx, dy = np.abs(xx - (x0 + x1) / 2) - (x1 - x0) / 2 + r, np.abs(yy - (y0 + y1) / 2) - (y1 - y0) / 2 + r
    return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r


def canto(d, ancho):
    """luz de un canto redondo: la normal sale de la distancia; la luz viene de arriba a la derecha y de frente"""
    gy, gx = np.gradient(d)
    t = np.clip(1 + d / ancho, 0, 1)
    nx, ny, nz = gx * t, gy * t, np.sqrt(np.clip(1 - t * t, 0, 1))
    return np.clip(nx * .30 - ny * .52 + nz * .80, 0, 1)


def pon(img, al, color, mas):
    k = mas[:, :, None]
    return img * (1 - k) + color * k, np.maximum(al, mas)


img, al = cuerpo, ac
X0, Y0, X1, Y1 = 150, 380, 790, 880
suave = lambda d, b=1.2: np.clip(.5 - d / b, 0, 1)
ruido = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.0) * .035 + cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 40) * 1.6
# detrás de la bisagra, el hueco oscuro
d = caja(760, 408, 900, 866, 18)
c = .13 + ruido * .6 + .05 * canto(d, 20)
img, al = pon(img, al, np.dstack([c, c, c]), cv2.GaussianBlur(suave(d).astype(np.float32), (0, 0), 1.5))
# bisagra: dos bloques entre el marco y el cuerpo
for y0, y1 in ((420, 560), (600, 700), (735, 850)):
    d = caja(772, y0, 868, y1, 14)
    c = canto(d, 26) * .56 + ruido * .8 + .02
    c -= .30 * np.exp(-((yy - (y0 + y1) / 2) / 3.0) ** 2) * (y1 - y0 > 130)
    img, al = pon(img, al, np.dstack([c * 1.03, c, c * .98]), suave(d))
# sombra del marco sobre el cuerpo
sm = cv2.GaussianBlur(suave(caja(X0 + 10, Y0 + 16, X1 + 26, Y1 + 20, 30)).astype(np.float32), (0, 0), 14)
img = img * (1 - .55 * sm[:, :, None] * (al[:, :, None]))
# seguro a la izquierda
d = caja(X0 - 16, 560, X0 + 20, 640, 8)
c = canto(d, 14) * .34 + .03
img, al = pon(img, al, np.dstack([c, c, c]), suave(d))
# marco
d = caja(X0, Y0, X1, Y1, 26)
c = canto(d, 17) * .86 + .10 + ruido + .10 * np.exp(-((xx - 700) ** 2 + (yy - 400) ** 2) / 90000)
c -= .05 * (yy - Y0) / (Y1 - Y0)
img, al = pon(img, al, np.dstack([c * 1.03, c, c * .975]), suave(d))
# escalón interior, junta negra y vidrio
GX0, GY0, GX1, GY1 = X0 + 62, Y0 + 50, X1 - 54, Y1 - 56
d = caja(GX0 - 17, GY0 - 17, GX1 + 17, GY1 + 17, 13)
c = np.clip(.42 - .30 * canto(d, 11) + ruido, 0, 1)
img, al = pon(img, al, np.dstack([c, c, c]), suave(d))
d = caja(GX0 - 9, GY0 - 9, GX1 + 9, GY1 + 9, 7)
img, al = pon(img, al, np.full((H, W, 3), .035, np.float32), suave(d))
# tornillos y raspones: el uso
for x, y in ((X0 + 26, Y1 - 26), (X1 - 24, Y1 - 26)):
    r = np.hypot(xx - x, yy - y)
    c = np.clip(.38 + .22 * np.sin(np.arctan2(yy - y, xx - x) * 2 + 1), 0, 1) * (np.abs((xx - x) * .7 + (yy - y) * .7) > 1.6)
    img, al = pon(img, al, np.dstack([c, c, c]), suave(r - 7))
for _ in range(16):
    x, y = rng.uniform(X0 + 8, X1 - 8), rng.choice([rng.uniform(Y0 + 6, Y0 + 30), rng.uniform(Y1 - 34, Y1 - 6)])
    t = rng.normal(0, .5)
    l = rng.uniform(4, 26)
    ov = np.zeros((H, W), np.uint8)
    cv2.line(ov, (int(x), int(y)), (int(x + l * np.cos(t)), int(y + l * np.sin(t))), 255, 1, cv2.LINE_AA)
    img = img * (1 + (ov[:, :, None] / 255.0) * rng.choice([-.16, .12]))

out = np.dstack([np.clip(img, 0, 1), np.clip(al, 0, 1)])
cv2.imwrite(os.path.join(AQUI, "src/vc_plata.png"), (out * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
print("vidrio", [[GX0, GY0], [GX1, GY0], [GX1, GY1], [GX0, GY1]], "de", W, "x", H)
v = out[:, :, :3] * out[:, :, 3:] + (1 - out[:, :, 3:]) * np.float32([.16, .10, .08])
cv2.imwrite("/tmp/x4_camara.jpg", (v * 255).astype(np.uint8))
