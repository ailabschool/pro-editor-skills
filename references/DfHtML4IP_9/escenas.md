# DfHtML4IP_9 — fichas por técnica

Todas viven en `kit/fx/gt_glitch_terminal.py`, escena `gt_escena`. Los tiempos del EDL van en cuadros del original
(60 por segundo); la escena los convierte al fps del EDL.

| # | Técnica | Dónde verla en el original | Cómo se pide |
|---|---|---|---|
| 1 | Letterbox vertical (franja 1080×787) | todo | `"franja": [0.2948, 0.7047]` (por defecto) |
| 2 | Estrobo 8/7 | 0–7.5 s | `eventos`: lista de `{"a", "b"}` en cuadros@60; lo que no está en un evento es negro |
| 3 | Exposición 4+3+1 dentro del destello | 1.32–1.45 s | tres eventos seguidos (`b` de uno = `a` del otro) con `expo`, `neg`, `mosh` distintos |
| 4 | Sobreexposición / bruma / muy oscuro | 3.07, 8.32, 19.57 s | `"expo": {"gan", "piso", "gamma"}`; blanco total: `{"tipo": "blanco", "nivel": 244}` |
| 5 | Negativo | 1.58 s | `"neg": true` |
| 6 | Umbral duro | 34.23 s | `"umbral": 150` |
| 7 | Halo | 1.83 s | `"halo": 0.3–1.0`, `"halo_sigma": 28` |
| 8 | Aberración rosa/verde | 0.57 s | `"ab": 6–14` (px) · función `gt_aberracion` |
| 9 | Anillos de falso color | 6.57–7.2 s, 36.3 s | `"tinte": 0.15–0.9`; velo: `"color": ["#ffd9ea", 0.22]` |
| 10 | Bloques corridos | 0.07 s | `"bloques": [n, px_max]` · `gt_bloques` |
| 11 | Barrido vertical | 33.3–33.8 s | `"barrido": 0.2–0.7` · `gt_barrido` |
| 12 | Datamosh | 36.38 s | `"mosh": {"src": otra_foto, "amp": 220–520}` · `gt_mosh` |
| 13 | Tirón de 1 cuadro | todo | `"tiron": 0.25` en el plano (probabilidad por cuadro) |
| 14 | Líneas de ruido | negros | `"lineas": n` en el evento; `"lineas_negro": 5` en el plano · `gt_lineas` |
| 15 | Texto terminal | todo | `"lineas": [...]` + `"texto": {"fuente": "sans"|"mono", "renglones_s": 11.5, "pagina": 172.5, "renglones": 34, "acento": "#ff7a1a"}`; los renglones que empiezan con `*` llevan el acento |
| 16 | Etiquetas numéricas | todo | `"etiquetas": {"niveles": [0,0,0,5,10,18,30,42]}`; `null` para quitarlas |
| 17 | Plataforma | todo | `"plataforma": {"tintes": [...], "modo": "linea"}`; `null` para quitarla |
| 18 | Contorno arcoíris derretido | 42.8–43.5 s | evento `{"tipo": "contorno", "derrite": [0, 0.3], "sat": 0–0.9, "src": foto_de_fondo}` |
| 19 | Destello de lente | 34.82 s | evento `{"tipo": "destello", "bruma": 38}` |
| 20 | Grano | todo | `"grano": 5` en el plano |
| 21 | Cierre de marca | (no está en el original) | escena `gt_cierre` |

## Orden de capas (de abajo hacia arriba)
foto en gris → mosh → exposición → negativo / umbral → barrido → falso color → bloques → halo → aberración → viñeta →
líneas → suavizado 0.7 px → tirón → plataforma → etiquetas → texto → grano. Fuera de la franja, negro.

## Trampas
- A 30 fps cada destello son 4 cuadros y cada negro 3 o 4 (alternados): no intentes «cuadrarlo» a 8 cuadros, usa los
  tiempos@60 y deja que la escena muestree. Los golpes de 1 cuadro@60 pueden caer entre dos cuadros y perderse.
- El texto se suma sobre lo oscuro y se resta sobre lo claro (umbral 165): si lo dibujas siempre en blanco desaparece
  en las fotos quemadas.
- La saturación es la firma: si la media pasa de ~8/255 ya parece «glitch de plantilla». El color va solo en filos y anillos.
- No bajes la viñeta en las fotos medias: es lo que deja leer la columna de texto.
