#!/usr/bin/env python3
"""Música y efectos reales para un video mudo, con los golpes sobre los cortes. Todo lo dice un `sonido.json`.

  python3 kit/sonoriza.py examples/demo-hipercorte --video mudo.mp4 -o final.mp4     # baja, mezcla y pega el audio
  python3 kit/sonoriza.py examples/demo-hipercorte --formato 9:16                    # sin --video: antes renderiza el EDL de ese formato
  python3 kit/sonoriza.py examples/demo-hipercorte --lista                           # qué suena y cuándo (sin red, sin escribir nada)
  python3 kit/sonoriza.py examples/demo-hipercorte --revisa                          # mide la mezcla contra los cortes y dibuja la hoja
  python3 kit/sonoriza.py --casa musica.mp3 --edl edl.json                           # ¿qué tramo de MI pista cae en mis cortes?

La música y los efectos son grabaciones reales de Mixkit. No vienen en el repo (su licencia no deja repartir el archivo suelto):
se bajan a `.cache/sonido/`, que git ignora, y solo la primera vez. Sale a −14 LUFS con pico real de −1.5 dB o menos.
Necesita Python con NumPy, ffmpeg e internet la primera vez. Formato del archivo y reglas de oficio:
skills/diseno-sonoro-por-cortes/SKILL.md; medidas de los reels: references/generales/sonido.md.
"""
import os, sys, json, argparse, subprocess, shutil, tempfile, time, re, urllib.request, urllib.error
import numpy as np

KIT = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(KIT)
CACHE = os.environ.get("PE_SONIDO") or os.path.join(RAIZ, ".cache", "sonido")
SR = 48000
LUFS, TECHO = -14.0, -1.5          # meta de volumen y techo de pico real (dB)
NIVEL_MUSICA = -18.0               # LUFS al que se lleva cada pista antes de su `vol`
NIVEL_EFECTO = -14.0               # dB del instante más fuerte (50 ms) de cada efecto antes de su `vol`…
PICO_EFECTO = -4.0                 # …sin que su pico pase de aquí: un clic seco mide poco en promedio y se dispararía
CAMPOS_FX = {"s", "url", "vol", "pan", "pico", "antes", "cola", "sale", "vel", "baja", "que", "graves", "agudos"}
CAMPOS_TR = {"de", "a", "ini", "vel", "vol", "entra", "sale", "graves", "agudos", "url", "que"}


def fin(t):
    print("\n" + t, file=sys.stderr)
    sys.exit(2)


# ───────────────────────── archivos ─────────────────────────
def ruta_local(url, base):
    """Un archivo tuyo (ruta) se usa tal cual; una URL se guarda en la caché con un nombre legible."""
    if not re.match(r"https?://", url):
        p = url if os.path.isabs(url) else os.path.join(base, url)
        if not os.path.exists(p):
            fin(f"No encuentro {url} (lo busqué en {base}).")
        return p
    m = re.search(r"assets\.mixkit\.co/(music|active_storage/sfx)/(\d+)/", url)
    n = f"{'musica' if m.group(1) == 'music' else 'efecto'}-{m.group(2)}" if m else re.sub(r"\W+", "-", url.split("://", 1)[1])[-80:]
    return os.path.join(CACHE, n + os.path.splitext(url.split("?")[0])[1].lower())


def baja(url, base):
    p = ruta_local(url, base)
    if os.path.exists(p) and os.path.getsize(p) > 1000:
        return p
    os.makedirs(CACHE, exist_ok=True)
    print("  bajando", url, flush=True)
    err = None
    for intento in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "pro-editor-skills"}), timeout=60) as r:
                tipo, dat = r.headers.get("Content-Type", ""), r.read()
            if len(dat) < 1000 or "html" in tipo:
                raise OSError(f"contestó {tipo or 'algo que no es audio'} ({len(dat)} bytes)")
            with open(p + ".tmp", "wb") as f:
                f.write(dat)
            os.replace(p + ".tmp", p)
            return p
        except urllib.error.HTTPError as x:
            err = f"el servidor contestó {x.code}"
            if x.code in (403, 404, 410):
                break
        except (OSError, urllib.error.URLError) as x:
            err = str(getattr(x, "reason", x))
        time.sleep(2 * (intento + 1))
    fin(f"No pude bajar {url}\n  motivo: {err}\n"
        "  Sin ese archivo no hay mezcla, así que no escribí nada. Revisa tu conexión a internet y vuelve a correrlo (lo ya bajado se conserva).\n"
        f"  Si tu red bloquea ese sitio, baja el archivo en otra máquina y ponlo como:\n    {p}")


