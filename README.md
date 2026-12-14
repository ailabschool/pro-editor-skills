# PRO EDITOR SKILLS
| [`comic-edit`](skills/comic-edit) | DduRKPCy5Bd, Dg229NFp1PX | Montaje estilo cómic: periódico, recortes con contorno sobre trama, cajas de texto, letras con video dentro, visor que se abre, láseres, glitch y loop cenital de héroe que cambia de paleta (personajes y emblemas originales). |
| [`subtitulo-palabra-detras`](skills/subtitulo-palabra-detras) | DgqYwEnh0Mt | Subtítulo de una palabra en mayúsculas al centro que cambia con la voz y parece ir detrás del sujeto (fusión diferencia o máscara de persona). |

Skills para que un agente edite video **por código** con el nivel de los mejores editores de reels y documentales cortos.
Cada estilo sale de la ingeniería inversa, cuadro por cuadro, de un video de referencia: se mide (cortes, curvas de
cámara, colores, retículas, tipografía), se reconstruye en el motor `kit/proedit.py` y se guarda como skill.

Las skills de hipercorte son solo de imagen: la voz, la música y los efectos viven en otras skills. Las de videos motivacionales traen también su receta de sonido.

## Qué hay

| Carpeta | Para qué |
|---|---|
| `kit/proedit.py` | Motor: lee un EDL en JSON y escribe el MP4. Python + OpenCV + Pillow + ffmpeg. 16:9 y 9:16. |
| `kit/EDL.md` | Referencia completa del EDL: planos, cámara, looks, transiciones, gráficos, subtítulo. |
| `kit/fonts/` | Montserrat (licencia OFL incluida). |
| `dist/*.skill` | **Skills listas para instalar**: `montaje-documental-hipercorte.skill` (editar con este montaje; trae motor, plugins, fuentes, ejemplos y referencias) , `ingenieria-inversa-video-a-skill.skill` (convertir otro video de referencia en skills) y las 11 de videos motivacionales (sin sus ejemplos). |
| `skills/montaje-documental-hipercorte` | La skill de montaje empaquetada (su `scripts/` es este `kit/` + `examples/`). |
| `dist/montaje-relleno-fractal.skill.part*` | **Skill lista para instalar** del relleno fractal, partida en 3 para subirla por la web: `cat dist/montaje-relleno-fractal.skill.part* > montaje-relleno-fractal.skill`. |
| `skills/montaje-relleno-fractal` | Estilo «relleno fractal en máscara» (referencia DdRkI5hMu64): ojo, perfil, persona, manos, halo y caminante rellenos de texturas que cambian cada cuadro; reglas medidas, plantilla de 8 s y paleta de marca (`"paleta": true`). Plugins `kit/fx/relleno_fractal.py` y `kit/fx/texturas_fractales.py`; ejemplo en `examples/relleno_fractal/`; análisis en `references/DdRkI5hMu64/`. |
| `skills/montaje-collage-papel` | Estilo «collage sobre papel» (referencia DfsWa0dpXb5): papel crema con motas, fotos y video en marcos que cambian por corte y escalan, subtítulo palabra por palabra, letra a mano y garabatos a 12 fps, recortes rasgados, personajes de papel, frases apiladas. Plugin `kit/fx/cp_collage_papel.py`; ejemplo `examples/collage_papel/`; análisis `references/DfsWa0dpXb5/`; instalable `dist/montaje-collage-papel.skill`. |
| `skills/pro-editor-router` | Empieza aquí: qué skill cargar según lo que se pida. |
| `skills/ingenieria-inversa-video-a-skill` | El método para convertir un video de referencia en skills nuevas. |
| `skills/edit-documental-hipercorte` | Estilo completo «documental de hipercorte» (referencia `DgseSddIpQy`). |
| `skills/subtitulo-acumulativo-centrado` | Subtítulo mínimo que se arma palabra por palabra. |
| `skills/transiciones-de-impacto` | Acentos de 1 cuadro, retícula de losetas, empujes, disolvencias, pixelado. |
| `skills/look-duotono-por-plano` | Etalonaje por plano con mapas de degradado, viñeta y acabado. |
| `skills/camara-virtual-y-tarjetas` | Cámara falsa sobre fotos y capturas, tarjetas inclinadas, muro de tarjetas, pantalla partida. |
| `skills/escenas-hipercorte-catalogo` | Cada escena del video de referencia reconstruida cuadro por cuadro: qué función de `kit/fx/` la hace y qué tan igual quedó. |
| `kit/fx/` | Plugins de escenas (a_apertura … g_cierre): 3D falso, collages, match cuts, HUD, cierres. |
| `examples/paridad/` | Los 7 tramos del video de referencia rehechos con contenido propio; `unir.py` los junta en un EDL de 75.7 s. |
| `skills/graficos-contador-marca-datos` | Contador, tablero de fechas, marca con puntos, HUD, tablero de datos, cierre de marca. |
| `references/<id>/` | Análisis medido de cada video de referencia (sin el video). |
| `plugins/motivational-videos-production/` | Plugin instalable con las 12 skills de reels motivacionales (marketplace en `.claude-plugin/marketplace.json`). |
| `references/motivacionales/` | Análisis de los 84 reels motivacionales (diagnóstico, técnicas y EDL de cada video) y el índice `BUSQUEDA-MATERIAL.md` de dónde conseguir material libre. |
| `examples/demo-hipercorte/` | EDL de demostración con material de dominio público y sus créditos. |

