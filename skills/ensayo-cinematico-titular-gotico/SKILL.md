---
name: ensayo-cinematico-titular-gotico
description: "Úsala para editar por código un ensayo cinematográfico oscuro con tomas filmadas (9:16 nativo, también 16:9): titulares apilados que llenan el ancho del bloque (sans condensada crema con tinta gastada + una palabra en gótica inglesa roja, renglón por renglón), subtítulo mono amarillo, colas de película, fugas de luz, pantalla de cinta, foto redondeada, palabra serif sola, sello con ojo que se abre y silueta que se enciende. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Ensayo cinematográfico con titular gótico

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (el sello va sin raya ni subrayado). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Estilo medido cuadro por cuadro en un reel de referencia (DgXVKKvx6mW, 78.9 s, 1080×1920, 29.97 fps) y llevado a una pieza propia de 25 s:
«Y que te vean», sobre el miedo a que te vean fallar, con un bailarín solo bajo un reflector, un teatro con máscaras y trenes de noche.
Medido con la misma vara contra el reel:

| | Cortes por s | Cuadros quietos | Luz media | Contraste | Saturación |
|---|---|---|---|---|---|
| Reel | 3.65 | .39 | 67 | 43 | 93 |
| Ejemplo 9:16 | 2.84 | .29 | 55 | 48 | 117 |
| Ejemplo 16:9 | 2.44 | .47 | 42 | 41 | 133 |

Es solo la técnica visual: no trae voz ni audio. El tema, el texto, el sello y las tomas son tuyos. Lee `references/analisis.md` y
`references/escenas.md` (mediciones del reel) antes de cambiar números.

Parecida pero distinta: `edit-motivacional-palabra-gotica` (una sola palabra gótica blanca gigante y subtítulo sans negrita). Aquí la
gótica va **dentro de un titular apilado**, en rojo, y el subtítulo es de máquina de escribir.

## Antes de usarla: para que te salga igual

Haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/ensayo_gotico`. Son 34 cortes de Mixkit y Coverr: se pueden usar dentro de un video, pero no redistribuir sueltos; por eso no vienen en el paquete (ficha por clip en `CREDITS.md`).
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/ensayo_gotico` debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia textos, clips, segundo de entrada y encuadre de cada `V(...)`. No cambies tamaños, posiciones, fuentes ni colores de las reglas: son las medidas del estilo.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| El titular se ve limpio, de plantilla | `rugoso` en 0, o lleva `over_finish` | Deja `rugoso` en .8 y sin `over_finish`: la tinta gastada y el grano lo pegan a la toma |
| Un renglón sale más alto que los demás | Le falta `h`: sin él crece hasta llenar el ancho | `h` .092 en la apertura y .113 / .140 en los bloques interiores |
| La palabra roja no se lee | Cae sobre negro o sobre algo cálido | Sube el bloque a la zona de luz, o ese segmento con `"color": "#b3180f"` |
| El subtítulo amarillo se pierde al encenderse la silueta | Quedó sobre blanco | En ese tramo, tinta `#0d2a36` con `sombra_color` claro, `sombra` 1.7 y `difumina` .42 |
| Una mano o un pie no se enciende con `eg_luz` | Cruza la zona más clara del plano | Sube `relativo` (.5 → .6); si se enciende el fondo, bájalo |

## Qué es el estilo (reglas medidas)

1. **El titular aparece solo en los golpes.** Dos veces en 25 s (0–2.7 y 8–13 s); el resto lleva nada más el subtítulo chico, o nada. Mientras hay titular no hay subtítulo y el plano de abajo no cambia.
2. **Titular apilado: cada renglón llena el ancho del bloque.**
   - Apertura: x .139–.862, mayúsculas de **.092** del alto, estiradas a lo ancho. Bloques interiores: x .059–.939, renglones de **.113** (9 letras o más) y **.140** (7 letras).
   - La gótica va a escala uniforme: cuatro letras miden .194 del alto; nueve, la mitad.
   - En un renglón mixto, la sans chica (**.110**) y la gótica comparten **línea base**; la gótica llena lo que sobra.
   - Entre renglones, .013–.028 del alto.
   - Sans condensada crema **#c6beb2**, nunca blanco puro, con el borde comido y poros de tinta. **Una palabra gótica roja #8f0f0a por idea**: la que carga el sentido. Punto y comillas, en crema.
