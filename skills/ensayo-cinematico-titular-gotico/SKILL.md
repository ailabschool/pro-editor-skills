---
name: ensayo-cinematico-titular-gotico
description: Úsala para editar por código un ensayo cinematográfico oscuro (9:16 nativo, también 16:9) con titulares apilados que llenan el ancho del bloque (sans condensada crema + palabra gótica roja, renglón por renglón), subtítulo mono amarillo, pantalla VHS, foto redondeada, palabra serif sola y sello circular que gira. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Ensayo cinematográfico con titular gótico

Técnica medida cuadro por cuadro en el reel de Instagram DgXVKKvx6mW (78.9 s, 1080×1920, 29.97 fps) y reconstruida con
el motor `proedit` + el plugin `eg_ensayo_gotico`. Es solo la TÉCNICA visual: el tema, el texto, el sello y el material
son tuyos. La reconstrucción de 24 s mide en HyperFrames `energy r 0.799`, desfase 0 s, `same_look: true`
(luma ×1.05, contraste ×0.99, saturación ×1.05). Sin voz ni música: van aparte.

Archivos: `scripts/kit/proedit.py` (motor), `scripts/kit/fx/eg_ensayo_gotico.py` (plugin),
`scripts/examples/ensayo_gotico/` (ejemplo con material de dominio público), `references/analisis.md` (mediciones y
paridad), `references/escenas.md` (ficha por técnica), `references/EDL.md` (formato del EDL).

