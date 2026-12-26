---
name: modo-terminal-y-monitores
description: "Úsala para contar por código algo que pasa adentro de una computadora en un video vertical: consola que se teclea, chat con un agente, tele de tubo con videocasetera, muro de monitores, alertas que se apilan, tabla de posiciones, base de datos que se borra, bitácora tachada y casete, cada escena con su propio sonido (foley CC0 o sintetizado); en 9:16. Necesita Python (OpenCV, Pillow, NumPy, cairocffi), gcc y ffmpeg; trae ejemplo reproducible."
---

# Modo terminal y monitores, con sonido por escena

La máquina habla en verde, la voz en blanco y lo importante en naranja. Sirve para seguridad, agentes, código, datos que se pierden y grabaciones. Todo se dibuja con código: no lleva clips de nadie.

![Diez escenas, cada una con su nombre](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/modo-terminal-y-monitores.mp4), «El respaldo que nadie probó»: una idea completa hecha solo con esta skill (`scripts/examples/modo_terminal/muestra.py`).

```python
import sys; sys.path.insert(0, "scripts/kit/terminal")
from terminal import *
v = Term("mi_video", palabras="palabras.json", voz="voz.wav")     # sin voz: Term("mi_video") y tiempos en segundos
v.consola(0, 2.6, [("$", "ls respaldos", .1), ("!", "SIN PERMISO", 1.7)])
v.fin(2.6); v.main()                                             # edl | hoja archivo.jpg | (nada) = mi_video/mi_video.mp4
```

## Antes de usarla: para que te salga igual

1. `pip install opencv-python numpy pillow cairocffi`, **ffmpeg** y **gcc** (el agujero negro y los planos propios se compilan solos la primera vez).
2. Corre el ejemplo: `python3 scripts/examples/modo_terminal/demo.py hoja hoja.jpg` y compáralo con la muestra. `catalogo.py`, en la misma carpeta, vuelve a sacar `formatos.jpg`. Luego sin `hoja`, y óyelo.
3. `MARCA="tu marca"` en el entorno cambia el nombre que sale en el mueble del monitor. `PROPIOS=carpeta` cambia dónde se guarda la caché.

**Solo 9:16** (1080×1920, 24 fps). Para 16:9 usa `pantalla-analogica-tubo-vhs-codigo`, que sí compone en los dos.

## Escenas
`t` y `fin` son segundos de la pieza. Los tiempos de adentro son segundos desde que empieza la escena, o **una frase**: entra cuando la voz la dice.

| Escena | Para qué | Parámetros |
|---|---|---|
| `v.consola(t, fin, L, filas)` | Pasos, órdenes, resultados | `L` = renglones (abajo) · `titulo` · `cps=34` letras por segundo · `falla=t` sacude |
| `v.dialogo(t, fin, turnos, filas)` | Chat entre persona y agente | `turnos=[("agente", "frase" o [(palabra, t)], VF, "palabras en naranja")]` |
| `v.codigo(t, fin, ["PALABRA"], t0, filas)` | La lluvia llena **la** palabra del video | `t_lleno` · `col` · `sy` estira las cortas |
| `v.tele(t, fin, [(contenido, t)], filas)` | «Mira esto» | `enc=0.` se prende · `entra=t` la cámara se mete · `sale=(t0, d)` se aleja · `apaga=t` · `osd="PLAY"` · `vcr="PLAY 0417"` |
| `v.muro(t, fin, [contenidos], filas)` | Cantidades | `cols=3` · `cam=[(t, columna, renglón, acercamiento)]` · `eventos=[(t, [índices] o "todos", contenido o "apaga")]` |
| `v.alertas(t, fin, [(título, texto, t)], filas)` | Permisos y avisos | `final=("alto", "¿BORRAR?", "pide permiso", t)` · `clip=(ruta, inicio, tono, ganancia)` |
| `v.podio(t, fin, [(nombre, valor, t)], filas)` | Posiciones | `sello=[(0, t, "FALSO")]` · `marca=(0, t)` · `titulo` |
| `v.borrado(t, fin, t0, d, filas)` | Datos contra reloj | `seg=9.` · `cab=("id", "cliente", "total")` |
| `v.expediente(t, fin, [renglones], t_tapa, filas)` | Lo que se oculta | `d=1.` · `sello=("BORRADO", t)` |
| `v.casete(t, fin, "etiqueta", "renglón", t_entra, filas)` | «Esto pasó en…» | etiqueta de 14 letras máximo |
| `v.hoyo(t, fin, filas)` | Agujero negro calculado | ver `laminas-tecnicas-y-planos-propios` |
| `v.toma(t, fin, clip, filas)` | Una toma o un plano propio con la frase encima | `inn` · `zoom=(1.02, 1.16)` · `gan=.7` baja la luz para que se lea · `titulo` = a qué suena |
| `v.dato(t, fin, datos.embudo, …)` | Una escena de datos | ver `escenas-neon-de-datos` |
| `v.vhs`, `v.tubo`, `v.cifra_clip(t, ruta, …)` | Un clip tuyo con piel analógica | usan el plugin `ea_analogico` |

