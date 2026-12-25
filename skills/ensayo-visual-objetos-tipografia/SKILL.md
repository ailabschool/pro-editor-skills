---
name: ensayo-visual-objetos-tipografia
description: Úsala para editar por código un video-ensayo a 12 fps (5:4, 16:9 o 9:16) de objetos dibujados sobre gris claro y negro (celular, rollo, cámara instantánea) con tipografía enorme apretada, texto detrás del objeto, texto blanco con resplandor, luces de color, contadores, pausa gigante, estela de fotos y brazo en puntos. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Ensayo visual de objetos + tipografía

Estilo del reel de referencia DUpVZZSDI-L (39.2 s, 1348×1080, 12 fps): un ensayo sin persona a cuadro. Un **objeto** por idea
(celular, rollo, cámara instantánea) sobre fondo liso, y la frase se escribe **palabra por palabra** con una grotesca muy apretada.
Alterna tramos claros (gris `#f0f0f0`) y negros (`#101010`). Solo lo visual; la voz y la música van aparte.

Los objetos se dibujan por código con `scripts/kit/fx/vo_objetos_tipo.py`; **las fotos son de verdad**: en las instantáneas, en el
visor del celular, en los negativos del rollo y en la estela. El ejemplo, **«La foto que falta»** (20.1 s), cuenta que quien toma las fotos
nunca sale en ellas. Mediciones completas en `references/analisis.md` y fichas en `references/escenas.md`.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: son 7 fotos fijas sacadas de clips de Mixkit que no se pueden repartir sueltas; tráelas una vez con `python3 scripts/kit/material.py scripts/examples/objetos_tipo` (necesita internet), o pon las tuyas con esos nombres.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/objetos_tipo`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Reglas medidas (no negociables)

| Regla | Valor |
|---|---|
| Cadencia | **12 fps reales** (`"fps": 12`). 452 de 470 cuadros son distintos: no es 24 fps con cuadros repetidos. Los movimientos duran 2–8 cuadros y **no se interpolan suave**: una pose por cuadro. |
| Formato | 1348×1080 (5:4) el original; también 16:9 y 9:16 (ver «Formatos: 16:9 y 9:16»). |
| Fondos | claro `#f0f0f0`–`#f1f1f1` · degradado gris `#cfccd0` → `#b2b1b4` (más claro a la derecha) · negro `#101010` · negro con foco `#2c2c2e` al centro |
| Tipografía | Inter Tight (OFL). Titular negro peso 900; lectura peso 400–500; cursiva de la **misma familia** en negrita para 1 palabra (o 2–3 seguidas) por frase |
| Tracking / interlineado | −0.06 a −0.08 em; interlineado 0.82 em (titular enorme), 0.9–1.0 (lectura). Espacio entre palabras 0.2 em |
| Tamaños (alto de fuente / alto del cuadro) | gris detrás 0.28 · titular negro 0.215 · contador 0.25 · texto arriba‑izq. sobre claro 0.16 · grande abajo‑der. 0.115 · con brillo sobre objeto 0.075 · cierre 0.062 · chico centrado 0.058 · chico arriba‑izq. 0.05 · mono 0.05 · «+$0.25» 0.047 · a máquina 0.034 |
| Ritmo del texto | 1 palabra cada 1–3 cuadros (4–12 palabras/s). Después de la última palabra, 1–1.5 s quieto para leer |
| Entrada de palabra | aparece 0.22 em abajo al 80 % y se asienta en 2 cuadros (`enter: "caer"`); en negro chico: gris → blanco en 4 cuadros (`"fade"`) |
| Salida | las palabras se quitan en orden de lectura, una por cuadro, o todo baja a 30–35 % en 4–8 cuadros |
| Resplandor | solo en texto blanco sobre negro: radio 0.03–0.085 H, fuerte al entrar y se apaga en 6–9 cuadros (queda 0–40 %) |
| Cortes | secos. Excepciones: empuje al objeto (7 cuadros, escala ×1.2 → ×17), cortina vertical de 2 cuadros, destello de 1 cuadro, pausa (congelado al 11 % + ícono) |
| Acabado | casi limpio: grano σ 0.2–1.6, suavizado leve; franja roja/azul de 1 px opcional (`franja: 1`, apagada por defecto). Sin viñeta ni bloom global |
| Plano más largo | 24 cuadros (2 s) quietos: la pausa. Úsala una vez |

## Técnicas → escena del plugin

