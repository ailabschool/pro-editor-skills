"""Arma src/set_tele.png: el set del video con su tele de consola completa y sin nadie delante.

En la toma, el brazo de quien habla tapa la mitad izquierda de la tele. Una consola es simétrica: se toma la mitad visible, se
refleja, y lo que quedaba de la persona arriba del mueble se tapa con cortina de la misma toma. Lo corre `kit/material.py`
después de bajar el clip. Con tu propio set no hace falta: graba la tele sola 3 segundos y usa ese cuadro."""
import os, cv2, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
v = cv2.VideoCapture(os.path.join(AQUI, "src", "estudio_tele.mp4")); ok, f = v.read()
assert ok, "falta src/estudio_tele.mp4: corre antes kit/material.py"
H, W = f.shape[:2]                                          # 2880×1620
EJE, HOMBRO, TAPA = 1340, 1404, 1004                        # centro de la tele, hasta dónde llega el brazo, orilla de arriba del mueble
# 1) lo que tapa el brazo a la derecha del eje: reflejo corto de la tele misma (la pantalla se reemplaza después)
f[TAPA:1270, EJE:HOMBRO] = f[TAPA:1270, HOMBRO:2 * HOMBRO - EJE][:, ::-1]
f[1270:, EJE:EJE + 12] = f[1270:, EJE + 12:EJE + 13]
# 2) arriba del mueble: cortina limpia de la derecha, repetida en espejo, en lugar de hombro, planta y botella
c = f[:TAPA, 1725:2050]; ida = np.concatenate([c, c[:, ::-1]], 1)
rep = np.concatenate([ida] * 6, 1); n = 1725
par = rep[:, rep.shape[1] - n:] if (rep.shape[1] // c.shape[1]) % 2 == 0 else rep[:, :n]
cort = f.copy(); cort[:TAPA, :n] = par
m = np.zeros((H, W), np.float32); m[:TAPA - 4, :n] = 1
m = cv2.GaussianBlur(m, (0, 0), 2.5)[..., None]
f = (cort * m + f * (1 - m)).astype(np.uint8)
# 3) mitad izquierda del mueble = espejo de la derecha
g = f.copy(); g[TAPA - 6:, :EJE] = f[TAPA - 6:, EJE:2 * EJE][:, ::-1]
cv2.imwrite(os.path.join(AQUI, "src", "set_tele.png"), g)
print("src/set_tele.png", g.shape)