## Videos motivacionales (11 skills, con sonido)

Salen de la ingeniería inversa de 84 reels motivacionales, agrupados en 9 familias más un anexo de guion. Cada skill trae su plantilla por código (Python + ffmpeg), scripts de render, mezcla a −14 LUFS y QA, además de sus ejemplos visuales en `skills/<skill>/ejemplos/`. Estas skills sí incluyen la receta de sonido y usan sus propias plantillas, no `kit/proedit.py`. El análisis de cada reel (diagnóstico, técnicas con tiempos y EDL) está en [`references/motivacionales/`](references/motivacionales/README.md), y los paquetes listos para instalar, en `dist/`.

**Dónde conseguir el material.** Cada skill de video trae `referencias/busqueda-material.md`. Ahí está qué imagen, pintura o video pide cada escena del formato, búsquedas listas con enlace para Wikimedia Commons, Internet Archive, Art Institute of Chicago, The Met, NASA, Library of Congress, Openverse y Flickr Commons, un prompt para que un agente haga la búsqueda y las reglas de licencia. El script `scripts/buscar_material.py` corre todas las búsquedas de la skill (`plantillas/busquedas_material.json`) y deja una hoja de contacto para elegir. Hay un índice con la sintaxis de cada buscador en [`references/motivacionales/BUSQUEDA-MATERIAL.md`](references/motivacionales/BUSQUEDA-MATERIAL.md).

**Plugin instalable.** Las 11 skills, junto con la skill de entrada `reels-motivacionales`, vienen empaquetadas como el plugin [`plugins/motivational-videos-production`](plugins/motivational-videos-production/README.md). El repo es además un marketplace de plugins (`.claude-plugin/marketplace.json`). En Claude Code se instala así:

```
/plugin marketplace add ailabschool/pro-editor-skills
/plugin install motivational-videos-production@ailabschool-pro-editor
```

<table>
<tr><td align="center" width="33%"><img src="skills/comercial-deportivo-ritmo/ejemplos/prueba.webp" width="220"><br><a href="skills/comercial-deportivo-ritmo/SKILL.md"><code>comercial-deportivo-ritmo</code></a></td><td align="center" width="33%"><img src="skills/efecto-just-start/ejemplos/prueba.webp" width="220"><br><a href="skills/efecto-just-start/SKILL.md"><code>efecto-just-start</code></a></td><td align="center" width="33%"><img src="skills/reel-imagen-quieta-frase/ejemplos/prueba.webp" width="220"><br><a href="skills/reel-imagen-quieta-frase/SKILL.md"><code>reel-imagen-quieta-frase</code></a></td></tr>
<tr><td align="center" width="33%"><img src="skills/reel-texto-es-la-imagen/ejemplos/prueba.webp" width="220"><br><a href="skills/reel-texto-es-la-imagen/SKILL.md"><code>reel-texto-es-la-imagen</code></a></td><td align="center" width="33%"><img src="skills/reel-ensayo-mixed-media/ejemplos/prueba.webp" width="220"><br><a href="skills/reel-ensayo-mixed-media/SKILL.md"><code>reel-ensayo-mixed-media</code></a></td><td align="center" width="33%"><img src="skills/reel-simbolo-match-cut/ejemplos/prueba.webp" width="220"><br><a href="skills/reel-simbolo-match-cut/SKILL.md"><code>reel-simbolo-match-cut</code></a></td></tr>
<tr><td align="center" width="33%"><img src="skills/reel-ritual-comunidad/ejemplos/prueba.webp" width="220"><br><a href="skills/reel-ritual-comunidad/SKILL.md"><code>reel-ritual-comunidad</code></a></td><td align="center" width="33%"><img src="skills/reel-vida-vivida-montaje/ejemplos/prueba.webp" width="220"><br><a href="skills/reel-vida-vivida-montaje/SKILL.md"><code>reel-vida-vivida-montaje</code></a></td><td align="center" width="33%"><img src="skills/reel-flat-lay-producto/ejemplos/prueba.webp" width="220"><br><a href="skills/reel-flat-lay-producto/SKILL.md"><code>reel-flat-lay-producto</code></a></td></tr>
<tr><td align="center" width="33%"><img src="skills/reel-animacion-ilustrada/ejemplos/prueba.webp" width="220"><br><a href="skills/reel-animacion-ilustrada/SKILL.md"><code>reel-animacion-ilustrada</code></a></td><td></td><td></td></tr>
</table>

