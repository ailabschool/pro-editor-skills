"""Comprueba la skill sin voz de nadie: fabrica por fórmula un «ei-ai-ai» repetido, lo detecta, lo arregla y revisa que un sonido
posterior siga en el mismo milisegundo. Termina en «Todo listo».   python3 prueba.py [carpeta_de_salida]"""
import os, subprocess, sys, tempfile, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arregla as A, formantes as F
SR = 24000; D = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(); os.makedirs(D, exist_ok=True)
P = [(.30, 450, 2050), (.42, 330, 2200), (.52, 760, 1450), (.62, 330, 2200), (.72, 760, 1450), (.84, 330, 2200), (.92, 330, 2200)]      # segundo, F1, F2: e i a i a i
n = int(1.8*SR); t = np.arange(n)/SR; f1, f2 = [np.interp(t, [p[0] for p in P], [p[k] for p in P]) for k in (1, 2)]; f0 = 130-4*t; fase = 2*np.pi*np.cumsum(f0)/SR; x = np.zeros(n)
for h in range(1, 34):
    f = h*f0; g = sum(a/(1+((f-c)/b)**2) for c, b, a in ((f1, 70, 1.), (f2, 95, .55), (2900, 150, .22), (3900, 200, .10)))+.004; x += g*np.sin(h*fase)
x *= np.clip((t-.28)/.03, 0, 1)*np.clip((.94-t)/.04, 0, 1); x += np.sin(2*np.pi*1000*t)*np.exp(-((t-1.5)/.01)**2)*2; x = (x/np.abs(x).max()*.8)[:, None]      # y una marca en 1.500 s
a, b = f'{D}/repetida.wav', f'{D}/arreglada.wav'; A.escribe(x, SR, a); y = A.arregla(x, SR, [dict(n='ei-ai-ai', p1=.62, p2=.84, ini=.29, fin=.95, f=1.08, hueco=1.1)]); A.escribe(y, SR, b)
v0, v1 = [len(F.valles(F.carga(p, .30, d))) for p, d in ((a, .62), (b, .55))]; pico = [float(np.abs(z[int(1.3*SR):, 0]).argmax()/SR+1.3) for z in (x, y)]
F.dibuja(f'{D}/antes_y_despues.png', [(a, .2, .9, f'Antes: {v0} «a»'), (b, .2, .9, f'Después: {v1} «a»')]); print(f'«a» antes {v0}, después {v1} · marca en {pico[0]:.4f} → {pico[1]:.4f} s')
mal = [m for ok, m in ((v0 == 2, 'no detectó la repetición'), (v1 == 1, 'no quedó una sola «a»'), (len(x) == len(y), 'cambió la duración'), (abs(pico[0]-pico[1]) < .001, 'se movió lo que sigue')) if not ok]; print('FALLA: '+'; '.join(mal) if mal else 'Todo listo'); sys.exit(bool(mal))
