"""Ejemplo «tipografía tecleada con matriz de puntos» (referencia x2135465401618223314: 1920×1080, 60 fps, 20.0 s).

Genera:
  edl.json / edl_169.json   reconstrucción fiel en 16:9 (mismos cortes en cuadros que el original; texto propio)
  edl_916.json              la misma pieza en 9:16
  edl_ailab*.json           versión AI Lab School (Montserrat, naranja) en los dos formatos
  src/sitios/NN.jpg         14 «capturas» de sitios inventados, dibujadas por código (no hay material de terceros)
Uso:  python3 build_edl.py [--formato 16:9|9:16]  &&  python3 ../../kit/proedit.py edl.json salida.mp4
"""
import json, os, sys, random
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "..", "kit", "fonts")
FPS = 60

# ----------------------------------------------------------------------------- capturas inventadas
SITIOS = [  # (fondo, tinta, acento, marca, titular, botón)
    ("#f6f3ee", "#141414", "#e4572e", "taller norte", "Reparamos lo que\notros desechan", "Agenda"),
    ("#0e0f13", "#f2f2f2", "#7c5cff", "órbita", "Tu equipo,\nen una sola vista", "Probar"),
    ("#ffffff", "#101828", "#1570ef", "cuenta clara", "Facturas que\nse cobran solas", "Empezar"),
    ("#101010", "#eaeaea", "#c6ff3d", "vela", "Diseña sin\npedir permiso", "Abrir"),
    ("#fbf7f0", "#2b2118", "#b5651d", "horno 22", "Pan de masa madre,\ncada mañana", "Pedir"),
    ("#0b1220", "#e6edf7", "#36c5f0", "faro", "Alertas antes\nde que falle", "Ver demo"),
    ("#f2f5f1", "#12241a", "#1f9d55", "huerto", "Verdura de aquí,\na tu puerta", "Suscribirme"),
    ("#17120f", "#f5e9dc", "#ff8a3d", "brasa", "Reserva tu mesa\npara el viernes", "Reservar"),
    ("#ffffff", "#111111", "#111111", "linea", "Menos pantallas.\nMás trabajo hecho.", "Entrar"),
    ("#eef0ff", "#1b1d3a", "#4f46e5", "pauta", "Planea tu mes\nen diez minutos", "Crear plan"),
    ("#0c0c0c", "#f4f4f4", "#ff3d6e", "pulso", "Clases en vivo,\na tu ritmo", "Unirme"),
    ("#f7f1e8", "#33261a", "#8a5a2b", "estudio lima", "Muebles hechos\nuno por uno", "Cotizar"),
    ("#0f1a17", "#dff5ec", "#2dd4a7", "ruta", "Entregas el\nmismo día", "Enviar"),
    ("#fdfdfd", "#161616", "#f5a400", "nota", "Apunta hoy,\nencuéntralo siempre", "Descargar"),
]

def _f(nombre, px):
    return ImageFont.truetype(os.path.join(FONTS, nombre), px)

def sitios():
    out = []
    os.makedirs(os.path.join(HERE, "src", "sitios"), exist_ok=True)
    for n, (bg, ink, ac, marca, tit, btn) in enumerate(SITIOS):
        rel = "src/sitios/%02d.jpg" % n
        out.append(rel)
        p = os.path.join(HERE, rel)
        if os.path.exists(p):
            continue
        r = random.Random(n * 7 + 1)
        W, H = 1280, 800
        im = Image.new("RGB", (W, H), bg)
        d = ImageDraw.Draw(im)
        d.text((56, 38), marca, font=_f("Montserrat-ExtraBold.ttf", 26), fill=ink)
        for q, item in enumerate(("Producto", "Precios", "Historias", "Contacto")):
            d.text((560 + q * 140, 42), item, font=_f("Montserrat-Medium.ttf", 18), fill=ink)
        d.rounded_rectangle((1110, 30, 1224, 74), 22, fill=ac)
        d.text((1167, 52), btn, font=_f("Montserrat-SemiBold.ttf", 17), fill=bg, anchor="mm")
        izq = r.random() < .6
        x = 56 if izq else 640
        d.multiline_text((x, 190), tit, font=_f("Montserrat-ExtraBold.ttf", 66), fill=ink, spacing=10)
        d.text((x, 400), "Sin instalaciones ni contratos. Empieza hoy.", font=_f("Montserrat-Medium.ttf", 22), fill=ink)
        d.rounded_rectangle((x, 460, x + 210, 520), 30, fill=ac)
        d.text((x + 105, 490), btn, font=_f("Montserrat-SemiBold.ttf", 22), fill=bg, anchor="mm")
        d.rounded_rectangle((x + 230, 460, x + 440, 520), 30, outline=ink, width=2)
        d.text((x + 335, 490), "Ver cómo", font=_f("Montserrat-SemiBold.ttf", 22), fill=ink, anchor="mm")
        # «foto»: bloque con degradado y formas
        bx = 720 if izq else 56
        g = Image.linear_gradient("L").resize((500, 420)).rotate(r.choice([0, 90, 180, 270]))
        blk = Image.composite(Image.new("RGB", (500, 420), ac), Image.new("RGB", (500, 420), ink), g)
        m = Image.new("L", (500, 420), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, 499, 419), 28, fill=255)
        im.paste(blk, (bx, 170), m)
        for q in range(3):
            cx, cy, rad = bx + r.randint(80, 420), 170 + r.randint(80, 340), r.randint(30, 90)
            d.ellipse((cx - rad, cy - rad, cx + rad, cy + rad), outline=bg, width=3)
        for q in range(3):
            d.rounded_rectangle((56 + q * 400, 640, 56 + q * 400 + 368, 780), 18, outline=ink, width=2)
            d.text((80 + q * 400, 664), ("Rápido", "Claro", "Tuyo")[q], font=_f("Montserrat-ExtraBold.ttf", 24), fill=ink)
            d.line((80 + q * 400, 716, 380 + q * 400, 716), fill=ink, width=2)
            d.line((80 + q * 400, 742, 300 + q * 400, 742), fill=ink, width=2)
        im.save(p, quality=90)
    return out

