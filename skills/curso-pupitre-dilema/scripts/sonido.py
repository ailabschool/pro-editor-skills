#!/usr/bin/env python3
"""Banda sonora del pupitre de examen: cuarto de máquinas tranquilo, sintetizado con NumPy (sin archivos de terceros).

  python3 sonido.py eventos.json -o salida.wav                    # 48 kHz, estéreo, 24 bits
  python3 sonido.py eventos.json --mux mudo.mp4 salida.mp4        # une sin recodificar la imagen (AAC 192k)
  python3 sonido.py eventos.json --lista                          # qué sonaría y cuándo, sin escribir nada
  python3 sonido.py eventos.json -o s.wav --verificar --espectro e.png
  python3 sonido.py eventos.json -o s.wav --vol tecla=-3 cama=+2  # ajustes en dB por tipo

Misma semilla y mismo JSON dan el mismo archivo. _ruido, _pasa, la receta de golpe grave, el paneo de potencia
constante y la saturación tanh vienen de diseno-sonoro-por-cortes (kit/sonido.py de Pro Editor).
"""
import argparse, json, os, shutil, subprocess, sys, tempfile, wave
import numpy as np

SR = 48000
# ───────── parámetros para ajustar ─────────
VOL = dict(alarma=-9.0, cama=-27.0, encendido=-8.0, tecla=-12.5, rele=-13.0, palanca_mueve=-15.0, palanca_tope=-3.0,
           corte=0.0, cursor=-120.0)      # dB antes del nivel final. cama = RMS del cuarto; los demás = pico
MAQUINA_DB = 4.0          # zumbido propio del pupitre, que se suma al cuarto desde `encendido` (relativo a cama)
CUARTO_DB = -12.0         # reflejo del concreto respecto al sonido seco
CUARTO_S = 0.85           # segundos que tarda en apagarse 60 dB
RETARDO_BANCO = 0.25      # de tope de palanca a caída del banco de relevadores
RAFAGA = 0.75             # segundos hacia atrás que cuentan como ráfaga
PANEO = 0.60              # 0 = todo al centro, 1 = extremos
FUNDIDO_FIN = 0.08        # el final queda abierto: apenas lo justo para que no truene
LUFS, TECHO = -15.5, -2.8 # sonoridad y pico verdadero; el AAC suma unas décimas y debe quedar <= -1.5
SEMILLA = 7
TIPOS = tuple(VOL)

db = lambda x: 10.0 ** (x / 20.0)


# ───────── herramientas ─────────
def _ruido(n, rng):
    return rng.standard_normal(n)

def _pasa(x, lo, hi):
    """Pasabanda por FFT con faldas suaves (el corte ideal deja silbido antes del golpe)."""
    f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-9
    return np.fft.irfft(np.fft.rfft(x) / np.sqrt((1 + (lo / f) ** 4) * (1 + (f / hi) ** 4)), len(x))

def _norm(x):
    return x / (np.abs(x).max() + 1e-12)

def _modos(t, modos, rng, desafina=0.05):
    """Golpe sobre metal o baquelita: senos amortiguados (Hz, caída 1/s, nivel)."""
    k = rng.uniform(1 - desafina, 1 + desafina, len(modos))
    return sum(a * np.sin(2 * np.pi * f * q * t) * np.exp(-t * c) for (f, c, a), q in zip(modos, k))

def _t(s):
    return np.arange(int(SR * s)) / SR

def _suelta(x, s=0.004):
    m = min(len(x), int(SR * s)); x[-m:] *= np.linspace(1, 0, m); return x


# ───────── un sonido por tipo ─────────
def tecla(rng):
    t = _t(0.07)
    x = _modos(t, [(rng.uniform(190, 250), 95, .9), (rng.uniform(520, 760), 150, .7), (rng.uniform(1300, 1900), 260, .45)], rng)
    x += 1.1 * _norm(_pasa(_ruido(len(t), rng), 350, rng.uniform(2000, 3200))) * np.exp(-t * 320)
    r = int(SR * rng.uniform(.016, .024))                                   # la barra regresa a su sitio
    x[r:] += .22 * _norm(_pasa(_ruido(len(t) - r, rng), 300, 1500)) * np.exp(-t[:len(t) - r] * 260)
    return _suelta(_norm(x))