| Técnica | Escena (`"scene"`) | Claves principales |
|---|---|---|
| Objeto que gira + texto gris enorme **detrás** + anillo de luz + empuje al botón | `vo_celular` | `foto` (lo que ve el visor), `textos[].capa: "detras"`, `tap`, `push`, `acento` |
| Luz de color que barre desde un punto (estrobo por cuadro) | `vo_luz` | `luces` (recetas), `paleta` |
| Contador con resplandor, símbolo que cicla, pelota | `vo_contador` | `simbolos`, `cifra`, `pelota` |
| Titular negro enorme + objeto chico / texto con cursiva / cierre / asterisco | `vo_titular` | `bg`, `obj`, `textos`, `dim`, `piso` |
| Rollo que cae, texto a máquina con bloques, «+$0.25», **pausa gigante** | `vo_rollo` | `fotos` (fotogramas en negativo), `maquina`, `mas`, `pausa`, `desliza` |
| Fotos impresas que caen en la mesa + plano inclinado | `vo_mesa` | `fotos` [{`f`, `x`, `y`, `rz`, `foto`, `tono`}], `pie`, `corte` |
| Cámara instantánea: giro, impresión, flash, desenfoque + texto con brillo | `vo_camara` | `flash`, `blur`, `textos` |
| Pila de fotos que se duplica en diagonal + texto mono | `vo_estela` | `fotos` (en ciclo), `ev`, `dx`, `dy`, `base`, `retira` |
| Brazo en nube de puntos + celular que estalla en fuego | `vo_brazo` | `chispa`, `textos`, `dim` |
| Cortina vertical a negro | `"tin": {"type": "vo_cortina", "frames": 2}` | |
| Acabado | `"post": [{"type": "vo_acabado"}]` | `soft`, `franja`, `grain` |
| Bloque de texto sobre cualquier plano del motor | gfx `vo_bloque` | las mismas claves que `textos[]` |

### Fotos
`foto` = ruta o `{"src", "x", "y", "zoom"}` (centro del recorte, 0–1). `tono`: `"papel"` (color de instantánea, tibio y con negros
levantados), `"bn"`, `"tinta"` (alto contraste, para la estela). En `vo_titular`, `"obj": {"tipo": "foto", "foto": …, "h": 0.34}` pone una
instantánea en lugar de un objeto. Mezcla color y blanco y negro (2 de cada 6) y repite personajes entre escenas: es lo que hace que
parezca el cajón de alguien y no un catálogo.

### Bloque de texto (`textos[]`)

```json
{"text": "Siempre estaba\n*de* *este* *lado.*", "size": 0.075, "x": 0.5, "y": 0.42, "anchor": "c",
 "font": "intertight:500", "ifont": "intertight-italic:700", "tracking": -0.06, "leading": 0.95, "color": "#ffffff",
 "ev": [18, 20, 22, 23, 24], "out": [32, 32, 33, 33, 33], "ital_at": 27, "enter": "caer",
 "glow": {"r": 0.03, "a": 0.9, "decay": 8, "start": 18, "min": 0.4}}
```
`*palabra*` va en cursiva (`ifont`) desde el cuadro `ital_at`. `ev` = cuadro de entrada de cada palabra; `out` = cuadro de salida.
`anchor` l/c/r; `y` es el tope del bloque. `fade: [inicio, dur, hasta]` atenúa. `aster: true` pone el asterisco. `capa: "detras"` lo manda atrás del objeto.
Fuentes: `intertight:PESO`, `intertight-italic:PESO`, `vt323`, `montserrat:ExtraBold`, `instrument-italic`.

## Receta

1. Parte el guion en ideas de 1–3.5 s (20 s en total: el doble se siente quieto). A cada idea asígnale **un objeto y una técnica** de la tabla; alterna claro / negro.
2. Copia `scripts/examples/objetos_tipo/build_edl.py`, cambia los textos y las fotos y los `ev` (cuadro de cada palabra según la voz: cuadro = segundo × 12).
3. `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 4` y revisa la hoja.
4. Stills de los momentos clave: `--still N out.png`. Render: `python3 ../../kit/proedit.py edl.json salida.mp4`.
5. Un plano nuevo con otro objeto: añade una función de dibujo (como `foco`, `camara`, `celular`) y llámala desde `vo_titular`.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/ensayo-visual-objetos-tipografia.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

El original es 1348×1080 (5:4). Las mismas escenas sirven a 1920×1080 y 1080×1920: se pide con `"w"`/`"h"` (o
`"formato": "9:16"`) en el EDL, o con `python3 build_edl.py --formato 16:9 | 9:16 | nativo` (escribe `edl_169.json` /
`edl_916.json` y sus `edl_ailab_*`; sin argumento sale el nativo).

