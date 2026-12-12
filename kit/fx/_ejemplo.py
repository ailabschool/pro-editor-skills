"""Plantilla de plugin (los archivos que empiezan con _ no se cargan).
Copia a kit/fx/<grupo>.py. PE es el módulo proedit (helpers)."""
import numpy as np, cv2
PE = globals().get("PE")   # lo inyecta el cargador; NO pongas PE = None (lo pisarías)
# Trampa: en el plano de una escena NO uses las claves "hold" ni "step" para tus parámetros (antes congelaban el contador).

def mi_escena(R, s, i, k):
    """Escena generada completa. s = dict del plano, i = cuadro local, k = índice de plano."""
    f = np.zeros((R.H, R.W, 3), np.uint8)
    return f

def mi_grafico(frame, g, lf, W, H, seed, R):
    pass

SHOTS = {"mi_escena": mi_escena}
GFX = {"mi_grafico": mi_grafico}
TRANS = {}
POST = {}