def rele(rng):
    t = _t(0.06)
    def golpe(m):
        u = t[:m]
        return _modos(u, [(330, 170, .6), (1050, 230, .7), (2250, 420, .5)], rng, .10) + .9 * _norm(_pasa(_ruido(m, rng), 600, 3800)) * np.exp(-u * 520)
    x = golpe(len(t)); r = int(SR * rng.uniform(.005, .008)); x[r:] += .42 * golpe(len(t) - r)   # rebote del contacto
    return _suelta(_norm(x))

def golpe_sordo(rng, f0=52, f1=70, cae=11, dur=.55, brillo=1800):
    t = _t(dur)
    x = np.sin(2 * np.pi * np.cumsum(f0 + f1 * np.exp(-t * 30)) / SR) * np.exp(-t * cae)
    x += .75 * _norm(_pasa(_ruido(len(t), rng), 90, brillo)) * np.exp(-t * 60)
    return _suelta(x, .02)

def tope(rng, fuerza=1.0):
    x = golpe_sordo(rng, 48, 60, 10, .75, 1700)
    t = np.arange(len(x)) / SR
    x += _modos(t, [(143, 16, .50), (311, 24, .34), (587, 34, .20), (1130, 60, .13)], rng, .03)   # hierro que se queda sonando
    c = _norm(_pasa(_ruido(int(SR * .02), rng), 800, 4200)) * np.exp(-t[:int(SR * .02)] * 300); x[:len(c)] += 1.5 * _norm(c)   # contacto de hierro
    r = int(SR * .031); x[r:] += .28 * golpe_sordo(rng, 60, 40, 22, .75, 1200)[:len(x) - r]       # rebote contra el tope
    return np.tanh(_norm(x) * (.8 + .7 * fuerza))

def banco(rng, n=14, dur=.24):
    """Banco de relevadores que cae: no a la vez, se desgrana y se apaga."""
    L = int(SR * (dur + .12)); x = np.zeros(L)
    for i, s in enumerate(np.sort(rng.beta(1.2, 2.2, n)) * dur):
        g = (1 - .55 * i / n) * rng.uniform(.6, 1); c = rele(rng) * g; k = int(s * SR) if i else 0
        x[k:k + len(c)] += c
    b = golpe_sordo(rng, 78, 50, 26, .3, 900); x[:len(b)] += .8 * b
    return _norm(x)

def arrastre(rng, dur, hacia):
    """Fricción continua más un diente de trinquete cada doceavo de segundo (el paso de la animación) y otro a la mitad."""
    n = int(SR * dur); t = np.arange(n) / SR
    x = .20 * _norm(_pasa(_ruido(n, rng), 140, 900)) * (.6 + .4 * np.sin(2 * np.pi * 23 * t) ** 2)
    x *= np.clip(t / .02, 0, 1) * np.clip((dur - t) / .03, 0, 1)
    x = np.concatenate([x, np.zeros(int(SR * .08))])
    for i, s in enumerate(np.arange(0, max(dur - .06, .01), 1 / 24)):
        d = _t(.05)
        c = _norm(_modos(d, [(410, 130, .9), (870, 190, .6), (1750, 330, .35)], rng, .06) + .8 * _norm(_pasa(_ruido(len(d), rng), 400, 2800)) * np.exp(-d * 380))
        k = int(s * SR); x[k:k + len(c)] += _suelta(c) * (1 if i == 0 else rng.uniform(.75, .9) if i % 2 == 0 else rng.uniform(.3, .45))
    return _norm(x) * (.7 if hacia == 'centro' else 1)

