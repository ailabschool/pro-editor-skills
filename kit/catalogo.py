"""catalogo.py : arma en el README el catálogo de TODAS las skills, con imagen y explicación, desde docs/catalogo.json.
    python3 kit/catalogo.py            # reescribe la sección <!-- catalogo --> del README
    python3 kit/catalogo.py --revisa   # falla si falta una skill, su imagen o su explicación
Skill nueva: agrega su renglón en docs/catalogo.json (qué hace, para qué sirve) y corre el comando. La imagen se busca en este orden:
docs/galeria/tarjetas/<skill>.jpg, docs/galeria/ligera/<skill>-formatos.webp, ligera/<skill>.webp, nuevas/<skill>.webp, skills/<skill>/ejemplo.jpg."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(R)
RAW = "https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/"; CDN = "https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/"

def imagen(n):
    return next((p for p in (f"docs/galeria/tarjetas/{n}.jpg", f"docs/galeria/ligera/{n}-formatos.webp", f"docs/galeria/ligera/{n}.webp", f"docs/galeria/nuevas/{n}.webp", f"skills/{n}/ejemplo.jpg") if os.path.exists(p)), None)

def ancla(t): return re.sub(r"[^\w\- ]", "", t.lower()).replace(" ", "-")

def revisa(C):
    L = [s["skill"] for g in C for s in g["skills"]]; S = sorted(d for d in os.listdir("skills") if os.path.exists(f"skills/{d}/SKILL.md"))
    M = [f"falta en docs/catalogo.json: {x}" for x in S if x not in L] + [f"no existe la skill: {x}" for x in L if x not in S] + [f"repetida: {x}" for x in set(L) if L.count(x) > 1]
    return M + [f"sin imagen: {x}" for x in L if x in S and not imagen(x)] + [f"sin explicación: {s['skill']}" for g in C for s in g["skills"] if not (s.get("hace") and s.get("sirve"))]

def piezas(): return json.load(open("docs/piezas.json", encoding="utf-8"))
def ancla_p(g): return f"piezas-{g['skill']}"

def tabla_piezas(g, base, video):
    """Tabla con cada pieza en movimiento, su nombre y qué hace. base = de dónde cuelgan las imágenes."""
    v = "video" in g and "video_v" not in g; k = 5 if v else 3; w = 160 if v else 290; L = g["piezas"]; o = ["<table>"]
    C = [f'<td align="left" valign="top"><img src="{base}docs/galeria/piezas/{g["skill"]}/{p["id"]}.webp" width="{w}" alt="{p["nombre"]}: {p["hace"].lower()}"><br><b>{p["nombre"]}</b><br><sub>{p["hace"].rstrip(".")}.</sub></td>' for p in L]
    o += ["<tr>" + "".join(C[i:i + k]) + "<td></td>" * (k - len(C[i:i + k])) + "</tr>" for i in range(0, len(C), k)]
    return "\n".join(o + ["</table>", "", f"[▶ Las {len(L)} en un solo video]({video}piezas-{g['skill']}.mp4)", ""])

def por_dentro():
    G = piezas(); n = sum(len(g["piezas"]) for g in G)
    o = [f"## Por dentro: {n} piezas en movimiento", "", f"Estas {len(G)} skills traen muchas piezas sueltas (transiciones, textos, gráficos, looks). Aquí está cada una por separado, con su nombre: a la izquierda en 16:9 y a la derecha en 9:16. Las que salen altas son solo verticales.", ""]
    o += [" · ".join(f"[{g['titulo']} ({len(g['piezas'])})](#{ancla_p(g)})" for g in G), ""]
    for g in G: o += [f'<a id="{ancla_p(g)}"></a>', "", f"### {g['titulo']}", "", f"Skill: [`{g['skill']}`](skills/{g['skill']})", "", tabla_piezas(g, RAW, CDN)]
    return o, n

def paginas():
    """La misma galería en el README de cada skill, entre <!-- piezas --> y <!-- /piezas -->."""
    for g in piezas():
        f = f"skills/{g['skill']}/README.md"; s = open(f, encoding="utf-8").read(); t = "<!-- piezas -->\n" + f"## Sus {len(g['piezas'])} piezas, una por una\n\n" + tabla_piezas(g, "../../", CDN) + "<!-- /piezas -->\n"
        s = re.sub(r"<!-- piezas -->.*?<!-- /piezas -->\n", lambda _: t, s, flags=re.S) if "<!-- piezas -->" in s else s.replace("## Úsala", t + "\n## Úsala", 1); assert t in s, f; open(f, "w", encoding="utf-8").write(s)

def celda(s):
    n = s["skill"]; v = f'<br><a href="{CDN}{n}.mp4">▶ Verlo con sonido</a>' if os.path.exists(f"docs/videos/{n}.mp4") else ""
    v += "".join(f'<br><b><a href="#{ancla_p(g)}">Ver sus {len(g["piezas"])} piezas en movimiento</a></b>' for g in piezas() if g["skill"] == n)
    return (f'<td align="left" valign="top" width="33%"><a href="skills/{n}"><img src="{RAW}{imagen(n)}" width="280" alt="{n}"></a><br><b><a href="skills/{n}">{n}</a></b><br>'
            f'{s["hace"].rstrip(".")}.<br><sub><b>Úsala para:</b> {s["sirve"].rstrip(".")}.</sub>{v}</td>')

def arma(C):
    k = sum(len(g["skills"]) for g in C); o = ["<!-- catalogo -->", f"## Las {k} skills, una por una", "", "La imagen muestra lo que hace cada una; en las de estilo ves el mismo ejemplo en **16:9 y 9:16**. Tócala para abrir su página, con más ejemplos y la instalación.", ""]
    o += ["| Quiero… | Skills |", "|---|---|"] + [f"| [**{g['grupo']}**](#{ancla(g['grupo'])}): {g['para_que'][0].lower() + g['para_que'][1:].rstrip('.')} | {len(g['skills'])} |" for g in C] + [""]
    for g in C:
        L = g["skills"]; o += [f"### {g['grupo']}", "", g["para_que"], "", "<table>"]
        for i in range(0, len(L), 3): o.append("<tr>" + "".join(map(celda, L[i:i + 3])) + '<td width="33%"></td>' * (3 - len(L[i:i + 3])) + "</tr>")
        o += ["</table>", ""]
    return "\n".join(o + por_dentro()[0] + ["<!-- /catalogo -->"]), k

if __name__ == "__main__":
    C = json.load(open("docs/catalogo.json", encoding="utf-8")); M = revisa(C); t, k = arma(C) if not M else ("", 0); s = open("README.md", encoding="utf-8").read()
    if not M and "--revisa" in sys.argv and t not in s: M = ["el README no está al día: corre python3 kit/catalogo.py"]
    if M: print("\n".join(M)); sys.exit(1)
    if "--revisa" not in sys.argv:
        s = re.sub(r"<!-- catalogo -->.*?<!-- /catalogo -->", lambda _: t, s, flags=re.S); paginas()
        s = re.sub(r"\[Las \d+ skills\]\([^)]*\)( · \[\d+ piezas en movimiento\]\([^)]*\))?", f"[Las {k} skills](#las-{k}-skills-una-por-una) · [{por_dentro()[1]} piezas en movimiento](#por-dentro-{por_dentro()[1]}-piezas-en-movimiento)", s, count=1); s = re.sub(r"\*\*\d+ skills para que", f"**{k} skills para que", s, count=1); open("README.md", "w", encoding="utf-8").write(s)
    print(f"Catálogo al día: {k} skills con imagen y explicación.")
