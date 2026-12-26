---
name: siluetas-tipografia-experimental
description: "Úsala para editar por código un video musical o ensayo experimental oscuro de siluetas y palabra gigante: gente filmada a contraluz, una palabra por golpe rellena con el negativo de lo que tiene detrás, palabra pintada en la pared de luz con la persona delante, la misma persona que cambia de color en planos seguidos, figuras luminosas que flotan, destellos en negativo de 1–2 cuadros y frase chica; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Siluetas y tipografía experimental

Una frase corta contada a golpes: cada palabra llena el cuadro y se pinta con el negativo de lo que tiene detrás. Todo lo que se ve es gente filmada a contraluz; el color sale de tres etalonajes y nada más.

Referencias medidas: Instagram `Dfph8HIJt_d` (25.5 s) y `DXB-_QLCAEs` (13.9 s), 16:9 a 30 fps. Mediciones en `references/analisis.md`, todas las claves en `references/escenas.md`, motor en `references/EDL.md`. Solo cubre lo visual.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/siluetas-tipografia-experimental.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`, o con tu propia pista.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-contrib-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Baja las tomas del ejemplo** (una sola vez, con internet): `python3 scripts/kit/material.py scripts/examples/siluetas_tipo`. Son de Mixkit, gratis para usarse en un video, pero su licencia no deja repartir el clip suelto; por eso no vienen en el paquete.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/siluetas_tipo`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu contenido**: copia `build_edl.py` y cambia palabras, tomas y cuadros. Tamaños, duraciones y etalonajes son la receta.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 8` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Se ve de plantilla | Fondo de color liso o la letra en color encendido | Una toma filmada a contraluz detrás de cada palabra, y la letra en hueso (`neg_sat` 0) |
| La silueta sale con huecos o pedazos del fondo | El `corte` de la clave no separa a la persona | Sube o baja `corte` de 10 en 10; quita zonas con `quita`; un destello sobre la cabeza se tapa con `"llena": true` |
| La espalda termina en un corte recto | La persona llegaba a la orilla de su toma y la moviste al centro | `"sigue": "der"` (o `"izq"`) en `sil` |
| La palabra se pierde entre chispas o luces | El negativo se vuelve gris donde el fondo brilla | `"neg_piso": 0.34`, o la letra lisa `"fg": "#f4f1ea"` |
| «Falta el archivo de material…» | No has bajado las tomas | Corre el paso 2 |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Cómo se arma (20.1 s, 28 planos)

| Cuadros | Bloque | Qué hace |
|---|---|---|
| 0–39 | Portada | Seis tomas en 40 cuadros, sin letra: perfil contra humo, el mismo en papel, manos, chispas, pecho encendido, reflector |
| 40–127 | Una palabra por golpe | «TU · SANGRE · TIENE · HIERRO», 16–32 cuadros cada una; el fondo de «HIERRO» se releva a la mitad |
| 128–191 | La misma persona, tres colores | Levanta la cara sin corte de acción: papel, ámbar y papel; «NACIÓ» la cruza y «DENTRO» cabe en su cabeza |
| 192–235 | «DE ESTRELLAS» | El cielo cambia tres veces debajo de la misma palabra |
| 236–275 | Figuras que flotan | Un bailarín en cinco momentos de su toma, luminoso y luego en tinta |
| 276–343 | «que ya MURIERON» | Letra chica tecleada, y la palabra enorme sobre quien quedó tendido; la luz baja |
| 344–431 | Respiro | Cuatro planos bajo la misma frase chica |
| 432–515 | «HOY LATEN EN TI» | Pintada en la pared de luz, latiendo sobre el pecho, y de vuelta al plano de «TU» |
| 516–603 | Cierre | Ese mismo perfil lleno de cielo, y a negro |

## Reglas

1. **Filma (o busca) a contraluz.** Persona negra contra algo claro: sol, humo, pared de luz, reflector. Es lo que hace que parezca un rodaje. Reparte dos o tres personas en toda la pieza y repite a la misma: aquí el perfil del sol abre, cruza la mitad y cierra.
2. **Tres etalonajes**: brasa (negro → ámbar), noche (negro → azul) y plata (blanco y negro), más papel hueso para respirar. Pasa cada toma por uno; ningún color liso de lado a lado.
3. **La letra es hueso y se oscurece donde el fondo brilla** (`fg_neg` con `neg_sat` 0, o `fg_diff` sobre blanco y negro). El negativo a color, una sola vez: aquí en «TU», 0.7 s.
4. **Corte seco siempre**, a 30 fps, en múltiplos de 4 cuadros. Palabras de 8 a 24 cuadros; la palabra clave, hasta 44.
5. **Tamaño por número de letras** (`fit`, fracción del ancho): palabras con peso de 5–6 letras .72–.84, 8–9 letras .82–.94, 2–3 letras .30–.66. Los conectores («DE», «EN») van 25 % más chicos y tres veces la letra es diminuta: ese salto de escala es lo que hace grande a la grande.
6. **Destello en negativo de 1–2 cuadros** al final de cuatro o cinco palabras (`inv` con `inv_sat` 0); no en todas.
7. **La palabra convive con la persona**: la cruzan sus manos, pasa detrás de ella o cabe en su cabeza. Nunca le tapa la cara por accidente.
8. **Un respiro largo** (2–3 s) después de la palabra clave, con frase chica que no se mueve mientras cambian los planos. Aquí va recta y en hueso, como las palabras; el reel la usa cursiva y amarilla (es el valor por defecto de `sx_frase`).
9. **Etiquetas fijas en las esquinas**, diminutas; pasan a negro solas sobre fondo claro. Sin emblemas ni marcos.

## Técnica → cómo se pide

| Técnica | EDL |
|---|---|
| Palabra en negativo sin color | `"text": "HIERRO", "fit": .78, "fg_neg": 1.15, "neg_sat": 0, "neg_tono": "#f4f1ea", "bg": {"type": "foto", "src": "src/chispas_alto.mp4", "s": [1.0, 1.05], "look": {…}}` |
| Por diferencia (blanco y negro duro) | `"fg_diff": true` |
| Fondos que se relevan bajo la palabra | `"bg": [toma1, toma2, toma3], "bg_hold": 12` |
| Palabra pintada en la pared de luz: la persona pasa por delante | `"fg": "#f4f1ea", "contraluz": 46` (46 = qué tan oscuro es «persona») |
| Silueta sacada de su propia toma | `"sil": {"matte": "src/hombre_sol.mp4", "in": 1.5, "fino": true, "clave": {"corte": 62, "gana": 9, "llena": true}, "sigue": "der", "h": [1.0, 1.03], "x": .7, "ancla": [.8, 1.0], "fill": "#0b0b0d"}` |
| La misma acción en varios planos | Repite `sil` y suma a `in` los segundos del plano anterior; cambia `fill` y `bg` |
| Persona llena de cielo | `"fill": {"type": "foto", "src": "src/via_lactea.mp4", "s": [1.0, 1.14], …}, "glow": "#5b8be0"` |
| Figuras que flotan | `{"scene": "sx_figuras", "mode": "glow", "figs": [{"mate": "src/bailarin_rojo.mp4", "in": 1.0, "speed": .7, "clave": {"canal": "r", "corte": 120, "gana": 3}, "caja": [.36, .28, .66, .9], "x": .5, "y": .5, "h": .5, "rot": 8, "spin": .15}], "light": {…}}` · `"mode": "tinta"` |
| Chispas encima de otra toma | `"deco": [{"type": "luz", "src": "src/chispas_lluvia.mp4", "alpha": .8}]` |
| Palabra que late | `"pulso": [[0, 1.0], [4, 1.1], [9, 1.0]]` |
| Letra chica tecleada | `"label": {"text": "que ya", "size": .06, "x": .5, "y": .3, "type_frames": 8}` |
| Destello en negativo | `"inv": [14, 15], "inv_sat": 0` |
| Renglones que entran de lado | `"slide": {"from": [-.6], "frames": 12}` |
| Boceto, cuadrícula, cono | `edl_b.json`: `sx_boceto` (`pendulo`, `dispositivo`, `calculadora`, `regla`), `sx_cuadricula`, `sx_cono` |
| Etiquetas, frase, falla | `sx_hud` · `sx_frase` (`font` "bold", `color`, `x`, `y`, `sombra`) · `"post": [{"type": "sx_rgb", "start": 0, "dur": 2, "px": 14}]` |

Una toma acepta `in`, `speed`, `s`, `x`, `y`, `rz` (número o `[de, a]`), `flip`, `contraste` con `pivote`, `sat` y `look`. En `build_edl.py`, la función `toma()` calcula `x`, `y` para que el punto que elijas de la toma caiga donde quieras del cuadro, en los dos formatos.

## Receta con tu tema
1. Escribe una frase de 10 a 14 palabras que se pueda leer en voz alta en 12 s. Marca la palabra que duele y la que voltea la idea.
2. Dale a cada palabra una toma que la **demuestre** con un cuerpo: tiene → manos; murieron → alguien que cae; laten → un pecho.
3. Filma con el celular: persona entre la cámara y una ventana, bajando la exposición hasta que quede negra. Si buscas de archivo, pide «silhouette», «backlight», «dancer in the dark».
4. Copia `build_edl.py`; cada fila es un plano y `h(a, b)` es horizontal y vertical.
5. Hoja de cuadros por formato y un solo render: `python3 scripts/kit/proedit.py edl.json salida.mp4`.

**Antes de entregar**: cada palabra se lee en su primer cuadro; nadie identificable nombrado; ningún logotipo; cada dato con su fuente. El video tiene destellos fuertes: avísalo al publicarlo.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos): `edl.json` y `edl_916.json`, más `edl_ailab*` (marca) y `edl_b*` (bocetos).

- En vertical las palabras largas van en dos renglones («ESTRE / LLAS», «MURIE / RON») y las cortas crecen a `fit` .60–.90.
- Cada toma se vuelve a encuadrar con `de`: la persona queda al centro y completa, aunque en 16:9 estuviera a un lado.
- «HOY» va encima de la bailarina en lugar de detrás, porque ella llena el cuadro.
- La frase del cierre sube al aire que queda sobre la cabeza. Etiquetas y frases quedan fuera de los botones de la app.

## Versión con tu marca
`edl_ailab.json` pasa también la noche a brasa, usa Montserrat y cambia las etiquetas. Para la tuya, cambia los tres etalonajes y `FRASE` al inicio de `montar()`.

## Qué cambió en esta versión
- Las fotos fijas de la NASA y el mismo perfil recortado cinco veces salieron: ahora son 12 rodajes de personas a contraluz.
- El relleno en negativo ya no lleva color salvo en «TU»; antes daba celeste encendido sobre rojo en siete palabras.
- `clave` (silueta sacada de la propia toma, sin recortar antes), `sigue`, `contraluz`, `neg_tono`, `neg_piso`, `inv_sat`, figuras con video y la capa `luz`.

**Nivel de paridad**: comparada a ojo, cuadro contra cuadro, con el primer reel. Lo que sigue por debajo: la referencia trae más planos sueltos de 1–3 cuadros, objetos macro y collage de rostros; aquí hay menos imágenes distintas por segundo.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el arranque de la música; después, una silueta sola, sin letra, cuatro golpes. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** Un solo dato sobre el color plano.
   ```json
   {"pieza": "dato", "dur": 42, "valor": 1, "sufijo": "", "texto": "palabra por *golpe*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "siluetas-tipografia-experimental"}
   ```
2. **Pregunta.** Preguntar en voz alta, con la letra que llena el cuadro.
   ```json
   {"pieza": "pregunta", "dur": 42, "texto": "¿Bailas o *cuentas*?", "piel": "siluetas-tipografia-experimental"}
   ```
3. **Puente sin palabra.** Barras de color que cambian de plano al golpe.
   ```json
   {"puente": "", "dur": 10, "piel": "siluetas-tipografia-experimental"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "siluetas-tipografia-experimental", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua siluetas-tipografia-experimental
python3 scripts/kit/bloques.py --combina siluetas-tipografia-experimental
```

- **Pega directo con**: `transicion-rectangulos-revelado`, `recomendacion-dia-n-cartel`, `edit-motivacional-hud-palabras`, `cinematographic-text`, `portal-iris-zoom`.
- **Con puente**: `subtitulo-repartido-en-pantalla`, `motion-tipografia-retro-editorial`, `ojo-pez-texto-curvo`.
- **Evita juntarla con**: `cuaderno-mapa-mental-dibujado`, `comic-edit`, `montaje-collage-papel`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
