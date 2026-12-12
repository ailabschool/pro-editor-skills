# Créditos del ejemplo `tipografia_cinetica`

Todo el metraje es de dominio público (archive.org). No se usa nada del reel de referencia: ni personas, ni marcas, ni logotipos, ni textos.
Los clips están recortados, recodificados a H.264 24 fps, sin audio.

| Archivo | Título | Autor / fuente | Licencia (como aparece en el ítem) | URL |
|---|---|---|---|---|
| `src/conferencista.mp4` (persona para el texto detrás; recorte 04:04–04:22) | The Grand Design: A Lecture on U.S. Foreign Policy (Reel 2) | Prelinger Archives | Etiqueta de dominio público de Prelinger en archive.org | https://archive.org/details/200768_The_Grand_Design_R2 |
| `src/conferencista_matte.mp4` | Mate (silueta) calculado con MediaPipe selfie_segmenter sobre el clip anterior (`hacer_matte.py`) | generado por código | derivado del clip anterior | — |
| `src/manos_cheque.mp4` (src 06:53–07:01) | Using the Bank (1947) | Encyclopaedia Britannica Films, Prelinger Archives | creativecommons.org/licenses/publicdomain/ | https://archive.org/details/Usingthe1947 |
| `src/oficina.mp4` (src 03:42–03:50) | Using the Bank (1947) | Encyclopaedia Britannica Films, Prelinger Archives | creativecommons.org/licenses/publicdomain/ | https://archive.org/details/Usingthe1947 |
| `src/consola.mp4` (src 04:30–04:38) | On Guard! The Story of SAGE (1956) | IBM Corporation, Military Products Division, Prelinger Archives | creativecommons.org/licenses/publicdomain/ | https://archive.org/details/OnGuard1956 |
| `src/cohete.mp4` (src 00:53–01:01) | Space Shuttle Launch and Landing Highlights | NASA (JSC video collection) | creativecommons.org/publicdomain/mark/1.0/ | https://archive.org/details/SpaceShuttleLaunchAndLandingHighlights |
| `src/tierra.mp4` (src 00:33–00:41) | NASA Earth Observations | NASA JSC | creativecommons.org/publicdomain/mark/1.0/ | https://archive.org/details/NASAEarthObservations |

Nota: los ítems de Prelinger se apoyan en la etiqueta de dominio público del propio archivo (no se verificó cada película por separado).

Gráficos (iconos, sprite de puntos, logotipo «A1 · Lab de ejemplo», gráfica, titular «NOTICIAS») generados por código; no representan marcas reales.
Textos en pantalla: escritos para este ejemplo. **Las cifras (53 millones, 4.7 millones, 2 TPS, 40 TPS, 30, «12 de marzo», «2027») son inventadas, solo de ejemplo.**

Tipografías (todas OFL, en `kit/fonts/`): Inter (variable, eje óptico), Archivo (variable ancho 62–125 y peso; `kit/fonts/kt/Archivo-OFL.txt`),
IBM Plex Mono Medium (`kit/fonts/kt/IBMPlexMono-OFL.txt`), PT Serif, Montserrat.


> **Nota del repo público:** `src/conferencista.mp4` no se incluye aquí porque la ficha de "The Grand Design" en archive.org no trae una marca explícita de dominio público. Bájalo de la URL de arriba con el mismo recorte (o cámbialo por un clip con marca PD explícita) y ponlo en `src/` antes de correr `build_edl.py`.
