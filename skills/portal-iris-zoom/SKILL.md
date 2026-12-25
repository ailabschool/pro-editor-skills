---
name: portal-iris-zoom
description: "Úsala para editar por código el efecto «portal en el iris» con un ojo filmado en macro: la pupila se vuelve ventana a otra imagen, crece, corta a una ráfaga de tomas de 2 o 3 cuadros, regresa a la pupila, el ojo parpadea y vuelve a abrirse a otro mundo; para ganchos, recuerdos, sueños o cambio de escena; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Portal en el iris (zoom a la pupila)

**La ventana es la pupila**: mismo centro y mismo radio. El ojo se agranda anclado en ella y lo que hay detrás corre vivo. Medido
cuadro por cuadro en un reel de 7.3 s; el ejemplo lo aplica a tomas filmadas y le suma una segunda zambullida.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/portal-iris-zoom.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Lo que hace que se vea de editor profesional

1. **Un ojo filmado, nítido y con la pupila limpia.** Un ojo dibujado o borroso echa a perder todo lo demás.
2. **Todo rima con el iris**: anillos de agua, chispas, luces en rayos, un túnel redondo. El centro del motivo cae en la pupila.
3. **Tintas sacadas del propio ojo**: oro y plata en la ráfaga; un solo color frío para la segunda zambullida.
4. **Una idea**: primero todo compite por la mirada; después del parpadeo queda una sola cosa.
5. **El último cuadro es el primero**: se repite sin corte.

## Antes de usarla: para que te salga igual

1. `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Trae el material**: `python3 scripts/kit/material.py scripts/examples/portal_iris` (12 cortes de Mixkit; su licencia no permite repartirlos sueltos).
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/portal_iris` debe terminar en «Todo listo».
4. **Con tu ojo**: mide el centro de la pupila en varios segundos del clip y ponlos en `PUPILA`; mide su radio y ponlo en `r_clip`.
5. **Mira antes de renderizar**: `python3 scripts/kit/proedit.py edl.json --sheet hoja.jpg --every 4 --escala 0.4`.
6. **Mide destellos**: `python3 scripts/kit/destellos.py edl.json`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | Mixkit no permite repartir el clip | corre `material.py`, o pon tu clip con ese nombre |
| La ventana no coincide con la pupila | `PUPILA` o `r_clip` mal medidos | revísalos con `--still` en el cuadro donde se abre |
| Se ve una orilla en espejo | moviste `cam.x` o `cam.y` sin escalar | sube `cam.s`: el margen es (s − 1) / 2 |
| El ojo se ve lavado | macro con mucha luz | `gamma` 1.6–1.9 y `luz` que caiga hacia las orillas |

```bash
cd scripts/examples/portal_iris
python3 build_edl.py                     # edl.json (16:9) y edl_ailab.json
python3 build_edl.py --formato 9:16      # edl_916.json y edl_ailab_916.json
python3 ../../kit/proedit.py edl.json salida.mp4      # 13.1 s, sin texto en pantalla
```

## Escenas del ejemplo «Un parpadeo»

| Cuadros | Qué pasa |
|---|---|
| 0–24 | ojo abierto, respira +3 % |
| 25–27 | la pupila parpadea blanco, negro, blanco |
| 28–60 | la ventana crece; imagen nueva cada 2 o 3 cuadros, aquí sí en positivo y negativo |
| 61–133 | ráfaga a cuadro completo: once tomas de 5 a 9 cuadros, cada una en 2 o 3 estados (tinta o tamaño) |
| 134–165 | la imagen regresa a la pupila |
| 171–182 | parpadeo filmado, a su velocidad |
| 194–255 | segunda zambullida: un solo plano, un túnel que se abre |
| 256–284 | el túnel a cuadro completo, hacia la luz |
| 285–314 | el párpado se abre y llega al primer cuadro |

## Reglas medidas

| Regla | Valor |
|---|---|
| Empuje | el radio crece lineal, cerca de +0.0235 lados cortos por cuadro; regreso −0.0195 |
| Corte a cuadro completo | en radio **0.77**: la ventana no llega a tapar el cuadro |
| Cadencia | 2 o 3 cuadros por estado, 5 a 9 por toma |
| Entre estados | cambia tinta, signo o escala (×1.1–1.4), nunca las tres |
| Borde | duro, sin aro ni brillo; `dentado` 0.003 (con 0.012 o más se ve poligonal) |
| Regreso | frena en seco y espera antes de parpadear |

## Técnica → cómo se pide

