---
name: kinetic-typography-video-ensayo
description: Úsala para editar por código un video-ensayo de noticias con tipografía cinética sobre negro y sobre metraje (palabra por golpe, filas de palabras, cifras gigantes, texto detrás de la persona, video dentro de letras, texto circular, titulares, terminal, falla digital, gráfica, paneles con HUD), en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Tipografía cinética de video-ensayo

Estilo medido cuadro a cuadro en el reel de Instagram DgrNN8aPHGM (61.2 s, 1920×1080, 24 fps): un ensayo de noticias donde **cada frase de la voz se vuelve una composición tipográfica distinta**. Solo cubre lo visual (sin voz ni audio).
Todo se hace con el motor `proedit` (EDL JSON → MP4) y el plugin `scripts/kit/fx/kt_tipografia_cinetica.py`.

El ejemplo, **«Dieciséis amaneceres»** (30 s), cuenta con datos de la NASA y la ESA por qué en la Estación Espacial amanece 16 veces al día. Todo su material es de la NASA, a color y de dominio público, y viene en el paquete.

Material: nunca uses metraje de juegos, películas, marcas ni logotipos ajenos. Busca tomas **modernas, a color y de 1080p** (images.nasa.gov, NOAA, Wikimedia Commons) y gráficos por código: con archivo de los 50 este estilo se ve viejo. Toda cifra lleva su fuente en `CREDITS.md`.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe solo hace falta para recortar a **tu** persona en video (`hacer_matte.py`); la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **El material ya viene**: `scripts/examples/tipografia_cinetica/src` trae los 10 clips, las 16 fotos y los recortes. No hay que bajar nada.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/tipografia_cinetica`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | Copia la carpeta `src` completa, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La persona no se recorta, o el texto no pasa por detrás | No está MediaPipe o no pudo bajar su modelo | `pip install mediapipe` y corre una vez con internet |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Reglas medidas (no las cambies sin motivo)

| Qué | Valor |
|---|---|
| Fondo base | negro liso `#07080b`, **sin grano ni viñeta** (desviación 0 en el original). Papel `#efede8`–`#f1efea` con viñeta leve. Azul noche `#151b21` para el texto circular y el titular |
| Blanco del texto | `#f6f5f0` |
| Tipografía | sans grotesca apretada: **Inter (eje óptico 32) Medium**, tracking **−0.055 em**; cifras y palabras gigantes Inter SemiBold −0.06/−0.065. Dígitos anchos: Archivo ancho 125 peso 800. Titular condensado: Archivo ancho 62 peso 800. Terminal: IBM Plex Mono Medium. Todas OFL |
| Palabra chica | tamaño de fuente 0.06–0.066 del alto (0.05 con 4 palabras) |
| Entrada de palabra | 3 cuadros: 45 % y desenfocada → 80 % → nítida. Sin rebotes ni escalas |
| Ritmo | 1 palabra cada 2–8 cuadros (≈3–5 palabras por segundo); una frase = una fila; se sustituye en seco |
| Planos | 66 planos en 61 s (HyperFrames); mediana 0.69 s; el fondo de una cifra corta cada 3–5 cuadros |
| Fila en cuartos | centros en k/(n+1): 0.25 / 0.50 / 0.75 con 3 palabras; y 0.50 |
| Fila justificada (bajo el panel) | y 0.915; primera palabra pegada a x 0.033, última a 0.967; extremos atenuados 60–75 % |
| Fila centrada mixta | chica 0.06 · cifra 0.12 · chica 0.06, separación 0.036 del ancho |
| Cifra gigante | alto de mayúscula 0.30 (0.41 dentro del panel, 0.20 en un panel angosto); ocupa x 0.032–0.964; aparece glifo a glifo; la unidad entra estirada ×3.2 → 1 en 6 cuadros (2 de mosaico); palabra chica 0.125 arriba y abajo; crece ×1.14 al final |
| Texto detrás de la persona | alto de mayúscula 0.20–0.21, y 0.16–0.30, entra con 2 cuadros de mosaico; contorno pixelado amarillo `#ffc21a` / `#ffe21a`; fondo en blanco y negro (liso o con trama) |
| Panel de video | x 0.033–0.967, y 0.057–0.83, radio 0.012 del ancho; 3 paneles: separación 0.014; entra en 8 cuadros out-expo; etiqueta HUD 0.028 |
| Texto circular | ≈1° por cuadro, inclinado rx 24° / ry −22°, tamaños 0.05–0.34, desenfoque de profundidad |
| Negativo | 1 cuadro (hasta 4) de negativo puro al final de un plano, como signo de puntuación (visto en 1.4, 3.25, 5.0, 13.6, 13.75, 15.1, 18.3, 29.0 y 56.6 s) |
| Gráfica | verde `#19e34a` con brillo, se dibuja en ≈17 cuadros a velocidad constante; caída en rojo `#ff2a2a` |
| Iconos | una tarjeta por cuadro; 2 cuadros en blanco antes de mostrar la imagen |

