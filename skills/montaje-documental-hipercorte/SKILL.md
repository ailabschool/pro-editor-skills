---
name: montaje-documental-hipercorte
description: Úsala para editar por código un video con montaje de documental de hipercorte (archivo y stock en cortes de medio segundo, subtítulo mínimo palabra por palabra, destellos y negativos de 1 cuadro, retícula de losetas, campo 3D de fórmulas, collages, giros, match cuts, pantalla virtual 3D, HUD, cierre de marca), en 16:9 o 9:16, de guion o voz a MP4.
---

# Montaje documental de hipercorte

Estilo medido cuadro por cuadro en un reel de referencia (16:9, 75.7 s, 137 planos) y reconstruido escena por escena. La reconstrucción, medida con HyperFrames contra el original, coincide en movimiento (r = 0.919, desfase 0), luma (×0.99), saturación (×0.99) y contraste (×0.88). Solo lo visual: voz, música y efectos de sonido llegan hechos o se hacen con otras skills.

Todo se edita con el motor de esta skill: un EDL en JSON → MP4.

```bash
K=<carpeta de esta skill>/scripts/kit
pip install opencv-python numpy pillow          # y ffmpeg en el PATH
python3 $K/proedit.py edl.json --sheet hoja.jpg --every 4    # hoja de contacto (segundos)
python3 $K/proedit.py edl.json --still 120 cuadro.png        # un cuadro a tamaño real
python3 $K/proedit.py edl.json salida.mp4                    # render (~25 cuadros/s en 2 núcleos)
```

## Qué leer según la tarea

| Necesito… | Lee |
|---|---|
| Escribir el EDL (planos, cámara, looks, transiciones, gráficos, subtítulo, plugins) | `references/EDL.md` |
| Una escena concreta (apertura con campo 3D de fórmulas, tarjeta CRT, zambullida con contador, tarjetas sobre túnel, split-flap, marca con puntos, símbolo que gira, pantalla virtual 3D, muro de tarjetas, muro duotono con recortes, match cut de círculos, tarjeta con esquinas, HUD, tablero, cierre) | `references/catalogo-escenas.md`, y el detalle del tramo en `references/escenas/<tramo>.md` |
| El subtítulo que se arma palabra por palabra y la línea de énfasis | `references/subtitulo.md` |
| Destellos, negativos, losetas 8×4, empujes, ráfagas, tinta, pixelado | `references/transiciones.md` |
| Color por plano, duotonos, viñeta, acabado | `references/look-y-acabado.md` |
| Cámara sobre fotos y capturas, tarjetas inclinadas, muro, pantalla partida, ventana 4:3 | `references/camara-y-tarjetas.md` |
| Contador, fechas gigantes, marca que se arma, título de una palabra, HUD, barras, cierre | `references/graficos.md` |
| Línea de tiempo completa del original, paleta y ritmo medidos | `references/referencia-DgseSddIpQy.md` |
| Un ejemplo que funciona | `scripts/examples/demo-hipercorte/build_edl.py` (21 s) y `scripts/examples/paridad/<tramo>/build_edl.py` (las 75.7 s, escena por escena) |

## La gramática en 12 reglas

1. **Corte seco siempre.** Plano típico 12–16 cuadros (0.5–0.7 s). Corridas de 5–9. Un plano largo (25–50 cuadros) cada ~10 s, y ese plano se mueve.
2. **Una imagen por idea de la voz.** Cada sustantivo o verbo fuerte tiene su plano literal: «millón» → billete, «el mundo» → Tierra.
3. **Subtítulo mínimo**: una línea al centro, 1–4 palabras, aparece palabra por palabra sin animación, cada palabra en su posición final.
4. **Cada frase nueva arranca en un corte o en un recurso** (±1 cuadro).
5. **Un recurso cada 1.5–3 s**: blanco + negativo, negativo, losetas, empuje, pixelado, tarjeta, ráfaga, match cut. Nunca el mismo dos veces seguidas.
6. **El video real no se mueve**; se mueven fotos, capturas y gráficos (cámara virtual, tarjetas, giros).
7. **Color por plano** sobre base azul petróleo y crema, negros aplastados, luces topadas, viñeta fuerte. Acabado de partida: `{"vignette": 0.5, "grain": 0.035, "contrast": 1.35, "saturation": 1.12}`.
8. **Respiro antes del golpe**: 20 cuadros oscuros y quietos antes de un empuje; tarjeta negra de 26 cuadros para la frase clave.
9. **Números y fechas son tipografía gigante** (contador al 27 % del alto, tablero de fechas al 60 %).
10. **Las capturas de pantalla van en 3D**: inclinadas, con foco selectivo, y la cámara empuja hacia la que importa.
11. **Una sola línea de énfasis** por video: crece 1 → 1.62× sobre negro y se suelta con blanco + negativo.
12. **Cierre**: plano largo (40 cuadros) con la llamada a la acción, baja de luz, la marca entra cruzando un corte y todo funde a negro.

## Curva de ritmo (plantilla de 60–75 s)