def alarma(rng):
    """zumbador de dos tonos, grave y con cuerpo de caja: dos pulsos de 0.2 s"""
    n=int(SR*.46); t=np.arange(n)/SR; f=np.where(t<.23,196.,147.); ph=2*np.pi*np.cumsum(f)/SR
    x=sum(np.sin(ph*h)/h for h in (1,3,5,7,9)); env=np.clip(np.minimum((t%.23)/.012,(.20-(t%.23))/.03),0,1)
    return _suelta(_norm(_pasa(x*env,90,1100))*.9)
def encendido(rng):
    x = np.zeros(int(SR * 2.2)); g = golpe_sordo(rng, 58, 60, 13, .5, 1500); x[:len(g)] += g
    c = rele(rng) * .8; x[:len(c)] += c
    for s in .30 + 1.1 * rng.beta(1.1, 2.4, 26):                               # crepitar del cristal al calentarse
        d = _t(.012); k = int(s * SR)
        x[k:k + len(d)] += _norm(_pasa(_ruido(len(d), rng), 700, 4200)) * np.exp(-d * 700) * rng.uniform(.04, .16)
    return _norm(x)


# ───────── cama ─────────
def _aire(n, rng, forma):
    f = np.fft.rfftfreq(n, 1 / SR); y = np.fft.irfft(np.fft.rfft(_ruido(n, rng)) * forma(f), n)
    return y / (y.std() + 1e-12)

def cama(n, enc, cortes, rng):
    """Cuarto (transformador lejano, ventilador, aire) + máquina, que entra con cada encendido y ya no se va."""
    t = np.arange(n) / SR
    zum = sum(a * np.sin(2 * np.pi * 60 * h * t + p) for h, a, p in
              zip((1, 2, 3, 4, 5, 6, 8, 10), (.55, 1, .30, .42, .16, .22, .10, .05), rng.uniform(0, 6.28, 8)))
    zum /= zum.std()
    f_vent = lambda f: (f > 25) / np.sqrt((1 + (70 / (f + 1e-9)) ** 4) * (1 + (f / 330) ** 5))
    f_aire = lambda f: 1 / np.sqrt((1 + (220 / (f + 1e-9)) ** 4) * (1 + (f / 900) ** 6))
    comun_v, comun_a = _aire(n, rng, f_vent), _aire(n, rng, f_aire)
    aspas = 1 + .10 * np.sin(2 * np.pi * 9.7 * t) + .06 * np.sin(2 * np.pi * .23 * t)
    paso = np.zeros(n)                                                         # cada corte mueve el aire menos de 1 dB
    for i, c in enumerate(cortes):
        paso[int(c * SR):] = (.9, -.5, .4, -.9)[i % 4]
    k = np.hanning(int(SR * .03)); paso = np.convolve(paso, k / k.sum(), 'same') if len(cortes) else paso
    lado = [(.75 * comun_v + .66 * _aire(n, rng, f_vent), .7 * comun_a + .71 * _aire(n, rng, f_aire)) for _ in 'LR']
    cuarto = np.stack([.45 * zum + .54 * v * aspas + .24 * a * db(paso) for v, a in lado], 1)
    # máquina: segunda y cuarta armónicas un poco sucias, con un batido lento
    m = sum(a * np.sin(2 * np.pi * fr * t + p) for fr, a, p in ((120, 1, .4), (120.35, .35, 2), (240, .55, 1), (360, .28, 3), (480, .16, .2), (600, .09, 5)))
    m = np.tanh(1.2 * m / m.std()) ; m /= m.std()
    e = np.ones(n) if not enc else 1 - np.prod([1 - np.where(t > s, 1 - np.exp(-np.maximum(t - s, 0) / .55), 0) for s in enc], 0)
    x = cuarto + (m * e * db(MAQUINA_DB) * .75)[:, None]
    return x


