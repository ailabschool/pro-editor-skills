#!/usr/bin/env python3
"""retrato.py: revisa el montaje de un retrato de personaje antes de renderizar.

  python3 kit/retrato.py examples/personajes_retrato/edl_916.json

Lee el EDL y avisa de lo que suele fallar en esta clase de video: gancho sin cambio antes del segundo 3, textos que se van
antes de leerse, piezas de una sola vez repetidas, dos piezas iguales seguidas, ninguna toma limpia y firma sin silencio.
No juzga el guion ni el encuadre: eso se mira en movimiento. Termina con código 1 si hay una FALLA."""
import json, re, sys

UNA = {"pj_cargos": 1, "pj_corrido": 1, "pj_firma": 1, "pj_posdata": 1, "pj_casillas": 1, "pj_marco": 2, "pj_escalera": 2, "pj_franjas": 2, "pj_muro": 2}
LEE = .28                                      # segundos por palabra para leer sin pausar
np = lambda t: len(str(t).replace("|", " ").split())


def textos(s):
    """[(texto, cuadro en que queda completo)] de cada pieza."""
    n = s.get("scene", "")
    if n == "pj_marco":
        o = [(x["t"], x.get("en", 0) + x.get("barre", 6)) for x in s["lados"]]
        return o + ([(s["remate"]["t"], s["remate"].get("en", 0) + 5)] if s.get("remate") else [])
    if n == "pj_escalera":
        return [(x["t"], x.get("t_en", x.get("en", 0))) for x in s["items"] if x.get("t")]
    if n == "pj_franjas":
        return [(x["t"], x.get("en", 0) + x.get("cada", 7) * (np(x["t"]) - 1)) for x in s["items"] if x.get("t")]
    if n == "pj_casillas":
        return [(x.get("antes", "") + " " + x["t"], x["en"] + 6) for x in s["items"] if x.get("en") is not None and x.get("t")]
    if n == "pj_corrido":
        return [(x["t"], x.get("en", 0) + 4) for x in s["filas"]]
    if n == "pj_muro":
        return [(s["pie"]["t"], s["pie"].get("en", 0))] if s.get("pie") else []
    if n in ("pj_titular", "pj_mosaico", "pj_pila") and s.get("texto"):
        tx = re.sub(r"[*~#\[\]{}`%+_^=]|(?<!\w)-|-(?!\w)|/", " ", s["texto"])
        return [(" ".join(tx.split()), (s.get("tiempos") or [s.get("cada", 5) * (np(tx) - 1)])[-1])]
    if n == "pj_firma":
        f = s["frase"] if isinstance(s["frase"], str) else " ".join(s["frase"])
        return [(f, (s.get("tiempos") or [s.get("silencio", 24) + 5 * (np(f) - 1)])[-1])]
    return []


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    e = json.load(open(sys.argv[1], encoding="utf-8"))
    fps, S = e.get("fps", 24), e["shots"]
    mal, avi, t = [], [], 0
    cuenta, prev, limpias = {}, None, 0
    ini = []
    for k, s in enumerate(S):
        n = s.get("scene", "toma")
        ini.append(t)
        seg = "%.1f s (plano %d, %s)" % (t / fps, k + 1, n)
        cuenta[n] = cuenta.get(n, 0) + 1
        n_ = (n, s.get("plantilla"), s.get("vira")) if n == "pj_titular" else n      # el titular cambia de plantilla y de look: eso ya es otra pieza
        if n.startswith("pj_") and n_ == prev:
            avi.append(f"{seg}: la misma pieza dos veces seguidas; mete una toma en medio")
        if n == "toma" and not s.get("gfx") or n == "pj_firma" and s.get("src") and s.get("silencio", 24) >= fps or n == "pj_titular" and not s.get("texto"):
            limpias += 1
        for tx, en in textos(s):
            q = np(tx) * LEE
            if n in ("pj_titular", "pj_mosaico", "pj_pila"):       # se lee conforme entra: al final sólo falta la última palabra
                q = min(q, 1.2)
            if (s["dur"] - en) / fps < q * .6:
                mal.append(f"{seg}: «{tx.strip()}» queda completo {(s['dur'] - en) / fps:.2f} s; necesita cerca de {q:.1f}")
            elif (s["dur"] - en) / fps < q:
                avi.append(f"{seg}: «{tx.strip()}» va justo ({(s['dur'] - en) / fps:.2f} s de {q:.1f})")
        prev = n_
        t += s["dur"]
    for n, m in UNA.items():
        if cuenta.get(n, 0) > m:
            avi.append(f"{n} sale {cuenta[n]} veces; en las referencias medidas no pasa de {m}")
    a = S[0]
    cam = [S[0]["dur"]] + [x for _, x in textos(a) if x > 8] + ([a.get("cambia", 22)] if a.get("srcs") else []) + ([a["dur"] // len(a["planos"])] if len(a.get("planos", [])) > 1 else [])
    if min(cam) > 3 * fps:
        mal.append("el gancho no cambia antes del segundo 3")
    if not limpias:
        avi.append("no hay ninguna toma sin texto de un segundo o más: deja respirar la imagen al menos una vez")
    L = [s.get("scene") for s in S]
    if "pj_firma" in L:
        k = L.index("pj_firma")
        if S[k].get("silencio", 24) < fps * .8:
            avi.append("la firma entra sin silencio: dale cerca de un segundo de imagen sola")
        if "pj_posdata" in L and L.index("pj_posdata") < k:
            mal.append("la posdata va antes de la firma")
    print(f"{sys.argv[1]}: {t / fps:.1f} s, {len(S)} planos, piezas: " + ", ".join(f"{n} ×{c}" for n, c in cuenta.items()))
    for x in mal:
        print("  FALLA  " + x)
    for x in avi:
        print("  aviso  " + x)
    print("  Listo para mirarlo en movimiento." if not mal else f"  {len(mal)} por corregir antes de renderizar.")
    sys.exit(1 if mal else 0)


if __name__ == "__main__":
    main()
