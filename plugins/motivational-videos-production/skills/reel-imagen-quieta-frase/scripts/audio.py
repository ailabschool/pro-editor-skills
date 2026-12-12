"""Sonido generado por código (numpy, 48 kHz estéreo) + mezcla final con ffmpeg.

Capas (proyecto["audio"]):
  musica:   {"tipo": "pad"|"piano"|"campanas"|"ninguna"|"archivo", "archivo": ruta, "acordes": [...], "bpm": 60, "nivel_db": -18}
  ambiente: {"tipo": "hojas"|"agua"|"proyector"|"viento"|null, "nivel_db": -30}
  voz:      {"archivo": ruta o null, "nivel_db": -16, "duck_db": 8}   ← marcador: sin archivo no suena
  sfx:      [{"tipo": "golpe"|"susurro_aire"|"tic", "t": 2.8, "nivel_db": -20}]
  subida:   {"t": 2.8, "db": 6}   (la música sube al terminar la frase, como en F1-12)
Salida: wav sin normalizar; render.py la pasa por loudnorm a −14 LUFS / −1 dBTP (dos pasadas).
"""
import numpy as np, subprocess, json, wave, os
SR = 48000

NOTA = {n: i for i, n in enumerate(["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"])}
def hz(n):  # "A3", "F#4"
    name, oct_ = n[:-1], int(n[-1]); return 440.0*2**((NOTA[name] + 12*(oct_+1) - 69)/12)

ACORDES = {  # voicings suaves (triadas abiertas con séptima)
  "Fmaj7": ["F2","C3","A3","E4"], "Am7": ["A2","E3","G3","C4"], "Cmaj7": ["C3","G3","B3","E4"],
  "G6": ["G2","D3","B3","E4"], "Dm9": ["D3","A3","C4","E4"], "Em7": ["E2","B2","G3","D4"],
  "Bbmaj7": ["A#2","F3","A3","D4"], "Ebmaj7": ["D#3","A#3","D4","G4"],
}

def db(x): return 10**(x/20)

def _lp(x, a):  # filtro pasa-bajos de un polo, a = 0..1 (más bajo = más oscuro)
    y = np.empty_like(x); acc = 0.0
    # vectorizado por bloques con scipy si está, si no bucle simple en float64
    try:
        from scipy.signal import lfilter
        return lfilter([a], [1, a-1], x).astype(np.float32)
    except Exception:
        for i, v in enumerate(x): acc += a*(v-acc); y[i] = acc
        return y

def reverb(x, seg=2.2, mezcla=0.3, seed=0):
    rng = np.random.default_rng(seed); n = int(SR*seg)
    ir = rng.standard_normal(n).astype(np.float32)*np.exp(-np.linspace(0, 7, n)).astype(np.float32)
    ir = _lp(ir, 0.25); ir /= np.abs(ir).sum()**0.5*8
    from scipy.signal import fftconvolve
    wet = fftconvolve(x, ir)[:len(x)].astype(np.float32)
    return x*(1-mezcla) + wet*mezcla*3

def pad(dur, acordes=("Fmaj7","Am7","Cmaj7","G6"), seg_por_acorde=4.0, seed=1):
    t = np.arange(int(dur*SR))/SR; out = np.zeros_like(t, dtype=np.float32)
    rng = np.random.default_rng(seed)
    for k in range(int(np.ceil(dur/seg_por_acorde))+1):
        t0 = k*seg_por_acorde; ac = ACORDES[acordes[k % len(acordes)]]
        a = (t >= t0-1.0) & (t < t0+seg_por_acorde+1.5)
        if not a.any(): continue
        tt = t[a]-t0; env = np.clip((tt+1.0)/1.5, 0, 1)*np.clip((seg_por_acorde+1.5-tt)/1.5, 0, 1)
        for n in ac:
            f = hz(n)
            for det in (-0.12, 0.0, 0.11):
                out[a] += (np.sin(2*np.pi*f*(1+det/100)*tt + rng.uniform(0, 6)) +
                           0.25*np.sin(4*np.pi*f*tt))*env*0.05
    out *= 0.8 + 0.2*np.sin(2*np.pi*0.11*t)       # respiración lenta
    return reverb(_lp(out, 0.08), 3.0, 0.45)