3. **Entra renglón por renglón, por corte**: los 2 primeros cuadros salen dobles (dos copias corridas ±.012 del ancho). Sin fundido ni escala. Un renglón cada 6–26 cuadros; el bloque completo se queda 12–40 y se reemplaza por corte.
4. **Subtítulo**: mono negrita amarillo pálido **#e6dba3**, .026 del alto, un renglón centrado, 2–4 palabras, 0.6–1.2 s, por corte y cruzando los cortes de imagen. En el reel va en y .821; el ejemplo vertical lo sube a **.752** para que no lo tape la interfaz de Reels y TikTok.
5. **Oscuro con una sola luz.** Un reflector, una ventana, un pasillo al fondo. Sombras verde-azul, altas luces crema, grano visible. El etalonaje va a media mezcla (`mix` .3–.7): la toma conserva su color.
6. **Corte seco siempre.** Planos de 13–39 cuadros; el que lleva titular dura lo que dure el argumento (2.7 y 5.2 s).
7. **Golpes entre bloques, uno cada 5–8 s**: cola de película (`eg_cola`, 4–9 cuadros), ráfaga de caras (5 planos de 2 cuadros), pantalla de cinta (8 cuadros), estática (3). Las fugas (`eg_quemado`) entran **sobre** el plano, 3–6 cuadros, por una orilla.
8. **Foto redondeada sobre negro**: x .093–.906, y .283–.705, orilla con caída pareja, 1.3 s. **Palabra serif sola**: blanca, ancho .47, sobre blanco y negro, 13 cuadros.
9. **Sello**: centro (.5, .4266), radio .355 del ancho; solo gira el aro de texto. Se queda fijo mientras abajo cambian planos de 6–7 cuadros con look verde-azul; en dos de ellos el cielo se vuelve rojo.
10. **El final contesta al principio**: el mismo hombre bajo el mismo reflector; al decir «Y que te vean» deja de ser sombra.

**Destellos.** La cola de película, la ráfaga y las fugas prenden y apagan el cuadro. El ejemplo se midió: **3.0 destellos en su peor segundo**; las pautas de accesibilidad (WCAG 2.3.1) ponen el tope en tres. No pegues dos de estos golpes a menos de un segundo, baja el brillo de la ráfaga (`fx.gain` .6–1) y no uses estrobo a cuadro completo.

## Las piezas, clave por clave

Todo está en `scripts/kit/fx/eg_ensayo_gotico.py`.

```json
{"type": "eg_titular", "start": 0, "dur": 80, "x0": 0.139, "x1": 0.862, "y": 0.13, "color": "#c6beb2", "rojo": "#8f0f0a",
 "cx_h": 0.285, "cy_h": 0.45, "alto_h": 0.70,
 "rows": [
  {"f": 0,  "h": 0.092, "segs": [{"t": "“NO TE DA MIEDO", "font": "anton"}], "gap": 0.016},
  {"f": 21, "segs": [{"t": "fallar", "font": "inglesa"}, {"t": ".", "font": "sans", "h": 0.105, "cond": 0.9}], "sp": 0.010, "gap": 0.013},
  {"f": 42, "h": 0.092, "segs": [{"t": "TE DA MIEDO QUE", "font": "sans"}], "gap": 0.014},
  {"f": 60, "segs": [{"t": "TE", "font": "anton", "h": 0.092}, {"t": "vean", "font": "inglesa", "f": 63, "color": "#b3180f"}, {"t": ".”", "font": "sans", "f": 63, "h": 0.092, "cond": 0.9}], "sp": 0.024}]}
```

| Clave del titular | Qué hace |
|---|---|
| `h` en el renglón | Alto de mayúscula (fracción del cuadro); las letras se estiran a lo ancho hasta llenar el bloque |
| `h` + `cond` en un segmento | Sans chica dentro de un renglón con gótica: su alto y qué tan angosta va (.70) |
| `sp`, `gap` | Aire entre segmentos y bajo el renglón |
| `rugoso`, `peso` | Borde comido y poros (0–1; .8) y cuánto engorda el trazo |
| `f` | Cuadro en que entra el renglón o el segmento |
| `cx_h`, `cy_h`, `alto_h` | Dónde va el bloque en 16:9 y qué alto no debe pasar |

Fuentes por nombre: `sans` (Bebas Neue), `anton` (más pesada), `inglesa` (gótica con ü, ñ y acentos), `got`, `maguntia`, `mono`, `serif`, `vhs`, `black` / `bold` / `semibold` (Montserrat), o la ruta a un `.ttf`.

