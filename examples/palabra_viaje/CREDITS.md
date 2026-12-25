# Créditos del ejemplo `palabra_viaje` («La ventana»)

Todo lo filmado viene de **Mixkit** (https://mixkit.co), con licencia **Mixkit Stock Video Free License** (https://mixkit.co/license/#videoFree): se puede usar gratis dentro de un video, también comercial y sin atribución, pero **no se puede redistribuir el clip suelto**. Por eso los MP4 no van en el repo: `python3 kit/material.py examples/palabra_viaje` los baja de su sitio y corta el tramo exacto (lista en `material.json`). La licencia de cada uno se comprobó en su ficha el 25 de diciembre de 2026.

> **Ojo con Mixkit:** no todo ahí es de uso comercial. Los clips que solo se ofrecen en 720p suelen traer «Mixkit Restricted License» (uso personal). Mira la licencia en la ficha antes de usar uno nuevo.

Las personas salen de espaldas o a lo lejos; la pieza no las identifica ni les atribuye lo que dice el texto. La matrícula pintada en el ala del avión se difumina en el etalonaje y también la marca de la mochila y la parte trasera de la camioneta (`tapa`, trayectos `ALA`, `MOCHILA` y `COCHE` de `build_edl.py`).

| Archivo | Título en Mixkit | Licencia | Desde, dura | Ficha |
|---|---|---|---|---|
| `src/ventana.mp4` | Plane flying over a city at night | Free | 1.0 s, 6.0 s | https://mixkit.co/free-stock-video/plane-flying-over-a-city-at-night-3361/ |
| `src/curva.mp4` | Curve on a snowy forest road | Free | 10.4 s, 3.4 s | https://mixkit.co/free-stock-video/curve-on-a-snowy-forest-road-3317/ |
| `src/bosque.mp4` | Pine trees in a snowy forest | Free | 0.6 s, 5.0 s | https://mixkit.co/free-stock-video/pine-trees-in-a-snowy-forest-3410/ |
| `src/abrazo.mp4` | Tourists walking on the snow among pine trees | Free | 0.0 s, 3.4 s | https://mixkit.co/free-stock-video/tourists-walking-on-the-snow-among-pine-trees-3341/ |
| `src/cabanas.mp4` | Huts in a snowy forest | Free | 1.0 s, 3.0 s | https://mixkit.co/free-stock-video/huts-in-a-snowy-forest-3325/ |
| `src/espera.mp4` | Person walking in a snowy pine forest | Free | 0.3 s, 4.6 s | https://mixkit.co/free-stock-video/person-walking-in-a-snowy-pine-forest-3313/ |
| `src/cumbre.mp4` | People walking on the snowy summit | Free | 0.4 s, 4.6 s | https://mixkit.co/free-stock-video/people-walking-on-the-snowy-summit-3335/ |
| `src/fotos.mp4` | Photographer walking on snow in a forest | Free | 2.4 s, 6.4 s | https://mixkit.co/free-stock-video/photographer-walking-on-snow-in-a-forest-3309/ |
| `src/luna.mp4` | Moon in the sky a snowy forest | Free | 1.0 s, 4.4 s | https://mixkit.co/free-stock-video/moon-in-the-sky-a-snowy-forest-3350/ |

Tipografías: Inter y Montserrat (SIL OFL, `kit/fonts/`).
Guion, texto en pantalla y tiempos: propios. De los reels de referencia (DdNV-5dRAqI y Df_HqhsOl46) se tomaron medidas; no se reutiliza ninguna imagen, frase ni sonido.

## Material de la versión anterior (sigue en `src/`, ya no se usa en ningún EDL)

Video del National Park Service de EE. UU. (obra del gobierno federal, dominio público). Archive.org marca cada
artículo con Public Domain Mark 1.0 (`licenseurl: https://creativecommons.org/publicdomain/mark/1.0/`). Se recortaron
tramos de 1–5 s, cuadrados (1080×1080 → 720×720), 24 fps, sin audio. No aparecen personas identificables.

| Archivo (src/) | Fuente (identificador archive.org) | Título | Autor | Tramo | Licencia | URL |
|---|---|---|---|---|---|---|
| acantilado_excursionistas.mp4 | nps-video-grca-nankoweap-granaries---hikers-pan-to-river | Nankoweap Granaries - Hikers, Pan to River (Grand Canyon NP) | NPS Video: Blum, Wells, and Wang | 0.5–4.1 s | Dominio público (obra federal, PDM 1.0) | https://archive.org/details/nps-video-grca-nankoweap-granaries---hikers-pan-to-river |
| rio_vuelo_canon.mp4 | nps-video-grca-flying-downstream | Flying Downstream (Grand Canyon NP) | NPS Video: Richard Burton | 2.0–4.6 s | Dominio público (PDM 1.0) | https://archive.org/details/nps-video-grca-flying-downstream |
| rio_rapido_pinos.mp4, rio_rapido_detalle.mp4 | nps-video-romo-b-roll-swift-water-flowing-in-summer-in-roaring-river-near-alluvial-fan | B-Roll: Swift Water Flowing in Summer in Roaring River (Rocky Mountain NP) | NPS | 1.0–4.8 s y 9.0–10.2 s | Dominio público (PDM 1.0) | https://archive.org/details/nps-video-romo-b-roll-swift-water-flowing-in-summer-in-roaring-river-near-alluvial-fan |
| canon_aereo_desert_view.mp4, canon_cielo_bruma.mp4 | nps-video-grca-desert-view-rim-country---b-roll-video | Desert View Rim Country - B-Roll Video (Grand Canyon NP) | NPS Video: Richard Burton | 3.0–6.8 s y 26.0–30.4 s | Dominio público (PDM 1.0) | https://archive.org/details/nps-video-grca-desert-view-rim-country---b-roll-video |
| risco_redwall_cielo.mp4, risco_redwall_sol.mp4 | nps-video-grca-redwall-limestone-abutment-in-sun---b-roll-video | Redwall Limestone Abutment in Sun - B-roll Video (Grand Canyon NP) | NPS Video: Richard Burton | 0.5–5.0 s y 12.0–13.2 s | Dominio público (PDM 1.0) | https://archive.org/details/nps-video-grca-redwall-limestone-abutment-in-sun---b-roll-video |
| nubes_atardecer.mp4 | nps-video-romo-b-roll-clouds-over-mountain-peaks-at-sunset | B-Roll: Clouds Over Mountain Peaks at Sunset (Rocky Mountain NP) | NPS | 2.0–7.4 s | Dominio público (PDM 1.0) | https://archive.org/details/nps-video-romo-b-roll-clouds-over-mountain-peaks-at-sunset |
