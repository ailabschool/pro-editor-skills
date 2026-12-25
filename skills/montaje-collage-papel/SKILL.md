---
name: montaje-collage-papel
description: "Úsala para editar por código un video estilo «collage sobre papel»: fondo crema con motas, fotos y videos en marcos que cambian por corte, palabra por palabra en sans negrita, letra a mano, garabatos y manchas a 12 fps, recortes rasgados, personajes de papel y frases apiladas; en 1:1, 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Montaje «collage sobre papel» (referencia: reel DfsWa0dpXb5)

El ejemplo, «Rompí la taza» (627 cuadros, 26 s), cuenta una historia propia: dos amigas, una taza de barro que se cae y otra que hacen juntas. Lo que le pasa a la taza le pasa al papel: se dibuja, se parte, se arranca, se rasga.

Todo el plano lo dibuja UNA escena de plugin: `scene: "cp_collage"` (`scripts/kit/fx/cp_collage_papel.py`), con
una lista `capas` que se pinta en orden (fondo → marcos → dibujos → textos). El motor `proedit.py` sólo arma los
planos y exporta. Mediciones completas: `references/analisis.md`; fichas por técnica: `references/escenas.md`.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material**: `python3 scripts/kit/material.py scripts/examples/collage_papel`. Baja 9 tramos cortos de un rodaje de Mixkit; no vienen en el paquete porque su licencia no deja redistribuirlos sueltos.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/collage_papel`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Reglas medidas (no las cambies sin motivo)
- Cuadro 1080x1080, 24 fps. Cortes SIEMPRE secos; plano mediano 31 cuadros (1.3 s), media 38.
- Papel #f0eeeb, grano finísimo; sólo las motas grises se reacomodan cada **5 cuadros** (no hagas hervir todo el papel).
- Marcos sin borde ni sombra, centrados (cx 0.50, cy 0.48-0.51). Tamaños: 0.90x0.72 (base), 0.87x0.49, 0.82x0.555,
  0.714x0.788, vertical 0.40-0.45 x 0.71-0.79, dividida 2 x 0.402x0.712 (hueco 0.013), a sangre 1x1.
- Movimiento del marco dentro del plano: lineal y suave a 24 fps, de −1.3 %/cuadro a +1.4 %/cuadro (p. ej. `s:[1,.65]` en
  22 cuadros, `s:[.57,1]` en 31, `s:[1,.76]` en 38). La mayoría de los planos: fijos.
- Todo lo dibujado a mano (garabatos, manchas, personajes, letra a mano, vaso) hierve a **12 fps** (`i//2`).
- Parpadeo de fotos: una foto distinta cada 2 cuadros bajo la misma palabra (sólo en el gancho).
- Subtítulo ~4 palabras/s, una palabra o frase corta a la vez; Inter Bold tracking −0.045.
  Blanco con sombra 0.045 sobre foto; negro #111 sin sombra sobre papel.
  Tamaños: 0.145 H palabra grande, 0.07 mediana, 0.062 frase chica, 0.18 palabra sola en papel.
- Letra a mano 0.12-0.27 H: `font: "marcador"` (Covered By Your Grace, `grosor: 2`) o `"fino"` (Shadows Into Light);
  negro, blanco o morado #8c0083.
- Colores de garabato: rojo #ce625f, azul #89bdd4, amarillo #d6cb4c, blanco; kraft #b88c6f; fieltro #536470.