def lee(p, vel=1.0):
    """Audio completo a 48 kHz estéreo. `vel` cambia la velocidad como un tornamesa (tiempo y tono): no mancha los golpes."""
    af = ["-af", f"aresample={SR},asetrate={int(round(SR * vel))},aresample={SR}"] if abs(vel - 1) > 1e-6 else []
    q = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip(); espera = float(q) / vel if re.match(r"^[\d.]+$", q) else 0
    for _ in range(4):                                                         # si a la máquina le falta memoria, ffmpeg puede entregar la pista a medias
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vn"] + af + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True)
        if r.returncode == 0 and len(r.stdout) / 8 / SR > espera - .5: break
        time.sleep(3)
    x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2)
    if len(x) < 100 or r.returncode:
        fin(f"ffmpeg no pudo leer {p}: {r.stderr.decode(errors='ignore')[-300:]}\n  Si quedó a medias, bórralo y vuelve a correr esto.")
    return x.copy()


# ───────────────────────── medidas ─────────────────────────
def db(x):
    return 10.0 ** (np.asarray(x, dtype=np.float64) / 20)

def adb(x):
    return 20 * np.log10(np.maximum(x, 1e-9))

def rms(x, ms=50, paso=10):
    """Nivel (lineal) en ventanas de `ms`, una cada `paso` milisegundos."""
    e = (x.astype(np.float64) ** 2).mean(1) if x.ndim > 1 else x.astype(np.float64) ** 2
    n, h = max(1, int(SR * ms / 1000)), int(SR * paso / 1000)
    c = np.cumsum(np.r_[0, e]); i = np.arange(0, max(1, len(e) - n + 1), h)
    return np.sqrt((c[np.minimum(i + n, len(e))] - c[i]) / n)

def ponderado(x):
    """Filtro K de BS.1770 (el oído de los medidores de volumen), por FFT."""
    n = len(x); f = np.fft.rfftfreq(n, 1 / SR); z = np.exp(-2j * np.pi * f / SR)
    H = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z ** 2) / (1 - 1.69065929318241 * z + 0.73248077421585 * z ** 2)
    H = H * (1 - 2 * z + z ** 2) / (1 - 1.99004745483398 * z + 0.99007225036621 * z ** 2)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * np.abs(H)[:, None], n, axis=0)

def volumen(x):
    """LUFS integrados (BS.1770-4: bloques de 400 ms, compuertas de −70 y −10 dB)."""
    if len(x) < SR * .4:
        x = np.pad(x, ((0, int(SR * .4) - len(x) + 1), (0, 0)))
    p = 2 * rms(ponderado(x), 400, 100) ** 2          # suma de canales = 2 × media
    l = -0.691 + 10 * np.log10(p + 1e-12); a = p[l > -70]
    if not len(a):
        return -70.0
    a = p[l > max(-70.0, -0.691 + 10 * np.log10(a.mean()) - 10)]
    return float(-0.691 + 10 * np.log10(a.mean() + 1e-12))

def cuatro(x):
    """Pico real: máximo por muestra de la señal ×4 (así se mide lo que oirá el convertidor)."""
    n = len(x); m = 1 << int(np.ceil(np.log2(n + 512))); X = np.fft.rfft(x, m, axis=0); Y = np.zeros((2 * m + 1, x.shape[1]), complex); Y[:len(X)] = X
    y = np.abs(np.fft.irfft(Y, 4 * m, axis=0)[:4 * n] * 4).max(1)
    return y.reshape(-1, 4).max(1)

def limita(x, techo, pico=None):
    """Limitador con anticipo de 3 ms y suelta de 90 ms: nada pasa del techo y los golpes no se rompen."""
    g = np.minimum(1.0, techo / np.maximum(cuatro(x) if pico is None else pico, 1e-9)); h = 48; k = int(np.ceil(len(g) / h))
    b = np.pad(g, (0, k * h - len(g)), constant_values=1.0).reshape(-1, h).min(1)
    b = np.minimum.reduce([np.roll(np.pad(b, 4, constant_values=1.0), d)[4:-4] for d in range(-3, 4)])
    s = np.exp(-1 / 90.0); v = 1.0; o = np.empty(k)
    for i, q in enumerate(b):
        v = q if q < v else q + (v - q) * s
        o[i] = v
    o = np.minimum(o, np.convolve(np.pad(o, 2, mode="edge"), np.ones(5) / 5, "valid"))
    return x * np.interp(np.arange(len(x)), np.arange(k) * h + h / 2, o)[:, None]

def filtra(x, desde=None, hasta=None):
    n = len(x); f = np.fft.rfftfreq(n, 1 / SR); G = np.ones(len(f))
    if desde: G = G * (f / desde) ** 2 / np.sqrt(1 + (f / desde) ** 4)
    if hasta: G = G / np.sqrt(1 + (f / hasta) ** 4)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * G[:, None], n, axis=0)

