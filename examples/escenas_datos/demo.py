"""«Un lunes normal»: 18 s que cuentan una idea con nueve usos de ocho escenas de datos.py. Los números son de ejemplo. No lleva voz ni clips de nadie.

    python3 demo.py hoja hoja.jpg                   una hoja de cuadros
    python3 demo.py                                 lunes_916/lunes_916.mp4, con sonido
    FORMATO=16:9 python3 demo.py                    lunes_169/lunes_169.mp4: la misma pieza, compuesta para horizontal
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "terminal"))
from terminal import *
import cine, datos, pulso
N = "lunes_916" if cine.H > cine.W else "lunes_169"; os.makedirs(N, exist_ok=True)
v = Term(N, musica=pulso.haz(f"{N}/cama.wav", 18, bpm=120, raiz=45, caidas=[1.0], calla=[(7.5, 8.0), (15.75, 16.0)]))
v.dato(0, 2, datos.contador, ("un *lunes* normal", -.1, .1), ("mensajes sin leer", .4), a=0, b=4096, t0=0, t1=1.0)
v.dato(2, 4, datos.tablero, "y todos *urgentes*", None, ("¿ya quedó?", "es urgente", "te lo reenvío", "¿me confirmas?", "para hoy"), t_ac=.45, vmax=900)
v.dato(4, 6, datos.embudo, "entran *setenta*", ("salen siete", .9, .13), ent=70, sal=7, tin="canal")
v.dato(6, 8, datos.crono, "se va el *día*", ("contestando", .8), a=540, b=1080, t0=0, t1=1.35, lado="izq")
v.dato(8, 10, datos.rejilla, "de *64* urgentes", ("seis lo eran", 1.0, .13), n=64, k=6, t_k=.95, cifra=("6", 1.0))
v.dato(10, 12, datos.ruteo, "lo demás *espera*", None, (("cobro vencido", .1, 0), ("boletín", .3, 1), ("junta", .55, 1), ("contrato", .8, 0), ("logo nuevo", 1.05, 1)), lado="izq", tin="matrizn")
v.dato(12, 14, datos.enjambre, "y se *reparte*", None, n=5, t_split=.05, etiquetas=(("cobros", .35), ("dudas", .55), ("citas", .75), ("envíos", .95), ("facturas", 1.15)))
v.dato(14, 16, datos.grafica, "la fila *baja*", None, (30, 38, 34, 52, 60, 78, 90), (62, 66, 40, 34, 16, 4), t_cambia=.6, cols=(cine.RO, cine.VE), et=("se junta", "se vacía"), tin="canal")
v.dato(16, 18, datos.contador, "otro *lunes*", ("mensajes sin leer", .5), a=4096, b=0, t0=.05, t1=1.2, col_fin=cine.VE)
v.fin(18.0); v.main()
