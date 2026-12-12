# Fichas por técnica — DfuhFHFRuPM

Cuadros a 30 fps. Todo vive en `kit/fx/mg_palabra_gotica.py`.

## 1. Palabra gótica (`mg_gotica`, GFX)
- Qué es: una palabra (o frase corta) en letra gótica blanca, enorme, centrada, con punto final. Es el golpe del edit.
- Medidas: ancho de tinta 0.62–0.79 del ancho para una palabra; 0.64–0.89 para 2–4 palabras; y 0.50 (o 0.667 cuando
  el plano tiene el sujeto arriba). Dura 28–30 cuadros; la frase larga 45; el cierre 81.
- Entrada/salida: corte. Nada de fundido ni escala.
- EDL: `{"type":"mg_gotica","text":"aprende.","start":446,"dur":30,"w":0.79,"y":0.667,"over_finish":true}`
- Varias líneas: `"text": ["Hoy aprendo","Mañana practico"]`, `"leading": 1.08`.
- Fuentes: `"font": "cook"` (por defecto) · `"maguntia"` · `"pirata"`.

## 2. Subtítulo de frase (`mg_sub`, GFX global)
- La frase completa de golpe, 1–5 renglones, y 0.747, tamaño 0.0305, Inter Bold, sombra suave. Va en el `gfx` global
  para que cruce los cortes. Se parte sola a 0.64 del ancho (o con `\n`).
- EDL: `{"type":"mg_sub","text":"…","start":264,"dur":21,"over_finish":true}`
- No coincide en pantalla con la palabra gótica: termina el subtítulo donde empieza la palabra.

## 3. Fuga de luz (`mg_fuga`, escena)
- Lista de cuadros; cada uno es un preset (`azul_naranja`, `negro_naranja`, `azul`, `quemado`, `rojo`, `negro`,
  `magenta_alto`, `magenta_pie`, `magenta`, `magenta_bajo`, `magenta_fin`, `negro_magenta`, `naranja`, `ambar_azul`,
  `blanco`) o una lista de paradas `[[y, "#hex"], …]`. El último se sostiene.
- Patrón medido: 3–4 cuadros de color → 2–8 de `blanco` → 1–2 de color → plano siguiente.
- `"lider": {"fill": false, "color": "#e07a1e"}` dibuja el rectángulo redondeado del líder (contorno sobre negro,
  relleno rojo sobre blanco).
- Usa `"clean": true` (el ejemplo lo pone solo) para que el blanco no lleve viñeta.

## 4. Destello con marco (`mg_marco`, POST)
- Velo turquesa #6fd8d4 al 58 % + marco oscuro de esquinas redondeadas, en los cuadros de `"on": [[0,9],[25,27],…]`.
- Solo en la apertura (primeros 2.4 s).

## 5. Barras de falla (`mg_barras`, POST con `pre: true`)
- Barras verticales de colores desde `y0` hasta abajo, franja arcoíris encima. `blanco` quema a blanco lo de arriba;
  `rgb` separa canales y desplaza bandas (1 cuadro). Patrón: 6 c con y0 0.89 → 6 c con 0.80 → 3 c quemados →
  7 c con y0 0.45 → 1 c RGB.

## 6. Estática (`mg_estatica`, POST) y CRT (`mg_crt`, escena)
- Estática: 1 cuadro de nieve a color entre dos planos oscuros.
- CRT: 5 cuadros de pantalla azul con letra sans enorme, el primero quemado; justo antes de la palabra gigante.

## 7. Umbral con grano (`mg_umbral`, POST con `pre: true`)
- Gris + ruido → umbral a 2 tonos. `thr` alto (150–175) deja el cuadro casi negro con luces granuladas;
  `neg` para grabados de fondo claro; `suave` 5–9 para manchas (caleidoscopio); `cada: 3` con `hold: 3` para la serie
  a 10 fps.

## 8. Parpadeo (`mg_parpadeo`, POST)
- `"patron": [[3,1],[5,0.3],[2,1],[4,0.3],[3,1],[3,0.3]]` sobre los primeros 20 cuadros de una pintura.

## 9. Libro con frase resaltada (`mg_libro`, escena)
- Páginas generadas (texto propio), una cada 3 cuadros, escala y giro distintos; la frase resaltada cae siempre en
  (hx 0.40, hy 0.548). 64 cuadros = 21 páginas. Después: la misma frase en gótica.
- EDL: `{"scene":"mg_libro","dur":64,"frase":"No tengas miedo","paso":3}`

## 10. Caleidoscopio monocromo (motor + `mg_umbral`)
- `"fx": {"mirror": "quad"}` sobre un grabado + `mg_umbral` con `suave`.

## 11. Looks por plano
Paradas en `examples/palabra_gotica/build_edl.py`: `AZUL`, `NEON`, `VERDE` (visión nocturna), `AMBAR`, `TEAL_OSC`,
`GRIS`, `CALIDO`, `BOSQUE`, `MAR`, `MONO`. Ajusta la exposición con `fx.gain` hasta la luminancia media del plano
(negros 17–30, oscuros 30–60, medios 70–110).
