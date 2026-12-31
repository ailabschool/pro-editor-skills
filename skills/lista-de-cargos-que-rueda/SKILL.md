---
name: lista-de-cargos-que-rueda
description: "Úsala para que una lista larga ruede por código como créditos junto al retrato fijo de un personaje: acusaciones, defectos, pretextos o virtudes, en broma y en serio, con el último renglón quieto al centro en color de acento para que cambie el sentido; en 9:16 o 16:9. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Lista de cargos que rueda

Pieza `pj_cargos`. A un lado, el personaje quieto con un rótulo; al otro, todo lo que se dice de él, rodando. Sirve cuando leer la lista uno por uno cansaría: la voz dice lo importante y el resto se acumula a la vista.

```json
{"scene": "pj_cargos", "dur": 118, "clean": true, "src": {"src": "src/retrato.mp4", "foco": [0.5, 0.575], "zoom": 3.4}, "rotulo": "acusado",
 "lista": ["Cobarde", "No se formó", "Ni lo intentó", "Prefiere a su locomotora", "Buen maquinista,|eso sí"], "marca": [4]}
```

## Dónde se midió
Mob, 22.8–30.2. Sigue «pero es una gran persona»: la lista prepara el giro.

## Medidas
Retrato de 0.35 del ancho a la izquierda; lista centrada en la mitad derecha, letra chica (0.03–0.036 del ancho), 7.4 s de principio a fin.

## Reglas
- Mezcla verdad y broma. **El último renglón cambia el sentido**, va en acento y se queda al centro.
- De 6 a 12 renglones de 1 a 4 palabras.
- No todos leerán la lista completa. Lo que hace falta para entender la historia se dice en la voz.
- Una por video, y después una toma casi sin texto.
- El retrato no se mueve: si también se mueve, no se lee nada.

## Parámetros
| Clave | Qué hace |
|---|---|
| `src` (`foco`, `zoom`) | El retrato fijo |
| `rotulo` | Una palabra debajo del retrato |
| `lista`, `marca` | Renglones (con `\|` cortas) y cuáles van en acento |
| `alto`, `reposo` | Tamaño de letra y cuadros quietos al final |
| `piel` | `papel` (por omisión) o `noche` |

**Formatos.** En 16:9 el retrato crece a 0.62 del alto y la lista corre a su derecha.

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
