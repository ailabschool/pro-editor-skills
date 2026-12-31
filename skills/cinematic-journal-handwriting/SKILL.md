---
name: cinematic-journal-handwriting
description: "Úsala para editar por código un reel tipo «diario cinematográfico» (9:16 o 16:9) con tomas filmadas: etalonaje de un solo color, una palabra roja contenida por idea, frase en columna sobre una silueta, letra manuscrita que se escribe, pluma que encierra, tacha o recorre el perfil de la persona, y tomas de día vueltas noche bajo una lámpara. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Diario cinematográfico con letra manuscrita

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (`jw_trazo` solo conserva `puntos`; `subraya` y `tachar` no hacen nada). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Estilo medido cuadro por cuadro en un reel de referencia (Instagram DXFPWGTkXUW: 40.6 s, vertical, 37 planos) y puesto en una pieza propia de 25 s: **«Doce en punto»**, sobre no poder dormir. *No te falta sueño. Te sobran cuentas, pendientes, disculpas, miedos. Tu cabeza repite lo que teme olvidar. Así que dáselo al papel.*

**La idea**: alguien solo, de noche, filmado de cerca. Un color manda en todo el material. Encima hay tres voces de texto que nunca se mezclan: **una palabra roja en mayúsculas** que se queda quieta mientras abajo cortan los planos, una **frase blanca en columna** que se arma de arriba abajo, y **la pluma**: letra blanca que se escribe sola, encierra la hora, recorre el perfil de la persona y tacha la lista.

> **Lo que hace que funcione es la toma, no el efecto.** Consigue 8–12 planos de **la misma persona en el mismo lugar**, con sombra. Sin eso, el resto se ve como plantilla.

## Antes de usarla: para que te salga igual

Haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-contrib-python numpy pillow scikit-image` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/diario_escritura`. Son 22 cortes de Mixkit con licencia «Free»; se pueden usar dentro de un video pero no redistribuir sueltos, por eso no vienen en el paquete. Tarda unos 8 minutos: varios se cortan de su versión 4K.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/diario_escritura`. Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia clips, segundos de entrada (`en`), puntos de mirada `(u, v, escala)` y textos. No cambies tamaños de letra ni el orden de las tres voces.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`. El MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| Todo se ve naranja plano, como filtro | La toma es de día y sin sombra | Usa `jw_bajo_lampara` o cambia la toma: el color no inventa luz |
| La palabra roja no se lee | Cayó sobre una zona clara (almohada, papel) | Sube o baja `v` del encuadre o usa `FRIO` en ese plano |
| El trazo de la pluma no cae sobre la persona | Los puntos se midieron en otro encuadre | Mide `PERFIL` en fracción de la **toma** y pásalo por `sobre(plano, puntos)` |

## Qué hay en la skill

| Pieza | Dónde |
|---|---|
| Motor (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia: `references/EDL.md`) |
| Plugin del estilo | `scripts/kit/fx/jw_diario_escritura.py` |
| Letra manuscrita (OFL) | `scripts/kit/fonts/jw/`: Nothing You Could Do (`pluma`), La Belle Aurore (`mano`), Reenie Beanie (`rapida`), Mrs Saint Delafield (`firma`) |
| Ejemplo (36 planos, 25 s, 24 cuadros/s) | `scripts/examples/diario_escritura/build_edl.py`; clips en `material.json`, licencias en `CREDITS.md` |
| Medición del reel | `references/analisis.md`; fichas por técnica en `references/escenas.md` |

```bash
cd scripts/examples/diario_escritura
python3 build_edl.py                          # vertical  -> edl.json
python3 build_edl.py --formato 16:9           # horizontal -> edl_169.json  (--ailab: acento naranja)
python3 ../../kit/proedit.py edl.json --still 312 prueba.png
python3 ../../kit/proedit.py edl.json salida.mp4
```

## Las escenas del ejemplo

| Seg. | Qué se ve | Texto | Claves |
|---|---|---|---|
| 0–0.9 | Gancho: 11:59, ojos, negro, 12:00 (9, 7, 2, 5 cuadros) | — | `fx.zblur`, `jw_garabatos` `gordo` |
| 1–2.5 | El reloj solo en lo negro; la pluma encierra la hora | *otra vez.* | `jw_trazo` `circulo`, `jw_manuscrita`, POST `jw_vineta` |
| 2.5–4.4 | La cama desde arriba, casi quieta | NO TE FALTA SUEÑO. | `jw_palabra` `"modo": "acumula"` |
| 4.4–9.7 | Dos planos por palabra: la palabra no se mueve, abajo se corta | TE SOBRAN · CUENTAS · PENDIENTES · DISCULPAS · MIEDOS | `palabra()` en `build_edl.py` |
| 9.7–10.4 | Eco: los mismos planos más cerca, 3 cuadros cada uno, y negro | se repiten | `fx.zblur` creciente |
| 10.4–12.3 | Deja el celular; la lámpara parpadea dos veces y prende; la sala | — | `fx.gain` por tramos |
| 12.3–15.5 | La pluma recorre el perfil a contraluz y se recoge; entra la columna | TU / CABEZA / REPITE / LO QUE / TEME / OLVIDAR | `jw_trazo` `puntos`, `jw_columna` |
| 15.5–18.9 | Látigo de cuadernos; la mano escribe bajo la lámpara | ASÍ QUE · DÁSELO · AL PAPEL. | escena `jw_bajo_lampara` |
| 18.9–21.2 | La lista se anota y se tacha en rojo | *cuentas, pendientes, disculpas, miedos* | `jw_manuscrita` + `jw_trazo` `tacha` |
| 21.2–22.8 | La misma palabra en varias manos, con dos destellos rojos | *suéltalo* | `jw_firma` con `guion`, POST `jw_tinta` |
| 22.8–25 | Se le cierran los ojos; funde a negro | *buenas noches.* | `tout.fadeout` |

