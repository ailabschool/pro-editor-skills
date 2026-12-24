---
name: video-ensayo-perfil-biografico
description: Úsala para editar por código un video-ensayo biográfico de cortes rápidos con subtítulo de 1–3 palabras con halo, tarjetas, título rojo gigante, virados por plano, foto sobre blanco con haz de luz, palabra sola sobre blanco, collage verde, billetes, carta y logo de rombos de luz; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Video-ensayo «perfil biográfico»

Referencia medida: Instagram De9yb6rMm2s (82.7 s, 16:9, 24 fps). Mediciones en `references/analisis.md`, una ficha por técnica en
`references/escenas.md`, motor en `references/EDL.md`.
Motor: `scripts/kit/proedit.py` (EDL JSON → MP4) + plugin `scripts/kit/fx/pb_perfil_biografico.py`.
Ejemplo con todas las técnicas: `scripts/examples/perfil_biografico/` (24.1 s, 34 planos; genera también `edl_ailab.json` en 9:16; con `--formato` la base en 9:16 y el AI Lab en 16:9).

Solo cubre lo visual. La voz y el audio van aparte; los cuadros de `caps` salen de los tiempos de la voz (palabras.json).

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/perfil_biografico`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Reglas medidas (no improvisar)
- **Ritmo:** plano mediano de 9 cuadros (0.38 s), media 0.65 s. Uno de cada seis planos dura 2 cuadros (destello, negativo o
  negro con subtítulo). Las cabezas parlantes aguantan 1–5 s; todo lo demás, menos de 1 s.
- **Corte seco** en más del 95 %. Acentos: blanco de 1 cuadro, negativo de 2–4 cuadros, negro con subtítulo de 2–5 cuadros,
  barrido borroso de 1 cuadro al entrar a un marco.
- **Subtítulo:** 1–3 palabras, nunca más. Inter Bold, tracking −0.055, em 0.079 del alto, centro (0.50, 0.471), blanco con halo
  (corto + luz ancha), sin sombra dura, sin animación: aparece y cambia por corte, 2.2–2.6 cambios por segundo. **Cambia con
  la voz y cruza los cortes sin moverse.** La frase se arma palabra por palabra («Él» → «Él probó») y luego se reemplaza.
- **Subtítulo en diálogo:** baja a y 0.65 y mezcla cursiva serif fina (lo dicho de paso) con negrita (la palabra que importa).
- **Palabra clave grande:** ×2.35, mismo halo más fuerte, una cada 6–10 s como máximo.
- **Sobre fondo claro** (billetes, blanco): subtítulo negro #0a0a0a sin halo.
- **Virado = un plano, no una escena.** Negativo cian 4 cuadros; rojo o verde 11–17 cuadros; nunca dos virados iguales seguidos.
- **Marco con haz de luz:** foto al 60 % × 60 % (x 0.20–0.80, y 0.22–0.825) sobre blanco puro con dos cuñas grises fijas con grano
  (gris 103). Llega a 1.18× y se asienta en 8 cuadros. El haz no se mueve. Antes, 4 fotos chicas con esquinas, 3 cuadros cada una.
- **Título rojo gigante:** una palabra, 0.84 del ancho × 0.50 del alto, #f0121a, sobre plano oscuro, 22 cuadros. Una vez por video
  (la carta lo retoma al final, más chico).
- **Palabra sola sobre blanco:** negra, em 0.172, gastada; la figura llena el cuadro y se encoge en 7 cuadros antes de que entre la palabra.
- **Billetes:** encuadre nuevo cada 2 cuadros durante ~2 s (12 cortes por segundo), siempre con una cifra grande y la orilla del billete.
- **Logo:** 26 cuadros gigante (2.7×) con franja de luz que cruza → corte seco a tamaño final → 52 cuadros → fundido de 20.
- **Acabado:** viñeta 0.30, grano 0.03, contraste 1.12, saturación 1.15. Las escenas blancas, negras y generadas van con `clean: true`.

## Técnicas → función

| Técnica (segundo en el original) | Registro | Clave |
|---|---|---|
| Subtítulo con halo, cursiva serif, grande, negro (todo el video) | GFX | `pb_sub` |
| Título rojo gigante (3.4) | GFX | `pb_titulo_rojo` |
| Virados negativo cian / rojo / verde / verde claro / bar (4.6, 8.0, 26.7, 52.5) | POST | `pb_tinte` (`pre: true`) |
| Pantalla de tubo (64.9) | POST | `pb_tv` |
| Gancho de columnas de tarjetas (0.0) | SHOTS | `pb_columnas` |
| Mosaico que se destapa (4.9) | SHOTS | `pb_mosaico` |
| Foto sobre blanco con haz de luz + ráfaga con esquinas (9.9, 29.9) | SHOTS | `pb_marco_luz` |
| Fotocopia ruidosa (28.5) | SHOTS | `pb_textura` |
| Palabra sola sobre blanco con figura (45.8) | SHOTS | `pb_palabra` |
| Collage de recortes sobre verde (51.3) | SHOTS | `pb_collage` |
| Billetes cada 2 cuadros (57.8) | SHOTS | `pb_billete` |
| Carta con título rojo (63.6) | SHOTS | `pb_carta` |
| Logo de rombos de luz (69.8) | SHOTS | `pb_logo` |
| Ojo macro (38.3), negro con subtítulo, blanco de 1 cuadro | motor | plano normal · `"src": "black"` · `"accent": ["white"]` |

Parámetros y JSON de cada una: `references/escenas.md`.

## Receta
1. **Guion** (biografía de una persona fallecida, ficticia o de una idea): frases de 1–3 palabras por golpe. Marca la palabra grande
   (una por bloque), las citas en `_cursiva_` y dónde van el título rojo, el nombre (marco con haz de luz) y el remate (carta).
2. **Material:** 5–6 planos de personas (para marco, diálogo, collage y fotocopia), 4–6 de contexto para las ráfagas, 9 retratos
   o fotos para el gancho, un ojo. Solo dominio público o propio; anótalo en `CREDITS.md`. Para el collage hacen falta mattes
   (MediaPipe selfie_segmenter → video blanco/negro con el mismo nombre + `_matte`).
3. **EDL:** copia `scripts/examples/perfil_biografico/build_edl.py`. `plano(dict, subs)` agrega el plano y sus subtítulos con cuadros
   locales; el subtítulo global se arma solo. Mantén las duraciones del ejemplo (son las medidas) y cambia textos y fuentes.
   Pon `"look": "none"` (lo hace `plano`) y los virados con `pb_tinte` + `pre: true`.
4. **Orden que funciona** (el del original): tarjetas → lugar/idea en grande → título rojo → negativo → mosaico → ráfagas →
   virado rojo → marco con nombre → diálogo → virado verde → fotocopia («pero había un problema») → negro + ojo →
   palabra sobre blanco → collage → billetes → carta → tubo → negro → logo.
5. **Previsualiza** con `python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 6` y cuadros sueltos con `--still N out.png`.
   Render final: `python3 ../../kit/proedit.py edl.json salida.mp4` (≈ 2 min por 24 s en 2 núcleos).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

```bash
python3 build_edl.py                   # edl.json (base 16:9) y edl_ailab.json (AI Lab School 9:16)
python3 build_edl.py --formato 9:16    # edl_916.json        (base en vertical, 1080×1920)
python3 build_edl.py --formato 16:9    # edl_ailab_169.json  (AI Lab School en horizontal, 1920×1080)
```

En un EDL a mano pon `"w"`/`"h"` (o `"formato": "9:16"`). Si no das el valor, el plugin usa el de su formato:

| Valor (fracción del alto salvo nota) | 16:9 | 9:16 |
|---|---|---|
| `pb_sub` `size` (em) | .079 | .036 (≈ .064 del ancho) |
| `pb_titulo_rojo` `w` × `alto` | .84 × .50 | .92 × .20 |
| `pb_columnas` `filas` / `pb_mosaico` `cols`×`rows` | 1 / 3×2 | 2 / 2×3 |
| `pb_marco_luz` `rect` y haz | [.20, .22, .80, .825], cuñas en diagonal | [.09, .36, .91, .64], cuñas arriba y abajo |
| `pb_palabra` `size` | .172 | .085 |
| `pb_billete` `zoom` | [1.7, 2.9] | [3.2, 5.0] |
| `pb_carta` `cx`, `tx`, `alto`, `ancho_max` | .345, .49, .25, .40 | .24, .44, .11, .50 |
| `pb_collage` `alto` de la persona / `pb_logo` `escala` | .92 / .70 | .56 / .50 |
| Subtítulo de diálogo `y` · CTA de marca `y` · rótulo del logo `texto_y` | .65 · .90 · .80 | .60 · .74 · .64 |

Protecciones: el subtítulo se acota a 0.055–0.085 del lado corto y se reduce si pasa de 0.92 del ancho; el título rojo no se
deforma más de 0.9–1.7× y la palabra sola nunca pasa de 0.92 del ancho. Un EDL escrito para el otro formato no truena, pero
la composición buena sale de `build_edl.py --formato`.

## QA
- Ningún subtítulo con más de 3 palabras ni dos cambios a menos de 4 cuadros.
- El subtítulo no salta de lugar en los cortes (solo baja en los planos de diálogo y vuelve).
- Sobre blanco o billete el subtítulo es `negro`; sobre negro se ve el halo como foco.
- Los virados no tiñen el subtítulo (si se tiñe, falta `pre: true`).
- En el marco, la foto queda dentro del haz blanco y las cuñas no tocan la cara.
- En el collage el recorte no trae manchas sueltas (revisa el matte) y la persona queda sobre el círculo.
- El billete, la carta y el logo son los propios del plugin: no pegar billetes reales con retratos ni marcas ajenas.
- Paridad con `npx hyperframes measure energy|look|cuts`: referencia de la reconstrucción r 0.67, lag 0, movimiento ×0.90, 46 cortes en 24 s.

## Versión AI Lab School (9:16)
`build_edl.py` escribe `edl_ailab.json` (1080×1920) con estas reglas ya aplicadas:
- **Montserrat ExtraBold** en el subtítulo (`"fuente": "ExtraBold"`, tracking −0.035, `gastado` 0), `size` 0.036.
- **Naranja #ff7a1a / negro / blanco:** palabra grande y títulos (`pb_titulo_rojo`, `pb_carta`) en naranja; el resto blanco sobre negro.
- **Título en pantalla solo en el gancho** («BIOGRAFÍA DE UNA IDEA», 46 cuadros sobre las tarjetas).
- **Sin zooms repetidos:** cámara quieta en todos los planos (`cam.s` fijo) y `crece: 0` en el título.
- Geometría vertical: `filas: 2` en las tarjetas, mosaico 2×3, marco `rect` [0.09, 0.36, 0.91, 0.64] con las cuñas arriba y abajo,
  collage con `alto` 0.56, billete con `zoom` [3.2, 5.0], palabra sobre blanco `size` 0.085.
- **Cierre:** logo de rombos con «AI LAB SCHOOL» y CTA en el subtítulo: «Comenta IDEA» (naranja) → «y síguenos», a y 0.74.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien la foto sobre blanco; después, metraje de archivo a cuadro completo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Línea de tiempo.** Su línea, en tres fechas.
   ```json
   {"pieza": "linea", "dur": 132, "hitos": [{"cuando": "1972", "texto": "Hijo de *nadie* famoso"}, {"cuando": "1995", "texto": "Lo despiden"}, {"cuando": "2008", "texto": "Lo *contratan* de vuelta"}], "piel": "video-ensayo-perfil-biografico"}
   ```
2. **Comparación.** Lo que valía contra lo que vale.
   ```json
   {"pieza": "comparacion", "dur": 84, "a": {"valor": 50, "sufijo": " USD", "texto": "la primera venta"}, "b": {"valor": 2, "sufijo": " M", "texto": "la última"}, "piel": "video-ensayo-perfil-biografico"}
   ```
3. **Cita.** Lo que dijo, con su retrato.
   ```json
   {"pieza": "cita", "dur": 90, "texto": "Me fui *antes* de que me corrieran.", "autor": "Nombre", "cargo": "entrevista", "piel": "video-ensayo-perfil-biografico"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "video-ensayo-perfil-biografico", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua video-ensayo-perfil-biografico
python3 scripts/kit/bloques.py --combina video-ensayo-perfil-biografico
```

- **Pega directo con**: `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `montaje-documental-archivo-tipografico`, `siluetas-alto-contraste`, `cabeza-parlante-texto-lateral-tv`.
- **Con puente**: `montaje-palabra-centrada-viaje`, `montaje-biografia-texto-grande`, `comparativa-boceto-final`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
