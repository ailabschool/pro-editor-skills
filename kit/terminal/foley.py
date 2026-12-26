#!/usr/bin/env python3
"""FOLEY POR ESCENA: cada toma suena a lo que muestra (teclado, monitor que prende, estática, candado, monedas…).
Dos fuentes: grabaciones CC0 de sonidos/ (SFX Kit by Wyzowl) y efectos sintetizados aquí con NumPy. Nada más: no hay archivos que pidan licencia.

    foley.sonido("teclado", n)          el sonido n-ésimo de ese tipo (alterna variantes), estéreo a 48 kHz
    foley.para("Hands typing on a keyboard")   [(tipo, retraso, ganancia)] según el título de un clip
    foley.de_palabra("dinero")          el tipo que le toca a una palabra dicha
    foley.mezcla(eventos, dur)          eventos = [(tipo, segundo, dB, duración o None)] → pista
    python3 foley.py lista              todos los tipos"""
import os, sys, re, glob, subprocess, unicodedata, numpy as np
from rutas import AQUI, KIT
sys.path.insert(0, KIT); import sonido as syn
SR = 48000; _c = {}
# tipo: ganancia en dB. Grabados: sonidos/<tipo>_<n>.flac
G = {"teclado": -8, "enter": -7, "codigo_f": -11, "escaneo": -11, "celular": -10, "teclitas": -10, "aplauso": -13, "monedas": -9, "billetes": -7, "caja": -9, "lapiz": -7, "gis": -8, "hoja": -7, "pieza": -7, "silla": -11, "tela": -8, "tienda": -12, "cinta_e": -10, "caja_c": -8,
     "candado": -7, "timbre": -12, "trinquete": -8, "brillo": -12, "robot": -10, "copa": -10, "monitor_h": -11, "obt": -8, "agua": -12, "manos": -7, "trueno": -10, "crt_on": -6, "crt_off": -6, "vhs": -10, "casete": -6, "canal": -9, "negado": -7, "intruso": -7,
     "aprobado": -11, "alarma": -14, "reloj": -8, "borrado": -7, "sube": -9}
