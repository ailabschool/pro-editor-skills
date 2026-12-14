---
name: subtitulo-palabra-detras
description: Úsala para poner por código un subtítulo de UNA palabra en mayúsculas al centro que cambia con cada palabra de la voz (palabras.json de faster-whisper) y parece ir detrás del sujeto: fusión diferencia medida o máscara real de la persona con MediaPipe, en 16:9 o 9:16.
---

# Subtítulo «palabra detrás»

Efecto de texto medido cuadro a cuadro en un reel de referencia (29 s, 1916×1078, 30 fps, gimnasio en penumbra) y
reconstruido con paridad: mismos cuadros de entrada y salida, misma geometría, mismo look en la banda del texto. Solo visual.

**La idea**: una sola palabra grande, gris claro metálico, en el centro; cambia en seco con cada palabra hablada. Sobre el
fondo oscuro se lee clara; donde pasa por encima del sujeto iluminado se oscurece y se tiñe, y el ojo lee «la persona va
delante». **En el original no hay recorte de persona**: es el modo de fusión **Diferencia al 86 %**. La skill hace eso
(fiel) y además el «detrás» de verdad con máscara MediaPipe (Versión AI Lab School).

## Qué hay en la skill

| Pieza | Dónde |
|---|---|
| Motor de edición (EDL JSON → MP4) | `scripts/kit/proedit.py` (referencia: `references/EDL.md`) |
| Plugin | `scripts/kit/fx/pd_palabra_detras.py`: GFX/POST `pd_palabra`, escena `pd_plano` |
| Modelo de recorte | `scripts/models/selfie_segmenter.tflite` (si falta se baja solo) |
| Ejemplo (fiel 16:9 y AI Lab 9:16) | `scripts/examples/palabra_detras/build_edl.py` |
| Mediciones y fichas | `references/analisis.md`, `references/escenas.md`, `references/tiempos_palabras.txt` |

```bash
pip install opencv-python numpy pillow mediapipe          # y ffmpeg en el PATH
cd scripts/examples/palabra_detras
python3 build_edl.py && python3 ../../kit/proedit.py edl.json --still 120 prueba.png
python3 ../../kit/proedit.py edl.json salida.mp4                     # fiel, 1920x1080, 15.3 s
python3 build_edl.py ailab && python3 ../../kit/proedit.py edl_ailab.json ailab.mp4   # vertical AI Lab
```

## Reglas medidas (no las cambies sin motivo)

| Regla | Valor |
|---|---|
| Palabras en pantalla | **1**, en MAYÚSCULAS con tildes; nunca dos a la vez |
| Tipografía | grotesca negra → **Inter Black** (opsz 32, wght 900; OFL, ya en `kit/fonts`) |
| Alto de mayúscula | **0.116 H** en 16:9, fijo para todas las palabras (no se ajusta al ancho); 0.052 H en 9:16 |
| Posición | centro de la tinta x 0.500 · centro de la mayúscula **y 0.482** (tope 0.425, base 0.540) |
| Tracking | +0.015 em · ancho máximo 0.94 W (si no cabe, se reduce) |
| Fusión | **diferencia, opacidad 0.86**; capa #fffaff × degradado × textura → sobre negro #b6b1b4 (centro) y #d6d1d4 (bordes) |
| Degradado vertical | borde 1.0 → 0.82 entre 28 % y 85 % de la mayúscula → 1.0 abajo |
| Textura | rayones de 1–2 px, motas, 1–2 esquirlas en cuña; propia de cada palabra (no fija en pantalla) |
| Sombra / resplandor | **ninguno** |
| Entrada / salida | **corte seco** de 1 cuadro: sin fundido, escala, desenfoque ni movimiento |
| Ritmo | lo dicta la voz: media 0.36 s por palabra, 2.77 palabras/s con voz; 1–3 letras ≈ 5 cuadros, ≥ 7 letras ≈ 17 |
| Pausas | sin texto mientras no hay voz (huecos de 4–71 cuadros) |
| Cámara | fija en pantalla: **no** sigue el movimiento de cámara |
| Cortes | la palabra **cruza los cortes**; cambia con la voz, no con el montaje |
| Material | fondo oscuro + sujeto claro al centro, a la altura de la palabra (cabeza/hombros). Si el material es claro: escena `pd_plano` (`fondo` 0.3, `sujeto` 1.2) |

## Técnicas → función / EDL

