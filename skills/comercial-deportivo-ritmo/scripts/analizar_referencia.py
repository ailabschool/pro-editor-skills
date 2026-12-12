#!/usr/bin/env python3
"""Analisis cuadro a cuadro para comerciales de ritmo.
Uso: analizar_referencia.py video.mp4 outdir
Saca por cuadro: luma media, diferencia con el cuadro anterior (baja res), diff de histograma,
y propone cortes robustos a destellos (un destello = luma sube/baja y vuelve a la misma imagen).
Tambien onsets de audio (librosa) y tempo.
"""
import sys, os, json, subprocess
import numpy as np, cv2

v, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
cap = cv2.VideoCapture(v)
fps = cap.get(cv2.CAP_PROP_FPS)
L, D, H, frames = [], [], [], []
prev = None; prevh = None
while True:
    ok, f = cap.read()
    if not ok:
        break
    if os.environ.get('CROP'):
        y0, y1 = map(int, os.environ['CROP'].split(':')); f = f[y0:y1]
    g = cv2.cvtColor(cv2.resize(f, (48, 48), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
    hsv = cv2.cvtColor(cv2.resize(f, (96, 96)), cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([hsv], [0, 1, 2], None, [8, 4, 4], [0, 180, 0, 256, 0, 256]).flatten()
    h = h / (h.sum() + 1e-6)
    L.append(float(g.mean()))
    # diff normalizada por luma (para no confundir cambios de exposicion)
    if prev is None:
        D.append(0.0); H.append(0.0)
    else:
        a = (g - g.mean()) / (g.std() + 5); b = (prev - prev.mean()) / (prev.std() + 5)
        D.append(float(np.abs(a - b).mean()))
        H.append(float(0.5 * np.abs(h - prevh).sum()))
    frames.append(g)
    prev, prevh = g, h
n = len(L)
L = np.array(L); D = np.array(D); H = np.array(H)
# candidato a corte: diff estructural alta
thr = max(0.55, np.percentile(D, 75) * 2.2)
cand = [i for i in range(1, n) if D[i] > thr and D[i] >= D[max(0, i - 1)] and (i + 1 >= n or D[i] >= D[i + 1])]
# eventos de destello: luma salta > 35 respecto a vecinos y vuelve en <=3 cuadros
flashes = []
for i in range(1, n - 1):
    base = min(L[max(0, i - 2)], L[min(n - 1, i + 2)]) if i + 2 < n else L[i - 1]
    if L[i] - max(L[i - 1], L[min(n - 1, i + 1)] if False else L[i - 1]) > 35 or (L[i] > 200 and L[i - 1] < 150):
        flashes.append(i)
# inversion: correlacion negativa con el cuadro anterior
inv = []
for i in range(1, n):
    a = frames[i] - frames[i].mean(); b = frames[i - 1] - frames[i - 1].mean()
    c = float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-6))
    if c < -0.4:
        inv.append(i)
# corte real: la imagen despues del evento no se parece a la de antes (compara i-1 con i+k, k=1..4)
def sim(i, j):
    a = frames[i] - frames[i].mean(); b = frames[j] - frames[j].mean()
    return float((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-6))
cuts = []
for i in cand:
    after = min(n - 1, i + 3)
    s = sim(i - 1, after)
    cuts.append({"frame": i, "t": round(i / fps, 3), "diff": round(D[i], 2), "sim_prev_vs_+3": round(s, 2),
                 "luma_prev": round(L[i - 1], 1), "luma": round(L[i], 1)})
res = {"fps": fps, "n_frames": n, "dur": round(n / fps, 3), "thr": round(thr, 2),
       "cuts": cuts, "flash_frames": flashes, "inverted_frames": inv,
       "luma_mean": round(float(L.mean()), 1)}
# audio
try:
    import librosa
    wav = os.path.join(out, "a.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", v, "-vn", "-ac", "1", "-ar", "22050", wav])
    y, sr = librosa.load(wav, sr=22050)
    oenv = librosa.onset.onset_strength(y=y, sr=sr)
    # tempo por autocorrelacion (beat_track de librosa da segfault en esta maquina)
    hop = 512; fr = sr / hop
    o = oenv - oenv.mean(); ac = np.correlate(o, o, 'full')[len(o) - 1:]
    lags = np.arange(len(ac)); bpm = 60 * fr / np.maximum(lags, 1)
    m = (bpm > 70) & (bpm < 180)
    tempo = float(bpm[m][np.argmax(ac[m])]) if m.any() else 0.0
    beats = []
    # picos fuertes: maximos locales > percentil 95 separados >= 80 ms
    thrp = np.percentile(oenv, 95); on = []; st = []
    w = max(1, int(0.08 * fr))
    for k in range(1, len(oenv) - 1):
        if oenv[k] > thrp and oenv[k] == oenv[max(0, k - w):k + w + 1].max():
            on.append(k / fr); st.append(oenv[k])
    on = np.array(on); st = np.array(st)
    strong = [round(float(t), 3) for t in on]
    rms = librosa.feature.rms(y=y, hop_length=int(sr * 0.1))[0]
    res["audio"] = {"tempo": float(np.atleast_1d(tempo)[0]), "onset_strength_rel": [round(float(x / oenv.max()), 2) for x in st],
                    "strong_onsets": strong, "rms_db_0.1s": [round(float(20 * np.log10(r + 1e-6)), 1) for r in rms]}
    # silencios (> 0.3 s por debajo de -45 dB)
    db = np.array(res["audio"]["rms_db_0.1s"]); sil = []; s0 = None
    for k, x in enumerate(db):
        if x < -45 and s0 is None: s0 = k
        if x >= -45 and s0 is not None:
            if k - s0 >= 3: sil.append([round(s0 * 0.1, 1), round(k * 0.1, 1)])
            s0 = None
    res["audio"]["silencios"] = sil
    os.remove(wav)
except Exception as e:
    res["audio_error"] = str(e)
json.dump(res, open(os.path.join(out, "analysis.json"), "w"), indent=1)
np.save(os.path.join(out, "luma.npy"), L); np.save(os.path.join(out, "diff.npy"), D)
print(os.path.basename(out), "frames", n, "fps", round(fps, 2), "cand cuts", len(cuts), "flashes", len(flashes), "inv", len(inv),
      "tempo", res.get("audio", {}).get("tempo"))
