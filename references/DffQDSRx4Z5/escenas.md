# Fichas por técnica — DffQDSRx4Z5

Todas las escenas viven en `kit/fx/hf_filosofia_grabado.py` y se usan con `"clean": true`. Tamaños en fracción de `u = min(H, 1.15·W)`; posiciones en fracción del cuadro.

## 1. Título con manchas de tinta (`hf_titulo`)
Un estado por plano; los cambios son cortes. Orden del original: caja blanca ×2.9 (1) → caja negra ×1.15 (1) → limpio (1) → mancha fuerte (1) → leve (4) → media (3) → media (4) → media (4) → fuerte (2) → negativo ×1.3 (1) → positivo (2) → negativo (1) → positivo (1).
```json
{"scene": "hf_titulo", "dur": 4, "clean": true, "lineas": ["EL ARTE DE", "APRENDER"], "tam": [0.027, 0.054],
 "manchas": 12, "nivel": "leve", "papel": "#fcf9fd", "tinta": "#0b0b0b"}
```
`manchas` es la semilla (una distinta por tramo); `nivel`: `leve` | `media` | `fuerte`. `caja`: `"blanca"` | `"negra"` con `caja_w`, `caja_h`. `negativo: true` da blanco sobre negro. `escala` agranda el bloque.

## 2. Lámina sobre papel (`hf_lamina`)
- `modo: "grabado"`: convierte una foto en grabado a buril (recorte automático del sujeto, líneas que engordan con la sombra, trama cruzada, contorno). `lineas` = líneas por alto (90 para lámina grande, 46 para el grabado encima).
- `modo: "tinta"`: grabado real multiplicado sobre el papel (el papel de la lámina se limpia con niveles).
- `modo: "hoja"`: la hoja con su papel. `modo: "lleno"`: a cuadro completo.
- `asentar: 1` (primer cuadro corrido), `dx` (corrimiento del último cuadro), `negativo`, `marca` (sello bajo la hoja), `espiral` (pegada a la caja de la lámina).

## 3. Espiral áurea (`espiral`, también como gráfico `hf_espiral`)
```json
{"caja": [0.06, 0.03, 0.96, 0.97], "estilo": "brillo", "grosor": 0.004, "color": "#ffffff", "cuadros": true}
```
Sin `caja` usa un rectángulo áureo exacto con `alto`, `cx`, `cy`. `vertical`, `flipx`, `flipy` la orientan. `estilo`: `linea` | `brillo`. `dibujo: N` la traza en N cuadros (no está en el original).

## 4. Plano a cuadro (`hf_plano`)
Foto o video con `tono` (`bn_duro`, `bn_pintura`, `bn_negro`, `bn_suave`, `calido`, `sepia`, `oscuro`, `nube`, `cosmos`, `ailab`), `zoom` fijo o `[a, b]`, `foco`, `pasos` (empuje a saltos), `temblor`, `encaje: "alto"` (foto vertical con lados rellenos), `ventana`, `etiqueta`, `sobre` (cuadros sobreexpuestos), `desenfoque`, `gain`, `rot`, `mezcla`, `espiral`, `grabado_encima`, `inscripcion`. Usa `tono`, nunca `look` (el motor aplicaría el suyo).

## 5. Grabado que se dibuja encima (`grabado_encima`)
```json
{"src": "src/busto.jpg", "x": 0.5, "y": 0.37, "alto": 0.30, "desde": 43, "patron": [1, 0, 1, 1, 0], "dibujo": 9, "lineas": 46}
```
Aparece en el cuadro `desde`, parpadea según `patron` y luego queda; `dibujo` son los cuadros que tarda en completarse.

## 6. Fuga de luz (`hf_fuga`)
2 cuadros. `tipo: "destello"` (humo gris + trazo blanco) o `"humo"` (oscuro); `tinte`, `nivel`, `trazo`. Tras el humo van 3 cuadros de `hf_liso` blanco.

## 7. Letras doradas e inscripción (`hf_letras`, `inscripcion`)
Renglones de letras griegas por código (`filas`, `alto`, `oro`). La inscripción es piedra con letras talladas mezclada sobre un plano (`desde`, `hasta`, `hasta_x`, `alpha`).

## 8. Emblema sobre grabado sepia (`hf_emblema`)
Fondo con `tono: "sepia"`, emblema por código (`diam` 0.365, `icono`, `color`), `parpadeo` de entrada, `alpha` [inicio, fin, cuadros], `subs` con `desde`/`hasta` y estilo `sub`.

## 9. Logotipo (`hf_logo`)
Dibujo por código con degradado (`stops`), `escala` [1.145, 1], `asienta` 15, `entra` 3, `parpadeo_fin`, `textos` opcionales (marca y llamada a la acción).
