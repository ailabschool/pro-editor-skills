#!/usr/bin/env python3
"""De una voz grabada al `palabras.json` que usan las skills de subtítulo: [{"w": palabra, "s": inicio, "e": fin}] en segundos.

  python3 kit/palabras.py voz.mp3 -o palabras.json                      # transcribe con faster-whisper
  python3 kit/palabras.py voz.mp3 -o palabras.json --guion guion.txt    # y corrige la ortografía con tu guion
  python3 kit/palabras.py voz.mp3 -o palabras.json --guion guion.txt --sin-modelo   # sin modelo: reparte el guion por las pausas (aproximado)
  python3 kit/palabras.py --revisar palabras.json [--audio voz.mp3]     # valida y repara un palabras.json que ya tienes

El reconocimiento escribe lo que oye: nombres, siglas y marcas suelen salir mal («ia», «chat gepeté»). Pasa siempre
tu guion: las palabras quedan escritas como tú las escribiste y solo los tiempos vienen de la voz.
"""
import os, sys, re, json, argparse, subprocess, shutil, difflib, unicodedata


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in w if unicodedata.category(c) != "Mn" or c == "\u0303"))

def duracion(audio):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio], capture_output=True, text=True)
    return float(r.stdout.strip() or 0)

def palabras_guion(ruta):
    t = open(ruta, encoding="utf-8").read() if os.path.exists(ruta) else ruta
    t = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", t)                      # acotaciones entre corchetes o paréntesis no se dicen
    return [w for w in t.split() if norm(w)]


def transcribir(audio, idioma, modelo):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        raise SystemExit("Falta faster-whisper: `pip install faster-whisper` (la primera vez baja el modelo, necesita internet).\n"
                         "Sin instalarlo puedes usar: --guion guion.txt --sin-modelo (reparte tu guion por las pausas de la voz; es menos preciso).")
    try:
        m = WhisperModel(modelo, device="cpu", compute_type="int8")
    except Exception as x:
        raise SystemExit(f"No pude cargar el modelo «{modelo}»: {str(x).splitlines()[0][:160]}\n"
                         "  La primera vez se descarga de Hugging Face: revisa tu conexión y vuelve a intentar en un minuto (a veces limita por IP).\n"
                         "  También puedes bajar la carpeta del modelo a mano y pasarla: --modelo ruta/a/faster-whisper-small")
    import numpy as np                                       # el audio lo decodifica ffmpeg: no depende de la versión de PyAV
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.float32)
    seg, _ = m.transcribe(audio, language=idioma, word_timestamps=True, vad_filter=True, condition_on_previous_text=False)
    out = []
    for s in seg:
        for w in s.words or []:
            t = w.word.strip()
            if norm(t):
                out.append({"w": t, "s": round(float(w.start), 3), "e": round(float(w.end), 3)})
            elif out and t:                                          # signo suelto: se pega a la palabra anterior
                out[-1]["w"] += t
    return out


def con_guion(oidas, guion):
    """Conserva los tiempos de lo oído y la escritura del guion. Devuelve (palabras, cuántas se estimaron, diferencias)."""
    a, b = [norm(x["w"]) for x in oidas], [norm(x) for x in guion]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    out, estimadas, difs = [None] * len(guion), 0, []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(j2 - j1):
                out[j1 + k] = {"w": guion[j1 + k], "s": oidas[i1 + k]["s"], "e": oidas[i1 + k]["e"]}
        else:
            if j2 > j1:
                if i2 > i1:
                    t0, t1 = oidas[i1]["s"], oidas[i2 - 1]["e"]      # tramo oído distinto: su tiempo se reparte entre las del guion
                else:
                    t0 = oidas[i1 - 1]["e"] if i1 > 0 else 0.0       # el guion tiene palabras que no se oyeron: caben en el hueco
                    t1 = oidas[i1]["s"] if i1 < len(oidas) else t0 + 0.3 * (j2 - j1)
                    if t1 - t0 < 0.08 * (j2 - j1):
                        t1 = t0 + 0.08 * (j2 - j1)
                pesos = [max(2, len(norm(guion[j]))) for j in range(j1, j2)]
                tot, t = sum(pesos), t0
                for j, p in zip(range(j1, j2), pesos):
                    d = (t1 - t0) * p / tot
                    out[j] = {"w": guion[j], "s": round(t, 3), "e": round(t + d, 3)}; t += d
                estimadas += j2 - j1
            difs.append((" ".join(x["w"] for x in oidas[i1:i2]) or "—", " ".join(guion[j1:j2]) or "—", oidas[min(i1, len(oidas) - 1)]["s"] if oidas else 0))
    return out, estimadas, difs