## Técnicas → función

| Técnica | En el EDL | Claves principales |
|---|---|---|
| Palabra por golpe / fila de palabras | gfx `kt_fila` | `words:[{w,f,big,font,color,dim,caja}]`, `modo: cuartos｜justificado｜centro`, `y`, `size`, `gap`, `sombra`, `halo` (resplandor del cierre), `interlinea` (vertical) |
| Cifra gigante | gfx `kt_cifra` | `parts:[{t,f,font,stretch}]`, `cap`, `ancho`, `arriba`, `abajo`, `zoom:[cuadro, escala, cuadros]` |
| Palabras chicas bajo la cifra | gfx `kt_bajo` | `words:[{w,x,f}]`, `y`, `size` |
| Frase de periódico resaltada | escena `kt_resalte` | `variantes:[{antes,clave,despues,linea2,font,papel}]`, `cada`, `caja_f`, `caja_vel`, `etiqueta` |
| Texto detrás de la persona | escena `kt_detras` | `src`, `matte` (video o imagen), `fondo: bn｜trama｜color｜negro`, `textos:[{t,f,x,y,cap,halo}]`, `borde`, `caja:[[cuadro,x0,y0,x1,y1]]`, `sujeto_f`, `sujeto_look` |
| **Tres planos con paralaje** | la misma, con otra toma al fondo | `fondo_src`, `fondo_in`, `cam_fondo` (su cámara), `cam_sujeto` (cámara solo del recorte: admite `s` menor que 1) |
| **Cifra que sale del horizonte** | la misma, con el horizonte como `matte` | en el texto `sube:[fracción del alto, cuadros]`; `f` negativo para que el primer cuadro ya la muestre |
| Video dentro de las letras | escena `kt_texto_video` | `t`, `src`, `font`, `ancho`, `alto`, `pixel`, opcional `matte` + `borde` |
| Texto circular | escena `kt_circular` | `anillos:[{t,r,size,ang,font,color}]`, `vel`, `rx`, `ry`, `escala`, `blur` |
| Titular en perspectiva (con palabra en caja) | escena `kt_titular` | `lineas` (texto o partes con `caja`), `kicker`, `pie`, `src`, `cam_k:[[cuadro,s,x,y,rz,ry,rx]]` |
| Texto de terminal | gfx `kt_codigo` | `words:[{w,f,color}]`, `cursor:[ini,fin]`, `esquinas` |
| Falla digital | post `kt_glitch` | `start`, `dur`, `fuerza`, `barras`, `bloques`, `inv:[cuadros]` |
| Gráfica de línea | gfx `kt_grafica` | `pts`, `frames`, `caida`, `color`, `color2`, `tramos:[[punto, "#color"]]` para cambiar de color varias veces |
| Cuadrícula de **fotos propias** o iconos | gfx `kt_iconos` | `srcs:[…]` (fotos o clips; sin esa clave, iconos dibujados), `cols`, `rows`, `box`, `paso`, `dispersa`, `abre`, `fuera` |
| Sprite con estela | gfx `kt_estela` | `figura: robot｜sol`, `xk`, `estela_f`, `dx`, `colores`, `modo`, `borde` |
| **Línea que se descifra** | gfx `kt_descifra` | `t` (con `\|` donde puede partirse en vertical), `frames`, `cola`, `cursor`, `size`, `sep` |
| Paneles con HUD | escena `kt_paneles` | `paneles:[{src,in,f,bn,look,etq_izq,etq_der,ins}]` |
| Barra de progreso | gfx `kt_barra` | `frames`, `w`, `h`, `color`, `color2` |
| Logotipo que se arma | gfx `kt_logo` | `t`, `sub`, `cap`, `crece`, `datos` |
| Fondo liso / cambios secos | escena `kt_negro` | `color`, `cambia`, `vineta` |
| Negativo de 1 cuadro | `"accent": ["", …, "invert_pure"]` en el plano | del motor |

