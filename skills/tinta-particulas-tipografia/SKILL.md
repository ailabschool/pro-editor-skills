---
name: tinta-particulas-tipografia
description: "Úsala para editar por código una pieza en blanco y negro a 18 fps con un solo color: fotos que se deshacen en partículas, brochazos de tinta que crecen, garabatos de tiza, texto a máquina, bloque collage editorial con fotos incrustadas, papel arrugado y frase serif que se dobla en anillo; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Tinta, partículas y tipografía

Estilo medido cuadro por cuadro en un reel de referencia (33.1 s, 1916×1080, **18 fps**) y reconstruido con el motor
`proedit` (323 cuadros = 17.9 s con los tiempos exactos del original). Solo visual: no cubre voz ni audio.

**La idea**: blanco y negro duro + **un solo color** (rojo carmesí) + tipografía que se comporta como materia.
Una figura de espaldas contra el cielo se deshace en un enjambre; el enjambre se vuelve tinta; la tinta revela un rostro;
las palabras se apilan como recortes de revista; una frase enorme se dobla hasta cerrarse en un anillo que gira y se
desintegra. Sirve para aperturas, poemas visuales, reflexiones y cierres de capítulo.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/tinta_particulas`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Qué hay en la skill

| Pieza | Dónde |
|---|---|
| Motor de edición (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia: `references/EDL.md`) |
| Plugin del estilo | `scripts/kit/fx/tp_tinta_particulas.py` (8 escenas, 2 gráficos, 1 transición) |
| Ejemplo completo | `scripts/examples/tinta_particulas/build_edl.py` → `edl.json` (y `--ailab` → `edl_ailab.json`) |
| Material de dominio público | `scripts/examples/tinta_particulas/src/` (6 pinturas; ver `CREDITS.md`) |
| Mediciones | `references/analisis.md` (cortes, color, técnicas), `references/escenas.md` (fichas y paridad) |

```bash
pip install opencv-python numpy pillow          # y ffmpeg en el PATH
cd <skill>/scripts/examples/tinta_particulas
python3 build_edl.py
python3 ../../kit/proedit.py edl.json --still 20 prueba.png      # un cuadro
python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 6  # hoja de contactos
python3 ../../kit/proedit.py edl.json salida.mp4                 # render (≈ 0.3–1 s por cuadro)
```

## Reglas medidas

1. **18 fps, sin cuadros repetidos.** Pon `"fps": 18` en el EDL. El aire de animación cuadro por cuadro sale de la cadencia,
   del grano que cambia en cada cuadro y de que los elementos **aparecen de golpe** (nada funde).
2. **Blanco y negro + un color.** Papel `#fdf9fc`, negro puro, carmesí `#ae1935` en la tiza, `#f80007` en la palabra roja,
   `#c36c60` en la forma recortada. El color aparece menos del 15 % del tiempo.
3. **Acabado en cero**: `"finish": {"vignette":0,"grain":0,"bloom":0,"soft":0,"ca":0,"cap":1}`. El blanco de las escenas
   tipográficas es limpio (sin grano); el grano duro (2 px, σ ≈ 50) va solo en las fotos y lo pone la escena.
4. **Ritmo A–B–A'**: planos de 2.1–2.6 s (42, 47, 46, 38 cuadros), una ráfaga central de 9 cortes en 16 cuadros
   (2 + 1 + 1 + 2 + 2 y cuatro golpes de 2) y un plano largo de 4.8 s (87 cuadros) para la frase curva. La segunda mitad repite
   las mismas escenas con otro texto.
5. **Partículas**: 1 500–2 500 motas alargadas (≈ 13 × 5 px) que salen de la cabeza y se ordenan en 3 anillos de un vórtice
   que gira 0.085 rad/cuadro y se cierra ~28 % durante el plano.
6. **Tinta**: 3 brochazos curvos que entran desde arriba con 3 cuadros de desfase y tardan 18–20 cuadros; ancho 0.075–0.09
   del ancho; filo dentado. El texto a máquina va a 1 letra/cuadro con cursor.
7. **Garabatos**: el fino (7 px) tarda 26 cuadros y se arruga 6 antes de irse; el de tiza (banda 0.03 del alto) tarda 17.
8. **Collage**: un elemento nuevo cada 2–8 cuadros, siempre en el mismo orden: palabra negrita → caligrafía → conector serif →
   palabra repetida → fotos → conector a mano → repetición. Fotos de 0.10 × 0.095. La palabra final se repite 3 veces bajando.
9. **Frase curva**: serif con cuerpo 0.40 del alto, 0.5 letras/cuadro, recta 18 cuadros, se dobla en 38, gira 13°/cuadro,
   se deshace en los últimos 14 (ondas → jirones → puntos).