| Pieza | Tipo | Claves |
|---|---|---|
| `eg_sub` subtítulo | gráfico | `text`, `y`, `size`, `color`, `font`, `sombra`, `difumina`, `sombra_color` |
| `eg_palabra` palabra sola | gráfico | `text`, `font`, `w` (ancho), `x`, `y`, `rz`, `arco` (curva) |
| `eg_sello` sello que gira | gráfico | `text`, `r`, `vel`, `marca` (`ojo`, `subrayado`, `estrella`), `abre` (cuadro en que la raya del ojo se recoge) |
| `eg_cola` cola de película | escena | `cuadros`: `noche brasa fuego ambar hielo rosa miel azul oro cian aqua`; `src` + `in` para que las rayas salgan de tu toma |
| `eg_vhs` pantalla de cinta | escena | `text`, `w` (.88 cabe completa; 1.10 desborda como en el reel) |
| `eg_foto` foto redondeada | escena | `img`, `in`, `caja`, `radio`, `filo`, `look_img`, `cam_img`, `alto_h`, `cy_h` |
| `eg_quemado` fuga sobre el plano | POST | `on` [[a, b], …], `lado`, `tono` (`rojo azul ambar`), `alcance`, `fuerza`, `seed` |
| `eg_luz` la silueta se enciende | POST | `desde`, `sube`, `semilla` [x, y] dentro de la persona, `umbral`, `relativo`, `halo` |
| `eg_rojo` cielo o barrido rojo | POST | `forma` (`cielo` respeta nubes y siluetas; `banda zigzag disco franja`), `umbral`, `suave`, `color` |
| `eg_nota`, `eg_fuga`, `eg_derrame`, `eg_estatica` | escena / POST | Nota manuscrita, color casi plano, derrame de píxeles y nieve; no salen en este ejemplo |

El titular va **sin** `over_finish`; el subtítulo, el sello y la palabra serif, con él. Los POST de imagen llevan `"pre": true` para no tocar el texto.

## Receta

1. **Guion en siete tiempos**: tesis (4 renglones, dos palabras góticas) → prueba cotidiana (3 frases) → algo irrumpe → el razonamiento en 3 bloques (si…, entonces…, era…) → el giro («Pero voltea») → una palabra sola → la orden y su imagen. Es un argumento, no una lista de frases bonitas.
2. **Tomas**: un protagonista en la misma luz para el principio, el centro y el final; un segundo mundo para «los demás». El plano del razonamiento necesita aire arriba o a un lado y algo que se mueva despacio (en el ejemplo, el haz baja hasta encontrarlo). Anota cada clip en `CREDITS.md`.
3. **Encuadre por formato**: `V(clip, dur, look, t, v=(x, y), h=(x, y), s=…, sh=…)`: el punto de la toma que queda al centro en vertical y en horizontal, con su propio zoom.
4. **Tiempos**: con voz, cada renglón entra en su primera palabra; sin voz, usa los del ejemplo.
5. **Hoja de cuadros** en los dos formatos, mirando el último cuadro de cada plano: ahí se ven los textos encimados y las manos cortadas. Después, un solo render: `python3 ../../kit/proedit.py edl.json salida.mp4 --crf 17`.

## Errores que la echan a perder

- Titular en todos los planos. Dos o tres bloques por pieza; lo demás es imagen.
- Rojo o crema más claros, letra limpia o palabra gótica en cada renglón: se vuelve póster.
- Fugas y colas como adorno en cada corte. Van cuando cambia el argumento.
- Tomas alegres o con luz pareja: sin sombra no hay de dónde salga el rojo.
- Letreros o marcas en ropa y fachadas: cambia el encuadre.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/ensayo-cinematico-titular-gotico.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

```bash
python3 build_edl.py                          # 9:16 -> edl.json   (--ailab -> edl_ailab.json)
python3 build_edl.py --formato 16:9           # 16:9 -> edl_169.json
python3 build_edl.py --ailab --formato 16:9   # 16:9 -> edl_ailab_169.json
```

- **9:16** es el formato en que se midió: el bloque llena el ancho y la persona queda detrás, abajo o entre los renglones.
- **16:9** se compone de nuevo: el bloque conserva sus proporciones y va **a un lado** (`cx_h` .285 en la apertura, .64 en el razonamiento) con la persona en el otro; los planos tienen su propio encuadre (`h`, `sh`). El sello queda entero sobre el subtítulo.

## Versión AI Lab School

`--ailab`: titular en Montserrat Black blanco con la gótica en naranja #ff7a1a, limpio; título solo en el gancho (los bloques interiores pasan al subtítulo con los mismos tiempos); subtítulo en Montserrat SemiBold blanco; sello y rojos en naranja; cierre «Comenta «HOY» y síguenos».

## Qué cambió en esta versión

- Ejemplo nuevo de 25 s con 34 tomas filmadas (antes, película de archivo y pinturas).
- Letra gótica inglesa, más cercana a la del reel; tinta con borde comido y poros; renglones con alto de mayúscula fijo y línea base común.
- Piezas nuevas: `eg_cola`, `eg_quemado`, `eg_luz`, sello con ojo que se abre y rojo de cielo que conserva las nubes.
- Subtítulo dentro del área segura en vertical y composición propia en 16:9.

**Por debajo del reel**: el original tiene más variedad de imágenes raras (cada plano, un mundo) y seis ojos distintos en su ráfaga; aquí son tres tomas de ojos en seis encuadres. La textura de tinta es generada, no escaneada.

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
