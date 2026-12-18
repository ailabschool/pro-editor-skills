# PRO EDITOR SKILLS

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

## Estilos de edición por ingeniería inversa (36 skills, solo visual)

Cada skill sale de medir un reel cuadro por cuadro (HyperFrames + análisis propio) y reconstruirlo con el motor `kit/proedit.py`. El análisis medido de cada referencia está en `references/<id>/`; el plugin de cada estilo, en `kit/fx/`.

### Galería: cómo se ve cada estilo

Vista de 3 s de cada skill, tomada de nuestras reconstrucciones (material de dominio público y texto propio; nunca del reel original). Toca una para abrir su skill.

<table>
<tr><td align="center" valign="top" width="20%"><a href="skills/montaje-relleno-fractal"><img src="docs/galeria/montaje-relleno-fractal.gif" width="170" alt="montaje-relleno-fractal"></a><br><sub><code>montaje-relleno-fractal</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/montaje-collage-papel"><img src="docs/galeria/montaje-collage-papel.gif" width="170" alt="montaje-collage-papel"></a><br><sub><code>montaje-collage-papel</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/montaje-tipografia-gigante"><img src="docs/galeria/montaje-tipografia-gigante.gif" width="170" alt="montaje-tipografia-gigante"></a><br><sub><code>montaje-tipografia-gigante</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/montaje-cabeza-parlante-cortes"><img src="docs/galeria/montaje-cabeza-parlante-cortes.gif" width="170" alt="montaje-cabeza-parlante-cortes"></a><br><sub><code>montaje-cabeza-parlante-cortes</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/montaje-palabra-centrada-viaje"><img src="docs/galeria/montaje-palabra-centrada-viaje.gif" width="170" alt="montaje-palabra-centrada-viaje"></a><br><sub><code>montaje-palabra-centrada-viaje</code></sub></td></tr>
<tr><td align="center" valign="top" width="20%"><a href="skills/montaje-tarjetas-apiladas"><img src="docs/galeria/montaje-tarjetas-apiladas.gif" width="170" alt="montaje-tarjetas-apiladas"></a><br><sub><code>montaje-tarjetas-apiladas</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/cinematographic-text"><img src="docs/galeria/cinematographic-text.gif" width="170" alt="cinematographic-text"></a><br><sub><code>cinematographic-text</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/cinematic-text-behind-character"><img src="docs/galeria/cinematic-text-behind-character.gif" width="170" alt="cinematic-text-behind-character"></a><br><sub><code>cinematic-text-behind-character</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/animacion-papel-rojo-negro"><img src="docs/galeria/animacion-papel-rojo-negro.gif" width="170" alt="animacion-papel-rojo-negro"></a><br><sub><code>animacion-papel-rojo-negro</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/montaje-biografia-texto-grande"><img src="docs/galeria/montaje-biografia-texto-grande.gif" width="170" alt="montaje-biografia-texto-grande"></a><br><sub><code>montaje-biografia-texto-grande</code></sub></td></tr>
<tr><td align="center" valign="top" width="20%"><a href="skills/tinta-particulas-tipografia"><img src="docs/galeria/tinta-particulas-tipografia.gif" width="170" alt="tinta-particulas-tipografia"></a><br><sub><code>tinta-particulas-tipografia</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/motion-tipografia-retro-editorial"><img src="docs/galeria/motion-tipografia-retro-editorial.gif" width="170" alt="motion-tipografia-retro-editorial"></a><br><sub><code>motion-tipografia-retro-editorial</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/montaje-documental-archivo-tipografico"><img src="docs/galeria/montaje-documental-archivo-tipografico.gif" width="170" alt="montaje-documental-archivo-tipografico"></a><br><sub><code>montaje-documental-archivo-tipografico</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/portal-iris-zoom"><img src="docs/galeria/portal-iris-zoom.gif" width="170" alt="portal-iris-zoom"></a><br><sub><code>portal-iris-zoom</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/kinetic-typography-video-ensayo"><img src="docs/galeria/kinetic-typography-video-ensayo.gif" width="170" alt="kinetic-typography-video-ensayo"></a><br><sub><code>kinetic-typography-video-ensayo</code></sub></td></tr>
<tr><td align="center" valign="top" width="20%"><a href="skills/siluetas-tipografia-experimental"><img src="docs/galeria/siluetas-tipografia-experimental.gif" width="170" alt="siluetas-tipografia-experimental"></a><br><sub><code>siluetas-tipografia-experimental</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/siluetas-alto-contraste"><img src="docs/galeria/siluetas-alto-contraste.gif" width="170" alt="siluetas-alto-contraste"></a><br><sub><code>siluetas-alto-contraste</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/cinematic-journal-handwriting"><img src="docs/galeria/cinematic-journal-handwriting.gif" width="170" alt="cinematic-journal-handwriting"></a><br><sub><code>cinematic-journal-handwriting</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/glitch-onirico-terminal"><img src="docs/galeria/glitch-onirico-terminal.gif" width="170" alt="glitch-onirico-terminal"></a><br><sub><code>glitch-onirico-terminal</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/ensayo-visual-objetos-tipografia"><img src="docs/galeria/ensayo-visual-objetos-tipografia.gif" width="170" alt="ensayo-visual-objetos-tipografia"></a><br><sub><code>ensayo-visual-objetos-tipografia</code></sub></td></tr>
<tr><td align="center" valign="top" width="20%"><a href="skills/edit-motivacional-palabra-gotica"><img src="docs/galeria/edit-motivacional-palabra-gotica.gif" width="170" alt="edit-motivacional-palabra-gotica"></a><br><sub><code>edit-motivacional-palabra-gotica</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/cuaderno-mapa-mental-dibujado"><img src="docs/galeria/cuaderno-mapa-mental-dibujado.gif" width="170" alt="cuaderno-mapa-mental-dibujado"></a><br><sub><code>cuaderno-mapa-mental-dibujado</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/comic-edit"><img src="docs/galeria/comic-edit.gif" width="170" alt="comic-edit"></a><br><sub><code>comic-edit</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/comic-edit"><img src="docs/galeria/comic-edit-cenital.gif" width="170" alt="comic-edit (loop cenital)"></a><br><sub><code>comic-edit (loop cenital)</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/subtitulo-palabra-detras"><img src="docs/galeria/subtitulo-palabra-detras.gif" width="170" alt="subtitulo-palabra-detras"></a><br><sub><code>subtitulo-palabra-detras</code></sub></td></tr>
<tr><td align="center" valign="top" width="20%"><a href="skills/subtitulado-luminoso"><img src="docs/galeria/subtitulado-luminoso.gif" width="170" alt="subtitulado-luminoso"></a><br><sub><code>subtitulado-luminoso</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/frase-apilada-tipografias"><img src="docs/galeria/frase-apilada-tipografias.gif" width="170" alt="frase-apilada-tipografias"></a><br><sub><code>frase-apilada-tipografias</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/comparativa-boceto-final"><img src="docs/galeria/comparativa-boceto-final.gif" width="170" alt="comparativa-boceto-final"></a><br><sub><code>comparativa-boceto-final</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/transicion-rectangulos-revelado"><img src="docs/galeria/transicion-rectangulos-revelado.gif" width="170" alt="transicion-rectangulos-revelado"></a><br><sub><code>transicion-rectangulos-revelado</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/recomendacion-dia-n-cartel"><img src="docs/galeria/recomendacion-dia-n-cartel.gif" width="170" alt="recomendacion-dia-n-cartel"></a><br><sub><code>recomendacion-dia-n-cartel</code></sub></td></tr>
<tr><td align="center" valign="top" width="20%"><a href="skills/cabeza-parlante-texto-lateral-tv"><img src="docs/galeria/cabeza-parlante-texto-lateral-tv.gif" width="170" alt="cabeza-parlante-texto-lateral-tv"></a><br><sub><code>cabeza-parlante-texto-lateral-tv</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/siluetas-alto-contraste"><img src="docs/galeria/siluetas-alto-contraste-roja.gif" width="170" alt="siluetas-alto-contraste (silueta roja)"></a><br><sub><code>siluetas-alto-contraste (silueta roja)</code></sub></td></tr>
<tr><td align="center" valign="top" width="20%"><a href="skills/documental-filosofia-grabado"><img src="docs/galeria/documental-filosofia-grabado.gif" width="170" alt="documental-filosofia-grabado"></a><br><sub><code>documental-filosofia-grabado</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/ojo-pez-texto-curvo"><img src="docs/galeria/ojo-pez-texto-curvo.gif" width="170" alt="ojo-pez-texto-curvo"></a><br><sub><code>ojo-pez-texto-curvo</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/video-ensayo-perfil-biografico"><img src="docs/galeria/video-ensayo-perfil-biografico.gif" width="170" alt="video-ensayo-perfil-biografico"></a><br><sub><code>video-ensayo-perfil-biografico</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/zoom-infinito-mosaico"><img src="docs/galeria/zoom-infinito-mosaico.gif" width="170" alt="zoom-infinito-mosaico"></a><br><sub><code>zoom-infinito-mosaico</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/ensayo-cinematico-titular-gotico"><img src="docs/galeria/ensayo-cinematico-titular-gotico.gif" width="170" alt="ensayo-cinematico-titular-gotico"></a><br><sub><code>ensayo-cinematico-titular-gotico</code></sub></td></tr>
<tr><td align="center" valign="top" width="20%"><a href="skills/edit-motivacional-hud-palabras"><img src="docs/galeria/edit-motivacional-hud-palabras.gif" width="170" alt="edit-motivacional-hud-palabras"></a><br><sub><code>edit-motivacional-hud-palabras</code></sub></td></tr>
</table>

