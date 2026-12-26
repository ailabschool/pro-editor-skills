#!/usr/bin/env python3
"""MODO TERMINAL. class Term(Pieza): agrega consola, diálogo, tele, muro, casete, alertas, podio, borrado, agujero, y clips en VHS, tubo o hechos de código, cada uno con su sonido.
Tiempos: una frase de lo que dice la voz (texto) o segundos relativos a la escena (número)."""
from pieza import *
import pieza, monitor, trazo2
from monitor import VF, VD
TR_.update({"canal": pieza._t("ea_canal", 7), "apaga": pieza._t("ea_apaga", 9), "cinta": pieza._t("ea_cinta", 7), "matriz": pieza._t("ea_matriz", 11), "matrizn": pieza._t("ea_matriz", 11, color="#ff7a1a")})
SON_TR = {"canal": ("canal", 0), "apaga": ("crt_off", 0), "cinta": ("vhs", 0), "matriz": ("codigo_f", 1), "matrizn": ("codigo_f", 1)}
class Term(Pieza):
    def at(s, _t, *a, **k):
        q = k.get("tin")
        if isinstance(q, dict) and q.get("type", "").startswith("ea_"): n = next(x for x in SON_TR if TR_[x] == q); s.ev(SON_TR[n][0], _t - .08, SON_TR[n][1], dur=.7)
        super().at(_t, *a, **k)
    def _q(s, x, t): return s.R(x, t) if isinstance(x, str) else x
    def _ct(s, c):
        """contenido de pantalla: una ruta o el número de un plano propio se vuelve ("clip", ruta, …)"""
        if isinstance(c, (int, str)): c = ("clip", c, 1., None, 1.)
        if c[0] in ("clip", "cifra"): c = (c[0], s.u(c[1]), *c[2:]); c = c if len(c) > 2 else (*c, 1.)
        return c
    def _esc(s, t, fin, f, *a, tin=None, accent=None, **k): s.tipo(t, fin, f, *a, tin=tin, accent=accent, **k)
    def consola(s, t, fin, L, filas=(), tin=None, accent=None, **k):
        t = s.T(t) if isinstance(t, str) else t; q = lambda x: s._q(x, t); a_ = s.snap(t); M = []
        for l in L:
            k_, c, t0 = l[0], l[1], q(l[2]); r = l[3:]
            if k_ == "W": c = [(w, u) + (tuple(o) if o else ()) for w, u, *o in (s.W(c, t) if isinstance(c, str) else c)]; t0 = min(t0, c[0][1])
            M.append((k_, c, t0, *r))
            if k_ == "$": s.ev("teclado", a_ + t0, 1, dur=max(.35, len(c) / k.get("cps", 34) + .1)); s.ev("enter", a_ + t0 + len(c) / k.get("cps", 34) + .06, 1)
            elif k_ == ">": s.ev("monitor_h", a_ + t0, -1)
            elif k_ == "!": s.ev("negado", a_ + t0, 1); s.ev("fallo", a_ + t0, -5)
            elif k_ == "=": s.ev("disquete", a_ + t0, 0, dur=r[0][0] if r else 1.); s.ev("aprobado", a_ + t0 + (r[0][0] if r else 1.), -3)
            elif k_ == "B": s.ev("hit", a_ + t0, 1); s.ev("glitch", a_ + t0, -1)
            elif k_ == "W": [s.ev("tecla", a_ + w[1], -2) for w in c]
        s.cama("servidores", a_, s.snap(s.T(fin) if isinstance(fin, str) else fin)); s._esc(t, fin, monitor.consola, M, list(filas), tin=tin, accent=accent, **k)
    def dialogo(s, t, fin, turnos, filas=(), tin=None, accent=None, **k):
        """turnos: [(quién, frase o [(palabra, t)], color, {palabras en naranja})]"""
        t = s.T(t) if isinstance(t, str) else t; a_ = s.snap(t); M = []; desde = t
        for quien, fr_, col, *nar in turnos:
            if isinstance(fr_, list): M.append((quien, [tuple(x) for x in fr_], col)); s.ev("celular", a_ + fr_[0][1], -2); continue
            n_ = {_norm(x) for x in nar[0].split()} if nar else set(); i = s.busca(fr_, desde); ws = []; j = 0
            for x in fr_.split(): ws.append((x, round(max(0, s.words[i + j]["s"] - a_), 3)) + ((NA_,) if _norm(x) in n_ else ())); j += bool(_norm(x))
            desde = s.words[i + j - 1]["s"]; M.append((quien, ws, col)); s.ev("celular" if col == HU else "monitor_h", a_ + ws[0][1] - .06, 0); [s.ev("tecla", a_ + w[1], -3) for w in ws]
        s.cama("servidores", a_, s.snap(s.T(fin) if isinstance(fin, str) else fin)); s._esc(t, fin, monitor.dialogo, M, list(filas), tin=tin, accent=accent, **k)
    def codigo(s, t, fin, lineas, t0, filas=(), t_lleno=None, tin=None, accent=None, **k):
        t = s.T(t) if isinstance(t, str) else t; a_ = s.snap(t); t0 = max(0, s._q(t0, t)); tl = s._q(t_lleno, t) if t_lleno is not None else t0 + .75; s.suena(("codigo_f", a_ + t0, 3, {"dur": max(.5, tl - t0)}), ("riser", a_ + tl, -2), ("hit", a_ + tl, 1), ("sub", a_ + tl), ("neon", a_ + tl, -2)); s._esc(t, fin, monitor.palabra_codigo, lineas, t0, list(filas), tin=tin, accent=accent, t_lleno=tl, **k)
    def tele(s, t, fin, canales, filas=(), enc=0., entra=None, sale=None, apaga=None, tin=None, accent=None, osd=None, vcr=None, **k):
        t = s.T(t) if isinstance(t, str) else t; a_ = s.snap(t); f_ = s.snap(s.T(fin) if isinstance(fin, str) else fin); q = lambda x: None if x is None else s._q(x, t); C_ = [(s._ct(c), q(u)) for c, u in canales]
        if enc is not None: s.ev("crt_on", a_ + q(enc), 1)
        [s.ev("canal", a_ + u, 1, dur=.45) for _, u in C_[1:]]; [s.ev("interruptor", a_ + u, -1) for _, u in C_[1:]]
        if osd: s.ev("vhs", a_ + .1, -3, dur=min(2., f_ - a_)); s.ev("casete", a_, 0)
        if entra is not None: s.ev("whoosh_l", a_ + q(entra) + .35, 0)
        if sale: s.ev("whoosh", a_ + sale[0] + .2, 0)
        if apaga is not None: s.ev("crt_off", a_ + q(apaga), 1)
        s.ev("crt_zumba", a_, 2, dur=max(.5, f_ - a_)); s._esc(t, fin, monitor.tele, C_, list(filas), tin=tin, accent=accent, enc=q(enc), entra=q(entra), sale=sale, apaga=q(apaga), osd=osd, vcr=vcr, **k)
    def muro(s, t, fin, celdas, filas=(), eventos=(), cam=None, tin=None, accent=None, t0=0., paso=.05, **k):
        t = s.T(t) if isinstance(t, str) else t; a_ = s.snap(t); q = lambda x: s._q(x, t); C_ = [s._ct(c) for c in celdas]; E_ = [(q(u), i if i == "todos" else tuple(i), c if c == "apaga" else s._ct(c)) for u, i, c in eventos]
        if t0 is not None: [s.ev("interruptor", a_ + t0 + paso * j, -4) for j in range(0, len(C_), 2)]; s.ev("crt_on", a_ + t0, 0)
        for u, i, c in E_: s.ev("crt_off" if c == "apaga" else "canal", a_ + u, 0, dur=.6)
        if cam and len(cam) > 1: cam = [(q(c[0]), *c[1:]) for c in cam]; s.ev("whoosh_l", a_ + cam[1][0] - .1, 0)
        s.ev("crt_zumba", a_, 2, dur=1.8); s._esc(t, fin, monitor.muro, C_, list(filas), tin=tin, accent=accent, eventos=E_, cam=cam, t0=t0, paso=paso, **k)
    def casete(s, t, fin, etq, sub, t_entra, filas=(), tin=None, accent=None, **k):
        t = s.T(t) if isinstance(t, str) else t; a_ = s.snap(t); te = s._q(t_entra, t); s.suena(("robot", a_ + .05, -4, {"dur": .8}), ("casete", a_ + te + .30, 3), ("engrane", a_ + te + .45, 2), ("vhs", a_ + te + .55, 0, {"dur": .7})); s._esc(t, fin, monitor.casete, etq, sub, te, list(filas), tin=tin, accent=accent, **k)
    def alertas(s, t, fin, items, filas=(), final=None, clip=None, tin=None, accent=None, **k):
        t = s.T(t) if isinstance(t, str) else t; a_ = s.snap(t); q = lambda x: s._q(x, t); I_ = [(a, b, q(u)) for a, b, u in items]; [s.ev("intruso" if j % 2 else "ui", a_ + u, -1) for j, (_, _, u) in enumerate(I_)]
        if final: final = (*final[:3], q(final[3])); s.ev("alarma", a_ + final[3], 0, dur=1.0); s.ev("hit", a_ + final[3], 1)
        if clip: clip = (s.u(clip[0]), *clip[1:])
        s._esc(t, fin, monitor.alertas, I_, list(filas), tin=tin, accent=accent, final=final, clip=clip, **k)
    def podio(s, t, fin, items, filas=(), sello=(), marca=None, tin=None, accent=None, **k):
        t = s.T(t) if isinstance(t, str) else t; a_ = s.snap(t); q = lambda x: s._q(x, t); I_ = [(n, v, q(u), *r) for n, v, u, *r in items]; [s.suena(("swish", a_ + u, -1), ("contador", a_ + u + .2, -3, {"dur": .8})) for _, _, u, *_ in I_]; S_ = [(i, q(u), x) for i, u, x in sello]; [s.suena(("mal", a_ + u, 0), ("tambor", a_ + u, 1)) for _, u, _ in S_]
        if marca: marca = (marca[0], q(marca[1])); s.ev("tono", a_ + marca[1], 1)
        s._esc(t, fin, monitor.podio, I_, list(filas), tin=tin, accent=accent, sello=S_, marca=marca, **k)
    def borrado(s, t, fin, t0, d, filas=(), tin=None, accent=None, **k):
        t = s.T(t) if isinstance(t, str) else t; a_ = s.snap(t); t0 = s._q(t0, t); s.suena(("reloj", a_, 2, {"dur": t0 + d}), ("enter", a_ + t0 - .1, 3), ("borrado", a_ + t0, 2, {"dur": min(2., d)}), ("glitch_l", a_ + t0, -2, {"dur": d}), ("alarma", a_ + t0 + d, 0, {"dur": .8}), ("subdrop", a_ + t0 + d)); s._esc(t, fin, monitor.borrado, t0, d, filas=list(filas), tin=tin, accent=accent, **k)
    def hoyo(s, t, fin, filas=(), sel=None, nota=None, tin=None, accent=None, **k):
        t = s.T(t) if isinstance(t, str) else t; a_ = s.snap(t); f_ = s.snap(s.T(fin) if isinstance(fin, str) else fin); sel = None if sel is None else s._q(sel, t); nota = None if nota is None else (nota[0], s._q(nota[1], t), *nota[2:]); s.ev("espacio_f", a_, 3, dur=max(.6, f_ - a_)); s.ev("subdrop", a_, -3)
        if sel is not None: s.suena(("energia", a_ + sel, 0, {"dur": 1.2}), ("brillo", a_ + sel, 1))
        if nota: s.suena(("tic", a_ + nota[1]), ("trazo", a_ + nota[1], 1))
        s._esc(t, fin, monitor.hoyo_, list(filas), tin=tin, accent=accent, sel=sel, nota=nota, **k)
    # clips con piel analógica
    def toma(s, t, fin, clip, filas=(), titulo="", tin=None, accent=None, **k):
        """toma o plano propio a cuadro completo con la frase encima; titulo = qué se ve, para que suene a eso"""
        import escena
        t = s.T(t) if isinstance(t, str) else t; src = s.u(clip)
        if s.faltan and not os.path.exists(src): import propios; [propios.haz(i, propios.L[i][2]) for i in s.faltan if s.nombre and (print("calculando el plano propio", i, flush=True) or True)]; s.faltan.clear()
        [s.ev(a, s.snap(t) + r, g, dur=1.6) for a, r, g in foley.para(titulo)]; s.tipo(t, fin, escena.toma, src, list(filas), tin=tin, accent=accent, **k)
    def dato(s, t, fin, f, *a, tin=None, accent=None, **k):
        """escena de datos.py con su sonido: v.dato(0, 2.4, datos.embudo, "entran *setenta*", "salen siete"). Va en 9:16 o en 16:9 (FORMATO=16:9)"""
        import datos
        t = s.T(t) if isinstance(t, str) else t; datos.SON.clear(); s.tipo(t, fin, f, *a, tin=tin, accent=accent, **k); [s.ev(n, s.snap(t) + r, g, dur=d) for n, r, g, d in datos.SON]
    def vhs(s, t, i, modo="PLAY", fecha="01 ENE 2027", reloj=0, look="none", fuerza=.9, **k): t = s.T(t) if isinstance(t, str) else t; s.gx(t, i, [dict(type="ea_osd", modo=modo, fecha=fecha, reloj=reloj)], look=look, post=[dict(type="ea_vhs", fuerza=fuerza)], **k); s.suena(("vhs", s.snap(t), 0, {"dur": 1.2}), ("casete", s.snap(t), -1))
    def tubo(s, t, i, look=TEAL, **k): t = s.T(t) if isinstance(t, str) else t; s.clip(t, i, k.pop("inn", 1.), look, post=[dict(type="ea_tubo", fuerza=1., curva=.045)], **k); s.suena(("crt_on", s.snap(t), -2), ("crt_zumba", s.snap(t), 1, {"dur": 1.4}))
    def cifra_clip(s, t, i, resuelve=None, color="#40ff8c", **k):
        """el plano hecho de símbolos; en `resuelve` (frase) se vuelve video"""
        t = s.T(t) if isinstance(t, str) else t; p = dict(type="ea_codigo", color=color, celda=k.pop("celda", 16)); a_ = s.snap(t)
        if resuelve is not None: u = s._q(resuelve, t); p["resuelve"] = int(u * FPS); s.ev("codigo_f", a_ + u, 1, dur=.6)
        s.clip(t, i, k.pop("inn", 1.), k.pop("look", "none"), post=[p], **k); s.ev("codigo_f", a_, 1, dur=1.2)
    def expediente(s, t, fin, L, t_tapa, filas=(), d=1.0, sello=None, tin=None, accent=None, **k):
        t = s.T(t) if isinstance(t, str) else t; a_ = s.snap(t); tt = s._q(t_tapa, t); s.ev("teclado", a_, 0, dur=min(1.4, tt + .2)); [s.ev("rasga" if j % 2 else "swish", a_ + tt + d * j / len(L), -2) for j in range(len(L))]
        if sello: sello = (sello[0], s._q(sello[1], t)); s.suena(("tambor", a_ + sello[1], 2), ("negado", a_ + sello[1], 0))
        s.cama("servidores", a_, s.snap(s.T(fin) if isinstance(fin, str) else fin)); s._esc(t, fin, monitor.expediente, L, tt, list(filas), tin=tin, accent=accent, d=d, sello=sello, **k)
