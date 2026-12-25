# Créditos del ejemplo `tinta_particulas`

Pieza: «De mi abuelo recuerdo el sombrero». Texto, montaje y dibujo propios. Del reel de referencia solo se midieron tiempos, tamaños y
tonos: no hay cuadros, texto, marca ni personas de él.

Quienes salen son modelos de catálogo. No llevan nombre y nada de lo escrito está en su boca: habla quien narra. La historia es ficción.

## Video (no viene en el repo: lo trae `kit/material.py`)

Todo es de Mixkit, con su licencia gratuita para video (*Mixkit Stock Video Free License*): se puede usar dentro de un video, también
comercial, sin dar crédito; **no** se puede redistribuir el clip suelto. Por eso no están aquí. `python3 kit/material.py examples/tinta_particulas`
los baja de su fuente y los corta igual (lista en `material.json`).

| Archivo en `src/` | Clip de Mixkit | Tramo | En qué cuadros sale |
|---|---|---|---|
| `vaquero_acomoda.mp4`, `vaquero_saluda.mp4` | [525](https://mixkit.co/free-stock-video/cowboy-at-sunset-525/) · hombre con sombrero, a contraluz | 12.6–17.3 s y 3.4–7.0 s | 0–41, 89–132, 173–178, 179–241, 376–405 |
| `rostro.mp4` | [49910](https://mixkit.co/free-stock-video/face-of-an-intellectual-old-man-playing-chess-49910/) · hombre mayor de lentes, de frente | 2.6–6.0 s | 42–110, 173–178 |
| `sien.mp4` | [49896](https://mixkit.co/free-stock-video/close-view-of-an-old-man-playing-chess-49896/) · la misma persona, más cerca | 6.6–8.8 s | 133–170, 200–201 |
| `ella.mp4` | [555](https://assets.mixkit.co/videos/555/555-1080.mp4) · mujer joven | 6.6–9.5 s | 196–197, 406–449 |
| `cocina.mp4` | [545](https://assets.mixkit.co/videos/545/545-1080.mp4) · mujer en una cocina con luz de ventana | 12.7–15.3 s | 268–297 |
| `album.mp4` | [547](https://assets.mixkit.co/videos/547/547-1080.mp4) · manos con fotos | 9.0–12.0 s | 133–170 |
| `camino.mp4` | [517](https://assets.mixkit.co/videos/517/517-1080.mp4) · persona de espaldas en un camino | 3.2–6.2 s | 133–170, 173–178 |
| `fogata.mp4` | [514](https://mixkit.co/free-stock-video/person-by-a-campfire-514/) · persona junto a una fogata | 3.6–7.0 s | 242–267 |
| `cafe.mp4` | [513](https://mixkit.co/free-stock-video/people-pouring-a-warm-drink-around-a-campfire-513/) · manos que sirven algo caliente | 6.4–9.4 s | 133–170 |
| `broche.mp4` | [4644](https://mixkit.co/free-stock-video/photo-album-opened-by-a-man-4644/) · álbum de fotos que se abre | 1.5–3.5 s | 198–199 |
| `oleo.mp4` | [51017](https://mixkit.co/free-stock-video/texture-of-a-painting-with-fresh-paints-close-up-51017/) · textura de óleo fresco | 5.0–5.6 s | 171–172 |

Los cuatro `*_mate.mp4` (la silueta de la persona) los hace `hacer_mate.py` en tu máquina: los dos del vaquero, con la rotoscopia de
`siluetas.json`; los otros dos, con MediaPipe.

> Al armar el ejemplo, la página de las fichas de Mixkit no abría desde nuestro servidor. Los once clips tienen su versión de 1080 en
> descarga abierta, que es lo que distingue a los de licencia gratuita de los restringidos; antes de publicar tu video, abre la ficha y
> confirma que dice *Free License*.

## Imagen que sí viene en `src/`

| Archivo | Qué es | Licencia | Fuente |
|---|---|---|---|
| `papel_arrugado.jpg` | relieve de papel arrugado, hecho con el material `Paper003` | CC0 1.0 | https://ambientcg.com/view?id=Paper003 |
| `abadia.jpg`, `cielo.jpg`, `mar.jpg`, `monje.jpg`, `ventana.jpg` | pinturas de Caspar David Friedrich; eran de la versión anterior y ya no se usan | dominio público | Wikimedia Commons |
| `rostro.jpg`, `rostro_cerca.jpg` | autorretrato de Rembrandt (1659); tampoco se usan ya | dominio público | Wikimedia Commons |

## Tipografías (en `kit/fonts/`, SIL OFL 1.1, con su licencia al lado)

| Fuente | Dónde se ve |
|---|---|
| Arimo (`fa/Arimo-var.ttf`) | textos a máquina, mayúsculas del bloque, rejilla |
| EB Garamond (`fa/EBGaramond-var.ttf`, `tp/EBGaramond-Italic-var.ttf`) | anillo, «la», cocina; en cursiva, la tarde |
| La Belle Aurore (`jw/LaBelleAurore.ttf`) | «noche» |
| Reenie Beanie (`jw/ReenieBeanie.ttf`) | «y la borro» |
| Montserrat (`Montserrat-*.ttf`) | solo la versión AI Lab School |