Detalle de cada técnica con sus tiempos: `references/escenas.md`. Mediciones y paridad: `references/analisis.md`. Motor: `references/EDL.md`.

## Receta

1. **Guion a golpes.** Parte la voz en frases de 3–4 palabras y anota el cuadro de cada palabra (24 fps). Marca qué frases llevan cifra, nombre, fecha o cita: esas reciben una composición grande; el resto va en fila.
2. **Asigna una técnica por frase** y no repitas la misma dos veces seguidas. Orden que funciona (el del ejemplo): cifra que sale del horizonte → resalte de periódico → fila sobre negro → texto detrás de la persona → cifra gigante → cuadrícula de fotos y gráfica → terminal, sprites y línea descifrada → fila sobre metraje → fecha detrás de un objeto → siglas → paneles → circular → titular → fila en cajas → video en letras → cierre con halo.
3. **Material.** Clips modernos de 3–5 s a 1080p. Para el texto detrás, tres caminos: persona en video (`python3 hacer_matte.py src/persona.mp4 src/persona_matte.mp4 modelo.tflite`), foto con contorno guía (GrabCut) u objeto sobre negro (basta la luz); los dos últimos están en `hacer_recortes.py`.
4. **Escribe `build_edl.py`** copiando `scripts/examples/tipografia_cinetica/build_edl.py`: cada tramo es un plano con `"clean": true` (este estilo no lleva grano) y sus gráficos. Las cifras que cruzan cortes van en `gfx` de la raíz con `start` absoluto.
5. **Prueba con stills** antes de renderizar: `python3 ../../kit/proedit.py edl.json --still 120 out.png`. Revisa uno por técnica.
6. **Render**: `python3 ../../kit/proedit.py edl.json salida.mp4` (≈0.3–0.6 s por cuadro en 2 núcleos).

## QA