def ataques(x):
    """Qué tan fuerte «pega» el sonido cada 10 ms (0–1): cambio de energía en 40 bandas."""
    m = x.mean(1) if x.ndim > 1 else x; N, H = 2048, 480; m = np.pad(m, (N // 2, N)); k = (len(m) - N) // H; w = np.hanning(N).astype(np.float32)
    f = np.fft.rfftfreq(N, 1 / SR); e = np.geomspace(30, 14000, 41); B = np.empty((40, k), np.float32)
    ix = [np.nonzero((f >= a) & (f < max(b, a + 24)))[0] for a, b in zip(e[:-1], e[1:])]
    for a in range(0, k, 512):
        j = np.arange(a, min(k, a + 512)); P = np.abs(np.fft.rfft(m[(j[:, None] * H) + np.arange(N)[None]] * w, axis=1))
        for q, i in enumerate(ix): B[q, j] = P[:, i].sum(1)
    L = np.log10(1 + 200 * B / (np.percentile(B, 99.5) + 1e-9)); d = np.zeros(k); d[2:] = np.maximum(0, L[:, 2:] - L[:, :-2]).mean(0)
    d = np.r_[d[1:], 0]
    return np.clip(d / (np.percentile(d, 99) + 1e-9), 0, 1.5)


# ───────────────────────── EDL y sonido.json ─────────────────────────
def cortes(E):
    """[(segundo, peso)] de cada corte del EDL. Pesa más el que abre un plano largo, trae destello o transición."""
    fps = float(E.get("fps", 24)); t = 0; o = []; S = E["shots"]
    for i, s in enumerate(S):
        if i:
            p = 1.0 + min(1.0, s["dur"] / fps / 2)
            p += .8 * bool(s.get("tin") or S[i - 1].get("tout")) + .8 * any(s.get("accent") or [])
            p *= .45 if min(s["dur"], S[i - 1]["dur"]) / fps < .2 else 1
            o.append((t / fps, p))
        t += s["dur"]
    return o, t / fps

def lee_edl(p):
    """EDL con su tamaño, aunque solo diga "formato": "16:9"."""
    E = json.load(open(p, encoding="utf-8")); F = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350), "4:3": (1440, 1080)}
    if not ("w" in E and "h" in E): E["w"], E["h"] = F[E.get("formato", "16:9")]
    return E

def edl_de(base, formato):
    """El EDL del formato pedido, por su tamaño y no por su nombre."""
    q = {"16:9": 16 / 9, "9:16": 9 / 16}[formato]; c = []
    for n in ("edl.json", "edl_169.json", "edl_916.json"):
        p = os.path.join(base, n)
        if os.path.exists(p):
            E = lee_edl(p)
            if abs(E["w"] / E["h"] - q) < .02: c.append((n == "edl.json", p, E))
    if not c:
        fin(f"{base} no tiene un EDL de {formato}. Córrelo con build_edl.py --formato {formato} o pasa --edl.")
    return sorted(c, key=lambda v: v[0])[0][1:]

def valida(J, dur, p):
    """Errores que se oyen: se avisan antes de bajar nada."""
    mal = []
    if J.get("dur") and abs(J["dur"] - dur) > .06:
        mal.append(f"el sonido.json se hizo para {J['dur']} s y este EDL dura {dur:.2f} s: es de otra versión, los golpes caerían fuera")
    for i, t in enumerate(J.get("musica", {}).get("tramos", [])):
        x = set(t) - CAMPOS_TR
        if x: mal.append(f"tramo {i + 1}: no conozco {sorted(x)}; vale {sorted(CAMPOS_TR)}")
        if not .96 <= t.get("vel", 1) <= 1.04: mal.append(f"tramo {i + 1}: vel {t['vel']} se pasa del 4 %: se nota; mejor busca otro tramo")
        if t.get("a", dur) <= t.get("de", 0): mal.append(f"tramo {i + 1}: «a» va después de «de»")
    for e in J.get("efectos", []):
        x = set(e) - CAMPOS_FX
        if x: mal.append(f"efecto en {e.get('s')}: no conozco {sorted(x)}; vale {sorted(CAMPOS_FX)}")
        if "s" not in e or "url" not in e: mal.append(f"a un efecto le falta «s» o «url»: {e}")
        elif not 0 <= e["s"] <= dur: mal.append(f"efecto en {e['s']} s: el video dura {dur:.2f} s")
    if mal:
        fin(f"{os.path.relpath(p)} tiene errores:\n  - " + "\n  - ".join(mal))


