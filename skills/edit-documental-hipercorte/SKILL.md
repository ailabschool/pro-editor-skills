---
name: edit-documental-hipercorte
description: Úsala para producir o rehacer por código un video en estilo «documental de hipercorte» (referencia DgseSddIpQy) — archivo y stock en cortes de medio segundo, subtítulo mínimo al centro que se arma palabra por palabra, acentos de un cuadro, retícula de losetas, duotono azul petróleo y crema — de guion a MP4 con el kit proedit, en 16:9 o 9:16.
---

# Edit documental de hipercorte

Estilo medido en un reel 16:9 de 75.7 s a 24 fps (el kit lo compone también en 9:16) (137 planos contando ráfagas e inserciones; mediana 12 cuadros, 16 sin inserciones; blanco + negativo 9 veces, uno cada ~7 s). Solo lo visual: la voz y el sonido llegan hechos o se hacen con otras skills.

Para cada escena concreta (apertura con campo 3D de fórmulas, pantalla virtual, muros de collage, match cut de círculos, cierre…) usa `escenas-hipercorte-catalogo`: cada una ya está reconstruida cuadro por cuadro en `kit/fx/` con su EDL de ejemplo en `examples/paridad/`. Este archivo da la gramática; el catálogo da las piezas.

Carga también, según haga falta: `subtitulo-acumulativo-centrado`, `transiciones-de-impacto`, `look-duotono-por-plano`, `camara-virtual-y-tarjetas`, `graficos-contador-marca-datos`. Análisis completo: `references/DgseSddIpQy/SINTESIS.md`.

## Antes de usarla: para que te salga igual

Esta skill es una técnica del motor de hipercorte: no tiene paquete propio, se usa desde el repo o desde el paquete de `montaje-documental-hipercorte`. Si eres un agente, no te saltes estos pasos.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH. Las fuentes vienen en `kit/fonts`; si falta una, el motor se detiene y lo dice.
2. **Comprueba tu máquina**: `python3 kit/verificar.py examples/demo-hipercorte` debe terminar en «Todo listo» («El espejo de oro»: material moderno a color, viene en el repo).
3. **Con tu contenido** cambia textos, clips y tiempos; no cambies tamaños, curvas ni colores de las reglas: son las medidas del video de referencia.
4. **Mira una hoja de cuadros** (`python3 kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`) antes del render completo, y al terminar pasa el MP4 por `revision-y-exportacion-final`.

## La gramática en 12 reglas

1. **Corte seco siempre.** Plano típico 12–16 cuadros (0.5–0.7 s). Corridas rápidas de 5–9 cuadros. Un plano largo (25–50 cuadros) cada ~10 s, y ese plano se mueve.
2. **Una imagen por idea de la voz.** Cada sustantivo o verbo fuerte tiene su plano literal: «millón» → billete, «el mundo» → Tierra.
3. **Subtítulo mínimo**: una línea al centro, 1–4 palabras, aparece palabra por palabra sin animación, en posiciones finales.
4. **Cada frase nueva arranca en un corte o en un recurso** (±1 cuadro).
5. **Un recurso cada 1.5–3 s**: blanco + negativo, negativo, losetas, empuje, pixelado, tarjeta, ráfaga. Nunca el mismo dos veces seguidas.
6. **El video real no se mueve**; se mueven fotos, capturas y gráficos.
7. **Color por plano** sobre base azul petróleo/crema, negros aplastados, luces topadas, viñeta fuerte, casi sin grano.
8. **Respiro antes del golpe**: 20 cuadros oscuros y quietos antes de un empuje; tarjeta negra de 26 cuadros para la frase clave.
9. **Números y fechas son tipografía gigante** (contador al 27 % del alto, tablero de fechas al 60 %).
10. **Las capturas de pantalla van inclinadas**, con foco selectivo, y la cámara empuja hacia la que importa.
11. **Una sola línea de énfasis** por video: crece 1 → 1.62× sobre negro y se suelta con blanco + negativo.
12. **Cierre**: plano largo (40 cuadros) con la llamada a la acción, baja de luz, la marca entra cruzando un corte y todo funde a negro.

