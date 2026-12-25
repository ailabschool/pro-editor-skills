---
name: escenas-hipercorte-catalogo
description: "Úsala cuando haya que armar o rehacer una escena concreta del estilo documental de hipercorte (campo 3D de fórmulas, tarjeta CRT, zambullida con contador, tarjetas sobre túnel, split-flap, marca con puntos, símbolo que gira, pantalla virtual 3D, muro de tarjetas, muro duotono con recortes, match cut de círculos, tarjeta con esquinas, HUD, tablero, cierre de marca): dice qué función del kit la reproduce, cómo se llama en el EDL y qué tan igual quedó al original; todas componen en 16:9 y 9:16."
---

# Catálogo de escenas del documental de hipercorte

Las 75.7 s del original (`DgseSddIpQy`) se rehicieron **escena por escena** con la misma duración en cuadros, el mismo encuadre, las mismas curvas y el mismo color, con contenido propio. Cada escena vive en un plugin de `kit/fx/` y tiene un EDL de ejemplo en `examples/paridad/<tramo>/`. El detalle (parámetros medidos, fragmentos de EDL, números de HyperFrames) está en `references/DgseSddIpQy/escenas/<tramo>.md`.

**Cómo usar una escena**: copia el plano del `build_edl.py` del tramo, cambia el material (`src`, imágenes, textos) y deja duración, cámara y transición. En un EDL, una escena de plugin se pide así: `{"scene": "nombre", "dur": N, ...parámetros}`.

**Lo que más sube el nivel es el material.** El movimiento, los tiempos y la composición de todas las escenas ya coinciden (HyperFrames `measure energy`: r = 0.82–0.96 con desfase 0 en todos los tramos). Donde quedó «CASI» casi siempre es porque se usó material de archivo de 480p o dibujado por código en lugar de fotos y video reales en HD. Con stock real la escena llega al nivel del original.

## Antes de usarla: para que te salga igual

Esta skill es una técnica del motor de hipercorte: no tiene paquete propio, se usa desde el repo o desde el paquete de `montaje-documental-hipercorte`. Si eres un agente, no te saltes estos pasos.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH. Las fuentes vienen en `kit/fonts`; si falta una, el motor se detiene y lo dice.
2. **Trae el material del ejemplo**: `python3 kit/material.py examples/hipercorte_tecnicas`. La carta, la tabla y el satélite ya vienen; los clips de Coverr se bajan porque su licencia no permite repartirlos sueltos.
3. **Comprueba tu máquina**: `python3 kit/verificar.py examples/hipercorte_tecnicas` debe terminar en «Todo listo».
4. **Parte del ejemplo de esta skill**: `examples/hipercorte_tecnicas/edl_catalogo_169.json` y `edl_catalogo_916.json`; los escribe `build_edl.py --cual catalogo`. Cambia material, textos y tiempos; deja tamaños y curvas.
5. **Mira una hoja de cuadros** (`python3 kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12 --escala 0.4`) antes del render completo, y al terminar pasa el MP4 por `revision-y-exportacion-final`.

## El ejemplo: ocho escenas con material propio (10.5 s)

«Las 33 horas de una ola»: la apertura de un documental armada con escenas de este catálogo y clips modernos.

| Segundo | Escena | Qué le cambias |
|---|---|---|
| 0.0 | `ap_tarjeta` | `src`, `foco`, `zoom`, `titulo` y `campo` (aquí, lecturas reales de la boya) |
| 1.8 | `ap_zambullida` + `contador_relieve` | `punto` al que se clava la cámara y el rango `de`–`a` |
| 2.6 | `panal` | Una imagen por satélite o de textura |
| 3.7 | `muro_tarjetas` | `srcs`: [ruta, segundo, look] de 10 a 12 clips |
| 4.8 | Silueta | Un contraluz con look `GRANATE` |
| 5.5 | `ocular_propio` | `discos`: `src`, centro `c` y radio `r` de algo redondo en cada toma |
| 6.7 | `ht_encoge` | `tomas` que cambian dentro de la tarjeta |
| 8.8 | `wordbuild` | El nombre de tu pieza |

## Escenas