- **Unidad de medida `U`**: todos los tamaños son `k × U`. En apaisado (nativo y 16:9) `U` = alto, como en la tabla de
  reglas. En 9:16 y 1:1 `U` = ancho / 1.248 (865 px en 1080×1920): el texto ocupa la misma fracción del **ancho** que
  en el original, así que la tipografía enorme ya no se corta.
- **16:9**: nada cambia de tamaño; las x (fracción del ancho) abren la composición a los lados. El brazo en puntos
  conserva su proporción y queda pegado a la derecha.
- **9:16**: las alturas se miden dentro de un cuadro virtual `ancho × U` centrado en el área segura (centro en y = 0.445);
  fondos, cuña de luz, retícula, mesa, tira de película (llega al borde de arriba) y brazo (sale del borde de arriba)
  llenan el cuadro entero. El rollo cae desde fuera del cuadro.
- Para aprovechar el alto, cada plano acepta `"u"` (escala de la unidad: objeto y texto crecen juntos) y `"centro"`
  (0–1, centro del cuadro virtual). Valores del ejemplo 9:16: celular 1.12 · luz 1.45 · contador 1.5 · titular 1.12 ·
  rollo 1.3 con `desliza` hasta x = 0.72 · cámara 1.35 · mesa `lado` 0.56 · estela 1.25 · cierre 1.6. `"foto": "vacia"` pone el papel sin revelar; `"revela": [2, 9]` en `obj` la hace aparecer; `"pausa_limpia": true` apaga el texto durante la pausa.
- Regla: ningún renglón pasa de 0.9 del ancho; si pasa, baja `u` o parte la línea (mismas palabras, mismos `ev`).

## QA

- ¿`fps` es 12 y ningún movimiento dura más de 8 cuadros sin cambiar de pose?
- ¿El titular enorme tiene interlineado ≤ 0.86 y tracking ≤ −0.06? Si se ve «aireado» está mal.
- ¿Solo 1 palabra (o grupo) en cursiva por frase? ¿El resplandor se apaga (no queda fijo)?
- ¿El texto detrás queda de verdad tapado por el objeto? ¿Ninguna palabra sale del cuadro (`x` + ancho < 0.96)?
- ¿Hay al menos 1 s quieto tras la última palabra de cada frase? ¿La pausa aparece una sola vez?
- ¿Negro = `#101010` (no `#000`) y claro ≤ `#f1f1f1`?
- Nada de marcas, capturas de tiendas ni memes. Sin foto real, las escenas dibujan manchas grises: son un hueco por llenar, no un acabado.
- ¿La pausa no cae encima del texto? En vertical, el texto del rollo va debajo del cartucho.

## Versión AI Lab School

`build_edl.py` genera también `edl_ailab.json`: la misma pieza, con la misma letra, y dos cambios.
- Anillo del celular en naranja apagado **`#e07a2a`**.
- Cierre: «Comenta *FOTOS* / y te mando la guía.»

## Render final con negro exacto

`proedit.py` deja un tinte verde de 2–4 niveles en el negro `#101010` al codificar. Para la entrega usa
`python3 scripts/render_exacto.py scripts/examples/objetos_tipo/edl.json salida.mp4` (misma imagen, conversión de color exacta, bt709).

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el objeto solo sobre gris; después, el objeto en uso, en la mano de alguien. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Lista.** El objeto explicado en tres puntos.
   ```json
   {"pieza": "lista", "dur": 110, "titulo": "Lo que trae *dentro*", "puntos": ["Un rollo", "Una promesa", "Tu paciencia"], "piel": "ensayo-visual-objetos-tipografia"}
   ```
2. **Tarjeta.** La foto que tomó, en marco instantáneo.
   ```json
   {"pieza": "tarjeta", "dur": 60, "imagen": "src/tu-foto.jpg", "titulo": "Salió *movida*", "pie": "Y por eso se quedó.", "piel": "ensayo-visual-objetos-tipografia"}
   ```
3. **Dato.** Una pausa con puro número.
   ```json
   {"pieza": "dato", "dur": 48, "valor": 24, "sufijo": "", "texto": "fotos, *ni una más*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "ensayo-visual-objetos-tipografia"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "ensayo-visual-objetos-tipografia", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua ensayo-visual-objetos-tipografia
python3 scripts/kit/bloques.py --combina ensayo-visual-objetos-tipografia
```

- **Pega directo con**: `kinetic-typography-video-ensayo`, `ai-lab-school`, `subtitulado-luminoso`, `montaje-collage-papel`, `tecleo-matriz-de-puntos`.
- **Con puente**: `recomendacion-dia-n-cartel`, `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico`.
- **Evita juntarla con**: `edit-motivacional-palabra-gotica`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