## Escenas que se llenan con tu material

El ejemplo «El espejo de oro» (25 s, 33 planos, 16:9 y 9:16) mezcla gente filmada (técnicos, sala de control, un aplauso real) con imágenes modernas a color. Estas son las piezas; cópialas de `examples/demo-hipercorte/build_edl.py` y cambia `src`, textos e `in`:

| Escena | Qué hace | Claves que vas a tocar |
|---|---|---|
| `ap_tarjeta` + `src` | Gancho: tu clip en una tarjeta luminosa que crece sobre un campo 3D de cifras. `desde: 13` hace que el primer cuadro ya sirva de miniatura | `src`, `in`, `foco` [x, y], `zoom`, `dentro` (look), `titulo` [chica, grande, chica], `titulo_escala`, `corre` (tarjeta a la derecha), `campo` (tus cifras), `detras` (imagen borrosa de fondo) |
| `ap_zambullida` + `src` | Sigue la tarjeta y cae hacia un punto con giro, vetas de luz y partículas | las mismas y `punto` [x, y]; `in` = donde quedó la tarjeta |
| gfx `contador_relieve` | Cifra gigante que nace girada y cruza el corte | `de`, `a`, `cuadros`, `persp`, `sufijo`, `alto`, `x`, `y` |
| gfx `titulo_apertura` | El título del gancho en blanco puro, encima del acabado (`over_finish`) | `titulo` [chica, GRANDE, chica], `escala`, `separa` (baja la tercera si toca una j, g o p) |
| gfx `sombra_texto` | Baja la luz de la toma solo detrás del renglón, sin caja | `fuerza` .3–.55, `w`, `h`, `x`, `y` |
| escena `bt_flap` | Tablero de fechas casi negro: el subtítulo cae en el hueco entre mes y día | `valores` ["ENE 03", …], `condensa` .42, `hueco` [752, 1158] |
| `panal` | Retícula de hexágonos de luz que converge sobre tu imagen | `src`, `luz`, `reticula`, `color` |
| `tarjetas_tunel` | Tres clips inclinados sobre un túnel; la cámara empuja hacia el último | `srcs` [{`src`, `in`, `look`, `foco`, `zoom`}], `empuja`, `colores` |
| `foto_viva` | Una foto fija que parece toma: cámara 2.5D por capas, humo o gas que fluye, chispas | `src`, `s`, `x`, `y`, `amp`, `mov`, `flujo`, `chispas`, `respira`; usa `<foto>_prof.jpg` |
| `rastreo_puntos` | N puntos de rastreo reales, pegados a lo que se mueve en la toma | `src`, `n`, `llena`, `etiquetas`, `look_toma`, `fondo` |
| `ocular_propio` | Match cut de círculos: una imagen por cuadro en la misma apertura | `discos` [{`src`, `c` [x, y], `r`, `in`}], `diam`, `giro` |
| `muro_tarjetas` + `srcs` | Muro de imágenes con retroceso 1 → 0.22, cada una con su color | `srcs` (ruta o [ruta, segundo, look]), `seed` |
| post `termico` | Paleta de cámara térmica sobre el plano | `sube`, `mezcla` |

**Mapa de profundidad para `foto_viva`**: imagen gris del mismo encuadre (claro = cerca), 420–480 px de lado. Sale de cualquier modelo de profundidad (los del ejemplo, con MiDaS small) o la pintas a mano con tres grises: fondo, medio, frente. Sin mapa usa una rampa vertical, que sirve para paisajes.

## Curva de ritmo (plantilla de 60–75 s)

