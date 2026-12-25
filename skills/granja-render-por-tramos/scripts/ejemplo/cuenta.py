"""Video de prueba, 100 % por código (300 cuadros, 540×960): cada cuadro lleva su número escrito y en un código de barras, para que
prueba.py compruebe que en el MP4 final están todos, una sola vez y en orden."""
import math, cv2, numpy as np
W, H, BITS = 540, 960, 10
class Cuenta:
    total, fps = 300, 24
    def cuadro(s, g):
        f = np.zeros((H, W, 3), np.uint8); f[:] = (12, 10, 11); q = g/(s.total-1)
        for k in range(10): a = k*math.pi/5+q*9; r = 90+70*math.sin(q*6+k); cv2.circle(f, (int(W/2+math.cos(a)*(r+90)), int(430+math.sin(a)*(r+90))), 14, (0, 122, 255) if k % 5 == 0 else (190, 186, 188), -1, cv2.LINE_AA)
        t = f'{g:03d}'; (w, h), _ = cv2.getTextSize(t, cv2.FONT_HERSHEY_DUPLEX, 3, 5); cv2.putText(f, t, ((W-w)//2, 430+h//2), cv2.FONT_HERSHEY_DUPLEX, 3, (245, 242, 244), 5, cv2.LINE_AA)
        for b in range(BITS): cv2.rectangle(f, (20+b*50, 860), (64+b*50, 920), (255,)*3 if g >> b & 1 else (60,)*3, -1)
        return f
def lee(f): return sum((f[880:900, 32+b*50:52+b*50].mean() > 150) << b for b in range(BITS))
def arma(): return Cuenta()
