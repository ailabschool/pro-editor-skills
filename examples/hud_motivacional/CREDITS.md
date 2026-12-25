# Créditos del material (hud_motivacional)

Nada del reel de referencia (De9p0GAKVAV) se reutiliza: ni personas, ni tomas, ni sus palabras. El texto en pantalla es propio.

## Lo que usa el video

Tomas de **Mixkit** (mixkit.co), con la *Mixkit Stock Video Free License*: se pueden usar dentro de un video, también comercial, pero **no redistribuir como clip suelto**. Por eso ni los clips ni lo que sale de ellos (`p_*_mate.mp4`, `t_*.jpg`) vienen en el repo: los trae y los calcula `python3 kit/material.py examples/hud_motivacional`. Consultadas el 25 de diciembre de 2026; la licencia puede cambiar, revísala antes de publicar: https://mixkit.co/license/

Las personas son modelos del rodaje, sin identificar. Las palabras son del narrador, no de ellas.

| Archivo | Toma | Desde (s) | Dura (s) | Licencia |
|---|---|---|---|---|
| `src/p_frente.mp4` | https://mixkit.co/free-stock-video/intimidating-face-of-a-martial-arts-fighter-40995/ | 1.5 | 1.1 | Free (tiene 1080p) ¹ |
| `src/p_venda.mp4` | https://mixkit.co/free-stock-video/girl-putting-a-bandage-on-her-hands-before-a-fight-40987/ | 3.3 | 1.6 | Free (tiene 1080p) ¹ |
| `src/p_guante.mp4` | https://mixkit.co/free-stock-video/person-putting-on-gloves-for-mixed-martial-arts-40994/ | 0.6 | 1.4 | Free (tiene 1080p) ¹ |
| `src/p_herida.mp4` | https://mixkit.co/free-stock-video/face-of-a-fighter-exhausted-during-a-fight-40988/ | 0.2 | 1.6 | Free (aviso de Mixkit) |
| `src/p_sudor.mp4` | https://mixkit.co/free-stock-video/look-of-an-exhausted-mixed-martial-arts-fighter-40978/ | 2.6 | 1.6 | Free (aviso de Mixkit) |
| `src/p_golpe1.mp4` | https://mixkit.co/free-stock-video/point-of-view-fighting-in-a-ring-against-a-girl-40980/ | 0.3 | 1.6 | Free (tiene 1080p) ¹ |
| `src/p_golpe2.mp4` | https://mixkit.co/free-stock-video/intense-mixed-martial-arts-combat-between-two-women-40985/ | 4.8 | 1.6 | Free (aviso de Mixkit) |
| `src/p_golpe3.mp4` | https://mixkit.co/free-stock-video/point-of-view-fighting-in-a-ring-against-a-girl-40980/ | 3.0 | 2.2 | Free (tiene 1080p) ¹ |
| `src/p_golpe4.mp4` | https://mixkit.co/free-stock-video/point-of-view-fighting-in-a-ring-against-a-woman-40984/ | 0.4 | 2.0 | Free (aviso de Mixkit) |
| `src/p_reja.mp4` | https://mixkit.co/free-stock-video/two-women-fighting-on-the-edge-of-a-ring-40982/ | 2.4 | 2.0 | Free (aviso de Mixkit) |
| `src/p_sentada.mp4` | https://mixkit.co/free-stock-video/mixed-martial-arts-fighter-sitting-in-a-ring-40983/ | 2.0 | 6.4 | Free (tiene 1080p) ¹ |
| `src/p_mirada.mp4` | https://mixkit.co/free-stock-video/face-of-a-fighter-exhausted-during-a-fight-40988/ | 7.6 | 3.4 | Free (aviso de Mixkit) |
| `src/p_rostro.mp4` | https://mixkit.co/free-stock-video/look-of-an-exhausted-mixed-martial-arts-fighter-40978/ | 14.6 | 2.5 | Free (aviso de Mixkit) |
| `src/p_calienta.mp4` | https://mixkit.co/free-stock-video/female-fighter-spinning-in-a-ring-to-warm-up-40986/ | 14.2 | 2.4 | Free (aviso de Mixkit) |
| `src/p_perfil.mp4` | https://mixkit.co/free-stock-video/young-wrestler-woman-warming-up-on-a-ring-40976/ | 15.0 | 3.6 | Free (tiene 1080p) ¹ |
| `src/p_espalda.mp4` | https://mixkit.co/free-stock-video/young-wrestler-woman-warming-up-on-a-ring-40976/ | 8.0 | 4.2 | Free (tiene 1080p) ¹ |
| `src/p_puno.mp4` | https://mixkit.co/free-stock-video/female-fighter-spinning-in-a-ring-to-warm-up-40986/ | 16.6 | 2.2 | Free (aviso de Mixkit) |
| `src/p_amanece.mp4` | https://mixkit.co/free-stock-video/silhouette-of-woman-stretching-her-arms-780/ | 7.2 | 2.75 | Free (aviso de Mixkit) |

