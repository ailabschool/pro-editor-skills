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

def celda(s):
    n = s["skill"]; v = f'<br><a href="{CDN}{n}.mp4">▶ Verlo con sonido</a>' if os.path.exists(f"docs/videos/{n}.mp4") else ""
    return (f'<td align="left" valign="top" width="33%"><a href="skills/{n}"><img src="{RAW}{imagen(n)}" width="280" alt="{n}"></a><br><b><a href="skills/{n}">{n}</a></b><br>'
            f'{s["hace"].rstrip(".")}.<br><sub><b>Úsala para:</b> {s["sirve"].rstrip(".")}.</sub>{v}</td>')

def arma(C):
    k = sum(len(g["skills"]) for g in C); o = ["<!-- catalogo -->", f"## Las {k} skills, una por una", "", "La imagen muestra lo que hace cada una; en las de estilo ves el mismo ejemplo en **16:9 y 9:16**. Tócala para abrir su página, con más ejemplos y la instalación.", ""]
    o += ["| Quiero… | Skills |", "|---|---|"] + [f"| [**{g['grupo']}**](#{ancla(g['grupo'])}): {g['para_que'][0].lower() + g['para_que'][1:].rstrip('.')} | {len(g['skills'])} |" for g in C] + [""]
    for g in C:
        L = g["skills"]; o += [f"### {g['grupo']}", "", g["para_que"], "", "<table>"]
        for i in range(0, len(L), 3): o.append("<tr>" + "".join(map(celda, L[i:i + 3])) + '<td width="33%"></td>' * (3 - len(L[i:i + 3])) + "</tr>")
        o += ["</table>", ""]
    return "\n".join(o + ["<!-- /catalogo -->"]), k

if __name__ == "__main__":
    C = json.load(open("docs/catalogo.json", encoding="utf-8")); M = revisa(C); t, k = arma(C) if not M else ("", 0); s = open("README.md", encoding="utf-8").read()
    if not M and "--revisa" in sys.argv and t not in s: M = ["el README no está al día: corre python3 kit/catalogo.py"]
    if M: print("\n".join(M)); sys.exit(1)
    if "--revisa" not in sys.argv:
        s = re.sub(r"<!-- catalogo -->.*?<!-- /catalogo -->", lambda _: t, s, flags=re.S); s = re.sub(r"\*\*\d+ skills para que", f"**{k} skills para que", s, count=1); open("README.md", "w", encoding="utf-8").write(s)
    print(f"Catálogo al día: {k} skills con imagen y explicación.")