- **Renglones de consola** `(tipo, texto, t)`: `"$"` se teclea · `">"` salida · `"#"` gris · `"!"` alerta · `"="` barra, con `(segundos, tope %)` · `"B"` palabra gigante, con `(color, "anton", .12)`.
- **Contenido de un monitor**: ruta de un clip o número de plano propio · `("codigo", semilla)` · `("texto", [("$30", "anton", NA_, .72)])` · `("saldo", dict(fin=73596, seed=1, t0=0, d=1.6, quiebra=None))` · `("nieve",)`.
- **`filas`**: la frase de la voz, `[([(palabra, t, {"col": NA_}), …], alto de 0 a 1, tamaño)]`. Con voz, `v.W("frase", t)` la arma sola.
- **Transiciones** (`tin=`): `canal` · `apaga` · `cinta` · `matriz` · `matrizn` · `destello` · `glitch`.

## Foley: cada toma suena a lo que muestra
Las escenas ya traen su sonido. Para lo demás:

- `v.clip(t, ruta, titulo="hands typing on a keyboard")`: el título del clip decide el sonido (`foley.para`). Reglas en inglés y en español.
- `v.ev("candado", t, dB)` y `v.suena(("hit", t), ("sub", t))` a mano. `python3 scripts/kit/terminal/foley.py lista` da los 70 tipos.
- `foley.de_palabra("dinero")` propone el sonido de una palabra: uno cada 3 s como mucho.
- Las grabaciones son CC0 (SFX Kit by Wyzowl; `scripts/kit/terminal/sonidos/CREDITS.md`) y el resto se sintetiza.

## Reglas
- De 4 a 7 escenas por video y nunca más de dos seguidas: entre ellas, tomas a color o láminas.
- Letra de máquina de 44 px o más. Menos que eso es textura, no texto.
- Lo inventado se avisa en pantalla («ejemplo», «recreación») y no se mezcla con una cifra real en la misma escena.
- Un solo naranja por escena.
- Mira el cuadro **final** de cada escena, no solo el de en medio: ahí se ve si un renglón que crece se salió.
- Más de 5 efectos en un segundo es ruido.

## Qué hay en la skill
- `scripts/kit/terminal/`: `cine.py` (lienzo), `monitor.py` (escenas), `pieza.py` (tiempos, montaje, mezcla), `terminal.py` (cada escena con su sonido), `foley.py` y `sonidos/`.
- `pulso.py`: cama musical sintetizada, `Term("mi_video", musica=pulso.haz("cama.wav", 17, caidas=[4.5]))`.
- `scripts/examples/modo_terminal/`: `demo.py` (12 s, lo mínimo), `muestra.py` (17 s, la pieza terminada) y `catalogo.py`.

**Nivel de paridad**: estilo propio; no reproduce un reel medido.
