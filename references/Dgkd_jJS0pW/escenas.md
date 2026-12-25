# Fichas por técnica · Dgkd_jJS0pW

Todas son `items` de la escena `re_card` (`kit/fx/re_retro_editorial.py`). `at` = cuadro local de la tarjeta. Tamaños: altura
de mayúscula en fracción del alto; x en fracción del ancho.

## 1. Tarjeta base (`re_card`)
- Original: f31–94, 151–222, 1180–1264. Fondo plano + 48 líneas finas por alto + guías doradas + empuje lento 5.5 %.
- EDL: `{"scene":"re_card","dur":64,"bg":"#000000","tex":"vhs","guides":{"h":[0.419,0.835],"v":[0.003,0.993]},"push":0.026,"clean":true,"look":"none","items":[...]}`
- `tex`: `vhs` (líneas), `paper` (rojo, crema), `paint` (azul del arranque), `none` (blanco, cierre).
- Error típico: dejar `push` en tarjetas de más de 2 s con texto pegado al borde (x < 0.04): el texto se sale. Usa x ≥ 0.047.

## 2. Bloque en esquina, palabra por palabra (`block`)
- Original: f33, 42 (arriba-izq.) y 54, 63, 74, 79 (abajo-der.).
- `{"type":"block","x":0.048,"y":0.151,"align":"l","size":0.061,"gap":0.27,"lines":[[["APRENDER",2]],[["IA",11]]]}`
- Corte seco por palabra; cada palabra nace en su lugar final. Nunca fundido ni rebote.

## 3. Etiqueta + palabra clave (`block` con tamaño por línea)
- Original: «WITH JUST» 0.045 sobre «ONE / WORD.» 0.113 dorado, alineado a la derecha en x 0.917.
- `{"type":"block","x":0.917,"y":0.50,"align":"r","lines":[{"words":[["CON",23],["SOLO",32]],"size":0.045,"gap":0.42},{"words":[["UN",43]],"size":0.113,"gap":0.16,"color":"#f2cc52"},{"words":[["CURSO.",48]],"size":0.113,"color":"#f2cc52"}]}`

## 4. Par de palabras con rojo cursiva y línea (`block` + `link`)
- Original: f95–150 sobre blanco. Negro + rojo cursiva; la línea se traza en 11 cuadros entre las dos palabras del 2.º par.
- `{"type":"link","at":32,"dur":11,"x0":0.355,"y0":0.509,"x1":0.475,"color":"#d02022"}`; palabra roja: `["PRÁCTICA",18,{"color":"#d02022","italic":true}]`.

## 5. Óvalo a mano (`oval` en la línea)
- Original: f189–196 («ONE»), f570 («HUMAN»). `{"words":[["SOLA",38]],"oval":{"dur":6}}` lo ajusta solo a la línea.
- Manual: `{"type":"oval","at":38,"dur":6,"x":0.81,"y":0.63,"rx":0.12,"ry":0.06}`.

## 6. Corchetes (`brackets` en la línea)
- Original: f1234 «[BOX].». `{"words":[["CAJA",54]],"size":0.105,"color":"#f2cc52","brackets":{}}`; el punto va en otro bloque.

## 7. Destello (`sparkle`)
- Original: f74–82, f197–205. `{"type":"sparkle","at":43,"x":0.80,"y":0.60,"size":0.035,"dur":8}`. Máximo 2 por tarjeta.

## 8. Imagen pop con sombra desfasada (`pop_image`)
- Original: f290–338 (azul) y 339–367 (rojo). Sube en 9 c; cambia de foto en f304, 308, 313.
- `{"type":"pop_image","at":1,"srcs":[...],"every":5,"swap_from":9,"x":0.495,"y":0.585,"w":0.40,"h":0.57,"rz":-4,"rise":9,"rise_from":0.48,"shadow":{"color":"#dda23c","dx":0.022,"dy":-0.012,"rz":3}}`
- Cartel con paralelogramo (f223–256): `w` 0.45, `h` 0.98, `rz` −1.5, `shadow` `{"color":"#3d4ee6","dx":0.035,"dy":-0.03,"rz":5,"sx":1.04}`.

## 9. Recorte circular (`circle`)
- Original: f368–397 (r 0.385) y f1154–1179 (r 0.20, sale de detrás de la tarjeta pop en 4 c).
- `{"type":"circle","at":0,"x":0.30,"y":0.44,"r":0.385,"every":3,"stop":false,"srcs":[...]}`. No uses imágenes casi negras.

## 10. Foto con marco de puntos + línea + calcomanía (`dots_image`, `link`, `sticker`)
- Original: f764–799. Foto cambia en los cuadros locales 1, 4, 7…; la línea tarda 18 c.
- `{"type":"dots_image","at":0,"swap_from":1,"x0":0.47,"y0":0.02,"x1":0.975,"y1":0.975,"every":3,"stop":false,"srcs":[...]}`

## 11. Ilustración recortada con borde (`cutout`)
- Original: f718–763. `{"type":"cutout","at":0,"art":"bulb","x":0.76,"y":0.52,"size":0.74,"every":6,"paper":{"x0":0.46,"color":"#c98a2b"},"star":{"r":0.37,"color":"#d7261e"}}`
- Con PNG propio con alfa: `"src":"src/mi_recorte.png"` en lugar de `art`.

## 12. Columna de iconos (`icons`)
- Original: f440–489. `{"type":"icons","at":3,"x":0.50,"r":0.047,"pitch":0.093}`.

## 13. Tarjeta pop (`pop_tile`)
- Original: f1135–1179, paleta nueva cada 3 c. `{"type":"pop_tile","at":0,"x":0.29,"y":0.49,"size":0.40,"every":3}`.

## 14. Arranque y cierre (`disc`, `parens`, `brand`)
- Destello de 1 cuadro: tarjeta `dur` 1 con `disc`. Paréntesis: `{"type":"parens","at":0,"x0":0.115,"x1":0.885,"y":0.5,"h":0.065}`.
- Cierre: `{"type":"brand","at":0,"x":0.5,"y":0.53,"name":"TU MARCA","tag":"#APRENDE HACIENDO","fade":10}` sobre negro liso, sin empuje ni grano.

## Piezas agregadas después (medidas a ojo en el tramo 29.3–36.1 s)

| Pieza | Dónde está en el reel | Cómo se reproduce |
|---|---|---|
| Media pantalla + panel con rayos | 29.3–30.7 s | `toma` (x0–x1) y `panel` con `"modo": "rayos"`; palabras apiladas al centro del panel, una cada 3–6 cuadros |
| Iris de color | 30.7–30.9 s | `"tin": {"type": "re_iris", "frames": 6, "color": …}` |
| Diagonal con objeto que cambia de variante | 32.7–33.8 s | `panel` con `diag` + `cutout` con `srcs`, `cambia` y el nombre de cada variante con `hasta` |
| Tachón | no está en el reel | `tacha`, para desmentir una palabra |
