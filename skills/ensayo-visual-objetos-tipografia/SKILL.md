---
name: ensayo-visual-objetos-tipografia
description: Úsala para editar por código un video-ensayo a 12 fps de objetos dibujados sobre gris claro y negro (celular, rollo, cámara instantánea) con tipografía enorme apretada, texto detrás del objeto, texto blanco con resplandor, luces de color, contadores, pausa gigante, estela de fotos y brazo en puntos.
---

# Ensayo visual de objetos + tipografía

Estilo del reel de referencia DUpVZZSDI-L (39.2 s, 1348×1080, 12 fps): un ensayo sin persona a cuadro. Un **objeto** por idea
(celular, rollo, cámara instantánea) sobre fondo liso, y la frase se escribe **palabra por palabra** con una grotesca muy apretada.
Alterna tramos claros (gris `#f0f0f0`) y negros (`#101010`). Solo lo visual; la voz y la música van aparte.

Todo se dibuja por código con `scripts/kit/fx/vo_objetos_tipo.py` sobre el motor `scripts/kit/proedit.py` (EDL JSON → MP4).
No hay material externo: nada que licenciar. Mediciones completas en `references/analisis.md` y fichas en `references/escenas.md`.

## Reglas medidas (no negociables)

| Regla | Valor |
|---|---|
| Cadencia | **12 fps reales** (`"fps": 12`). 452 de 470 cuadros son distintos: no es 24 fps con cuadros repetidos. Los movimientos duran 2–8 cuadros y **no se interpolan suave**: una pose por cuadro. |
| Formato | 1348×1080 (5:4). Para vertical usa 1080×1350 y conserva los tamaños en fracción del alto ×0.8. |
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
| Objeto que gira + texto gris enorme **detrás** + anillo de luz + empuje al botón | `vo_celular` | `textos[].capa: "detras"`, `tap`, `push`, `acento` |
| Luz de color que barre desde un punto (estrobo por cuadro) | `vo_luz` | `luces` (recetas), `paleta` |
| Contador con resplandor, símbolo que cicla, pelota | `vo_contador` | `simbolos`, `cifra`, `pelota` |
| Titular negro enorme + objeto chico / texto con cursiva / cierre / asterisco | `vo_titular` | `bg`, `obj`, `textos`, `dim`, `piso` |
| Rollo que cae, texto a máquina con bloques, «+$0.25», **pausa gigante** | `vo_rollo` | `maquina`, `mas`, `pausa`, `desliza` |
| Fotos impresas que caen en la mesa + plano inclinado | `vo_mesa` | `fotos`, `pie`, `corte` |
| Cámara instantánea: giro, impresión, flash, desenfoque + texto con brillo | `vo_camara` | `flash`, `blur`, `textos` |
| Pila de fotos que se duplica en diagonal + texto mono | `vo_estela` | `ev`, `dx`, `dy`, `base`, `retira` |
| Brazo en nube de puntos + celular que estalla en fuego | `vo_brazo` | `chispa`, `textos`, `dim` |
| Cortina vertical a negro | `"tin": {"type": "vo_cortina", "frames": 2}` | |
| Acabado | `"post": [{"type": "vo_acabado"}]` | `soft`, `franja`, `grain` |
| Bloque de texto sobre cualquier plano del motor | gfx `vo_bloque` | las mismas claves que `textos[]` |

### Bloque de texto (`textos[]`)

```json
{"text": "La estética\nimporta, *obvio.*", "size": 0.075, "x": 0.5, "y": 0.42, "anchor": "c",
 "font": "intertight:500", "ifont": "intertight-italic:700", "tracking": -0.06, "leading": 0.95, "color": "#ffffff",
 "ev": [28, 30, 32, 34], "out": [44, 45, 46, 99], "ital_at": 37, "enter": "caer",
 "glow": {"r": 0.03, "a": 0.9, "decay": 8, "start": 28, "min": 0.4}}
```
`*palabra*` va en cursiva (`ifont`) desde el cuadro `ital_at`. `ev` = cuadro de entrada de cada palabra; `out` = cuadro de salida.
`anchor` l/c/r; `y` es el tope del bloque. `fade: [inicio, dur, hasta]` atenúa. `aster: true` pone el asterisco. `capa: "detras"` lo manda atrás del objeto.
Fuentes: `intertight:PESO`, `intertight-italic:PESO`, `vt323`, `montserrat:ExtraBold`, `instrument-italic`.

## Receta

1. Parte el guion en ideas de 1.5–5 s. A cada idea asígnale **un objeto y una técnica** de la tabla; alterna claro / negro.
2. Copia `scripts/examples/objetos_tipo/build_edl.py`, cambia los textos (`REF`) y los `ev` (cuadro de cada palabra según la voz: cuadro = segundo × 12).
3. `python3 build_edl.py && python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 4` y revisa la hoja.
4. Stills de los momentos clave: `--still N out.png`. Render: `python3 ../../kit/proedit.py edl.json salida.mp4`.
5. Un plano nuevo con otro objeto: añade una función de dibujo (como `foco`, `camara`, `celular`) y llámala desde `vo_titular`.

## QA

- ¿`fps` es 12 y ningún movimiento dura más de 8 cuadros sin cambiar de pose?
- ¿El titular enorme tiene interlineado ≤ 0.86 y tracking ≤ −0.06? Si se ve «aireado» está mal.
- ¿Solo 1 palabra (o grupo) en cursiva por frase? ¿El resplandor se apaga (no queda fijo)?
- ¿El texto detrás queda de verdad tapado por el objeto? ¿Ninguna palabra sale del cuadro (`x` + ancho < 0.96)?
- ¿Hay al menos 1 s quieto tras la última palabra de cada frase? ¿La pausa aparece una sola vez?
- ¿Negro = `#101010` (no `#000`) y claro ≤ `#f1f1f1`?
- Nada de marcas, capturas de tiendas, memes ni personas: todo objeto es genérico y dibujado.

## Versión AI Lab School

`build_edl.py` genera también `edl_ailab.json`:
- **Montserrat ExtraBold** apretada (tracking −0.07) para titulares, SemiBold para lectura, y **Instrument Serif Italic** para la palabra en cursiva.
- Naranja **`#ff7a1a`** en luces (`paleta`), anillo, contador, pelota, «+…», rollo y botón; negro `#101010` y blanco. Sin amarillo ni verde.
- Título en pantalla solo en el gancho (el texto gris detrás del celular). Sin zooms repetidos: el empuje al botón se usa una vez.
- Cierre con CTA: «Comenta *PALABRA* y te mando la guía. / Síguenos: *AI Lab School.*» en el plano final (`t13`).
- En vertical (1080×1350 o 1080×1920) baja los tamaños ×0.8 y deja el objeto en el tercio inferior.

## Render final con negro exacto

`proedit.py` deja un tinte verde de 2–4 niveles en el negro `#101010` al codificar. Para la entrega usa
`python3 scripts/render_exacto.py scripts/examples/objetos_tipo/edl.json salida.mp4` (misma imagen, conversión de color exacta, bt709).
