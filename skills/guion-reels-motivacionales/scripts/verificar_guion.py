#!/usr/bin/env python3
"""Verifica un guion.json de reel motivacional contra las reglas de la skill.

Uso: python3 verificar_guion.py guion.json [--wps 3.0]
Sale con código 1 si hay errores (las advertencias no fallan).
"""
import json, re, sys, argparse

ROLES = ["gancho", "confirmacion", "tropiezo", "climax", "resolucion"]
PROHIBIDO_GANCHO = [r"\bhola\b", r"en este video", r"\bbienvenid", r"\bhoy les\b", r"\bsoy\b .* y\b"]
MARCADOR = re.compile(r"\[[^\]]*\]")


def palabras(t):
    t = re.sub(r"\[[A-ZÁÉÍÓÚÑ ]+[0-9.]*\]", "", t or "")  # quita marcas de sonido
    return len([w for w in re.split(r"\s+", t.strip()) if re.search(r"\w", w)])  # ignora "·", "—", etc.


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("guion")
    ap.add_argument("--wps", type=float, default=None, help="palabras/s; por defecto 3.0 sin voz, 2.6 con voz")
    ap.add_argument("--marca", default="", help="nombre de marca que no debe salir en el gancho")
    a = ap.parse_args()
    g = json.load(open(a.guion, encoding="utf-8"))
    err, warn = [], []
    dur = float(g.get("duracion_s", 0))
    tarjetas = sorted(g.get("tarjetas", []), key=lambda c: c["inicio"])
    con_voz = bool(g.get("con_voz"))
    per_word = 1.0 / (a.wps or (2.6 if con_voz else 3.0))

    # ficha
    f = g.get("ficha", {})
    for k in ["para_quien", "momento_identificable", "se_lo_mandaria_a", "promesa_gancho", "pago"]:
        v = (f.get(k) or "").strip()
        if not v or MARCADOR.fullmatch(v):
            err.append(f"ficha.{k} vacío o sin rellenar")
    stm = (f.get("se_lo_mandaria_a") or "").lower()
    if any(x in stm for x in ["todos", "todo el mundo", "cualquiera"]):
        err.append("ficha.se_lo_mandaria_a es genérico: nombra una persona y un mensaje")

    if not tarjetas:
        err.append("no hay tarjetas"); return report(err, warn)

    # gancho
    t0 = tarjetas[0]
    if t0["inicio"] > 0.5:
        err.append(f"la primera palabra entra en {t0['inicio']} s (máx. 0.5 s)")
    gan = [c for c in tarjetas if "gancho" in (c.get("rol") or "")]
    gtxt = " ".join(c.get("texto", "") for c in gan if c["inicio"] < 3.0)
    if palabras(gtxt) > 7:
        err.append(f"gancho con {palabras(gtxt)} palabras en 0-3 s (máx. 7)")
    for p in PROHIBIDO_GANCHO:
        if re.search(p, gtxt.lower()):
            err.append(f"gancho con fórmula prohibida: '{p}'")
    if a.marca and a.marca.lower() in gtxt.lower():
        err.append("la marca aparece en el gancho")

    # roles
    roles = {r.strip() for c in tarjetas for r in re.split(r"[+/]", c.get("rol") or "")}
    faltan = [r for r in ROLES if r not in roles]
    if faltan:
        (warn if dur <= 10 else err).append(f"faltan roles: {', '.join(faltan)}" + (" (aceptable si están dentro de la frase)" if dur <= 10 else ""))

    # reenganche
    limite = 25.0 if dur > 40 else 0.6 * dur
    re_t = [c["inicio"] for c in tarjetas if c.get("reenganche") or "tropiezo" in (c.get("rol") or "")]
    if not re_t:
        err.append("no hay reenganche marcado (reenganche: true o rol tropiezo)")
    elif min(re_t) > limite:
        err.append(f"primer reenganche en {min(re_t)} s; debe ser antes de {limite:.1f} s")
    if dur > 40:
        pts = sorted(re_t)
        huecos = [b - a_ for a_, b in zip([0] + pts, pts + [dur])]
        if max(huecos) > 22:
            warn.append(f"hay un tramo de {max(huecos):.0f} s sin reenganche (ideal cada 15-20 s)")

    # legibilidad
    for c in tarjetas:
        c["texto"] = c.get("texto") or ""
    for i, c in enumerate(tarjetas, 1):
        n = palabras(c.get("texto", ""))
        d = c["fin"] - c["inicio"]
        need = 0.4 + per_word * n if n else 0
        if n == 1 and len(c["texto"].strip(" .!¡¿?")) <= 7:
            need = 0.5  # palabra-golpe al beat (F8, F2): mínimo 0.5 s
        if MARCADOR.search(c.get("texto", "")) and not re.fullmatch(r"(\[[A-ZÁÉÍÓÚÑ ]+[0-9.]*\]\s*)*", c.get("texto", "")):
            warn.append(f"tarjeta {i}: tiene [corchetes] sin rellenar")
        if n > 12:
            err.append(f"tarjeta {i}: {n} palabras (máx. 12, pártela)")
        if n and d + 1e-6 < need and not con_voz:
            err.append(f"tarjeta {i}: {n} palabras en {d:.2f} s (mín. {need:.2f} s)")
        if c["fin"] > dur + 0.01:
            err.append(f"tarjeta {i}: termina después de la duración total")
    last = tarjetas[-1]
    n = palabras(last.get("texto", ""))
    if n and (last["fin"] - last["inicio"]) < 0.4 + per_word * n + 0.5 and not con_voz:
        warn.append("la tarjeta final no se queda 0.5 s extra para leerse/capturarse")
    return report(err, warn)


def report(err, warn):
    for w in warn: print("AVISO:", w)
    for e in err: print("ERROR:", e)
    print("OK" if not err else f"{len(err)} error(es)")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
