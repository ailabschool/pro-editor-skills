---
name: escenas-neon-de-datos
description: "Úsala cuando un video necesita enseñar una relación y no hay toma que la muestre: 24 escenas dibujadas en neón sobre negro (cifra que rueda, de cien solo nueve, cuello de botella, uno que reparte, carriles, antes y después, línea que se cae, deriva, puerta que se abre, ventanas en error, hoja que se tritura, señal entre ruido, línea de tiempo, ciclo, capas…), cada una con su frase palabra por palabra y su sonido; en 9:16 y 16:9. Se piden con una línea de Python y tus datos. Necesita Python (OpenCV, Pillow, NumPy, cairocffi), gcc y ffmpeg; trae ejemplo reproducible."
---

# Escenas neón de datos

Cada escena dice **una** cosa en dos segundos: crece, se atora, se reparte, se desvía. Le das la frase y tus datos; sale el plano dibujado, con la letra entrando al ritmo de la voz y el sonido de lo que pasa. No lleva clips de nadie.

![Las 24 escenas en vertical, con su nombre](formatos.jpg)

[La misma lámina en horizontal](formatos_169.jpg) · **Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/escenas-neon-de-datos.mp4), «Un lunes normal», nueve planos con ocho escenas distintas.

```python
import sys; sys.path.insert(0, "scripts/kit/terminal")
from terminal import *
import datos
v = Term("mi_video", palabras="palabras.json", voz="voz.wav")          # sin voz: Term("mi_video") y tiempos en segundos
v.dato(0, 2.2, datos.contador, "un *lunes* normal", "mensajes sin leer", b=4096)
v.dato(2.2, 4.4, datos.embudo, "entran *setenta*", "salen siete", ent=70, sal=7)
v.fin(4.4); v.main()                                                   # edl | hoja archivo.jpg | (nada) = mi_video/mi_video.mp4
```

`FORMATO=16:9 python3 mi_video.py` arma la misma pieza en horizontal, sin tocar el guion.

## Antes de usarla: para que te salga igual

1. `pip install opencv-python numpy pillow cairocffi`, más **ffmpeg** y **gcc** en el PATH.
2. `python3 scripts/examples/escenas_datos/catalogo.py catalogo.jpg` debe salir igual que `formatos.jpg`.
3. `python3 scripts/examples/escenas_datos/demo.py hoja hoja.jpg` enseña los cuadros del ejemplo sin renderizar el video. Luego sin `hoja`, y óyelo.
4. La primera vez cada escena tarda de 5 a 40 s; después sale de la caché (`PROPIOS=carpeta` cambia dónde se guarda).

## Las 24 escenas

Todas empiezan con `(dice, pie, …)`: la frase y un renglón chico que entra después. Los tiempos (`t…`) son segundos desde que empieza la escena.

| Escena | Qué cuenta | Úsala cuando la voz dice | Parámetros |
|---|---|---|---|
| **Cantidades** | | | |
| `contador` | Una cifra que sube o baja de golpe | «cuatro mil», «ya no queda nada» | `a`, `b`, `t0`, `t1`, `pre="$"`, `suf="%"`, `col`, `col_fin` |
| `rejilla` | De tantos, solo unos cuantos | «de cada cien, nueve» | `n`, `k`, `cols`, `t_k`, `cifra=("9", t)`, `on`, `off` |
| `crono` | Cuánto tiempo se va | «en veinte minutos», «todo el día» | `a`, `b` en minutos, `fmt="hm"` o `"n"`, `unidad`, `t0`, `t1` |
| `tablero` | Avisos que se aceleran hasta marear | «no paran de escribir» | `msgs`, `t_ac`, `vmax`, `quien`, `cifra=(tope, t)` |
| **Comparar y decidir** | | | |
| `tarjetas` | Una lista que se palomea o se tacha | «esto sí, esto no» | `items=[(texto, True/False/None, t, detalle)]`, de 2 a 5 |
| `versus` | Dos lados frente a frente | «antes… ahora…» | `A`, `B` = `dict(titulo, valor, nota, t, col)`, `clips=(ruta, ruta)`; no lleva `dice` |
| `ruteo` | Cada cosa cae en su carril | «esto hoy, esto después» | `tareas=[(texto, t, carril)]`, `carriles` (2 o 3), `cols` |
| `puerta` | Rebotan hasta que se abre para uno | «no te dejaban entrar» | `golpes=[t…]`, `t_abre` o `None`, `quien`, `etiqueta` |
| **Flujo** | | | |
| `embudo` | Entra más de lo que sale | «se hace fila», «se atora» | `ent`, `sal` por segundo, `rot=("entra", "sale")` |
| `enjambre` | Uno reparte a muchos, o todos se juntan | «no lo haces solo» | `n`, `t_split`, `centro`, `etiquetas=[(texto, t)]` con `n` ≤ 6, `junta=(t, texto)` |
| `ventanas` | Todo abierto y todo se cae | «se cayó el sistema» | `nombres`, `t_cae`, `error` |
| `bucle` | Un ciclo que se acelera | «prueba, falla, repite» | `nodos=[(texto, t)]` de 3 a 5, `centro`, `vueltas` |
| **Cambio y rumbo** | | | |
| `grafica` | Venía para un lado y se voltea | «y de pronto se cayó», «por fin bajó» | `antes`, `despues` de 0 a 100, `t_cambia`, `cols`, `et=("sube", "se cae")` |
| `deriva` | Se desvía poco a poco sin que nadie lo note | «nadie revisó» | `t_d`, `meta`, `real` |
| `partitura` | Orden que se descompone | «todos a tiempo… hasta que no» | `t_mal`, `col` |
| `onda` | El sonido de verdad de un archivo | «escucha esto» | `wav`, `inn`, `cols` |
| `terreno` | Lo imaginado contra lo medido | «en el simulador», «en la calle» | `modo="malla"` o `"puntos"`, `col`, `vel`, `sendero` |
| `linea_tiempo` | Cuántos años pasaron | «tardó dieciséis años» | `a`, `b`, `hitos=[(año, texto, t)]`, `cuenta` |
| `entre_fotos` | Lo que el promedio esconde | «cada mes se veía bien» | `base`, `hoyos=[(posición, cuánto)]`, `t_curva`, `marcas`, `nota` |
| **Encontrar y revelar** | | | |
| `apilar` | Una señal que solo aparece al sumar | «no se veía en ninguna» | `t_sum`, `t_ap`, `et` |
| `triturar` | Algo se hace pedazos y se arma otra vez | «lo rompieron», «lo reconstruyó» | `doc` = foto o `dict(titulo, renglones, total)`, `fases=[("corta"/"arma"/"regada", t, duración)]` |
| `deducir` | Un dato tapado que queda a la vista | «sin que se lo dijeras» | `etiqueta`, `cifra`, `t_ded`, `final=(texto, t)` |
| `pila` | Lo de arriba depende de lo de abajo | «¿y quién lo sostiene?» | `capas` de arriba abajo (3 a 5), `t_base` |
| `dispersion` | De todas las opciones, la que conviene | «no es la más cara» | `puntos=[(x, y)]`, `buena=(x, y, texto)`, `ejes`, `t_ok` |

