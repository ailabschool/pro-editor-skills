---
name: lista-visual-que-crece
description: "Úsala para enumerar por código con imágenes vivas en vez de viñetas: ventanas y rótulos en zigzag que se suman, franjas apaisadas que corren a la vez y reciben cada una su frase, o una retícula de cuatro tomas en la que una casilla se barre y deja la palabra; cada renglón entra en su golpe de voz, en 9:16 o 16:9. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Lista visual que crece

Tres piezas para cuando la voz enumera. La regla común: **lo que ya entró se queda y sigue vivo**, así la lista pesa más con cada renglón.

| Pieza | Úsala cuando la voz… | Ejemplo |
|---|---|---|
| `pj_escalera` | suma razones o rasgos, 3 o 4, cada uno con su nombre | «Corre / en lo que encuentre / y roba otro tren / él solo» |
| `pj_franjas` | cuenta cosas que pasan **al mismo tiempo** | «Quita los troncos, acomoda la leña, alimenta la caldera…» |
| `pj_casillas` | tiene una palabra que lo resume y una frase que la explica | «Valiente / sin que nadie / se lo pidiera» |

```json
{"scene": "pj_escalera", "dur": 112, "clean": true, "items": [
  {"src": "src/a.mp4", "t": "CORRE", "en": 0, "t_en": 4}, {"src": "src/b.mp4", "t": "EN LO QUE|ENCUENTRE", "en": 20, "t_en": 24},
  {"src": "src/c.mp4", "t": "Y ROBA|OTRO TREN", "en": 44, "t_en": 48, "voz": "acento"}, {"src": "src/d.mp4", "t": "él solo.", "en": 72, "t_en": 78, "voz": "suave"}]}
```

## Dónde se midió
| Pieza | Episodio y segundos |
|---|---|
| Escalera | Miles 12–18.5 (3 renglones con marco blanco) · Peter B. 43.3–46 (4) · Pingu 51.2–55 y 84.3–87.4 (3) · Askeladd 86–90 (2, sobre papel) |
| Franjas | Thor 38.5–43 (4 franjas) y 15.2–17 (3, con palabra encima) |
| Casillas | Peter B. 90.4–92.7 · Mob 54–55.6 y 87.6 |

## Medidas
- **Escalera** (Peter B.): ventanas de 0.40 a 0.52 del ancho, alternando de lado; entran cada 8 a 14 cuadros (24 por segundo). La ventana llega primero y su rótulo 2 a 6 cuadros después.
- **Franjas** (Thor): las cuatro tomas corren **desde el primer cuadro** a todo el ancho, de 0.16–0.17 del alto cada una; lo que se suma es la frase debajo, palabra por palabra. Aquí se agregó que la franja aún no nombrada va 45 % más baja (`apaga`; 0 lo quita).
- **Casillas** (Peter B.): cuatro tomas bajo una palabra que mide el ancho de la retícula. Una casilla se barre en 3–6 cuadros y deja «por / miedo»; medio segundo después, la opuesta en diagonal deja «a formar una / familia.», con la última en rojo.

## Reglas
- Rótulos de 1 a 3 palabras. Si necesitas una oración, son franjas.
- Una sola entrada con `"voz": "acento"`; la última suele ir en `"suave"` (cursiva), para bajar la voz.
- En casillas, vacía dos en diagonal, nunca las cuatro: la imagen tiene que seguir ahí.
- La lista completa se queda al menos un segundo antes de cortar. `kit/retrato.py` lo comprueba.
- No pongas dos listas seguidas.

## Parámetros
| Pieza | Claves |
|---|---|
| `pj_escalera` | `items` [`src`/`srcs`, `t` (con `\|` corta), `en`, `t_en`, `voz`, `lado`, `escala`], `proporcion`, `borde` (0.004 da el marco fino), `borde_color` |
| `pj_franjas` | `items` [`src`, `t`, `en`, `cada`, `acento`], `ocupa`, `alto`, `apaga` |
| `pj_casillas` | `titulo`, `items` ×4 [`src`, y si se vacía: `antes`, `t`, `en`, `acento`], `barre` |

**Formatos.** En 16:9 la escalera pasa a columnas que alternan arriba y abajo, las franjas se vuelven columnas verticales y el título de las casillas va a la izquierda de la retícula.

## Comunes a todas las piezas `pj_`
`piel` pone fondo, tinta y acento de una vez: `noche`, `papel`, `hielo` o `sol`; `fondo`, `tinta` y `acento` los cambian uno por uno. `fuerte`, `suave` y `dato` eligen letra: `condensada`, `ancha`, `negrita`, `media`, `serif`, `cursiva`, `editorial`, `mono`, o cualquiera del motor. Los tiempos son cuadros locales del plano. Los tamaños salen del lado corto del cuadro.

## Antes de usarla: para que te salga igual
1. **Instala**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `kit/fonts`.
2. **Material**: viene completo en `examples/personajes_retrato/src/`; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 kit/verificar.py examples/personajes_retrato` debe terminar en «Todo listo».
4. **Mira antes de renderizar**: `python3 kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`.
5. **Revisa tiempos de lectura**: `python3 kit/retrato.py tu_edl.json`.

| Si pasa esto | Haz esto |
|---|---|
| El papel sale gris | Le falta `"clean": true` al plano: sin eso recibe el acabado de película |
| «escena desconocida» | Falta `kit/fx/pj_personajes.py` |
| La cara queda fuera de la ventana | Mueve `foco` ([x, y] de 0 a 1) o sube `zoom` |
| Una ventana se congela | El clip es más corto que el plano: baja `speed` o usa `srcs` |

## El ejemplo
[`examples/personajes_retrato`](../../examples/personajes_retrato): retrato de 49.5 s de Johnnie Gray, el maquinista de «The General» (1926, dominio público). `build_edl.py` genera los dos formatos; `sonido.json` trae la música y los golpes para `kit/sonoriza.py`.

![La misma pieza en 16:9 y 9:16](formatos.jpg)

**Nivel de paridad.** Las medidas salen de ocho shorts de la serie «Soy ese»: cuatro sobre el archivo final y cuatro leídos en el reproductor. Se compararon hojas de cuadros a ojo; no es una reconstrucción cuadro por cuadro de los originales. El motor entrega el video sin audio.

Guía de la familia: [personajes de cine](../../docs/personajes-de-cine/README.md).
