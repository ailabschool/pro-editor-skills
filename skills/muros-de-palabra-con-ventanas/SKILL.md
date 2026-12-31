---
name: muros-de-palabra-con-ventanas
description: "Úsala para llenar el cuadro por código con una palabra repetida en filas o con una frase de renglones que corren de lado, y soltar encima ventanas de video al ritmo de la voz (rectas o con borde de tijera dentada): para una idea que se repite, una multitud, una insistencia o un trámite; en 9:16 o 16:9. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Muros de palabra con ventanas

Dos piezas donde la letra es el fondo y el video llega encima.

| Pieza | Qué se ve | Úsala para |
|---|---|---|
| `pj_muro` | Una palabra repetida de arriba abajo; las ventanas caen y se apilan | Algo que insiste, sobra o se repite |
| `pj_corrido` | Una frase, un renglón por golpe; cada renglón se repite y corre al lado contrario del anterior, con ventanas de borde dentado | Una lista de pasos, un hábito, algo que todos dicen |

```json
{"scene": "pj_muro", "dur": 92, "clean": true, "palabra": "INSISTE", "alterna": 0.45,
 "ventanas": [{"src": "src/a.mp4", "en": 8, "x": 0.40, "y": 0.20}, {"src": "src/b.mp4", "en": 22, "x": 0.60, "y": 0.37}],
 "pie": {"t": "Un hombre contra un tren completo", "en": 50}}
```

## Dónde se midió
| Pieza | Episodio y segundos |
|---|---|
| Muro | Peter B. 127.2–128.4 · Mob 37–40.4, 58.8–61 y 67 |
| Corrido | Peter B. 3.8–7 |

## Medidas
- **Muro** (Peter B.): la palabra mide 0.95 del ancho y se repite en 9 filas, con un paso de 1.13 veces la altura de la mayúscula. Ventanas de 0.70 del ancho; entran cada 5 a 7 cuadros y se tapan unas a otras. En Mob las filas alternan crema y gris (`alterna`) y abajo queda una línea chica.
- **Corrido** (Peter B.): seis renglones en 2.7 s sobre papel; cada uno aparece en 3–4 cuadros y ya no deja de moverse. La última fila va en rojo. Las ventanas dentadas van en renglones alternos.

## Reglas
- Papel claro y letra negra, o negro y crema. Un solo acento.
- **La palabra se lee antes de que la tapen**: la primera ventana espera 8 cuadros o más.
- Palabra de 6 a 12 letras en vertical; una de 4 deja huecos a los lados.
- El muro dura poco: 1.2 a 4 s. Es un golpe, no un fondo.
- En `pj_corrido` cada frase debe caber completa en el ancho; el motor la encoge si no cabe en vertical.
- El movimiento es lento (0.055 del lado corto por segundo): más rápido marea y no se lee.

## Parámetros
| Pieza | Claves |
|---|---|
| `pj_muro` | `palabra`, `ventanas` [`src`, `en`, `x`, `y`, `w`, `proporcion`], `alterna` (0–1), `interlinea`, `pie` |
| `pj_corrido` | `filas` [`t`, `en`, `acento`, `src`, `x`, `v_en`, `proporcion`, `vel`], `vel` |

**Formatos.** En 16:9 la palabra se repite también a lo ancho y las filas van desfasadas media palabra.

## Comunes a todas las piezas `pj_`
`piel` pone fondo, tinta y acento de una vez: `noche`, `papel`, `hielo` o `sol`; `fondo`, `tinta` y `acento` los cambian uno por uno. `fuerte`, `suave` y `dato` eligen letra: `condensada`, `ancha`, `negrita`, `media`, `serif`, `cursiva`, `editorial`, `mono`, o cualquiera del motor. Los tiempos son cuadros locales del plano. Los tamaños salen del lado corto del cuadro.

## Antes de usarla: para que te salga igual
1. **Instala**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `kit/fonts`.
2. **Material**: viene completo en `examples/personajes_retrato/src/`; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 kit/verificar.py examples/personajes_retrato` debe terminar en «Todo listo».
4. **Mira antes de renderizar**: `python3 kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`.
5. **Revisa tiempos de lectura**: `python3 kit/retrato.py tu_edl.json`.

| Si pasa esto | Haz esto |
|---|---|
| El papel sale gris | Le falta `"clean": true` al plano: sin eso recibe el acabado de película |
| «escena desconocida» | Falta `kit/fx/pj_personajes.py` |
| La cara queda fuera de la ventana | Mueve `foco` ([x, y] de 0 a 1) o sube `zoom` |
| Una ventana se congela | El clip es más corto que el plano: baja `speed` o usa `srcs` |

## El ejemplo
[`examples/personajes_retrato`](../../examples/personajes_retrato): retrato de 49.5 s de Johnnie Gray, el maquinista de «The General» (1926, dominio público). `build_edl.py` genera los dos formatos; `sonido.json` trae la música y los golpes para `kit/sonoriza.py`.

![La misma pieza en 16:9 y 9:16](formatos.jpg)

**Nivel de paridad.** Las medidas salen de ocho shorts de la serie «Soy ese»: cuatro sobre el archivo final y cuatro leídos en el reproductor. Se compararon hojas de cuadros a ojo; no es una reconstrucción cuadro por cuadro de los originales. El motor entrega el video sin audio.

Guía de la familia: [personajes de cine](../../docs/personajes-de-cine/README.md).
