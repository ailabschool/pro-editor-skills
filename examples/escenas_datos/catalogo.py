"""Lámina con las 24 escenas de datos.py, cada una con su nombre y un ejemplo que se entiende solo.

    python3 catalogo.py catalogo.jpg                 en 9:16
    FORMATO=16:9 python3 catalogo.py catalogo.jpg    en 16:9
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "kit", "terminal"))
import escena, datos as D
from cine import W, H
# escena: (avance que se enseña de 0 a 1, función)
E = [("contador", .95, lambda: D.contador(2, "llegaron *hoy*", "pedidos nuevos", b=1240)), ("rejilla", .95, lambda: D.rejilla(2, "de cien *leen*", None, n=100, k=9, cols=10, cifra=("9", 1.))), ("crono", .60, lambda: D.crono(2, "en *veinte* minutos", None, a=0, b=20, fmt="n", unidad="min")), ("tablero", .32, lambda: D.tablero(2, "todos *escriben*", None)),
     ("tarjetas", .95, lambda: D.tarjetas(2.4, "tres *candados*")), ("versus", .97, lambda: D.versus(2.4)), ("ruteo", .97, lambda: D.ruteo(2.4, "cada cosa a su *carril*")), ("puerta", .97, lambda: D.puerta(2.6, "se abre para *uno*")),
     ("embudo", .8, lambda: D.embudo(2, "entra más de lo que *sale*")), ("enjambre", .9, lambda: D.enjambre(2, "uno le reparte a *cuarenta*")), ("ventanas", .72, lambda: D.ventanas(2, "se cayó *todo*")), ("grafica", .95, lambda: D.grafica(2.4, "y de pronto *cambia*", None, et=("sube", "se cae"))),
     ("deriva", .95, lambda: D.deriva(2.2, "nadie *revisó*")), ("partitura", .5, lambda: D.partitura(2, "todos en *orden*")), ("onda", .5, lambda: D.onda(2, "así *suena*")), ("terreno", .6, lambda: D.terreno(2, "lo que *imagina*")),
     ("apilar", .95, lambda: D.apilar(2.4, "la suma lo *revela*", None, et="aquí está")), ("triturar", .20, lambda: D.triturar(2.4, "se hizo *pedazos*")), ("deducir", .60, lambda: D.deducir(2.4, "lo tapado se *adivina*")), ("linea_tiempo", .95, lambda: D.linea_tiempo(2.6, "tardó *años*")),
     ("entre_fotos", .97, lambda: D.entre_fotos(2.6, "lo que la foto no *vio*")), ("bucle", .9, lambda: D.bucle(2.6, "falla y *repite*")), ("pila", .95, lambda: D.pila(2.2, "todo se apoya en *algo*")), ("dispersion", .95, lambda: D.dispersion(2.2, "la que *conviene*"))]
if __name__ == "__main__": escena.lamina_rotulada(E, sys.argv[1] if len(sys.argv) > 1 else "catalogo.jpg", *((6, 340) if H > W else (3, 760)))