| Tramo | Qué pasa | Planos |
|---|---|---|
| 0–3 s | Gancho: tarjeta luminosa que crece + título a la izquierda, luego zambullida y contador | 2–3 largos |
| 3–8 s | Planteamiento: tarjetas inclinadas, captura a pantalla completa, fechas gigantes, marca que se arma | 17–40 cuadros con acentos de 1 cuadro |
| 8–13 s | Aceleración: corrida de 6–9 cuadros → respiro oscuro → empuje → ráfaga de 16 cuadros | muy cortos |
| 13–30 s | Desarrollo: grupos de «gráfico → rostro 25 cuadros → 3–4 cortes de 7–13» | medios |
| 30–45 s | Piezas grandes: muro de tarjetas, muro duotono, marcas apiladas, siluetas | uno de 50 cuadros |
| 45–60 s | Contraste: pantalla partida, billetes a pasos, título de una palabra, círculos | 16 de mediana |
| 60–70 s | Remate: inserciones de 1–2 cuadros, trío de 8 cuadros, tarjeta negra de énfasis, HUD con subcortes, tablero | parar y soltar |
| final | Llamada a la acción 40 cuadros + cierre de marca | lento |

Para piezas de 20–30 s usa gancho, aceleración, una pieza grande, énfasis y cierre.

## Flujo de trabajo

1. **Guion a frases**: parte el texto en frases de 1–4 palabras. Marca la frase clave (énfasis) y la llamada a la acción.
2. **Tiempos**: con voz, alinea palabras y pásalas a cuadros. Sin voz, 5–8 cuadros por palabra y 2–4 de aire entre frases.
3. **Lista de planos**: una fila por idea — material literal, duración, look, cámara, recurso de entrada. Revisa contra las reglas 1, 5 y 8.
4. **Material**: stock o archivo con licencia clara (ver `public-domain-footage-sourcing`, `material-real-video`). A color y a 1080p; una foto grande con `foto_viva` rinde más que un clip viejo. Lo de archivo a 480p, solo en planos de menos de 8 cuadros o en tarjetas.
5. **EDL**: escribe un `build_edl.py` como el de `examples/demo-hipercorte` (los subtítulos se anclan al plano donde arrancan). Referencia en `kit/EDL.md`.
6. **Revisión rápida**: `--sheet` cada 4 cuadros y `--still` de 8 cuadros clave. Corrige antes de renderizar.
7. **Render**: `python3 kit/proedit.py edl.json salida.mp4`. Monta el audio aparte con ffmpeg.
8. **Control de calidad** (abajo) y entrega.

## Control de calidad

| Revisa | Cómo | Debe dar |
|---|---|---|
| Ritmo | Lista de `dur` del EDL | Mediana 12–16; ningún plano fijo de más de 30 sin moverse |
| Recursos | Cuenta acentos y transiciones | Uno cada 36–72 cuadros, sin repetir consecutivos |
| Subtítulo | Hoja de contacto | ≤4 palabras, la primera palabra no se mueve al llegar las demás |
| Arranque de frase | Compara `f` de cada `new` con los inicios de plano | Coincide ±1 cuadro en la mayoría |
| Color | 8 cuadros a tamaño real | Negros casi puros, material sin blancos quemados, viñeta visible |
| Material real | Mira los planos de video | Sin zoom ni paneo añadidos |
| Paridad (si hay referencia) | HyperFrames `measure energy` y `measure look` contra la referencia | r > 0.8 con desfase 0; contraste y saturación ×0.9–1.1 |
| Formato | Hoja de contacto en el formato de entrega (16:9 o 9:16); en 9:16 `caption_style.size` 0.036 y títulos a la mitad | Nada se sale del cuadro ni del área segura |

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, seis momentos del ejemplo en 16:9; abajo, los mismos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El estilo se midió en 16:9, pero el kit lo compone igual en vertical para Reels, TikTok y Shorts.

