#!/usr/bin/env python3
"""Busca material libre (dominio público / CC0 / Open Access) en varios acervos y deja una lista de candidatos.

Uso:
  python3 buscar_material.py --fuente commons --q "leaf shadow wall" --tipo imagen --n 30 --salida candidatos/
  python3 buscar_material.py --fuente archive --q "collection:prelinger AND subject:(sports)" --tipo video --n 20 --salida cand/
  python3 buscar_material.py --fuente artic --q "night landscape" --n 20 --salida cand/ --bajar
  python3 buscar_material.py --lote busquedas.json --salida cand/        # varias búsquedas de un jalón

Fuentes: commons (Wikimedia Commons), archive (Internet Archive), artic (Art Institute of Chicago),
met (The Met Open Access), nasa (NASA Image and Video Library), loc (Library of Congress).

Salida en --salida: candidatos.csv (url del archivo, página, título, autor, licencia, tamaño, fuente, búsqueda),
miniaturas/ y hoja.jpg (hoja de contacto para elegir rápido). Con --bajar descarga los archivos a originales/.
Solo usa la biblioteca estándar de Python; la hoja de contacto necesita Pillow (opcional).

Licencias: commons deja dominio público, CC0 y CC BY (lee la licencia de cada archivo; --solo-dp deja solo DP y CC0; CC BY-SA, NC y ND se descartan); artic y met traen solo obras de
dominio público; archive y loc NO garantizan licencia: revisa la columna licencia y la página antes de usar.
"""
import argparse, csv, json, os, re, sys, time, urllib.parse, urllib.request

UA = "MotivationalReelsResearch/1.0 (material libre para edicion; contacto en el repo)"


