# Créditos del material — ejemplo siluetas_tipo

| Archivo (src/) | Fuente | Título | Autor | Licencia | URL |
|---|---|---|---|---|---|
| silueta_matte.mp4 | Mate (silueta blanca sobre negro) calculado con MediaPipe selfie_segmenter a partir de un recorte de 9 s; solo se usa el contorno, la persona no es identificable | The Grand Design: A Lecture on U.S. Foreign Policy (Reel 2) | Prelinger Archives | Dominio público (etiqueta de Prelinger en archive.org) | https://archive.org/details/200768_The_Grand_Design_R2 |
| nubes.mp4 | nps-video-romo-b-roll-clouds-over-mountain-peaks-at-sunset, 2.0–7.4 s | B-Roll: Clouds Over Mountain Peaks at Sunset (Rocky Mountain NP) | National Park Service | Dominio público (obra federal, PDM 1.0) | https://archive.org/details/nps-video-romo-b-roll-clouds-over-mountain-peaks-at-sunset |
| rio.mp4 | nps-video-romo-b-roll-swift-water-flowing-in-summer-in-roaring-river-near-alluvial-fan, 1.0–4.8 s | B-Roll: Swift Water Flowing in Summer in Roaring River (Rocky Mountain NP) | National Park Service | Dominio público (PDM 1.0) | https://archive.org/details/nps-video-romo-b-roll-swift-water-flowing-in-summer-in-roaring-river-near-alluvial-fan |

Generado por código (sin fuente externa): personas de cuerpo entero, bocetos técnicos (péndulo, calculadora, grabadora, escala), cuadrícula, cono de luz,
texturas (sol, fuego, nebulosa, agua, hielo), manchas de tinta, estrellas, logotipo geométrico del HUD.

Tipografías (kit/fonts/sx/, todas SIL OFL 1.1, licencias incluidas): Inter e Inter Italic (variable), Barlow Semi Condensed ExtraBold, IBM Plex Mono Medium,
Alfa Slab One, Righteous, Great Vibes, Shadows Into Light. Montserrat (kit/fonts/, OFL) para la versión AI Lab School.

Textos en pantalla: propios, en español, sobre IA y aprendizaje. No se copió a ninguna persona, marca, logotipo ni texto de los reels de referencia.
Para rehacer el mate con otra persona: `python3 hacer_matte.py clip.mp4 src/silueta_matte.mp4 selfie_segmenter.tflite 9`.


> **Nota del repo público:** `src/silueta_matte.mp4` no se incluye aquí porque sale de "The Grand Design", cuya ficha en archive.org no trae una marca explícita de dominio público. Genéralo con `hacer_matte.py` a partir de ese clip (o de otro con marca PD explícita) antes de correr `build_edl.py`.