¹ No tengo guardado el aviso `copyrightNotice` de esa ficha; el clip sí existe en 1080p, y en Mixkit los de licencia restringida solo salen en 720p (comprobado en 24 clips con aviso: 12 libres y 12 restringidos, 24 aciertos). Confírmalo en su página antes de publicar.

Mates: MediaPipe (Apache-2.0). Marco, rótulos, palabras, franjas y túnel: `kit/fx/hm_hud_motivacional.py`.

## Material de la versión anterior (ya no lo usa el EDL)

Se conserva en `src/` porque es de dominio público o CC0 y sirve para probar las demás escenas del plugin.

| Archivo | Título | Autor / fuente | Licencia declarada | URL |
|---|---|---|---|---|
| `src/joven2.mp4`, `src/mujer.mp4`, `src/camisa.mp4` (640×480, 24 fps, sin audio) | Using the Bank (1947) | Encyclopaedia Britannica Films · Prelinger Archives (`Usingthe1947`) | `licenseurl`: creativecommons.org/licenses/publicdomain/ | https://archive.org/details/Usingthe1947 |
| `src/joven2_matte.mp4`, `src/mujer_matte.mp4`, `src/camisa_matte.mp4` | Mates de persona de los clips anteriores | Generados con MediaPipe selfie_segmenter (Apache-2.0) | Derivados del mismo material | — |
| `src/nubes_atardecer.mp4` | B-Roll: Clouds Over Mountain Peaks at Sunset (Rocky Mountain NP) | National Park Service (`nps-video-romo-b-roll-clouds-over-mountain-peaks-at-sunset`) | Dominio público (obra federal, PDM 1.0) | https://archive.org/details/nps-video-romo-b-roll-clouds-over-mountain-peaks-at-sunset |
| `src/fuego_cerca.mp4` (46.5–50 s), `src/fuego_bosque.mp4` (95–99 s); 640×360, 24 fps, sin audio | Conducting a Prescribed Fire B-Roll Video (Grand Canyon NP) | NPS / M. Quinn (`nps-video-grca-conducting-a-prescribed-fire-b-roll-video`) | Public Domain Mark 1.0 | https://archive.org/details/nps-video-grca-conducting-a-prescribed-fire-b-roll-video |
| `src/retrato_01_cma127573.jpg` | A Bearded Man Wearing a Hat (c. 1655–60) | Rembrandt van Rijn · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1950.252 |
| `src/retrato_03_cma153406.jpg` | Portrait of a Youth as Saint Sebastian (late 1480s) | Marco d'Oggiono · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1986.9 |
| `src/retrato_04_cma122348.jpg` | A Young Man with a Chain (c. 1629 or 1632) | Rembrandt van Rijn · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1942.644 |
| `src/retrato_06_cma152263.jpg` | Portrait of a Man (c. 1620) | Tanzio da Varallo · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1985.143 |
| `src/retrato_08_cma97167.jpg` | Portrait of a Young Man (c. 1530) | Dosso Dossi · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1916.803 |
| `src/retrato_11_cma119701.jpg` | Portrait of a Man (c. 1510s) | Bartolomeo Veneto · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1940.539 |
| `src/retrato_12_cma302194.jpg` | Portrait of a Man Holding a Watch (c. 1665–70) | Pieter Cornelisz van Slingelandt · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/2017.105 |
| `src/retrato_13_cma97156.jpg` | Portrait of an Old Man (mid-1500s) | Giulio Campi · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1916.794 |
| `src/tarjeta_a00_cma159467.jpg` | Pont-de-Buis, on the Doufine, France (c. 1865) | Jules DuClos · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1996.242 |
| `src/tarjeta_b00_cma313228.jpg` | Darjeeling. Kinchinjunga and the Snows from Beechwood Park (1890) | Photoglob Co. · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/2018.217 |
| `src/tarjeta_b01_cma127571.jpg` | Portrait of a Man, Possibly Girolamo Rosati (1533–34) | Lorenzo Lotto · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1950.250 |
| `src/tarjeta_b02_cma153753.jpg` | An Effect of the Sun, Normandy (c. 1856) | Gustave Le Gray · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1987.54 |
| `src/tarjeta_b03_cma151298.jpg` | Prater Landscape (c. 1831) | Ferdinand Georg Waldmüller · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1983.155 |
| `src/tarjeta_b05_cma135238.jpg` | Paul Lafond and Alphonse Cherfils Examining a Painting (c. 1878–80) | Edgar Degas · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1958.25 |
| `src/tarjeta_b06_cma167142.jpg` | Portrait of a Man (1880) | Gustave Caillebotte · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/2009.157 |
| `src/pintura_incendio_cma122351.jpg` | The Burning of the Houses of Lords and Commons, 16 October 1834 (1835) | J. M. W. Turner · Cleveland Museum of Art | CC0 (Open Access) | https://clevelandart.org/art/1942.647 |

Tipografías (SIL OFL 1.1): Inter, Montserrat y Shadows Into Light (`kit/fonts/`), UnifrakturCook e IBM Plex Mono (`kit/fonts/hm/`).
