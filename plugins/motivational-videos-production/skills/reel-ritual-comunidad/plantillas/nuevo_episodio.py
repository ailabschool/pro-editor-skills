#!/usr/bin/env python3
"""Arma el episodio de la semana a partir de lo FIJO de la serie (serie.json) y lo que CAMBIA (frase).

Uso:
  python3 nuevo_episodio.py serie.json --frase "lo que miras allá arriba también está aquí dentro" \
      --clave "aquí dentro" --tarjetas "lo que miras|allá arriba…|también está|aquí dentro." [--fecha 2026-12-15]

- Lleva el registro en serie.csv (junto a serie.json): número, fecha, frase, palabra clave, semilla.
- El número sube solo; la semilla = número (la nebulosa cambia un poco cada semana, la figura no).
- Tarjetas: separa con "|". Si das 4 partes, se agrupan de dos en dos en 2 tarjetas + remate; si das 3, una por golpe.
  La ÚLTIMA tarjeta siempre es el remate: más grande y en el color de acento, entra 0.2 s antes de la revelación.
Escribe episodio_NNN.json en la carpeta de serie.json.
"""
import argparse, csv, datetime, json, os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("serie")
    ap.add_argument("--frase", required=True)
    ap.add_argument("--clave", required=True)
    ap.add_argument("--tarjetas", default="")
    ap.add_argument("--fecha", default=datetime.date.today().isoformat())
    ap.add_argument("--formato", default="", help="9:16 | 16:9 para este episodio (por defecto el W/H de serie.json)")
    a = ap.parse_args()
    serie = json.load(open(a.serie))
    carpeta = os.path.dirname(os.path.abspath(a.serie))
    reg = os.path.join(carpeta, "serie.csv")
    filas = list(csv.DictReader(open(reg))) if os.path.exists(reg) else []
    numero = (max(int(f["numero"]) for f in filas) + 1) if filas else serie.get("primer_numero", 1)
    for f in filas:
        if f["frase"].strip().lower() == a.frase.strip().lower():
            raise SystemExit(f"Esa frase ya salió en el N.º {f['numero']} ({f['fecha']}). El ritual no repite frases.")
    if a.clave.lower() not in a.frase.lower():
        raise SystemExit("La palabra clave tiene que estar dentro de la frase (se enciende dentro de la figura).")
    partes = [p.strip() for p in a.tarjetas.split("|") if p.strip()] or [a.frase]
    if len(partes) == 4:
        partes = [partes[0] + "\n" + partes[1], partes[2], partes[3]]
    D = serie.get("duracion", 15.0)
    T = serie.get("tiempos", {"condensa": [0.0, 2.6], "revela": 9.6, "pie": 12.5})
    rev = T["revela"]
    tarjetas = []
    if len(partes) == 1:
        tarjetas = [{"texto": partes[0], "t0": 1.0, "t1": D, "tam": 0.036}]
    else:
        previas = partes[:-1]
        tramo = (rev - 0.2 - 1.0) / len(previas)
        for k, p in enumerate(previas):
            t0 = 1.0 + k * tramo
            tarjetas.append({"texto": p, "t0": round(t0, 2), "t1": round(t0 + tramo - 0.3, 2), "tam": 0.036})
        tarjetas.append({"texto": partes[-1], "t0": round(rev - 0.2, 2), "t1": D, "tam": 0.044,
                         "color": serie.get("color_remate", "#FFE7A3")})
    ep = {k: v for k, v in serie.items() if k not in ("primer_numero", "color_remate", "_nota")}
    ep.update({"numero": numero, "semilla": numero, "fecha": a.fecha, "frase": a.frase,
               "palabra_clave": a.clave, "tarjetas": tarjetas, "tiempos": T})
    if a.formato:
        ep["formato"] = a.formato
    # el motivo sonoro suena al inicio y en la revelación, siempre con las mismas notas
    if "audio" in ep and "motivo" in ep["audio"]:
        ep["audio"]["motivo"]["t"] = [0.2, rev - 0.2]
        ep["audio"].setdefault("eventos", [])
        ep["audio"]["eventos"] = [e for e in ep["audio"]["eventos"] if e.get("tipo") != "campana"] + \
                                 [{"t": rev - 0.2, "tipo": "campana", "db": -13}]
    out = os.path.join(carpeta, f"episodio_{numero:03d}.json")
    json.dump(ep, open(out, "w"), ensure_ascii=False, indent=1)
    nuevo = not os.path.exists(reg)
    with open(reg, "a", newline="") as fh:
        w = csv.writer(fh)
        if nuevo:
            w.writerow(["numero", "fecha", "frase", "palabra_clave", "semilla", "archivo"])
        w.writerow([numero, a.fecha, a.frase, a.clave, numero, os.path.basename(out)])
    print(out)


if __name__ == "__main__":
    main()
