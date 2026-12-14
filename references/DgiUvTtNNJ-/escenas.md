# DgiUvTtNNJ- · Fichas por técnica (capa gráfica)

Todas viven en `kit/fx/sl_subtitulado_luminoso.py` dentro de UNA capa global `{"type": "sl_capa", "start": 0, "dur": N}`.
Los cuadros de los elementos son GLOBALES (del video completo). Ejemplo completo: `examples/subtitulado_luminoso/build_edl.py`.

## 1. Subtítulo palabra por palabra (T1 0–4.6 s y todo el video)
- Qué se ve: frase corta abajo-centro en sans blanca con halo suave; palabras que aparecen al decirse; acentos en serif
  cursiva; a veces una palabra roja.
- Técnica: `palabras` (palabras.json de faster-whisper) + `frases` por índice (`desde`, `hasta`, `y`, `modo`, `fin`,
  `px`, `mundo`, `salida`). `cursiva: [índices]`, `rojas: [índices]`. Sin `frases`, corta solo cada 4 palabras o en
  pausas > 0.35 s.
- Medidas: Inter 600 a 0.0285 H; y 0.654 (general) / 0.663 (medio); entrada 5 cuadros con desenfoque 0.0045 H.
- Paridad: IGUAL.

## 2. Frase alta repartida / abierta (T3 12.9 s, T4 21–24 s)
- `modo: "repartida"` (palabras centradas en columnas iguales entre `x0`=0.12 y `x1`=0.88) o `"abierta"` (espacio 0.78 em).
  `mundo: true` para que se aleje con el plano. Paridad: IGUAL.

## 3. Palabra clave roja neón (T3 13.9 s, T4 20.3 s y 23.1 s)
```json
{"tipo": "clave", "texto": "chatbots", "f0": 271, "f1": 289, "x": 0.495, "y": 0.414, "alto": 0.098, "z": 2}
{"tipo": "clave", "palabras": [[405, "proceso"], [410, "creativo"]], "f0": 405, "f1": 431, "y": 0.43, "alto": 0.074, "espacio": -0.02}
```
- `y` = centro de la x-height; `alto` = tamaño de fuente en fracción del alto. `z` < 0 o `detras: true` la dibuja antes
  que las tarjetas; `contorno: true` = solo el trazo con halo. Entrada: barrido horizontal de 4 cuadros (opacidad 0.8→1).
- Paridad: CASI (serif más ancha que la del original).

## 4. Pastel con porcentajes (T1 0.7 s y T4 24.1 s)
```json
{"tipo": "pastel", "f0": 22, "f1": 138, "x": 0.519, "y": 0.3035, "r": 0.0885, "aparece": 12,
 "rojo": [[0, 0], [6, 0], [26, 80, "out"]],
 "etiquetas": [{"de": "rojo", "texto": "80%", "f": 13, "dx": 0.38, "dy": 0.27}, {"de": "blanco", "texto": "20%", "f": 33, "dx": -0.39, "dy": -0.44}]}
```
- `rojo`: keyframes [cuadro local, %, curva] del sector rojo (horario desde las 12). Con `{v}` en `texto` la etiqueta
  cuenta (p. ej. `"Humano\n{v}%"`); sin `{v}` es fija. `dx`, `dy` en radios desde el centro. Paridad: IGUAL.

## 5. Guía en codo + etiqueta (T1 1.0–2.5 s)
`{"tipo": "guia", "f0": 30, "dibujo": 14, "puntos": [[x,y],...], "texto": "humano", "f_texto": 44, "entrada_texto": 18, "tx": .., "ty": ..}`
(`ty` = línea base). Paridad: IGUAL.

## 6. Tarjeta-documento (T2b 7.2–9.3 s y documento gris de texto en T3)
`{"tipo": "documento", "f0": 182, "x": 0.483, "y": 0.1205, "w": 0.474, "h": 0.345, "lineas": 10, "f_lineas": 184, "cada": 3.2}`
`estilo: "texto"` = placa gris con renglones finos de párrafo (`opacidad` 0.45). Paridad: IGUAL.

## 7. Resaltado con caja roja que barre (T2b 8.4 s)
`{"tipo": "resaltado", "texto": "guiones", "f0": 216, "x": 0.484, "y": 0.421, "alto": 0.060, "barrido": 11}`. Paridad: IGUAL.

## 8. Rótulo de nombre (T2a 5.9 s)
`{"tipo": "rotulo", "f0": 140, "f1": 179, "nombre": "VALERIA ORTEGA", "cargo": "Fundadora y directora, Nodo IA", "x": 0.2028}`
Barra + mono que se decodifica (cargo primero, barra en el cuadro 3, nombre en el 5). Persona inventada. Paridad: IGUAL.

## 9. Tarjeta de imagen/video (T4 19.3 s)
`{"tipo": "imagen", "src": "src/computers.mp4", "f0": 292, "f1": 343, "x": 0.492, "y": 0.15, "w": 0.60, "h": 0.34, "fundido": [0.48, 1.0]}`
Borde blanco que se dibuja (`borde_dur` 10, `borde_desde` 315°), rayado, fundido inferior. La palabra roja con `z: 2`
va delante. Paridad: CASI.

## 10. Logo luminoso (T3 12.9 s)
`{"tipo": "logo", "texto": "Lumo", "f0": 242, "f1": 279, "y": 0.30, "w": 0.80, "h": 0.105}` — logotipo genérico
(tres pétalos) dibujado por código. Nunca marcas reales. Paridad: CASI.

## 11. Fondo: plano general de estudio, etalonaje, alejamiento y destello
- `{"scene": "sl_plato", "src": "...", "cam": {"s": [1.38, 1.0], "ease": "out", "auto_blur": false}}`: material 4:3
  al 66 % del ancho con borde muy difuminado sobre gris oscuro con piso iluminado (y 0.615).
- `{"type": "sl_etalon", "pre": true}`: saturación 0.45, ganancia 0.78, viñeta lateral 0.38, caída a negro 0.64→0.86.
- En la capa, `zoom: [{"f0", "f1", "s": [1.38, 1.0]}]` con los mismos números que la cámara del plano.
- `{"type": "sl_destello", "start": i, "curva": [...]}`: en el plano saliente los 2 últimos cuadros y en el entrante 4.
- Paridad: CASI (material B/N).

## Técnicas reutilizables
| Nombre | Para qué | Tipo | Función |
|---|---|---|---|
| subtítulo luminoso | subtítulo palabra por palabra con halo desde palabras.json | GFX | `sl_capa` (`palabras`, `frases`) |
| palabra clave neón | palabra gigante roja/naranja con barrido | GFX | `sl_capa` → `_clave` |
| pastel animado | proporciones con conteo | GFX | `_pastel` |
| guía en codo | etiquetar un gráfico | GFX | `_guia` |
| tarjeta-documento | "escribió un texto" | GFX | `_documento` |
| resaltado | marcar una palabra | GFX | `_resaltado` |
| rótulo decodificado | nombre y cargo | GFX | `_rotulo` |
| tarjeta de video | mostrar un ejemplo | GFX | `_imagen` |
| logo luminoso | mencionar una herramienta | GFX | `_logo` |
| plató oscuro | dejar el tercio superior libre para gráficos | SHOTS | `sl_plato` |
| etalonaje gris | que lo luminoso destaque | POST | `sl_etalon` |
| destello cálido | corte con luz | POST | `sl_destello` |
