---
name: siluetas-tipografia-experimental
description: "Úsala para editar por código un video musical/ensayo experimental de siluetas y tipografía gigante: una palabra por golpe con video dentro de las letras, siluetas de color plano delante o detrás del texto, figuras luminosas, bocetos técnicos, HUD fijo en las esquinas y negativos de 1–2 cuadros; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Siluetas + tipografía experimental

Estilo medido cuadro por cuadro en dos reels del mismo creador (Instagram Dfph8HIJt_d, 25.6 s, y DXB-_QLCAEs, 13.9 s; 1916×1078, 30 fps) y
reconstruido con los mismos tiempos: 20.6 s del primero (cuadros 35–497 y el cierre 648–766) y 7.4 s del segundo (cuadros 23–245).
HyperFrames: movimiento r 0.876 (Dfph) y 0.974 (DXB) con desfase 0 y la misma cantidad de movimiento (0.89 / 0.92); el look sale algo más claro y con menos contraste (tabla en `references/analisis.md`). Solo visual: sin voz ni audio.

**La idea**: un collage de golpes. Cada palabra de la frase llena el cuadro durante 4–19 cuadros y mientras dura cambia lo que hay **dentro** o
**detrás** de las letras. Entre palabras: una silueta recortada de color plano, figuras humanas que flotan (luminosas sobre negro o de tinta sobre
blanco), un boceto técnico o una cuadrícula con farol, casi siempre 1–5 cuadros. Un HUD pequeño en las esquinas no se mueve nunca y da la unidad.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: el paquete no incluye todos sus clips (la ficha de origen no trae una marca explícita de dominio público, así que no se redistribuyen). Corre `python3 scripts/kit/material.py scripts/examples/siluetas_tipo`: los baja de archive.org y los corta igual que el original. Sirven para probar; para publicar usa tu propio material (ver `CREDITS.md`).
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/siluetas_tipo`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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

## Qué hay en la skill

- `scripts/kit/proedit.py` + `scripts/kit/fx/sx_siluetas_tipo.py`: motor y plugin (escenas `sx_palabra`, `sx_figuras`, `sx_boceto`, `sx_cuadricula`,
  `sx_cono`; gráficos `sx_hud`, `sx_frase`, `sx_fade`, `sx_bokeh`; post `sx_rgb`, `sx_smear`).
- `scripts/examples/siluetas_tipo/`: `build_edl.py` (genera `edl.json`, `edl_b.json`, `edl_ailab.json`), `hacer_matte.py`, `src/` y `CREDITS.md`.
- `references/analisis.md` (mediciones y paridad), `references/escenas.md` (todas las claves), `references/EDL.md` (motor).

## Reglas medidas

1. **30 fps; medido en 16:9 (también sale en 9:16).** Corte seco siempre; ninguna disolvencia. 3 cortes por segundo en el tramo de palabras; planos de relleno de 1–5 cuadros.
2. **Una palabra por golpe**, 4–19 cuadros (0.13–0.63 s). Dentro de la palabra cambia el fondo o el relleno 1–3 veces.
3. **Tamaño por número de letras** (`fit`, fracción del ancho): 2 letras 0.22–0.30 · 3 letras 0.36–0.50 · 4–5 letras 0.72–0.80 · 8–9 letras 0.93–0.96.
   Tope de alto de mayúscula `maxh` 0.42 (0.27 en palabras largas). Centro y = 0.50. Tracking −0.045.
4. **Rellenos de letra**, en este orden de frecuencia: blanco sobre negro · video o textura dentro (frío dentro, cálido fuera, o al revés) ·
   por diferencia sobre manchas blancas · negro sobre papel · degradado · solo contorno (0.007 del alto).
5. **Negativo de 1–2 cuadros** al final o a mitad de la palabra (`inv`); destello blanco o negro de 1 cuadro entre secciones. 2 por segundo como promedio.
6. **Letras alargadas**: repite la vocal 3–6 veces, dos líneas, y deslízalas desde un lado con recorridos distintos (0.55 y 1.0 del ancho en 9 cuadros;
   0.75 y 1.25 en 13). Líneas punteadas en y = 0.099 y 0.899.
7. **Silueta**: busto de 0.62–0.84 del alto apoyado abajo, x 0.47–0.60, relleno plano (negro, amarillo con resplandor, salmón, rojo, dos tintas,
   degradado). Cambia de relleno cada 2–5 cuadros sin moverse. Delante de la palabra casi siempre.
8. **Figuras**: 1 a 10 personas de cuerpo entero, alto 0.10–0.30; la misma disposición alterna luminosa/tinta. La que cae lleva corrido de 150 px.
9. **Bocetos**: 1–5 cuadros, zoom 3–25 %; alterna papel / plano luminoso / rosa.
10. **HUD fijo**: arriba-izquierda 2 líneas en x 0.017, y 0.030 y 0.052; arriba-derecha 2 líneas hasta x 0.985; logotipo de 0.074 en (0.962, 0.108);
    pie centrado en y 0.93. Mayúsculas condensadas de 0.017 del alto. Blanco; negro sobre fondos claros (automático).
11. **Frase pequeña**: minúsculas cursiva negrita amarilla #f0c81e, 0.040 del alto, y 0.865, entra con barrido en 5 cuadros; solo en el plano largo.
12. **Cierre**: plano oscuro que se apaga 4 s, frase pequeña y «[fundido a negro]» en monoespaciada de 0.022 al centro (y 0.56).
13. **Acabado**: grano 0.03, aberración 0.0012, sin viñeta, blancos a 255 (`cap: 1`). Falla RGB de 2–3 cuadros en 2–3 momentos, no más.

## Técnica → cómo se pide

| Técnica | EDL |
|---|---|
| Palabra blanca sobre negro | `{"scene":"sx_palabra","text":"MENTE","fit":0.74}` |
| Video dentro de las letras | `"fg":{"type":"video","src":"src/nubes.mp4","look":{"stops":[...]}}` + `"bg":{"type":"tex","kind":"sol"}` |
| Textura dentro / fuera | `"fg":{"type":"tex","kind":"hielo"}`, `"bg":{"type":"tex","kind":"fuego"}` |
| Degradado en letras | `"fg":{"type":"grad","stops":[[0,"#0a44b0"],[0.5,"#39b4ff"],[1,"#fff"]]}` |
| Palabra por diferencia | `"fg_diff":true` con `deco_back` de `petalos` o `trazo` blancos |
| Solo contorno | `"outline":0.007` |
| Tipografía que rota | `"fonts":["round","black","script","slab"],"font_hold":2` |
| Letras alargadas en 2 líneas | `"text":["PREGUUUNTAS","MEJOOORES"],"slide":{"from":[0.75,1.25],"frames":13}` + `deco_back` `punteadas` |
| Silueta delante / detrás | `"sil":{"matte":"src/silueta_matte.mp4","h":0.84,"fill":"#c81e2a"}` / `"front":false` |
| Silueta a dos tintas, degradado, resplandor | `"fill":{"type":"poster","hi":"#e8a83a","lo":"#f8e44a"}` · `{"type":"grad_sil","stops":[...]}` · `"glow":"#fff22a"` |
| Etiqueta tecleada con caja | `"label":{"text":"a fondo","box":true,"type_frames":8}` |
| Tinta, estrellas, sol | `"deco":[{"type":"tinta"},{"type":"estrellas","n":6},{"type":"sol","fill":{"type":"tex","kind":"sol"}}]` |
| Figuras luminosas / de tinta | `{"scene":"sx_figuras","mode":"glow","figs":[...],"light":{...}}` / `"mode":"tinta","spot":[0.5,0.3,0.06,0.9]` |
| Boceto técnico | `{"scene":"sx_boceto","kind":"pendulo","style":"lapiz"}`; `calculadora` + `papel`; `dispositivo` + `plano` |
| Cuadrícula con farol | `{"scene":"sx_cuadricula","mode":"noche"}` (`dia`, `lineas`) |
| Cono con palabra tecleada | `{"scene":"sx_cono","text":"aprende","type_frames":10}` |
| HUD | global `{"type":"sx_hud","tl":[...],"tr":[...],"bc":[...]}` |
| Frase amarilla / cierre | global `sx_frase` / `sx_fade` (`mode` `mono` o `grande`) |
| Negativo, falla, barrido | `"inv":[12,13]` · `"post":[{"type":"sx_rgb","start":2,"dur":3,"px":10}]` · `sx_smear` |

## Receta

1. Escribe la frase (12–20 palabras) y márcale el golpe a cada palabra en cuadros (del audio, si hay). Elige 2–3 palabras para alargar y una
   frase corta en minúsculas para el plano largo.
2. Consigue la silueta: un clip de dominio público de una persona de busto y `python3 hacer_matte.py clip.mp4 src/silueta_matte.mp4 selfie_segmenter.tflite 9`.
   Para letras con video: 2–3 clips de agua, nubes o fuego (ver CREDITS.md). Lo demás se genera.
3. Copia `build_edl.py`, cambia el diccionario `T` (textos) y la tabla `rows` (cuadro inicial → plano). La duración sale sola.
4. `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 8` y mira la hoja. Luego stills de cada técnica (`--still N`).
5. Un solo render final: `python3 ../../kit/proedit.py edl.json salida.mp4`.

En vertical (1080×1920) usa `python3 build_edl.py --formato 9:16` y lee «Formatos: 16:9 y 9:16».

## QA

- Cada palabra se lee en su primer cuadro (si va por diferencia, que la mancha no tape más de la mitad de las letras).
- Ningún plano de relleno dura más de 19 cuadros salvo el cono, las figuras y el plano de la frase.
- El HUD está en todos los cuadros y nunca cambia de lugar; sobre blanco se ve negro.
- Los negativos duran 1–2 cuadros y no hay dos seguidos de más de 5 cuadros.
- No hay personas identificables, logotipos ni textos del reel; todo el material está en CREDITS.md.
- `npx hyperframes measure energy REF.mp4 TUYO.mp4` y `measure look REF.mp4 --compare TUYO.mp4` si rehaces una referencia.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El estilo se midió en 16:9 (1920×1080) y sale igual de diseñado en vertical 9:16 (1080×1920).

- **Cómo pedirlo**: `python3 build_edl.py --formato 9:16` escribe `edl_916.json`, `edl_b_916.json` y `edl_ailab_916.json` (sin argumento, los 16:9 de siempre). En un EDL propio: `"w": 1080, "h": 1920` o `"formato": "9:16"`.
- **Palabra gigante**: el ajuste ya es por ancho (`fit`); en vertical sube `fit` ×1.18 (0.74 → 0.87, tope 0.9). `maxh` casi nunca limita; las palabras alargadas que en 16:9 se salen por la derecha se siguen saliendo (es el estilo).
- **Objetos** (silueta `h`, figuras, tinta, estrellas, disco, bokeh): en 16:9 son fracción del alto; en vertical el plugin usa la media geométrica de ancho y alto (1440 px): la silueta con `h` 0.78 mide 1123 px (58 % del alto). El `sol` asoma lo mismo por abajo.
- **Texto chico** (HUD, etiqueta, frase, «[fundido a negro]»): se mide contra 1.3 × lado corto y nunca pasa del 88–90 % del ancho. `sx_frase` se parte en renglones y no baja de y 0.74; ponla en `y` 0.70 (o 0.60 sobre el eclipse).
- **`sx_hud`**: esquinas dentro del 6 %–90 % del alto (fuera de la interfaz de Reels/TikTok/Shorts), logo bajo la etiqueta derecha y pie repartido en renglones.
- **`bars`** (ventana 4:3): en vertical las barras negras van arriba y abajo. **`sx_boceto`**: el dibujo se hace en un cuadrado del ancho del cuadro, centrado en `y_v` 0.45. **`sx_cuadricula`**: 14 columnas → 6. **`sx_cono`**: el cono se abre casi a todo el ancho.

## Versión AI Lab School

`edl_ailab.json` (función `ailab()` de `build_edl.py`):
- Tipografía **Montserrat Black** (`"font":"mont"`), tracking −0.045. Paleta **naranja #ff7a1a / negro / blanco**: los colores saturados se
  reducen a naranja, naranja claro #ffd9b8 y casi negro #1a0a02; las texturas frías pasan a fuego/gris.
- HUD de marca: arriba-izquierda «AI LAB SCHOOL / TIJUANA · 2026», arriba-derecha «APRENDE IA / SIN CÓDIGO», pie con la oferta en una línea; sin el logotipo geométrico
  (pon el logotipo real con un gráfico `image` del motor).
- Título en pantalla solo en el gancho (las tres primeras palabras). Sin zooms repetidos: las palabras no llevan cámara; solo los bocetos de 1–5 cuadros.
- CTA: frase «comenta IA y te mandamos el temario» en naranja sobre el plano largo, «síguenos: @ailabschool» en blanco en el cierre y la línea
  monoespaciada final «[comenta · sigue · AI Lab School]».
- Mantén 2 negativos por segundo como máximo y quita `sx_rgb` si el video lleva voz explicativa.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el arranque de la música; después, una silueta sola, sin letra, cuatro golpes. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** Un solo dato sobre el color plano.
   ```json
   {"pieza": "dato", "dur": 42, "valor": 1, "sufijo": "", "texto": "palabra por *golpe*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "siluetas-tipografia-experimental"}
   ```
2. **Pregunta.** Preguntar en voz alta, con la letra que llena el cuadro.
   ```json
   {"pieza": "pregunta", "dur": 42, "texto": "¿Bailas o *cuentas*?", "piel": "siluetas-tipografia-experimental"}
   ```
3. **Puente sin palabra.** Barras de color que cambian de plano al golpe.
   ```json
   {"puente": "", "dur": 10, "piel": "siluetas-tipografia-experimental"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "siluetas-tipografia-experimental", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua siluetas-tipografia-experimental
python3 scripts/kit/bloques.py --combina siluetas-tipografia-experimental
```

- **Pega directo con**: `transicion-rectangulos-revelado`, `recomendacion-dia-n-cartel`, `edit-motivacional-hud-palabras`, `cinematographic-text`, `portal-iris-zoom`.
- **Con puente**: `subtitulo-repartido-en-pantalla`, `motion-tipografia-retro-editorial`, `ojo-pez-texto-curvo`.
- **Evita juntarla con**: `cuaderno-mapa-mental-dibujado`, `comic-edit`, `montaje-collage-papel`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
