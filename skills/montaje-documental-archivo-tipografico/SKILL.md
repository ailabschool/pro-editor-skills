---
name: montaje-documental-archivo-tipografico
description: Úsala para editar por código un mini-documental de archivo (foto y película de los 50–60) con virado por plano (rojo, sepia, menta, crema), una palabra que cambia con la voz en tipografías mezcladas, número serif que se completa, frase cursiva detrás del sujeto, letrero, TV CRT y documento; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Montaje «documental de archivo tipográfico»

Referencias medidas: Instagram `DfhzVs8q9NH` (73.7 s) y `DgLsl-oOTR_` (92.9 s), ambos 1916×1078 a 29.97 fps.
Mediciones en `references/analisis.md`, una ficha por técnica en `references/escenas.md`, motor en `references/EDL.md`.
Motor: `scripts/kit/proedit.py` (EDL JSON → MP4) + plugin `scripts/kit/fx/da_archivo_tipografico.py`.
Ejemplo con todas las técnicas: `scripts/examples/archivo_tipografico/` (`edl.json` 18.3 s, `edl_tv.json` 11.4 s, `edl_ailab.json`).
Solo cubre lo visual. La voz y el sonido van con otra skill.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: el paquete no incluye todos sus clips (la ficha de origen no trae una marca explícita de dominio público, así que no se redistribuyen). Corre `python3 scripts/kit/material.py scripts/examples/archivo_tipografico`: los baja de archive.org y los corta igual que el original. Sirven para probar; para publicar usa tu propio material (ver `CREDITS.md`).
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/archivo_tipografico`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La persona no se recorta, o el texto no pasa por detrás | No está MediaPipe o no pudo bajar su modelo | `pip install mediapipe` y corre una vez con internet |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Reglas medidas

1. **30 fps. Plano mediano de 20 cuadros (0.67 s)**; la mitad dura entre 15 y 26. Máximo 73. Unos 100 planos por minuto y medio.
2. **Un virado por plano**, construido como LUT sobre la luma (el negro también se tiñe), nunca como filtro encima.
   Rojo `#1c0506 → #e20508`, oro `#19110c → #e9b85d`, menta, rosa, frío, b/n crema, gris lavado. Alterna: no repitas virado en planos seguidos.
3. **Nada llega a blanco puro.** Blanco = crema `#fbece0`, negro = `#1b1718`. El texto «blanco» es crema `#fcede2`.
4. **Una palabra por golpe de voz**: 3.1 palabras/s, 9 cuadros de mediana por palabra (3–20). La palabra cruza los cortes; no cambia con el plano.
5. **80 % de las palabras al centro exacto** (x .50, y .50). El resto: fila que se suma, arriba, o a un lado.
6. **Tipografía mezclada por función**, no al azar: conector = sans fina pequeña (.034–.04 del alto); énfasis = sans negrita cursiva (.058);
   palabra clave = la misma en rojo `#f83e21` (.062); nombre, lugar o remate = serif (.10); objeto = serif cursiva (.11–.17).
   Máximo una palabra roja cada 4–6 palabras.
7. **Entradas:** corte en el 90 %. Fundido de 3 cuadros solo en serif roja. Desenfoque → nítido en 5 cuadros en palabras de más de .15 del alto.
8. **Todo blando:** desenfoque 1–2 px, viñeta .42, grano .045, halación .3, aberración cromática de 3–4 px en los bordes.
9. **Empuje lento** 3–6 % por plano. Un solo golpe de acercamiento (×1.55 en 3 cuadros con desenfoque) por minuto, en el momento del título.
10. **Destello crema** de 2–5 cuadros entre bloques, no en cada corte (13 en 73 s).

## Técnicas → función