# ───────── del JSON a la lista de sonidos ─────────
def plan(d):
    """Agrupa lo simultáneo, baja lo que va en ráfaga y calcula duración y lado. Devuelve dicts ordenados."""
    dur = float(d['dur']); ev = sorted((dict(e, t=float(e['t'])) for e in d['eventos']), key=lambda e: e['t'])
    out, idx, prev = [], {}, {}
    for i, e in enumerate(ev):
        tipo = e.get('tipo')
        if tipo not in VOL:
            print(f'aviso: tipo desconocido «{tipo}» en {e["t"]:.2f} s, se omite', file=sys.stderr); continue
        if not 0 <= e['t'] < dur:
            print(f'aviso: {tipo} en {e["t"]:.2f} s cae fuera de la pista, se omite', file=sys.stderr); continue
        lado = e.get('lado') or e.get('hacia'); s = dict(t=e['t'], tipo=tipo, lado=lado, n=1, db=0.0)
        if tipo in ('tecla', 'rele'):
            clave = (tipo, lado, round(e['t'], 3))
            if clave in idx: idx[clave]['n'] += 1; continue
            idx[clave] = s; h = prev.setdefault((tipo, lado), []); cerca = sum(1 for q in h if e['t'] - q < RAFAGA)
            s['db'] = -min(5.5, 0.75 * cerca); h.append(e['t'])                  # la 1.ª suena entera; a 12/s baja hasta 5.5 dB
        if tipo == 'palanca_mueve':
            s['dur'] = next((q['t'] - e['t'] for q in ev[i + 1:] if q.get('tipo') == 'palanca_tope'), .33)
            s['dur'] = float(np.clip(s['dur'], .08, 1.5))
        out.append(s)
    return out, dur

def pan(lado):
    return {'A': -PANEO, 'B': PANEO}.get(lado, 0.0)

def pista(d, vol=None, semilla=SEMILLA):
    vol = {**VOL, **(vol or {})}; ev, dur = plan(d); n = int(round(SR * dur)); seco = np.zeros((n + SR, 2))
    def pon(x, t, p, g):
        k = int(round(t * SR)); x = x[:max(0, len(seco) - k)]; a = (p + 1) * np.pi / 4
        seco[k:k + len(x), 0] += x * g * np.cos(a) * 1.414; seco[k:k + len(x), 1] += x * g * np.sin(a) * 1.414
    r0 = np.random.default_rng([semilla, 0]); T = [tecla(r0) for _ in range(16)]; R = [rele(r0) for _ in range(12)]; ult = -1
    for i, e in enumerate(ev):
        rng = np.random.default_rng([semilla, 1, i]); tp, t = e['tipo'], e['t']; g = db(vol[tp] + e['db'])
        if tp in ('tecla', 'rele'):
            banca = T if tp == 'tecla' else R; m = min(e['n'], 6)
            for j in range(m):                                                 # varios a la vez: se desgranan en 30 ms
                k = int(rng.integers(len(banca) - 1)); k += k >= ult; ult = k % len(banca)   # nunca dos iguales seguidos
                s = 0 if j == 0 else rng.uniform(.004, .030)
                pon(banca[ult], t + s, (rng.uniform(-.12, .12) if tp == 'tecla' else pan(e['lado']) + rng.uniform(-.12, .12)),
                    g * db(rng.uniform(-2.5, .8) - 2.5 * j))
        elif tp == 'alarma': pon(alarma(rng), t, 0, g)
        elif tp == 'encendido': pon(encendido(rng), t, 0, g)
        elif tp == 'palanca_mueve': pon(arrastre(rng, e['dur'], e['lado']), t, pan(e['lado']) * .3, g)
        elif tp == 'palanca_tope':
            c = e['lado'] not in ('A', 'B'); pon(tope(rng, .4 if c else 1), t, pan(e['lado']) * .4, g * (.55 if c else 1))
            if c:                                                             # al centro: los dos bancos quedan a media luz
                for q in 'AB': pon(banco(rng, 7, .2), t + RETARDO_BANCO, pan(q), g * db(-13))
            else:                                                             # se apaga el banco CONTRARIO al lado elegido
                pon(banco(rng), t + RETARDO_BANCO, pan('B' if e['lado'] == 'A' else 'A'), g * db(-7))
        elif tp == 'cursor' and vol[tp] > -90: pon(tecla(rng), t, 0, g)
    # cuarto de concreto: ruido que se apaga, sin agudos, distinto en cada oído
    rr = np.random.default_rng([semilla, 2]); L = int(SR * CUARTO_S); u = np.arange(L) / SR
    N = 1 << int(np.ceil(np.log2(len(seco) + L))); hum = np.zeros_like(seco)
    for c in (0, 1):
        ir = _pasa(_ruido(L, rr), 130, 1500) * np.exp(-6.9 * u / CUARTO_S); ir[:int(.011 * SR)] = 0
        ir /= np.sqrt((ir ** 2).sum()) + 1e-12
        hum[:, c] = np.fft.irfft(np.fft.rfft(.8 * seco[:, c] + .2 * seco[:, 1 - c], N) * np.fft.rfft(ir, N), N)[:len(seco)]
    x = (seco + hum * db(CUARTO_DB + 6))[:n]
    if any(e['tipo'] == 'cama' for e in ev):
        c = cama(n, [e['t'] for e in ev if e['tipo'] == 'encendido'], [e['t'] for e in ev if e['tipo'] == 'corte'], np.random.default_rng([semilla, 3]))
        ini = next(e['t'] for e in ev if e['tipo'] == 'cama')
        c *= np.clip((np.arange(n) / SR - ini) / .12, 0, 1)[:, None]; x = x + c * db(vol['cama'])
    m = min(n, int(SR * FUNDIDO_FIN)); x[n - m:] *= np.linspace(1, 0, m)[:, None]
    return x, ev, dur


