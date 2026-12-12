#!/usr/bin/env python3
"""Exporta las tarjetas de un guion.json a SRT. Uso: exportar_srt.py guion.json salida.srt"""
import json, re, sys


def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


g = json.load(open(sys.argv[1], encoding="utf-8"))
out = []
for i, c in enumerate(sorted(g["tarjetas"], key=lambda c: c["inicio"]), 1):
    txt = re.sub(r"\[[A-ZÁÉÍÓÚÑ ]+[0-9.]*\]", "", c.get("texto", "")).strip()
    if txt:
        out.append(f"{len(out)+1}\n{ts(c['inicio'])} --> {ts(c['fin'])}\n{txt}\n")
open(sys.argv[2], "w", encoding="utf-8").write("\n".join(out))
print(f"{len(out)} tarjetas → {sys.argv[2]}")