| Técnica | Función | Claves del EDL |
|---|---|---|
| Archivo con virado | escena `da_plano` | `src`, `in`, `virado` (nombre, stops o rampa `[[3,"bn"],[22,"rojo"]]`), `sat`, `zoom [a,b]`, `x`, `y`, `desenfoque`, `barrido`, `destello [cuadro, largo]`, `alto_contraste` |
| Palabra con estilo y posición | gráfico global `da_palabras` | `items: [{f, t, e, size, x, y, ent, mas, color, brillo, partes}]`, `{f, fin: true}` |
| Número que se completa | gráfico `da_numero` | `text`, `inicial` 2, `pasos [0,12,17]`, `size` .215 |
| Recorte sobre color con texto detrás | escena `da_recorte` | `fondo` (rojo, crema, blanco, hex), `virado`, `alto`, `cx`, `cy`, `desenfoque` (claves `[[cuadro, valor]]`), `grano_sujeto`, `textos [{..., detras: true, start, ent}]` |
| Frase cursiva compuesta | `da_recorte` con `fondo: "crema"` | piezas de `textos` con tamaños .034 y .17, unas `detras` y otras delante |
| Letrero de archivo | escena `da_letrero` | `lineas [grande, mediana]`, `sub`, `zoom`, `desenfoque` |
| Televisor CRT | escena `da_tv` | `src`, `escala`, `cx`, `cy`, `encendido`, `virado: "tv_calido"`, `pila` |
| Documento con resaltado | escena `da_documento` | `sobre`, `titulo`, `parrafos`, `entrada` 12, `corte` 40, `resalta [38,73]` |
| Etiquetas de esquina | gráfico `da_esquinas` | `textos [4]`, `size` .027 |
| Palabra en lugar de logotipo | gráfico `da_logo` | `text`, `size` .13, `linea`, `ent` |
| Destello entre bloques | plano del motor | `{"src":"black","color":"#f6e7db","dur":2-5,"look":"none","clean":true}` |

Estilos de `e`: `sans`, `sans_negra`, `sans_cursiva`, `roja`, `roja_fina`, `serif`, `serif_cursiva`, `serif_negra`, `serif_titulo`,
`serif_roja`, `versalitas`, `espaciada`, `etiqueta`, `logo`. Virados: `bn`, `rojo`, `oro`, `menta`, `rosa`, `frio`, `gris_lavado`,
`sepia`, `tv_calido`, `naranja`, `sujeto_rojo`, `color`.

Acabado del EDL: `{"vignette": .42, "grain": .045, "bloom": .3, "soft": 1.0, "ca": .0028, "cap": 1.0}` y `"look": "none"` en cada plano
(el virado lo hace el plugin).

## Receta

1. **Guion a palabras.** Parte la voz en palabras con su cuadro (transcripción con tiempos × 30). Agrupa conectores de 2–3 palabras cortas.
2. **Marca función por palabra**: conector, énfasis, clave (roja), nombre o remate (serif), objeto (serif cursiva). Aplica la tabla de tamaños.
3. **Elige 3–4 momentos grandes por minuto**: un número (`da_numero`), una palabra gigante detrás del sujeto (`da_recorte` rojo),
   una frase compuesta sobre crema, un letrero o documento. Lo demás es palabra pequeña al centro.
4. **Material.** Dominio público con la skill `public-domain-footage-sourcing` (Prelinger: laboratorios, oficinas, computadoras; NASA).
   Un plano por cada 0.5–0.9 s de voz. Anota cada fuente en `CREDITS.md`.
5. **Planos.** Copia `scripts/examples/archivo_tipografico/build_edl.py`, cambia `shots` y `palabras`. Asigna virado alternando;
   rojo para el conflicto, crema o b/n para lo neutro, color lavado para paisaje y número.
6. **Marcas y personas.** Letreros, logotipos y páginas se dibujan por código con texto genérico. Personas: archivo de dominio público, sin nombrar a nadie real con el rostro de otro.
7. **Valida con stills**: `python3 ../../kit/proedit.py edl.json --still N out.png`, uno por plano y uno por palabra grande.
8. **Un render final**: `nice python3 ../../kit/proedit.py edl.json salida.mp4` (≈1 s por cuadro en 2 núcleos).

```bash
cd scripts/examples/archivo_tipografico
python3 build_edl.py
python3 ../../kit/proedit.py edl.json --still 160 /tmp/prueba.png
```

`da_recorte` usa MediaPipe con `scripts/models/selfie_segmenter.tflite` (o la variable `DA_MODELS`). Sin MediaPipe avisa y usa un óvalo.

## QA

- Ninguna palabra dura menos de 3 cuadros ni más de 20, salvo el número y las gigantes.
- La palabra chica se lee sobre su fondo: si el plano es claro, baja `alto_contraste` o usa rojo.
- No hay dos planos seguidos con el mismo virado, salvo el par b/n → rojo de la rampa.
- El texto `detras` queda tapado por la cabeza entre 20 y 40 %, no más: se tiene que leer.
- En el recorte no se ve el fondo original (halo gris alrededor del pelo = máscara mala: cambia `in` o de clip).
- Blancos en crema: mide un still, el máximo debe rondar `#fbece0`.
- Cero logotipos, marcas o textos del reel de referencia.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El estilo se midió en 16:9 (1920×1080) y también sale en vertical 9:16 (1080×1920) con la misma composición rehecha.

