# Créditos del material (siluetas_contraste)

Nada de los reels de referencia (De7QfA0T7fO, DdpGgJpO6Gs, DdmKrMEN_b-) se reutiliza: ni imágenes, ni personajes, ni textos. Clips recortados a
640 px de ancho, sin audio. Las figuras, el contador, los letreros, la espiral, el ojo y la esfera se dibujan por código.

| Archivo | Fuente | Licencia declarada | URL |
|---|---|---|---|
| `src/cohete.mp4` | archive.org `SpaceShuttleLaunchAndLandingHighlights`, NASA (JSC) | Public Domain Mark 1.0 | https://archive.org/details/SpaceShuttleLaunchAndLandingHighlights |
| `src/tierra.mp4` | archive.org `NASAEarthObservations`, NASA JSC | Public Domain Mark 1.0 | https://archive.org/details/NASAEarthObservations |
| `src/huracan.mp4` | archive.org `HurricaneFlorence180912`, NASA Johnson Space Center | Public Domain Mark 1.0 | https://archive.org/details/HurricaneFlorence180912 |
| `src/fabrica.mp4`, `src/multitud.mp4` | archive.org `Achievem1955`, «Achievement USA» (1955), Sound Masters, Prelinger Archives | creativecommons.org/licenses/publicdomain/ | https://archive.org/details/Achievem1955 |
| `src/radar.mp4` | archive.org `OnGuard1956`, «On Guard! The Story of SAGE» (1956), IBM, Prelinger Archives | creativecommons.org/licenses/publicdomain/ | https://archive.org/details/OnGuard1956 |
| `src/barco.mp4` | archive.org `navy_initiation_at_sea`, película casera, Prelinger Archives | creativecommons.org/licenses/publicdomain/ | https://archive.org/details/navy_initiation_at_sea |
| `src/nubes_atardecer.mp4` | archive.org `nps-video-romo-b-roll-clouds-over-mountain-peaks-at-sunset`, National Park Service | Dominio público (obra federal, PDM 1.0) | https://archive.org/details/nps-video-romo-b-roll-clouds-over-mountain-peaks-at-sunset |
| `src/conferencista.mp4` | archive.org `200768_The_Grand_Design_R2`, «The Grand Design: A Lecture on U.S. Foreign Policy (Reel 2)», Prelinger Archives | Etiqueta de dominio público de Prelinger en archive.org | https://archive.org/details/200768_The_Grand_Design_R2 |
| `src/conferencista_matte.mp4` | Máscara calculada con MediaPipe selfie_segmenter (`hacer_matte.py`) | derivado del clip anterior | — |
| `src/cielo_liso.jpg` | Wikimedia Commons, «Ansel Adams - National Archives 79-AA-E17», Ansel Adams para el National Park Service (c. 1941–42), U.S. National Archives | Dominio público (obra del gobierno federal de EE. UU.) | https://commons.wikimedia.org/wiki/File:Ansel_Adams_-_National_Archives_79-AA-E17.jpg |
| `src/cielo_nubes.jpg` | Wikimedia Commons, «Ansel Adams - National Archives 79-AA-G08», Ansel Adams para el National Park Service (c. 1941–42), U.S. National Archives | Dominio público (obra del gobierno federal de EE. UU.) | https://commons.wikimedia.org/wiki/File:Ansel_Adams_-_National_Archives_79-AA-G08.jpg |
| Persona de `build_edl_reel.py` (busto de espaldas y figura con brazos abiertos) | Dibujada por código (`sa_figura_reel`); no copia a la persona del reel | propia | — |
| Tipografía | Montserrat (`kit/fonts/`, OFL 1.1) | SIL OFL 1.1 | — |

Notas: los títulos Prelinger se apoyan en la etiqueta de dominio público del propio archive.org (no verificada película por película).
Los textos en pantalla («TIEMPO RESTANTE», «SISTEMA», «ALERTA», «APRENDE», el CTA) son propios.


**Versión pública:** `src/conferencista.mp4` y `src/conferencista_matte.mp4` no se incluyen en el repo ni en el paquete público: el título «The Grand Design» no trae licencia explícita en sus metadatos de archive.org. Para correr los planos 129/137 y `build_edl_roja.py`, pon un clip propio de una persona hablando en `src/conferencista.mp4` y genera la máscara con `python3 hacer_matte.py src/conferencista.mp4 src/conferencista_matte.mp4`.