### Galería: montaje de hipercorte y sus técnicas

El estilo con el que empezó el repo (referencia `DgseSddIpQy`) y las skills de técnica que lo componen, tomadas de `examples/demo-hipercorte/` y `examples/paridad/` (material de dominio público).

<table>
<tr><td align="center" valign="top" width="20%"><a href="skills/montaje-documental-hipercorte"><img src="docs/galeria/montaje-documental-hipercorte.gif" width="170" alt="montaje-documental-hipercorte"></a><br><sub><code>montaje-documental-hipercorte</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/edit-documental-hipercorte"><img src="docs/galeria/edit-documental-hipercorte.gif" width="170" alt="edit-documental-hipercorte"></a><br><sub><code>edit-documental-hipercorte</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/escenas-hipercorte-catalogo"><img src="docs/galeria/escenas-hipercorte-catalogo.gif" width="170" alt="escenas-hipercorte-catalogo"></a><br><sub><code>escenas-hipercorte-catalogo</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/subtitulo-acumulativo-centrado"><img src="docs/galeria/subtitulo-acumulativo-centrado.gif" width="170" alt="subtitulo-acumulativo-centrado"></a><br><sub><code>subtitulo-acumulativo-centrado</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/transiciones-de-impacto"><img src="docs/galeria/transiciones-de-impacto.gif" width="170" alt="transiciones-de-impacto"></a><br><sub><code>transiciones-de-impacto</code></sub></td></tr>
<tr><td align="center" valign="top" width="20%"><a href="skills/look-duotono-por-plano"><img src="docs/galeria/look-duotono-por-plano.gif" width="170" alt="look-duotono-por-plano"></a><br><sub><code>look-duotono-por-plano</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/camara-virtual-y-tarjetas"><img src="docs/galeria/camara-virtual-y-tarjetas.gif" width="170" alt="camara-virtual-y-tarjetas"></a><br><sub><code>camara-virtual-y-tarjetas</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/graficos-contador-marca-datos"><img src="docs/galeria/graficos-contador-marca-datos.gif" width="170" alt="graficos-contador-marca-datos"></a><br><sub><code>graficos-contador-marca-datos</code></sub></td></tr>
</table>

