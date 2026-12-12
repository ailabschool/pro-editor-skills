#!/usr/bin/env python3
"""Busca y baja imágenes de dominio público o CC0 de Wikimedia Commons y anota créditos.

Uso:
  python bajar_dominio_publico.py "hammershoi interior" carpeta/ --n 4 [--ancho 1400] [--prefijo pared]
Escribe carpeta/CREDITOS.md (se va acumulando) con título, licencia y URL de cada archivo.
Solo acepta licencias que digan Public domain, PDM o CC0. Revisa a ojo cada imagen antes de usarla.
"""
import argparse, json, os, re, time, urllib.error, urllib.parse, urllib.request

UA = {"User-Agent": "reel-skill/1.0 (generic research client)"}
OK = re.compile(r"(public domain|pdm|cc0)", re.I)


def get(url, intentos=6):
    """Commons limita la tasa (HTTP 429): reintenta con espera creciente."""
    for i in range(intentos):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == intentos - 1:
                raise
            time.sleep(5 * (i + 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("consulta"); ap.add_argument("carpeta")
    ap.add_argument("--n", type=int, default=4); ap.add_argument("--ancho", type=int, default=1280, help="usa tamaños estándar de miniatura de Commons: 960, 1280, 1920")
    ap.add_argument("--prefijo", default="img")
    a = ap.parse_args()
    os.makedirs(a.carpeta, exist_ok=True)
    q = urllib.parse.urlencode({"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
                                "gsrsearch": "filetype:bitmap " + a.consulta, "gsrlimit": 30, "prop": "imageinfo",
                                "iiprop": "url|extmetadata|size", "iiurlwidth": a.ancho})
    d = json.loads(get("https://commons.wikimedia.org/w/api.php?" + q))
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    cred = open(os.path.join(a.carpeta, "CREDITOS.md"), "a")
    k = 0
    for p in pages:
        ii = p["imageinfo"][0]; em = ii.get("extmetadata", {})
        lic = em.get("LicenseShortName", {}).get("value", "")
        if not OK.search(lic) or ii.get("width", 0) < 800:
            continue
        url = ii.get("thumburl") or ii["url"]
        ext = os.path.splitext(urllib.parse.urlparse(url).path)[1].lower() or ".jpg"
        name = f"{a.prefijo}_{k + 1:02d}{ext if ext in ('.jpg', '.jpeg', '.png') else '.jpg'}"
        try:
            datos = get(url)
        except urllib.error.HTTPError as e:
            print("salto", p["title"][:60], e.code)
            continue
        open(os.path.join(a.carpeta, name), "wb").write(datos)
        autor = re.sub("<[^>]+>", "", em.get("Artist", {}).get("value", "desconocido"))[:80]
        cred.write(f"- `{name}`: {p['title']} — {autor} — {lic} — {ii.get('descriptionurl', '')}\n")
        print(name, lic, p["title"][:70])
        time.sleep(2)
        k += 1
        if k >= a.n:
            break


if __name__ == "__main__":
    main()