def piano(dur, bpm=62, escala=("A3","C4","E4","G4","A4","C5","E5"), densidad=0.55, seed=2):
    t = np.arange(int(dur*SR))/SR; out = np.zeros_like(t, dtype=np.float32)
    rng = np.random.default_rng(seed); beat = 60/bpm; k = 0.0
    while k < dur:
        if rng.random() < densidad:
            f = hz(escala[rng.integers(len(escala))]); i0 = int(k*SR); n = min(len(t)-i0, int(SR*4))
            tt = np.arange(n)/SR; env = np.exp(-tt*1.6)*(1-np.exp(-tt*300))
            s = sum(np.sin(2*np.pi*f*h*tt)*(0.6**(h-1)) for h in (1, 2, 3, 4))
            out[i0:i0+n] += (s*env*0.12).astype(np.float32)
        k += beat*(0.5 if rng.random() < 0.25 else 1.0)
    return reverb(out, 2.5, 0.4)

def campanas(dur, escala=("C5","D5","E5","G5","A5","C6"), cada=0.9, seed=3):
    t = np.arange(int(dur*SR))/SR; out = np.zeros_like(t, dtype=np.float32); rng = np.random.default_rng(seed); k = 0.2
    while k < dur:
        f = hz(escala[rng.integers(len(escala))]); i0 = int(k*SR); n = min(len(t)-i0, int(SR*4))
        tt = np.arange(n)/SR; env = np.exp(-tt*1.1)
        s = sum(np.sin(2*np.pi*f*r*tt)*a for r, a in ((1, 1), (2.76, 0.4), (5.4, 0.2), (8.93, 0.08)))
        out[i0:i0+n] += (s*env*0.07*rng.uniform(0.5, 1)).astype(np.float32)
        k += cada*rng.uniform(0.4, 1.6)
    return reverb(out, 3.5, 0.5)

def ambiente(dur, tipo, seed=4):
    rng = np.random.default_rng(seed); n = int(dur*SR); t = np.arange(n)/SR
    w = rng.standard_normal(n).astype(np.float32)
    if tipo == "hojas":
        x = w - _lp(w, 0.05); x = _lp(x, 0.35)
        g = 0.4 + 0.6*np.clip(np.sin(2*np.pi*0.07*t)+0.5*np.sin(2*np.pi*0.19*t+1), 0, 1.5)/1.5
        return x*g*0.25
    if tipo == "agua":
        x = _lp(w, 0.03); g = 0.6 + 0.4*np.sin(2*np.pi*0.12*t)**2
        return x*g*1.2
    if tipo == "viento":
        return _lp(w, 0.01)*(0.5+0.5*np.sin(2*np.pi*0.05*t))*3
    if tipo == "proyector":       # traqueteo de 18 cuadros/s + siseo
        click = (np.sin(2*np.pi*18*t) > 0.97).astype(np.float32)*0.5
        click = np.convolve(click, np.exp(-np.arange(200)/30), "same").astype(np.float32)
        return (click*w*0.4 + (w - _lp(w, 0.2))*0.05)
    return np.zeros(n, np.float32)

def sfx(tipo, seed=5):
    rng = np.random.default_rng(seed)
    if tipo == "golpe":        # bombo grave suave para el remate
        tt = np.arange(int(SR*1.5))/SR; f = 55*np.exp(-tt*3)+38
        return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*3.5)*0.9).astype(np.float32)
    if tipo == "susurro_aire":  # soplo para entrada de texto/corte
        n = int(SR*0.9); w = rng.standard_normal(n).astype(np.float32); env = np.sin(np.linspace(0, np.pi, n))**2
        return _lp(w - _lp(w, 0.02), 0.3)*env*0.5
    if tipo == "tic":
        n = int(SR*0.05); return (rng.standard_normal(n)*np.exp(-np.arange(n)/200)).astype(np.float32)*0.3
    return np.zeros(1, np.float32)

