"""piezas.py : enseña por separado cada pieza de las skills que traen varias (transiciones, textos, gráficos, portadas…).
    python3 kit/piezas.py --render [skill …]   # dibuja y corta: docs/galeria/piezas/<skill>/<id>.webp y docs/videos/piezas-<skill>.mp4
    python3 kit/piezas.py --revisa             # falla si a una pieza le falta su imagen
La lista está en docs/piezas.json. Cada pieza dice de qué EDL sale ("edl" sin _169/_916.json) y qué plano o tramo de planos ("plano"; "plano_v" si en el vertical es otro número).
Con "corte": true la muestra se centra en la entrada de ese plano ("antes" cuadros previos, "cuadros" en total). kit/catalogo.py las pone en el README.
Si la skill usa otro motor, el grupo lleva "video" (muestrario ya renderizado dentro de PIEZAS_TMP; "hoja" dice con qué se hizo) y cada pieza su "seg": [inicio, fin]. Sin "video_v" la skill es solo 9:16."""
import json, os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TMP = os.environ.get("PIEZAS_TMP", "/tmp/piezas")

def lista(): return json.load(open(f"{R}/docs/piezas.json", encoding="utf-8"))
def imagen(s, p): return f"docs/galeria/piezas/{s}/{p['id']}.webp"
def revisa(): return [f"falta la muestra de la pieza {g['skill']}/{p['id']}" for g in lista() for p in g["piezas"] if not os.path.exists(f"{R}/{imagen(g['skill'], p)}")]

def tramo(E, p, v=False):
    d = [s["dur"] for s in E["shots"]]; q = p.get("plano_v", p["plano"]) if v else p["plano"]; a, b = q if isinstance(q, list) else (q, q); i, f = sum(d[:a]), sum(d[:b + 1])
    if p.get("corte"): i = max(0, i - p.get("antes", 12)); f = min(sum(d), i + p.get("cuadros", 36))
    return i, f

def cuadros(edl, suf):
    """Video chico del EDL completo; se dibuja una sola vez por EDL."""
    import cv2
    j = f"{R}/{edl}_{suf}.json"; o = f"{TMP}/{edl.replace('/', '_')}_{suf}.mp4"; os.makedirs(TMP, exist_ok=True)
    if not os.path.exists(o):
        subprocess.run([sys.executable, f"{R}/kit/proedit.py", j, o + ".t.mp4", "--escala", "0.45", "--crf", "10"], check=True, stdout=subprocess.DEVNULL); os.rename(o + ".t.mp4", o)
    c = cv2.VideoCapture(o); L = []
    while True:
        ok, x = c.read()
        if not ok: return json.load(open(j, encoding="utf-8")), L
        L.append(x)

def leidos(ruta):
    import cv2
    c = cv2.VideoCapture(f"{TMP}/{ruta}"); L = []; fps = c.get(5)
    while True:
        ok, x = c.read()
        if not ok: return fps, L
        h, w = x.shape[:2]; k = 504 / h; L.append(cv2.resize(x, (int(w * k), 504), interpolation=cv2.INTER_AREA) if k < 1 else x)

def main(cuales):
    import cv2, numpy as np; from PIL import Image, ImageDraw, ImageFont
    F = lambda z: ImageFont.truetype(f"{R}/kit/fonts/Montserrat-Bold.ttf" if os.path.exists(f"{R}/kit/fonts/Montserrat-Bold.ttf") else f"{R}/kit/fonts/Inter-var.ttf", z)
    for g in lista():
        s = g["skill"]
        if cuales and s not in cuales: continue
        os.makedirs(f"{R}/docs/galeria/piezas/{s}", exist_ok=True); v = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1280x720", "-r", "24", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "25", "-pix_fmt", "yuv420p", "-movflags", "+faststart", f"{R}/docs/videos/piezas-{s}.mp4"], stdin=subprocess.PIPE)
        uso = None; solo_v = "video" in g and "video_v" not in g   # muestrarios que salen de otro motor: el video se hace aparte (ver "hoja") y aquí solo se corta por segundos ("seg")
        if "video" in g: fps, H = leidos(g["video"]); V = leidos(g["video_v"])[1] if "video_v" in g else H
        for n, p in enumerate(g["piezas"]):
            if "seg" in p: a, b = (int(q * fps) for q in p["seg"]); c, d = a, b
            elif uso != p["edl"]: uso = p["edl"]; EH, H = cuadros(uso, "169"); EV, V = cuadros(uso, "916")
            if "seg" not in p: fps = EH["fps"]; (a, b), (c, d) = tramo(EH, p), tramo(EV, p, True)
            T = min((b - a) / fps, 6.0)
            def toma(t, W, X, x, y, w, h, lienzo):
                q = W[min(X[0] + int(t * fps), X[1] - 1, len(W) - 1)]; lienzo[y:y + h, x:x + w] = cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA)[:, :, ::-1]
            im = []; k = min(max(int(T * 12), 14), 42); paso = T / k
            for i in range(k):
                if solo_v: z = np.zeros((480, 270, 3), np.uint8); toma(i * paso, H, (a, b), 0, 0, 270, 480, z); im.append(Image.fromarray(z)); continue
                z = np.full((216, 480, 3), (13, 17, 23), np.uint8); toma(i * paso, H, (a, b), 6, 9, 352, 198, z); toma(i * paso, V, (c, d), 364, 9, 111, 198, z); im.append(Image.fromarray(z))
            im[0].save(f"{R}/{imagen(s, p)}", save_all=True, append_images=im[1:], duration=int(paso * 1000), loop=0, quality=52, method=4)
            pie = Image.new("RGB", (1280, 720), (13, 17, 23)); D = ImageDraw.Draw(pie); D.text((32, 618), f"{n + 1}. {p['nombre']}", font=F(34), fill=(245, 243, 238)); D.text((32, 664), p["hace"], font=F(22), fill=(160, 160, 166)); pie = np.array(pie)
            for rep in range(2 if T < 2.2 else 1):
                for i in range(int(T * 24)):
                    z = pie.copy()
                    if solo_v: toma(i / 24, H, (a, b), 498, 60, 284, 504, z); v.stdin.write(z.tobytes()); continue
                    toma(i / 24, H, (a, b), 32, 60, 896, 504, z); toma(i / 24, V, (c, d), 960, 60, 284, 504, z); v.stdin.write(z.tobytes())
        v.stdin.close(); v.wait(); print(s, len(g["piezas"]), "piezas", flush=True)

if __name__ == "__main__":
    if "--render" in sys.argv: main([x for x in sys.argv[1:] if not x.startswith("-")])
    M = revisa(); print("\n".join(M) or f"Todas las piezas tienen su muestra: {sum(len(g['piezas']) for g in lista())}."); sys.exit(bool(M))
