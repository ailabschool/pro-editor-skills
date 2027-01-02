---
name: historia-de-fundador-a-la-voz
description: Úsala para hacer por código un mini documental de fundador o startup (45–90 s) con ritmo de hipercorte y cortado a la palabra del narrador; fotos en movimiento continuo, insertos filmados, mosaicos, paneles, collage, letras gigantes, cifras con su fuente, mezcla con tu voz a −14 LUFS y entrega sin metadatos; en 16:9 y 9:16. Arranca un proyecto nuevo con un comando. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible.
---

# Historia de fundador a la voz

Cuenta cómo nació una empresa a partir de un problema que todos aguantaban. La voz manda: cada plano entra 2 cuadros antes de la palabra que ilustra.

![Ejemplo en 16:9 y 9:16](formatos.jpg)

Videos del ejemplo (sin sonido): [`16:9`](ejemplo/videos/ejemplo-16x9.mp4) · [`9:16`](ejemplo/videos/ejemplo-9x16.mp4). Usan seis fotos de dominio público de la NASA. Enseñan las piezas, no el ritmo completo: con tan pocas fotos van a 45 planos por minuto y una historia real pide de 75 a 115.

## Antes de usarla: para que te salga igual

```bash
pip install opencv-contrib-python numpy pillow        # y ffmpeg instalado
cd ejemplo
python3 montaje_demo.py info                          # debe decir: 515 cuadros · 21.5 s · 16 planos
python3 montaje_demo.py hoja hoja.jpg 6               # hoja de cuadros; agrega v para vertical
python3 montaje_demo.py entrega h.mp4                 # 16:9 (1920×1080), sin metadatos
python3 montaje_demo.py entrega v.mp4 v               # 9:16 (1080×1920)
```

| Si pasa esto | Haz esto |
|---|---|
| «sin modelo de profundidad: cámara 2D» | Es normal con fotos nuevas. Mira «Profundidad» |
| Error de Chrome al usar `sellos` o `estado` | Esos papeles se dibujan con Chrome o Chromium; vienen dos ya hechos |
| «ampliación > 1.35×» | La foto es chica para ese acercamiento: baja `zb` o `z`, o usa una foto mayor |
| «falta confirmar licencias» | Agrega esa imagen a `fuentes.json` con su enlace y `"comercial": true` |
| «dos planos caen en el mismo cuadro» | La voz dice esas palabras muy juntas: quita un plano o cambia su `en=` |

## Tu video, paso a paso

```bash
python3 <skill>/scripts/nuevo.py mi_video   # guion, montaje de 17 líneas, fuentes y sonido listos para llenar
cd mi_video && python3 edicion.py info   # tiempos, planos, imágenes que faltan y avisos
```

1. **Datos primero.** Dos fuentes por dato. La cifra lleva su fuente en pantalla con `FU`.
2. **Guion** en `guion.py`: `/` corta el subtítulo y `{…}` manda esas palabras a un bloque grande. Sin voz grabada, los tiempos se estiman solos.
3. **Material.** De 35 a 50 imágenes y de 12 a 20 tomas filmadas para 80 segundos. Reparto en la tabla de abajo. Cada una, con su licencia en `fuentes.json`.
4. **Montaje** en `edicion.py`. Mira la hoja en los dos formatos y atiende los `AVISO` de `info`.
5. **Voz** en `voz/voz.mp3`, una sola toma. `PROYECTO=. python3 <skill>/scripts/alinea.py` saca el tiempo real de cada palabra (pide `pip install faster-whisper`) y el video se vuelve a cortar solo. Borra `voz/palabras.json` si cambias el guion.
6. **Después de la voz vuelve a correr `info`.** La voz real acorta frases y algún plano queda de 4 o 5 cuadros: quítalo.
7. **Sonido.** Pon tus archivos en `sonido.json` y corre `python3 <skill>/scripts/mezcla.py edicion.py`. Música continua, menos de 35 efectos, −14 LUFS.
8. **Entrega.** `python3 edicion.py entrega final.mp4` y otra vez con `v`. Une la mezcla y quita los metadatos.
9. **Mide.** `python3 <skill>/scripts/mide.py final.mp4` y compara con las metas.

## Qué lo hace verse profesional

Salió de medir seis mini documentales de fundadores y comparar dos versiones de la misma pieza con un revisor aparte. La primera tenía buenas imágenes y se sentía lenta; la segunda entró en el rango en casi todo.