**Instalar:** baja el paquete de `dist/`. Si está partido en `.partNN`, únelo antes: `cat dist/NOMBRE.skill.part* > NOMBRE.skill`. En `skills/<nombre>/` solo está el `SKILL.md`; el paquete completo (kit, ejemplo y material) va en `dist/`.

**Material:** los ejemplos usan solo material de dominio público o CC0 y texto propio. Algunos clips de archive.org sin licencia explícita en sus metadatos («The Grand Design», «Computer Calculator for Math and Science») quedaron fuera de los paquetes y ejemplos públicos; cada `CREDITS.md` dice cuál falta y cómo poner un clip propio.

| Skill | Referencia | Qué edita |
|---|---|---|
| [`montaje-relleno-fractal`](skills/montaje-relleno-fractal) | DdRkI5hMu64 | Sujeto recortado (iris, silueta, manos) relleno de texturas fractales que cambian cada cuadro. |
| [`montaje-collage-papel`](skills/montaje-collage-papel) | DfsWa0dpXb5 | Collage sobre papel crema: marcos que cambian por corte, palabra a palabra, garabatos a 12 fps. |
| [`montaje-tipografia-gigante`](skills/montaje-tipografia-gigante) | DcGS94iz3xD | Montaje rápido en tungsteno con palabras rojas que llenan el cuadro, macros y destellos de 1 cuadro. |
| [`montaje-cabeza-parlante-cortes`](skills/montaje-cabeza-parlante-cortes) | DbDyLzSRqMI | Video-ensayo de cabeza parlante con insertos cada 1–3 s y subtítulo de 1–3 palabras que se mueve. |
| [`montaje-palabra-centrada-viaje`](skills/montaje-palabra-centrada-viaje) | DdNV-5dRAqI, Df_HqhsOl46 | B-roll de viaje con gancho de palabras apretadas y luego una sola palabra blanca al centro. |
| [`montaje-tarjetas-apiladas`](skills/montaje-tarjetas-apiladas) | DfTSYM_NBV7 | Match cuts con la cara alineada y ráfaga de tarjetas que se acomodan en la pantalla. |
| [`cinematographic-text`](skills/cinematographic-text) | DgNl2dyTFm7 | Texto tipo neón: golpes de una palabra, bloque serif + sans que se arma, subtítulo con resplandor. |
| [`cinematic-text-behind-character`](skills/cinematic-text-behind-character) | DfFjNVpIR1A | Frase enorme detrás de la persona (MediaPipe) que parpadea de blanco a rojo. |
| [`animacion-papel-rojo-negro`](skills/animacion-papel-rojo-negro) | Dgfh5SEx-fc | Explicativo dibujado en rojo y negro sobre papel arrugado, con trazo y letra a mano por pasos. |
| [`montaje-biografia-texto-grande`](skills/montaje-biografia-texto-grande) | DfnpMzdP3nC | Mini-biografía 16:9 con sans negrita gigante, texto detrás del sujeto y archivo. |
| [`tinta-particulas-tipografia`](skills/tinta-particulas-tipografia) | DdwyJtRKnIk | Blanco y negro a 18 fps con un color: fotos que se deshacen en partículas y brochazos de tinta. |
| [`motion-tipografia-retro-editorial`](skills/motion-tipografia-retro-editorial) | Dgkd_jJS0pW | Motion typography retro: tarjetas de color plano con textura de escaneo y texto redondeado. |
| [`montaje-documental-archivo-tipografico`](skills/montaje-documental-archivo-tipografico) | DfhzVs8q9NH, DgLsl-oOTR_ | Mini-documental de archivo de los 50–60 con virado por plano y tipografía grande. |
| [`portal-iris-zoom`](skills/portal-iris-zoom) | DfSJ2P5hE-3 | Zoom a un ojo hasta que la pupila se vuelve una ventana a otra imagen. |
| [`kinetic-typography-video-ensayo`](skills/kinetic-typography-video-ensayo) | DgrNN8aPHGM | Video-ensayo de noticias con tipografía cinética sobre negro y sobre metraje. |
| [`siluetas-tipografia-experimental`](skills/siluetas-tipografia-experimental) | Dfph8HIJt_d, DXB-_QLCAEs | Siluetas y tipografía gigante con video dentro de las letras, una palabra por golpe. |
| [`siluetas-alto-contraste`](skills/siluetas-alto-contraste) | De7QfA0T7fO, DdpGgJpO6Gs, DdmKrMEN_b- | Siluetas 1-bit con punteado y resplandor, cortes de 6–16 cuadros, y silueta negra sobre rojo de un canal que alterna con el plano natural por ventanas rectangulares que cambian por corte. |
| [`cinematic-journal-handwriting`](skills/cinematic-journal-handwriting) | DXFPWGTkXUW | Diario cinematográfico rojo-ámbar con una palabra roja por golpe y letra a mano. |
| [`glitch-onirico-terminal`](skills/glitch-onirico-terminal) | DfHtML4IP_9 | Franja apaisada con estrobo de 4 Hz, fallas y texto de terminal que se escribe (aviso de fotosensibilidad). |
| [`ensayo-visual-objetos-tipografia`](skills/ensayo-visual-objetos-tipografia) | DUpVZZSDI-L | Video-ensayo a 12 fps de objetos dibujados por código con texto enorme detrás. |
| [`edit-motivacional-palabra-gotica`](skills/edit-motivacional-palabra-gotica) | DfuhFHFRuPM | Edit motivacional oscuro con subtítulo de frase y palabra gótica gigante por corte. |
| [`cuaderno-mapa-mental-dibujado`](skills/cuaderno-mapa-mental-dibujado) | DeRmDLWoYI6 | Escritorio y cuaderno: frase serif detrás del lápiz, mapa mental foto a foto y hoja que se hace bola. |
| [`comic-edit`](skills/comic-edit) | DduRKPCy5Bd, Dg229NFp1PX | Montaje estilo cómic: periódico, recortes con contorno sobre trama, cajas de texto, letras con video dentro, visor que se abre, láseres, glitch y loop cenital de héroe que cambia de paleta (personajes y emblemas originales). |
| [`subtitulo-palabra-detras`](skills/subtitulo-palabra-detras) | DgqYwEnh0Mt | Subtítulo de una palabra en mayúsculas al centro que cambia con la voz y parece ir detrás del sujeto (fusión diferencia o máscara de persona). |
| [`subtitulado-luminoso`](skills/subtitulado-luminoso) | DgiUvTtNNJ- | Capa luminosa para clips de podcast o entrevista: subtítulo palabra por palabra con halo, palabra clave neón gigante, pastel con porcentajes, guías, tarjeta-documento, rótulo de nombre y logo. |
| [`frase-apilada-tipografias`](skills/frase-apilada-tipografias) | DS5JwJEjAAD | Frase sobre negro que se arma palabra por palabra en un bloque apilado y escalonado (serif chica + sans negrita) y una última palabra que cicla 9 tipografías. |
| [`comparativa-boceto-final`](skills/comparativa-boceto-final) | DfMzGyNBdUH | «Boceto vs video final»: dos tarjetas (boceto a lápiz generado por código y plano final) que cambian juntas por corte, con etiquetas pixel y zoom de entrada. |
| [`transicion-rectangulos-revelado`](skills/transicion-rectangulos-revelado) | De6cEBiI2rx | Transición de edit de anime: el plano siguiente se asoma por rectángulos de borde duro que saltan, se suman o se multiplican, con parpadeos de 1 cuadro. |
| [`recomendacion-dia-n-cartel`](skills/recomendacion-dia-n-cartel) | DPr3iaLjNdA | «Recomendación del día N»: ráfaga de planos de 3 cuadros con título por corte, tarjeta «DÍA N» sobre retícula, tarjeta con cartel y subtítulo serif amarillo por bloques. |
| [`cabeza-parlante-texto-lateral-tv`](skills/cabeza-parlante-texto-lateral-tv) | Dfa75PJgdta | Cabeza parlante en estudio oscuro con palabras grandes gris translúcido al lado, bloque blanco, cortes a película con destello y TV CRT que cambia de imagen. |
| [`documental-filosofia-grabado`](skills/documental-filosofia-grabado) | DffQDSRx4Z5 | Mini-documental de filosofía clásica: manchas de tinta, busto a grabado sobre blanco, espiral áurea encima, grabado que se dibuja sobre la escultura, letras griegas doradas y grabado sepia con emblema. |
| [`ojo-pez-texto-curvo`](skills/ojo-pez-texto-curvo) | Dehjq7QqHeo | Tarjeta que se abomba a disco de ojo de pez con texto en arco por el borde, palabras con resplandor, fichas 1·2·3 sobre bokeh y gancho de rayos de cómic. |
| [`video-ensayo-perfil-biografico`](skills/video-ensayo-perfil-biografico) | De9yb6rMm2s | Perfil biográfico de cortes rápidos con subtítulo mínimo al centro, virados cian/rojo/verde, mosaico que se destapa, foto con haz de luz, carta con título rojo y logo de rombos de luz. |
| [`zoom-infinito-mosaico`](skills/zoom-infinito-mosaico) | Dg3i1LDR2KE | Zoom infinito de foto en foto a 12 fps, mosaico que se aleja de 3×3 a 5×5 y gira, texto grande junto a la persona y palabra gigante de CTA. |
| [`ensayo-cinematico-titular-gotico`](skills/ensayo-cinematico-titular-gotico) | DgXVKKvx6mW | Ensayo vertical oscuro con titulares apilados (sans condensada + gótica roja) que llenan el ancho, subtítulo de máquina de escribir, pantalla VHS, foto redondeada y sello que gira. |
| [`edit-motivacional-hud-palabras`](skills/edit-motivacional-hud-palabras) | De9p0GAKVAV | Edit motivacional cinematográfico: marco HUD de cámara con palabras rojas que vuelan y se asientan, silueta rellena de rojo con palabra gótica, persona en círculo sobre planos técnicos, rostro en rebanadas, túnel de cuadros, código verde y silueta sobre atardecer. |