| Tramo | Qué pasa | Escenas del catálogo |
|---|---|---|
| 0–3 s | Gancho: tarjeta luminosa que crece sobre campo 3D de fórmulas + título a la izquierda, zambullida y contador | `ap_tarjeta`, `ap_zambullida`, `ap_reticula` |
| 3–9 s | Planteamiento: tarjetas inclinadas sobre túnel, captura completa, fechas gigantes, marca con puntos, símbolo que gira | `bt_*` |
| 9–16 s | Aceleración: corrida de 6–9 cuadros → losetas → respiro oscuro → zambullida → ráfaga de 16 cuadros → tinta | `humo`, `tierra`, `rafaga`, `tiza`, `formulas` |
| 16–30 s | Desarrollo: marca que se decodifica, pantalla virtual 3D, ventana 4:3, HUD | `tarjeta_marca`, `pantalla_virtual`, `ventana_losetas`, `ajedrez` |
| 30–45 s | Piezas grandes: muro de tarjetas, muro duotono con recortes, franjas de marca, siluetas + pixelado | `muro_tarjetas`, `muro_duotono`, `triptico`, `siluetas` |
| 45–60 s | Contraste: pantalla partida, billete que gira, título de una palabra, match cut de círculos, tarjeta con esquinas | `fm_*` |
| 60–75 s | Remate: insertos, cohetes, tarjeta negra de énfasis, HUD, tablero, llamada a la acción, cierre de marca | `g_cierre` |

Para piezas de 20–30 s: gancho, aceleración, una pieza grande, énfasis y cierre. En 9:16 usa `"w": 1080, "h": 1920`; los tamaños son fracción del alto, así que baja subtítulo (`size` 0.036) y títulos a la mitad.

## Flujo de trabajo

1. **Guion a frases**: parte el texto en frases de 1–4 palabras. Marca la frase clave (énfasis) y la llamada a la acción.
2. **Tiempos**: con voz, alinea palabras y pásalas a cuadros (`round(t*24)`). Sin voz, 5–8 cuadros por palabra y 2–4 de aire entre frases.
3. **Lista de planos**: una fila por idea — material literal, duración, escena o fuente, look, cámara, recurso de entrada. Revisa contra las reglas 1, 5 y 8.
4. **Material**: fotos y video reales en HD con licencia clara (stock, dominio público, material propio). **Es lo que más decide el nivel**: con archivo de 480p o imágenes dibujadas por código la escena queda «casi».
5. **EDL**: escribe un `build_edl.py` como los de `scripts/examples/` (los subtítulos se anclan al plano donde arrancan). Copia las escenas del catálogo y cambia material y textos; deja duración, cámara y transición.
6. **Revisión rápida**: `--sheet` cada 4 cuadros y `--still` de 8 cuadros clave. Corrige antes de renderizar.
7. **Render** y audio aparte con ffmpeg.
8. **Control de calidad** (abajo) y entrega.

## Control de calidad

| Revisa | Cómo | Debe dar |
|---|---|---|
| Ritmo | Lista de `dur` del EDL | Mediana 12–16; ningún plano fijo de más de 30 sin moverse |
| Recursos | Cuenta acentos y transiciones | Uno cada 36–72 cuadros, sin repetir consecutivos |
| Subtítulo | Hoja de contacto | ≤4 palabras; la primera no se mueve al llegar las demás |
| Color | 8 cuadros a tamaño real | Negros casi puros, material sin blancos quemados, viñeta visible |
| Material real | Mira los planos de video | Sin zoom ni paneo añadidos |
| Paridad con una referencia (si la hay) | `npx hyperframes measure energy ref.mp4 mio.mp4` y `npx hyperframes measure look ref.mp4 --compare mio.mp4` | Movimiento r > 0.8 con desfase 0; contraste y saturación ×0.9–1.1 |

## Piezas de AI Lab School

- Tipografía Montserrat en todo: subtítulo `{"weight": "SemiBold", "size": 0.064, "tracking": -0.04}`. Inter (`"Inter-Medium"`) solo para réplicas exactas de la referencia.
- Marca en naranja, negro y blanco: look `ailab` en planos de acento y naranja `#ff7a1a` en puntos, barras y cierre (`logo_cierre` ya usa la marca propia).
- El título en pantalla va solo en el gancho; sin golpes de zoom repetidos (la zambullida 1–2 veces por video).
- Llamada a la acción: comentar y seguir la cuenta.
- Noticias y tendencias: material real de la noticia en las tarjetas inclinadas y cifras como contador o barras.

## Escenas nuevas

Si una escena que necesitas no está en el catálogo, escríbela como plugin en `scripts/kit/fx/<nombre>.py` (plantilla `_ejemplo.py`, registros `SHOTS`, `GFX`, `TRANS`, `POST`; ver `references/EDL.md`) y agrégala a `references/catalogo-escenas.md`. Para sacar las escenas de otro video de referencia, usa la skill `ingenieria-inversa-video-a-skill`.

## Lo que no se copia

Personas, marcas, logotipos, textos y el material del video de referencia. Se reutiliza la gramática: ritmo, recursos, tamaños, curvas y paleta.

## Material de los ejemplos

Los ejemplos esperan material de dominio público en `/home/claude/demo/src` (lista y fuentes en `scripts/examples/demo-hipercorte/CREDITS.md` y `scripts/examples/paridad/a_apertura/CREDITS.md`). En otra máquina pon ese material en una carpeta y define `PROEDIT_MEDIA=<carpeta>`; el motor reescribe las rutas. `scripts/examples/paridad/c_dinero_tierra/gen_assets.py` genera sus imágenes.
