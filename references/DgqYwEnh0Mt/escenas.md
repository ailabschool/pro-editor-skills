# DgqYwEnh0Mt — fichas por técnica (solo texto)

## T1 · Palabra por golpe al centro
- **Qué**: una sola palabra en mayúsculas, Inter Black, alto de mayúscula 0.116 H, centro (0.500, 0.482), tracking +0.015 em.
- **Cuándo**: entra en el cuadro donde empieza la palabra hablada y sale cuando empieza la siguiente (o en la pausa).
  Media 0.36 s, 2.77 palabras/s con voz; palabras de 1–3 letras ≈ 5 cuadros.
- **Cómo**: corte seco, sin fundido, sin escala, sin movimiento. Fija en pantalla, cruza cortes.
- **EDL**: `{"type": "pd_palabra", "start": 0, "dur": N, "palabras_json": "palabras.json", "estilo": "original"}` en `gfx` global.

## T2 · «Detrás» del sujeto por fusión Diferencia
- **Qué**: la capa de texto se compone con `|texto − fondo|` al 86 %. Sobre fondo oscuro: gris claro metálico.
  Sobre un sujeto claro (piel, blanco, sudadera clara): oscura y teñida del complementario → parece que el sujeto la tapa.
- **Requisito de material**: fondo oscuro y sujeto iluminado en el centro del cuadro. Si el material no lo tiene,
  usa la escena `pd_plano` (`fondo` 0.3, `sujeto` 1.2): oscurece todo menos la persona.
- **Pseudocódigo**: `out = bg + (|relleno − bg| − bg) · alfa · 0.86`.

## T3 · Relleno metálico con rayones
- Degradado vertical: borde 1.0 → 0.92 (5 %) → 0.89 (12 %) → 0.845 (20 %) → 0.82 (28–85 %) → 0.88 (90 %) → 0.94 (95 %) → 1.0.
- Color de capa `#fffaff` × degradado × textura; sobre negro da #b6b1b4 al centro y #d6d1d4 en los bordes.
- Textura por palabra (semilla = palabra + índice): 1–2 esquirlas en cuña (±4–8 %, borde 1 px −30 %),
  ≈ 7 rayones por cuadrado de alto de mayúscula (1–2 px, 0.08–0.6 del alto, −35 a −75 %), motas.

## T4 · Detrás de verdad (opcional, no está en el original)
- `"detras": "persona"` (todas) o `"cercana"` (solo la mancha más grande): máscara MediaPipe selfie_segmenter del
  cuadro ya dibujado, umbral 0.5, rampa 0.25, pluma 0.004 W. `max_tapado` limita cuánto de la tinta se puede tapar
  (lo que exceda queda en transparencia) para que la palabra siempre se lea. Es la base de la Versión AI Lab School.