# ───────────────────────── mezcla ─────────────────────────
def rampa(n):
    return np.sin(np.linspace(0, np.pi / 2, max(1, n))) ** 2

def seguidos(M):
    """Los tramos completos: el que no dice `ini` continúa donde iba el anterior, a la misma velocidad."""
    o = []
    for t in M.get("tramos", []):
        p = o[-1] if o else {}; t = dict(t, url=t.get("url", M.get("url")))
        t["vel"] = t.get("vel", p.get("vel", 1.0) if "ini" not in t else 1.0)
        if "ini" not in t: t["ini"] = round(p.get("ini", 0) + (t.get("de", 0) - p.get("de", 0)) * t["vel"], 3)
        o.append(t)
    return o

def pista_musica(J, dur, base):
    """Une los tramos de música. Cada pista se lleva a un mismo volumen; `vol`, `graves` y `agudos` la acomodan tramo por tramo."""
    N = int(round(dur * SR)); o = np.zeros((N, 2)); M = J.get("musica") or {}; hechas = {}; por = {}
    for t in seguidos(M):
        u, v = t["url"], t["vel"]; a, z = t.get("de", 0.0), min(dur, t.get("a", dur))
        if (u, v) not in hechas: hechas[u, v] = lee(baja(u, base), v)
        x = hechas[u, v]; i = int(round(t["ini"] / v * SR)); n = int(round((z - a) * SR)); m = min(i, int(.15 * SR))
        if i + n > len(x):
            fin(f"El tramo que empieza en {t['ini']} s pide {n / SR:.1f} s de música y a la pista solo le quedan {max(0, len(x) - i) / SR:.1f} s.")
        por.setdefault(u, []).append(x[i:i + n]); y = x[i - m:i + n + int(.15 * SR)].astype(np.float64)
        if t.get("graves") or t.get("agudos"): y = filtra(y, t.get("graves"), t.get("agudos"))
        t = dict(t, _y=y[m:m + n], _a=int(round(a * SR)), _u=u); por.setdefault("", []).append(t)
    nivel = {u: NIVEL_MUSICA - volumen(np.concatenate(v)) for u, v in por.items() if u}
    for t in por.get("", []):
        y, a = t["_y"], t["_a"]; e = np.ones(len(y)); f = min(len(y), int(t.get("entra", .008) * SR)); s = min(len(y), int(t.get("sale", .012) * SR))
        e[:f] *= rampa(f); e[len(e) - s:] *= rampa(s)[::-1]
        y = (y * (e * db(nivel[t["_u"]] + t.get("vol", 0)))[:, None])[:N - a]; o[a:a + len(y)] += y
    return o

