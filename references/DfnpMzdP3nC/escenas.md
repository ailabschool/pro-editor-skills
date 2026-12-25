# Fichas por técnica — reel DfnpMzdP3nC

Cada ficha: qué se ve · números medidos · cómo se hace con el plugin `kit/fx/bt_biografia_texto.py`.
Todos los planos llevan `"look": "none", "finish": LIMPIO, "clean": true` (acabado limpio, sin grano).

## 1. Destellos + palabra gigante (`bt_palabra_gigante`)
- **Se ve:** 4 destellos de planos técnicos de 1–3 cuadros, 1 cuadro negro y luego una palabra blanca enorme por golpe sobre
  negro; una tira de plano azul salta de lugar en cada golpe; la cifra final se escribe dígito a dígito y cierra con el plano
  azul a cuadro completo durante 3 cuadros.
- **Números:** alto de mayúscula 0.48 (palabras), 0.55 → 0.667 (cifra); cifra en x 0.075–0.925; estados de 2–10 cuadros;
  azul #0d37f6; negro #020001.
- **EDL:** `{"scene":"bt_palabra_gigante","dur":52,"destellos":[{"f":0,"estilo":"blanco"},{"f":2,"estilo":"sepia"},{"f":6,"estilo":"cian"},{"f":8,"estilo":"negro"}],"estados":[{"f":9,"texto":"El","alto":0.48,"x":0.60,"y":0.30,"tiras":[[0,0.31]]}, … {"f":49,"texto":"2023","alto":0.667,"x":0.075,"lleno":true}]}`
- **Cuidado:** una palabra por estado; nunca dos palabras a la vez. La cifra no debe pasar de 0.85 del ancho (el plugin condensa solo).

## 2. Foto a pantalla + flecha con nombre (`bt_foto` con `pantalla` + GFX `bt_flecha`)
- **Se ve:** retrato de grupo a cuadro completo; solo el protagonista nítido; flecha curva blanca que lo señala y su nombre.
- **Números:** franja nítida 0.22 del ancho; flecha de (0.27, 0.46) a (0.43, 0.28), grosor 0.02; nombre em 0.092; aparece con el corte.
- **EDL:** `{"scene":"bt_foto","pantalla":true,"src":…,"foco":{"x":0.5,"w":0.24,"blur":12},"gfx":[{"type":"bt_flecha","de":[0.25,0.46],"a":[0.385,0.27],"etiqueta":"Sofía, 17","et_x":0.13,"et_y":0.565,"trazo":2}]}`

## 3. Foto en marco sobre negro + bloque (`bt_foto` + GFX `bt_bloque`)
- **Se ve:** foto impresa flotando sobre negro, apenas girada; 2–3 renglones blancos apretados encima, a la izquierda.
- **Números:** caja 0.183, 0.126, 0.629, 0.748; giro ±1°; texto em 0.092, interlínea 0.082, x 0.21; corte seco, 22–30 cuadros.
- **EDL:** `{"scene":"bt_foto","src":…,"caja":[0.183,0.126,0.629,0.748],"rz":-0.5,"gfx":[{"type":"bt_bloque","modo":"palabras","ritmo":0,"lineas":[…],"x":0.21,"y":0.507,"size":0.092,"paso":0.082}]}`

## 4. Palabras enormes detrás del sujeto (`bt_detras`)
- **Se ve:** foto en ventana casi a pantalla; tres palabras enormes apiladas entran una a una y quedan tapadas por la persona.
- **Números:** ventana x 0.081–0.917; em 0.368, interlínea 0.275, x 0.135, primera línea base 0.354; entran en los cuadros 4, 8, 16.
- **EDL:** `{"scene":"bt_detras","src":…,"caja":[0.081,0,0.917,1],"size":0.368,"paso":0.275,"x":0.135,"y0":0.354,"lineas":[{"f":4,"texto":"con"},{"f":8,"texto":"cero"},{"f":16,"texto":"miedo."}]}`
- **Cuidado:** la persona debe ocupar la mitad derecha y dejar fondo libre a la izquierda; si la máscara tapa más de la mitad
  de una palabra, cambia el recorte o la foto. Con varias personas la máscara las toma a todas.

## 5. Barra de carga retro (`bt_carga`)
- **Números:** 18 cuadros, sube 10.8 % cada 2 cuadros; barra 0.175–0.825 × 0.39–0.61; celda 24 px.
- **EDL:** `{"scene":"bt_carga","dur":18,"texto":"CARGANDO"}` (`src` para usar un cielo propio; `color` para el tono).

## 6. Bloque que funde de gris a blanco sobre entrevista (GFX `bt_bloque`, modo `fade`)
- **Números:** 3 renglones, x 0.081, base 0.612, em 0.112, interlínea 0.100; 16 cuadros con ease-out cuadrático; plano de 72 cuadros.
- **EDL:** plano normal `{"src":…,"look":ENTREV,"gfx":[{"type":"bt_bloque","modo":"fade","cuadros":16,"lineas":[…],"x":0.081,"y":0.612,"size":0.112,"paso":0.100}]}`
- Variante `modo: "karaoke"` (gris 45 % → blanco por palabra, `ritmo` cuadros por palabra, `sube` 3) si se quiere el barrido real.

