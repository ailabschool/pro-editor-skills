---
name: granja-render-por-tramos
description: Úsala cuando un render por código tarda demasiado, se corta a la mitad, choca con un límite de tiempo o hay que rehacer solo unos segundos, para renderizar en paralelo por tramos, reanudar donde se quedó, unir con el audio y, si hace falta, llevar el trabajo a otra computadora más rápida. Sirve con módulos de Python y con los EDL de Pro Editor. Necesita Python (OpenCV, NumPy) y ffmpeg.
---

# Granja de render por tramos

El video se parte en tramos de 36 cuadros. Varios procesos los toman de una fila y cada tramo terminado queda en disco. Si algo se corta, **repites el mismo comando** y sigue con lo que falta.

![Dos corridas del mismo comando: la primera se cortó con 2 tramos hechos; la segunda hizo los 7 que faltaban](ejemplo.jpg)

```bash
K=<carpeta de esta skill>/scripts
python3 $K/granja.py mi_video.py --revisa                              # ¿cada cuadro depende solo de su número?
python3 $K/granja.py mi_video.py --n 4                                 # renderiza lo que falte
python3 $K/granja.py mi_video.py --wav mezcla.wav --sale final.mp4     # une con el audio y cuenta los cuadros
python3 $K/granja.py mi_video.py --borra 12.0 15.5                     # rehace solo ese pedazo
python3 $K/granja.py mi_video.py hoja hoja.jpg --cada 12               # hoja de cuadros en paralelo
python3 $K/granja.py edl.json --wav mezcla.wav --sale final.mp4        # un EDL de Pro Editor
```

## Antes de usarla

1. `pip install opencv-python numpy` y **ffmpeg** en el PATH.
2. `python3 scripts/prueba.py` debe terminar en «Todo listo». Corta un render a la mitad, lo reanuda y lee en el MP4 el número de cada cuadro: están todos, una vez y en orden.
3. **Tu módulo** debe tener `arma()`, que devuelve un objeto con `.total` (cuadros), `.cuadro(g)` (imagen BGR) y, si no son 24, `.fps`. Los de `montaje-racimo-palabra-exacta` ya cumplen; los EDL también.
4. **Corre `--revisa` una vez.** Si un cuadro cambia según el orden en que se pide (contadores que se acumulan, azar sin semilla), se verán saltos en las uniones.

## Cuánto poner

| Opción | Regla |
|---|---|
| `--n` | Núcleos **físicos**, no hilos. Cada proceso carga sus clips: calcula 0.5 a 1 GB por proceso y baja `--n` si la memoria no alcanza |
| `--seg 120` | Si tu terminal corta los comandos largos: se detiene solo antes, sale con código 3 y repites |
| `--tramo 36` | 1.5 s a 24 cuadros. Más chico pierde menos al cortarse; más grande aprovecha mejor el arranque |
| `--crf-tramo 13` · `--crf 19` | Tramos casi sin pérdida y compresión final una sola vez |

Para que siga solo hasta terminar: `until python3 $K/granja.py mi_video.py --seg 120; do [ $? -eq 3 ] || break; done`

## Cambios de última hora

- **Cambió una escena:** `--borra desde hasta` y se rehacen solo esos tramos.
- **Cambió la duración:** se niega a mezclar versiones; usa `--nuevo`.
- **Cambió solo el audio:** repite el comando con `--wav`; no se renderiza nada.

## Llevarlo a otra computadora

```bash
python3 $K/traza.py mi_video.py --raiz ~/proyecto                          # qué archivos usa de verdad
python3 $K/empaca.py mi_video.traza.json --raiz ~/proyecto --sale envio/   # partes de 24 MB, solo lo nuevo
python3 $K/empaca.py --abre envio/ --raiz ~/proyecto                       # allá: revisa cada parte y desempaca
```

`traza.py` arma el video, pide cuadros salteados y anota cada archivo que se abre: nada se adivina. Si un clip sale solo unos cuadros, baja `--cada`. Usa rutas relativas al módulo; lo que esté fuera de la raíz se avisa y no viaja.

## Cuando varios comparten una máquina

`turno.sh` hace fila para que dos renders pesados no se encimen:

```bash
bash $K/turno.sh previa python3 …      # dos a la vez
bash $K/turno.sh final  python3 …      # de uno en uno
bash $K/turno.sh audio  python3 …      # otra fila, de uno en uno
```

## Si algo sale mal

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Se ve un salto cada 1.5 s | El cuadro depende del anterior | `--revisa`; usa azar con semilla por número de cuadro |
| «Los tramos son de otra versión» | Cambió la duración o el tamaño de tramo | `--nuevo` |
| Un cambio no aparece | El tramo viejo sigue en disco | `--borra desde hasta` |
| «ERROR en el tramo 7» | Tu escena falla en ese cuadro | Pide ese cuadro solo, corrige y repite el comando |
| Va más lento con más procesos | Memoria llena o hilos en vez de núcleos | Baja `--n`; en OpenCV, `cv2.setNumThreads(1)` |
| «FALLA: debían ser N» | Un tramo quedó incompleto | Bórralo con `--borra` y repite |
| Allá falta un archivo | No se abrió en los cuadros muestreados | `traza.py --cada 4`, o `empaca.py … --mas archivo` |
| «filter» no existe al desempacar | Python muy viejo | Python 3.12, o 3.11.4 o más nuevo |

## Ejemplo

`scripts/ejemplo/cuenta.py`: 300 cuadros por código, cada uno con su número escrito y en código de barras. La imagen de arriba salió de `mapa.py` con la bitácora de esa prueba.