- Negro del fondo `#07080b` plano; ningún plano con grano o viñeta salvo papel y azul noche.
- Ninguna palabra chica sobre metraje claro sin `sombra` o sin oscurecer el plano con `look`.
- Si juntas tres tamaños de letra, detrás va **una** imagen tranquila, no gente ni objetos con detalle.
- La palabra gigante detrás de la persona se lee aunque la cabeza la tape: deja visibles la primera y la última letra, y que solo un borde quede oculto.
- El primer cuadro sirve de miniatura: cifra y tema ya legibles (`f` negativo en el gancho).
- Sobre metraje claro, palabras con `caja` negra en vez de sombra. En vertical, no pongas la cifra de color sobre un clip blanco: cambia ese clip.
- `cam` en una escena la aplica el motor a **todo** el cuadro, letras incluidas: con `s` menor que 1 se ven espejos en las orillas. Para alejar solo a la persona usa `cam_sujeto`.
- En la fila justificada, primera y última palabra tocan los márgenes 0.033 / 0.967.
- La cifra no pasa de x 0.032–0.964 antes del empuje final.
- Un solo negativo por plano, de 1 cuadro (4 como máximo).
- Sin marcas, logotipos reales ni personajes con derechos en el metraje (revisa letreros dentro de los clips de archivo).
- Texto circular: la palabra mayor puede salirse del cuadro, las demás no.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/kinetic-typography-video-ensayo.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`, o con tu propia pista.

Arriba, seis momentos del ejemplo en 16:9; abajo, los mismos en 9:16: en vertical la persona baja y las palabras se escalonan arriba, los paneles se apilan y las fotos pasan a celdas altas. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El estilo se midió en 16:9 (1920×1080); el plugin rehace cada composición en vertical 9:16 (1080×1920).

- **Cómo pedirlo**: `python3 build_edl.py --formato 9:16` (o con `--ailab`) escribe `edl_916.json` / `edl_ailab_916.json`; sin argumento escribe el 16:9 de siempre. En un EDL propio: `"w": 1080, "h": 1920` o `"formato": "9:16"`.
- **Tamaños**: en 16:9 `size` y `cap` son fracción del alto; en vertical se miden contra el **lado corto** (1080): mismos píxeles. Para celular sube las filas sueltas ×1.3 (0.062 → 0.08) y el logotipo ×1.4.
- **`kt_fila`**: la fila que no cabe a lo ancho se reparte sola en renglones parejos (paso 1.28 × letra), centrados en `y` (hacia arriba si `y` > 0.7). **`kt_cifra`** se ajusta a `ancho` y sus palabras chicas se pegan a la cifra ya reducida. **`kt_bajo`**: da `x` nuevas; si se enciman la letra baja hasta 0.6. **`kt_codigo`** cabe en 0.88 del ancho.
- **`kt_paneles`**: los paneles se **apilan** a todo el ancho (x 0.045–0.955, y 0.10–0.68; claves `y0_v`, `y1_v`) y el que entra sube desde abajo. La fila inferior va en `y` 0.745; la cifra, centrada en su panel (`x` 0.5).
- **`kt_iconos`**: misma retícula 4×4 con celda más alta (`celda` 1.28 = alto/ancho), o 6×3 → 4×5; ocupa 0.8 del ancho y al dispersarse llega igual de lejos. **`kt_grafica`**: comprime `y` a la franja central (0.2 + y × 0.42) y baja la palabra a `y` 0.69.
- **`kt_detras`**: las palabras gigantes se reducen para caber desde su `x` hasta el 96 %; ponlas una arriba y otra debajo (y 0.27 y 0.42), no lado a lado, y rehaz las claves de `caja`.
- **`kt_resalte`**: la palabra clave se ajusta al 84 % del ancho y la etiqueta pasa encima de ella. **`kt_texto_video`**: las letras llenan el ancho y se estiran a lo alto como mucho 2× (`estira_v`).
- **`kt_titular`**: la tarjeta conserva su proporción y se ajusta por ancho; usa escalas 0.56 (lejos) a 1.0–1.1 (cerca) con `escala_v` 1, o deja las de 16:9 (el plugin las multiplica por 0.5). **`kt_circular`**: `escala` 1.7 → 1.2.
- **`kt_estela`**, **`kt_barra`**, **`kt_logo`**: pasos y anchos siguen al lado corto; los datos del logotipo bajan a dos columnas si no caben a los lados.
- Texto principal entre y 0.13 y 0.76 (área segura de Reels/TikTok/Shorts).

## Versión AI Lab School

`python3 build_edl.py --ailab` genera `edl_ailab.json` con estos cambios:

- **Montserrat**: SemiBold para palabras chicas (tracking −0.03), Black para cifras y palabras gigantes, ExtraBold para titulares.
- **Naranja `#ff7a1a`** solo en cifras, palabra resaltada, palabra entre corchetes e icono central; lo demás blanco `#f6f5f0` sobre negro `#07080b`.
- **Título en pantalla solo en el gancho** (primeros 3 s: el resalte de periódico o la cifra). Después, solo filas y cifras.
- **Sin zooms repetidos**: deja un solo empuje (el de la cifra o el del titular), no ambos seguidos.
- **Cierre con CTA** (60 cuadros): monograma «AI · LAB SCHOOL» que se arma, barra naranja y fila «Comenta ÓRBITA y síguenos» (palabra clave en naranja). Cambia la palabra clave por la del video.
- Texto en español de México; cifras reales con su fuente. Montserrat Black es más ancha: las palabras gigantes detrás van con `cap` 0.19 y 0.43 en vez de 0.225 y 0.50.

