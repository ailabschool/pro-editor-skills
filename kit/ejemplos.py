#!/usr/bin/env python3
"""¿Qué skill no enseña su resultado? Revisa que cada una muestre una imagen en su SKILL.md y en docs/FORMATOS.md, y que ninguna
imagen ni enlace de la documentación esté roto.

  python3 kit/ejemplos.py        # termina en «Todas muestran su ejemplo» o lista lo que falta (sale con error)"""
import os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); lee = lambda p: open(os.path.join(R, p), encoding="utf-8").read()
IMG = re.compile(r'!\[[^\]]*\]\(([^)\s]+)\)|<img[^>]*?src="([^"]+)"'); ENL = re.compile(r'(?<!!)\[[^\]]*\]\(([^)\s]+)\)|href="([^"]+)"')


def main():
    falta, F = [], lee("docs/FORMATOS.md"); S = sorted(d for d in os.listdir(os.path.join(R, "skills")) if os.path.exists(os.path.join(R, "skills", d, "SKILL.md")))
    for s in S:
        if not IMG.search(lee(f"skills/{s}/SKILL.md")): falta.append(f"{s}: su SKILL.md no enseña ninguna imagen")
        if f"skills/{s}/" not in F and f"skills/{s})" not in F and s != "pro-editor-router": falta.append(f"{s}: no aparece en docs/FORMATOS.md")
    D = ["README.md", "docs/FORMATOS.md", "docs/PARTITURAS.md", "references/hipercorte-editorial/DATOS.md"] + [f"skills/{s}/SKILL.md" for s in S]
    for p in D:
        for a, b in IMG.findall(lee(p)) + ENL.findall(lee(p)):
            u = (a or b).split("#")[0]
            if u and not re.match(r"[a-z]+:|/", u) and not os.path.exists(os.path.normpath(os.path.join(R, os.path.dirname(p), u))): falta.append(f"{p}: no existe {u}")
    print("\n".join(sorted(set(falta))) or f"Todas muestran su ejemplo: {len(S)} skills, {len(D)} documentos sin enlaces rotos."); sys.exit(bool(falta))


if __name__ == "__main__":
    main()
