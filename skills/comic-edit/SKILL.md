---
name: comic-edit
description: Úsala para editar por código un video con montaje estilo cómic (periódicos, viñetas con trama de puntos y recortes con contorno, cajas de texto, letras con video dentro, visor, láseres, retratos con tinte, glitch, mosaico) o un loop cenital de héroe a pluma con texto curvo y cambio de paleta; todo en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# comic-edit

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (`tacha` no hace nada). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Edita por código (motor **proedit**: EDL JSON → MP4) con el lenguaje de un «edit de cómic». Cubre dos piezas medidas
cuadro por cuadro de dos reels de referencia (cada una sirve en 16:9 y en 9:16: ver «Formatos: 16:9 y 9:16»):

- **Montaje a 24 fps** (`references/DduRKPCy5Bd/`): 14 escenas reutilizables, de la apertura con periódicos al cierre con logotipo.
- **Loop cenital 9:16 a 30 fps** (`references/Dg229NFp1PX/`): un héroe dibujado a pluma visto desde arriba, emblema en el piso,
  texto curvo gigante y la paleta que cambia en cada vuelta.

![El ejemplo en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/comic-edit.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

**El ejemplo**: «La que contesta» (20 s). A las 3:12 suena una cabina y nadie contesta, salvo ella; no vuela ni levanta coches, escucha. Una sola heroína filmada en nueve encuadres, tres personas que llaman, y una historia que se entiende sin sonido. Eso, más un cambio de imagen cada 5 o 6 cuadros, es lo que lo separa de una lista de efectos.

Solo lo visual. La voz y la música van aparte.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: clips de Mixkit, que se pueden usar en un video pero no repartir sueltos. Tráelos con `python3 scripts/kit/material.py scripts/examples/comic_edit`; el mismo comando calcula los recortes con MediaPipe (`pip install mediapipe`). El loop cenital no necesita material.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/comic_edit`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Regla de derechos (va primero)

Los reels de referencia usan un personaje, un periódico y logotipos con dueño. **De ellos solo se toman las técnicas.**
Nunca dibujes ni pidas: el personaje, su traje, su máscara o sus ojos; el emblema de araña ni la telaraña como signo;
el periódico, sus nombres o logotipos; fotogramas de películas. Lo que trae la skill en su lugar, todo generado por código:

| En el original | Aquí |
|---|---|
| Personaje enmascarado | Héroe propio: casco liso con cresta y visor en V (`ce_cenital`) |
| Emblema de araña | Hexágono con rayo y picos de estallido (`ce_base.emblema_mask`) |
| Telaraña de líneas | Estallido de cómic: rayos sueltos + estrella dentada (`ce_base.rayos_estallido`) |
| Ojos de máscara | Visor de dos lentes geométricas (`ce_visor`) |
| Periódico con marca | «LA GACETA IA», cabecera y columnas inventadas (`ce_base.periodico`) |
| Fotogramas de películas | Gente filmada con licencia libre, recortada (`CREDITS.md`) |

Si el cliente trae su propio personaje o marca con derechos, cambia `emblema_pts`, `esqueleto` y `periodico(cabecera=…)`.

## Archivos

```
scripts/kit/proedit.py            motor (no lo edites)
scripts/kit/fx/ce_base.py         papel, trama, rayado, contornos, cajas, estallido, emblema, periódico, bloques de letras, láser
scripts/kit/fx/ce_comic.py        14 escenas del montaje
scripts/kit/fx/ce_cenital.py      loop cenital (mini-render 3D propio)
scripts/kit/fonts/                Montserrat + ce/Anton, ce/Bangers (OFL)
scripts/examples/comic_edit/      build_edl.py, build_edl_cenital.py, hacer_mate.py, material.json, CREDITS.md
references/                       analisis.md y escenas.md de cada reel, EDL.md del motor
```

## Receta

```bash
cd scripts/examples/comic_edit
python3 build_edl.py                 # montaje en 16:9 y 9:16 -> edl.json, edl_916.json (482 cuadros, 20.1 s) y las dos de AI Lab School
python3 build_edl_cenital.py         # loop 9:16     -> edl_cenital.json (302 cuadros, 10.07 s)
python3 ../../kit/proedit.py edl.json --still 250 prueba.png      # un cuadro
python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 14 # hoja de contacto
python3 ../../kit/proedit.py edl.json salida.mp4                  # render (≈3 min el montaje, ≈2 min el loop, 2 núcleos)
python3 build_edl.py --ailab ; python3 build_edl_cenital.py --ailab   # solo la versión AI Lab School
```

Para un video nuevo: copia `build_edl.py`, cambia textos, `src` y el orden de las escenas. Con material propio de personas,
corre `python3 hacer_mate.py clip.mp4 clip_matte.mp4` y pasa el resultado en la clave `matte`. Con luz de color fuerte agrega el nombre del clip a `LIMITA`: el recorte se cuelga de la cara y descarta la pared encendida.
Requisitos: Python 3, numpy, opencv-python, Pillow, ffmpeg. MediaPipe solo para generar mattes nuevos.

## Reglas medidas (montaje 16:9, 24 fps)

1. **Ritmo.** Cada idea dura 1.0–1.5 s (24–36 cuadros). Los retratos entran cada 24–25 cuadros exactos. Las secciones largas
   (viñetas, letras gigantes) duran 3 s y por dentro cambian cada 0.25–1 s. No hay plano quieto: todo deriva, empuja o gira.
   La imagen cambia unas 3.5 veces por segundo aunque el plano no corte: en `ce_vineta` cada golpe cambia el color, la trama o el
   acercamiento cada 5 a 8 cuadros. Con menos de 2 por segundo deja de sentirse cómic.
2. **A doses.** Letras gigantes, viñetas y láseres se animan a 12 fps (cada imagen dura 2 cuadros): clave `cada: 2`.
   Los retratos y los giros van a 24 fps completos.
3. **Paleta.** Rojo `#b3221c` **siempre con trama** (`"trama": 0.5`): el rojo puro de lado a lado se ve de plantilla. Acompañan azul `#1c3f8a`, verde azulado `#1f6a6e` y ocre `#d9992b`, papel crema `#fdf6c7`,
   caja ámbar `#f6a31c` con tinta `#2a1416`, y tintes planos por retrato: rojo `#c8140c`, azul `#1414d8`, verde `#12c416`,
   amarillo `#f7e215`. Morado del título `#b9a4ff → #5a3fd0` sobre `#0a0626`. Resplandor del emblema `#36718a` sobre negro.
4. **Trama de puntos.** Celda de 9 px (retratos) a 13 px (viñetas ampliadas) en 1080 de alto, a 45°. El fondo va en trama a
   dos tintas; el sujeto va limpio encima. Nunca pongas trama sobre la cara.
5. **Recorte.** Contorno grueso de 3 % del alto de la viñeta, de un solo color (rojo, azul o blanco). En retratos no es
   contorno sino **sombra desplazada**: la silueta corrida 3.5 % del ancho y −1.2 % del alto, en el color contrario al fondo.
6. **Caja de texto.** Relleno plano, borde de tinta de 9 % del cuerpo, sombra dura desplazada 14 %, 1–3 palabras en
   mayúsculas, inclinada entre −8° y +6°. Aparece con rebote en 5 cuadros (escala 0.55 → 1). Una caja nueva cada 11–13 cuadros.
7. **Letras gigantes.** Bloques de 3 líneas en condensada pesada, cada línea **justificada al mismo ancho** (22–27 % del ancho
   del cuadro), con video o textura dentro. Entra desde abajo en 10 cuadros, aguanta 16 y sale volteándose en 3D
   (`ry` 150–160°: se ve por detrás, espejeado y al 70 %) mientras entra el siguiente bloque con `rz` 14–19°.
8. **Visor.** Nace como dos manchas rojo oscuro al 55 % de escala y en 26 cuadros crece a 100 % mientras el núcleo blanco se
   abre de 25 % a 100 % del alto. El estallido de rayos aparece a los 18 cuadros.
9. **Láser.** Línea blanca de 4 px con resplandor rosa, quebrada, que cambia de forma cada 2 cuadros. Gira de −80° a −4°
   en 34 cuadros alrededor de un pivote en el borde inferior.
10. **Retrato.** 6 cuadros de entrada (desenfoque 22 px → 0, zoom 1.22 → 1, separación de canales), etiqueta en el cuadro 5,
    4–5 cuadros de salida con desenfoque. Empuje continuo de 7–10 %.
11. **Glitch.** Solo en ráfagas de 3–6 cuadros (cuadros 10–16, 29–32 y 44–49 de un plano de 49): bandas horizontales
    desplazadas hasta 16 % del ancho, embarrado y separación roja/azul de 1.2 %. Entre ráfagas la imagen está limpia.
12. **Acabado.** Resplandor suave (`bloom` 0.22, `soft` 0.45), aberración 0.0016, grano 0.03, sin tope de blancos (`cap` 1.0).

## Reglas medidas (loop cenital 9:16, 30 fps)

1. **Ciclo de 100 cuadros (3.33 s)**, 3 ciclos + 2 cuadros = 10.07 s. La paleta cambia **por corte** en los cuadros 100 y 200.
2. **Cámara.** Una vuelta completa por ciclo. Empieza cerca y de frente (casco de 40 % del ancho), se aleja entre el 10 % y
   el 42 % del ciclo (figura de 30 % del alto, vista por la espalda) y regresa entre el 80 % y el 98 %.
3. **Texto curvo.** Dos palabras en lados opuestos de un muro cilíndrico (150° de arco cada una). Las letras miden 17–20 %
   del alto, se abomban en arco y pasan de derecha a izquierda. Palabra 1 en color claro, palabra 2 en el color de acento.
4. **Emblema.** Va en el piso bajo la figura como si fuera su sombra, en el color claro de la paleta, y gira con el mundo.
5. **Tinta.** Contorno negro por pieza (0.65 % del ancho), sombra propia en negro pleno + franja de rayado a −38° con paso de
   9 px. El rayado y la tinta gastada cambian a **12 fps** aunque el movimiento va a 30.
6. **Papel arrugado.** Multiplica todo el cuadro (clave `arrugas`, 0.8). Sobre negro casi no se ve; sobre color sí.
7. **Paletas medidas** (fondo / figura / emblema): negro `#000000` / rojo `#cf2a12` / gris `#dcdcdc`;
   rojo `#d31107` / azul `#1f63e6` / rosa `#ffe3e1`; azul `#2806de` / blanco `#f4f4f4` / lavanda `#dcd6ff`.

## Técnicas → escena

| Técnica | Escena o función | Claves principales |
|---|---|---|
| Periódicos que se acomodan en luz cálida | `ce_periodicos` | `paginas[{cabecera, titular, foto, x, y, s, rz, rx, ry, dx, dy, ds, drz}]`, `luz[de, a]` |
| Emblema que se enciende sobre negro | `ce_emblema` | `enciende[ini, fin]`, `color`, `tam`, `zoom` |
| Viñetas con trama, recorte y cajas | `ce_pagina` | `vinetas[{rect, src, matte, fondo, contorno, sujeto}]`, `cajas[{txt, x, y, f, rz}]`, `camara[{f, cx, cy, s, rz, rx}]` |
| Tarjeta o página que gira | `ce_tarjeta_gira` | `de{…}`, `a{…}`, `llega` |
| Fondo rojo con rayos | `ce_base.fondo_plano` + `rayos_estallido` | `fondo`, `rayos{f, cx, cy}` |
| Viñeta que cambia a golpes, con cajas y onomatopeya | `ce_vineta` | `golpes[{f, src, matte, fondo, contorno, zoom…}]`, `marco`, `giro`, `rotulos[{txt, x, y, f, hasta, px, tiembla}]`, `cajas` |
| Letras gigantes con video dentro | `ce_tipo_video` | `bloques[{lineas, src, tinte, ancho, claves[{f, x, y, s, rz, ry, a}]}]`, `cada` |
| Visor que se abre | `ce_visor` | `abre[ini, fin]`, `escala`, `rayos{f}` |
| Láseres que barren | `ce_laser` | `lineas[{pivote, ang[de, a], f[ini, fin]}]` |
| Palabra con barrido de luz | `ce_palabra_luz` | `txt`, `quema`, `pausa[a, b]`, `color`, `borde` |
| Retrato con tinte y etiqueta | `ce_retrato` | `src`, `matte`, `tinte` o `bn`, `sombra`, `desfase`, `etiqueta{txt, x, y, fill}`, `pixel[a, b]` |
| Glitch verde/amarillo | `ce_glitch` | `papel`, `tinta`, `aspas{f, color, borde}`, `etiqueta{txt, f_descifra}`, `fallas[[a, b]]` |
| Mosaico de fotos | `ce_mosaico` | `srcs`, `tintes`, `giro`, `escala`, `fuga` |
| Título detrás de la persona | `ce_titulo_detras` | `txt`, `degradado`, `fondo`, `piso`, `cambia{f, fondo, degradado}` |
| Cierre con logotipo sobre periódicos | `ce_cierre` | `titulo`, `sub`, `color`, `sombra`, `fotos` |
| Loop cenital con cambio de paleta | `ce_cenital` | `ciclo`, `paletas`, `palabras[a, b]`, `camara{dist, elev, mira_z}`, `arrugas`, `textura_fps` |

Detalle de cada escena, con sus tiempos: `references/DduRKPCy5Bd/escenas.md` y `references/Dg229NFp1PX/escenas.md`.

Trampas del motor: en un plano de escena no uses las claves `cam`, `hold` ni `step` para tus parámetros (son del motor);
por eso la cámara de `ce_pagina` se llama `camara`. La clave `cam` del motor sí sirve para dar un empuje a cualquier escena.

## Formatos: 16:9 y 9:16

Se compone aparte cada formato: en `build_edl.py`, `d(horizontal, vertical)` da a cada plano su encuadre, su letra y el lugar de sus cajas.

```bash
python3 build_edl.py [--ailab] --formato 9:16           # montaje vertical  -> edl_916.json / edl_ailab_916.json
python3 build_edl_cenital.py [--ailab] --formato 16:9   # loop horizontal   -> edl_cenital_169.json / edl_cenital_ailab_169.json
```

- En vertical la página se dibuja vertical (`"pagina": [1620, 2880]`) y la cámara entra a cada viñeta con `s` 3.55; en horizontal, 2.0.
- Los tamaños se miden contra el alto en 16:9 y contra `0.95 × ancho` en 9:16. Ninguna caja a menos de 0.05 de la orilla.
- Letras gigantes: `ancho` 0.52 en 16:9 y 0.80 en 9:16, dos renglones. Con tres renglones cortos una palabra como «DA» se vuelve enorme y corta el bloque.
- **Loop cenital en 16:9** (`ce_cenital.py`): la focal y los trazos se miden contra `alto × 9/16 × 1.3` en vez del
  ancho; el héroe entra completo y el emblema del piso y el texto curvo se abren a los lados. No cambia ninguna clave.
- **Escenas de historia en 16:9** (`ce_h_`): están compuestas en vertical; en horizontal o cuadrado cada escena se
  dibuja en un cuadro 4:5 del alto (864×1015 en 1920×1080) puesto al centro como viñeta con filete de tinta, y a los lados
  sigue la misma imagen ampliada, oscura y en trama de puntos. `"vineta_asp"` cambia la proporción (0.8) y
  `"vineta": false` lo apaga. Es una adaptación general: no recompone cada escena a lo ancho.
- Revisa siempre la hoja de contacto del formato nuevo: los recortes de personas (`cx`, `cy`, `zoom`) se pensaron para
  su formato de origen y en el otro pueden pedir otro encuadre.

## QA antes de entregar

- Saca la hoja de contacto (`--sheet`) y revisa que ningún plano se quede quieto más de 1.5 s.
- Ningún signo del original: sin telarañas, sin araña, sin máscara de ojos curvos, sin nombres de periódico reales.
- Cada caja de texto se lee completa al menos 12 cuadros y no tapa la cara.
- La cara se ve completa en cada recorte. Si el matte le come la frente o un ojo, no se entrega.
- Una sola persona se repite de principio a fin; las demás aparecen por algo.
- El contorno del recorte no deja huecos ni se come la cabeza (si pasa, regenera el matte o cambia el encuadre `cx`, `cy`).
- En el loop, compara el cuadro 0 con el 100 y el 200: misma pose, distinta paleta. El último cuadro empata con el primero.
- Mide contra la referencia si buscas paridad: `npx hyperframes measure energy REF.mp4 TUYO.mp4` y `measure look`.

## Versión AI Lab School

`build_edl.py --ailab` y `build_edl_cenital.py --ailab` ya aplican esto:

- **Tipografía:** Montserrat Black en títulos y letras gigantes, Montserrat ExtraBold en las cajas. Sin Anton ni Bangers.
- **Color:** naranja `#ff7a1a`, negro y blanco. El rojo del fondo pasa a naranja; las cajas van blancas con tinta negra;
  los tintes de retrato son naranja, negro y blanco y negro.
- **Texto:** cajas claras con tinta negra y borde grueso; el naranja se queda en fondos con trama y contornos, nunca en la letra chica.
- **Cierre:** «CONTESTA.» es la acción de la historia. Si necesitas llamado a comentar o seguir, va después, con `ce_cierre`.
- **Loop cenital:** paletas negro/naranja, naranja/blanco y blanco/negro (`paletas: "ailab"`), palabras «APRENDE» y «CON IA».
- Voz en español de México si lleva locución. A las personas filmadas no se les pone nombre.

## Escenas de historia (ce_h_)

`scripts/kit/fx/ce_historia.py` agrega 12 escenas pensadas en vertical (9:16, 24 fps; en 16:9 salen como viñeta centrada) para contar una **mini historieta en tres actos**
(villano → sus crímenes → héroe → giro → llamado) sin repetir el montaje de los reels de referencia. Todo se dibuja por código;
las personas salen de película de dominio público con su matte. Ejemplo completo con voz: `ALS-CE02` (`build.py`, `mezcla.py`).

Personajes propios que trae el plugin (no copies personajes existentes):

- **Villano «la tarea repetitiva»** (`_monstruo`): pila de hojas de cálculo con ojos de cursor, dientes de celdas, cuernos de
  esquina doblada y brazos de papel continuo con garras de sobre. Paletas `oscuro` y `claro`, modo `silueta`, cara de susto (`golpe`).
- **Héroe** (`_heroe`): el del loop cenital, ahora con pose propia (`jarras`, `vuelo`), capa que ondea y cámara libre
  (`az`, `el`, `dist`). Paletas `blanco`, `negro`, `naranja`. Usa la clave opcional nueva `piezas` de `ce_cenital.dibuja_heroe`.

| Escena | Qué hace | Claves principales |
|---|---|---|
| `ce_h_acecho` | Gancho: sombra del villano que se alza detrás de una persona recortada; título por palabras | `src`, `matte`, `alto_persona`, `titulo[{txt, f, grande}]`, `y_titulo` |
| `ce_h_ficha` | Carta de cómic que entra girando en 3D, estampa el nombre, llena el medidor y sale | `carta{paleta, arte, titulo, num, nombre, f_nombre, medidor, f_medidor, paso, sello, tacha}`, `fondo`, `sale` (`izq`/`voltea`), `cajas` |
| `ce_h_crimenes` | Viñetas que se multiplican (1 → 2 → 4 → 12) y una palabra gigante por golpe | `golpes[{f, txt, n, x, y, rz, px, fill, sombra}]`, `personas[{src, matte, cx, cy, zoom}]`, `sobres` |
| `ce_h_reloj` | Despertador al que el villano le roba gajos de hora; tira de la semana tachada | `f_roba`, `paso`, `max`, `f_semana`, `cajas` |
| `ce_h_pero` | El villano de cuerpo entero y un haz de luz que entra hasta quemar a blanco | `f_luz`, `cajas`, `escala` |
| `ce_h_kapow` | Cambio de paleta: el héroe entra volando, estallido con onomatopeya, el villano se deshace en celdas | `impacto`, `txt`, `villano[x, y]`, `heroe_de`, `heroe_a` |
| `ce_h_agente` | Héroe de pie con capa, cámara que orbita, confeti de celdas | `az[de, a]`, `paleta`, `cajas`, `escala`, `y` |
| `ce_h_trabajo` | Hoja de pendientes que se palomea sola mientras el héroe pasa volando | `titulo`, `filas`, `f0`, `paso`, `sello{txt, f}` |
| `ce_h_segundos` | Cronómetro que barre un gajo + palabra gigante con líneas de velocidad | `lineas[chica, grande]`, `f_txt`, `barre`, `vuelta` |
| `ce_h_eres_tu` | Persona real con capa y halo dibujados; palabra gigante DETRÁS de ella | `src`, `matte`, `alto`, `txt`, `y_txt`, `hombros[x0, x1, y]`, `cajas`, `entra` |
| `ce_h_siguenos` | Palabra gigante + botón que un cursor presiona y cambia de estado | `txt`, `boton[antes, después]`, `f_clic`, `y_boton`, `cajas` |
| `ce_h_cierre` | Marca apilada, cajas de llamado y héroe de pie sobre papel | `marca[líneas]`, `f_marca`, `cajas`, `paleta`, `y_heroe` |

`cajas` es siempre la misma lista: `[{txt, x, y, f, rz, px, fill, texto, borde, sombra}]` (caja de narrador con rebote; `texto`
permite letra blanca sobre caja negra). Ayudas reutilizables: `_rotulo` (texto con contorno, sombra dura y trama dentro),
`_deshace` (parte un sprite en celdas que salen volando), `_sol`, `_noche`, `_confeti`, `_reloj`, `_cursor_spr`.

Reglas que funcionaron en ALS-CE02:

1. **Tres paletas, una por acto.** Villano: negro `#0b0604` + naranja quemado `#b8480a` en trama. Héroe: naranja `#ff7a1a` con
   rayos de sol y blanco. Giro y cierre: crema `#fff4e6` con negro. El corte de paleta va con un destello de 2–3 cuadros.
2. **Rima visual.** La carta del villano regresa como carta del héroe, se tacha y se voltea para revelar a la persona; el
   despertador mordido regresa entero como cronómetro; los cuatro crímenes regresan como cuatro pendientes palomeados; el
   cursor (ojos del villano) regresa como el cursor que presiona «seguir».
3. **Una escena por frase, anclada a su palabra** (`palabras.json`, 2 cuadros de adelanto) y por dentro un evento cada 4–8 cuadros
   (estampado, pip, gajo, palomita). El villano y las texturas se animan a 12 fps; cámaras y entradas, a 24.
4. **Texto.** Título solo en el gancho. Después, palabra gigante con contorno (una por golpe) o cajas de narrador de 2–4 palabras,
   siempre entre el 15 % y el 86 % del alto. Montserrat Black / BlackItalic / ExtraBold; Bangers solo en la onomatopeya.
5. **Un solo impacto.** El único golpe con sacudida y destello es el KAPOW; la música debe girar justo ahí (en `mezcla.py`
   se busca el giro de la cama y se alinea con el cuadro `impacto`).

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el plano real antes de volverse cómic; después, una viñeta quieta: tres golpes seguidos cansan. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Comparación.** El marcador del pleito.
   ```json
   {"pieza": "comparacion", "dur": 72, "a": {"valor": 3, "sufijo": "", "texto": "intentos"}, "b": {"valor": 1, "sufijo": "", "texto": "victoria"}, "piel": "comic-edit"}
   ```
2. **Capítulo.** Separador de viñeta.
   ```json
   {"pieza": "capitulo", "dur": 48, "numero": 2, "de": 3, "titulo": "El *contraataque*", "etiqueta": "Capítulo", "piel": "comic-edit"}
   ```
3. **Cierre.** Globo final con el llamado.
   ```json
   {"pieza": "cierre", "dur": 54, "texto": "¡Comenta *YA*!", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "comic-edit"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "comic-edit", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua comic-edit
python3 scripts/kit/bloques.py --combina comic-edit
```

- **Pega directo con**: `animacion-papel-rojo-negro`, `ensayo-visual-objetos-tipografia`, `montaje-collage-papel`.
- **Con puente**: `cuaderno-mapa-mental-dibujado`, `tinta-particulas-tipografia`, `kinetic-typography-video-ensayo`.
- **Evita juntarla con**: `comparativa-boceto-final`, `subtitulo-palabra-detras`, `glitch-onirico-terminal`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
