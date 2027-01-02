"""nuevo.py mi_video → arranca una historia nueva: guion, montaje, fuentes y sonido listos para llenar.
Después:  cd mi_video && python3 edicion.py info"""
import sys, os, json
D = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else sys.exit(__doc__); AQ = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(D) and os.listdir(D): sys.exit(f'{D} ya tiene archivos; usa otra carpeta')
for d in ('gen/prof', 'clips', 'voz', 'son'): os.makedirs(f'{D}/{d}', exist_ok=True)
pon = lambda n, t: open(f'{D}/{n}', 'w', encoding='utf-8').write(t)
pon('guion.py', '''# "/" corta el subtítulo · {…} lo dice la voz pero en pantalla va en un bloque grande · el número es la pausa en segundos
# Reemplaza todo lo que va en MAYÚSCULAS. Dos fuentes por dato; lo que no se pueda verificar, fuera.
LINEAS = [
    ("Esta empresa tiene / {00 millones de clientes.}", .35),                 # 0 la cifra de hoy
    ("Y nació porque / a alguien LE PASÓ ESTO.", .55),                       # 1 la contradicción
    ("{CIUDAD, 2012.}", .35),                                                # 2 dónde y cuándo
    ("Una persona quiere / HACER ALGO SIMPLE.", .30),                        # 3 qué quería
    ("PRIMER OBSTÁCULO.", .15),                                              # 4 a 6: tres obstáculos que se puedan ver
    ("SEGUNDO OBSTÁCULO.", .15),
    ("Y a esperar.", .55),
    ("Se llama NOMBRE APELLIDO.", .45),                                      # 7 quién es
    ("Descubrió que / {casi 80 % DE ALGO.}", .45),                           # 8 el dato que lo explica
    ("Preguntó a los expertos. / Le dijeron: / {no te metas.}", .70),        # 9 el no
    ("Justo por eso.", .60),                                                 # 10 silencio
    ("Todos veían el problema / y decían: / así es esto.", .35),             # 11 la mirada de siempre
    ("Él vio lo mismo y dijo: / {esto está roto.}", .60),                    # 12 el giro
    ("En 2014 / lanzó SU PRODUCTO.", .40),                                   # 13 lo que hizo
    ("Hoy son / {00 millones.}", .50),                                       # 14 la cifra vuelve
    ("Tu próximo negocio / está en lo que todos aguantan.", .45),            # 15 la idea para quien mira
    ("{¿Qué problema te tiene harto? Coméntalo y sigue a Ai Lab School.}", 1.4),
]
DICHO = {'2012.': 'dos mil doce', '2014': 'dos mil catorce', '00': 'cien', '80': 'ochenta', '%': 'por ciento', 'Ai': 'ei ai', 'School.': 'escul'}
''')
pon('edicion.py', f'''import os, sys
AQ = os.path.dirname(os.path.abspath(__file__)); os.environ.setdefault('PROYECTO', AQ); sys.path.insert(0, {AQ!r})
from montaje import *
SUB = dict(y=.80 if not V else .72)
GENTE = ['gente1', 'gente2', 'gente3', 'gente4', 'gente5', 'gente6']          # caras distintas; nunca la misma persona más de dos veces

# F = foto con cámara · C('clip', segundo) = toma filmada · E = composición. en='palabra' corta 2 cuadros antes de esa palabra
L(0, [F('problema_arriba', son=['golpe']), F('gente1', en='empresa'), E('mosaico', imgs=GENTE, cols=8, filas=5, colsv=5, filasv=8, llena=18, luz=.42, luz_en=6, en='00', son=['golpe'])])
a, b = bloque(0, '00', [('00 millones', 1), ('de clientes', .39)], lado='c', ph=.15, pv=.19, yv=.46); FU(a, b, 'FUENTE, AÑO')
L(1, [F('protagonista_espalda', tr='lat'), F('gente2', en='porque'), C('inserto_manos', .5, en='LE')], **SUB)
L(2, [E('letras', img='ciudad', texto='2012', alto=.36, altov=.2, ancho=.7, y=.34, yv=.3, finos=0, prof=.5, z=(1, 1.08), son=['golpe'], tr='lat')], sub=False)
L(3, [F('lugar_fachada'), C('inserto_calle', .5, en='quiere'), F('lugar_entrada', mov='golpe', en='HACER')])
L(4, [C('obstaculo1', .5, tr='lat'), F('obstaculo1_detalle', mov='golpe', en='OBSTÁCULO')])
L(5, [F('obstaculo2'), F('obstaculo2_detalle', mov='golpe', en='OBSTÁCULO')])
L(6, [F('problema_ancho', mov='retro', z=(1.18, 1)), C('reloj', .5, en='esperar')])
L(7, [E('blanco', obj='objeto_suyo', son=['silencio'], tr='flash')], por={{0: dict(lados=('Se llama', 'NOMBRE APELLIDO.'))}}, sub=True)      # el nombre va con un objeto, no con la cara de un actor
L(8, [F('protagonista_ciudad', mov='retro', z=(1.14, 1)), E('paneles', imgs=['rival1', 'rival2', 'rival3', 'rival4', 'rival5'], paso=3, en='casi', son=['golpe'])])
a, b = bloque(8, 'casi', [('casi', .39), ('80 %', 1), ('DE ALGO', .39)], lado='c', ph=.2, pv=.2); FU(a, b, 'FUENTE, AÑO')
L(9, [F('mesa_expertos', mov='deriva'), E('collage', imgs=['experto1', 'experto2', 'experto3', 'experto4'], fondo='negro', forma='pila', paso=3, en='expertos'), F('experto1', en='dijeron'),
      E('letras', img='mano_alto', texto=['no te', 'metas.'], alto=.5, altov=.2, ancho=.78, y=.45, yv=.2, finos=0, prof=.75, en='no', son=['golpe'])])
L(10, [NEG(son=['silencio']), E('blanco', en='por')])
L(11, [F('gente3', tinte='gris'), F('gente4', tinte='gris', en='el'), F('problema_ancho', tinte='gris', en='decían'), F('gente5', tinte='gris', en='así')], **SUB)
L(12, [F('protagonista_espalda', zb=1.2), F('problema_ancho', de='gris', tinte=None, ini=2, dura=10, en='lo'),
       E('letras', img='protagonista_espalda', texto=['esto está', 'roto.'], alto=.27, altov=.17, ancho=.56, y=.62, yv=.63, finos=0, prof=2, delante=1, op=1, en='esto', son=['golpe'], tr='lat')], **SUB)
L(13, [F('primer_local'), C('equipo', .5, en='lanzó'), F('producto', mov='golpe', par=0, en='SU', son=['golpe'])], **SUB)
L(14, [C('ciudad_noche', .5, luz=.3, tr='quema', son=['golpe']), C('multitud', .5, luz=.5, en='millones')])
a, b = bloque(14, 'Hoy', [('hoy son', .39), ('00 millones', 1)], lado='c', ph=.15, pv=.19, yv=.5); FU(a, b, 'FUENTE, AÑO')
L(15, [F('escritorio'), F('gente6', en='negocio'), F('problema_arriba', en='lo'), F('gente2', en='todos')], **SUB)
L(16, [E('turno', numero='A 144', pregunta='¿Qué *problema* te tiene harto?', cta='Coméntalo y sigue a Ai Lab School.', entra=14)], sub=False)
G = g.fin()
if __name__ == '__main__': corre(G)
''')
pon('fuentes.json', '{\n "gente1": {"fuente": "ENLACE", "licencia": "LICENCIA", "comercial": false}\n}\n')
json.dump({"musica": {"archivo": "son/pista.mp3", "desde": 0, "nivel": -19}, "voz": {"archivo": "voz/voz.mp3", "t0": .3}, "efectos": {"golpe": {"archivo": "son/golpe.wav", "dura": 1.5, "nivel": -18}}, "ambientes": {}}, open(f'{D}/sonido.json', 'w'), ensure_ascii=False, indent=1)
print('Listo:', D, '\n1. guion.py  2. fotos en gen/ y tomas en clips/  3. fuentes.json  4. python3 edicion.py info')