def get(url, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and k < tries - 1:
                time.sleep(15 * (k + 1)); continue
            raise
        except Exception:
            if k < tries - 1:
                time.sleep(5); continue
            raise


def jget(url):
    return json.loads(get(url))


def strip_html(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


# ---------------- fuentes ----------------
LIBRES = ("public domain", "pd", "cc0", "cc-zero", "no restrictions", "pdm", "copyrighted free use")


def licencia_libre(lic, con_cc_by=False):
    l = (lic or "").lower()
    if any(l == x or l.startswith(x + " ") or l.startswith(x + "-") for x in LIBRES) or "public domain" in l or "cc0" in l:
        return True
    return con_cc_by and l.startswith("cc by") and "nc" not in l and "nd" not in l


def commons(q, tipo, n, cualquier):
    """Busca en el espacio Archivo. Filtra la licencia leyendo los metadatos de cada archivo
    (muchos archivos de dominio público no tienen la declaración estructurada P6216)."""
    filt = " filetype:video" if tipo == "video" else (" filetype:bitmap" if tipo == "imagen" else "")
    params = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
              "gsrsearch": q + filt, "gsrlimit": 50 if not cualquier else min(n, 50), "prop": "imageinfo",
              "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 360, "maxlag": 5}
    r = jget("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
    out = []
    pages = sorted((r.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 0))
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        if not cualquier and not licencia_libre(lic, CON_CC_BY):
            continue
        out.append({"url": (ii.get("url") or "").split("?")[0], "miniatura": ii.get("thumburl"), "pagina": ii.get("descriptionurl"),
                    "titulo": p.get("title", "").replace("File:", ""),
                    "autor": strip_html(md.get("Artist", {}).get("value")),
                    "licencia": lic,
                    "ancho": ii.get("width"), "alto": ii.get("height"), "duracion": ii.get("duration", "")})
        if len(out) >= n:
            break
    return out


CON_CC_BY = True


def archive(q, tipo, n, cualquier):
    qq = q
    if tipo == "video" and "mediatype" not in q:
        qq += " AND mediatype:movies"
    if tipo == "imagen" and "mediatype" not in q:
        qq += " AND mediatype:image"
    params = [("q", qq), ("rows", n), ("output", "json")] + [("fl[]", f) for f in
              ("identifier", "title", "year", "licenseurl", "creator", "collection")]
    r = jget("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(params))
    out = []
    for d in r["response"]["docs"]:
        i = d["identifier"]
        out.append({"url": "", "miniatura": f"https://archive.org/services/img/{i}",
                    "pagina": f"https://archive.org/details/{i}", "titulo": d.get("title", ""),
                    "autor": d.get("creator", "") if isinstance(d.get("creator"), str) else ", ".join(d.get("creator", [])[:2]),
                    "licencia": d.get("licenseurl", "") or "REVISAR (sin licencia declarada)",
                    "ancho": "", "alto": "", "duracion": d.get("year", ""), "_ia": i})
    return out


def archive_file(ident):
    """Elige el archivo de video más útil (mp4 h.264 de mayor resolución razonable) o la imagen original."""
    md = jget(f"https://archive.org/metadata/{ident}")
    files = md.get("files", [])
    vids = [f for f in files if f.get("name", "").lower().endswith((".mp4", ".mpeg4", ".ogv", ".mov"))]
    vids.sort(key=lambda f: (f.get("source") == "original", int(f.get("size", 0) or 0)), reverse=True)
    imgs = [f for f in files if f.get("name", "").lower().endswith((".jpg", ".jpeg", ".png", ".tif", ".tiff")) and f.get("source") == "original"]
    f = (vids or imgs or [None])[0]
    return f"https://archive.org/download/{ident}/{urllib.parse.quote(f['name'])}" if f else ""


def artic(q, tipo, n, cualquier):
    u = ("https://api.artic.edu/api/v1/artworks/search?" + urllib.parse.urlencode({"q": q, "limit": min(n, 100),
         "fields": "id,title,image_id,artist_title,date_display,is_public_domain"}) + "&query[term][is_public_domain]=true")
    r = jget(u)
    out = []
    for d in r.get("data", []):
        if not d.get("image_id"):
            continue
        base = f"https://www.artic.edu/iiif/2/{d['image_id']}"
        out.append({"url": base + "/full/1686,/0/default.jpg", "miniatura": base + "/full/400,/0/default.jpg",
                    "pagina": f"https://www.artic.edu/artworks/{d['id']}", "titulo": d.get("title", ""),
                    "autor": d.get("artist_title") or "", "licencia": "Public domain (CC0, Art Institute of Chicago)",
                    "ancho": "", "alto": "", "duracion": d.get("date_display", "")})
    return out


def met(q, tipo, n, cualquier):
    r = jget("https://collectionapi.metmuseum.org/public/collection/v1.1/search?" +
             urllib.parse.urlencode({"q": q, "hasImages": "true", "limit": min(n * 2, 80)}))
    out = []
    for oid in (r.get("objectIDs") or [])[: n * 2]:
        try:
            o = jget(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}")
        except Exception:
            continue
        if not o.get("isPublicDomain") or not o.get("primaryImage"):
            continue
        out.append({"url": o["primaryImage"], "miniatura": o.get("primaryImageSmall") or o["primaryImage"],
                    "pagina": o.get("objectURL"), "titulo": o.get("title", ""), "autor": o.get("artistDisplayName", ""),
                    "licencia": "CC0 (The Met Open Access)", "ancho": "", "alto": "", "duracion": o.get("objectDate", "")})
        if len(out) >= n:
            break
        time.sleep(0.2)
    return out


def nasa(q, tipo, n, cualquier):
    mt = "video" if tipo == "video" else "image"
    r = jget("https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"q": q, "media_type": mt, "page_size": min(n, 100)}))
    out = []
    for it in r["collection"]["items"][:n]:
        d = it["data"][0]
        thumb = next((l["href"] for l in it.get("links", []) if l.get("rel") == "preview"), "")
        out.append({"url": "", "miniatura": thumb, "pagina": f"https://images.nasa.gov/details/{d['nasa_id']}",
                    "titulo": d.get("title", ""), "autor": d.get("center", "") or d.get("photographer", ""),
                    "licencia": "NASA (normalmente sin derechos; revisar créditos de ESA/terceros)", "ancho": "", "alto": "",
                    "duracion": d.get("date_created", "")[:10], "_nasa": it.get("href")})
    return out


def nasa_file(href):
    files = jget(href)
    pref = [f for f in files if re.search(r"~orig\.(jpg|png|tif|mp4|mov)$", f)] or \
           [f for f in files if re.search(r"~large\.(jpg|mp4)$", f)] or files
    return pref[0].replace("http://", "https://") if pref else ""


def loc(q, tipo, n, cualquier):
    r = jget("https://www.loc.gov/photos/?" + urllib.parse.urlencode({"q": q, "fo": "json", "c": min(n, 100),
             "fa": "online-format:image"}))
    out = []
    for d in r.get("results", [])[:n]:
        imgs = d.get("image_url") or []
        out.append({"url": imgs[-1] if imgs else "", "miniatura": imgs[0] if imgs else "", "pagina": d.get("id", ""),
                    "titulo": d.get("title", ""), "autor": ", ".join((d.get("contributor") or [])[:2]),
                    "licencia": "REVISAR (LOC: muchas sin restricciones conocidas; ver 'Rights Advisory')",
                    "ancho": "", "alto": "", "duracion": d.get("date", "")})
    return out


FUENTES = {"commons": commons, "archive": archive, "artic": artic, "met": met, "nasa": nasa, "loc": loc}


def hoja(rows, carpeta):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return
    th = []
    for i, r in enumerate(rows):
        p = os.path.join(carpeta, "miniaturas", f"{i:03d}.jpg")
        if os.path.exists(p):
            try:
                im = Image.open(p).convert("RGB"); im.thumbnail((240, 240)); th.append((i, im))
            except Exception:
                pass
    if not th:
        return
    cols = 6; rws = (len(th) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 250, rws * 270), (20, 20, 20)); d = ImageDraw.Draw(sheet)
    for k, (i, im) in enumerate(th):
        x, y = (k % cols) * 250 + 5, (k // cols) * 270 + 5
        sheet.paste(im, (x, y)); d.text((x, y + 245), f"#{i}", fill=(255, 220, 0))
    sheet.save(os.path.join(carpeta, "hoja.jpg"), quality=85)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fuente", choices=FUENTES)
    ap.add_argument("--q", help="búsqueda (acepta la sintaxis propia de cada fuente)")
    ap.add_argument("--tipo", choices=["imagen", "video", "cualquiera"], default="imagen")
    ap.add_argument("--n", type=int, default=24)
    ap.add_argument("--lote", help="JSON con una lista de {fuente, q, tipo, n}")
    ap.add_argument("--salida", required=True)
    ap.add_argument("--bajar", action="store_true", help="descargar los archivos originales")
    ap.add_argument("--cualquier-licencia", action="store_true", help="commons: no filtrar por licencia")
    ap.add_argument("--solo-dp", action="store_true", help="commons: solo dominio público y CC0 (sin CC BY)")
    a = ap.parse_args()
    global CON_CC_BY
    CON_CC_BY = not a.solo_dp
    trabajos = json.load(open(a.lote)) if a.lote else [{"fuente": a.fuente, "q": a.q, "tipo": a.tipo, "n": a.n}]
    os.makedirs(os.path.join(a.salida, "miniaturas"), exist_ok=True)
    filas = []
    for t in trabajos:
        try:
            res = FUENTES[t["fuente"]](t["q"], t.get("tipo", "imagen"), t.get("n", 24), a.cualquier_licencia)
        except Exception as e:
            print(f"[{t['fuente']}] fallo con «{t['q']}»: {e}", file=sys.stderr); res = []
        for r in res:
            r.update({"fuente": t["fuente"], "busqueda": t["q"]})
        print(f"[{t['fuente']}] {len(res):3d} candidatos · {t['q']}")
        filas += res
        time.sleep(1.5)
    for i, r in enumerate(filas):
        if r.get("miniatura"):
            try:
                open(os.path.join(a.salida, "miniaturas", f"{i:03d}.jpg"), "wb").write(get(r["miniatura"]))
            except Exception:
                pass
        if a.bajar:
            try:
                url = r.get("url") or (archive_file(r["_ia"]) if r.get("_ia") else nasa_file(r["_nasa"]) if r.get("_nasa") else "")
                if url:
                    os.makedirs(os.path.join(a.salida, "originales"), exist_ok=True)
                    ext = os.path.splitext(urllib.parse.urlparse(url).path)[1] or ".bin"
                    open(os.path.join(a.salida, "originales", f"{i:03d}{ext}"), "wb").write(get(url))
                    r["url"] = url
            except Exception as e:
                print(f"  no se pudo bajar #{i}: {e}", file=sys.stderr)
    campos = ["n", "fuente", "titulo", "autor", "licencia", "ancho", "alto", "duracion", "url", "pagina", "busqueda"]
    with open(os.path.join(a.salida, "candidatos.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, campos, extrasaction="ignore"); w.writeheader()
        for i, r in enumerate(filas):
            w.writerow({**r, "n": i})
    hoja(filas, a.salida)
    print(f"{len(filas)} candidatos → {os.path.join(a.salida, 'candidatos.csv')}")


if __name__ == "__main__":
    main()
