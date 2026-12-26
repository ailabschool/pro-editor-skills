---
name: historia-de-fundador-a-la-voz
description: Úsala para editar por código un mini documental de fundador o startup (45–90 s) cortado a la palabra de la narración, con fotos fijas movidas por cámara virtual con profundidad, subtítulo chico al centro, cifras en bloque grande con su fuente, documentos recreados y cierre con pregunta; en 16:9 y 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible.
---

# Historia de fundador a la voz

Cuenta cómo nació una empresa a partir de un problema que todos aguantaban. La voz manda: cada plano entra 2 cuadros antes de la palabra que ilustra.

![Ejemplo en 16:9 y 9:16](formatos.jpg)

Videos del ejemplo (sin sonido): [`16:9`](ejemplo/videos/ejemplo-16x9.mp4) · [`9:16`](ejemplo/videos/ejemplo-9x16.mp4). Usan fotos de dominio público de la NASA.

## Antes de usarla: para que te salga igual

```bash
pip install opencv-contrib-python numpy pillow        # y ffmpeg instalado
cd ejemplo
python3 montaje_demo.py info                          # debe decir: 515 cuadros · 21.5 s · 11 planos
python3 montaje_demo.py hoja hoja.jpg 6               # hoja de cuadros; agrega v para vertical
python3 montaje_demo.py rinde h.mp4                   # 16:9 (1920×1080)
python3 montaje_demo.py rinde v.mp4 v                 # 9:16 (1080×1920)
```

| Si pasa esto | Haz esto |
|---|---|
| «sin modelo de profundidad: cámara 2D» | Es normal con fotos nuevas. Mira «Profundidad» |
| Error de Chrome al usar `sellos` o `estado` | Esos papeles se dibujan con Chrome o Chromium; vienen dos ya hechos |
| «ampliación > 1.35×» | La foto es chica para ese acercamiento: baja `zb` o `z`, o usa una foto mayor |
| «falta confirmar licencias» | Agrega esa imagen a `fuentes.json` con su enlace y `"comercial": true` |

## Tu video

Crea una carpeta con esto y copia `ejemplo/montaje_demo.py` como punto de partida:

```
mi_video/
  guion.py          líneas de la narración y pausas
  fuentes.json      de dónde sale cada imagen y si permite uso comercial
  gen/<id>.jpg|png  fotos (de 2000 px por lado se pueden recortar en los dos formatos)
  clips/<id>.mp4    tomas filmadas, si llevas
  montaje.py        tu edición (ponle otro nombre: montaje.py ya es el del motor)
```

1. **Datos primero.** Dos fuentes por dato. La cifra lleva su fuente en pantalla con `FU`.
2. **Guion** en `guion.py`: `/` corta el subtítulo y `{…}` manda esas palabras a un bloque grande.
3. **Tiempos.** `PROYECTO=mi_video python3 scripts/voz.py` estima cuánto dura cada palabra, para montar antes de grabar. Con la voz grabada, reemplaza `voz/palabras.json` por los tiempos reales (skill `voz-a-palabras-json`) y todo se vuelve a cortar solo.
4. **Imágenes.** Archivo libre, stock con uso comercial o recreaciones generadas. Si son generadas, rotúlalas con `etiqueta('RECREACIÓN CON IA')` antes de `g.fin()`.
5. **Montaje**, hoja de cuadros en los dos formatos, corrección y render.
6. **Sonido** con `diseno-sonoro-por-cortes`: una sola pista continua y pocos efectos. En la primera pieza hecha así, bajar de 125 efectos a 32 fue parte de lo que la hizo ver más cuidada.

## Estructura que funciona

| Tramo | Qué pasa |
|---|---|
| 0–7 s | La cifra de hoy y la contradicción: «nació porque lo trataron mal» |
| 7–21 s | La escena del problema, con detalles que se puedan filmar |
| 21–40 s | Quién es, qué descubrió (dos cifras con fuente) y quién le dijo que no |
| 40–52 s | Silencio, tarjeta negra y las dos miradas al mismo problema |
| 52–69 s | Lo que hizo, en frases de 2 a 6 palabras |
| 69–75 s | La cifra vuelve, ahora con otro significado |
| 75–85 s | La idea para quien mira y una pregunta que se contesta comentando |