| Medida | Versión lenta | Versión corregida | Meta |
|---|---|---|---|
| Cortes por minuto | 39 | 88 | 75–115 |
| Energía dentro del plano | 0.25 | 1.30 | 1.0 o más |
| Cuadros casi quietos | 50 % | 12 % | 15 % o menos |
| Movimiento propio (gente, humo, agua) | 4 % | 18 % | 15 % o más |
| Luz media (0–255) | 54 | 98 | 80–105 |
| Protagonista de espaldas | 46 % del tiempo | 20 % | 20 % o menos |

- **La foto no se estaciona.** El motor la empuja y la deriva hasta el corte; `vel=0` lo apaga en una toma.
- **Lo filmado salva el conjunto.** Entre 15 y 30 % del tiempo. Un clip de manos, papeles o calle rinde más que otra foto.
- **Composición distinta cada 5 a 8 segundos**: mosaico, paneles, blanco, collage, letras.
- **Tres mundos de luz**: el problema (apagado), la idea (blanco), el presente (a color y de día).
- **Una imagen sale dos veces como máximo**, tres la que sostiene la historia.
- **Cinco cortes en los primeros 4 segundos** y la cifra en pantalla antes del segundo 2.

## Reparto del material

| Qué | Cuántas | Cómo |
|---|---|---|
| El lugar del problema | 6–8 | ancho, desde arriba a 45°, detalle, vacío |
| Gente que lo aguanta | 8–10 | caras distintas, de frente, ropa oscura para que el texto se lea |
| Protagonista | 5–6 | de espaldas, manos, silueta; la misma ropa y el mismo objeto siempre |
| Objetos y papeles | 6–8 | un objeto suyo sobre blanco para decir su nombre |
| Quien dijo que no | 4–6 | retratos y una mano que dice alto |
| Ciudad y presente | 4–6 | día y noche, gente real en la calle |
| Tomas filmadas | 12–20 | puertas, pies, reloj, papeles, dinero, multitud, aéreas |

Si generas imágenes, pide el mismo look en todas, caras que no se parezcan a nadie real, sin texto ni marcas. Revisa manos, letreros y que un clip no muestre otro país o a otra persona haciendo de protagonista.

## Estructura que funciona

| Tramo | Qué pasa | Piezas |
|---|---|---|
| 0–7 s | La cifra de hoy y la contradicción: «nació porque lo trataron mal» | fotos cortas, `mosaico`, cifra |
| 7–21 s | La escena del problema, con detalles que se puedan filmar | `letras` con el año, tomas, `sellos` |
| 21–40 s | Quién es, qué descubrió (dos cifras con fuente) y quién le dijo que no | `blanco`, `paneles`, `estado`, `collage`, `letras` |
| 40–52 s | Silencio, tarjeta negra y las dos miradas al mismo problema | `NEG`, gris que pasa a color, `letras` |
| 52–69 s | Lo que hizo, en frases de 2 a 6 palabras | fotos de día, `partida`, producto |
| 69–75 s | La cifra vuelve, ahora con otro significado | aérea, multitud, cifra |
| 75–85 s | La idea para quien mira y una pregunta que se contesta comentando | `turno` |

Una imagen es la columna vertebral (una fila, una oficina): sale dos o tres veces y cada vez significa algo distinto.

## Lenguaje del montaje

```python
from montaje import *
L(0, [F('oficina', z=(1, 1.08)), C('calle', 1.5, en='persona')])                  # corta en la palabra «persona»
a, b = bloque(1, 'unas', [('unas 35', 1), ('mujeres', .39)], lado='c', ph=.15, pv=.19)
FU(a, b, 'NASA, 1957')
L(2, [NEG(), F('chip', tr='sol', en='el', son=['golpe'])], y=.80 if not V else .70)      # V es verdadero en vertical
```

**Cámara (`F`)**: `mov` = `empuje`, `retro`, `deriva`, `sube`, `baja`, `golpe`, `foco`, `quieto`, y se suman con `+`. `z=(inicio, fin)`; `zb`/`zbv` acercamiento base; `enc`/`encv` centro del encuadre en 16:9 y 9:16; `exp` exposición; `luzo` luz media buscada (80) y `rev=0` para no tocar el color; `tubo=1` parpadeo de lámpara; `tinte='gris'|'uno'|'morado'`; `par=0` apaga el relieve (tarjetas, pantallas y papeles lo piden).

**Tomas (`C`)**: `C('id', segundo, z=, fo=(x, y), zo=, luz=, sat=)`. `luz` baja la toma cuando lleva una cifra encima.

