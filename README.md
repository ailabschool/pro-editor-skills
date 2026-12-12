# PRO EDITOR SKILLS

Skills para que un agente edite video **por código** con el nivel de los mejores editores de reels y documentales cortos.
Cada estilo sale de la ingeniería inversa, cuadro por cuadro, de un video de referencia: se mide (cortes, curvas de
cámara, colores, retículas, tipografía), se reconstruye en el motor `kit/proedit.py` y se guarda como skill.

Solo lo visual. Voz, música y efectos de sonido viven en otras skills.

## Qué hay

| Carpeta | Para qué |
|---|---|
| `kit/proedit.py` | Motor: lee un EDL en JSON y escribe el MP4. Python + OpenCV + Pillow + ffmpeg. 16:9 y 9:16. |
| `kit/EDL.md` | Referencia completa del EDL: planos, cámara, looks, transiciones, gráficos, subtítulo. |
| `kit/fonts/` | Montserrat (licencia OFL incluida). |
| `dist/*.skill` | **Skills listas para instalar**: `montaje-documental-hipercorte.skill` (editar con este montaje; trae motor, plugins, fuentes, ejemplos y referencias) e `ingenieria-inversa-video-a-skill.skill` (convertir otro video de referencia en skills). |
| `skills/montaje-documental-hipercorte` | La skill de montaje empaquetada (su `scripts/` es este `kit/` + `examples/`). |
| `skills/pro-editor-router` | Empieza aquí: qué skill cargar según lo que se pida. |
| `skills/ingenieria-inversa-video-a-skill` | El método para convertir un video de referencia en skills nuevas. |
| `skills/edit-documental-hipercorte` | Estilo completo «documental de hipercorte» (referencia `DgseSddIpQy`). |
| `skills/subtitulo-acumulativo-centrado` | Subtítulo mínimo que se arma palabra por palabra. |
| `skills/transiciones-de-impacto` | Acentos de 1 cuadro, retícula de losetas, empujes, disolvencias, pixelado. |
| `skills/look-duotono-por-plano` | Etalonaje por plano con mapas de degradado, viñeta y acabado. |
| `skills/camara-virtual-y-tarjetas` | Cámara falsa sobre fotos y capturas, tarjetas inclinadas, muro de tarjetas, pantalla partida. |
| `skills/escenas-hipercorte-catalogo` | Cada escena del video de referencia reconstruida cuadro por cuadro: qué función de `kit/fx/` la hace y qué tan igual quedó. |
| `kit/fx/` | Plugins de escenas (a_apertura … g_cierre): 3D falso, collages, match cuts, HUD, cierres. |
| `examples/paridad/` | Los 7 tramos del video de referencia rehechos con contenido propio; `unir.py` los junta en un EDL de 75.7 s. |
| `skills/graficos-contador-marca-datos` | Contador, tablero de fechas, marca con puntos, HUD, tablero de datos, cierre de marca. |
| `references/<id>/` | Análisis medido de cada video de referencia (sin el video). |
| `examples/demo-hipercorte/` | EDL de demostración con material de dominio público y sus créditos. |

## Uso rápido

```bash
pip install opencv-python numpy pillow        # y ffmpeg en el PATH
cd examples/demo-hipercorte
python3 build_edl.py                                   # escribe edl.json
python3 ../../kit/proedit.py edl.json --sheet hoja.jpg --every 4   # hoja de contacto (segundos)
python3 ../../kit/proedit.py edl.json --still 262 cuadro.png       # un cuadro a tamaño real
python3 ../../kit/proedit.py edl.json demo.mp4                     # render (~25 cuadros/s en 2 núcleos)
```

El material de la demo no va en el repo: `examples/demo-hipercorte/CREDITS.md` dice de dónde bajar cada clip.

## Paridad con el original

Cada tramo se comparó contra el original con HyperFrames (`measure energy`, `look`, `cuts`): el movimiento cae en los mismos cuadros (r = 0.82–0.96, desfase 0) en los 7 tramos. El video completo unido (1817 cuadros, igual que el original) mide **r = 0.919 con desfase 0**, luma ×0.99, saturación ×0.99, contraste ×0.88, `same_look: true`. Las diferencias que quedan son de material (archivo de 480p y gráficos generados en lugar de fotos y video HD). Detalle por escena en `references/DgseSddIpQy/escenas/`.

```bash
cd examples/paridad && python3 unir.py && python3 ../../kit/proedit.py edl_completo.json paridad.mp4
```
Material: `/examples/demo-hipercorte/CREDITS.md` y `examples/paridad/a_apertura/CREDITS.md` (dominio público; colócalo en la ruta que esperan los EDL o ajústala).

## Reglas del repo

- Una skill por técnica o por estilo completo; el estilo completo solo orquesta a las de técnica.
- Todo número de una skill sale de una medición guardada en `references/`.
- Los videos de referencia no se guardan ni se copian sus textos, personas, marcas o logotipos: se copia la gramática.
- Tipografía de salida: Montserrat. Colores de marca cuando la pieza es de AI Lab School: naranja, negro y blanco (look `ailab`).