## Técnicas → capa del EDL
| Técnica | Capa / clave |
|---|---|
| Foto o video en marco | `{"tipo":"marco","src","in","x","y","w","h","s":[a,b],"zoom","cx","cy","push"}` |
| Parpadeo de fotos por palabra | `marco` con `"srcs":[[src,seg],...]`, `"cada":2` |
| Foto en blanco y negro / con falla / estática de cinta | `"bw":true` (`bw_contraste`), `"glitch":true`, `"ruido":true` |
| Foto rota en paneles con palabras en los huecos | `"celdas":[{"f0","f1","r":[x0,y0,x1,y1]}]`, `"hueco":14` |
| Recorte de papel rasgado + tiras repetidas | `"rasgado":{"f0":N,"tiras":[x,y,w,h]}` |
| Mancha de color, halo de puntos, espiral | `"extras":[{"d":"mancha"|"puntos"|"espiral","x","y","r","color","f0","f1"}]` (coordenadas del marco) |
| Manchas blancas que tapan caras y cuerpos | `"extras":[{"d":"tapar","caras":[[x,y,r]],"crece":[2,14],"cuerpos":[...],"f_cuerpos":17,"bandas_desde":26}]` |
| Palabra / frase | `{"tipo":"texto","t","x","y","size","color","font":"sans|marcador|fino","anchor":"c|l","f0","f1"}` |
| Frase apilada x3 | `{"tipo":"apilado","t","x","y","size","n":3,"cada":3,"dx":.009,"dy":.045}` |
| Personaje ilustrado (propio) | `{"tipo":"personaje","cual":"claqueta|sudadera","x","y","s":[a,b],"ease"}` |
| Arbustos de papel recortado | `{"tipo":"arbustos","y":1.0,"f0"}` |
| Vaso de kraft que se llena/vacía | `{"tipo":"vaso","x","y","h","s":[1,.9],"nivel":[[f,v],...]}` + `fondo:"fieltro"` |
| Objeto dibujado que se traza, se llena, se agrieta y se rompe | `{"tipo":"taza","x","y","h","color","dibuja":12,"cafe":[f0,f1],"grieta":46,"rompe":52}` |
| Arrancar a alguien de una foto | en el marco: `"arranca":{"f0":14,"x":[.50,.76],"sale":[.1,.95],"rot":-13}` con `"speed":0` |
| Hoja que se rasga y descubre el video de fondo | `"fondo":"video.mp4"` + `{"tipo":"rasga","f0":0,"f1":34,"espera":6}` |
| Aro o flecha de plumón | `{"tipo":"dibujo","d":"aro","x","y","r"}` · `{"d":"flecha","de":[x,y],"a":[x,y]}` |
| Lista que se acumula | un `texto` por renglón, cada uno con su `f0` y sin `f1` |
| Trozo de papel suelto | `{"tipo":"recorte","x","y","r","color","mov":[dx,dy]}` |
| Texto detrás de un personaje | pon la capa de texto ANTES del personaje; repítela después para que pase delante |

Plano base: `{"scene":"cp_collage","dur":N,"look":"none","fondo":"papel"|"fieltro"|"ruta.mp4","capas":[...]}`.
Acabado global casi nulo: `"finish":{"vignette":0,"grain":0.012,"bloom":0,"soft":0,"ca":0,"cap":1.0}`.

## Receta
1. Guion propio → lista de palabras con cuadro de entrada (≈4 por segundo; las palabras clave duran 8-14 cuadros).
2. Un plano por idea visual (1-2 s). Alterna: marco grande con palabra blanca / palabra negra sola en papel /
   marco que se rompe / dibujo sobre papel. Cambia el tamaño del marco en cada corte.
3. Material: un solo rodaje moderno con las mismas dos personas en varias tomas (una de frente, una de perfil, una de manos, una juntas). Eso es lo que hace que parezca un diario y no un muestrario.
   Nunca copies personas, textos ni dibujos de la referencia. Registra todo en `CREDITS.md` con rutas relativas.
4. Copia `scripts/examples/collage_papel/build_edl.py` y edita las capas. Ejecuta:
   `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 8` y luego
   `python3 ../../kit/proedit.py edl.json salida.mp4`.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-collage-papel.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- `python3 build_edl.py --formato 16:9` → `edl_169.json` (1920×1080); `--formato 9:16` → `edl_916.json` (1080×1920); sin argumento, el 1:1 del reel (`edl.json`).
