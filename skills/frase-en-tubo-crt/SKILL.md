---
name: frase-en-tubo-crt
description: "Úsala para hacer por código un video donde una máquina te habla desde un tubo de televisión: frases blancas en sans negrita apretada dentro de un vidrio curvo casi negro, que llenan casi todo el ancho, entran tartamudeando (finas, corridas, con rojo y azul separados), mezclan renglones finos y negros y a veces cambian una palabra por un objeto; con estática densa y apagado. Para ganchos, avisos, ensayos y cierres, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Frase en tubo CRT

Una voz sin cara que te habla de tú. Casi todo es negro: solo la frase, el vidrio y, dos veces en el video, un objeto que se mete en la frase. Sirve para confrontar, contar un secreto incómodo o abrir un video.

Referencia medida: reel de Instagram `DVexVkukaXq` (25.3 s, 9:16, 30 fps), solo lo visual. Plano por plano en [PARTITURA.md](PARTITURA.md).

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/frase-en-tubo-crt.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

El motor entrega el video sin audio; la voz y los golpes se ponen después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`, o con tu propia pista.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-contrib-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/frase_tubo` baja la única toma de Mixkit (la foto del sol ya viene).
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/frase_tubo`. Debe terminar en «Todo listo».
4. **Con tu guion**: en `build_edl.py` cambia `FRASES`, `GAGS` y `FONDOS`.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py edl.json --sheet hoja.jpg --every 12 --escala 0.4`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Parece presentación | Todas las frases del mismo alto y quietas | Alterna un renglón largo (sale chico) con dos o tres cortos (`tam: "ajusta"`) y dale `brinco` a la entrada |
| La letra se ve perdida en el cuadro | Bloque angosto | `ancho` entre .72 y .82; nunca menos en vertical |
| La toma de atrás compite con la letra | `luz` alta | .20 o menos, y solo en el remate |
| La estática se ve de plantilla | Ruido parejo | Deja la de la escena: lluvia curva arriba y abajo, código de barras al centro, una franja quemada |
| Marea | Estáticas largas o seguidas | 3 golpes de 4 a 6 cuadros en 16 s, cada dibujo 3 cuadros |

## Reglas medidas

1. **El bloque llena de 74 a 84 % del ancho, siempre.** El tamaño sale de cuántas palabras lleva: alto de mayúscula .057 del ancho con un renglón largo, .08 con tres renglones, .19 a .24 con dos cortos, .34 en la cifra.
2. **Dos pesos en la misma frase**: un renglón fino e inclinado y otro negro. Tracking −.03 em, renglones casi pegados.
3. **Una frase por segundo**, palabra por palabra cada 5 a 9 cuadros, cada una en su lugar final.
4. **La entrada tartamudea 2 o 3 cuadros**: fina, gigante y cortada por la orilla; luego chica y fuera de lugar; luego quieta. En esos cuadros el rojo y el azul se separan 3 veces más.
5. **Negro casi puro**: vidrio en 5 o 6 de 255, con un tinte que cambia cada 5 cuadros. Luz media 8 a 11 de 100.
6. **Estática a cuadro completo**, sin vidrio, encima de la frase que sale o entra.
7. **Dos objetos en todo el video**, metidos en la frase y con pinta de foto en alto contraste: uno se lleva una palabra, otro toma el lugar de una letra. Tienen que decir lo que la frase calla.
8. **Un solo momento de luz**: el sol crece hasta tapar la pantalla en medio segundo y corta a estática y negro.
9. Silencios: 3 a 8 cuadros de tubo vacío antes de la pregunta y del remate.

## La escena `tc_tubo`

| Clave | Qué hace |
|---|---|
| `frases[]` | `f` (cuadro en que entra), `fin`, `t` (renglones de `[palabra, cuadro]`; «+» la pega a la anterior), `ancho` / `ancho_v` / `ancho_h`, `alto_h`, `tam` (reparto por renglón, o `"ajusta"` para que todos llenen el ancho), `pesos` (`n` negra, `f` fina), `brinco` (`[escala, dx, dy, fina, tracking]` por cuadro), `golpes`, `rebanadas`, `ensancha`, `y` |
| `gags[]` | `tipo` `anzuelo` (`palabra`, `donde`, `baja`, `jala`) o `sol` (`palabra`: cambia su última letra; `src`, `espera`), con `f` y `n` |
| `fondos[]` | `f`, `n`, `src`, `in`, `luz`, `gamma`, `color`, `zoom`, `foco`, `foco_v`, `entra` |
| `estatica` | `[[cuadro, duración]]`; `nivel_estatica` |
| `parpadeos` | cuadros en que la letra casi se apaga |
| `apaga` | cuadro en que la imagen se aplasta en una línea |
| `tubo_h`, `tubo_v` | `[x0, y0, x1, y1, panza]` del vidrio |
| `separacion` | corrimiento del rojo y el azul (fracción del lado corto, .0048) |

En el plano del ejemplo una sola escena dura todo el video.

## Receta con tu guion
1. Escribe 8 a 12 frases en segunda persona. La primera llama («Oye.»), la última remata.
2. Marca cuál es la cifra o palabra grande: una sola en todo el video.
3. Saca los cuadros de cada palabra de la voz (cuadro = segundo × 30 − `f` de la frase). `build_edl.py` acepta `"PALABRA@cuadro"`; con `_` dos palabras entran juntas.
4. Elige dos objetos propios para los `gags`: una foto con fondo negro y mucho contraste funciona mejor que un dibujo.
5. Renderiza una vez: `python3 scripts/kit/proedit.py edl.json salida.mp4`.

**Antes de entregar**: cada frase se lee en el teléfono con brillo bajo, no hay más de 3 destellos por segundo y el remate se sostiene por lo menos 1.3 s.

## Errores comunes
- Escribir párrafos: el tubo grita frases cortas.
- Poner color a la letra: es blanca; el color solo aparece en las orillas.
- Aclarar el fondo para que «se vea» la toma.
- Meter un icono dibujado: el objeto debe parecer foto pasada a blanco y negro.
- Usar el efecto en todas las palabras: el golpe pierde fuerza.

## Formatos: 16:9 y 9:16
`python3 build_edl.py` escribe `edl.json` (16:9) y `edl_916.json`. En vertical manda el ancho del bloque (`ancho`); en 16:9 manda el alto: `ancho_h` (.40 a .74) y un tope de 56 % de la altura (`alto_h`). `foco_v` encuadra la toma en vertical.

**Nivel de paridad**: tamaño y pesos de la letra, tartamudeo, estática, negro del vidrio y número de cambios por segundo están a la altura del reel. Sigue por debajo en la variedad de objetos (allá son cuatro imágenes distintas) y en la letra: el reel usa una neogrotesca un poco más angosta que Inter.
