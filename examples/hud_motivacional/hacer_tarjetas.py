"""hacer_tarjetas.py: saca de los clips ya bajados las 14 fotos fijas (4:5) que vuelan en el túnel. Lo llama kit/material.py."""
import cv2, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
# clip, segundo, centro x del recorte
F = [("p_venda", .2, .5), ("p_venda", 1.1, .55), ("p_guante", .5, .45), ("p_guante", 1.2, .6), ("p_herida", 1.0, .55), ("p_golpe1", .5, .5), ("p_golpe3", 1.2, .5),
     ("p_golpe4", 1.0, .55), ("p_reja", .5, .6), ("p_calienta", .6, .5), ("p_calienta", 1.6, .55), ("p_perfil", .4, .6), ("p_perfil", 2.6, .45), ("p_puno", 1.0, .5)]
for n, (c, t, x) in enumerate(F, 1):
    v = cv2.VideoCapture(f"src/{c}.mp4"); v.set(cv2.CAP_PROP_POS_FRAMES, int(t * 24)); f = v.read()[1]
    h, w = f.shape[:2]; cw = int(h * .78); x0 = max(0, min(w - cw, int(x * w - cw / 2)))
    f = cv2.convertScaleAbs(f[:, x0:x0 + cw], alpha=1.25, beta=4)
    cv2.imwrite(f"src/t_{n:02d}.jpg", cv2.resize(f, (500, 641), interpolation=cv2.INTER_AREA), [1, 88])
