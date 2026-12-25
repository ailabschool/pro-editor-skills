# Créditos del material — «33 horas»

Seis piezas cortas de un mismo documental: el viaje de una ola del Pacífico hasta la frontera de Tijuana y San Diego.

## Qué es dato y qué es ilustración
- **Datos reales**: los de las boyas, la carta y el satélite. La boya 46006 midió 12.34 m de altura significante y 17.39 s de periodo el 27 de diciembre de 2023 a las 18:40 UTC; la 46232, frente a la frontera, midió 4.54 m el 29 a las 03:56 UTC. Son 33 horas y 16 minutos, a 1 996 km.
- **Ilustración**: las tomas de mar y de surfistas no son de esa marejada ni de ese lugar. Nadie está identificado, y el texto es del narrador, no de las personas que salen.

## NOAA (dominio público, vienen en el repo)
| Archivo | De dónde sale |
|---|---|
| `boya_46006.txt`, `boya.jpg` | [Histórico 2023 de la boya 46006](https://www.ndbc.noaa.gov/data/historical/stdmet/46006h2023.txt.gz), National Data Buoy Center. `hacer_documentos.py` pasa los renglones con oleaje, sin cambiar cifras, a la imagen |
| serie de alturas del contador | [Histórico 2023 de la boya 46232](https://www.ndbc.noaa.gov/data/historical/stdmet/46232h2023.txt.gz), 28 dic 12:56 a 29 dic 06:56 UTC, una lectura por hora |
| `carta_ruta.jpg`, `carta_boya.jpg`, `carta_costa.jpg` | Recortes de la [carta 530, noviembre de 1977](https://historicalcharts.noaa.gov/jpgs/530-11-1977.jpg), Office of Coast Survey. No sirve para navegar |
| `tormenta.mp4` | Satélite GOES-18, banda infrarroja 13 (`noaa-goes18/ABI-L2-CMIPF`), un cuadro cada 30 min del 27 dic 2023 04:30 al 28 dic 02:30 UTC, con la baja centrada |

NOAA no respalda este ejemplo.

## Clips de Coverr (no vienen en el repo)
[Licencia de Coverr](https://coverr.co/license): uso libre, también comercial, sin crédito obligatorio, pero no permite repartir los archivos sueltos. Por eso cada quien los baja con `python3 kit/material.py examples/hipercorte_tecnicas`. Al 25 de diciembre de 2026 ninguno estaba marcado como de paga ni como generado con IA.

| Archivo | Clip | Desde | Dura |
|---|---|---|---|
| `rostro.mp4` | [hombre se frota la cara](https://coverr.co/videos/a-surfer-rubs-his-face-near-the-sea-preparing-for-surfing) | 0.0 s | 6.0 s |
| `cierre.mp4` | [se cierra el traje](https://coverr.co/videos/surfer-zipping-up-wetsuit-on-beach-before-hitting-the-waves) | 0.0 s | 6.2 s |
| `traje.mp4` | [se pone el traje](https://coverr.co/videos/man-putting-on-wetsuit-near-the-beach-in-preparation-for-surfing) | 3.2 s | 4.4 s |
| `cera.mp4` | [encera la tabla](https://coverr.co/videos/man-in-wetsuit-waxing-surfboard-by-the-beach) | 3.4 s | 3.7 s |
| `camina.mp4` | [camina al agua con la tabla](https://coverr.co/videos/surfer-walking-towards-the-ocean-waves-with-surfboard) | 5.6 s | 3.9 s |
| `roca.mp4` | [silueta sobre la roca](https://coverr.co/videos/woman-films-surfer-in-ocean-from-rocky-shore-with-video-camera) | 0.4 s | 5.0 s |
| `mira.mp4` | [hombre de gorra mira el mar](https://coverr.co/videos/man-in-baseball-hat-and-sunglasses-standing-by-the-sea-at-sunset) | 4.0 s | 4.4 s |
| `espera.mp4` | [mujer mira el mar](https://coverr.co/videos/surfer-woman-sitting-on-fence-gazing-at-the-ocean) | 3.0 s | 4.4 s |
| `contraluz.mp4` | [silueta con tabla al atardecer](https://coverr.co/videos/surfer-girls-silhouette-at-sunset-zebygkzgda) | 4.2 s | 6.6 s |
| `cera_macro.mp4` | [mano sobre la tabla](https://coverr.co/videos/man-waxes-a-surfboard-r1souwhivc) | 2.0 s | 3.6 s |
| `tubo.mp4` | [surfista en el tubo](https://coverr.co/videos/surfer-gets-a-barrel-in-indonesia-7lfiwecvvn) | 11.2 s | 6.4 s |
| `ola_a.mp4` | [surfista en la ola](https://coverr.co/videos/surfing-on-the-waves-ta2zecjirc) | 6.0 s | 7.6 s |
| `ola_b.mp4` | [surfista en la ola](https://coverr.co/videos/riding-the-waves-zl6keleefb) | 12.0 s | 6.0 s |
| `ola_c.mp4` | [surfista en la ola](https://coverr.co/videos/slow-motion-surfing-ohgirhmuvh) | 10.2 s | 7.0 s |
| `ola_gris.mp4` | [surfista en la ola](https://coverr.co/videos/man-surfing-eafd6tglba) | 4.0 s | 5.0 s |
| `muralla.mp4` | [olas grandes cerca de la costa](https://coverr.co/videos/large-waves-crashing-near-the-coast-6r6htvpc5r) | 10.4 s | 6.8 s |
| `fuerte.mp4` | [oleaje contra las rocas](https://coverr.co/videos/large-waves-crashing-on-the-rocky-shore-b4kvcmy1on) | 0.6 s | 3.2 s |
| `negra.mp4` | [olas oscuras que chocan](https://coverr.co/videos/waves-crashing-together-i1yzbtucpt) | 3.0 s | 4.4 s |
| `noche.mp4` | [rompiente de noche](https://coverr.co/videos/waves-breaking-at-the-seashore-eqqmadu1fb) | 0.4 s | 3.4 s |
| `sol.mp4` | [mar y sol bajo](https://coverr.co/videos/surfing-as-the-sunsets-qtac5by1kl) | 5.6 s | 3.2 s |
| `cenital.mp4` | [cuatro surfistas desde arriba](https://coverr.co/videos/man-paddling-over-the-waves-azelzcjuiu) | 6.0 s | 5.0 s |
| `rema.mp4` | [surfista que rema](https://coverr.co/videos/paddling-over-the-waves-h3avhn5grv) | 0.2 s | 3.2 s |
| `gorro.mp4` | [hombre con gorro en día de tormenta](https://coverr.co/videos/a-focused-man-on-a-stormy-day) | 1.0 s | 3.8 s |
| `salto.mp4` | [salta al agua con la tabla](https://coverr.co/videos/jumping-in-the-sea-whilst-holding-a-surfboard-mh4wxzsssm) | 2.2 s | 5.4 s |
