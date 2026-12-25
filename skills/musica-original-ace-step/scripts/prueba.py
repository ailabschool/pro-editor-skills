"""Comprueba las medidas sin modelos ni descargas: fabrica una pista con la caída en un segundo conocido, la encuentra y la pone en otra
palabra. Revisa también el pedido de ejemplo. Termina en «Todo listo».   python3 prueba.py [carpeta_de_salida]"""
import os, subprocess, sys, tempfile, numpy as np
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A)
from medidas import mejor_caida, mide
D = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(); os.makedirs(D, exist_ok=True); SR = 44100; BPM, C = 100., 9.6; n = int(28*SR); t = np.arange(n)/SR; r = np.random.default_rng(1); x = .05*(np.sin(2*np.pi*196*t)+np.sin(2*np.pi*233*t)); x[int((C-.4)*SR):int(C*SR)] *= .02; b = 60/BPM
def pon(s, v): i = int(s*SR); x[i:i+len(v)] += v[:max(0, n-i)]
u = np.arange(int(.35*SR))/SR; bombo = np.sin(2*np.pi*(48*u+4*(1-np.exp(-u*30))))*np.exp(-u*9)*.8; caja = r.normal(0, 1, len(u))*np.exp(-u*22)*.35; plato = r.normal(0, 1, int(.05*SR))*np.exp(-np.arange(int(.05*SR))/SR*90)*.15
for k in range(int((27-C)/b)): pon(C+k*b, (bombo, caja)[k % 2]); pon(C+k*b, plato); pon(C+(k+.5)*b, plato)
p = f'{D}/prueba.wav'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', p], input=(x/np.abs(x).max()*.8).astype(np.float32).tobytes(), check=True)
M = mide(p); c = mejor_caida(M); q = f'{D}/cama.wav'; s = subprocess.run([sys.executable, A+'/caida.py', p, q, '--palabra', '3.5', '--dur', '15'], capture_output=True, text=True); c2 = mejor_caida(mide(q)) if s.returncode == 0 else -1; o = subprocess.run([sys.executable, A+'/cola.py', A+'/ejemplo', D, '--revisa'], capture_output=True, text=True)
print(f'tempo {M["bpm"]:.1f} (real {BPM:.0f}) · caída {c:.2f} s (real {C}) · en la cama {c2:.2f} s (pedida 3.50)'); mal = [m for ok, m in ((abs(M['bpm']-BPM) < 2, 'tempo'), (abs(c-C) < .04, 'caída'), (abs(c2-3.5) < .04, 'cama: '+s.stderr[-200:]), (o.returncode == 0, 'pedido de ejemplo: '+o.stdout)) if not ok]; print('FALLA: '+'; '.join(mal) if mal else 'Todo listo'); sys.exit(bool(mal))
