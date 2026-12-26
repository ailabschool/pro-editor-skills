---
name: vhs-filtros-analogicos
description: Úsala para poner por código looks analógicos (tele de tubo, cinta VHS, monitor ámbar, trama de puntos, glitch en los cortes, grano, fugas de luz) a un video ya montado, vertical u horizontal, con los 69 filtros de VHS Productions (Dmitry Kurash, MIT); trae 10 looks de Ai Lab School. Necesita Node 22, ffmpeg y Chrome o Edge.
---

# Filtros analógicos sobre el máster

![El ejemplo «El vecino del 4» en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**El ejemplo**: «El vecino del 4» (17 s, `scripts/examples/vhs_vecino`). La cámara del pasillo lo ve salir todas las noches, el noticiero sospecha, él lo ve y apaga la tele; una cinta casera cuenta la verdad: iba a clase de dibujo. **Cada look es un punto de vista**, y por eso se puede cambiar cuatro veces en 17 segundos sin que parezca un muestrario:

| Quién mira | Look | Segundos |
|---|---|---|
| Cámara de seguridad: casi sin color, líneas hondas, 8 imágenes por segundo | `#B11+A08+E04+D09+C03` | 0 a 4.3 |
| Noticiero: tele a color con cinta ligera | `#A13+E01+D09+C08` | 4.3 a 8.3 |
| Lo que de verdad pasa: solo grano, sin tubo | `#C08` | 8.3 a 10.6 y 14.7 al final |
| Cinta casera: cinta gastada, tibia, con fuga de luz | `#A13+E02+D10+C08+C10` | 10.6 a 14.7 |

![Los 10 looks de Ai Lab School sobre la misma cara](looks.jpg)

Motor: [VHS Productions](https://github.com/dmitrykurash/vhs-productions), de Dmitry Kurash, licencia MIT; es el mismo de https://www.vhs.productions. Créditos y aviso de licencia en `CREDITS.md`. Esta skill lo corre en un Chrome sin ventana, sin abrir el editor, y agrega lo que al editor le falta para un video ya montado:

| Editor del sitio | `scripts/vhs_filtros.mjs` |
|---|---|
| Recorta cerca de 19 % de cada video subido (corta textos) | Cuadro completo |
| El glitch va en un ciclo contra videos de muestra | El glitch cae en los cortes reales del video, entre las dos tomas |
| Una fuga de luz cada segundo | Solo en los instantes que se piden |
| Un look para todo el video | Un look por tramo, con transición entre looks |
| 30 fps, máximo 120 s | Los fps del original, sin límite de duración, audio intacto |

## Antes de usarla: para que te salga igual

1. Necesitas **Node 22 o más nuevo**, **ffmpeg** y **ffprobe** en la ruta, **git** y **Chrome o Edge** instalado. Si Chrome no está en su carpeta de siempre, pasa `--chrome <ruta>`.
2. La primera vez el script clona el motor en `~/vhs-productions`, corre `npm install` y prepara texturas. Tarda un par de minutos y necesita internet. Para usar otra carpeta: `--repo <carpeta>` o la variable `VHS_REPO`.
3. Comprueba que todo quedó con una hoja de un cuadro. Debe terminar en «listo» y la imagen debe parecerse a la primera casilla de `looks.jpg`:

```bash
node scripts/vhs_filtros.mjs tu_video.mp4 prueba.jpg --look als-gancho --hoja 1 --cortes no --fugas no
```

4. Es un proceso lento: revisa la tabla de velocidad en «Avisos» antes de prometer tiempos.
5. Uso de empresa: el motor instala Remotion, que tiene licencia propia. Lee `CREDITS.md`.

Probado en Linux (2 núcleos, sin tarjeta gráfica) con video 9:16 de 1080×1920 a 24 fps y 16:9 de 640×360. En Windows y Mac no se ha probado.

## Uso

```bash
node scripts/vhs_filtros.mjs --lista                                                    # looks guardados
node scripts/vhs_filtros.mjs v.mp4 hoja.jpg --look als-gancho,als-cuerpo --hoja 1.2,8.2  # una fila por look, para elegir
node scripts/vhs_filtros.mjs v.mp4 previa.mp4 --plan plan.json --previa                 # 360p
node scripts/vhs_filtros.mjs v.mp4 final.mp4 --plan plan.json                           # tamaño original
node scripts/vhs_filtros.mjs v.mp4 final.mp4 --look "#A13+C08?A13.track=0.2"            # dirección suelta del sitio
node scripts/vhs_filtros.mjs ref.mp4 --sitio "#A08+...?footage=m-eye" --cuadros 90      # réplica de un enlace con su muestra
```

Opciones: `--cortes 1.8,3.2 | auto | auto:0.4 | no` · `--fugas 3.2,8.7 | no | segundo` (sin la opción, una por segundo, como el sitio) · `--luz 1.25` · `--mira x,y` (0 a 1, a dónde apunta la cámara al acercarse; solo con un look que se acerca, como `als-pixel`: en los demás corre la imagen y deja una banda negra) · `--desde`, `--hasta` · `--ancho` · `--crf` · `--hilos` · `--margen 1` (el recorte del sitio).

`plan.json` (lo que ningún tramo cubre queda limpio; hay uno completo en `scripts/plan-ejemplo.json`):

```json
{ "tramos": [
    { "de": 0,   "a": 1.8, "look": "als-gancho" },
    { "de": 1.8, "a": 7.5, "look": "als-cuerpo" },
    { "de": 7.5, "a": 8.7, "look": "als-pixel", "mira": [0.54, 0.55] } ],
  "cortes": [1.8, 3.2, 7.5], "fugas": [1.8] }
```

`look` acepta un nombre de `scripts/looks.json` o una dirección `#...` copiada del sitio. Si el video salió de Pro Editor, saca los cortes del EDL (suma de `dur` de cada plano entre `fps`): el detector automático confunde destellos y texto que entra.

## Looks de Ai Lab School

Hechos para video de tecnología e IA con títulos en Montserrat: textura baja, texto legible, y el único color que agregan es el naranja de la marca (fuga de luz, monitor ámbar, trama naranja). Ninguno mete verde ni morado.

| Look | Para qué |
|---|---|
| `als-gancho` | Primeros segundos y frases-tesis. Tele a color fina vista de lejos, cinta ligera, glitch en los cortes y fuga naranja |
| `als-cuerpo` | Tramos largos con subtítulos. Franjas finas de monitor y grano bajo, sin banda de cinta ni rayones |
| `als-cine` | Material real, entrevistas, producto. Sin tele ni cinta: grano fino, viñeta suave y fuga naranja; conserva la nitidez |
| `als-terminal` | Código, datos, historia de la IA. Monitor ámbar con corte de estática |
| `als-trama` | Golpe de 0.5 a 2 s en la cifra o el dato duro. Trama de puntos naranja de computadora antigua |
| `als-error` | Golpe de 0.5 a 1.5 s en el problema, el error o el giro. La señal se rompe en bloques; el texto no se lee mientras dura |
| `als-pixel` | Acercamiento a los puntos de la pantalla: una cara, una interfaz, una palabra. De 1 a 2 s, siempre con `mira` |
| `als-archivo` | El antes, material histórico, citas. Sin color, con grano y corte de cinta. Texto en blanco |
| `als-capitulo` | Cambio de bloque: la pantalla se apaga y enciende en la toma nueva |
| `als-movimiento` | B-roll con movimiento. Lo que se mueve sale en naranja y azul. Va solo, sin otros filtros |

Para crear un look propio: arma la dirección en el editor (`npm start` en la carpeta del motor), cópiala de la barra y agrégala a `scripts/looks.json` con su `uso` y su `luz`.

## Repetir el ejemplo

```bash
python3 scripts/kit/material.py scripts/examples/vhs_vecino                        # baja los clips (Coverr y Mixkit, uso comercial)
cd scripts/examples/vhs_vecino && python3 build_edl.py                              # edl_169/916.json y plan_169/916.json
python3 ../../kit/proedit.py edl_169.json limpio.mp4                                # el máster, todavía limpio
node ../../vhs_filtros.mjs limpio.mp4 vecino.mp4 --plan plan_169.json               # los looks, con las transiciones en los cortes
```

En el repo, `scripts/kit` es `kit/`, `scripts/examples` es `examples/` y el script está en `skills/vhs-filtros-analogicos/scripts/vhs_filtros.mjs`. Python necesita OpenCV, NumPy y Pillow. La letra de cámara y de videograbadora, la conductora sobre croma y el cintillo van en el máster (`kit/fx/vh_pantallas.py`: `vh_toma`, `vh_noticia`, `vh_par`, `vh_osd`, `vh_cintillo`), así la cinta los ensucia igual que a la imagen.

## Los 69 filtros

`scripts/catalogo.json` trae los 69 con 114 versiones: nombre en español, qué hace, dirección, luz y punto de mira. Léelo antes de proponer looks y ofrece opciones de todos los grupos, no solo VHS. Para verlos sobre un video:

```bash
node scripts/vhs_filtros.mjs v.mp4 carpeta --catalogo scripts/catalogo.json --desde 5 --hasta 7 --cortes 6
```

Escribe un mp4 y un jpg por versión, y si se corta sigue donde se quedó.

## Cómo está armado un look

Una dirección es `#<id>+<id>?<id>.<ajuste>=<valor>`; solo se escriben los ajustes distintos al defecto. Orden físico: señal → cinta → tubo → corte → película → luz. Ejemplo con la receta más cargada, todo en sus valores de fábrica: `#A08+A13+E03+D04+C08+C09+C10`.

| Capa | Qué hace | Valor | Ajuste que más cambia |
|---|---|---|---|
| A08 Snow | Ruido nuevo en cada cuadro, sumado a la señal antes del tubo | 0.3 | `snow`: arriba de 0.15 ensucia caras |
| A13 VHS tape | Mueve cada línea en horizontal, color más tosco y corrido, negros fríos levantados, banda rota que sube | cinta 0.9, seguimiento 0.35 | `track`: es la banda que rompe el texto; 0 en tramos con subtítulos |
| E01, E02, E03 | Dibuja la imagen con celdas rojas, verdes y azules; `closer` acerca la cámara al vidrio | closer 0.6, depth 1 | `closer`: 0 se lee todo, 0.18 cara reconocible, 0.6 solo puntos |
| D04 Glitch | 10 cuadros, 4 antes del corte y 6 después. Bandas y bloques que pasan a la otra toma | amount 1 | `slow` lo alarga |
| C08 Grain, dust | Grano cada 2 cuadros, polvo, hoja de rayones, viñeta, parpadeo | grano 1, viñeta 0.55 | `vignette`: oscurece mucho en vertical |
| C09 Rough wear | Rayones claros y oscuros, líneas verticales | 0.9 | arriba de 0.6 compite con el texto |
| C10 Light leak | Mancha blanca → amarilla → naranja → roja desde un borde, dura 6 cuadros | 0.8 | Máximo 2 o 3 por video, sobre un corte |

Por qué se siente real: las fallas pasan **antes** del tubo (los puntos brillan sobre la imagen ya dañada) y la suciedad de película va **después**. Si se invierte, parece plantilla. Los filtros que imitan la misma pieza no se suman: gana el último (dos tubos, dos cámaras).

## Reglas

0. Antes de elegir un look decide **quién está grabando**. Si no hay respuesta, ese tramo va limpio. Los tramos con efecto necesitan un tramo limpio al lado para que se noten.

1. El filtro va sobre el máster, después del montaje. Los títulos grandes pueden ir ya quemados: reciben el brillo del tubo. Los subtítulos chicos van **después** del filtro (con `subtitulo-repartido-en-pantalla`, `subtitulo-palabra-detras` u otra skill de subtítulo), o el tramo usa `als-cuerpo` o `als-cine`, que no los rompen.
2. No pongas el mismo look de principio a fin. Fuerte en gancho y giros, `als-cuerpo` o `als-cine` en lo demás.
3. No todos los cortes llevan glitch: con cortes cada segundo, deja 1 de cada 3 o 4 en la lista `cortes`.
4. El look oscurece, pero el tubo quema los blancos: para una toma clara (papel, pared, cielo) baja el máster a 85 % antes del filtro. Los looks traen su `luz`; si el metraje ya es oscuro, súbela de 0.2 en 0.2.
5. Nunca una fuga encima de la palabra clave: entra en el corte y se va en 6 cuadros.
6. Hoja a 720 de ancho para juzgar: a 360 los puntos del tubo se ven distintos que en el final.
7. Esta skill no toca el audio. Cada glitch o fuga pide su sonido: `diseno-sonoro-por-cortes`.
8. Previa a 360 primero; tamaño completo con visto bueno. Al final, `revision-y-exportacion-final`.
9. El logo y el cierre de marca van limpios: deja ese tramo fuera del plan.

## Avisos

- Velocidad medida en la nube (2 núcleos, sin tarjeta gráfica): 0.4 a 0.46 s por cuadro a 360×640 y 1.1 s a 720×1280 y 1080×1920; un minuto a 30 fps en 1080 son unos 33 min. Con tarjeta gráfica debería bajar; sin medir.
- En Linux el script abre Chrome con `--no-sandbox` y solo carga una página local (`127.0.0.1`).
- El grano pesa: con `--crf 17` (defecto) salen unos 60 Mb/s a 720. Para redes, `--crf 22` a 24.
- El motor dibuja dentro de un tubo de baja resolución: la imagen siempre sale más suave que el original. `als-cine` no usa tubo.
- El reloj de los filtros es de 30 por segundo; con videos de 24 o 60 fps se ajusta solo.
- Glitch entre un tramo con look y uno limpio: no hay (corte seco).
- Particularidades de algunos filtros:
  - F01, F04, F05 y F06 leen el video directo: van solos (o primero, y solo con otros de película después). F06 trae su propia imagen, no usa el video.
  - B12 y B14 son tomas armadas por el motor: `luz` y `mira` no les hacen efecto, y B12 es el más lento (varios segundos por cuadro sin tarjeta gráfica).
  - E07 mete el video en la foto de un lugar (`place=wall|shop|arcade|scope|dash`); cada pantalla es 4:3 y muestra el centro del video. `luz` 1.4 a 1.7; con `mira` se mueve la cámara a los lados.
  - Los de película solos (B01 a B06, C01, C02, C06 a C10, F03) van directo sobre el video, sin tubo debajo, y conservan mejor la nitidez.
- Primero los filtros de señal (A, D, E), luego los de película (B03, C08, C09, C10); si van al revés, el motor los reacomoda y avisa.
- Otras transiciones: D05 rodada, D07 apagar y encender, D09 estática, D10 corte de cinta; basta cambiar el id en la dirección. Catálogo completo del motor: `docs/filters.json` en su repositorio.
