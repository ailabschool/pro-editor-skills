---
name: musica-original-ace-step
description: Úsala para hacer música original para un video con ACE-Step 1.5 en tu propia computadora, sin tarjeta gráfica (acestep.cpp en CPU), medirla contra pistas de referencia y poner la caída de la batería justo en la palabra clave. Cubre el pedido, la fila de generación, la falta de memoria, el mapa visual y el corte por compases. Necesita Python (NumPy, SciPy, OpenCV), ffmpeg y unos 6 GB de modelos.
---

# Música original con ACE-Step

El modelo es libre (MIT) y corre local: no gasta créditos. Se genera en dos pasos: `ace-lm` escribe el plan de la pista y `ace-synth` lo vuelve audio. Después se **mide** y se **coloca**, que es lo que hace que suene pensada para el video.

![Mapa de una pista hecha con esta skill: intro de piano, silencio y la batería en 27.82 s](ejemplo.jpg)

Arriba, espectro con los compases en blanco; abajo, energía, y en azul los paros. [Oye 15 segundos: el silencio y la caída](ejemplo-caida.mp3).

```bash
K=<carpeta de esta skill>/scripts
bash $K/instala.sh ~/acestep.cpp                                      # compila y baja 5.6 GB, una sola vez
python3 $K/cola.py pedidos/ pistas/ --revisa                          # valida los pedidos sin generar
python3 $K/cola.py pedidos/ pistas/ --ace ~/acestep.cpp               # genera uno por uno
python3 $K/mapa.py pistas/tema.mp3 mapa.jpg --bpm 96                  # dónde cae la batería
python3 $K/compara.py pistas/tema.mp3 ref1.mp3 ref2.mp3 ref3.mp3 --grafica compara.jpg
python3 $K/caida.py pistas/tema.mp3 cama.wav --palabras palabras.json --dice "hacer" --dur 74
```

## Antes de usarla

1. `pip install numpy scipy opencv-python matplotlib` y **ffmpeg** en el PATH.
2. `python3 scripts/prueba.py` debe terminar en «Todo listo». Fabrica una pista con la caída en un segundo conocido, la encuentra y la recoloca; no necesita los modelos.
3. Para generar: git, cmake, un compilador de C++ y **unos 3 GB de memoria libres**.
4. **Pídela al empezar el video, no al final.** Tiempos medidos en CPU, con un hilo, para una pista de 60 a 78 s: plan, 2 a 7 minutos; síntesis, 20 a 45 minutos según qué más corra en la máquina.

## 1 · El pedido

Un JSON por pista en `pedidos/` (ejemplos en `scripts/ejemplo/`):

```json
{"caption": "Cinematic boom bap hip hop instrumental, hard punchy drums, deep sub bass 808, dark felt piano loop, orchestral brass stabs, tense documentary score, sparse intro then a hard drop, modern polished mix, no vocals",
 "bpm": 96, "duration": 78, "keyscale": "C minor", "seed": 11, "prioridad": 3}
```

- **Caption en inglés y en este orden:** género, batería, bajo, dos o tres instrumentos, carácter, estructura, mezcla y `no vocals`.
- **Pide la estructura:** `sparse intro then a hard drop, sudden stops`. Sin eso sale un colchón parejo.
- **Secciones:** para mandar más, pon etiquetas en `lyrics` (`[Intro - ticking clock]`, `[Drop - hard drums, 808]`, `[Breakdown]`). Ver `con-secciones.json`.
- **Duración:** 10 a 15 s más que el video, para poder elegir dónde entra.
- **`seed` siempre.** Misma semilla y mismo pedido repiten la pista; si no convence, cambia solo la semilla.
- No nombres artistas ni canciones: describe instrumentos.

## 2 · Si la memoria no alcanza

`cola.py` espera a que haya memoria, guarda el plan (`_trabajo/<nombre>/a0.json`) y, si la síntesis muere, reintenta **decodificando por tramos** más chicos (`--vae-chunk 1024 → 256 → 128`). Medido: con 1024 el proceso murió dos veces en una máquina de 8 GB ocupada; con 256 terminó, a cambio de tardar de dos a tres veces más en ese paso. Empieza directo con `--tramo 256` si ya sabes que vas justo.

También puedes hacer el plan aquí (`--solo plan`) y la síntesis en otra computadora: copia la carpeta `_trabajo` y repite el comando allá.

## 3 · Medirla contra referencias

![Reparto por bandas de una pista contra el rango de tres referencias](compara.jpg)

`compara.py` dice qué falta o sobra y cómo pedirlo. Usa tres o más pistas del estilo que buscas; solo se miden, nada de ellas entra en la tuya. (En la gráfica, las «referencias» son otras tres pistas hechas con esta misma skill.)

Los números no oyen melodía ni gusto: **escúchala** con la voz encima antes de darla por buena.

## 4 · La caída en la palabra clave

1. Elige **una** palabra: la que cambia el sentido del gancho.
2. `caida.py` adelanta la pista para que su propia tensión quede debajo del gancho y la batería entre en esa palabra, con 0.15 s de silencio justo antes (`--paro`).
3. Imprime en qué segundo del video cae cada compás. **Corta y repite solo por compases completos.**
4. Si el guion tiene otro silencio, corta la música en seco ahí y vuelve a entrar en un inicio de compás.
5. Mezcla con `diseno-sonoro-partitura`: voz clara, música protagonista entre frases, −14 LUFS.

## Si algo sale mal

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Código 137 o el proceso desaparece | Falta de memoria | `--tramo 256`; cierra otros programas; no corras dos síntesis a la vez |
| La caída suena un par de cuadros tarde | Se cortó el MP3 con salto directo (`-ss` antes de `-i`), que puede correrse unos 50 ms, o se midió a ojo | Usa `caida.py`: decodifica entera y ancla la caída en pasos de 2 ms |
| Los compases se van corriendo | Tempo mal medido: 0.7 % de error son 0.3 s en 40 s | Pasa `--bpm` con el del pedido; `mapa.py` lo afina con 64 pulsos |
| Marca una caída que no es | La pista tiene varias entradas parecidas | Mira el mapa y pásala a mano: `--caida 27.82` |
| Suena a música de elevador | Caption genérico | Batería y bajo concretos, tono menor, `sparse intro then a hard drop` |
| Salen voces | El caption no lo prohíbe | `no vocals` y `"lyrics": "[Instrumental]"` |
| Tapa la voz | Mucho entre 500 y 5000 Hz | Baja esa banda solo mientras se habla |
| Suena opaca | Poco arriba de 5 kHz | Realce suave desde 7 kHz o platillos propios en la misma rejilla |

## Límites y licencias

ACE-Step 1.5 y [acestep.cpp](https://github.com/ServeurpersoCom/acestep.cpp) tienen licencia MIT. Sus autores piden revisar que el resultado sea original y decir que se usó IA. `ejemplo-caida.mp3` se generó con el pedido `documental-tenso.json`.