- **Cómo pedirlo**: `python3 build_edl.py --formato 9:16` escribe `edl_916.json`, `edl_tv_916.json` y `edl_ailab_916.json` (sin argumento escribe los 16:9 de siempre). En un EDL propio: `"w": 1080, "h": 1920` o `"formato": "9:16"`.
- **Tamaños**: en 16:9 `size` es fracción del alto; en vertical el plugin lo mide contra el **lado corto** (1080), así que el mismo `size` da los mismos píxeles. Para celular sube la letra chica ×1.55 (palabra de 0.038 → 0.059; rojo cursivo 0.062 → 0.096) y el número a `size` 0.30. Ningún texto pasa del 94 % del ancho: si no cabe, se reduce solo.
- **Filas que se suman (`"mas"`)**: si en vertical las palabras se enciman, el plugin las reparte solo en renglones centrados; mejor dales `x`/`y` en dos renglones (TV: 0.665 y 0.705, sobre el mueble, debajo del televisor).
- **`da_recorte`**: el sujeto se mide contra 0.62 del alto (`alto_v`, 0.75 para el recorte rojo) y se ancla abajo. La frase que cruzaba el cuadro («todo eso · viene · de una · sola · idea») pasa a **columna centrada** en y 0.165–0.45, encima y detrás de la cabeza; la palabra gigante se ajusta al ancho. El texto que iba al lado del perfil sube a y 0.24.
- **`da_letrero`**: el muro se dibuja de pie; cada línea se ajusta al 84 % del ancho y el pie se parte en dos renglones por el « · ».
- **`da_tv`**: el televisor ocupa 0.62 del ancho (0.40 en 16:9); con `escala` 1.5 casi lo llena. **`da_documento`**: la hoja ocupa 0.92 del ancho y el título resaltado cabe completo.
- **`da_esquinas`** y **`da_logo`**: las etiquetas se meten al área segura (6 %–90 % del alto) y la palabra-logo se limita al 88 % del ancho.
- Deja la palabra por golpe en y 0.5 (dentro del área segura 13 %–76 %); no pongas texto debajo de y 0.76.

## Versión AI Lab School

- `python3 build_edl.py` ya escribe `edl_ailab.json`: clave raíz `"da_estilo": {"acento": "#ff7a1a", "sans": "Montserrat"}`.
  La sans pasa a Montserrat (Medium y Bold; la cursiva se inclina por código) y todo rojo de texto pasa a naranja `#ff7a1a`.
- Serif cursiva (Instrument Serif Italic) solo para la palabra-objeto y la frase compuesta. Número en Playfair Display.
- Fondo liso del recorte en naranja `#ff7a1a` con sujeto en virado `[[0,"#2a1204"],[.5,"#b84a08"],[1,"#ffb060"]]`; rampa b/n → `naranja`.
  Resto de planos en b/n crema o negro; blanco para el texto.
- Título en pantalla solo en el gancho (primeros 3 s, la palabra `sans_negra` de .135). Después, palabra pequeña.
- Sin zooms repetidos: un solo golpe de acercamiento en todo el video; los demás planos con empuje de 3 % o fijos.
- Cierre: dos palabras al centro, «comenta» en naranja y «síguenos» en blanco, sobre negro, 45 cuadros cada una. Sin logotipos de terceros.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien una foto de lugar, sin gente; después, la misma escena hoy, a color. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Línea de tiempo.** Fechas del archivo, para que las fotos cuenten en orden.
   ```json
   {"pieza": "linea", "dur": 132, "hitos": [{"cuando": "1951", "texto": "Se abre el *laboratorio*"}, {"cuando": "1958", "texto": "La máquina llena un cuarto"}, {"cuando": "1964", "texto": "Cabe en un *escritorio*"}], "piel": "montaje-documental-archivo-tipografico"}
   ```
2. **Tarjeta.** El documento que lo prueba, con su pie.
   ```json
   {"pieza": "tarjeta", "dur": 68, "imagen": "src/tu-foto.jpg", "titulo": "El *documento*", "pie": "Página 3, firmado en marzo.", "piel": "montaje-documental-archivo-tipografico"}
   ```
3. **Cita.** Una voz de la época.
   ```json
   {"pieza": "cita", "dur": 90, "texto": "Creíamos que era para *pocos*.", "autor": "Nombre", "cargo": "cargo, año", "piel": "montaje-documental-archivo-tipografico"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-documental-archivo-tipografico", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua montaje-documental-archivo-tipografico
python3 scripts/kit/bloques.py --combina montaje-documental-archivo-tipografico
```

- **Pega directo con**: `cabeza-parlante-texto-lateral-tv`, `video-ensayo-perfil-biografico`, `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `siluetas-alto-contraste`.
- **Con puente**: `montaje-biografia-texto-grande`, `comparativa-boceto-final`, `animacion-papel-rojo-negro`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
