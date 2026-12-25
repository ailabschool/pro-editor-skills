# DS5JwJEjAAD — fichas por técnica

## 1. Bloque apilado que se arma palabra por palabra
- **Cuándo**: todo el reel (4 bloques: 66, 47, 51 y 89 cuadros a 30 fps).
- **Qué se ve**: negro liso; al centro, un bloque chico de 3 renglones. Las palabras aparecen una por una, completas,
  en un cuadro. Cada renglón tiene su tipografía (serif chica / sans negrita) y su tamaño, y arranca más a la derecha.
- **Medidas**: alto de x 0.019–0.034 del alto; renglones a 0.009 del alto entre línea base y tope de x siguiente; bloque de
  0.19–0.47 del ancho centrado en (0.50, 0.495); 10–17 cuadros entre palabras.
- **EDL**: un plano por bloque.
  `{"scene":"fa_frase","dur":66,"bg":"#000000","color":"#fcf2db","look":"none","clean":true,"soft":0.45,
    "words":[{"w":"Primero","font":"serif","f":5,"x":0.2528,"y":0.4672,"xh":0.0188}, ...]}`
- **Trampas**: no agregar fundido ni escala; no centrar los renglones (van escalonados); no separarlos de más
  (van apretados, pero sin que una letra tape a otra).

## 2. Reemplazo de bloque
- **Cuándo**: cuadros 66, 113, 164.
- **Qué se ve**: el bloque completo desaparece y en ese mismo cuadro ya está la primera palabra del siguiente, en otra
  posición y con otra tipografía. Sin negro, sin transición.
- **EDL**: corte entre planos `fa_frase`; la primera palabra del plano nuevo lleva `"f": 0`. Solo el primer bloque del
  video deja 5 cuadros de negro (`"f": 5`).

## 3. Ciclo de tipografías en la última palabra
- **Cuándo**: cuadros 181–252 (72 cuadros, 9 variantes de 7–9 cuadros).
- **Qué se ve**: la palabra final entra enorme en sans negrita (xh 0.048) y cada ~8 cuadros cambia de tipografía en
  seco: plumón, didona gorda, brocha, mayúsculas finas, Cooper, manuscrita, mayúsculas estrechas, cursiva fina. Todo
  lo demás (los dos renglones de arriba y el signo de cierre) queda quieto.
- **Medidas**: variantes 2–9 ajustadas a 0.11 del ancho, centradas en x 0.499, tope de la x en y 0.512.
- **EDL**: en la palabra
  `{"w":"voz","font":"sans","f":17,"x":0.3806,"y":0.55,"xh":0.0484,"first_big":true,
    "cycle":[{"font":"sans"},{"font":"mano","dy":…},{"font":"gorda","dy":…},...],"cycle_frames":[9,8,9,8,8,7,9,7,7],
    "fit_w":0.1639,"cx":0.5014,"top":0.5172}` y el punto aparte: `{"w":".","font":"sans","f":26,"x":0.593,"y":0.55,"xh":0.0367}`.
  `misma_base()` en `build_edl.py` calcula los `dy` para que todas compartan línea base y el punto no parezca brincar.
- **Trampas**: una sola palabra cicla (la última, la que lleva el sentido); que no cambie de ancho ni brinque de lugar
  (por eso `fit_w` + `cx` + `top`); menos de 6 cuadros por variante ya no se lee, más de 10 se siente lento.

## 4. Acabado
- Ninguno: `"look":"none"`, `"clean":true`, `finish` en ceros. Solo `soft` 0.45 para el borde. Color único #f7f0d8
  (`#fcf2db` en el EDL).
