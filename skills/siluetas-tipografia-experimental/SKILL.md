---
name: siluetas-tipografia-experimental
description: "Úsala para editar por código un video musical o ensayo experimental de siluetas y palabra gigante: una palabra por golpe rellena con el negativo de lo que tiene detrás, perfil de una persona relleno de foto o color, brazos y figuras luminosas, fondos de foto o video con cámara, negativos de 1–2 cuadros, frase amarilla y etiquetas fijas; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy; MediaPipe solo para recortar material nuevo) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Siluetas y tipografía experimental

Una frase corta contada a golpes: cada palabra llena el cuadro y se pinta con el negativo de lo que tiene detrás. Entre palabra y palabra, siluetas que cambian de relleno y un respiro largo.

Referencias medidas: Instagram `Dfph8HIJt_d` (25.5 s) y `DXB-_QLCAEs` (13.9 s), 16:9 a 30 fps. Mediciones en `references/analisis.md`, todas las claves en `references/escenas.md`, motor en `references/EDL.md`. Solo cubre lo visual.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/siluetas-tipografia-experimental.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`, o con tu propia pista.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-contrib-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). `pip install mediapipe` solo hace falta para recortar a personas de tu propio material. Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Material del ejemplo**: viene completo dentro del paquete (casi todo de la NASA, ver `CREDITS.md`); no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/siluetas_tipo`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu contenido**: copia `build_edl.py` y cambia palabras, fotos y cuadros. Tamaños y duraciones son la receta.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 8` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| La palabra no se lee | El fondo tiene muchos tonos o es gris medio | Baja `contraste` del fondo a .6–.8, o pon `"neg_sat": .35`; con fondo parejo usa 1.2 o más |
| Se ve plano, de plantilla | Fondos de color liso en todos los planos | Usa fotos o video con luz fuerte; el liso, solo para la silueta y el plano alargado |
| La silueta parece una mancha | Foto de tres cuartos o de frente | Usa un perfil de verdad: nariz, labios y barbilla contra el fondo |
| «Falta el archivo de material…» | El EDL nombra un archivo que no está | Pon tu archivo con ese nombre o corrige la ruta (relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/sx/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |

## Cómo se arma (16.5 s, 21 planos)

| Cuadros | Bloque | Qué hace |
|---|---|---|
| 0–21 | Portada en tres golpes | Perfil relleno de nebulosa sobre crema, el mismo perfil en blanco sobre negro y luego negro sobre el Sol; crece sin cambiar de lugar |
| 22–94 | Una palabra por golpe | «TU · SANGRE · TIENE · HIERRO», 11–24 cuadros cada una, con negativo de 2 cuadros a la mitad |
| 95–134 | Dos renglones alargados | Se deslizan desde lados opuestos detrás de la silueta roja |
| 135–172 | «DE ESTRELLAS» | El fondo cambia tres veces debajo de la misma palabra |
| 173–207 | Figuras luminosas | Flotan sobre negro y pasan a tinta sobre blanco |
| 208–266 | «QUE YA MURIERON» | Destello blanco y explosión en video debajo de la palabra |
| 267–344 | Respiro | Plano largo, una figura negra que cruza y la frase amarilla |
| 345–412 | «HOY LATEN EN TI» | La palabra late: crece y regresa |
| 413–494 | Cierre | El perfil relleno, con su contorno en eco, se va a negro |

## Reglas

1. **Corte seco siempre**, a 30 fps. Palabras de 9 a 24 cuadros; la palabra clave, hasta 44.
2. **La letra es el negativo del fondo** (`fg_neg` 1.7): fondo naranja, letra azul; fondo negro, letra blanca. Así se lee y se siente parte de la imagen.
3. **Tamaño por número de letras** (`fit`, fracción del ancho): 2 letras .30–.38, 3 letras .45–.50, 5–6 letras .72–.86, 8–9 letras .95.
4. **Un fondo con una sola idea y mucho contraste**: el Sol, sangre, una explosión, un eclipse. Siempre con cámara (`s` de 1.0 a 1.2).
5. **Negativo de 1–2 cuadros** a la mitad o al final de la palabra (`inv`); no en todas. Falla de color de 2–3 cuadros en dos o tres momentos.
6. **La silueta no cambia de lugar mientras cambia de relleno**; ocupa de .72 a 1.0 del alto y tapa una parte de la palabra, nunca más de un tercio de las letras.
7. **Un respiro largo** (2–3 s) después de la palabra clave, con frase chica amarilla.
8. **Etiquetas fijas en las esquinas** todo el video; pasan a negro solas sobre fondo claro.

## Técnica → cómo se pide

| Técnica | EDL |
|---|---|
| Palabra en negativo sobre foto o video | `"text": "SANGRE", "fit": .86, "fg_neg": 1.7, "bg": {"type": "foto", "src": "src/globulos.jpg", "s": [1.0, 1.2], "contraste": 1.3}` |
| Fondos que se relevan bajo la palabra | `"bg": [toma1, toma2, toma3], "bg_hold": 11` |
| Palabra que late | `"pulso": [[0, 1.0], [4, 1.13], [9, 1.0]]` |
| Perfil con foto adentro | `"sil": {"matte": "src/perfil.png", "fino": true, "h": [1.0, 1.05], "x": [.47, .47], "ancla": [.62, 1.0], "fill": {"type": "foto", …}}` |
| Contorno en eco | `"eco": {"n": 4, "dx": -.035, "s": .05, "linea": true, "fill": "#6f8cff", "alpha": .5}` dentro de `sil` |
| Silueta con degradado, resplandor o relleno que cambia | `"fill": {"type": "grad_sil", "stops": […]}` · `"glow": "#ffffff"` · `"fill": […], "cada": 4` |
| Brazos o figuras propias | `"deco_back": [{"type": "figs", "fill": "#fff", "glow": "#fff", "figs": [{"mate": "src/brazo.png", "x": .115, "y": .42, "h": .42, "rot": -14, "dx": .0035}]}]` |
| Figuras luminosas o de tinta | `{"scene": "sx_figuras", "mode": "glow", "figs": […], "light": {…}}` · `"mode": "tinta"` |
| Renglones que entran de lados opuestos (en 16:9, uno solo) | `"text": ["NACIÓ", "DENTRO"], "slide": {"from": [.7, -.9], "frames": 13}` |
| Letra con textura, degradado, contorno o por diferencia | `"fg": {"type": "tex", "kind": "hielo"}` · `"fg": {"type": "grad", …}` · `"outline": .007` · `"fg_diff": true` |
| Boceto, cuadrícula, cono | `edl_b.json`: `sx_boceto` (`pendulo`, `dispositivo`, `calculadora`, `regla`), `sx_cuadricula`, `sx_cono` (con `mate` propio) |
| Etiquetas, frase, cierre | gráficos `sx_hud` · `sx_frase` · `sx_fade` |
| Falla y barrido | `"post": [{"type": "sx_rgb", "start": 0, "dur": 2, "px": 16}]` · `sx_smear` |

Una toma acepta `s`, `x`, `y`, `rz` (número o `[de, a]`), `flip`, `contraste`, `pivote`, `sat`, `look`, `in`, `speed` y `"curva": "sale"`.

## Receta con tu tema
1. Escribe una frase de 10 a 14 palabras que se pueda leer en voz alta en 12 s. Marca la palabra que duele y la que voltea la idea.
2. Dale a cada palabra una imagen que la **demuestre**: si dice sangre, sangre. Dos o tres pueden ser video.
3. Haz tu silueta con una foto de perfil: `python3 scripts/kit/mate_foto.py perfil.jpg src/perfil.png --ver revision.jpg`. Objetos y brazos, con `--objeto`.
4. Copia `build_edl.py`; cada fila es un plano y `h(a, b)` es horizontal y vertical.
5. Hoja de cuadros por formato y un solo render: `python3 scripts/kit/proedit.py edl.json salida.mp4`.

**Antes de entregar**: cada palabra se lee en su primer cuadro; nadie identificable ni nombrado; ningún logotipo; cada dato con su fuente. El video tiene destellos fuertes: avísalo al publicarlo.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos): `edl.json` y `edl_916.json`, más `edl_ailab*` (marca) y `edl_b*` (bocetos).

- En vertical las palabras largas van en dos renglones («ESTRE / LLAS») y las cortas crecen a `fit` .70–.90.
- La silueta queda abajo, con la cabeza a media altura, y la palabra alargada pasa encima de ella en lugar de cruzarla.
- Los brazos entran en diagonal, desde arriba y desde abajo.
- Etiquetas y frase quedan fuera de la zona de botones de la app.

## Versión con tu marca
`edl_ailab.json` pasa todas las tomas por una rampa negro, naranja y blanco (`look` con `stops`), usa Montserrat y cambia las etiquetas. Para la tuya, cambia los colores y `LOOK` al inicio de `montar()`.

## Qué cambió en esta versión
- Ejemplo nuevo: fotos y video de la NASA en lugar de texturas por código, y una idea que se entiende sin audio.
- `fg_neg`, el relleno en negativo reforzado que define a la referencia; antes la letra iba lisa o con textura.
- Fondos con cámara y contraste, fondos que se relevan, palabra que late, silueta con foto adentro y contorno en eco.
- Figuras y brazos con mate propio en lugar de muñecos por código. Todo el material viene en el paquete.

**Nivel de paridad**: comparada a ojo, cuadro contra cuadro, con el primer reel. Lo que sigue por debajo: la referencia filma a una sola persona que gira y actúa, y aquí la silueta es fija con cámara; también trae más planos sueltos de 1–3 cuadros y más variedad de escenas.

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
