---
name: historia-con-evidencia
description: Úsala para crear una pieza propia de 45–70 s que cuente una historia real de ciencia, tecnología o IA con evidencia en pantalla (grabados, láminas, documentos, archivo), usando el oficio del hipercorte sin copiar ningún video, en 16:9 y 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg.
---

# Historia con evidencia

El estilo de casa: toma el oficio de los 30 videos de referencia (ritmo, escenas, sonido) y lo pone al servicio de **una prueba que el público puede ver**. Tres ejemplos completos en `examples/historia_con_evidencia/`: el jugador escondido (1770), la secretaria y la máquina (1966) y la primera foto (1957).

## En qué se separa de las referencias

| Las referencias | Aquí |
|---|---|
| Un personaje famoso | Una pregunta sobre las máquinas y nosotros |
| 100–270 cortes | 34–40 planos en 55 s: cada uno se gana su lugar |
| La sorpresa es el corte | La sorpresa es lo que el documento esconde |
| Rojo, blanco, negro | Negro, hueso y **un** naranja que solo señala la verdad |
| Cierra con marca | Cierra con una pregunta que obliga a contestar, y luego la marca |

## Cómo se escribe

1. **Busca primero el objeto, luego el guion.** Una lámina de 1821 con el jugador dibujado adentro vale más que cualquier frase. Archive.org, NASA, Biblioteca del Congreso, Art Institute; licencia anotada en `CREDITS.md`.
2. **Verifica cada dato en dos fuentes** antes de escribirlo. Lo que no se pueda verificar, fuera.
3. **Estructura:** hecho imposible (0–4 s) → cómo lo vio el público → la pregunta → silencio → la revelación, sostenida → qué tiene que ver contigo hoy → pregunta para comentar.
4. **Frases de 3 a 9 palabras.** Una idea por frase, y pausa real (0.5–0.75 s) antes y después de la revelación.
5. **El motivo visual aparece tres veces:** se insinúa, se revela y regresa con otro significado.

## Escenas propias (`kit/fx/mmo_evidencia.py`)

| Escena | Qué hace | Claves |
|---|---|---|
| `mmo_lamina` | Grabado con cámara: papel o negativo, puertas que se abren (`sigue`), vela que recorre (`vela`), cuerpo oculto en rayos X (`rx`) | `de`, `a`, `de_v`, `a_v` = `[x, y, acercamiento]`; `neg`; `curva` |
| `mmo_trama` | Imagen de 1 bit que se escanea renglón por renglón y se acerca hasta los 0 y 1 | `n`, `escaneo`, `zoom`, `punto`, `cifras`, `enc` |
| `mmo_teletipo` | Conversación escrita en vivo; la máquina habla en naranja | `en` = cuadro en que empieza cada línea, `vel` |

Gráfico `mmo_sombra` (en `gfx` del plano): oscurece con curva suave la parte baja de la imagen (`a` 0.62 sobre toma, 0.8 sobre papel o trama; `y0`, `y1`). `monta.py` lo pone solo donde hay subtítulo.

**Subtítulo:** Inter-Medium, 7.2 % del alto en horizontal y 4.3 % en vertical (tamaño de letra; la mayúscula mide cerca de 5 y 3 %), blanco, **sin sombra ni contorno**. Se lee porque la base de la imagen está oscura, no porque la letra traiga adornos. Sobre un grabado claro sin `mmo_sombra` se pierde entre las líneas.

**Contadores:** uno por idea. `mm_odometro` es para un año o para la cifra que sorprende; el tamaño de la foto (176 por 176) se entiende mejor alejándose de los puntos con `mmo_trama` (`zoom` de 13 a 8 y de 5 a 2.2).

El resto viene de `hipercorte-editorial-partituras` (`mm_odometro`, `mm_muro`, `mm_panel`, `mm_tarjeta_negra`…).

## Cómo se monta

`examples/historia_con_evidencia/monta.py` es el montaje decidido a mano: por cada frase de la voz, uno a cuatro planos con peso, transición y textos. Los tiempos salen de la voz (`voz/<pieza>.json`, un tiempo por palabra). Copia una de las tres funciones y cambia frase por frase.

- La toma dice lo mismo que la voz en ese segundo. «La enrolla en un tambor» lleva un rodillo, no una antena.
- El dramatizado usa archivo genérico; nunca la foto de una persona identificada haciendo de otra.
- Después de la revelación, sostén 2–4 s. No cortes por nervios.
- Vertical: escribe `de_v` y `a_v` aparte. La lámina pide otro acercamiento.

```bash
cd examples/historia_con_evidencia
python3 monta.py turco 9:16 1080                    # escribe edl_turco_916.json (16:9: edl_turco.json) y voz/turco.wav
python3 ../../kit/proedit.py edl_turco_916.json mudo.mp4
python3 ../../kit/sonido_partitura.py edl_turco_916.json mudo.mp4 -o final.mp4 --voz voz/turco.wav --caracter tension
```

En el repo, las tres piezas terminadas (720p) están en `examples/historia_con_evidencia/videos/`, en los dos formatos.

`python3 ../../kit/verificar.py .` confirma que tu máquina da lo mismo.

**La voz.** Los ejemplos llevan voz final (ElevenLabs, voz «Alejandro»), ya partida por frase con el segundo de cada palabra. Para tu historia:
1. Escribe tus frases en `guiones.json` y arma con la voz de prueba gratis: `python3 voz.py` (la deja en `voz_prueba/`, sin tocar la final).
2. Cuando el montaje funcione, graba o genera **toda la voz en una sola toma**: suena continua y no gastas créditos dos veces.
3. Pártela por frase en `voz/<pieza>_NN.mp3`, saca los tiempos con `voz-a-palabras-json` y vuelve a correr `monta.py`. Los planos se ajustan solos.

## Formatos: 16:9 y 9:16

![Los mismos momentos en horizontal y vertical](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/historia-con-evidencia.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Antes de entregar

Lee la hoja de cuadros sin sonido: ¿se entiende la historia? Oye la pieza sin imagen: ¿también? Si una de las dos falla, corrige el guion, no el efecto.
