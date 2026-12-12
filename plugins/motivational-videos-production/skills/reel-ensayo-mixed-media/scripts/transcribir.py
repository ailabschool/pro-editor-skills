#!/usr/bin/env python3
"""Transcribe una locución y escribe words.json (formato words@1) con tiempos por palabra.

Uso:  python transcribir.py voz.wav -o words.json [--modelo small] [--idioma es]
Requiere faster-whisper (pip install faster-whisper). Corre en CPU.
Revisa el resultado: si la transcripción cambió una palabra, el alineador del motor la tolera
(busca hasta 4 palabras adelante e interpola), pero conviene corregirla a mano en el JSON.
"""
import argparse, json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--modelo", default="small"); ap.add_argument("--idioma", default="es")
    a = ap.parse_args()
    from faster_whisper import WhisperModel
    m = WhisperModel(a.modelo, device="cpu", compute_type="int8")
    # se decodifica con ffmpeg a 16 kHz mono y se pasa como arreglo (evita incompatibilidades de PyAV)
    import subprocess, numpy as np
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.audio, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    segs, info = m.transcribe(audio, language=a.idioma, word_timestamps=True, vad_filter=True)
    words = []
    for s in segs:
        for w in (s.words or []):
            words.append({"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2), "p": round(w.probability, 2)})
    json.dump({"schema": "words@1", "language": info.language, "words": words}, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(f"{len(words)} palabras -> {a.out}")


if __name__ == "__main__":
    main()