- Cada formato está compuesto aparte: `F(16:9, 9:16, 1:1)` guarda posición, marco y tamaño de cada cosa. En horizontal la lista va junto a la foto; en vertical, debajo. La hoja se rasga a lo alto en horizontal y a lo ancho en vertical.
- Los planos del ejemplo llevan `"lienzo"` igual a la proporción del cuadro y `"centro_y": .5`: así `x`, `y`, `w`, `h` son fracción del cuadro completo. Sin eso, el plugin compone sobre un lienzo centrado (1.5 × alto en 16:9; 1.35 × ancho en 9:16), cómodo para llevar las medidas 1:1 a otro formato sin recomponer.
- Textos, taza y garabatos miden fracción del **lado corto**.

## QA
- Hoja de contacto cada 8 cuadros: ningún texto blanco sobre papel (no se lee), ningún texto negro sobre foto oscura.
- Stills en los cortes: el marco cambia de tamaño/posición en cada corte; nada de disolvencias.
- Revisa 6 cuadros seguidos de un garabato: debe cambiar cada 2 (no cada 1, no fijo).
- Caras tapadas (`tapar`): ajusta `caras` con un still del cuadro 0 del marco (no hay detección automática).
- HyperFrames contra la referencia: `measure energy REF TUYO` (r ≥ 0.8, mean_ratio 0.8-1.25) y `measure look`.
  Archivo B/N sube `bw_share`: mezcla material a color.

## Versión AI Lab School
- Subtítulo en Montserrat (`PE.text_rgba(..., "Bold")`: cambia `SANS = "Bold"` en el plugin o pasa `font` con la ruta
  a `kit/fonts/Montserrat-Bold.ttf`); palabra clave en naranja #ff7a1a; negro #111 y blanco.
- Garabatos y letra a mano en naranja #ff7a1a, negro o blanco (no morado/azul/amarillo).
- Título en pantalla (letra a mano grande) SOLO en el gancho (primeros 3 s); después sólo subtítulo.
- Sin zooms repetidos: máximo un marco que se encoge o crece cada ~5 s; el resto, fijos.
- Cierre: último plano en papel con CTA «Comenta AGENTE y sígueme» (sans negro + flecha a mano naranja).

## Archivos
- `scripts/kit/proedit.py` (motor), `scripts/kit/fx/cp_collage_papel.py` (escena), `scripts/kit/fonts/` (OFL).
- `scripts/examples/collage_papel/` (build_edl.py, CREDITS.md, material.json).
- `references/analisis.md` (mediciones + tabla de paridad), `references/escenas.md`, `references/EDL.md`.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien una mesa de trabajo o manos haciendo algo; después, tinta, papel rojo y negro u objetos sobre gris: comparten la mesa. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Tarjeta.** Pega la prueba en la misma hoja: foto con cinta y su nota.
   ```json
   {"pieza": "tarjeta", "dur": 80, "imagen": "src/tu-foto.jpg", "titulo": "La primera *versión*", "pie": "Hecha con tijeras, un domingo.", "piel": "montaje-collage-papel"}
   ```
2. **Lista.** Los pasos del proceso, encerrando con plumón lo que importa.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "Lo que *necesitas*", "puntos": ["Papel de color", "Una foto impresa", "Veinte minutos"], "piel": "montaje-collage-papel"}
   ```
3. **Puente «ahora».** Pasa de una hoja a otra rasgando el papel.
   ```json
   {"puente": "ahora", "dur": 18, "piel": "montaje-collage-papel"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-collage-papel", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua montaje-collage-papel
python3 scripts/kit/bloques.py --combina montaje-collage-papel
```

- **Pega directo con**: `tinta-particulas-tipografia`, `ensayo-visual-objetos-tipografia`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `comic-edit`.
- **Con puente**: `kinetic-typography-video-ensayo`, `frase-apilada-tipografias`, `documental-filosofia-grabado`.
- **Evita juntarla con**: `ai-lab-school`, `edit-motivacional-hud-palabras`, `recomendacion-dia-n-cartel`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
