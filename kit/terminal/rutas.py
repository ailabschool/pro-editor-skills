"""Rutas de las escenas de terminal. PROPIOS = carpeta de trabajo (caché de escenas, planos propios, bibliotecas en C); por defecto, la carpeta donde corres."""
import os, glob, shutil, subprocess
AQUI = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.dirname(AQUI)
ROOT = os.path.abspath(os.environ.get("PROPIOS") or os.path.join(os.getcwd(), ".cache", "terminal"))
for d in ("mk", "cine"): os.makedirs(f"{ROOT}/{d}", exist_ok=True)
def fuente(n):
    """ruta de una fuente del kit, esté en la subcarpeta que esté"""
    f = sorted(glob.glob(f"{KIT}/fonts/**/{n}", recursive=True))
    if not f: raise SystemExit(f"falta la fuente {n} en kit/fonts: copia la carpeta kit completa")
    return f[0]
def lib(n):
    """biblioteca en C compilada para ESTA máquina: c/<n>.c → $PROPIOS/cine/c/<n>.so. Se compila sola la primera vez y cuando cambia el código"""
    c = f"{AQUI}/c/{n}.c"; so = f"{ROOT}/cine/c/{n}.so"
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(c):
        cc = shutil.which("gcc") or shutil.which("cc") or shutil.which("clang")
        if not cc: raise SystemExit("Falta un compilador de C para " + c + "  (apt install gcc · xcode-select --install)")
        os.makedirs(os.path.dirname(so), exist_ok=True); t = f"{so}.{os.getpid()}"; r = subprocess.run([cc, "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", "-o", t, c, "-lm"], capture_output=True, text=True)
        if r.returncode: raise SystemExit(f"No compiló {c}:\n{r.stderr[-800:]}")
        os.replace(t, so)
    return so