def leer_wav(path, dur):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-t", str(dur), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).copy(); out = np.zeros(int(dur*SR), np.float32); out[:len(x)] = x[:len(out)]
    return out

def rms_env(x, win=0.3):
    k = int(SR*win); e = np.sqrt(np.convolve(x**2, np.ones(k)/k, "same") + 1e-9); return e

def mezclar(cfg, dur, salida):
    n = int(dur*SR); mix = np.zeros(n, np.float32)
    m = cfg.get("musica", {"tipo": "pad"}); tipo = m.get("tipo", "pad")
    if tipo == "pad": mus = pad(dur, m.get("acordes", ("Fmaj7","Am7","Cmaj7","G6")), m.get("seg_por_acorde", 4.0))
    elif tipo == "piano": mus = piano(dur, m.get("bpm", 62)) + pad(dur)*0.5
    elif tipo == "campanas": mus = campanas(dur) + pad(dur)*0.35
    elif tipo == "archivo": mus = leer_wav(m["archivo"], dur)
    else: mus = np.zeros(n, np.float32)
    mus = mus[:n] / (np.abs(mus).max()+1e-6) * db(m.get("nivel_db", -6))
    sub = cfg.get("subida")
    if sub:  # la música entra más fuerte tras la frase
        g = np.ones(n, np.float32); i = int(sub["t"]*SR); r = int(0.4*SR)
        g[:i] = db(-sub["db"]); g[i:i+r] = np.linspace(db(-sub["db"]), 1, len(g[i:i+r])); mus *= g
    voz = None; vcfg = cfg.get("voz") or {}
    if vcfg.get("archivo") and os.path.exists(vcfg["archivo"]):
        voz = leer_wav(vcfg["archivo"], dur); voz = voz/(np.abs(voz).max()+1e-6)*db(vcfg.get("nivel_db", -3))
        e = rms_env(voz); duck = np.clip(e/ (e.max()+1e-9)*4, 0, 1)
        mus *= (1 - duck*(1-db(-vcfg.get("duck_db", 8))))   # ducking por la voz
    mix += mus
    a = cfg.get("ambiente") or {}
    if a.get("tipo"):
        amb = ambiente(dur, a["tipo"]); amb = amb/(np.abs(amb).max()+1e-6)*db(a.get("nivel_db", -20)); mix += amb
    for s in cfg.get("sfx", []):
        x = sfx(s["tipo"]); x = x/(np.abs(x).max()+1e-6)*db(s.get("nivel_db", -12)); i = int(s["t"]*SR)
        mix[i:i+len(x)] += x[:max(0, n-i)]
    if voz is not None: mix += voz
    # fundidos de cortesía
    f = int(0.05*SR); mix[:f] *= np.linspace(0, 1, f); fo = int(cfg.get("fade_out", 1.2)*SR); mix[-fo:] *= np.linspace(1, 0, fo)**1.5
    st = np.stack([mix, mix], 1)
    st[:, 0] = mix*0.98 + np.roll(mix, 240)*0.02; st[:, 1] = mix*0.98 + np.roll(mix, 480)*0.02   # leve anchura
    st = np.clip(st/ (np.abs(st).max()+1e-6)*0.7, -1, 1)
    with wave.open(salida, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
    return salida

def loudnorm(entrada, salida, I=-14, TP=-1, LRA=11):
    """Dos pasadas de loudnorm → wav 48 kHz."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", entrada, "-af", f"loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
    j = json.loads(r[r.rfind("{"):r.rfind("}")+1])
    af = (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={j['input_i']}:measured_TP={j['input_tp']}:"
          f"measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", entrada, "-af", af + ",alimiter=limit=0.89:level=false", "-ar", str(SR), salida], check=True)
    return salida