| Tiempo | Escena | Función (plugin) | Estado |
|---|---|---|---|
| 0.0–2.0 | Tarjeta tipo pantalla CRT que crece 2.3× sobre **campo 3D de fórmulas y números** que vienen hacia la cámara en capas con paralaje y desenfoque; título de 3 piezas a la izquierda; subtítulo apilado junto a la cara; glitch del parche de ojos | `a_apertura`: `ap_tarjeta` (usa `draw_field`, `draw_card`, `draw_title`, `draw_stack`) | CASI |
| 2.0–3.0 | **Zambullida** exponencial al ojo con giro acelerado, desenfoque radial y **contador en relieve** en perspectiva que cruza el corte | `ap_zambullida`, `draw_counter` | CASI |
| 3.0–4.2 | **Retícula conformal** cian con números en ejes, nebulosa y vetas de partículas; contador hasta el valor final + unidad; cuadro blanco | `ap_reticula`, `polar_grid` | CASI |
| 4.2–5.8 | **Tres tarjetas inclinadas** (−14° → −6°) sobre **túnel radial** que gira con destello, a ~18 fps; empuje a la tarjeta de código | `b_tarjetas_marca`: `bt_tarjetas` | CASI |
| 5.8–6.5 | Captura de código a pantalla completa con deriva y bordes borrosos | `bt_codigo` | IGUAL |
| 6.5–7.3 | **Tablero split-flap** de fechas gigante con negativo de 1 cuadro | `bt_flap` | CASI |
| 7.4–8.0 | **Marca con puntos** → contornos → relleno → barrido | `bt_marca_puntos` | IGUAL |
| 8.1–9.0 | **Símbolo de mármol que gira** con desenfoque rotacional y baja a 0.55, sobre olas que giran | `bt_simbolo` | CASI |
| 9.0–9.6 | Ventana de **simulación de fluidos**, disolvencia de 2 cuadros, negativo a caballo del corte | `bt_fluido` | CASI |
| 9.6–11.1 | Humo azul + corrida de **billetes macro** (diagonal con giro, retrato grabado, fajos con bokeh, bóveda) | `c_dinero_tierra`: `humo` + generadores `engrave`, `guilloche` | CASI / IGUAL |
| 11.2–12.5 | **Retícula 8×4** crema → estrellas con Tierra diminuta → espera → **zambullida al planeta** | `tierra` | CASI |
| 12.5–13.1 | **Ráfaga** de 16 clips de 1 cuadro con etiqueta mono e iris | `rafaga` | IGUAL |
| 13.2–14.2 | Gis en pizarrón → **tinta a negro**; **fórmulas que se transforman** cada 2–3 cuadros | `tiza`, `formulas` | CASI |
| 16.1 | Blanco + negativo; **estallido de pintura** sobre el corte | `d_pantalla_virtual`: POST `pintura` | IGUAL / CASI |
| 17.5–18.0 | Tarjeta crema con **marca que se decodifica**, golpe a 0.656× y **glifo que se vuelve máscara** y revela el plano siguiente | `tarjeta_marca` + TRANS `glifo_mascara` | IGUAL |
| 19.0–22.6 | **Cámara virtual** sobre una página web en un plano 3D: empujes medidos, látigo con giro, DOF, cortes internos; **HUD de frustum** «16mm» | `pantalla_virtual` | CASI |
| 22.6–26.7 | 1 cuadro negro → **ventana 4:3 por losetas** en orden de lectura que se desliza → planos 4:3 | `ventana_losetas`, POST `deslizar` | IGUAL |
| 26.7–27.6 | Ajedrez con **HUD** de arcos punteados, coordenadas y línea cian | `ajedrez` + GFX `hud_ajedrez` | CASI |
| 31.6–32.6 | **Muro de tarjetas 3D**: retroceso 1 → 0.22 con perspectiva real, DOF y desenfoque radial | `e_collages`: `muro_tarjetas` | CASI |
| 33–35 | Teléfonos en macro con perspectiva, foco que se mueve y negativo | `telefono_macro` | CASI |
| 39.4–42.2 | **Muro duotono** de capturas que se aleja (1 → 0.652) con **recortes que suben** con desenfoque y barra de corte, líneas de barrido, RGB local | `muro_duotono` | CASI |
| 42.2 | Negativo → gris → negro | `neg_gris_negro` | IGUAL |
| 42.3–43.3 | **Tres franjas de marca**: deslizamiento medido, serif doble borroso, LED de golpe, barrido de salida | `triptico` | IGUAL / CASI |
| 43.3–44.7 | Tarjeta insertada con **HUD de rastreo**; **siluetas** granate → naranja → crema; **tartamudeo pixelado** | `caballo_hud`, `siluetas` + `tout pixel` | CASI |
| 46–48 | Negativos a caballo de corte; **losetas que entran hasta 85 %** y salen tras el corte | motor (`accent`, `tout tiles_in`) | IGUAL |
| 48–49 | **Pantalla partida** con divisor que deriva | `f_match_cuts`: `fm_split` | CASI |
| 48.8–51 | **Billete que gira** con desenfoque fuerte; billetes a 12 fps con **parpadeo de duotono** | `fm_spin_bill`, `fm_bills_count` | CASI |
| 51.5–52.5 | **Título de una palabra** con banda de luz que cruza el corte | GFX `fm_bigword` | CASI |
| 56.3–57.3 | **Match cut de círculos**: aro de ocular con 12 imágenes circulares de 1 cuadro, abertura Ø1660 → 1265, luna, salida inclinada, **barrido del borde** que revela cielo con luna | `fm_ocular`, `fm_moonsky`, TRANS `fm_edge_sweep` | CASI |
| 57.9 | Blanco + negativo | motor (`accent`) | IGUAL |
| 58.1–58.9 | Barrido vertical de luces → **encoger a tarjeta con esquinas** → contenido nuevo dentro; **remolino** de 2 cuadros | `fm_card`, `fm_swirl` | CASI |
| 59–60 | **Barras 3D** verdes (~22) en perspectiva | `fm_bars3d` | CASI |
| 60.4–61.7 | **Insertos abstractos** de 1–2 cuadros; archivo B/N con **ojo de pez** | `g_cierre`: `inserto_abstracto`, `anillo_archivo` | CASI |
| 61.8–63.4 | Trío de cohetes 8/8/9 ámbar; **lanzamiento nocturno** | `lanzamiento_nocturno` | IGUAL |
| 63.4–64.3 | Multitud: **losetas desde negro** + cambio por losetas a **cajas de detección** | motor + GFX `cajas_deteccion` | CASI |
| 64.3–65.4 | Tarjeta negra con la frase que **crece 1 → 1.62** | motor (`grow`) | IGUAL |
| 65.5–68.8 | Auto → compás (**disolvencia con fantasma**), ojo macro con **rampa de exposición**, oficina con cola quemada, **ventana poligonal** | TRANS `blurfade_fantasma`, `iris_macro`, POST `rampa_luz` | CASI |
| 68.8–70.7 | Barrido de 1 cuadro → **HUD de vigilancia** con subcortes; **tablero de datos** | `hud_cctv`, `tablero_datos` | IGUAL |
| 70.7–75.7 | Cohetes, llamada a la acción, **cierre de marca** que entra por ejes cruzando un corte, fundido | GFX global `logo_cierre` | IGUAL en tiempo |

