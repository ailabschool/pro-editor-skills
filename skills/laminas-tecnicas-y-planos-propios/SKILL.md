---
name: laminas-tecnicas-y-planos-propios
description: "Úsala cuando un video vertical necesita explicar una idea con un dibujo técnico que se traza sobre negro (margen, tres candados, mínimo privilegio, ley de Goodhart, sistema Elo, dos caminos) o una toma que ningún banco da con licencia libre: 42 planos propios hechos con código (servidores, código, tableros, circuitos, redes, túneles, planetas, nebulosas, agujero negro trazado rayo por rayo); en 9:16. Necesita Python (OpenCV, Pillow, NumPy, cairocffi), gcc y ffmpeg; trae ejemplo reproducible."
---

# Láminas técnicas y planos propios

Dos cosas que se hacen con código y no dependen de la licencia de nadie: **láminas** que se dibujan con línea fina sobre negro, y **tomas de fondo** calculadas.

![Nueve láminas y doce planos propios, con su nombre o su número](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/laminas-tecnicas-y-planos-propios.mp4), «Las llaves»: una idea completa hecha solo con esta skill (`scripts/examples/laminas_y_planos/muestra.py`).

## Antes de usarla: para que te salga igual

1. `pip install opencv-python numpy pillow cairocffi`, **ffmpeg** y **gcc**. Las dos piezas en C (`c/hoyo.c`, `c/clips.c`) se compilan solas la primera vez, para tu procesador.
2. `python3 scripts/examples/laminas_y_planos/demo.py hoja hoja.jpg` y compáralo con la muestra. `catalogo.py`, en la misma carpeta, vuelve a sacar `formatos.jpg`.
3. **Solo 9:16** (1080×1920, 24 fps). `MARCA="tu marca"` cambia el rótulo de las láminas.

## Láminas
```python
import sys; sys.path.insert(0, "scripts/kit/terminal")
from terminal import *
v = Term("mi_video")
v.escena(0, 2.4, trazo2.candados, [("solo puede leer", "datos reales", .3), ("pide permiso", "para borrar", 1.2)], [([("dos", .1), ("candados", .3)], .212, 110)])
v.fin(2.4); v.main()
```

| Lámina | Explica |
|---|---|
| `trazo2.rayos(filas, t0, d)` | La luz que se dobla junto a un agujero negro (trayectorias calculadas) |
| `trazo2.elo(filas, t_base, t_f, t_d)` | Ganarle al fuerte da +29; al débil, +3 (cuentas exactas, k = 32) |
| `trazo2.pista(filas, t_dos, et=[("mismo coche", t)])` | Comparar en igualdad de condiciones |
| `trazo2.margen(precio, [(concepto, monto, t)], filas, t_fin)` | El precio al que se le caen rebanadas |
| `trazo2.candados([(grande, chico, t)], filas)` | Reglas que se cierran una por una |
| `trazo2.medida(filas, t_meta)` | Ley de Goodhart: la medida sube y lo que querías se cae |
| `trazo2.llavero(t_quita, filas, n, queda)` | Mínimo privilegio: se caen todas las llaves menos una |
| `trazo2.dos_caminos("largo", "atajo", filas, t_a, t_b, meta=)` | Dos rutas a la misma meta |
| `trazo2.expendedora(filas, [tiempos], t_num, num)` | Una máquina que suelta productos y cuenta |

**Una lámina nueva son diez líneas**: `balanza()` en el ejemplo. Se dibuja en función de `t` con `z.l` (línea), `z.arc`, `z.pt`, `z.rr` (rectángulo redondo), `z.et` (etiqueta), `z.cota` y `z.llama` (llamada con punto y codo); `P(t, inicio, duración)` va de 0 a 1.

## Planos propios
Se piden por número, como un clip más: `v.clip(0, 900001, 0.5, "none")`, o con la frase encima: `v.toma(0, 1.2, 900001, filas)`. Cada uno se calcula una sola vez (unos 2 minutos con 2 núcleos) y queda guardado en `$PROPIOS/mk/`.

| Ids | Qué son |
|---|---|
| 900001–900007 | Pasillos de servidores: azul, cian de cerca, rojo de ataque, a oscuras, ámbar, luces de cerca, con giro |
| 900011–900013 · 900021–900025 | Túnel de código · código que corre |
| 900031–900034 · 900041–900042 | Tableros de datos inventados · placas de circuito |
| 900051–900053 · 900061–900063 | Red de nodos · túneles de neón |
| 900071–900073 · 900091–900095 | Vuelo sobre un planeta · planetas y lunas |
| 900081–900084 · 900101–900103 | Nebulosas · agujero negro |

`python3 scripts/kit/terminal/propios.py hoja hoja.jpg 900001 900061` los enseña sin calcular el clip entero. Para agregar uno: una función en `propios.py` que devuelva `lambda i, t: imagen` y su número en `L`.

**Agujero negro** (`v.hoyo`, o `hoyo.cuadro(t, incl, zoom)`): cada rayo se integra en la métrica de Schwarzschild y el disco se ve por arriba y por abajo por la curvatura, no por truco. `incl` 8 = casi de canto, 25 = más de arriba. No es de ninguna película: no lo llames por el nombre de una.

## Reglas
- De 3 a 5 láminas por video. Empiezan con algo ya dibujado: una lámina vacía medio segundo se siente como error.
- Naranja solo para lo que importa.
- Los tableros traen números inventados: que no parezcan el dato de la voz.
- Antes de una lámina quieta, dos o tres cortes rápidos: el contraste la vende.

**Nivel de paridad**: estilo propio; no reproduce un reel medido.
