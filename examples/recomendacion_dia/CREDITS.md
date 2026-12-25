# Créditos del material — ejemplo recomendacion_dia

Todo el video sale de una sola película de dominio público. No se usa nada del reel de referencia (ni la película, ni el
cartel, ni los textos).

| Archivo (src/) | Fuente | Título | Autor | Tramo de la fuente | Licencia | URL |
|---|---|---|---|---|---|---|
| rafaga.mp4 (25 momentos de 3 cuadros), fision.mp4, avion.mp4, atomo_rojo.mp4, profesor.mp4, alfiletero.mp4, sistema.mp4, atomo_azul.mp4, estadio.mp4, mapa.mp4, cubo.mp4, ciudad.mp4 | archive.org, identificador `a-is-for-atom-1953` (copia 1440×1080 de la National Film Preservation Foundation / Library of Congress); la misma película está en Prelinger Archives como `isforAto1953` | «A Is for Atom» (1953) | John Sutherland Productions (dir. Carl Urbano), película patrocinada | 12 tramos de 1.2–2.2 s entre 0:50 y 12:24 | Dominio público (Public Domain Mark 1.0 en `a-is-for-atom-1953`; «Public Domain» en Prelinger) | https://archive.org/details/a-is-for-atom-1953 · https://archive.org/details/isforAto1953 |
| gigante.mp4, cartel.png | misma película; el cartel es un cuadro de `gigante.mp4` con título propio, hecho con `hacer_cartel.py` | «A Is for Atom» (1953) | John Sutherland Productions | — | Dominio público | misma URL |
| cartel_ailab.png | hecho por código con `hacer_cartel.py ailab` (Pillow) | — | este repositorio | — | propio | — |

Tratamiento: recorte 3:4 (810×1080 de 1440×1080) → 720×960, 24 fps, sin audio, H.264. Se evitaron los cuadros con el
logotipo del patrocinador, emblemas institucionales, la caricatura de un científico real y los rótulos de créditos.

Tipografías (kit/fonts/rd/, SIL OFL 1.1, licencias incluidas): Anton, Fraunces (itálica variable) y Roboto Serif
(instancia fija ancho 75 / peso 460 generada con fontTools a partir de la variable). Instrument Serif (cartel) y Montserrat ya venían en kit/fonts (OFL).

Textos en pantalla: propios (no son traducción del reel).