**Composiciones (`E`)**. Todas reciben ids de `gen/` y aceptan la variante vertical con `v` al final (`altov`, `yv`, `colsv`):

| Pieza | Para qué | Lo esencial |
|---|---|---|
| `mosaico` | muchos clientes, mucha gente | `imgs`, `cols`, `filas`, `llena` cuadros, `luz` para que se lea la cifra |
| `paneles` | cinco empresas, cuatro testigos | `imgs`, `paso`; `apaga=10` los va oscureciendo |
| `collage` | un montón de opiniones o recuerdos | `fondo='negro'\|'blanco'\|'mesa'`, `forma='pila'\|'rueda'` |
| `blanco` | respiro, un objeto, el nombre | `obj='id'`; con `por={0: dict(lados=('Se llama', 'Ana Ruiz.'))}` el nombre flanquea al objeto |
| `partida` | antes y después, dos lugares | `imgs` (2 o 3) |
| `letras` | el año o la frase que se recuerda | `texto`, `alto`, `y`, `prof` (qué tan atrás va); `delante=1` la pone al frente |
| `rafaga` | cambio de época en un segundo | `imgs`, `dur` en cuadros |

**Documentos (`E`)**: `sellos` (solicitud sellada), `estado` (estado de cuenta: la hoja baja de luz y el renglón de la tasa se queda encendido) y `turno` (papelito que se vuelve la tarjeta de cierre). Con `placa='<id>'` los dos primeros se posan sobre tu foto de una mesa; con `mano='<id>'` el turno sale en tu foto de una mano. Van con un banco inventado: cambia textos en `scripts/escenas/papel_a.py` y no pongas el logotipo de un tercero.

**Transiciones**: casi todo es corte seco. `tr='lat'` y `'flash'` al cambiar de bloque, `'sol'` para el giro, `'quema'` para la cifra final y `'neg3'` una vez como mucho. Nunca tres destellos en un segundo.

## Reglas que salieron de revisar

- **Nada de líneas para marcar.** Ni subrayados, ni tachados, ni marcatextos sobre el texto. Un dato se señala con luz, tamaño o encuadre.
- Un plano dura 7 cuadros o más y cambia de imagen o de encuadre antes de 3 s.
- El color del subtítulo lo decide el fondo y no cambia dentro del plano. Si una zona engaña, fíjalo con `osc=0` (blanco) u `osc=1` (oscuro).
- El subtítulo sale 2 cuadros antes de que entre un bloque grande. Nunca los dos a la vez.
- En `letras`, el sujeto tapa como mucho la cuarta parte de una letra. El programa avisa cuál queda cubierta; revísalo en los dos formatos.
- En vertical deja libre el 12 % de arriba, el 24 % de abajo y el 14 % de la derecha.
- La pregunta del cierre cae cuando la voz la dice, no después.
- Mira la hoja completa de los **dos** archivos finales y escúchalos una vez enteros: medir no es oír.

## Personas reales

- Sin fotos ni videos de la persona si no tienes permiso, y sin su nombre sobre la cara de un actor. De espaldas funciona, y el nombre junto a un objeto suyo también.
- No inventes citas. Lo que no se pudo verificar sale del guion.
- Si las escenas son generadas y parecen reales, activa la etiqueta de contenido con IA de la red al publicar. El rótulo en pantalla es opcional: `etiqueta('RECREACIÓN CON IA')` antes de `g.fin()`.

## Profundidad

El relieve usa un mapa por foto en `gen/prof/<id>.png` (16 bits, claro = cerca). El ejemplo ya los trae. Para fotos nuevas, exporta Depth Anything V2 Small a ONNX (entrada RGB normalizada con lados múltiplos de 14), guárdalo como `scripts/modelos/da2/da2_din.onnx`, instala `onnxruntime` y corre `PROYECTO=mi_video python3 scripts/profundidad.py`. Sin el modelo todo funciona con cámara 2D, pero `letras` no puede ir detrás de alguien: usa `delante=1`. Si cambias una foto, borra su mapa.

## Límites

- El ejemplo no lleva sonido ni voz. La música, los efectos y la voz los pones tú, con su licencia.
- Las personas de una foto no se mueven. Por eso hacen falta tomas filmadas.
- `mide.py` no juzga el gusto ni si el gancho funciona. Tampoco es una prueba normada de fotosensibilidad.
- Un render de 1080p tarda de un cuarto a medio segundo por cuadro en un núcleo.
- Letras: Inter en subtítulos y cifras, Montserrat en documentos y cierre (licencias en `scripts/fonts/`).
