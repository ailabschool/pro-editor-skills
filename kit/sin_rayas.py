#!/usr/bin/env python3
"""sin_rayas.py: ningún video de Pro Editor marca cosas con rayas.

  python3 kit/sin_rayas.py mi_video/edl.json            # un EDL, un borrador o una carpeta entera
  python3 kit/sin_rayas.py examples

Regla de la casa: prohibido tachar, subrayar, encerrar en un círculo, enmarcar a mano o señalar con flecha para marcar
una palabra o una parte de la toma. Se ve a plantilla barata. El énfasis se hace con color, peso, tamaño, luz, encuadre
o silencio. El motor ya no dibuja esas rayas aunque el EDL las pida; este comprobador dice dónde quedaron pedidas, para
quitarlas del EDL y revisar que la escena siga diciendo algo sin ellas. Termina con código 1 si encuentra alguna."""
import glob, json, os, re, sys

TIPOS = {"te_tachado": "usa te_remate o deja que el color haga la corrección", "tg_garabatos": "usa corte seco u otra transición",
         "jw_garabatos": "quítalo", "tacha": "quítalo", "bt_flecha": "acerca la cámara al detalle", "ig_punta": "usa otro inserto"}
FORMAS = {"jw_trazo": ("circulo", "tacha", "subraya", "flecha"), "hd_neon": ("marco", "subrayado", "circulo", "flecha", "tache", "corona")}
CLAVES = ("subraya", "tachar", "tacha", "tachadas", "garabatos", "tachada", "oval", "tachado")
ENFASIS = ("subrayado", "circulo", "tachado")


def mira(o, donde, sale):
    if isinstance(o, dict):
        t = o.get("type") or o.get("scene") or ""
        if t in TIPOS:
            sale.append(f"{donde}: «{t}»: {TIPOS[t]}")
        f = o.get("tipo") or o.get("forma")
        if t in FORMAS and (f or FORMAS[t][0]) in FORMAS[t]:
            sale.append(f"{donde}: «{t}» con «{f or FORMAS[t][0]}»: quítalo")
        for k, v in o.items():
            if k in CLAVES and v not in (None, False, 0, [], ""):
                sale.append(f"{donde}: «{t or '?'}» pide «{k}»: quítalo")
            if k in ("enfasis", "te") and v in ENFASIS:
                sale.append(f"{donde}: énfasis «{v}»: usa color, peso o tamaño")
            if k in ("texto", "titular") and isinstance(v, str) and t.startswith("pj_") and re.search(r"(^|[\s/_*])=\S|\S=($|[\s/_*])", v):
                sale.append(f"{donde}: la marca =subraya= ya no existe: quítala del texto")
            mira(v, donde, sale)
    elif isinstance(o, list):
        for v in o:
            mira(v, donde, sale)


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    A = []
    for p in sys.argv[1:]:
        A += sorted(glob.glob(os.path.join(p, "**", "*.json"), recursive=True)) if os.path.isdir(p) else [p]
    sale = []
    for a in A:
        if os.path.basename(a) in ("esperado.json", "sonido.json", "palabras.json", "material.json", "historial.json", "plan.json"):
            continue
        try:
            mira(json.load(open(a, encoding="utf-8")), a, sale)
        except (ValueError, OSError):
            pass
    for x in sorted(set(sale)):
        print("  FALLA  " + x)
    print("  Sin rayas." if not sale else f"  {len(set(sale))} por quitar.")
    sys.exit(1 if sale else 0)


if __name__ == "__main__":
    main()