| Técnica | EDL |
|---|---|
| Palabra por golpe sincronizada a la voz | gfx global `{"type": "pd_palabra", "start": 0, "dur": TOTAL, "palabras_json": "palabras.json"}` |
| «Detrás» por fusión (fiel) | `"estilo": "original"` (por defecto): `"fusion": "diferencia", "opacidad": 0.86` |
| Detrás de verdad (máscara) | `"detras": "persona"` (todas) o `"cercana"` (solo la mancha más grande); `"mascara": {"umbral": .5, "rampa": .25, "suaviza": .004, "dilata": 0}`; `"max_tapado": 0.3` |
| Palabra clave en color | `"claves": ["agentes"]`, `"color_clave": "#ff7a1a"`, o `"clave": true` / `"color"` en la palabra |
| Fondo oscuro, sujeto con luz | plano `{"scene": "pd_plano", "src": ..., "fondo": .3, "sujeto": 1.2, "look": {...}}` |
| Solo en un plano | `"post": [{"type": "pd_palabra", "palabras": [...]}]` (tiempos en segundos del video completo) |
| Otros ajustes | `fuente` (`inter_black`, `montserrat_black`, `montserrat_extrabold` o ruta .ttf), `alto`, `x`, `y`, `tracking`, `ancho_max`, `color`, `perfil` (`metal`/`plano`/lista), `textura` 0–1.5, `une_huecos` (s), `adelanto` (s), `desde` (cuadros) |

### Entrada de palabras

Lista de `{"w", "s", "e"}` en segundos — lo que da faster-whisper con `word_timestamps=True`:

```python
segs, _ = model.transcribe("voz.wav", word_timestamps=True, language="es")
json.dump([{"w": w.word, "s": w.start, "e": w.end} for s in segs for w in s.words], open("palabras.json", "w"), ensure_ascii=False)
```

También acepta la salida cruda (`segments[].words[]` con `word/start/end`). El plugin quita espacios y puntuación, pasa a
mayúsculas y nunca deja dos palabras juntas. Con voz real usa `"une_huecos": 0.25` (whisper deja micro-huecos que el
original no tiene) y deja que las pausas largas queden sin texto.

## Receta

1. Voz → `palabras.json` (faster-whisper). Revisa nombres propios y siglas a mano.
2. Material: planos con sujeto al centro; corta donde quieras (la palabra no depende de los cortes).
3. EDL: `finish` neutro (`{"vignette":0,"grain":0,"bloom":0,"soft":0,"ca":0,"cap":1}`) para que el gris del texto no se
   ensucie; un gfx global `pd_palabra` de `start` 0 y `dur` = total.
4. `--still` en 3 cuadros: palabra sobre fondo oscuro, palabra sobre el sujeto, palabra más larga. Luego render.

## Control de calidad

- [ ] La palabra cambia en el cuadro en que empieza la palabra hablada (±1 cuadro) y desaparece en las pausas.
- [ ] Alto de mayúscula 0.116 H (16:9): una palabra de 6 letras mide ≈ 0.37–0.38 W de ancho.
- [ ] Sobre el sujeto claro la palabra se oscurece (fiel) o queda detrás (AI Lab), pero siempre se lee.
- [ ] Sin fundidos, sin zoom, sin sombra; la palabra no se mueve con la cámara.
- [ ] Ninguna palabra pasa de 0.94 W (16:9) / 0.86–0.9 W (9:16).
- [ ] Medir con HyperFrames contra la referencia: `measure cuts` (mismos cortes), `measure energy` (lag 0),
      `measure look --compare` sobre la banda del texto (`crop=W:0.28H:0:0.36H`) → `same_look: true`.

## Versión AI Lab School

- **Tipografía**: Montserrat Black (o ExtraBold con `"fuente": "montserrat_extrabold"`), blanca `#ffffff`, sin textura
  ni degradado (`"estilo": "ailab"`).
- **Palabra clave en naranja `#ff7a1a`**: `"claves": [...]` (1 de cada 6–10 palabras como máximo: la que carga la idea).
- **Detrás del sujeto de verdad**: `"detras": "cercana"` (máscara MediaPipe de la persona más cercana) con
  `"max_tapado": 0.3`: si la cabeza tapara más del 30 % de la tinta, lo que sobra queda translúcido y la palabra se lee.
- **Vertical 9:16**: alto 0.058 H, centro y 0.30 (a la altura de la cabeza, detrás de ella), ancho máximo 0.86 W.
- **Se alimenta del `palabras.json` de la voz** (faster-whisper) con `"une_huecos": 0.25`.
- Fondo negro / blanco / naranja de marca; título en pantalla solo en el gancho (los primeros 3 s) y después solo la
  palabra; sin zooms repetidos (cámara fija o un solo empuje lento); cierre con CTA de comentar y seguir.

```json
{"type": "pd_palabra", "start": 0, "dur": 900, "palabras_json": "palabras.json", "estilo": "ailab",
 "claves": ["agentes", "IA"], "une_huecos": 0.25}
```

## Límites conocidos

- La tipografía del original es comercial; Inter Black es la libre más parecida (IoU 0.85–0.89). Su R tiene la pata diagonal.
- La textura es procedural: mismo carácter, no el mismo patrón.
- La máscara MediaPipe es de persona: objetos (barras, mancuernas) no van delante. Para eso basta la fusión diferencia.