**La frase** (`dice` y `pie`): `"entran *setenta* al día"` entra palabra por palabra y lo que va entre asteriscos sale en naranja; `|` parte el renglón. `("texto", inicio, paso)` le da su tiempo. Con voz grabada, `v.W("entran setenta", t)` devuelve cada palabra con el segundo en que se dice.

## 16:9 y 9:16

No se recorta ni se le ponen barras: cada escena se acomoda.

- **Figura compacta** (`rejilla`, `crono`, `tarjetas`, `ruteo`, `puerta`, `embudo`, `deriva`, `triturar`, `bucle`, `pila`, `dispersion`): en vertical, frase arriba y figura al centro; en horizontal, frase en columna y figura al otro lado. `lado="izq"` la cambia de lado: altérnalo.
- **Figura ancha** (las demás): cruza el cuadro entero y la frase va arriba. `versus` parte arriba y abajo en vertical, izquierda y derecha en horizontal.

`FORMATO` se lee al importar: un formato por corrida.

## Reglas

- **Una escena, una idea.** Si necesitas dos frases para explicarla, son dos escenas.
- De 1.8 a 2.6 s cada una, con algo que cambie a la mitad: la cifra llega, la puerta se abre, la línea se cae.
- No pongas seguidas dos de la misma familia ni dos veces la misma, salvo para cerrar el círculo (el ejemplo abre y cierra con `contador`).
- Tres o cuatro dibujadas seguidas, luego una toma real o un plano propio (`v.toma`). Un video entero de láminas cansa.
- **Rojo es problema, verde es resuelto, naranja es lo que importa.** Si bajar es bueno, voltea `cols` en `grafica`.
- Etiquetas de dos palabras o menos. Un texto largo encoge la letra y en el teléfono se pierde.
- Un número inventado se avisa («ejemplo») y nunca se mezcla con uno real en la misma escena.
- `partitura`, `tablero` y `ventanas` traen fallas y sacudidas cortas: no las encadenes.

## Errores comunes

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| La escena arranca vacía | La frase entra tarde | `("texto", -.1, .1)`: ya está escrita en el primer cuadro |
| La cifra llega después de la palabra | `t1` en automático | `t1=v.R("cuatro mil", t)` la amarra a la voz |
| `ruteo` se encima | Demasiadas tareas por carril | Cuatro por carril como máximo |
| Se ve apagada en el teléfono | Colores a media luz | Usa los del kit: `VE`, `RO`, `NA_`, `CI`, `RS`, `MO`, `AM` |
| Sale en vertical aunque pediste 16:9 | `FORMATO` se puso después de importar | Ponlo en el entorno, antes de correr |

## Qué hay en la skill

- `scripts/kit/terminal/datos.py`: las 24 escenas. `pulso.py`: la cama musical sintetizada, con caídas y silencios (`pulso.haz("cama.wav", 18, bpm=120, caidas=[2], calla=[(7.5, 8)])`). `cine.py` es el lienzo; `pieza.py` y `terminal.py`, los tiempos y la mezcla.
- `scripts/examples/escenas_datos/`: `demo.py` (la muestra) y `catalogo.py` (la lámina).
- Una escena nueva: copia `crono`, que es la más corta. `fig(z, i, t)` dibuja en función del segundo y `_neon(…)` pone frase, luz y caché.

Va con `modo-terminal-y-monitores` y `laminas-tecnicas-y-planos-propios`: comparten motor y se mezclan en la misma pieza.

**Nivel de paridad**: estilo propio; no reproduce un reel medido.