# ----------------------------------------------------------------------------- la pieza
def edl(formato="16:9", ailab=False):
    W, H = (1920, 1080) if formato == "16:9" else (1080, 1920)
    S = sitios()
    f = {"fuente": "montserrat"} if ailab else {}
    ac = {"acento": [26, 122, 255]} if ailab else {}          # naranja #ff7a1a en BGR
    papel = {"papel": "#efe9df"} if ailab else {}
    frios = ["#ff7a1a", "#ffb020", "#ff4d2e", "#ffd166"] if ailab else ["#2a39ff", "#b01cd6", "#ff2bb0", "#3d6bff"]
    T = lambda **k: dict(k, **f)
    shots = [
        # 0–47   reloj tecleado sobre papel; los dígitos ruedan
        T(scene="tm_tecleo", dur=48, texto="Son las 2:59", cada=2, cursor="_", tam=.1, rueda={"en": 26, "a": "Son las 3:00", "paso": 4, "dur": 10}, **papel),
        # 48–95  golpe: letras en cajas sobre un arco
        T(scene="tm_golpe", dur=48, texto="IDEA", alto=.4, curva=.1, giro=15, sale=8, **ac),
        # 96–239 caja de texto sobre 12 capturas (una cada 12 cuadros)
        T(scene="tm_caja", dur=144, texto="hazme la página de mi taller", cada=4, inicio=4, fondos=S[:12], cada_fondo=12),
        # 240–315 segunda frase sobre papel, con dos destellos de matriz
        T(scene="tm_tecleo", dur=76, texto="Y la IA te entrega una.", cada=2, inicio=8, cursor="|", tam=.092, destellos=[[6, 5], [72, 4]], **papel),
        # 316–431 las tarjetas entierran la frase y todo se rompe en mosaico
        T(scene="tm_pila", dur=116, texto="Y la IA te entrega una.", tam=.092, tarjetas=S, cuantas=30, rompe=16, **papel),
        # 432–539 palabra enorme en matriz
        T(scene="tm_palabra", dur=108, texto="RUIDO", alto=.36, desde=5.0, entra=14, destello=3, sale=24),
        # 540–677 ráfaga radial; la última palabra se desprende
        T(scene="tm_rafaga", dur=138, texto="Lo que falta es criterio", cada=2, inicio=6, tam=.07, colores=frios, sube=10, baja=[70, 100],
          cae={"desde": 108, "dur": 30, "palabra": "criterio", "alto": .3, "separa": .12}),
        # 678–719 la palabra, ya enorme, con una caja por letra
        T(scene="tm_palabra", dur=42, texto="criterio", alto=.3, separa=.12, desde=1.0, entra=1, destello=3, cajas=True, sale=10, **ac),
        # 720–815 una sola llama
        T(scene="tm_llama", dur=96, texto="Una sola idea", listo=True, tam=.1, pos=[.36, .5] if formato == "16:9" else [.5, .3],
          llamas=[{"x": .72 if formato == "16:9" else .5, "y": .98 if formato == "16:9" else .86, "alto": .82 if formato == "16:9" else .46, "ancho": .085, "en": 4}]),
        # 816–865 muchas llamas
        T(scene="tm_llama", dur=50, texto="bien cuidada prende", listo=True, tam=.085, destello=3,
          llamas=[{"x": x, "y": 1.0, "alto": a, "ancho": .07, "en": e, "crece": 10, "mecha": False}
                  for x, a, e in ((.08, .7, 0), (.22, .9, 3), (.37, .62, 1), (.52, .95, 5), (.66, .7, 2), (.8, .88, 4), (.93, .66, 1))]),
        # 866–961 anillo de luces que cambia de color
        T(scene="tm_anillo", dur=96, texto="dale vueltas", tam=.085, puntos=18, traza=36, cambia=48),
        # 962–1103 cohete y humo
        T(scene="tm_cohete", dur=142, texto="y luego", texto2="lánzala", tam=.1, despega=45, lleno=124),
        # 1104–1199 palabra final sobre papel
        T(scene="tm_tecleo", dur=96, texto="Hoy.", listo=True, negrita=True, tam=.13, con_cursor=False, nubes={"dur": 40, "fuerza": .7}, **papel),
    ]
    return {"w": W, "h": H, "fps": FPS, "finish": {"vignette": 0, "grain": 0, "bloom": 0, "soft": 0, "ca": 0, "cap": 1.0},
            "shots": shots, "captions": [], "gfx": []}

if __name__ == "__main__":
    fm = sys.argv[sys.argv.index("--formato") + 1] if "--formato" in sys.argv else None
    def escribe(nombre, e):
        json.dump(e, open(os.path.join(HERE, nombre), "w"), ensure_ascii=False, indent=1)
        print(nombre, sum(s["dur"] for s in e["shots"]), "cuadros")
    if fm in (None, "16:9"):
        escribe("edl.json", edl("16:9")); escribe("edl_169.json", edl("16:9")); escribe("edl_ailab.json", edl("16:9", True))
    if fm in (None, "9:16"):
        escribe("edl_916.json", edl("9:16")); escribe("edl_ailab_916.json", edl("9:16", True))