def efecto(e, x):
    """Recorta el efecto alrededor de su golpe y lo deja a su volumen. Devuelve (audio, muestras antes del golpe)."""
    if "pico" in e: k = int(e["pico"] / e.get("vel", 1) * SR)
    else: r = rms(x, 20, 5); k = int(int(r.argmax()) * .005 * SR + .01 * SR)
    a = min(k, int(e.get("antes", .25) * SR)); y = x[k - a:k + int(e.get("cola", 1.2) * SR)].astype(np.float64)
    if e.get("graves") or e.get("agudos"): y = filtra(y, e.get("graves"), e.get("agudos"))
    y *= db(min(NIVEL_EFECTO - adb(rms(y, 50, 5).max()), PICO_EFECTO - adb(np.abs(y).max())) + e.get("vol", 0))
    f = min(len(y) // 3, int(min(.06, max(.004, a / SR * .4)) * SR)) if k - a > 0 else 48; s = min(len(y) // 2, int(e.get("sale", max(.03, e.get("cola", 1.2) * .5)) * SR))
    y[:f] *= rampa(f)[:, None]; y[-s:] *= rampa(s)[::-1, None]
    t = (e.get("pan", 0) + 1) * np.pi / 4
    return y * np.array([np.cos(t), np.sin(t)]) * np.sqrt(2), a

def mezcla(J, dur, base, voz=None):
    """(mezcla sin masterizar, música, efectos)"""
    N = int(round(dur * SR)); mus = pista_musica(J, dur, base); fx = np.zeros((N, 2)); cede = np.zeros(N); arch = {}
    for e in J.get("efectos", []):
        c = (e["url"], e.get("vel", 1.0))
        if c not in arch: arch[c] = lee(baja(e["url"], base), c[1])
        y, a = efecto(e, arch[c]); i = int(round(e["s"] * SR)) - a; q = max(0, -i); i = max(0, i); y = y[q:q + N - i]; fx[i:i + len(y)] += y
        if e.get("baja"):                                                      # la música se agacha con el golpe y vuelve en medio segundo
            j = max(0, int((e["s"] - .012) * SR)); n = min(N - j, int(.55 * SR)); r = e["baja"] * np.minimum(1, np.arange(n) / (.012 * SR)) * np.exp(-np.arange(n) / (.17 * SR)); cede[j:j + n] = np.maximum(cede[j:j + n], r)
    if voz:
        v = lee(voz).astype(np.float64)[:N]; v = np.pad(v, ((0, N - len(v)), (0, 0))); v *= db(-16 - volumen(v)); r = rms(v, 60, 10); r = np.convolve(r, np.ones(25) / 25, "same")
        h = np.interp(np.arange(N), np.arange(len(r)) * SR / 100, np.clip(adb(r) + 40, 0, 12) / 12); cede = np.maximum(cede, h * (J.get("voz") or {}).get("cede", 5)); fx *= (1 - .3 * h)[:, None]
    mus = mus * db(-cede)[:, None]
    for a, z in J.get("calla", []):                                            # silencio total: el aire antes de la frase o del golpe
        w = np.interp(np.arange(N) / SR, [a - .025, a, z - .004, z], [1, 0, 0, 1]); mus *= w[:, None]; fx *= w[:, None]
    s = int(J.get("sale", .12) * SR); w = np.ones(N); w[-s:] = rampa(s)[::-1]; mus *= w[:, None]; fx *= w[:, None]
    m = mus + fx
    return filtra(m + v if voz else m, 24), mus, fx

def master(m, lufs=LUFS, techo=TECHO, pico=None):
    """Sube a −14 LUFS y limita; repite hasta que las dos cosas se cumplen a la vez."""
    pico = cuatro(m) if pico is None else pico; g = lufs - volumen(m); y = m
    for _ in range(6):
        k = float(db(g)); y = limita(m * k, float(db(techo)), pico * k); d = lufs - volumen(y); g += d
        if abs(d) < .08: break
    return y

def mide_archivo(p):
    for _ in range(3):                                                         # si a la máquina le falta memoria, ffmpeg puede morir a medias
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        q = {k: re.search(k + r":\s+(-?[\d.]+)", r[r.rfind("Summary:"):]) for k in ("I", "LRA", "Peak")}
        if "Summary:" in r and all(q.values()): return dict(I=float(q["I"].group(1)), LRA=float(q["LRA"].group(1)), pico=float(q["Peak"].group(1)))
    fin(f"No pude medir el volumen de {p}. Lo último que dijo ffmpeg:\n" + r[-400:])

def pega(m, video, sal, ligero=False, kbps=192):
    """Codifica y mide el archivo ya escrito: el AAC mueve los picos, así que se corrige hasta cumplir en el MP4."""
    techo = TECHO - .4; lufs = LUFS; v = ["-c:v", "copy"]; env = cuatro(m)
    if ligero:
        q = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split(",")
        br = int(min(3200, 6.3 * 8000 / (len(m) / SR) - kbps)); v = ["-vf", ("scale=-2:720" if int(q[0]) > int(q[1]) else "scale=720:-2") + ":flags=lanczos,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", f"{br}k", "-bufsize", f"{2 * br}k"]
    tmp = sal + ".tmp.mp4"; hecho = None
    for _ in range(8):
        a = master(m, lufs, techo, env)
        r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", hecho or video, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-map", "0:v:0", "-map", "1:a:0"] + (["-c:v", "copy"] if hecho else v)
                           + ["-c:a", "aac", "-b:a", f"{kbps}k", "-shortest", "-movflags", "+faststart", tmp], input=a.astype(np.float32).tobytes(), capture_output=True)
        if r.returncode: fin("ffmpeg no pudo unir el audio: " + r.stderr.decode(errors="ignore")[-400:])
        os.replace(tmp, sal); q = mide_archivo(sal)
        if q["pico"] <= TECHO and abs(q["I"] - LUFS) <= .3: break
        if hecho is None: hecho = sal + ".v.mp4"; subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", sal, "-map", "0:v:0", "-c", "copy", hecho], check=True)
        if q["pico"] > TECHO:              # el AAC sube algunos picos: se bajan solo ahí, sin aplastar el resto
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", sal, "-map", "0:a:0", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-"], capture_output=True).stdout
            y = np.zeros((len(m), 2), np.float32); w = np.frombuffer(r, np.float32).reshape(-1, 2)[:len(m)]; y[:len(w)] = w; h = 960
            c = cuatro(y); k = -(-len(c) // h); e = np.maximum(1.0, np.pad(c, (0, k * h - len(c))).reshape(-1, h).max(1) / db(TECHO - .25)); e = np.maximum.reduce([np.r_[e[1:], 1], e, np.r_[1, e[:-1]]]); env = env * np.repeat(e, h)[:len(env)]
        lufs += float(np.clip(LUFS - q["I"], -.6, .6))
    if hecho: os.remove(hecho)
    return a, q


# ───────────────────────── revisión y casado con los cortes ─────────────────────────
def cerca(t, L):
    return float(np.min(np.abs(np.asarray(L) - t))) if len(L) else 9.0

def golpes(o, minimo=.28):
    i = np.nonzero((o[1:-1] >= o[:-2]) & (o[1:-1] > o[2:]) & (o[1:-1] > minimo))[0] + 1; b = []
    for k in i:
        if b and k - b[-1] < 7: b[-1] = k if o[k] > o[b[-1]] else b[-1]
        else: b.append(int(k))
    return np.array(b) / 100.0

def al_azar(L, tol, dur):
    g = np.zeros(int(dur * 1000) + 1, bool)
    for x in L: g[max(0, int((x - tol) * 1000)):int((x + tol) * 1000) + 1] = True
    return float(g.mean())

def se_oye(J, mus, fx, base):
    """¿Cada efecto sobresale de lo demás en su golpe? [(efecto, dB en audífonos, dB en bocina de celular)]: menos de 0 es que queda tapado."""
    ed = np.geomspace(60, 12000, 25); n = int(.04 * SR); f = np.fft.rfftfreq(n, 1 / SR); ix = [np.nonzero((f >= p) & (f < max(q, p + 26)))[0] for p, q in zip(ed[:-1], ed[1:])]; w = np.hanning(n)[:, None]; todo = mus + fx; o = []; arch = {}
    b = lambda x: np.array([(np.abs(np.fft.rfft(x * w, axis=0)) ** 2).sum(1)[i].sum() for i in ix]) + 1e-9
    for e in J.get("efectos", []):
        c = (e["url"], e.get("vel", 1.0))
        if c not in arch: arch[c] = lee(baja(e["url"], base), c[1])
        y, a = efecto(e, arch[c]); i0 = int(round(e["s"] * SR)) - a; r = []
        for k in range(max(0, a - n), min(len(y) - n, a + int(.2 * SR)), n // 2):
            i = i0 + k
            if i < 0 or i + n > len(todo): continue
            z = y[k:k + n]; d = 10 * np.log10(b(z) / (b(todo[i:i + n] - z) + 2e-4)); r.append((np.sort(d)[-3:].mean(), np.sort(d[ed[:-1] > 400])[-3:].mean()))
        if r: o.append((e, max(v[0] for v in r), max(v[1] for v in r)))
    return o

def informe(J, E, m, mus, fx, q=None):
    C, dur = cortes(E); tol = max(.042, 1.05 / float(E.get("fps", 24))); t = [c for c, _ in C]; f = [c for c, p in C if p >= np.percentile([p for _, p in C], 60)] if C else []
    gm = golpes(ataques(mus)) if np.abs(mus).max() > 0 else []; gt = golpes(ataques(m)); ev = J.get("efectos", []); r = lambda L, c: np.mean([cerca(x, L) <= tol for x in c]) if len(c) else 0
    print(f"  cortes en un golpe de la música: {r(gm, t):.0%} de {len(t)} (al azar serían {al_azar(gm, tol, dur):.0%}); los fuertes, {r(gm, f):.0%}")
    print(f"  cortes con golpe de música o efecto: {r(gt, t):.0%}; con efecto encima: {np.mean([cerca(x, [e['s'] for e in ev]) <= .07 for x in t]) if t else 0:.0%}")
    n = {}
    for e in ev: n.setdefault(e["url"], []).append(e["s"])
    rep = [(len(v), min(np.diff(sorted(v)))) for v in n.values() if len(v) > 1]
    print(f"  efectos: {len(ev)} ({len(ev) / dur:.1f} por segundo), {len(n)} distintos; el que más se repite sale {max([len(v) for v in n.values()], default=0)} veces" + (f", la repetición más cercana a {min(d for _, d in rep):.1f} s" if rep else ""))
    k = lambda x: adb(np.sqrt((x ** 2).mean()) + 1e-9); a, b = rms(mus, 50, 10), rms(fx, 50, 10); l = min(len(a), len(b)); print(f"  efectos contra música: {k(fx) - k(mus):+.1f} dB en total; la tapan (más de 6 dB arriba) el {np.mean(adb(b[:l]) > adb(a[:l]) + 6):.0%} del tiempo")
    if q: print(f"  volumen {q['I']:.1f} LUFS · rango {q['LRA']:.1f} LU · pico real {q['pico']:.1f} dB")

def hoja(sal, J, E, m, mus):
    """Imagen para revisar sin oír: espectrograma de la mezcla, cortes (blanco) y efectos (amarillo)."""
    from PIL import Image, ImageDraw
    C, dur = cortes(E); W, H = 1600, 360; x = m.mean(1); N = 4096; k = np.linspace(0, max(1, len(x) - N), W).astype(int); P = np.empty((W, N // 2 + 1)); w = np.hanning(N)
    for i, a in enumerate(k): y = x[a:a + N]; P[i] = np.abs(np.fft.rfft(np.pad(y, (0, N - len(y))) * w))
    f = np.geomspace(30, 16000, H)[::-1]; i = np.clip((f / (SR / N)).astype(int), 1, N // 2); S = np.clip((adb(P[:, i].T) + 28) / 62, 0, 1); R = np.stack([S ** .8 * 255, S ** 1.8 * 210, (.25 + S * .5) * 150 * (S > .02) + 20], 2).clip(0, 255).astype(np.uint8)
    im = Image.new("RGB", (W, H + 110), (14, 15, 20)); im.paste(Image.fromarray(R), (0, 0)); d = ImageDraw.Draw(im); X = lambda t: int(t / dur * (W - 1))
    for c, _ in C: d.line([X(c), 0, X(c), H], fill=(235, 235, 240))
    r = rms(m, 20, 1000 * dur / W)[:W]
    for j, v in enumerate(r): h = int(min(1, v * 2.2) * 34); d.line([j, H + 40 - h, j, H + 40 + h], fill=(90, 150, 220))
    for n, e in enumerate(J.get("efectos", [])): d.line([X(e["s"]), H, X(e["s"]), H + 80], fill=(255, 205, 40), width=2); d.text((X(e["s"]) + 3, H + 78 + 9 * (n % 3)), re.sub(r"\D", "", e["url"].split("/")[-1])[:5] or "?", fill=(255, 205, 40))
    for s in range(int(dur) + 1): d.text((X(s) + 2, 2), str(s), fill=(120, 230, 160))
    im.save(sal, quality=88); print("  hoja:", os.path.relpath(sal))

def casa(p, C, dur, vmax=.04, cuantos=5):
    """Los tramos de la pista cuyos golpes caen en los cortes: [(puntos, segundo inicial, velocidad, % de cortes en golpe)]."""
    x = lee(p); o = ataques(x); n = len(o); d = np.maximum.reduce([np.roll(o, k) for k in (-2, -1, 0, 1, 2)]); d = np.clip(d, 0, 1); T = np.array([0.0] + [c for c, _ in C]); W = np.array([2.2] + [w for _, w in C]); W = W / W.sum(); r = rms(x, 400, 10); r = np.pad(r, (0, max(0, n - len(r))))[:n]; r = r / (np.percentile(r, 90) + 1e-9); res = []
    for v in np.arange(1 - vmax, 1 + vmax + 1e-9, .004):
        fin_ = n - int(dur * v * 100) - 3
        if fin_ < 1: continue
        i = np.arange(0, fin_); j = np.round(T * v * 100).astype(int); q = d[i[:, None] + j[None]]; pun = (q * W).sum(1) - np.convolve(d, np.ones(max(1, int(dur * v * 100))) / max(1, int(dur * v * 100)), "valid")[:fin_] * .6 + .12 * np.minimum(1, r[i + 25]); res += [(float(pun[k]), k / 100, round(float(v), 4), float((q[k, 1:] > .28).mean()) if len(T) > 1 else 0) for k in np.argsort(-pun)[:12]]
    res.sort(reverse=True); b = []
    for c in res:
        if all(abs(c[1] - e[1]) > .6 for e in b): b.append(c)
        if len(b) == cuantos: break
    return b


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ejemplo", nargs="?", help="carpeta con sonido.json y sus EDL"); ap.add_argument("--formato", choices=["16:9", "9:16"], default="16:9")
    ap.add_argument("--video", help="el MP4 mudo ya renderizado"); ap.add_argument("-o", "--salida"); ap.add_argument("--edl"); ap.add_argument("--sonido", help="otro sonido.json")
    ap.add_argument("--voz", help="tu voz grabada: la música cede mientras habla"); ap.add_argument("--ligero", action="store_true", help="720p y menos de 7 MB, para enseñar")
    ap.add_argument("--lista", action="store_true"); ap.add_argument("--revisa", action="store_true"); ap.add_argument("--hoja", help="imagen de revisión (.jpg)"); ap.add_argument("--casa", metavar="PISTA")
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        fin("Falta ffmpeg en el PATH (https://ffmpeg.org/download.html): lee la música y une el audio al video.")
    if a.casa:
        if not a.edl: fin("Dime contra qué cortes: --casa musica.mp3 --edl edl.json")
        C, dur = cortes(lee_edl(a.edl)); print(f"{len(C)} cortes en {dur:.2f} s")
        for p, i, v, k in casa(a.casa if not a.casa.startswith("http") else baja(a.casa, "."), C, dur): print(f'  {{"de": 0, "ini": {i:.2f}, "vel": {v}}}   {k:.0%} de los cortes caen en un golpe')
        return
    if not a.ejemplo:
        ap.print_help(); return
    base = os.path.abspath(a.ejemplo); base = os.path.dirname(base) if base.endswith(".json") else base
    pe, E = (a.edl, lee_edl(a.edl)) if a.edl else edl_de(base, a.formato); vertical = E["h"] > E["w"]
    n = os.path.splitext(os.path.basename(pe))[0]; raiz = re.sub(r"_?(169|916)$", "", n[3:].replace("_ailab", "")) if n.startswith("edl") else ""   # edl_camara_169.json → sonido_camara.json
    ps = a.sonido or next((p for p in [os.path.join(base, f"sonido{r}{v}.json") for r in ([raiz] if raiz else [""]) for v in (["_916", ""] if vertical else [""])] if os.path.exists(p)), None)
    if not ps: fin(f"{a.ejemplo} no tiene sonido{raiz}.json. Copia el de otro ejemplo y cambia los segundos; los cortes te los da --lista.")
    J = json.load(open(ps, encoding="utf-8")); C, dur = cortes(E); valida(J, dur, ps); ev = sorted(J.get("efectos", []), key=lambda e: e["s"])
    M = J.get("musica") or {}; print(f"{os.path.relpath(base)} · {os.path.basename(pe)} · {dur:.2f} s, {len(C)} cortes" + (f" · «{M.get('titulo', '')}», {M.get('autor', '')}" if M else ""))
    if a.lista:
        L = [(t["de"], f"música desde {t['ini']} s de la pista, ×{t.get('vel', 1)}  {t.get('que', '')}") for t in seguidos(M)] + [(e["s"], f"efecto {re.sub(r'.*/', '', e['url']):12s} {e.get('vol', 0):+g} dB  {e.get('que', '')}") for e in ev] + [(c[0], "silencio hasta " + str(c[1])) for c in J.get("calla", [])] + [(t, "· corte") for t, _ in C]
        for t, s in sorted(L, key=lambda v: (round(v[0], 2), v[1][0] == "·")): print(f"  {t:6.2f}  {s}")
        return
    m, mus, fx = mezcla(J, dur, base, a.voz); q = None
    if not a.revisa or a.video or a.salida:
        video = a.video; borrar = None
        if not video:
            borrar = video = os.path.join(tempfile.mkdtemp(), "mudo.mp4"); print("  renderizando", os.path.basename(pe), "(pasa --video si ya lo tienes)", flush=True)
            if subprocess.run([sys.executable, os.path.join(KIT, "proedit.py"), pe, video, "--crf", "16"], cwd=base).returncode: fin("El motor no pudo renderizar el EDL; corre kit/verificar.py en ese ejemplo.")
        if not os.path.exists(video): fin(f"No encuentro {video}")
        d = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration", "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip() or 0)
        if abs(d - dur) > .08: fin(f"El video dura {d:.2f} s y el EDL {dur:.2f} s: no es el render de {os.path.basename(pe)}. Los golpes caerían fuera de los cortes.")
        sal = a.salida or os.path.join(os.getcwd(), f"{os.path.basename(base)}_{'916' if vertical else '169'}.mp4"); m, q = pega(m, video, sal, a.ligero)
        if borrar: shutil.rmtree(os.path.dirname(borrar))
        print(f"  escrito {sal} ({os.path.getsize(sal) / 1e6:.1f} MB)")
        if q["pico"] > TECHO or abs(q["I"] - LUFS) > .5: print(f"  AVISO: quedó en {q['I']:.1f} LUFS y pico {q['pico']:.1f} dB")
    informe(J, E, m, mus, fx, q)
    if a.revisa:
        for e, x, y in se_oye(J, mus, fx, base):
            if y < 0: print(f"  {'casi no se oye' if x < 0 else 'solo con audífonos'}: {e['s']:.2f} s «{e.get('que', e['url'].split('/')[-1])}» ({x:+.0f} dB; en celular {y:+.0f} dB)")
    if a.hoja: hoja(a.hoja, J, E, m, mus)
    print("  Escúchalo completo con audífonos y con la bocina del celular antes de publicarlo: aquí solo hay medidas.")


if __name__ == "__main__":
    main()
