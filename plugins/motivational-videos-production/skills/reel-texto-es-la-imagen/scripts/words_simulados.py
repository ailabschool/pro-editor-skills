#!/usr/bin/env python3
"""Genera un words.json (formato words@1) con tiempos por palabra simulados, para maquetar y
probar la sincronía antes de tener la locución real. Cuando llegue la voz, se reemplaza por el
words.json de transcribir.py y el render se ajusta solo.

Uso:
  python words_simulados.py guion.txt -o words.json [--ppm 150] [--inicio 0.4] [--bpm 100 --sub 2]
  (guion.txt: texto plano; las marcas {estilo}, *clave* y / se ignoran)
Reglas: duración de cada palabra según sílabas aproximadas; pausa larga tras . ? ! y corta tras , ;
Con --bpm, cada inicio se cuantiza a la rejilla del tempo (texto que cae a tempo con la música).
"""
import argparse, json, re


def silabas(w):
    return max(1, len(re.findall(r"[aeiouáéíóúüy]+", w.lower())))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guion"); ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--ppm", type=float, default=150, help="palabras por minuto de referencia")
    ap.add_argument("--inicio", type=float, default=0.4)
    ap.add_argument("--pausa_punto", type=float, default=0.55); ap.add_argument("--pausa_coma", type=float, default=0.22)
    ap.add_argument("--bpm", type=float, default=0); ap.add_argument("--sub", type=int, default=2)
    a = ap.parse_args()
    txt = open(a.guion).read()
    txt = re.sub(r"\{[^}]+\}|\*|(?<=\s)/(?=\s)", " ", txt)
    palabras = txt.split()
    seg_sil = 60.0 / a.ppm / 1.9   # ~1.9 sílabas por palabra en español
    t = a.inicio
    out = []
    grid = 60.0 / a.bpm / a.sub if a.bpm else 0
    for w in palabras:
        if grid:
            t = round(t / grid) * grid
        d = max(0.14, silabas(w) * seg_sil)
        out.append({"w": w, "start": round(t, 3), "end": round(t + d, 3), "p": 1.0})
        t += d
        if re.search(r"[.?!…]$", w):
            t += a.pausa_punto
        elif re.search(r"[,;:]$", w):
            t += a.pausa_coma
    json.dump({"schema": "words@1", "language": "es", "note": "tiempos simulados (words_simulados.py), reemplazar por la transcripción de la voz real",
               "words": out}, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(f"{len(out)} palabras, fin {t:.2f}s -> {a.out}")


if __name__ == "__main__":
    main()