(Los tramos 14.2–16.1, 27.6–31.6 y 35–39.4 son planos de archivo, entrevistas y rellenos: los resuelve el motor sin plugin. Ver los `escenas/*.md`.)

**Con tu propio material**: `ap_tarjeta`, `ap_zambullida` y `muro_tarjetas` aceptan `src` / `srcs`, y el plugin `fv_foto_viva` agrega `foto_viva`, `rastreo_puntos`, `panal`, `ocular_propio` y `tarjetas_tunel`. `ht_hipercorte_tecnicas` suma `ht_documento`, `ht_tarjetas`, `ht_encoge`, `ht_rastreo`, `ht_horizonte` y `ht_tablero`. Están armadas en `examples/hipercorte_tecnicas/build_edl.py` y `examples/demo-hipercorte/build_edl.py`; las claves, en `kit/EDL.md`.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/escenas-hipercorte-catalogo.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, seis momentos de `edl_catalogo_169.json`; abajo, los mismos en `edl_catalogo_916.json`. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Todas las escenas del catálogo se midieron en 16:9 (ese render no cambia) y se recomponen solas en 9:16 según `"w"`/`"h"` del EDL. Para generar el vertical de un tramo: `python3 build_edl.py --formato 9:16` → `edl_916.json`.

| Escena | Qué cambia en 9:16 |
|---|---|
| `ap_tarjeta`, `ap_zambullida`, `ap_reticula` | Tarjeta CRT arriba (termina en 0.92 del ancho), título de 3 piezas y pila de palabras debajo; contador de 0.3 del ancho; retícula centrada |
| `bt_tarjetas`, `bt_codigo`, `bt_flap`, `bt_marca_puntos`, `bt_simbolo`, `bt_fluido` | Tarjetas en zigzag vertical; página de código a todo el alto; mes arriba y día abajo; marca a 0.85 del ancho; símbolo a 0.65 del ancho; simulación girada 90° |
| `rafaga`, `tiza`, `formulas` | Etiqueta y trazo a escala del ancho; fórmulas ≤ 0.86 del ancho, encima del subtítulo |
| `tarjeta_marca`, `pantalla_virtual`, `ventana_losetas`, `ajedrez` | Marca 1.4× más ancha; reproductor a 0.61–1.15 del ancho con HUD corto; ventana 3:4 con losetas 3×4; piezas medidas sobre el ancho |
| `muro_tarjetas`, `telefono_mano`, `muro_duotono`, `triptico`, `caballo_hud` | Rejilla 7 columnas con retroceso hasta 0.4; teléfono de 0.4 del ancho; cabezas 1.75× apoyadas abajo; franjas de 0.36 del ancho; tarjeta de 0.84 del ancho |
| `fm_split`, `fm_mannequin`, `fm_robot`, `fm_ocular`, `fm_card`, `fm_bigword`, `fm_bars3d` | Dos filas con divisor horizontal; figuras sobre el ancho; ocular medido sobre el lado largo; tarjeta 4:5 de 0.8 del ancho; palabra ≤ 0.88 del ancho; 12–13 barras |
| `anillo_archivo`, `cajas_deteccion`, `hud_cctv`, `tablero_datos`, `logo_cierre` | Radio sobre el ancho; nube de cajas 0.9 × 0.8; caja de 0.5 × 0.3 y letra 1.5×; tablero a escala uniforme con el PiP angosto; marca 1.9× centrada |

