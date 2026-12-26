"""html2png.py entrada.html salida.png ancho alto [escala] · dibuja una página con Chrome sin ventana (fondo transparente). Sirve para papeles, formularios y fichas con tipografía fina.
En el HTML, carga la letra así:  @font-face{font-family:Montserrat;font-weight:600;src:url(file:///RUTA/scripts/fonts/Montserrat-SemiBold.ttf)}"""
import shutil, subprocess, sys, os
def html2png(html, png, w, h, esc=2):
    r = subprocess.run([next((c for c in ('google-chrome', 'chromium', 'chromium-browser', 'chrome', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome') if shutil.which(c)), 'google-chrome'), '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--default-background-color=00000000', f'--force-device-scale-factor={esc}',
                        f'--window-size={w},{h}', f'--screenshot={os.path.abspath(png)}', 'file://'+os.path.abspath(html)], capture_output=True, text=True, timeout=120)
    assert os.path.exists(png), r.stderr[-800:]
if __name__ == '__main__': html2png(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]) if len(sys.argv) > 5 else 2)