## 7. Foto que entra deslizando + flecha + número (`bt_foto` con `entra`)
- **Números:** 24 cuadros, lineal, 55 px/cuadro, de dx −0.692 a 0; flecha y número en el cuadro 19; plano de 45 cuadros.
- **EDL:** `{"scene":"bt_foto","caja":[0.20,0.059,0.59,0.878],"rz":1,"entra":{"tipo":"desliza","dx":-0.692,"cuadros":24,"curva":"linear"},"gfx":[{"type":"bt_flecha","start":19,"de":[0.33,0.745],"a":[0.494,0.555],"etiqueta":"6","circulo":true,"et_x":0.292,"et_y":0.835}]}`

## 8. Sitio web antiguo (`bt_sitio`)
- **A pantalla:** captura ampliada que sube 0.0011 del alto por cuadro, empuje 1 → 1.02, columna izquierda desenfocada.
- **En ventana:** caja vertical `[0.27,0.03,0.45,0.94]` o ancha `[0.14,0.03,0.72,0.94]`, estática, corte seco entre ventanas (22–29 cuadros).
- **EDL:** `{"scene":"bt_sitio","estilo":"tienda"|"portal"|"panel","titulo":"mis apuntes","seed":4}`; `src` para una captura propia.
- **Cuidado:** nunca capturas de sitios reales con marca; usa las páginas por código o una captura de un sitio propio.

## 9. Bloque palabra por palabra que cruza el corte (GFX global `bt_bloque`, modo `palabras`)
- **Números:** 8 palabras en los cuadros 3, 8, 15, 20, 26, 33, 35, 45 (≈ 4.3/s); x 0.157, base 0.355, em 0.100, interlínea 0.091.
- **EDL:** en la raíz `"gfx":[{"type":"bt_bloque","start":CUADRO_GLOBAL,"dur":57,"modo":"palabras","cuadros_palabra":[3,8,15,20,26,33,35,45],"lineas":[…]}]`

## 10. Logotipo + cifra que se completa (`bt_logo` + `bt_bloque` negro)
- **Números:** logotipo alto 0.80 centrado, empuje 1 → 1.05; texto negro x 0.085, base 0.278, em 0.115; palabras en 3, 8, 23, 25, 31, 38, 47.
- **EDL:** `{"scene":"bt_logo","dur":72,"color":"#ff7a1a","forma":"chispa","gfx":[{"type":"bt_bloque","modo":"palabras","cuadros_palabra":[3,8,23,25,31,38,47],"lineas":["Y hoy,","ya enseñó a","+300 personas"],"color":"#0b0b0b",…}]}`
- **Cuidado:** logotipo propio (`src` PNG con alfa) o el genérico; nunca el de una marca ajena.

## 11. Botón + cursor (`bt_boton`, GFX `bt_cursor`)
- **Números:** 13 cuadros; cursor (0.41, 0.24) → (0.47, 0.53) en 10 cuadros, ease-out; flecha → mano en el cuadro 2; clic al llegar.
- **EDL:** `{"scene":"bt_boton","dur":13,"texto":"Crea tu agente","cursor":{"puntos":[[0,0.41,0.24],[10,0.47,0.53]],"mano_desde":2,"clic":10}}`

## 12. Cierre negro (`bt_cierre`)
- **Números:** em 0.054, centrado en y 0.49; 47 cuadros la primera línea, corte, 51 la segunda.
- **EDL:** `{"scene":"bt_cierre","dur":72,"textos":[{"f":0,"texto":"¿Quieres aprender IA desde cero?"},{"f":47,"texto":"Comenta APRENDER y síguenos","color":"#ff7a1a"}]}`

## No reconstruido (material, no técnica)
Laptop que se abre con la foto dentro (2.2–4.4 s), ojos macro, juego y BASIC antiguos a pantalla, pasillo en ventana 4:3,
planos nocturnos con rótulo pequeño centrado, multitudes y edificios: son planos de material con corte seco y, a lo más, un
rótulo pequeño (em 0.06) que se hace con `bt_bloque` o con `title` del motor.

## 13. Recortes que entran uno por palabra (`bt_recorte`) — variante propia
- **Se ve:** plano técnico azul a pantalla; cuatro palabras enormes a la izquierda y cuatro recortes de una misma foto; cada palabra
  trae el suyo, que sube 0.10 del alto en 5 cuadros. No está en el reel: junta su plano azul (ficha 1) con su texto detrás del sujeto (ficha 4).
- **Números del ejemplo:** palabras y recortes en los cuadros 4, 13, 22 y 31; em 0.27 en 16:9 y 0.228 en 9:16; `vela` 0.62 baja el contraste del plano.
- **EDL:** `{"scene":"bt_recorte","src":"src/partes.jpg","mates":[{"mate":"src/partes_1.png","f":4}, …],"foto_caja":[0.28,0.105,0.70],"lineas":[{"f":4,"texto":"cada","x":0.045,"y":0.245}, …]}`
- **Cuidado:** corta la foto donde termina el mate limpio (aquí, a la rodilla); deja un respiro entre la palabra más larga y el primer recorte.

## 14. Foto en azul dentro de las tiras (`bt_palabra_gigante` con `foto`) — variante propia
- La misma tira que salta, pero deja ver a la protagonista en dos tintas (#0d37f6 y blanco). `"plano": true` en un estado regresa al plano por código.
