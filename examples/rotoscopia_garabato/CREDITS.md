# Créditos del material (rotoscopia_garabato)

Nada sale del video de referencia (DWzXqqbDmkm): ni cuadros, ni personas, ni dibujos, ni sonido.

## Tomas filmadas (Mixkit Stock Video Free License)
La [licencia](https://mixkit.co/license/) permite usarlas dentro de un video, no redistribuir el clip suelto: no van en el repo; tráelas con `python3 kit/material.py examples/rotoscopia_garabato`.

| Archivo (`src/`) | Clip de Mixkit | Qué se ve | Tramo |
|---|---|---|---|
| `canta.mp4` | [3286](https://mixkit.co/free-stock-video/3286/) | cantante y banda en un cuarto con humo | 4.6–10.4 s |
| `voz.mp4` | [478](https://mixkit.co/free-stock-video/478/) | cantante de perfil con micrófono | 4.6–8.0 s |
| `escena.mp4` | [490](https://mixkit.co/free-stock-video/490/) | cantante de cuerpo entero en el escenario | 10.0–17.0 s |
| `melena.mp4` | [51840](https://mixkit.co/free-stock-video/51840/) | baterista de cabello largo, de espaldas | 0.0–4.0 s |
| `salto.mp4` | [452](https://mixkit.co/free-stock-video/452/) | bailarín de breakdance sobre fondo claro | 9.5–19.0 s |
| `banda.mp4` | [3291](https://mixkit.co/free-stock-video/3291/) | banda en ensayo, blanco y negro | 0.0–6.0 s |
| `guitarra.mp4` | [3584](https://mixkit.co/free-stock-video/3584/) | guitarrista al aire libre | 6.0–10.0 s |
| `sombra.mp4` | [44154](https://mixkit.co/free-stock-video/44154/) | guitarrista a contraluz sobre rojo | 0.0–4.0 s |
| `foco.mp4` | [1033](https://mixkit.co/free-stock-video/1033/) | bailarín en el piso bajo un reflector | 8.0–13.0 s |
| `baquetas.mp4` | [3280](https://mixkit.co/free-stock-video/3280/) | manos de baterista, blanco y negro | 0.0–3.0 s |
| `platillo.mp4` | [427](https://mixkit.co/free-stock-video/427/) | platillo y baquetas en el escenario | 0.0–4.0 s |
| `cuerdas.mp4` | [475](https://mixkit.co/free-stock-video/475/) | mano en el brazo de la guitarra | 6.0–10.0 s |

## Grabados (dominio público, vienen en el repo)
José Guadalupe Posada, ca. 1892, The Metropolitan Museum of Art, Open Access (CC0). Recortados y pasados a PNG con alfa.

| Archivo (`src/`) | Obra |
|---|---|
| `calavera_sombrero.png` | [A skeleton with her back turned wearing a coat and hat](https://www.metmuseum.org/art/collection/search/735222) |
| `calavera_chistera.png` | [A profile of a skeleton with a tophat, a coat, and glasses](https://www.metmuseum.org/art/collection/search/735219) |

- **Por código** (`kit/fx/gb_garabato.py`): la impresión a dos tintas, el papel, los rayos y todos los dibujos.
- **Máscara de persona**: `selfie_segmenter` de MediaPipe (Apache 2.0).