Escena `{"scene": "ip_portal", "dur": N, ...}` (plugin `scripts/kit/fx/ip_portal_iris.py`).

| Técnica | Clave |
|---|---|
| Ojo filmado | `"ojo": {"src": "src/ojo.mp4", "reloj": [[cuadro, segundo], …], "pupila": [[segundo, x, y], …], "r_clip": .096, "r_pantalla": .108, "cx": .495, "cy": .48}` |
| Elegir cuándo parpadea | `reloj`: detén, acelera o salta el clip mientras la ventana lo tapa |
| Ojo desde foto o por código | `"ojo": {"src": "ojo.jpg", "centro": [x, y], "r_pupila": r}` · `"ojo": {}` |
| Zoom | `"radio": [[cuadro, r], …]` en lados cortos |
| Ventana y cuadro completo | `"ventana": [[25, 166], [194, 256]]`, `"lleno": [[61, 134], [256, 285]]` |
| Toma viva dentro de la pupila | `{"gen": "toma", "src", "in", "desde", "speed", "cam", "tono", "look", "var": "pos" o "neg"}` |
| Un motivo de la ráfaga | `motivo(f, toma, (cuadros, tinta, signo, escala), …)` en `build_edl.py` |
| Látigo vertical de piel a ojo | `"pan": [[cuadro, altos], …]` (el reel lo usa; pide piel arriba del ojo) |
| Aro de color (opcional) | `"borde": {"color": "#ff7a1a", "px": 0.007, "brillo": 0.5}` |

Siguen disponibles los generadores por código (`marmol`, `venas`, `malla`, `rayosx`…): sirven de acento, no de sustituto de la toma.

## Destellos (léelo antes de publicar)

El reel alterna positivo y negativo a cuadro completo durante dos segundos: puede lastimar a personas fotosensibles. Aquí el negativo
rápido vive solo dentro de la ventana chica; a cuadro completo hay uno, y la ráfaga cambia de tinta entre tomas oscuras. Ninguna versión
pasa de **3 destellos en un segundo** según `kit/destellos.py`.

## Errores comunes

- Más de dos zambullidas: a la tercera ya es truco.
- Tomas claras seguidas de tomas oscuras a cuadro completo.
- Motivos sin centro: la ventana parece un recorte cualquiera.
- Aro, brillo o sombra en el borde.

## Formatos: 16:9 y 9:16

En 16:9 se ve el ojo completo con párpados. En 9:16 el iris llena el ancho y la pupila mide 0.192 lados cortos; cada toma tiene su propio encuadre.

## Versión AI Lab School

`edl_ailab.json` y `edl_ailab_916.json`: tintas en naranja `#ff7a1a`, «Todo compite por tu mirada.» al abrir y «Elige una sola cosa.» en el parpadeo.

## Qué cambió en esta versión

- Ojo filmado y ráfaga de tomas reales; antes el ojo era dibujado y la ráfaga eran grabados y gráficos.
- El plugin acepta ojo en video con reloj y pupila medida, tomas vivas y varias ventanas.
- Segunda zambullida, parpadeo real y cierre en bucle. No lleva el látigo del reel: el clip no trae piel suficiente arriba.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien un plano cerrado de la cara, para que el ojo ya esté ahí; después, la imagen que estaba dentro de la pupila, a cuadro completo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Pregunta.** Antes de entrar a la pupila: la pregunta.
   ```json
   {"pieza": "pregunta", "dur": 54, "texto": "¿Qué *ves* cuando miras?", "piel": "portal-iris-zoom"}
   ```
2. **Dato.** Al salir, dale un segundo quieto con una sola cifra.
   ```json
   {"pieza": "dato", "dur": 60, "valor": 3, "sufijo": "", "texto": "segundos sin *parpadear*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "portal-iris-zoom"}
   ```
3. **Puente sin palabra.** Encadena otro ojo: el círculo tapa y destapa.
   ```json
   {"puente": "", "dur": 14, "piel": "portal-iris-zoom"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "portal-iris-zoom", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua portal-iris-zoom
python3 scripts/kit/bloques.py --combina portal-iris-zoom
```

- **Pega directo con**: `montaje-documental-hipercorte`, `subtitulo-repartido-en-pantalla`, `montaje-tipografia-gigante`, `montaje-tarjetas-apiladas`, `cinematographic-text`.
- **Con puente**: `montaje-relleno-fractal`, `glitch-onirico-terminal`, `subtitulado-luminoso`.
- **Evita juntarla con**: `comic-edit`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