## Verificar paridad con números (HyperFrames)

```bash
npx hyperframes measure energy ref.mp4 mio.mp4 --start A --yours-start 0 --seconds D   # r > 0.8 y lag 0 = mismo movimiento en los mismos cuadros
npx hyperframes measure look ref.mp4 --from A --to B --compare mio.mp4 --compare-start 0  # luma, contraste, saturación, calidez
npx hyperframes measure cuts mio.mp4 --json                                             # cortes en los cuadros del original
```
Lo que midieron todos los tramos: el movimiento coincide; faltaba **contraste (×0.66–0.88) y saturación (×0.57–0.88)**. Se corrigió en el acabado con `"finish": {"contrast": 1.35, "saturation": 1.12}`: el video completo quedó en movimiento r = 0.919 (desfase 0), luma ×0.99, saturación ×0.99, contraste ×0.88, `same_look: true`.

## Reglas al usar estas escenas

- Duración en cuadros, encuadre y curva salen del original; el contenido es tuyo. No copies personas, marcas ni logotipos.
- Para personas usa material con licencia o de dominio público sin famosos; los recortes «cabeza y hombros» del muro duotono necesitan alfa (rembg).
- Si una escena del original no está aquí, sigue `ingenieria-inversa-video-a-skill` paso 8 y agrega su plugin.

## Qué cambió en esta versión
- Ejemplo propio de ocho escenas con clips modernos; antes mostraba cuadros de la demo en blanco y negro.
- La tabla de paridad de arriba sigue siendo la del reel original y sus EDL están en `examples/paridad/`.
