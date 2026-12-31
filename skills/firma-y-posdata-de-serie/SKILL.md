---
name: firma-y-posdata-de-serie
description: "Úsala para cerrar por código los episodios de una serie: imagen sola en silencio, la frase que firma la serie palabra por palabra sobre la última toma, y una posdata en papel claro («Ah, antes de que se me olvide…») con cuenta, enlace tecleado y miniaturas; en 9:16 o 16:9. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Firma y posdata de una serie

> **Sin rayas.** La firma ya no lleva línea debajo, aunque dos episodios medidos la tenían: en este repo está prohibido marcar con rayas. Antes de la frase va un segundo de imagen sola. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Dos piezas que van juntas y en este orden. `pj_firma` termina la historia. `pj_posdata` pide algo, ya fuera de ella: el cambio de negro a papel y el «Ah,» avisan que lo emotivo acabó, así el llamado no lo ensucia.

```json
[{"scene": "pj_firma", "dur": 92, "clean": true, "src": "src/final.mp4", "silencio": 30, "frase": ["yo", "soy", "ese."], "tiempos": [30, 36, 42]},
 {"scene": "pj_posdata", "dur": 124, "clean": true, "ah": "Ah,", "teclea": "antes de que|se me olvide…", "cambio": 46,
  "red": "Tu canal", "cuenta": ["NOMBRE DE", "LA SERIE"], "enlace": "tucanal.com/laserie", "promesa": "MÁS|PERSONAJES", "miniaturas": ["src/a.mp4"]}]
```

## Dónde se midió
| Episodio | Firma | Posdata |
|---|---|---|
| Thor | 126–127, apilada a todo el ancho; antes, 3 s de negro | 134.2 al final |
| Peter B. | 134.4, cursiva sobre la toma | 140.8, sobre fondo oscuro |
| Miles | 139.4, amarilla, con una flecha al personaje | 147 al final |
| Mob | 124.8 | 136.6 al final |
| Thorfinn | 126.2, con línea roja | 139.2, solo el «Ah,» |
| Askeladd | 131.2, sobre negro, con línea roja | No lleva |

Junto a la firma casi todas meten el llamado a comentar. Esa parte la cubre [`recomendacion-dia-n-cartel`](../recomendacion-dia-n-cartel/SKILL.md) o una `pj_escalera`.

## Medidas (Thor, 30 cuadros por segundo)
- «Ah,» mide 0.10 del alto; entra completo. La línea en máquina de escribir empieza 0.9 s después.
- A los 2 s se limpia el papel. Red, cuenta en dos renglones (el segundo en rojo), enlace tecleado, promesa y miniaturas entran cada 0.3 a 0.5 s.
- El cartel completo se queda 2 s.

## Reglas
- **La firma no cambia de un episodio a otro**; sí cambian el color, la toma y dónde cae. Eso hace serie.
- Deja la imagen sola cerca de un segundo antes de la firma. Es lo que la hace pesar.
- La frase no tapa la cara: mueve `y`.
- Una sola petición en la posdata. Si pides seguir, comentar y ver otro video, no hacen ninguna.
- Usa el nombre de la red en texto; si pones su logotipo, sigue sus reglas de marca.
- En Snoopy la firma es «quiero ser ese» y en Pingu no hay: se puede romper cuando el personaje lo pide.

## Parámetros
| Pieza | Claves |
|---|---|
| `pj_firma` | `src` (sin ella, fondo liso), `silencio`, `frase`, `tiempos`, `apilada`, `y`, `alto`, `oscurece` |
| `pj_posdata` | `ah`, `teclea`, `teclea_en`, `cambio`, `red`, `cuenta`, `enlace`, `promesa`, `miniaturas` (hasta 3), `paso` |

**Formatos.** En 16:9 las miniaturas se apilan a la derecha en vez de ir en fila abajo.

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
