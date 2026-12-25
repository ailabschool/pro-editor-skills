"""Prueba completa: corta el render a la mitad, lo reanuda, une y lee el número de cada cuadro del MP4. Luego traza, empaca y desempaca.
Termina en «Todo listo».   python3 prueba.py [carpeta_de_salida]"""
import os, subprocess, sys, tempfile, cv2
A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A+'/ejemplo'); from cuenta import Cuenta, lee
D = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else tempfile.mkdtemp(); os.makedirs(D, exist_ok=True); V = A+'/ejemplo/cuenta.py'; T = ['--trabajo', D+'/tramos', '--n', '2', '--sale', D+'/cuenta.mp4']; mal = []
def corre(*c): r = subprocess.run([sys.executable, *c], capture_output=True, text=True, cwd=D); print(r.stdout.strip() or r.stderr.strip()[-400:]); return r.returncode
if corre(A+'/granja.py', V, '--revisa'): mal.append('--revisa')
if corre(A+'/granja.py', V, *T, '--nuevo', '--seg', '1.2') not in (0, 3): mal.append('primera tanda')
n = len([x for x in os.listdir(D+'/tramos') if x.endswith('.mp4')])
if corre(A+'/granja.py', V, *T): mal.append('reanudar y unir')
c = cv2.VideoCapture(D+'/cuenta.mp4'); L = []
while True:
    ok, f = c.read()
    if not ok: break
    L.append(lee(f))
print(f'la primera tanda dejó {n} tramos; el MP4 tiene {len(L)} cuadros, en orden: {"sí" if L == list(range(Cuenta.total)) else "NO"}')
if L != list(range(Cuenta.total)): mal.append('faltan, sobran o están movidos cuadros')
corre(A+'/mapa.py', D+'/tramos', D+'/mapa.jpg')
if corre(A+'/traza.py', V, '--raiz', A, '--cada', '60', '--sale', D+'/cuenta.traza.json'): mal.append('traza')
if corre(A+'/empaca.py', D+'/cuenta.traza.json', '--raiz', A, '--sale', D+'/envio', '--todo') or corre(A+'/empaca.py', '--abre', D+'/envio', '--raiz', D+'/copia') or not os.path.exists(D+'/copia/ejemplo/cuenta.py'): mal.append('empacar')
print('FALLA: '+'; '.join(mal) if mal else 'Todo listo'); sys.exit(bool(mal))