def por_pausas(audio, guion):
    """Sin modelo: detecta los tramos con voz y reparte las palabras según su largo. Sirve de arranque, no de sincronía fina."""
    dur = duracion(audio)
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", audio, "-af", "silencedetect=noise=-34dB:d=0.28", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    ini = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", err)]
    fin = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", err)]
    tramos, t = [], 0.0
    for k, s in enumerate(ini):
        if s - t > 0.12: tramos.append((max(0.0, t), s))
        t = fin[k] if k < len(fin) else dur
    if dur - t > 0.12: tramos.append((t, dur))
    if not tramos: tramos = [(0.0, dur)]
    pesos = [max(2, len(norm(w))) + (3 if re.search(r"[.!?…:;,]$", w) else 0) for w in guion]
    habla = sum(b - a for a, b in tramos)
    out, k, usado = [], 0, 0.0
    a, b = tramos[0]
    for w, p in zip(guion, pesos):
        d = habla * p / sum(pesos)
        while usado + d > (b - a) + 1e-6 and k < len(tramos) - 1 and (b - a) - usado < d * 0.5:
            k += 1; a, b = tramos[k]; usado = 0.0                    # la palabra no cabe: empieza en el siguiente tramo con voz
        s = a + usado; e = min(b, s + d) if k < len(tramos) - 1 else min(dur, s + d)
        out.append({"w": w, "s": round(s, 3), "e": round(max(e, s + 0.06), 3)}); usado += d
    return out, tramos


def reparar(P, dur=None):
    """Orden, solapes y duraciones imposibles. Devuelve (palabras, lista de arreglos hechos)."""
    arreglos = []
    P = [dict(w=str(p["w"]).strip(), s=float(p["s"]), e=float(p["e"])) for p in P if str(p.get("w", "")).strip()]
    if any(P[i]["s"] > P[i + 1]["s"] for i in range(len(P) - 1)):
        P.sort(key=lambda p: p["s"]); arreglos.append("estaban fuera de orden")
    n_sol = n_cort = 0
    for i, p in enumerate(P):
        if p["e"] <= p["s"] + 0.04:
            p["e"] = p["s"] + 0.08; n_cort += 1
        if i + 1 < len(P) and p["e"] > P[i + 1]["s"]:
            p["e"] = max(p["s"] + 0.04, P[i + 1]["s"]); n_sol += 1
            if P[i + 1]["s"] < p["e"]: P[i + 1]["s"] = p["e"]
    if n_cort: arreglos.append(f"{n_cort} palabra(s) duraban cero")
    if n_sol: arreglos.append(f"{n_sol} se encimaban con la siguiente")
    if dur and P and P[-1]["e"] > dur + 0.25:
        arreglos.append(f"la última palabra termina en {P[-1]['e']:.2f} s y el audio dura {dur:.2f} s: ¿es de otra toma?")
    for p in P:
        p["s"], p["e"] = round(p["s"], 3), round(p["e"], 3)
    return P, arreglos