- **Cómo pedirlo:** `"w": 1920, "h": 1080` (o `"formato": "16:9"`) y `"w": 1080, "h": 1920` (o `"formato": "9:16"`). La demo: `python3 build_edl.py --formato 9:16` → `edl_916.json`.
- **Tamaños:** subtítulo y `title` son fracción del alto; en 9:16 van a `size` 0.036 y títulos a la mitad (0.2 → 0.1, 0.135 → 0.09). Contador, tablero de fechas, marca con puntos y cierre se miden sobre el lado corto y no hay que tocarlos.
- **Composición que cambia sola:** losetas 4×8, pantalla partida en dos filas, tablero de fechas apilado, ventana 4:3 al 94 % del ancho.
- **Composición que cambias tú en el EDL:** el encuadre de cada foto (`x`, `y`, `s` de `foto_viva`), la altura del subtítulo cuando hay contador (0.56) y el tamaño del título de una palabra (0.235 → 0.098). `ap_tarjeta`, `tarjetas_tunel` y `muro_tarjetas` se acomodan solas a lo alto.
- **Área segura vertical:** texto entre x 0.07–0.93 e y 0.13–0.76; `caption_style.max_w` 0.86.
- El material 16:9 se recorta al centro: elige planos con el sujeto centrado o mueve `cam.x` (×3.16 respecto al valor horizontal).

## Adaptación a AI Lab School

- Tipografía Montserrat; marca en naranja, negro y blanco: usa look `ailab` en planos de acento y naranja `#ff7a1a` en puntos, barras y cierre.
- El título en pantalla va solo en el gancho.
- Llamada a la acción: comentar y seguir la cuenta.
- Sin golpes de zoom repetidos: el empuje exponencial se usa 1–2 veces por video.
- Noticias y tendencias: material real de la noticia en las tarjetas inclinadas y cifras como contador o barras.

## Qué cambió (25 dic 2026)

- El ejemplo es otro: antes, archivo en blanco y negro de los 50, oscuro y con poco en cuadro; ahora, material moderno a color de la NASA y ESA/Webb. Medido contra el reel en los primeros 25 s: movimiento por cuadro 14.2 (reel 13.7), saturación 124 (123), luz media 59 (67).
- Escenas nuevas o abiertas a tu material: la tabla de arriba.
- El archivo viejo (`clip_*`, `still_*` y `extra/` en `examples/demo-hipercorte/src`) queda solo para la reconstrucción medida; el ejemplo ya no lo usa.
- **Lo que sigue por debajo del reel**: el reel tiene rostros en primer plano y tomas propias filmadas; aquí no hay rostros a propósito (nadie identificable) y la luz media queda un poco más baja.

## Lo que no se copia

Personas, marcas, logotipos, textos y el material del video de referencia. Se reutiliza la gramática: ritmo, recursos, tamaños, curvas y paleta.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien una portada o un gancho de una frase; después, algo lento: cita, cabeza parlante o una toma larga. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** Deja respirar una ráfaga: una sola cifra quieta después de 15 cortes pega más que otro corte.
   ```json
   {"pieza": "dato", "dur": 54, "valor": 200, "sufijo": "", "texto": "planos en *cincuenta* segundos", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "montaje-documental-hipercorte"}
   ```
2. **Línea de tiempo.** Ubica al que mira en el tiempo antes de volver a acelerar.
   ```json
   {"pieza": "linea", "dur": 192, "hitos": [{"cuando": "1956", "texto": "Le ponen nombre a la *inteligencia artificial*"}, {"cuando": "1997", "texto": "Una máquina gana al campeón de ajedrez"}, {"cuando": "2022", "texto": "Cualquiera puede *platicar* con una"}], "piel": "montaje-documental-hipercorte"}
   ```
3. **Pregunta.** Cierra una secuencia y abre la siguiente con la pregunta que el montaje dejó en el aire.
   ```json
   {"pieza": "pregunta", "dur": 48, "texto": "¿Y quién *decide* ahora?", "piel": "montaje-documental-hipercorte"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-documental-hipercorte", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua edit-documental-hipercorte
python3 scripts/kit/bloques.py --combina edit-documental-hipercorte
```

- **Pega directo con**: `montaje-tipografia-gigante`, `montaje-tarjetas-apiladas`, `siluetas-alto-contraste`, `video-ensayo-perfil-biografico`, `montaje-cabeza-parlante-cortes`.
- **Con puente**: `montaje-biografia-texto-grande`, `siluetas-tipografia-experimental`, `motion-tipografia-retro-editorial`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
