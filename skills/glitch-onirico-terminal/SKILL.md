---
name: glitch-onirico-terminal
description: "Úsala para editar por código una pieza experimental «glitch onírico con terminal»: franja apaisada sobre negro en 9:16 o a cuadro completo en 16:9, estrobo de 4 Hz de paisajes en blanco y negro quemados u oscuros con fallas digitales, columna de texto diminuto que se escribe sola, plataforma luminosa y contorno arcoíris. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Glitch onírico con terminal

Estilo medido cuadro por cuadro en un reel de referencia (43.5 s, 1080×1920, 60 fps) y reconstruido en 15.2 s con sus
tiempos exactos. Solo visual. Mediciones completas en `references/analisis.md`; una ficha por técnica en `references/escenas.md`.

**La idea**: no hay planos ni cortes, hay un **estrobo**. Cada cuarto de segundo aparece 0.13 s un paisaje casi sin color
(quemado, brumoso, en negativo o muy oscuro, roto por fallas digitales) y luego 0.12 s de negro. Lo único que nunca se
apaga es una columna de texto diminuto que se escribe sola, unas etiquetas numéricas sueltas y una «plataforma»
luminosa abajo a la derecha. Sirve para sueño, memoria, máquina que piensa, error, aprendizaje de una IA.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/glitch_terminal`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Qué hay en la skill

| Pieza | Dónde |
|---|---|
| Motor de edición (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia: `references/EDL.md`) |
| Plugin del estilo | `scripts/kit/fx/gt_glitch_terminal.py`: escenas `gt_escena` y `gt_cierre`; funciones `gt_aberracion`, `gt_bloques`, `gt_barrido`, `gt_mosh`, `gt_halo`, `gt_lineas`, `gt_contorno`, `gt_destello` |
| Ejemplo (15.2 s, paridad con el original) | `scripts/examples/glitch_terminal/build_edl.py` → `edl.json` |
| Versión AI Lab School (10.6 s con cierre) | el mismo `build_edl.py` → `edl_ailab.json` |
| Material | `scripts/examples/glitch_terminal/src/` (20 fotos de dominio público, 3.5 MB) y `CREDITS.md` |

```bash
pip install opencv-python numpy pillow            # y ffmpeg en el PATH
cd <skill>/scripts/examples/glitch_terminal
python3 build_edl.py
python3 ../../kit/proedit.py edl.json --still 3 prueba.png      # un cuadro
python3 ../../kit/proedit.py edl.json salida.mp4 --crf 20       # ~3 min en 2 núcleos
```

## Reglas medidas

1. **Franja**: la imagen vive solo entre y = 0.2948 y 0.7047 del alto (1080×787, casi 4:3). Lo demás es negro puro.
2. **Estrobo**: periodo de 15 cuadros a 60 fps (0.25 s): **8 de imagen + 7 de negro**, el primero empieza en el cuadro 4.
   El 91.5 % del original lo cumple. A 30 fps son 4 cuadros de imagen y 3 o 4 de negro alternados.
3. **Dentro de cada destello, tres exposiciones: 4 + 3 + 1 cuadros.** La segunda es el negativo, la versión quemada
   o la foto siguiente moshada. Sin esto se ve como diapositivas.
4. **Una foto distinta por destello** (170 en 43.5 s); de vez en cuando repite la anterior con otra exposición.
5. **Exposición repartida**: 12 % muy oscuro, 28 % medio-bajo, 44 % brumoso, 12 % quemado, 4 % blanco total.
   Negros hondos (piso de 10 % del brillo medio) con un solo resplandor y halo; viñeta fuerte salvo en las quemadas.
6. **Casi sin color**: saturación media 6/255. El color va solo en el filo de aberración rosa/verde (2–8 px) y en
   anillos rosa y menta en las altas luces. Un único momento de color pleno (0.6 s) y el contorno arcoíris al final.
7. **Texto**: columna en x = 0.520–0.662 del ancho, primer renglón a 0.151 del alto de la franja; cuerpo ~7 px a
   1080 de ancho, interlínea 0.0075 del ancho, ≤ 40 caracteres. Se escribe a **11.5 renglones/s**, llega a 34 y
   **se borra y reinicia cada 2.875 s**. Blanco sobre lo oscuro, gris (resta) sobre lo quemado. Tiene forma de
   código, pero la letra del original es una sans proporcional, no monoespaciada.
8. **Rupturas del estrobo** (lo que evita la monotonía): un sostenido de 1.6 s sin negro donde la imagen cambia cada
   0.25 s; negros de 0.6–0.7 s solo con texto; golpes de blanco total de 1–4 cuadros; un destello de lente.
   En 43.5 s hay 9. Pon una cada 4–6 s.
9. **Plataforma**: en el reel, caja en x = 0.522–0.928, y = 0.812–0.881 de la franja (en el ejemplo, la mitad de alto y cambia de
   lugar con cada página de texto: `"paginas": [{"x0","x1","y0","y1"}, …]`; el texto igual, con `{"x","y"}`); losa rayada + relieve que cambia cada ciclo.
10. **Cierre del original**: contorno luminoso con filo arcoíris que en 0.6 s se derrite y queda en manchas de color.

## Técnica → cómo se pide

Un plano `{"scene": "gt_escena", "clean": true, "dur": N, "t0": cuadro@60, "eventos": [...], "lineas": [...]}`.
Los eventos van en **cuadros del original (60 por segundo)** relativos al plano; lo que no cae en un evento es negro.

| Técnica | Clave del evento | Valores medidos |
|---|---|---|
| Foto con exposición | `"src"`, `"expo": {"gan","piso","gamma"}` | usa `expo(foto, brillo)` de `build_edl.py` con brillo 30–215 |
| Blanco total | `"tipo": "blanco", "nivel": 244` | 1–16 cuadros@60 |
| Negativo / umbral | `"neg": true` · `"umbral": 150` | |
| Halo / viñeta | `"halo": 0.3–1.0` · `"vineta": 0.55` (0.3 en quemadas) | |
| Aberración | `"ab": 2–8` (12 en el contorno) | px en total |
| Falso color | `"tinte": 0.15–0.9` · `"color": ["#ffd9ea", 0.22]` | |
| Bloques | `"bloques": [2–9, 40–160]` | cantidad, px máximos |
| Barrido vertical | `"barrido": 0.2–0.7` | |
| Datamosh | `"mosh": {"src": otra, "amp": 220–520}` | |
| Contorno arcoíris | `"tipo": "contorno", "derrite": [a, b], "sat": 0–0.9, "lleno": 0.3` | derrite 0 → 1 en 0.6 s |
| Destello de lente | `"tipo": "destello", "bruma": 38` | |
| Texto | plano: `"texto": {"fuente": "sans"\|"mono", "acento": "#hex"}` + `"lineas"` | renglón con `*` = acento |
| Etiquetas / plataforma | plano: `"etiquetas": {}` · `"plataforma": {"tintes": [...]}` | `null` las quita |
| Tirón, grano, líneas en negro | plano: `"tiron": 0.25`, `"grano": 5`, `"lineas_negro": 5` | |

## Receta

1. **Material**: 15–17 paisajes (niebla, cuevas, nubes, volcanes, ruinas, árboles solos) y **tres planos con vida**: unas
   aves, un animal que mira a la cámara y una persona a contraluz, sin cara. Reparte uno cada 5 a 7 fotos y dales los momentos largos
   (`EXTRA_B`): son los que hacen que alguien vuelva a ver la pieza. Todo de dominio público. Pasa cada
   foto por `python3 preparar_foto.py foto.jpg src/nombre.jpg [x y]`: hunde los negros y le deja un solo resplandor (es la luz del
   reel; sin eso todo queda gris parejo). Copia a `MEDIAS` el brillo medio que imprime. Pásalos a gris y recórtalos a 1080×788. Anota cada fuente en `CREDITS.md`. Fotos fijas bastan.
2. **Texto**: escribe 60–70 renglones propios con forma de código o bitácora (sangrías, renglones en blanco,
   ≤ 40 caracteres). Marca con `*` los 6–8 que llevan la idea.
3. **Ritmo**: parte de la tabla `EVENTOS` de `build_edl.py` (tiempos y brillos del original) o genera la tuya:
   destellos `(4 + 15n, 12 + 15n)` partidos en 4 + 3 + 1, con brillos repartidos como en la regla 5.
4. **Rupturas**: mete una cada 4–6 s (sostenido, negro largo, blanco, destello) y el contorno al final.
5. **Stills primero**: `--still` en un destello, un negro, un quemado, el sostenido y el contorno. Luego un solo render.
6. Si el video va a 60 fps pon `FPS = 60` en `build_edl.py`: los eventos no cambian.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/glitch-onirico-terminal.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El estilo nació en vertical (1080×1920), pero `gt_escena` y `gt_cierre` sirven en los dos formatos; se pide con
`"w"`/`"h"` (o `"formato": "16:9"`) en el EDL, o con `python3 build_edl.py --formato 16:9` (escribe `edl_169.json` y
`edl_ailab_169.json`; sin argumento o con `--formato 9:16` sale el nativo).

- **9:16 (nativo)**: franja apaisada 1080×787 entre y = 0.2948 y 0.7047, negro arriba y abajo. Medidas de las reglas.
- **16:9**: la franja **llena el cuadro** (1920×1080); no hay negro arriba ni abajo, porque una franja 4:3 dentro de un
  cuadro apaisado deja todo minúsculo. Las fotos se recortan a 1920×1080 (usa originales de ≥ 1920 px de ancho).
- La unidad de medida deja de ser el ancho y pasa a ser `u = alto de la franja × 1080/787` (1482 px en 1920×1080): el
  texto queda de ~10 px con interlínea de 11 px, las etiquetas de ~10 px y el cierre con titular de 92 px. Es decir,
  todo ocupa la misma fracción del alto de la franja que en el original.
- Columna de texto y plataforma siguen arrancando en x = 0.52 del ancho; la plataforma conserva su largo relativo
  al alto (≈ 600 px en 16:9) en vez de estirarse al 40 % del ancho.
- 1:1: franja centrada con la proporción 1080×787. Con `"franja": [y0, y1]` en el plano se fuerza cualquier otra.
- Los eventos, tiempos, fallas y el estrobo son los mismos en los dos formatos: no hay que tocar la lista.

## QA

- Cuenta cuadros: a 30 fps, 4 con imagen y 3–4 negros. Si ves 8 y 7, pusiste los tiempos en cuadros de salida.
- En un negro deben verse el texto, la plataforma y nada más que unas etiquetas tenues.
- El texto se lee (gris) sobre un cuadro quemado. Si desaparece, falta la resta sobre claro.
- Saturación media de los destellos ≤ 8/255. Si se ve «arcoíris» todo el tiempo, baja `tinte` y `ab`.
- Brillo medio de los destellos entre 105 y 125; al menos un destello muy oscuro y uno quemado cada 2 s.
- Ningún texto ni falla fuera de la franja.
- Mide contra la referencia: `npx hyperframes measure energy REF.mp4 TUYO.mp4` (el ejemplo da r = 0.875, desfase 0).
- Aviso de fotosensibilidad: es un estrobo de 4 Hz con golpes de blanco. Avísalo en el copy y no lo uses a pantalla
  completa más de 15–20 s.

## Versión AI Lab School

`edl_ailab.json` (sale del mismo `build_edl.py`):

- **Texto terminal con acento naranja #ff7a1a**: `"texto": {"fuente": "mono", "acento": "#ff7a1a", "px": 0.0062}`.
  Solo los renglones con `*` van en naranja (6–8 de 60); el resto blanco. Aquí sí IBM Plex Mono, para que se lea «terminal».
- **Plataforma naranja y blanca**: `"plataforma": {"tintes": ["#ff7a1a", "#ffffff", "#ff7a1a"]}`.
- Paleta: negro, blanco y naranja. Quita `tinte` y `color` rosa de los eventos si quieres que el naranja sea el único color.
- **Montserrat solo en el cierre**: escena `gt_cierre` (3.2 s) dentro de la misma franja: pregunta en ExtraBold blanca,
  «Coméntalo aquí abajo» en naranja, «y síguenos para más IA» en blanco, marca en gris. Entra con 0.2 s de
  aberración y bloques y se queda quieta.
- No hay título en pantalla más que el del cierre; el gancho es el primer destello. Sin zooms.
- Duración recomendada: 8–12 s de estrobo + cierre. El texto del terminal cuenta la idea (un registro de lo que la IA
  aprendió hoy); el copy del post la explica.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien pantalla negra con el cursor; después, el paisaje quieto, sin falla, dos segundos. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Definición.** Una definición escrita en la terminal.
   ```json
   {"pieza": "definicion", "dur": 96, "palabra": "ruido", "clase": "sustantivo", "texto": "Señal que todavía no *entiendes*.", "piel": "glitch-onirico-terminal"}
   ```
2. **Pregunta.** Pregunta que se teclea sola.
   ```json
   {"pieza": "pregunta", "dur": 48, "texto": "¿Sigues *ahí*?", "piel": "glitch-onirico-terminal"}
   ```
3. **Puente sin palabra.** La señal se corta y regresa en otra parte.
   ```json
   {"puente": "", "dur": 12, "piel": "glitch-onirico-terminal"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "glitch-onirico-terminal", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua glitch-onirico-terminal
python3 scripts/kit/bloques.py --combina glitch-onirico-terminal
```

- **Pega directo con**: `montaje-relleno-fractal`, `edit-motivacional-hud-palabras`, `ai-lab-school`, `montaje-biografia-texto-grande`, `subtitulado-luminoso`.
- **Con puente**: `portal-iris-zoom`, `tecleo-matriz-de-puntos`, `transicion-rectangulos-revelado`.
- **Evita juntarla con**: `comic-edit`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