## Archivos

- `scripts/kit/proedit.py`, `scripts/kit/fonts/` (incluye `kt/` con Archivo e IBM Plex Mono y sus licencias OFL), `scripts/kit/fx/kt_tipografia_cinetica.py`, `scripts/kit/fx/_ejemplo.py`.
- `scripts/examples/tipografia_cinetica/`: `build_edl.py`, `hacer_recortes.py` (fotos recortadas), `hacer_matte.py` (persona en video), `CREDITS.md`, `src/` (NASA, dominio público).
- `references/analisis.md`, `references/escenas.md`, `references/EDL.md`.

## Qué cambió en esta versión

- **25 dic 2026, contra el reel**: «desde 2000» se lee (la estación entra por abajo y solo tapa parte del final), el contorno mide la mitad (`"borde_k": 0.5` en `kt_detras`), la onda día/noche es una curva lisa que ya no pisa las palabras (120 puntos en `pts`: con 25 se ve quebrada) y detrás de «Son 16 vueltas en 24 horas» queda una sola imagen limpia, con la letra 30 % más chica.
- **Lo que sigue por debajo del reel**: allá hay rostros y manos en casi todas las tomas; aquí las personas llevan traje espacial.
- **Ejemplo nuevo** con material moderno a color; se fue el de archivo de los 50 (y con él, el clip que había que bajar aparte y las cifras inventadas).
- **Piezas nuevas**: paralaje de tres planos y texto que sale del horizonte en `kt_detras`, `kt_descifra`, fotos propias en `kt_iconos`, sol de puntos en `kt_estela`, `tramos` en `kt_grafica`, `halo` en `kt_fila`.
- **Corregido en vertical**: una fila con palabras de tamaños distintos podía salirse por la izquierda, y los datos del logotipo quedaban a distinta altura.
- Los EDL hechos con la versión anterior siguen funcionando: todas las claves nuevas son opcionales.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el titular de la noticia; después, metraje real con el texto detrás de la persona. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Barras.** La gráfica del argumento, con las mismas cajas negras.
   ```json
   {"pieza": "barras", "dur": 96, "titulo": "Quién *paga* el cambio", "items": [{"texto": "Las chicas", "valor": 62, "sufijo": " %", "clave": true}, {"texto": "Las medianas", "valor": 27, "sufijo": " %"}, {"texto": "Las grandes", "valor": 11, "sufijo": " %"}], "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "kinetic-typography-video-ensayo"}
   ```
2. **Comparación.** Antes y ahora, a la mitad del cuadro.
   ```json
   {"pieza": "comparacion", "dur": 84, "a": {"valor": 7, "sufijo": " días", "texto": "para un reporte"}, "b": {"valor": 9, "sufijo": " min", "texto": "para el mismo"}, "piel": "kinetic-typography-video-ensayo"}
   ```
3. **Definición.** Define el término antes de discutirlo.
   ```json
   {"pieza": "definicion", "dur": 103, "palabra": "agente", "clase": "sustantivo", "texto": "Programa que recibe una *meta* y decide los pasos.", "piel": "kinetic-typography-video-ensayo"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "kinetic-typography-video-ensayo", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua kinetic-typography-video-ensayo
python3 scripts/kit/bloques.py --combina kinetic-typography-video-ensayo
```

- **Pega directo con**: `ai-lab-school`, `transicion-rectangulos-revelado`, `recomendacion-dia-n-cartel`, `ensayo-visual-objetos-tipografia`, `tecleo-matriz-de-puntos`.
- **Con puente**: `documental-filosofia-grabado`, `edit-motivacional-hud-palabras`, `montaje-biografia-texto-grande`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
