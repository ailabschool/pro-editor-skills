---
name: montaje-cabeza-parlante-cortes
description: Úsala para editar por código un video-ensayo de cabeza parlante con cortes de apoyo cada 1–3 s (grabados, pinturas, mapas, páginas, artículo web, chat, celular), subtítulo de 1–3 palabras que cambia de lugar, palabra roja o cursiva y texto detrás de la persona; en 16:9, 9:16 o el 4:3 de la referencia. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Montaje «cabeza parlante con cortes de apoyo» (video-ensayo)

Referencia medida: Instagram DbDyLzSRqMI (90.6 s, 1440×1080, 24 fps). Mediciones completas en `references/analisis.md`,
una ficha por técnica en `references/escenas.md`, motor en `references/EDL.md`.
Motor: `scripts/kit/proedit.py` (EDL JSON → MP4) + plugin `scripts/kit/fx/cc_cabeza_cortes.py`.
Ejemplo que muestra todas las técnicas: `scripts/examples/cabeza_cortes/` (25.9 s, 23 planos).

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: el paquete no incluye todos sus clips (la ficha de origen no trae una marca explícita de dominio público, así que no se redistribuyen). Corre `python3 scripts/kit/material.py scripts/examples/cabeza_cortes`: los baja de archive.org y los corta igual que el original. Sirven para probar; para publicar usa tu propio material (ver `CREDITS.md`).
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/cabeza_cortes`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La persona no se recorta, o el texto no pasa por detrás | No está MediaPipe o no pudo bajar su modelo | `pip install mediapipe` y corre una vez con internet |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Reglas medidas (no improvisar)
- **Corte**: media 0.89 s por plano, mediana 0.75 s; cabeza 1–3 s, apoyos 0.25–1.25 s; ráfagas de 6 cuadros solo en el gancho.
- **Proporción**: ~30 % del tiempo en la cabeza, ~70 % en apoyos. Patrón cabeza (1–2 s) → 2–6 apoyos → cabeza.
- **Todas las entradas por corte seco.** Nada de disolvencias ni transiciones. Movimiento solo: empuje lento ≤ 3 %/s en apoyos,
  **empuje seco** de la cabeza (×1.15–1.2 durante 2–3 cuadros o un plano entero ×1.1), reencuadres secos cada **4 cuadros**.
- **Cabeza**: plano medio frontal, cara centrada, fondo desenfocado cálido (máscara MediaPipe + desenfoque 1 % del ancho).
- **Subtítulo**: 1–3 palabras que se reemplazan cada 8–15 cuadros (~2.4 palabras/s). Inter 800, **0.084 H**, tracking −0.05,
  blanco con sombra 55 %. Sobre la cabeza en **y 0.718**; a los lados de la cara x 0.2/0.8; en pinturas y 0.37–0.51.
  Sobre papel o pantallas claras: #141414 sin sombra. En grabados se **apilan** 4–5 líneas a la derecha de la cara (x 0.60).
- **Acentos**: una palabra roja #dc2d21; remate en cursiva caligráfica (Great Vibes 0.17 H, y 0.52); etiqueta lateral pequeña
  (0.053 H, x 0.19); número grande junto a palabra (0.19 H); número vertical girado 90° en el borde derecho (0.135 H).
- **Texto detrás de la persona**: solo en palabras laterales que la mano/hombro tapan (`detras: true`).
- **Etalonaje**: sin bloom ni aberración, grano ≤ 0.02, viñeta 0.18, saturación ×0.74, contraste 1.06.

## Técnicas → función / EDL
| Técnica | EDL |
|---|---|
| Cabeza con fondo desenfocado cálido | `{"scene":"cc_cabeza","src":"clip.mp4","in":3.0,"s":1.0,"blur":.010}` (`"color":"natural"` si la fuente ya es a color) |
| Empuje seco | plano `cc_cabeza` de 2–3 cuadros con `"s":1.18` + el mismo plano a `s:1.0` (in continuo) |
| Subtítulo / apilado / rojo / cursiva / vertical / detrás | GFX `cc_texto` con `items:[{t,at,until,x,y,size,kind:"black"|"script",color,anchor,rot,detras}]` |
| Número relleno de pintura sobre la pintura en negativo | `{"scene":"cc_negativo_numero","img":..,"numero":"1956","at":6,"planeta":..}` |
| Grabado en tira / primer plano sobre papel arrugado | `{"scene":"cc_papel","capas":[{img,crop,box:[cx,cy,w,h|null],mezcla:"multiplicar",sombra:0}]}` |
| Flecha roja a mano | GFX `cc_flecha` `{x,y,size,start}` |
| Reencuadres secos cada 4 cuadros | capa con `"pasos":[[4,box],[8,box]]` |
| Mapa rasgado con pines | capa `"borde":"rasgado"` + `"pines":[{x,y,at}]` |
| Pila de páginas | varias capas con `at` cada 4 cuadros y `sombra:.4` |
| Libros que vuelan (montón / chorro) | GFX `cc_libros` `modo:"monton"|"chorro"`, `n`, `cada`, `zona`, `vel` |
| Artículo web con desenfoque de bordes | `{"scene":"cc_articulo","img":..,"dof":.8,"cam_s":[1.12,1.15]}` |
| Resaltado progresivo azul | `cc_articulo` `"modo":"resaltado","frase":..,"hl_at":3,"hl_fin":44` |
| Celular que sale con video | GFX `cc_telefono` `{x:[.72,1.3],frames:9,video,rz:-14}` |
| Chat de los 2000 que se escribe | `{"scene":"cc_chat","escribe":"..","cps":.6}` |
| Mano de alambre girada | `{"scene":"cc_alambre","rz":28}` |
| Pintura girada con esquinas negras | plano normal `"cam":{"s":[.99,.99],"rz":[-8,-8]}` |

Todo plano lleva `"look":"none"` (si no, el motor aplica `teal`).

## Receta
1. Guion → lista de frases de 1–3 palabras con su cuadro. Marca qué palabra va en rojo y cuál es el remate en cursiva.
2. Por cada idea concreta del guion elige un apoyo (pintura, grabado, mapa, documento, pantalla); deja la cabeza solo para
   transiciones y remates (~30 %).
3. Copia `scripts/examples/cabeza_cortes/build_edl.py` y edita la lista `shots` (helpers `head()`, `img()`, `texto()`, `T()`, `sec()`).
4. `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still N out.png` para revisar; luego
   `nice python3 ../../kit/proedit.py edl.json out.mp4` (~3 min para 26 s en 2 núcleos).
5. Material: solo dominio público (Met Open Access API v1.1, archive.org Prelinger/NASA) o dibujado por código. Anota todo en `CREDITS.md`.
   Pantallas (artículo, chat, celular) siempre dibujadas con textos propios: nunca capturas reales, logos ni noticieros.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- Cómo pedirlo: `python3 build_edl.py --formato 16:9` → `edl_169.json` (1920×1080); `--formato 9:16` → `edl_916.json` (1080×1920); sin argumento, el 4:3 medido (`edl.json`, 1440×1080). En un EDL propio: `"w"`/`"h"` o `"formato": "9:16"`, y **`"adapta": true` en cada gráfico `cc_*`**.
- `"adapta": true` (lo pone `build_edl.py` en los dos formatos nuevos) hace que `cc_texto`, `cc_libros` y `cc_flecha` midan en vertical fracción de 1.15 × ancho (subtítulo 0.084 → 104 px) y que ningún texto pase de 0.94 del ancho ni se salga del cuadro (se reduce y se recorre solo; `"libre": true` en el elemento lo evita). Sin la clave los gráficos miden fracción del alto, como siempre: los EDL ya calibrados a mano no cambian.
- `cc_papel`: una caja sin alto (`[cx, cy, w, null]`) mide sobre alto × 4/3 en 16:9 y sobre el ancho en 9:16; con alto conserva la proporción que tenía en 4:3 (el mapa 0.50×0.90 queda de 972×1313 en vertical) y los pines la siguen. A cuadro completo (1×1) recorta en vez de estirar.
- `cc_articulo` en vertical dibuja la página «móvil»: título en dos renglones, tarjeta con imagen a todo el ancho, un hueco en blanco para el rótulo (`"hueco": 170`) y el texto debajo; la vista se centra sola en la tarjeta o en la frase resaltada (`"vista": [x, y, zoom]`, `"vista_y": 0.40`).
- `cc_chat` en vertical deja el registro como franja a la izquierda y el chat ocupa el ancho. `cc_alambre` conserva su proporción 4:3 girada. `cc_negativo_numero` reduce el número para caber en el ancho. `cc_telefono` (con `adapta`) no pasa de ~media pantalla de ancho.
- Composición del 9:16 de ejemplo (`F(nativo, vertical)` en `build_edl.py`): lo que iba lado a lado se apila — retrato arriba (`[.5, .32, .6]`) y las 4 palabras debajo alineadas a la izquierda en x 0.20 (y 0.585–0.75); «100 alumnos» en x 0.22; «2.000.000» girado en x 0.93; «el / Aprendizaje» en dos renglones centrados; todo el texto entre 0.19 y 0.76 del alto (área segura).
- En 16:9, `build_edl.py` cierra hacia el centro (× 0.75) las x de los planos de papel para conservar la distancia medida entre imagen, texto y flecha; el resto de los planos llena el ancho tal cual.

## QA
- `npx hyperframes measure cuts` del resultado: planos de 0.25–2 s, media ≈ 0.9 s; ningún corte con transición.
- Stills de 3 planos de cabeza: subtítulo en y ≈ 0.72, 1–3 palabras, letras casi tocándose; nunca dos frases a la vez.
- Palabra `detras`: comprobar que la máscara solo tapa donde hay cuerpo (si tapa toda la palabra, muévela al lado).
- Papel: el grabado en `multiplicar` no debe dejar rectángulo blanco; el mapa rasgado lleva sombra.
- `measure look --compare` contra la referencia: `same_look: true`.
- Paridad del ejemplo contra el original: energy r 0.883, lag 0, cortes 23/23 (20 a ±1 cuadro), same_look true.

## Versión AI Lab School
- Tipografía **Montserrat**: en `cc_texto` usa `"kind":"montserrat"` (ExtraBold; `"montserrat-Black"` para el número) en lugar de `"black"`;
  blanco / negro; la palabra de acento en **naranja #ff7a1a** en vez de rojo (también la flecha y el resaltado).
- **Título en pantalla solo en el gancho** (primer apoyo tipo «número relleno de pintura»); después, solo subtítulo.
- **Sin zooms repetidos**: un solo empuje seco de cabeza por video; el resto, cortes.
- Pantallas dibujadas con temas de IA (artículo sobre aprendizaje automático, chat con un asistente genérico, celular con un reel propio).
- Cierre: cabeza a cámara con CTA de **comentar y seguir** (p. ej. «Comenta AGENTE» en cursiva naranja + «Sígueme para más» en Montserrat).

## Limitaciones conocidas
- La cabeza del ejemplo es un conferencista de 1960 en B/N coloreado en cálido (640×480): con material propio a color usa `"color":"natural"`.
- Libros, celular y manos son ilustración simple por código (CASI en paridad); mapa del ejemplo es mundial a color.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el gancho dicho a cámara; después, una toma de apoyo de al menos dos segundos. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Cita.** Quien habla cita a alguien: dale su propia pantalla en vez de leerlo a cuadro.
   ```json
   {"pieza": "cita", "dur": 140, "texto": "Lo que se mide se puede *mejorar*, si alguien lo mira.", "autor": "Nombre del autor", "cargo": "de dónde sale la frase", "piel": "montaje-cabeza-parlante-cortes"}
   ```
2. **Capítulo.** Marca el cambio de tema para que el corte no parezca error.
   ```json
   {"pieza": "capitulo", "dur": 54, "numero": 2, "de": 3, "titulo": "Lo que *nadie* explicó", "etiqueta": "Parte", "piel": "montaje-cabeza-parlante-cortes"}
   ```
3. **Dato.** El dato que sostiene el argumento, separado de la cara.
   ```json
   {"pieza": "dato", "dur": 60, "valor": 2, "sufijo": "", "texto": "de cada *tres* lo abandonan", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "montaje-cabeza-parlante-cortes"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-cabeza-parlante-cortes", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua montaje-cabeza-parlante-cortes
python3 scripts/kit/bloques.py --combina montaje-cabeza-parlante-cortes
```

- **Pega directo con**: `cinematic-journal-handwriting`, `cabeza-parlante-texto-lateral-tv`, `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `siluetas-alto-contraste`.
- **Con puente**: `montaje-biografia-texto-grande`, `comparativa-boceto-final`, `documental-filosofia-grabado`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