## Videos motivacionales (11 skills, con sonido)

### Galería de los motivacionales

Vista de 3 s de la prueba de cada formato (material de dominio público y dibujos por código). `reel-ensayo-mixed-media` todavía no tiene prueba renderizada.

<table>
<tr><td align="center" valign="top" width="20%"><a href="skills/comercial-deportivo-ritmo"><img src="docs/galeria/comercial-deportivo-ritmo.gif" width="130" alt="comercial-deportivo-ritmo"></a><br><sub><code>comercial-deportivo-ritmo</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/efecto-just-start"><img src="docs/galeria/efecto-just-start.gif" width="130" alt="efecto-just-start"></a><br><sub><code>efecto-just-start</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/reel-animacion-ilustrada"><img src="docs/galeria/reel-animacion-ilustrada.gif" width="130" alt="reel-animacion-ilustrada"></a><br><sub><code>reel-animacion-ilustrada</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/reel-flat-lay-producto"><img src="docs/galeria/reel-flat-lay-producto.gif" width="130" alt="reel-flat-lay-producto"></a><br><sub><code>reel-flat-lay-producto</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/reel-imagen-quieta-frase"><img src="docs/galeria/reel-imagen-quieta-frase.gif" width="130" alt="reel-imagen-quieta-frase"></a><br><sub><code>reel-imagen-quieta-frase</code></sub></td></tr>
<tr><td align="center" valign="top" width="20%"><a href="skills/reel-ritual-comunidad"><img src="docs/galeria/reel-ritual-comunidad.gif" width="130" alt="reel-ritual-comunidad"></a><br><sub><code>reel-ritual-comunidad</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/reel-simbolo-match-cut"><img src="docs/galeria/reel-simbolo-match-cut.gif" width="130" alt="reel-simbolo-match-cut"></a><br><sub><code>reel-simbolo-match-cut</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/reel-texto-es-la-imagen"><img src="docs/galeria/reel-texto-es-la-imagen.gif" width="130" alt="reel-texto-es-la-imagen"></a><br><sub><code>reel-texto-es-la-imagen</code></sub></td><td align="center" valign="top" width="20%"><a href="skills/reel-vida-vivida-montaje"><img src="docs/galeria/reel-vida-vivida-montaje.gif" width="130" alt="reel-vida-vivida-montaje"></a><br><sub><code>reel-vida-vivida-montaje</code></sub></td></tr>
</table>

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
