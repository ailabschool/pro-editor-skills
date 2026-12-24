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
2. **Comprueba tu máquina**: `python3 kit/verificar.py examples/demo-hipercorte` debe terminar en «Todo listo» (su material viene en el repo).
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
4. **Material**: stock o archivo con licencia clara (ver `public-domain-footage-sourcing`, `material-real-video`). Mínimo 720p; lo de archivo a 480p solo en planos cortos o en tarjetas.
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

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El estilo se midió en 16:9, pero el kit lo compone igual en vertical para Reels, TikTok y Shorts.

- **Cómo pedirlo:** `"w": 1920, "h": 1080` (o `"formato": "16:9"`) y `"w": 1080, "h": 1920` (o `"formato": "9:16"`). La demo: `python3 build_edl.py --formato 9:16` → `edl_916.json`.
- **Tamaños:** subtítulo y `title` son fracción del alto; en 9:16 van a `size` 0.036 y títulos a la mitad (0.2 → 0.1, 0.135 → 0.09). Contador, tablero de fechas, marca con puntos y cierre se miden sobre el lado corto y no hay que tocarlos.
- **Composición que cambia sola:** losetas 4×8, pantalla partida en dos filas, tablero de fechas apilado, ventana 4:3 al 94 % del ancho.
- **Composición que cambias tú en el EDL:** tarjetas más anchas (`w` 0.46 → 0.66) y repartidas a lo alto; título de apertura bajo la tarjeta; barras del tablero en x 0.12–0.6 con base en y 0.76; cierre con `sting` en x 0.17 y nombre en x 0.28.
- **Área segura vertical:** texto entre x 0.07–0.93 e y 0.13–0.76; `caption_style.max_w` 0.86.
- El material 16:9 se recorta al centro: elige planos con el sujeto centrado o mueve `cam.x` (×3.16 respecto al valor horizontal).

## Adaptación a AI Lab School

- Tipografía Montserrat; marca en naranja, negro y blanco: usa look `ailab` en planos de acento y naranja `#ff7a1a` en puntos, barras y cierre.
- El título en pantalla va solo en el gancho.
- Llamada a la acción: comentar y seguir la cuenta.
- Sin golpes de zoom repetidos: el empuje exponencial se usa 1–2 veces por video.
- Noticias y tendencias: material real de la noticia en las tarjetas inclinadas y cifras como contador o barras.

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
