---
name: pila-de-fotos-que-crece
description: "Úsala para hacer por código un video sin texto en el que carteles, recortes, fotos o clips chicos caen sobre negro uno encima de otro, de un lado al otro, hasta formar una mancha redonda; luego se van de las orillas al centro y queda uno solo, el que importa. Convierte cualquier foto en fotocopia, umbral, trama o duotono para que parezca gráfica y no álbum; para portafolios, lanzamientos, fanzines, resúmenes del año o recuerdos; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Pila que crece

Una mesa entera de recortes sobre negro y, al final, una sola imagen. No lleva subtítulo: el remate es cuál se queda.

Referencia medida: reel `DWgf2aEgSBb` (1440×1080, 30 cuadros, 10.6 s, 40 piezas). Solo lo visual; la partitura completa está en [PARTITURA.md](PARTITURA.md).

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala**: `pip install opencv-contrib-python numpy pillow` y **ffmpeg** en el PATH.
2. **Material del ejemplo**: ya viene en `examples/pila_fotos/src` (33 imágenes de dominio público). No hay nada que bajar.
3. **Comprueba tu máquina**: `python3 kit/verificar.py examples/pila_fotos` debe terminar en «Todo listo».
4. **Con tu contenido**: copia `build_edl.py` y cambia `ORILLA` (36 piezas), `CENTRO` (5) y `QUEDA`.
5. **Mira antes de renderizar**: `python3 kit/proedit.py edl.json --still 110 pila.png` (la mancha completa) y `--sheet hoja.jpg --every 14 --escala 0.4`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Parece álbum familiar o banco de imágenes | Fotos a color, tibias y con varias personas | `trata` en casi todas; deja a color solo 3 o 4 (ojos, piel) |
| Parece cuadrícula o mural | Piezas del mismo tamaño y sin encimarse | `w` de .17 a .23 del lado corto, proporciones .7 a 1.25, cada una tapa un tercio de otra |
| No se entiende nada | Cada pieza tiene muchas cosas | Un solo elemento por pieza: un ojo, una mano, un animal, una palabra. Sube `zoom` |
| Se ve sucia, llena de puntos | Demasiado `toner` | .25 a .5; el polvo va en manchones, no parejo |
| La letra parece logotipo | Está centrada y completa | Que se salga por una orilla o vaya parada (`giro: 90`) |
| Hoyos negros en medio | Pocas piezas o muy chicas | 36 de orilla y 5 de centro; sube `w` |

## Reglas medidas
1. **Una idea las une**. En el ejemplo, todas miran hacia arriba y lo que queda es lo que miraban.
2. **Paleta**: dos tercios en blanco y negro quemado; el resto, colores que aparecen una o dos veces: cian, cobalto, rojo, un amarillo, un verde.
   Media del video: luz 17, contraste 75, saturación 12, calidez 0.
3. **Caen en barrido**, por columnas de izquierda a derecha (en vertical, de arriba a abajo), una cada 2–3 cuadros; aparecen enteras: 1.10 → 1.03 → 1.00.
4. **Las últimas 6 son grandes y van al centro.** La última es la que se queda, y ya no la tapa nadie.
5. **Mancha** de 1.30 × 0.84 del alto; en vertical, .95 del ancho y del 10 al 82 % del alto.
6. **Quieta muy poco**: 7 a 14 cuadros.
7. **Se va en cerco** (`retiro: "cerco"`): primero la orilla más vieja, cada vez más despacio (6 → 15 cuadros); luego la orilla nueva de golpe (1–6);
   al final el centro (2–5). El freno hace que la gente busque qué cambió.
8. **Queda una**, ladeada −1.6°, que se acerca y se va a negro. Que sea la más callada: sin color y con una forma simple.

## Receta
```json
{"scene": "pf_pila", "dur": 378, "queda": -1, "centro": 5, "empieza": 2, "cada": 2.45, "quieto": 14, "retiro": "cerco", "gira": -1.6, "acerca": 2.35, "acerca_dur": 42,
 "items": [
  {"src": "src/polilla.jpg", "x": 0.3, "y": 0.7, "w": 0.2, "ar": 1.0, "cx": 0.5, "cy": 0.3, "zoom": 1.75, "trata": {"tipo": "umbral", "tinta": "#08080a", "papel": "#ffe60a", "corte": 0.45}},
  {"papel": "#c40d0d", "x": 0.8, "y": 0.3, "w": 0.2, "ar": 0.8, "letras": [{"t": "1883", "font": "rd/Anton-Regular.ttf", "size": 0.5, "x": 0.3, "giro": 90, "color": "#08080a"}]},
  {"src": "src/eclipse.jpg", "x": 0.5, "y": 0.5, "w": 0.29, "trata": {"tipo": "tinta", "tinta": "#040405", "papel": "#ffffff", "corte": 0.4}}]}
```

## Parámetros
| Clave | Qué hace | Por defecto |
|---|---|---|
| `items[]` | `src` (foto o clip) o `papel` (color); `in`, `x`, `y` (fracción del cuadro), `w` (fracción del lado corto), `ar`, `cx`, `cy`, `zoom`, `giro`, `espejo` | — |
| `trata` | `tipo`: `fotocopia` · `umbral` · `trama` (punto de periódico) · `tinta` (degradado suave) · `color`; `tinta`, `medio`, `papel`, `corte` (0–1), `negativo`, `corrida` (la hoja se movió en el cristal), `trama`, `toner` | sin tratar |
| `formas[]` | `disco` · `aro` · `cruz` · `rayo` · `barra` · `mancha`; `x`, `y`, `r` o `w`/`h`, `color`, `giro`, `grosor`, `multiplica` | — |
| `letras[]` | `t`, `font` (ruta dentro de `kit/fonts`), `size` (del ancho de la pieza), `x`, `y`, `color`, `giro`, `estira`, `resplandor` (letrero encendido) | — |
| `queda`, `centro` | índice de la que se queda (−1 = la última) y cuántas del final van al centro | 0, 5 |
| `empieza`, `cada`, `quieto` | primer cuadro, cuadros entre caídas y pausa | 4, 2, 36 |
| `retiro`, `salida` | `cerco` · `inverso` · `como_llegaron` · lista de índices; intervalos | `inverso` |
| `caida`, `sombra` | escalas al aterrizar; `{alfa, dy, suave}` | [1.10, 1.03]; .45, .008, .009 |
| `acerca`, `acerca_dur`, `gira`, `fundido` | cierre | 1.22, 60, 0, 20 |

Los clips en movimiento se usan sin `trata`; con `trata` se toma un cuadro fijo (`in`). En la referencia casi todo está quieto.

## Errores comunes
- Fotos de gente sonriendo: se vuelve comercial.
- Retirar a ritmo parejo o solo acelerando: el freno del principio es parte del truco.
- Poner subtítulo encima. Las letras viven dentro de las piezas.
- Repetir una imagen completa. Si vuelve, que sea otro recorte y otro color.

**Nivel de paridad**: hoja lado a lado con el reel: luz 16 / 17, contraste 69 / 75, saturación 9 / 12, calidez 0 / 0, movimiento .9 / .7. Barrido, tamaños y horario
de salida medidos cuadro a cuadro. Por debajo: la referencia mezcla fotografía de moda actual y aquí todo es grabado, museo y letra, así que se siente más antigua.

## Formatos: 16:9 y 9:16
`python3 build_edl.py` escribe `edl.json` y `edl_916.json`: en vertical el barrido baja en vez de correr a la derecha, y las piezas crecen 20 %.

![16:9 y 9:16](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/pila-de-fotos-que-crece.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.