Una imagen es la columna vertebral (una fila, una oficina): sale tres o cuatro veces y cada vez significa algo distinto.

## Lenguaje del montaje

```python
from montaje import *
L(0, [F('oficina', z=(1, 1.08)), F('oficina', zb=1.25, en='persona')])            # corta en la palabra «persona»
a, b = bloque(1, 'unas', [('unas 35', 1), ('mujeres', .39)], lado='c', ph=.15, pv=.19)
FU(a, b, 'NASA, 1957')
L(2, [NEG(), F('chip', tr='sol', en='el')], y=.80 if not V else .70)               # V es verdadero en vertical
```

**Cámara (`F`)**: `mov` = `empuje`, `retro`, `deriva`, `sube`, `baja`, `golpe`, `foco`, `quieto`, y se suman con `+`. `z=(inicio, fin)`; `zb`/`zbv` acercamiento base; `enc`/`encv` centro del encuadre en 16:9 y 9:16; `exp` exposición; `vin` viñeta; `tubo=1` parpadeo de lámpara; `tinte='gris'|'uno'|'morado'`; `par=0` apaga el relieve (tarjetas, pantallas y papeles lo piden).

**Documentos (`E`)**: `sellos` (solicitud sellada), `estado` (estado de cuenta con la tasa resaltada) y `turno` (papelito que se vuelve la tarjeta de cierre). Con `placa='<id>'` los dos primeros se posan sobre tu foto de una mesa; con `mano='<id>'` el turno sale en tu foto de una mano. Van con un banco inventado: cambia textos en `scripts/escenas/papel_a.py` y no pongas el logotipo de un tercero.

**Transiciones**: casi todo es corte seco. `tr='sol'` para el giro, `'quema'` para la cifra final, `'lat'`, `'flash'` y `'neg3'` una vez como mucho: sobre imagen oscura, el negativo deslumbra.

## Reglas que salieron de revisar

- Un plano cambia de imagen o de encuadre antes de 3 s. La gente de una foto no se mueve y se nota.
- El subtítulo sale 2 cuadros antes de que entre un bloque grande. Nunca los dos a la vez.
- Texto blanco sobre papel claro no se lee: mueve la hoja a un lado y el texto a la mesa oscura.
- Subtítulo de menos de 12 cuadros: pásalo al bloque o alarga la pausa.
- En vertical deja libre el 12 % de arriba, el 24 % de abajo y el 14 % de la derecha.
- La pregunta del cierre cae cuando la voz la dice, no después.
- Mira la hoja completa de los **dos** archivos finales, no solo la de prueba.

## Personas reales

- Sin fotos ni videos de la persona si no tienes permiso, y sin su nombre sobre la cara de un actor. De espaldas funciona.
- No inventes citas. Lo que no se pudo verificar sale del guion.

## Profundidad

El relieve usa un mapa por foto en `gen/prof/<id>.png` (16 bits, claro = cerca). El ejemplo ya los trae. Para fotos nuevas, exporta Depth Anything V2 Small a ONNX (entrada RGB normalizada con lados múltiplos de 14), guárdalo como `scripts/modelos/da2/da2_din.onnx`, instala `onnxruntime` y corre `PROYECTO=mi_video python3 scripts/profundidad.py`. Sin el modelo todo funciona, con cámara 2D. Si cambias una foto, borra su mapa.

## Límites

- El ejemplo no lleva sonido ni voz.
- Un render de 1080p tarda alrededor de un cuarto de segundo por cuadro en un núcleo; las fotos con relieve, algo más.
- Letras: Inter en subtítulos y cifras, Montserrat en documentos y cierre (licencias en `scripts/fonts/`).
