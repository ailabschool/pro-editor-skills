"""Deteccion de golpes sin numba (numpy puro; librosa solo si esta y funciona).
Uso: from beats import analizar; r = analizar("cancion.wav")  -> dict(tempo, beats, downbeats, onsets, env, hop_s)
CLI: python3 beats.py audio_o_video [--json salida.json]
"""
import json, subprocess, sys
import numpy as np

SR = 22050
CORR_S = 0.075  # calibrado con clics y con musica_prueba.py (n_fft=2048, hop=256, sr=22050): error medio ~0 ms, max ~10 ms
HOP = 256


def cargar_audio(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def _mel_fb(sr, n_fft, n_mels=64, fmin=30.0, fmax=None):
    fmax = fmax or sr / 2
    m = lambda f: 2595 * np.log10(1 + f / 700.0)
    im = lambda x: 700 * (10 ** (x / 2595.0) - 1)
    pts = im(np.linspace(m(fmin), m(fmax), n_mels + 2))
    bins = np.fft.rfftfreq(n_fft, 1 / sr)
    fb = np.zeros((n_mels, len(bins)), np.float32)
    for i in range(n_mels):
        l, c, r = pts[i], pts[i + 1], pts[i + 2]
        fb[i] = np.clip(np.minimum((bins - l) / (c - l), (r - bins) / (r - c)), 0, None)
    return fb


def _stft_mag(y, hop, n_fft):
    if len(y) < n_fft:
        y = np.pad(y, (0, n_fft - len(y)))
    n = 1 + (len(y) - n_fft) // hop
    win = np.hanning(n_fft).astype(np.float32)
    S = np.empty((n, n_fft // 2 + 1), np.float32)
    for a in range(0, n, 2048):  # por bloques para no gastar memoria
        b = min(n, a + 2048)
        idx = np.arange(n_fft)[None, :] + hop * np.arange(a, b)[:, None]
        S[a:b] = np.abs(np.fft.rfft(y[idx] * win, axis=1))
    return S


def rasgos_compas(y, sr=SR, hop=HOP, n_fft=2048):
    """Envolvente de graves (<150 Hz) y croma (12 clases) por cuadro, para ubicar el 1 del compas."""
    S = _stft_mag(y, hop, n_fft)
    f = np.fft.rfftfreq(n_fft, 1 / sr)
    low = np.log10(1e-6 + (S[:, (f > 30) & (f < 150)] ** 2).sum(1))
    low_flux = np.r_[0, np.maximum(0, np.diff(low))]
    ok = (f > 60) & (f < 2000)
    pc = np.round(12 * np.log2(f[ok] / 440.0)).astype(int) % 12
    C = np.zeros((len(S), 12), np.float32)
    for k in range(12):
        C[:, k] = S[:, ok][:, pc == k].sum(1)
    C /= C.sum(1, keepdims=True) + 1e-9
    return low_flux, C


def envolvente_onset(y, sr=SR, hop=HOP, n_fft=2048):
    """Flujo espectral en escala mel-log (igual en espiritu a librosa.onset.onset_strength)."""
    if len(y) < n_fft:
        y = np.pad(y, (0, n_fft - len(y)))
    S = _stft_mag(y, hop, n_fft) ** 2
    n = len(S)
    M = np.log10(1e-10 + S @ _mel_fb(sr, n_fft).T) * 10
    M = np.maximum(M, M.max() - 80)
    flux = np.maximum(0, np.diff(M, axis=0)).mean(1)
    env = np.r_[0, flux]
    # centrar: cada cuadro representa el centro de la ventana
    # cuadro k cubre muestras [k*hop, k*hop+n_fft]; el flujo de k sube cuando el ataque entra a la ventana:
    # tiempo del ataque ~ k*hop + n_fft - hop  -> se corrige al convertir (ver CORR_S)
    return np.maximum(env, 0)


def tiempo_de_cuadro(k, hop_s, n_fft=2048, sr=SR):
    return k * hop_s + CORR_S


def estimar_tempo(env, hop_s, bpm_min=60, bpm_max=200, bpm_centro=120):
    e = env - env.mean()
    ac = np.correlate(e, e, "full")[len(e) - 1:]
    lags = np.arange(len(ac))
    bpm = np.where(lags > 0, 60.0 / (lags * hop_s + 1e-9), 0)
    peso = np.exp(-0.5 * (np.log2(np.maximum(bpm, 1e-3) / bpm_centro) / 1.0) ** 2)
    ok = (bpm >= bpm_min) & (bpm <= bpm_max)
    sc = np.where(ok, ac * peso, -np.inf)
    lag = int(np.argmax(sc))
    # refinar con interpolacion parabolica
    if 1 <= lag < len(ac) - 1:
        a, b, c = ac[lag - 1], ac[lag], ac[lag + 1]
        den = a - 2 * b + c
        lag = lag + (0.5 * (a - c) / den if den != 0 else 0)
    return 60.0 / (lag * hop_s)


def seguir_golpes(env, hop_s, bpm, tightness=100.0):
    """Programacion dinamica de Ellis (2007)."""
    period = 60.0 / bpm / hop_s
    e = env / (env.std() + 1e-9)
    n = len(e)
    score = e.copy()
    back = -np.ones(n, int)
    lo, hi = int(round(-2 * period)), int(round(-period / 2))
    offs = np.arange(lo, hi + 1)
    pen = -tightness * (np.log(-offs / period)) ** 2
    for i in range(n):
        j = i + offs
        m = j >= 0
        if not m.any():
            continue
        cand = score[j[m]] + pen[m]
        k = int(np.argmax(cand))
        if cand[k] > 0:
            score[i] += cand[k]
            back[i] = j[m][k]
    # ultimo golpe: maximo local cerca del final
    tail = score[-int(period * 2):] if n > period * 2 else score
    i = n - len(tail) + int(np.argmax(tail))
    path = []
    while i >= 0:
        path.append(i)
        i = back[i]
    b = np.array(path[::-1])
    # recortar golpes en silencio al inicio/fin
    thr = 0.5 * np.median(env[b]) if len(b) else 0
    return b


def picos(env, hop_s, delta=0.07, wait_s=0.08):
    e = (env - env.min()) / (np.ptp(env) + 1e-9)
    w = max(1, int(wait_s / hop_s))
    out, last = [], -10 ** 9
    mean = np.convolve(e, np.ones(2 * w + 1) / (2 * w + 1), "same")
    for i in range(1, len(e) - 1):
        lo, hi = max(0, i - w), min(len(e), i + w + 1)
        if e[i] == e[lo:hi].max() and e[i] >= mean[i] + delta and i - last > w:
            out.append(i); last = i
    return np.array(out, int)


def analizar(path, bpm_forzado=None, sr=SR, hop=HOP):
    y = cargar_audio(path, sr)
    hop_s = hop / sr
    env = envolvente_onset(y, sr, hop)
    bpm = bpm_forzado or estimar_tempo(env, hop_s)
    b = seguir_golpes(env, hop_s, bpm)
    # refinar cada golpe al pico local (+-3 cuadros) con interpolacion parabolica
    bt = []
    for i in b:
        lo, hi = max(1, i - 3), min(len(env) - 2, i + 3)
        j = lo + int(np.argmax(env[lo:hi + 1]))
        a, c, d = env[j - 1], env[j], env[j + 1]
        den = a - 2 * c + d
        bt.append(j + (0.5 * (a - d) / den if den != 0 else 0))
    beats = tiempo_de_cuadro(np.array(bt), hop_s)
    # completar la rejilla hacia el inicio y el final (la DP suele perder el primer golpe)
    dur = len(y) / sr
    if len(beats) > 2:
        P = float(np.median(np.diff(beats)))
        pre = []
        t = beats[0] - P
        while t >= -0.03:
            pre.append(max(0.0, t)); t -= P
        post = []
        t = beats[-1] + P
        while t <= dur - 0.05:
            post.append(t); t += P
        beats = np.r_[pre[::-1], beats, post]
    fr = np.clip(np.round((beats - CORR_S) / hop_s).astype(int), 0, len(env) - 1)
    fuerza = np.array([env[max(0, i - 2):i + 3].max() for i in fr]) if len(fr) else np.array([])
    # compas: graves fuertes (bombo en 1 y 3) + cambio de acorde (croma) al inicio del compas
    fase = 0
    if len(beats) >= 8:
        low, C = rasgos_compas(y, sr, hop)
        lowb = np.array([low[max(0, i - 2):i + 3].max() for i in fr])
        nov = np.zeros(len(fr))
        for j in range(1, len(fr) - 1):
            a0 = C[fr[j - 1]:fr[j]].mean(0); a1 = C[fr[j]:fr[j + 1]].mean(0)
            nov[j] = 1 - (a0 @ a1) / (np.linalg.norm(a0) * np.linalg.norm(a1) + 1e-9)
        z = lambda v: (v - v.mean()) / (v.std() + 1e-9)
        sc = z(lowb) + 1.5 * z(nov)
        fase = int(np.argmax([sc[k::4].mean() for k in range(4)]))
    downbeats = beats[fase::4]
    ons = tiempo_de_cuadro(picos(env, hop_s), hop_s)
    # periodo real medido (mediana de intervalos)
    if len(beats) > 2:
        bpm_med = 60.0 / np.median(np.diff(beats))
    else:
        bpm_med = bpm
    return {"tempo": float(bpm_med), "tempo_ac": float(bpm), "beats": [round(float(x), 3) for x in beats],
            "downbeats": [round(float(x), 3) for x in downbeats], "onsets": [round(float(x), 3) for x in ons],
            "fuerza": [round(float(x), 3) for x in (fuerza / (fuerza.max() + 1e-9))] if len(fuerza) else [],
            "dur": len(y) / sr, "hop_s": hop_s}


if __name__ == "__main__":
    r = analizar(sys.argv[1])
    if "--json" in sys.argv:
        json.dump(r, open(sys.argv[sys.argv.index("--json") + 1], "w"))
    print(f"tempo {r['tempo']:.1f} bpm, {len(r['beats'])} golpes, {len(r['onsets'])} ataques, dur {r['dur']:.2f}s")