# lo que se sintetiza: tipo → (función(rng, segundos), dB, segundo del golpe dentro del sonido)
_t = lambda d: np.arange(int(SR * d)) / SR
def _tono(f, d, cae): t = _t(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * cae)
def _baja(f0, f1, d): t = _t(d); f = f1 + (f0 - f1) * np.exp(-t * 5 / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3 / d)
def _zumba(r, d, f=60): t = _t(d); return sum(np.sin(2 * np.pi * f * k * t + k) / k for k in (1, 2, 4, 6)) * .3 * (1 + .1 * np.sin(2 * np.pi * .7 * t)) + syn._pasa(syn._ruido(len(t), r), 6000, 12000) * .02
def _aire(r, d, lo=70, hi=520): n = int(SR * d); return syn._pasa(syn._ruido(n, r), lo, hi) * 1.4 * (1 + .25 * np.sin(2 * np.pi * .23 * np.arange(n) / SR))
def _falla(r, d):
    n = int(SR * d); x = np.repeat(r.uniform(-1, 1, n // 40 + 1), 40)[:n]; g = np.repeat(r.random(n // 1200 + 1) > .45, 1200)[:n]; return syn._pasa((x * g).astype(np.float32), 300, 9000)
def _raya(r, d): n = int(SR * d); return syn._pasa(syn._ruido(n, r), 2500, 7500) * (.5 + .5 * np.sin(2 * np.pi * 11 * np.arange(n) / SR) ** 2) * syn._env(n, .1, 1.2)
SIN = {"tic": (lambda r, d: syn.tic(r)[0], -13, 0), "tecla": (lambda r, d: syn.tic(r)[0], -15, 0), "letra": (lambda r, d: syn.tic(r)[0], -24, 0), "interruptor": (lambda r, d: syn.tic(r)[0], -9, 0), "ui": (lambda r, d: syn.pop(r)[0], -13, 0),
       "whoosh": (lambda r, d: syn.barrido(r, .42)[0], -11, .2), "swish": (lambda r, d: syn.barrido(r, .26)[0], -13, .12), "whoosh_l": (lambda r, d: syn.barrido(r, .9)[0], -10, .45), "hit": (lambda r, d: syn.impacto(r, .7)[0], -7, 0), "tambor": (lambda r, d: syn.impacto(r, 1.)[0], -8, 0),
       "sub": (lambda r, d: _baja(90, 38, .7), -9, 0), "subdrop": (lambda r, d: _baja(120, 30, 1.3), -9, 0), "riser": (lambda r, d: syn.subida(r, d or 1.)[0], -11, "fin"), "tono": (lambda r, d: _tono(880, .7, 7) * .6 + _tono(1320, .7, 9) * .3, -14, 0),
       "fallo": (lambda r, d: np.concatenate([_tono(220, .12, 8), _tono(165, .3, 8)]), -11, 0), "mal": (lambda r, d: np.sign(_tono(130, .35, 5)) * .25, -13, 0), "neon": (lambda r, d: _zumba(r, d or .8, 120) * syn._env(int(SR * (d or .8)), .02, 1.), -16, 0),
       "glitch": (lambda r, d: _falla(r, d or .22), -15, 0), "glitch_l": (lambda r, d: _falla(r, d or .9), -17, 0), "rasga": (lambda r, d: syn._pasa(syn._ruido(int(SR * .3), r), 900, 8000) * syn._env(int(SR * .3), .1, 1.6), -11, 0), "engrane": (lambda r, d: np.concatenate([syn.tic(r)[0], np.zeros(2400), syn.tic(r)[0]]), -9, 0),
       "contador": (lambda r, d: np.concatenate([np.concatenate([syn.tic(r)[0], np.zeros(900)]) for _ in range(max(2, int((d or .8) * 15)))]), -19, 0), "energia": (lambda r, d: _baja(160, 420, d or 1.2) * syn._env(int(SR * (d or 1.2)), .3, 1.), -15, 0), "trazo": (lambda r, d: _raya(r, d or .9), -19, 0),
       "disquete": (lambda r, d: np.concatenate([np.concatenate([syn.tic(r)[0] * r.uniform(.3, 1), np.zeros(int(r.integers(900, 5200)))]) for _ in range(max(3, int((d or 1.) * 9)))]), -15, 0),
       "crt_zumba": (lambda r, d: _zumba(r, d or 2., 60), -27, 0), "espacio_f": (lambda r, d: _aire(r, d or 3., 30, 160), -17, 0), "servidores": (lambda r, d: _aire(r, d or 3.) * .6 + _zumba(r, d or 3., 100) * .15, -29, 0)}
def tipos(): return sorted(set(G) | set(SIN))
def _lee(f):
    if f not in _c: _c[f] = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    return _c[f]
def sonido(tipo, n=0, dur=None):
    """(estéreo a 48 kHz ya con su ganancia, segundo del golpe)"""
    if tipo in SIN:
        f, db, g = SIN[tipo]; x = np.asarray(f(np.random.default_rng(100 + n), dur), np.float32); x = x / (np.abs(x).max() + 1e-9) * .9; g = len(x) / SR if g == "fin" else g; x = np.stack([x, x], 1)
    else:
        L = sorted(glob.glob(f"{AQUI}/sonidos/{tipo}_*.flac"))
        if not L: raise SystemExit(f"no hay sonido «{tipo}». Tipos: {' '.join(tipos())}")
        x, db, g = _lee(L[n % len(L)]).copy(), G.get(tipo, -10), 0
    if dur and len(x) > dur * SR: x = x[:int(dur * SR)].copy()
    q = min(len(x), 960); x[-q:] *= np.linspace(1, 0, q, dtype=np.float32)[:, None]; return x * 10 ** (db / 20), g
def mezcla(eventos, dur):
    P = np.zeros((int(dur * SR) + 1, 2), np.float32); n = {}; ult = {}
    for tipo, t, db, d in sorted(eventos, key=lambda e: e[1]):
        if t - ult.get(tipo, -9) < .045: continue                       # el mismo sonido dos veces casi a la vez solo suma volumen
        ult[tipo] = t; k = n[tipo] = n.get(tipo, -1) + 1; x, g = sonido(tipo, k, d); i = int((t - g) * SR); a = max(0, -i); i = max(0, i); x = x[a:a + max(0, len(P) - i)]; P[i:i + len(x)] += x * 10 ** (db / 20)
    return P
# título del clip (en inglés, como lo ponen los bancos, o en español) → sonido; gana la primera regla que coincida
REGLAS = [(re.compile(a, re.I), b) for a, b in [
 (r"padlock|candado|cerradura", [("candado", 0, 0)]), (r"tape|cinta de embalar", [("cinta_e", 0, 0)]), (r"deliver|postman|repartidor", [("timbre", 0, 0)]), (r"parcel|package|packing|boxes|warehouse|paquete|caja|bodega", [("caja_c", 0, 0)]),
 (r"credit card|cashier|transaction|tarjeta|cajer", [("caja", 0, 0)]), (r"coin|wallet|moneda", [("monedas", 0, 0)]), (r"dollar|money|dinero|billete", [("billetes", 0, 0)]), (r"market|store|tienda|mercado", [("tienda", 0, 0)]), (r"bicycle|cyclist|bike|bicicleta", [("trinquete", 0, 0)]),
 (r"concert|festival|audience|publico", [("aplauso", 0, 0)]), (r"puzzle|rompecabezas", [("pieza", 0, 0)]), (r"calculator|calculadora", [("teclitas", 0, 0)]), (r"chalk|mathematical|pizarr", [("gis", 0, 0)]), (r"paper|document|book|page|contract|library|papel|libro|contrato", [("hoja", 0, 0)]),
 (r"writ|pencil|sign|studying|exam|escrib|lapiz", [("lapiz", 0, 0)]), (r"filming|film |camera|camara", [("obt", 0, 0)]), (r"phone|texting|tablet|celular|telefono", [("celular", 0, 0)]), (r"typing|keyboard|programmer|developer|laptop|teclado|programador", [("teclado", 0, 0)]),
 (r"code|coding|matrix|virtual|codigo", [("codigo_f", 0, 0)]), (r"server|data ?cent|cables|servidor", [("servidores", 0, 6)]), (r"robot|automated|factory|circuit|fabrica|maquina", [("robot", 0, 0)]), (r"wedding|gala|toast|brindis|boda", [("copa", 0, 0)]), (r"river|beach|water|lake|rio|agua|playa", [("agua", 0, 0)]),
 (r"thunder|storm|tormenta", [("trueno", 0, 0)]), (r"star|galax|nebula|space|planet|black hole|estrella|espacio|planeta", [("espacio_f", 0, 0), ("brillo", 0, 0)]), (r"handshake|hands|couple|manos", [("manos", 0, 0)]), (r"business|office|meeting|oficina|junta", [("silla", 0, 0)]), (r"woman|man|girl|boy|person|mujer|hombre|persona", [("tela", 0, 0)])]]
PALABRAS = [(re.compile(rf"^(?:{a})$"), b) for a, b in [(r"dolar(es)?|pesos?|dinero|cuesta|costo|precios?|paga[rs]?", "monedas"), (r"ventas?|vende[rns]?|compra[rns]?", "caja"), (r"mensajes?|chats?|telefonos?|celular", "celular"), (r"segundos?|minutos?|horas?|reloj", "reloj"),
    (r"documentos?|papel(es)?|hojas?|reportes?|expedientes?", "hoja"), (r"contrasenas?|llaves?|candados?|seguridad|permisos?", "candado"), (r"codigo|programa[rn]?|escribe[ns]?|escribio", "teclado"), (r"servidor(es)?|nube|datos", "monitor_h"), (r"fotos?|camaras?|imagen(es)?", "obt"),
    (r"robots?|maquinas?", "robot"), (r"borra(r|ron|do)?|borro", "borrado"), (r"error(es)?|fallas?|fallo", "negado")]]
def _llano(w): return unicodedata.normalize("NFD", w.lower()).encode("ascii", "ignore").decode()
def para(titulo): return next((b for a, b in REGLAS if a.search(_llano(titulo))), [])
def de_palabra(w): w = re.sub(r"[^a-z]", "", _llano(w)); return next((b for a, b in PALABRAS if a.match(w)), None)
if __name__ == "__main__": print("grabados (CC0):", " ".join(sorted(G)), "\nsintetizados:", " ".join(sorted(SIN)))
