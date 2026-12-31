---
name: cuaderno-mapa-mental-dibujado
description: Úsala para editar por código un reel cálido de escritorio y cuaderno (16:9 o 9:16), con frase serif muy espaciada palabra por palabra detrás del lápiz, mapa mental manuscrito que crece en fotos fijas con tachados, dibujo rápido, ojo que se abre y hoja hecha bola que revela un dibujo y una palabra final. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Cuaderno + mapa mental dibujado

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (`tachadas` y `garabatos` no hacen nada). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Estilo medido cuadro por cuadro en un reel de referencia (11.4 s, 1916×1078, 30 fps, 342 cuadros) y rehecho completo con
los mismos tiempos. Solo visual. Sirve para piezas de «¿qué quieres ser / aprender?»: una pregunta, una lluvia de opciones
escritas a mano que se van tachando y una sola palabra como respuesta.

**La idea**: todo son cortes secos. Nada se anima con suavidad: las palabras del gancho cambian por corte, el mapa crece
como stop-motion de fotos (cada foto trae una palabra más y otro encuadre) y la respuesta final aparece y desaparece por
corte. La calidez viene de una sola luz rasante naranja sobre papel con grano.

**Qué trae el ejemplo:** «¿Qué vas a aprender este año con tus manos?», 11.4 s. Todo lo que tiene manos o cara está **filmado**: la mano que escribe,
la que dibuja vista desde arriba y el ojo que se abre. La respuesta («dibujar») ya estaba escrita al centro del mapa y es la única que nadie tacha.
Una mano dibujada por código se nota al primer vistazo: si no tienes toma, graba la tuya con el celular desde arriba.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: el dibujo viene en `src/`; las tres tomas (Coverr y Mixkit, gratis pero no repartibles sueltas) se bajan y cortan con `python3 scripts/kit/material.py scripts/examples/cuaderno_mapa`.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/cuaderno_mapa`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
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

- `scripts/kit/proedit.py` + `scripts/kit/fx/cm_cuaderno_mapa.py`: motor y plugin (5 escenas + 1 gráfico).
- `scripts/examples/cuaderno_mapa/`: `build_edl.py` (reel completo, 342 cuadros), `src/` (material de dominio público), `CREDITS.md`.
- `references/analisis.md` (mediciones y paridad), `references/escenas.md` (ficha por técnica), `references/EDL.md` (motor).

## Reglas medidas

| Regla | Valor |
|---|---|
| Formato | 16:9 el original (también 9:16: ver «Formatos»), 30 fps, cortes secos en todo el video |
| Gancho | 69 cuadros; 3 sin texto; palabras de 9, 6, 6, 12, 5, 5 y 23 cuadros (la última se queda) |
| Texto del gancho | serif de alto contraste en MAYÚSCULAS, blanco #ffffff, sin sombra; alto de mayúscula 0.186 del alto; centro (0.497, 0.473) |
| Tracking | 0.29–0.54 em en palabras cortas, ~0 en las que ya son anchas; tope de ancho 0.847 (si no cabe se encoge entera) |
| Capas | la palabra va delante de la mano y **detrás de la pluma**; así se lee completa y se siente metida en la toma |
| Mapa | 17 fotos fijas de 6, 6, 9, 6, 5, 7, 7, 5, 9, 6, 6, 6, 9, 6, 6, 8, 5 cuadros; una palabra nueva por foto |
| Encuadre del mapa | palabra nueva al centro; alto de mayúscula ≈ 0.065 del alto; giro ±8°; las 3 últimas abren el plano |
| Tachados | empiezan en la foto 12; 1–2 rayas; garabato encima en las 2 últimas |
| Papel y luz | papel #c9a088 con grano en relieve; luz desde arriba-izquierda: claro #f0d0b0, oscuro #5a3c34 |
| Dibujo rápido | 40 cuadros; toma cenital real acelerada 6 veces |
| Ojo | 19 cuadros de un ojo filmado que se abre solo |
| Hoja arrugada | bola en 22 cuadros, sale en 24–50 con barrido |
| Palabra final | #d9a63a (ocre), alto 0.187, centro (0.50, 0.476); entra en el cuadro 51 del plano, dura 21, corte de salida; 30 cuadros de imagen sola |

## Técnicas → escena / EDL

| Técnica | Escena | Claves |
|---|---|---|
| Frase espaciada entre capas | `cm_gancho` | `placa`, `tinte`, `palabras [[cuadro, "TXT", tracking?]]`, `texto`, `frente {"tipo": "mano", "tono": [h0, h1], "piel": null o [Cr, brillo mín., brillo máx.], "zona", "min"}` (`tono` = color de la pluma en OpenCV; con `piel` también la mano tapa) |
| Mapa mental en fotos | `cm_hoja` + raíz `cm_mapa` | `hasta`, `tachadas`, `garabatos`, `vista {x, y, ancho, rz}`, `luz` |
| Línea y palabra que se dibujan solas (variante) | `cm_hoja` | `traza [f0, f1]`, `vista_a` |
| Dibujo en cámara rápida | `cm_dibujo` | `avance`, `quad`, `seed` |
| Ojo que se abre | `cm_ojo` | `placa`, `ojo {cx, cy, rx, ry, piel}`, `abre`, `abre_n`, `sombra_izq` |
| Hoja que se hace bola | `cm_arrugado` | `dibujo`, `arruga`, `sale`, `tachadas`, `garabatos` |
| Palabra final | gráfico `cm_palabra` | `t`, `start`, `dur`, `alto`, `tracking`, `color`, `over_finish` |

Trampa del motor: en una escena de plugin la clave `cam` la usa el motor (mueve el cuadro ya dibujado). Por eso aquí el
encuadre del mapa se llama `vista` y la toma de fondo va dentro de `placa`. Pon siempre `"look": "none"`.

## Receta

1. Escribe la pregunta en 6–7 golpes de 1–2 palabras cortas (≤ 9 letras) y la respuesta en UNA palabra.
2. Lista 12–17 opciones para el mapa y colócalas en `N` (x, y en fracción del papel, separadas ≥ 0.15) y sus uniones en `L`.
3. Copia `scripts/examples/cuaderno_mapa/build_edl.py`, cambia textos, `TACH`/`GARAB` y el material de `src/`.
   Para tu propia toma de escritorio ajusta `frente.zona` al objeto que debe tapar el texto (o usa solo `lapiz`).
4. `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 50 a.png` (prueba 6, 50, 84, 178, 200, 231, 262, 300).
5. Render: `nice python3 ../../kit/proedit.py edl.json salida.mp4`. Vertical: `python3 build_edl.py --formato 9:16` (ver «Formatos: 16:9 y 9:16»).

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/cuaderno-mapa-mental-dibujado.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El original es 16:9 (1920×1080) y ese camino no cambia. Vertical: `"w": 1080, "h": 1920` (o `"formato": "9:16"`) en el
EDL, o `python3 build_edl.py [--ailab|--traza] --formato 9:16` (escribe `edl_916.json`, `edl_ailab_916.json`,
`edl_traza_916.json`; sin argumento o con `--formato 16:9` sale el nativo).

Qué hace el plugin solo en 9:16 (y 1:1):
- **Frase serif**: `texto.alto` ya no se multiplica por el alto del cuadro sino por el lado corto (0.186 → 201 px de
  mayúscula, igual que en 16:9) y la palabra se encoge entera si pasa de `ancho_max` × ancho. No hace falta bajar `alto`.
- **Lápiz, pestañas, desenfoques**: se miden contra un 16:9 con el mismo lado corto (no se achatan ni engordan).
- **Placa del gancho y del ojo**: el motor la recorta al centro cubriendo el alto; la `zona` de la máscara y la elipse del
  ojo (`cx, cy, rx, ry`, dadas en fracciones del 16:9) se recolocan solas sobre ese recorte. El ojo sale más cerrado
  de encuadre (macro): si el ojo de tu foto no está cerca del centro, recorta la foto antes.
- **Mapa mental**: `vista.ancho` sigue siendo la fracción del papel que cabe a lo ancho, así la letra ocupa la misma
  fracción del ancho; arriba y abajo se ve más papel y mesa. La hoja que se arruga llena el alto del cuaderno.
- **Cuaderno final**: el cuaderno queda vertical y lleva su propio dibujo (`manos_cma_2009_120_v.jpg`): las dos manos apiladas con un hueco al centro donde cae la palabra.
- **Tomas**: en vertical cada una se encuadra aparte (`placa.cam.x`): la pluma, la mano que dibuja y el iris van al centro.

Qué cambia el ejemplo 9:16: `texto` con `tracking` 0.24 (0.14 en la versión AI Lab), `ancho_max` 0.86, y 0.44; palabra
final con `alto` 0.13, `tracking` 0.14, `ancho_max` 0.86; CTA en y 0.73 (dentro del área segura de Reels) con `alto` 0.03.

## QA

- Cada palabra del gancho se lee completa: lo que tapa el objeto de adelante es menos de una letra.
- En cada foto del mapa la palabra nueva está entera dentro del cuadro y ninguna línea cruza una palabra.
- Las palabras tachadas siguen siendo legibles bajo la raya (salvo las de garabato).
- La palabra final entra y sale por corte y el último segundo queda sin texto.
- Sin fundidos, zooms ni deslizamientos añadidos.

## Versión AI Lab School

`python3 build_edl.py --ailab`: Montserrat ExtraBold en el gancho (tracking 0.22, alto 0.15), lápiz y palabra final en
naranja #ff7a1a sobre papel y negro, blanco para el resto. Título en pantalla solo en el gancho; el mapa va sin rótulos
extra y sin zooms repetidos (cada foto es fija). Cierre: «COMENTA «MAPA» Y SÍGUENOS» en Montserrat Bold blanco abajo
(y 0.90) durante el último segundo, después de que sale la palabra final.

## Límites conocidos

- Las manos reales del original (gancho con lápiz girando, manos que arrugan la hoja) no se generan: usa tomas propias o de
  dominio público como `placa`, o acepta el lápiz y la bola por código.
- El párpado por código es plano; con un clip real de un ojo abriéndose usa un plano normal del motor.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el escritorio desde arriba; después, la mano que sigue dibujando, sin letra encima. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Definición.** Del mapa sale una definición.
   ```json
   {"pieza": "definicion", "dur": 96, "palabra": "criterio", "clase": "sustantivo", "texto": "Saber qué *no* hacer aunque se pueda.", "piel": "cuaderno-mapa-mental-dibujado"}
   ```
2. **Lista.** Las ramas del mapa, en limpio.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "Tres *ramas*", "puntos": ["Lo que sé", "Lo que creo", "Lo que falta"], "piel": "cuaderno-mapa-mental-dibujado"}
   ```
3. **Tarjeta.** La hoja pegada en el cuaderno.
   ```json
   {"pieza": "tarjeta", "dur": 76, "imagen": "src/tu-foto.jpg", "titulo": "Primera *hoja*", "pie": "Llena de tachones, como debe ser.", "piel": "cuaderno-mapa-mental-dibujado"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "cuaderno-mapa-mental-dibujado", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua cuaderno-mapa-mental-dibujado
python3 scripts/kit/bloques.py --combina cuaderno-mapa-mental-dibujado
```

- **Pega directo con**: `animacion-papel-rojo-negro`, `tinta-particulas-tipografia`, `montaje-collage-papel`, `documental-filosofia-grabado`, `ensayo-visual-objetos-tipografia`.
- **Con puente**: `comic-edit`, `montaje-documental-archivo-tipografico`, `video-ensayo-perfil-biografico`.
- **Evita juntarla con**: `montaje-relleno-fractal`, `recomendacion-dia-n-cartel`, `glitch-onirico-terminal`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