10. **Material**: nunca las personas del reel original. Figuras de espaldas de pinturas en dominio público
    (Friedrich funciona muy bien) o fotos propias.

## Técnicas → escena del plugin

| Técnica | Escena / gráfico | Claves principales |
|---|---|---|
| Foto de grano duro + enjambre + trazo fino + texto gris | `tp_enjambre` | `src`, `camara`, `contraste`, `pivote`, `grano`, `enjambre{n,emisor,centro,r,giro,cierra}`, `garabato`, `textos` |
| Fantasma punteado + brochazos + foto revelada + texto a máquina | `tp_tinta` | `fantasma`, `trazos[{pts,w,start,frames}]`, `revela`, `revela_mascara`, `umbral_mancha`, `grano_total`, `textos` |
| Fundido líquido entre dos planos | `"tin": {"type": "tp_liquido", "frames": 4, "px": 90}` | — |
| Foto que se derrite hacia otra + texto ondulado | `tp_disolucion` | `a`, `b`, `relleno`, `frames`, `px`, `ganancia`, `textos`; negativos con `accent` |
| Bloque collage editorial | `tp_collage` | `items[{t:txt|img|linea,…}]`, `bloque{s,rot,x,cx,cy}`, `encima`, `acento`, `tinta_out`, `tinta_color` |
| Papel arrugado + rejilla de palabra | `tp_papel` | `hojas[{src,x,y,w,rot}]`, `fondo`, `rejilla{text,cols,rows}`, `seed` |
| Garabato que se dibuja solo | `tp_garabato` (escena) o gráfico `tp_garabato` | `tipo` (`lazo`, `espiral`, `seis`, `puntos`), `estilo` (`tiza`, `linea`), `color`, `grosor`, `frames` |
| Forma roja recortada que tiembla | `tp_cruz` | `src`, `cruz{cx,cy,w,h,barra,color}`, `cada`, `frente`, `textos` |
| Frase que se dobla en anillo | `tp_texto_curvo` | `text`, `size`, `minis`, `cps`, `dobla`, `gira_desde`, `giro`, `onda_desde`, `fin`, `radio`, `y` |
| Texto a máquina sobre cualquier plano | gráfico `tp_maquina` | `text`, `x`, `y`, `size`, `font`, `cps`, `cursor` |

Fuentes por nombre corto (`font`): `sans`, `sans_m`, `sans_b` (Inter), `serif`, `serif_i` (Libre Caslon Text),
`script` (Great Vibes), `mano` (Covered By Your Grace), o cualquier peso de Montserrat (`ExtraBold`) o ruta a un `.ttf`.

## Receta

1. **Escribe 6–8 frases cortas** (2–5 palabras) y una frase larga para el anillo (20–30 letras). Una palabra clave para el
   collage que se pueda repetir tres veces (3–5 letras caben mejor).
2. **Consigue 5–6 imágenes** en dominio público: una figura de espaldas contra el cielo (principal), un rostro, un paisaje
   oscuro con árboles, un cielo de nubes y dos más para miniaturas. Recórtalas a 16:9 en `src/` y anótalas en `CREDITS.md`.
3. Copia `build_edl.py` y cambia textos y rutas. Ajusta `emisor` a la cabeza de tu figura y `frente`/`revela_mascara` a tu foto.
4. Valida con `--still` en un cuadro de cada escena (20, 70, 116, 160, 175, 190, 220, 260, 290, 318) antes de renderizar.
5. Render único al final. Para vertical (1080×1920): `--formato 9:16` (ver «Formatos: 16:9 y 9:16»).

## QA

- [ ] `fps` 18 y acabado en cero; el blanco mide ~`#fdf9fc` y no tiene grano en las escenas tipográficas.
- [ ] Ningún fundido en el collage: cada elemento aparece completo en su cuadro.
- [ ] El color aparece solo en garabatos, palabra de acento, forma recortada y golpe de 2 cuadros.
- [ ] La frase curva se lee mientras está recta (al menos 18 cuadros) y el anillo cierra antes de girar.
- [ ] Los negativos son de 1 cuadro, alternados (sí, no, sí).
- [ ] Ninguna persona, marca ni texto del reel de referencia.
- Paridad medida con HyperFrames contra el original: movimiento r = 0.917, desfase 0 s, mean_ratio 0.87; luma ×1.02, contraste ×0.85; 8 de 10 cortes al cuadro. Detalle en `references/analisis.md` (§6) y tabla por técnica en `references/escenas.md`.

## Versión AI Lab School

`python3 build_edl.py --ailab` genera `edl_ailab.json` con estos cambios:

- **Naranja `#ff7a1a`** en lugar del rojo (garabatos, palabra de acento, forma recortada, golpe de color). Negro y blanco igual.
- **Montserrat ExtraBold** para las palabras en negrita y Montserrat Medium para el texto a máquina; la serif cursiva
  (Libre Caslon Text Italic) se queda para conectores y para la palabra entre comillas.
- **Título en pantalla solo en el gancho**: el texto gris de la primera escena es el único título; después, frases cortas.
- **Sin zooms repetidos**: solo la primera escena empuja (1.00 → 1.15); el resto es estático o deriva ≤ 5 %.
- **Cierre de comentar y seguir** (54 cuadros = 3 s) con el mismo bloque collage: `COMENTA “palabra”` + «y te mando la guía» +
  `SÍGUENOS` + `@ailabschool`. Cambia la palabra clave en `build_edl.py`.
- Textos en español de México sobre IA y aprendizaje; nada del guion original.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

- `python3 build_edl.py [--ailab]` → `edl.json` / `edl_ailab.json` (1920×1080, lo medido); `python3 build_edl.py [--ailab] --formato 9:16` → `edl_916.json` / `edl_ailab_916.json` (1080×1920). En un EDL propio: `"w"`/`"h"` o `"formato": "9:16"`.
- **Vista.** Fuera de 16:9 cada escena se dibuja en su lienzo 16:9 virtual (las mismas coordenadas de siempre) y el cuadro real ve una parte:
  - escenas de foto (`tp_enjambre`, `tp_tinta`, `tp_disolucion`, `tp_cruz`, `tp_garabato` con `src`): el lienzo cubre el cuadro, igual que la foto; en 9:16 se ve la franja x 0.342–0.658 del lienzo y todo lo anclado a la foto (emisor, cruz, óvalo `frente`, máscara de revelado) sigue sobre el sujeto. Para pasar una x del cuadro vertical al lienzo: `0.5 + (x − 0.5) × 0.316` (`LX()` en `build_edl.py`); los anchos y radios se multiplican por 0.4–0.5 (`r` del enjambre 0.085, espiral 0.105, brochazos `w` 0.05);
  - escenas de bloque (`tp_collage`, `tp_papel`, `tp_texto_curvo`, `tp_garabato` sin `src`): se ve más ancho del lienzo y queda una banda centrada en el área segura sobre el color de fondo (collage: 72 % del lienzo; papel, garabato y anillo: 56 %, o sea el anillo ocupa 94 % del ancho).
  - `"vista": {"a": 0.72, "cx": 0.535, "cy": 0.5, "y": 0.445}` en la escena cambia el ancho visible, el centro en el lienzo y la altura de la banda.
- **Textos a máquina y texto de la disolución**: en vista de foto NO van en el lienzo: `x`, `y` son fracción del cuadro real y `size` fracción del lado corto (0.105 = 113 px en ambos formatos); si el renglón no cabe hasta x 0.93 se reduce solo. En el ejemplo vertical bajan a y 0.66–0.70 con x 0.07 / 0.46, fuera de los brochazos.
- Los GFX `tp_maquina` y `tp_garabato` sobre otros planos usan el cuadro real (tamaño de texto sobre el lado corto).
- Costo: una escena de foto en 9:16 se dibuja a 3412×1920 antes de recortar (≈ 3 veces más lenta que en 16:9).

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien una foto que valga la pena deshacer; después, blanco vacío un segundo antes de volver al color. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Definición.** Define la palabra que se acaba de deshacer.
   ```json
   {"pieza": "definicion", "dur": 96, "palabra": "huella", "clase": "sustantivo", "texto": "Lo que *queda* cuando algo ya se fue.", "piel": "tinta-particulas-tipografia"}
   ```
2. **Pregunta.** Una pregunta que se entinta sola.
   ```json
   {"pieza": "pregunta", "dur": 54, "texto": "¿Qué *dejas* tú?", "piel": "tinta-particulas-tipografia"}
   ```
3. **Puente sin palabra.** La mancha negra se come el cuadro y abre el siguiente.
   ```json
   {"puente": "", "dur": 14, "piel": "tinta-particulas-tipografia"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "tinta-particulas-tipografia", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua tinta-particulas-tipografia
python3 scripts/kit/bloques.py --combina tinta-particulas-tipografia
```

- **Pega directo con**: `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `montaje-collage-papel`, `ensayo-visual-objetos-tipografia`, `kinetic-typography-video-ensayo`.
- **Con puente**: `montaje-tipografia-gigante`, `siluetas-alto-contraste`, `documental-filosofia-grabado`.
- **Evita juntarla con**: `motion-tipografia-retro-editorial`, `comparativa-boceto-final`, `recomendacion-dia-n-cartel`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