## Reglas

1. **Un solo color, dos temperaturas.** `look(gamma, mix)` es una curva sobre la luz de la toma: negro → rojo quemado → naranja → durazno. Con `mix` 0.86–0.94 queda un resto de piel. Cada tres o cuatro planos entra uno `FRIO` (casi natural) para que el ojo descanse y la palabra roja mande.
2. **Levanta los medios, no el negro**: `gamma` 0.44–0.6 en tomas muy oscuras; 0.9–1.3 si ya hay lámpara. El negro se queda en 0–10.
3. **Palabra roja**: MAYÚSCULAS, SemiBold (`"peso": "SemiBold"`), alto de mayúscula **0.0344 H**, #f3380b casi sin halo (`"halo": 0.06`), centrada. En el reel el trazo mide 0.17 del alto de la letra y no brilla: con Bold y halo se ve de plantilla. Una a la vez. Si la frase es larga, se dice en varias palabras seguidas.
4. **La palabra se queda y el plano cambia**: dos planos de 10–16 cuadros por palabra. Así se alcanza a leer y a la vez no se detiene.
5. **Columna**: una palabra por renglón, alto 0.0208 H, renglones muy separados (0.128 H en vertical, 0.152 en horizontal), sobre la parte **oscura** de la silueta.
6. **Pluma a doses**: letra, trazos y garabatos cambian cada 2 cuadros. `"suelto": 1` dibuja letra por letra, con giro, tamaño y presión apenas distintos: dos «a» seguidas no salen iguales.
7. **La pluma toca lo filmado**: encierra algo que está en la toma, sigue un contorno, tacha una palabra. Un garabato que flota sin motivo sobra.
8. **Ritmo**: ráfaga de 4 planos en menos de un segundo, luego el plano más largo; ráfaga de 3 cuadros y un negro antes del giro; al final se calma.

## Técnicas → EDL

| Técnica | En el EDL | Notas |
|---|---|---|
| Palabra roja | GFX `jw_palabra` `{"palabras": [[0, "DUDAS"]]}` | `color`, `cap`, `y`, `halo`; `"modo": "acumula"` para la frase blanca |
| Columna | GFX `jw_columna` `{"palabras", "entradas", "y0", "paso", "x"}` | entradas en cuadros |
| Letra que se escribe | GFX `jw_manuscrita` `{"texto", "fuente": "pluma", "suelto": 1, "alto", "vel", "garabato"}` | `modo: "reemplaza"`, `subraya`, `tachar`, `fade_out`, `grosor` |
| **Trazo de pluma** | GFX `jw_trazo` `{"tipo": "circulo"\|"tacha"\|"subraya"\|"flecha"\|"puntos", "x", "y", "w", "h", "frames"}` | `puntos`: camino propio; `borra`: se recoge por donde empezó; `giro`, `grosor`, `color` |
| **Noche americana** | escena `jw_bajo_lampara` `{"src", "in", "encuadre": {cámara}, "poza": [x, y, rx, ry]}` | la poza de luz va antes del etalonaje; `fuerza` 1.35, `resto` 0.05 |
| **Destello de color** | POST `jw_tinta` `{"start", "dur": 2, "papel", "tinta"}` | negativo a dos tintas |
| Firma en varias manos | GFX `jw_firma` `{"guion": [["fina", 12], ["fina", 2, "firma", 1.9], ["roja", 2, "firma", 2.6]]}` | `[variante, cuadros, fuente, escala]` |
| Garabatos, chispas | GFX `jw_garabatos`, `jw_chispas` | poca opacidad: 0.3–0.4 |
| Halación, viñeta, falla | POST `jw_halacion`, `jw_vineta`, `jw_falla` | `pre: true` para no teñir el texto |
| Dibujados por código | escenas `jw_cuaderno`, `jw_hojas`, `jw_velocimetro`, `jw_barras`; GFX `jw_residuo` | siguen en el plugin; úsalos solo si no tienes la toma real |

Ejemplo de un plano con la pluma sobre la persona:

```json
{"src": "src/lampara.mp4", "in": 2.2, "dur": 78, "look": {"stops": [[0, "#020000"], [0.16, "#150302"], [0.42, "#5a1c06"], [0.72, "#d2611c"], [1, "#ffd9a0"]], "gamma": 0.92, "mix": 0.82},
 "gfx": [{"type": "jw_trazo", "tipo": "puntos", "puntos": [[0.47, 0.02], [0.41, 0.14], [0.25, 0.27]], "frames": 13, "dur": 22, "borra": 7},
         {"type": "jw_columna", "palabras": ["TU", "CABEZA", "REPITE"], "entradas": [17, 24, 32]}]}
```

## Receta para un video nuevo

1. Escribe la pieza como **una sola frase larga** partida en: blanco (premisa) → 4 palabras rojas (lo que pesa) → columna (la causa) → 3 palabras rojas (qué hacer) → manuscrita (cierre).
2. Busca una serie filmada: misma persona, misma casa, de noche. En Mixkit, los números vecinos de una ficha suelen ser del mismo rodaje. **Mira la licencia en cada ficha**: «Free» sirve para uso comercial; «Restricted» (casi siempre los que solo están en 720p) no.
3. Baja 2160p si vas a sacar vertical de una toma apaisada: el recorte 9:16 usa solo un tercio del ancho.
4. Por cada plano decide `(u, v, escala)` **por separado** para vertical y horizontal: a qué punto de la toma mira la cámara.
5. Si una toma es de día, pásala por `jw_bajo_lampara` con la poza sobre la mano.
6. Hoja de cuadros en los dos formatos, luego el render.

## Errores comunes

- Teñir de rojo una toma plana: se ve a filtro. Primero sombra, luego color.
- Dos voces de texto al mismo tiempo (palabra roja y manuscrita).
- Letra manuscrita gorda o con borde: la pluma mide 3–5 px a 1920.
- Más de cinco palabras rojas seguidas, o una palabra que tapa los ojos.
- Decir en pantalla algo como si lo dijera la persona filmada: el texto es de quien narra.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/cinematic-journal-handwriting.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, seis momentos en 16:9; abajo, los mismos en 9:16. El corte y los tiempos son iguales; el encuadre no.

- **Vertical**: cara o mano llenan el cuadro; el reloj queda solo en lo negro con la letra encima; la lista ocupa el ancho.
- **Horizontal**: la persona a un lado y aire al otro; la lámpara sale entera y sola en el negro; la letra va dentro del reloj; la mano escribe en otra toma (`diario_h`), porque la vertical no cabe.
- **Tamaños**: en vertical `cap` y `alto` son fracción del alto (1920); en horizontal el plugin los mide contra 1.5 × lado corto. No cambies los valores.
- En vertical deja la palabra roja en `y` 0.42–0.5 y el texto principal entre `y` 0.13 y 0.76.

## Qué cambió en esta versión

Antes el ejemplo usaba película educativa de los 70 en blanco y negro y un cuaderno dibujado. Ahora son 22 tomas filmadas modernas, casi todas del mismo rodaje. Son nuevos `jw_trazo`, `jw_bajo_lampara`, `jw_tinta`, la fuente `pluma`, la letra `suelto` y la firma en varias manos. Los EDL viejos siguen saliendo igual: nada de lo anterior cambió de valor por omisión.

## Versión AI Lab School

`python3 build_edl.py --formato 16:9 --ailab` escribe `edl_ailab_169.json`: el acento pasa al naranja **#ff7a1a** y los medios se corren al ámbar. El guion es el mismo.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien macro de papel, pluma o ventana; después, negro con la firma. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Cita.** La entrada del diario: una frase y la palabra a mano.
   ```json
   {"pieza": "cita", "dur": 84, "texto": "Hoy no salió. Igual *escribí*.", "autor": "martes", "cargo": "", "piel": "cinematic-journal-handwriting"}
   ```
2. **Tarjeta.** Una foto entre las páginas.
   ```json
   {"pieza": "tarjeta", "dur": 65, "imagen": "src/tu-foto.jpg", "titulo": "El *escritorio*", "pie": "Antes de que amaneciera.", "piel": "cinematic-journal-handwriting"}
   ```
3. **Línea de tiempo.** Días contados, con la misma tinta roja.
   ```json
   {"pieza": "linea", "dur": 132, "hitos": [{"cuando": "Lunes", "texto": "Nada"}, {"cuando": "Jueves", "texto": "Una *página*"}, {"cuando": "Domingo", "texto": "Ya no paré"}], "piel": "cinematic-journal-handwriting"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "cinematic-journal-handwriting", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua cinematic-journal-handwriting
python3 scripts/kit/bloques.py --combina cinematic-journal-handwriting
```

- **Pega directo con**: `montaje-cabeza-parlante-cortes`, `cabeza-parlante-texto-lateral-tv`, `montaje-documental-hipercorte`, `subtitulo-repartido-en-pantalla`, `montaje-documental-archivo-tipografico`.
- **Con puente**: `montaje-biografia-texto-grande`, `comparativa-boceto-final`, `documental-filosofia-grabado`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
