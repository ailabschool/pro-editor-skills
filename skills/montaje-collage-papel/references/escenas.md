# Fichas por técnica — DfsWa0dpXb5 (todas con `scene: "cp_collage"`, capas en orden de dibujo)

1. **Parpadeo de fotos por palabra** (0-23): `marco` con `srcs` (lista de [src, seg]) y `cada: 2`; `s: [1, .65]`.
2. **Marco que crece y se vuelve estática** (23-54): dos `marco` encimados, el segundo con `ruido: true` desde el cuadro 13.
3. **Palabra sola en papel** (54-66): sólo `texto` negro 0.18 H.
4. **Título a mano sobre video que falla** (66-108): `marco` con `glitch: true`; 3 `texto` `font: marcador`, `grosor: 2`, tamaños 0.17/0.12/0.19.
5. **Foto que se rompe en paneles** (108-156): `marco` con `celdas` (rectángulos en fracción del marco, con `f0/f1`) y `hueco: 14`; palabras negras en los huecos.
6. **Manchas blancas sobre caras** (156-186): `extras: [{"d":"tapar","caras":[[x,y,r]],"crece":[2,14],"cuerpos":[...],"f_cuerpos":17,"bandas_desde":26}]`.
7. **Personaje con palabras alrededor** (186-233): `personaje` `claqueta`; la frase va antes del personaje (detrás de la cabeza) y luego se repite después (delante).
8. **Garabatos sobre foto B/N + recorte rasgado** (233-280): `marco` `bw`, `extras` mancha/puntos/espiral, `rasgado: {"f0":36, "tiras":[x,y,w,h]}`, `recorte` kraft.
9. **Marco fijo grande con frase chica** (280-300).
10. **Pantalla dividida** (B, 25+24 cuadros): dos `marco` 0.402x0.712 en x 0.291 / 0.706; luego `texto` `font: fino` enorme encima de los dos.
11. **Personaje en papel con arbustos** (B, 51): `personaje` `sudadera` `s: [.55,.72]`, `arbustos`, `recorte` que cae.
12. **Vaso sobre fieltro** (C, 60): `fondo: "fieltro"`, `vaso` con `nivel` [[0,.72],[50,.22],[60,.45]].
13. **Palabras alrededor + apilado x3** (D, 63): `texto` con `anchor: "l"` fuera del marco; `apilado` `n:3`, `cada:3`.