Parecida pero distinta: `edit-motivacional-palabra-gotica` (una sola palabra gótica blanca gigante y subtítulo sans
negrita). Aquí la gótica va **dentro de un titular apilado**, en rojo, y el subtítulo es de máquina de escribir.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/ensayo_gotico`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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

1. **Corte seco siempre.** 1.7 cortes por segundo. Planos de 14–30 cuadros (0.47–1 s). Ráfagas de 4–5 planos de
   2 cuadros. Los únicos planos largos son los que llevan titular (2 s y 7 s).
2. **Oscuro y frío con luces cálidas.** Luma media 62/255, saturación 0.38. Sombras verde-azul, altas luces crema.
   Grano visible (`finish.grain` 0.06), viñeta suave, saturación del acabado 0.6, contraste 1.22.
3. **Titular apilado.** Bloque de 2–5 renglones; **cada renglón llena el ancho del bloque**.
   - Apertura: x 0.139–0.862, tope y 0.13; renglones sans de **alto fijo 0.092** (se estiran a lo ancho).
   - Bloques interiores: x 0.059–0.939; renglones a **escala uniforme** (menos letras = renglón más alto: 9 letras
     0.113 del alto, 7 letras 0.146). Tope y 0.125 con 4 renglones, 0.219 con 3, 0.30 con 2.
   - Separación entre renglones 0.012–0.016 del alto.
   - Sans condensada en MAYÚSCULAS, crema **#c4bcb1** con borde comido (nunca blanco puro).
   - **Una palabra gótica roja #97140f por bloque**, en minúsculas o con inicial mayúscula. Es la palabra que carga
     el sentido y suele cerrar el bloque. Puede compartir renglón con una palabra sans chica (escala 0.34–0.42).
   - Comillas y punto final en crema, chicos, pegados a la gótica.
4. **Entrada del titular: renglón por renglón, por corte.** Los 2 primeros cuadros de cada renglón salen dobles
   (dos copias desplazadas ±0.012 del ancho). Sin fundido ni escala. Un renglón cada 6–26 cuadros; el bloque queda
   completo 20–40 cuadros y se reemplaza por corte. Apertura medida: renglones en los cuadros 0, 17, 23, 40, 54; fin 62.
5. **Mientras hay titular no hay subtítulo**, y el plano de abajo no cambia.
6. **Subtítulo.** Mono negrita (Courier Prime), amarillo pálido **#e6dba3**, tamaño 0.0266 del alto, un renglón
   centrado en **y 0.821**, máximo 0.75 del ancho. Frase por frase (2–5 palabras), 0.6–1.5 s cada una, por corte.
   Cruza los cortes; puede haber 10–45 cuadros vacíos entre frases.
7. **Golpes entre bloques** (uno cada 5–10 s, nunca en cada corte): fuga de luz de 4–15 cuadros, rayas de cinta de
   5–7 cuadros, **pantalla VHS de 9 cuadros** (negro #121011, texto que desborda el ancho en y 0.711, barra de guiones
   con bloque en y 0.869), 3 cuadros de estática, nota manuscrita de 2–3 cuadros.
8. **Foto redondeada sobre negro**: caja x 0.093–0.906, y 0.283–0.705, radio 0.04 del ancho, 2–3 s, con subtítulo.
9. **Palabra serif sola**: blanca, mayúsculas con punto, ancho 0.47, y 0.374, 14 cuadros, sobre blanco y negro.
10. **Sello**: centro (0.5, 0.4266), radio 0.355 del ancho. Entra por corte a tamaño final; **solo gira el aro de
    texto** (−0.25° por cuadro). Queda fijo 4–6 s mientras abajo cambian planos de 7–8 cuadros. En 1 de cada 3 planos,
    un barrido rojo plano (franja, zigzag, disco o banda diagonal) que respeta las siluetas oscuras.

## Técnicas → función

| Técnica | Tipo | Nombre | Parámetros clave |
|---|---|---|---|
| Titular apilado | GFX global | `eg_titular` | `x0`, `x1`, `y`, `gap`, `color`, `rojo`, `rugoso`, `rows: [{f, h, sp, segs: [{t, font, s, va, f, color}]}]` |
| Subtítulo mono | GFX global | `eg_sub` | `text`, `start`, `dur`, `y` .821, `size` .0266, `color`, `font` |
| Palabra sola (serif / gótica curva) | GFX | `eg_palabra` | `text`, `font` (`serif`, `got`, `sans`), `w`, `x`, `y`, `rz`, `arco` |
| Sello que gira | GFX global | `eg_sello` | `text` (se reparte en 360°), `centro`, `marca` (`subrayado`, `estrella`), `r`, `vel`, `color` |
| Pantalla VHS | escena | `eg_vhs` | `text`, `w` (>1 desborda), `y`, `y_barra`, `bloque` |
| Foto redondeada | escena | `eg_foto` | `img`, `caja`, `radio`, `look_img`, `cam_img` |
| Nota manuscrita | escena | `eg_nota` | `lineas`, `papel` |
| Fuga / blanco / rayas | escena | `eg_fuga` | `cuadros`: `naranja rojo ambar miel rosa hielo verde lila azul blanco negro rayas` |
| Barrido rojo | POST | `eg_rojo` | `forma` (`banda`, `zigzag`, `disco`, `franja`), `pos`, `ang`, `ancho`, `umbral`, `color` |
| Derrame de píxeles | POST | `eg_derrame` | `y0`, `start`, `crece` |
| Estática | POST | `eg_estatica` | `mezcla`, `on` |
| Look por plano | motor | `"look": {"stops": […]}` | paradas en `build_edl.py` (FRIO, NOCHE, TEAL1–3, MONO…) |

En `segs`, `font` es `sans` (Bebas Neue), `anton` (más pesada), `got` (UnifrakturCook), `black` (Montserrat) o la ruta
a un `.ttf`. `h` en el renglón fija su alto y estira a lo ancho; sin `h`, escala uniforme. `f` es el cuadro de entrada
relativo al inicio del gráfico. El titular va **sin** `over_finish` (recibe grano y queda crema); el subtítulo, el sello
y la palabra serif van con `"over_finish": true`. Los POST de imagen llevan `"pre": true` para no tocar el texto.

## Receta

1. **Guion**: una tesis de apertura en 4–5 renglones cortos (2–3 palabras cada uno) con 2 palabras góticas; a media
   pieza, un razonamiento en 3–4 bloques (premisa → «entonces…» → remate) con una gótica por bloque; 10–20 frases
   de subtítulo de 2–5 palabras; una palabra sola; el texto del sello (30–36 caracteres con « · » de separador).
   Evita acentos en la palabra gótica si tu fuente no los trae bien; revisa el still.
2. **Material**: 30–40 planos oscuros (noche con luces, niebla, mar, arquitectura, cielos) y 10–15 fotos para la
   ráfaga del sello. Solo dominio público o con licencia; sin marcas ni caras reconocibles. Anótalo en `CREDITS.md`.
3. **EDL**: copia `scripts/examples/ensayo_gotico/build_edl.py`. Estructura que funciona: titular de apertura (2 s) →
   planos con subtítulo → fuga + ráfaga con palabra gótica blanca → plano largo con 3–4 bloques de titular →
   ráfaga + rayas + VHS → planos con subtítulo (derrame, foto redondeada) → blanco y negro con palabra serif →
   sello sobre ráfaga de 7–8 cuadros → negro.
4. **Tiempos**: con voz, pon cada renglón del titular en el cuadro en que se dice su primera palabra; sin voz, usa
   los tiempos medidos. El helper `m(ref)` del ejemplo pasa cuadros de la referencia a cuadros propios.
5. **Stills**: `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 58 f.png`. Revisa cada bloque
   completo, la pantalla VHS, la foto, la palabra serif y el sello. Ajusta `fx.gain` de cada plano.
6. **Render**: `python3 ../../kit/proedit.py edl.json salida.mp4` (≈4.5 cuadros por segundo en 2 núcleos).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El estilo se midió en 9:16 y ese es el formato por defecto. Para horizontal:

```bash
python3 build_edl.py                          # 9:16 -> edl.json   (--ailab -> edl_ailab.json)
python3 build_edl.py --formato 16:9           # 16:9 -> edl_169.json
python3 build_edl.py --ailab --formato 16:9   # 16:9 -> edl_ailab_169.json
```

En un EDL a mano basta `"w": 1920, "h": 1080` (o `"formato": "16:9"`) con los mismos valores del 9:16: el plugin mide todo
sobre una columna 9:16 virtual de alto 1.6·H (ancho 0.9·H) y recompone:

- **Titular**: el bloque apilado conserva sus proporciones y va centrado (`cx_h` .5, `cy_h` .45), reducido si pasa de
  `alto_h` .74 del alto o de .9 del ancho; `x0`/`x1`/`y` solo fijan su forma. Ya no llena el ancho del cuadro: llena su columna.
- **Subtítulo**: `size` × 1.6·H (≈ 46 px en 1080p), en y .821; el CTA de marca baja a y .88. Se reduce si pasa de .94 del ancho.
- **Palabra sola** y **sello**: `w` y `r` sobre el ancho de la columna (sello ≈ .64 del alto), el sello sube lo necesario
  para quedar entero sobre el subtítulo.
- **Foto redondeada**: conserva la proporción de su `caja` 9:16, centrada con alto `alto_h` .72 (o `caja_h` para fijarla).
- **VHS**: la letra mantiene su proporción (más alta) y sigue desbordando el ancho. **Nota manuscrita**: va derecha, sin girar.
- Fugas, barrido rojo, derrame y estática llenan el cuadro igual en ambos formatos.

## QA

- Todos los renglones de un bloque miden el mismo ancho (±3 px) y empiezan en `x0`.
- Cada renglón aparece en su cuadro y no se mueve después del segundo cuadro; ningún fundido.
- Una sola palabra gótica por bloque, legible a tamaño de celular; el rojo se distingue del fondo (si el plano es
  cálido, baja `fx.gain` o cambia el look).
- Sin subtítulo durante el titular; subtítulo en un renglón, a y 0.821, dentro de 0.75 del ancho.
- El texto de la pantalla VHS desborda por ambos lados; la barra de guiones cruza todo el ancho.
- El sello no cambia de tamaño ni de lugar; solo gira su texto. Se lee sobre todos los planos de abajo.
- HyperFrames contra tu referencia: `energy r` ≥ 0.75 con desfase 0 y `same_look: true`.
- Créditos completos y ningún fotograma, texto, sello o persona de la referencia.

## Límites conocidos

- Bebas Neue, Anton y UnifrakturCook son libres y parecidas a las del reel, no las mismas.
- La textura de tinta, las fugas, las rayas, la nota y el barrido rojo son generados: tienen color, orden y duración
  medidos, pero no el polvo de una película real; en el original el rojo es color aislado del propio plano.
- El movimiento interno (desenfoques, destellos de lente) depende del material; con archivo quieto usa `cam` con
  empuje lento y `fx.mblur` en uno que otro plano.

## Versión AI Lab School

`python3 build_edl.py --ailab` genera `edl_ailab.json`:

- Titular en **Montserrat Black blanco** con la palabra clave gótica en **naranja #ff7a1a**, sobre plano oscuro (negro).
  Va con `over_finish` y sin textura para que el blanco y el naranja queden puros; sin `h` (Montserrat no se estira).
- **Título en pantalla solo en el gancho** (el titular de apertura). Los bloques interiores pasan al subtítulo con
  los mismos tiempos.
- Subtítulo en **Montserrat SemiBold blanco**, tamaño 0.0245, a y 0.821.
- Sello y barridos en naranja #ff7a1a; texto del sello «AI LAB SCHOOL · APRENDE IA · ».
- Sin zooms repetidos: los planos llevan a lo mucho un empuje lento (1.00 → 1.05); el ritmo lo dan los cortes.
- Cierre con CTA de comentar y seguir sobre el sello: «Comenta «IA» y síguenos» (Montserrat Bold, 2 s).
- Texto propio sobre aprender IA y miedo al cambio, sin contenido religioso ni político; material de dominio público.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien la pantalla de cinta o el plano general; después, la palabra serif sola, y negro. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Capítulo.** Capítulo con el mismo titular apilado.
   ```json
   {"pieza": "capitulo", "dur": 60, "numero": 1, "de": 3, "titulo": "El *miedo*", "etiqueta": "Parte", "piel": "ensayo-cinematico-titular-gotico"}
   ```
2. **Cita.** La cita en crema y sangre.
   ```json
   {"pieza": "cita", "dur": 96, "texto": "Todo lo que *evitas* te está esperando.", "autor": "Nombre", "cargo": "", "piel": "ensayo-cinematico-titular-gotico"}
   ```
3. **Dato.** Un dato frío entre dos escenas calientes.
   ```json
   {"pieza": "dato", "dur": 60, "valor": 1, "sufijo": "", "texto": "de cada diez *regresa*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "ensayo-cinematico-titular-gotico"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "ensayo-cinematico-titular-gotico", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua ensayo-cinematico-titular-gotico
python3 scripts/kit/bloques.py --combina ensayo-cinematico-titular-gotico
```

- **Pega directo con**: `edit-motivacional-palabra-gotica`, `montaje-documental-archivo-tipografico`, `cabeza-parlante-texto-lateral-tv`, `video-ensayo-perfil-biografico`, `montaje-documental-hipercorte`.
- **Con puente**: `documental-filosofia-grabado`, `ojo-pez-texto-curvo`, `montaje-relleno-fractal`.
- **Evita juntarla con**: `transicion-rectangulos-revelado`, `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