def resumen(P, dur=None):
    if not P:
        print("  no hay palabras"); return
    total = P[-1]["e"] - P[0]["s"]
    frases, act = [], [P[0]]
    for a, b in zip(P, P[1:]):
        if b["s"] - a["e"] >= 0.4 or re.search(r"[.!?…]$", a["w"]):
            frases.append(act); act = []
        act.append(b)
    frases.append(act)
    print(f"  {len(P)} palabras en {total:.1f} s ({len(P) / max(total, 0.1) * 60:.0f} por minuto), {len(frases)} frases" + (f"; el audio dura {dur:.1f} s" if dur else ""))
    for f in frases[:6]:
        print(f"  {f[0]['s']:6.2f}–{f[-1]['e']:6.2f}  " + " ".join(p["w"] for p in f)[:90])
    if len(frases) > 6: print(f"  … y {len(frases) - 6} frases más")
    largas = [p for p in P if p["e"] - p["s"] > 1.6]
    if largas:
        print("  ojo: palabras de más de 1.6 s (suele ser un silencio pegado): " + ", ".join(f"«{p['w']}» en {p['s']:.1f} s" for p in largas[:5]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio", nargs="?"); ap.add_argument("-o", "--salida")
    ap.add_argument("--guion", help="archivo de texto (o el texto mismo) con lo que dice la voz")
    ap.add_argument("--sin-modelo", action="store_true"); ap.add_argument("--revisar")
    ap.add_argument("--audio", dest="audio2"); ap.add_argument("--idioma", default="es"); ap.add_argument("--modelo", default="small")
    a = ap.parse_args()
    if a.revisar:
        dur = duracion(a.audio2) if a.audio2 else None
        P, arr = reparar(json.load(open(a.revisar, encoding="utf-8")), dur)
        print("Revisión de", a.revisar); resumen(P, dur)
        print("  arreglos: " + ("; ".join(arr) if arr else "ninguno, está bien formado"))
        if a.salida or arr:
            json.dump(P, open(a.salida or a.revisar, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            print("  escrito", a.salida or a.revisar)
        return
    if not a.audio or not os.path.exists(a.audio):
        raise SystemExit("Pasa el archivo de voz (mp3, wav, m4a o el propio video).")
    if not shutil.which("ffmpeg"):
        raise SystemExit("Falta ffmpeg en el PATH.")
    dur = duracion(a.audio)
    guion = palabras_guion(a.guion) if a.guion else None
    if a.sin_modelo:
        if not guion:
            raise SystemExit("--sin-modelo necesita --guion: sin reconocimiento solo puedo repartir un texto que tú me des.")
        P, tramos = por_pausas(a.audio, guion)
        print(f"Sin modelo: {len(guion)} palabras repartidas en {len(tramos)} tramos con voz. Los tiempos son ESTIMADOS")
        print("  (en una lectura de prueba se desviaron 0.2 s de mediana, 0.5 s una de cada diez y hasta 1 s):")
        print("  bien para subtítulo por frase; para palabra por palabra o texto al golpe usa faster-whisper.")
    else:
        P = transcribir(a.audio, a.idioma, a.modelo)
        print(f"Reconocidas {len(P)} palabras.")
        if guion:
            P, est, difs = con_guion(P, guion)
            print(f"Con tu guion: {len(guion)} palabras; {est} con tiempo estimado por no coincidir con lo oído.")
            for o, g, t in difs[:8]:
                print(f"  {t:6.2f} s  oí «{o}»  →  guion «{g}»")
            if est > len(guion) * 0.25:
                print("  ojo: más de una cuarta parte no coincide. ¿Es el guion de esta toma? Revisa antes de editar.")
        else:
            print("  sin --guion: revisa nombres, siglas y marcas a mano; el reconocimiento los escribe como suenan.")
    P, arr = reparar(P, dur)
    resumen(P, dur)
    if arr: print("  arreglos: " + "; ".join(arr))
    sal = a.salida or os.path.splitext(a.audio)[0] + ".palabras.json"
    json.dump(P, open(sal, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("escrito", sal)


if __name__ == "__main__":
    main()