# ───────── nivel ─────────
def _pondera_k(x):
    """Curva K de BS.1770-4 (coeficientes a 48 kHz) aplicada en frecuencia."""
    N = len(x) + SR // 2; z = np.exp(-2j * np.pi * np.fft.rfftfreq(N)); p = lambda c: c[0] + c[1] * z + c[2] * z * z
    H = p((1.53512485958697, -2.69169618940638, 1.19839281085285)) / p((1, -1.69065929318241, .73248077421585))
    H *= p((1, -2, 1)) / p((1, -1.99004745483398, .99007225036621))
    return np.fft.irfft(np.fft.rfft(x, N, axis=0) * H[:, None], N, axis=0)[:len(x)]

def lufs(x):
    y = np.concatenate([[0], np.cumsum((_pondera_k(x) ** 2).sum(1))]); v, s = int(.4 * SR), int(.1 * SR)
    if len(x) < v: return -70.0
    i = np.arange(0, len(x) - v + 1, s); p = (y[i + v] - y[i]) / v; l = -.691 + 10 * np.log10(p + 1e-15)
    a = l > -70
    if not a.any(): return -70.0
    return -.691 + 10 * np.log10(p[a & (l > -.691 + 10 * np.log10(p[a].mean()) - 10)].mean())

def sobremuestra(x, k=4):
    X = np.fft.rfft(x, axis=0); Y = np.zeros((len(x) * k // 2 + 1, x.shape[1]), complex); Y[:len(X)] = X
    return np.fft.irfft(Y, len(x) * k, axis=0) * k

def limita(x, techo_db):
    """Limitador con anticipación sobre pico verdadero (4x): baja la ganancia antes del golpe y la suelta suave."""
    B = 48; n = len(x); m = -(-n // B); p = np.abs(sobremuestra(x)).max(1); p = np.pad(p, (0, m * B * 4 - len(p))).reshape(m, -1).max(1)
    g = np.minimum(1, db(techo_db) / (p + 1e-12)); w = 12                         # bloques de 1 ms, ventana de ±12 ms
    q = np.pad(g, 2 * w, constant_values=1); q = np.lib.stride_tricks.sliding_window_view(q, 2 * w + 1).min(1)
    h = np.hanning(2 * w + 3)[1:-1]; g = np.convolve(q, h / h.sum(), 'valid')
    return x * np.interp(np.arange(n), np.arange(m) * B + B / 2, g)[:, None]

def nivela(x, meta=LUFS, techo=TECHO):
    if np.abs(x).max() < 1e-9: raise SystemExit('La pista quedó en silencio: revisa los eventos y los volúmenes.')
    g = meta - lufs(x)
    for _ in range(6):
        y = limita(x * db(g), techo); e = meta - lufs(y); g += e
        if abs(e) < .03: break
    return y, g


# ───────── salida y medición ─────────
def escribir_wav(ruta, x):
    q = np.clip(np.round(x * 8388607), -8388608, 8388607).astype('<i4')
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); w.writeframes(q.view(np.uint8).reshape(-1, 4)[:, :3].tobytes())

def leer_wav(ruta):
    with wave.open(ruta, 'rb') as w: b = np.frombuffer(w.readframes(w.getnframes()), np.uint8).reshape(-1, 3)
    q = np.zeros((len(b), 4), np.uint8); q[:, 1:] = b
    return (q.reshape(-1).view('<i4') / 2 ** 31).reshape(-1, 2)

def energia_bajo(x, *cortes):
    P = (np.abs(np.fft.rfft(x, axis=0)) ** 2).sum(1); f = np.fft.rfftfreq(len(x), 1 / SR)
    return [100 * P[f < c].sum() / P.sum() for c in cortes]

UMBRAL = 4.0              # dB de subida para contar como ataque

def picos(x):
    """Ataques detectados sin mirar la lista: subida de energía de 1300 a 6000 Hz, en pasos de 1 ms, sobre el máximo de los 12 ms previos."""
    y = np.stack([_pasa(_pasa(_pasa(x[:, c], 1300, 6000), 1300, 6000), 1300, 6000) for c in (0, 1)], 1); m = len(y) // 48
    e = 10 * np.log10((y[:m * 48] ** 2).sum(1).reshape(m, 48).mean(1) + 1e-12)
    e2 = 10 * np.log10((10 ** (e / 10) + 10 ** (np.r_[e[1:], e[-1]] / 10)) / 2)               # promedio de 2 ms
    prev = np.lib.stride_tricks.sliding_window_view(np.pad(e, (13, 0), mode='edge'), 12)[:m].max(1)
    s = e2 - prev; k = np.lib.stride_tricks.sliding_window_view(np.pad(s, 12), 25).max(1)
    return np.flatnonzero((s == k) & (s > UMBRAL)) / 1000

AUDIBLES = ('encendido', 'tecla', 'rele', 'palanca_mueve', 'palanca_tope')

def verificar(x, ev):
    p = picos(x); mal = 0; usados = set()
    print(f'{"evento":>8}  {"tipo":14s} {"pico":>8}  {"dif ms":>7}')
    for e in ev:
        if e['tipo'] not in AUDIBLES: continue
        j = int(np.abs(p - e['t']).argmin()) if len(p) else -1; d = (p[j] - e['t']) * 1000 if j >= 0 else 1e9
        ok = abs(d) <= 20; mal += not ok; usados.add(j) if ok else None
        print(f'{e["t"]:8.3f}  {e["tipo"]:14s} {p[j] if j >= 0 else 0:8.3f}  {d:7.1f}  {"bien" if ok else "FALTA"}')
    print(f'{mal} sin pico a 20 ms o menos; {len(p) - len(usados)} picos más (dientes del trinquete, banco, crepitar):',
          ' '.join(f'{q:.2f}' for j, q in enumerate(p) if j not in usados))
    return mal

def espectro(x, ev, ruta):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f, (a, b) = plt.subplots(2, 1, figsize=(18, 9), sharex=True, height_ratios=(1, 2.4), constrained_layout=True)
    n = len(x) // 48 * 48; m = x[:n].reshape(-1, 48, 2); t = np.arange(len(m)) / 1000
    a.fill_between(t, m.max(1)[:, 0], 0, lw=0, label='izquierda (A)', color='#c95014'); a.fill_between(t, m.min(1)[:, 1], 0, lw=0, label='derecha (B)', color='#524c4b')
    a.set(ylim=(-1, 1), ylabel='amplitud'); a.legend(loc="upper right")
    b.specgram(x.mean(1), NFFT=2048, Fs=SR, noverlap=1792, cmap='inferno', vmin=-130, vmax=-35); b.set(yscale='symlog', ylim=(0, 12000), ylabel='Hz', xlabel='s')
    b.set_yticks([60, 120, 240, 500, 1200, 2100, 5000, 10000], ['60', '120', '240', '500', '1200', '2100', '5000', '10000']); b.set_ylim(40, 12000)
    for e in ev:
        a.axvline(e['t'], color='#2060a0', lw=.6)
        if e['tipo'] != 'tecla' or not e['db']: a.text(e['t'], .97, ' ' + e['tipo'], rotation=90, va='top', fontsize=8)
    f.savefig(ruta, dpi=80); plt.close(f)

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('eventos'); ap.add_argument('-o', '--salida'); ap.add_argument('--mux', nargs=2, metavar=('MUDO', 'SALIDA'))
    ap.add_argument('--lista', action='store_true'); ap.add_argument('--verificar', action='store_true'); ap.add_argument('--espectro', metavar='PNG')
    ap.add_argument('--vol', nargs='+', default=[], metavar='TIPO=dB', help='suma dB a un tipo: tecla=-3 cama=+2; cursor=+90 lo vuelve audible')
    ap.add_argument('--semilla', type=int, default=SEMILLA); ap.add_argument('--lufs', type=float, default=LUFS)
    a = ap.parse_args(); d = json.load(open(a.eventos, encoding='utf-8')); vol = {}
    for v in a.vol:
        k, _, q = v.partition('=')
        if k not in VOL: ap.error(f'--vol: no existe el tipo «{k}»; hay {", ".join(TIPOS)}')
        vol[k] = VOL[k] + float(q)
    if a.lista:
        for e in plan(d)[0]:
            nota = f'x{e["n"]}' if e['n'] > 1 else f'{e["dur"]:.2f} s' if 'dur' in e else 'sin sonido propio' if e['tipo'] == 'cursor' else ''
            print(f'{e["t"]:7.3f} s  {e["tipo"]:14s} {e["lado"] or "-":7s} {vol.get(e["tipo"], VOL[e["tipo"]]) + e["db"]:7.1f} dB  {nota}')
            if e['tipo'] == 'palanca_tope': print(f'{e["t"] + RETARDO_BANCO:7.3f} s    banco cae     {dict(A="B", B="A").get(e["lado"], "A y B")}')
        return
    if not (a.salida or a.mux): ap.error('di -o salida.wav, --mux mudo.mp4 salida.mp4 o --lista')
    x, ev, dur = pista(d, vol, a.semilla); y, g = nivela(x, a.lufs)
    with tempfile.TemporaryDirectory() as tmp:
        wav = a.salida or os.path.join(tmp, 'pista.wav'); escribir_wav(wav, y); e1, e2 = energia_bajo(y, 1200, 2100)
        print(f'{dur:.2f} s, {len(ev)} eventos, ganancia final {g:+.1f} dB, {lufs(y):.1f} LUFS, pico {20 * np.log10(np.abs(sobremuestra(y)).max()):.1f} dBTP, '
              f'{e1:.1f} % de la energía bajo 1200 Hz y {e2:.1f} % bajo 2100 Hz')
        if a.mux:
            if not shutil.which('ffmpeg'): raise SystemExit('Falta ffmpeg para unir el audio al video.')
            r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=duration', '-of', 'csv=p=0', a.mux[0]], capture_output=True, text=True).stdout.strip().strip(',')
            try:
                if abs(float(r) - dur) > .05: print(f'aviso: el video dura {float(r):.2f} s y la pista {dur:.2f} s', file=sys.stderr)
            except ValueError: pass
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', a.mux[0], '-i', wav, '-map', '0:v:0', '-map', '1:a:0', '-c:v', 'copy',
                            '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), '-movflags', '+faststart', a.mux[1]], check=True)
            print('escrito', a.mux[1])
        if a.salida: print('escrito', a.salida)
        if a.espectro: espectro(y, ev, a.espectro); print('escrito', a.espectro)
        if a.verificar and verificar(leer_wav(wav), ev): sys.exit(2)

if __name__ == '__main__':
    main()