| Skill | Qué hace |
|---|---|
| [`comercial-deportivo-ritmo`](skills/comercial-deportivo-ritmo/SKILL.md) | F8 · comercial deportivo de ritmo: cortes a una rejilla de beats, flash invertido, split, match cut de movimiento, diseño sonoro y tagline. |
| [`efecto-just-start`](skills/efecto-just-start/SKILL.md) | F1 · plano fijo con una palabra que cambia en el pulso, clic, respiro y remate centrado; variante de silueta sobre color. |
| [`reel-imagen-quieta-frase`](skills/reel-imagen-quieta-frase/SKILL.md) | F1 · imagen casi quieta + frase breve: 13 presets (banda entre barras, Super 8, marco, gratitud con voz…) y 9 looks de película. |
| [`reel-texto-es-la-imagen`](skills/reel-texto-es-la-imagen/SKILL.md) | F2 · la frase es la imagen: serif sobre pared, texto escalonado, palabra por palabra con words.json, palabra clave que cambia de fuente, collage, díptico. |
| [`reel-ensayo-mixed-media`](skills/reel-ensayo-mixed-media/SKILL.md) | F9 · ensayo con voz: palabra por palabra con words.json, 15 layouts que rotan, insertos de imagen, scanlines VHS, 4:3 dentro de 9:16 o 9:16 nativo, giro a la marca. |
| [`reel-simbolo-match-cut`](skills/reel-simbolo-match-cut/SKILL.md) | F3 · símbolo al centro, alineado por código plano a plano hasta un match cut al logo u objeto final. |
| [`reel-ritual-comunidad`](skills/reel-ritual-comunidad/SKILL.md) | F4 · pieza semanal numerada: figura de palabras en una nebulosa, tarjetita del día, poema de borrado. |
| [`reel-vida-vivida-montaje`](skills/reel-vida-vivida-montaje/SKILL.md) | F5 · montaje con fotos y clips propios cortado al golpe de cualquier canción (film your life, recap, día con horas, hopecore, notas del celular). |
| [`reel-flat-lay-producto`](skills/reel-flat-lay-producto/SKILL.md) | F6 · cenital sobre color sólido: objetos que entran uno a uno, texto secuencial, logo ancla y mosaico. |
| [`reel-animacion-ilustrada`](skills/reel-animacion-ilustrada/SKILL.md) | F7 · animación 2D por código: boceto que pasa a óleo, personaje luminoso, doodle con línea que hierve, texto manuscrito. |
| [`guion-reels-motivacionales`](skills/guion-reels-motivacionales/SKILL.md) | Anexo · guion para cualquier familia: gancho de 0–3 s, reenganche antes de ~25 s, de identificable a compartible, 5 pasos y verificador. |

Todas enlazan a `guion-reels-motivacionales` para el texto. Los ejemplos están hechos con material generado por código o de dominio público; para publicar, cambia ese material por tomas reales.

## Uso rápido

```bash
pip install opencv-python numpy pillow # y ffmpeg en el PATH
cd examples/demo-hipercorte
python3 build_edl.py # escribe edl.json
python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 4 # hoja de contacto (segundos)
python3 ../../kit/proedit.py edl.json --still 262 cuadro.png # un cuadro a tamaño real
python3 ../../kit/proedit.py edl.json demo.mp4 # render (~25 cuadros/s en 2 núcleos)
```

El material de la demo no va en el repo: `examples/demo-hipercorte/CREDITS.md` dice de dónde bajar cada clip.

## Paridad con el original

Cada tramo se comparó contra el original con HyperFrames (`measure energy`, `look`, `cuts`): el movimiento cae en los mismos cuadros (r = 0.82–0.96, desfase 0) en los 7 tramos. El video completo unido (1817 cuadros, igual que el original) mide **r = 0.919 con desfase 0**, luma ×0.99, saturación ×0.99, contraste ×0.88, `same_look: true`. Las diferencias que quedan son de material (archivo de 480p y gráficos generados en lugar de fotos y video HD). Detalle por escena en `references/DgseSddIpQy/escenas/`.

```bash
cd examples/paridad && python3 unir.py && python3 ../../kit/proedit.py edl_completo.json paridad.mp4
```
Material: `/examples/demo-hipercorte/CREDITS.md` y `examples/paridad/a_apertura/CREDITS.md` (dominio público; colócalo en la ruta que esperan los EDL o ajústala).

## Reglas del repo

- Una skill por técnica o por estilo completo; el estilo completo solo orquesta a las de técnica.
- Todo número de una skill sale de una medición guardada en `references/`.
- Los videos de referencia no se guardan ni se copian sus textos, personas, marcas o logotipos: se copia la gramática.
- Tipografía de salida: Montserrat. Colores de marca cuando la pieza es de AI Lab School: naranja, negro y blanco (look `ailab`).
