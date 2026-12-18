# DgqYwEnh0Mt — fichas por técnica (solo texto)

## T1 · Palabra por golpe al centro
- **Qué**: una sola palabra en mayúsculas, Overused Grotesk wght 900 (tipo Helvetica Black), alto de mayúscula 0.116 H,
  centro (0.500, 0.4831), tracking −0.015 em. Con tilde el bloque baja 14 px (acento de 27 px). (v1: Inter Black, +0.015 em.)
- **Cuándo**: entra en el cuadro donde empieza la palabra hablada y sale cuando empieza la siguiente (o en la pausa).
  Media 0.36 s, 2.77 palabras/s con voz; palabras de 1–3 letras ≈ 5 cuadros.
- **Cómo**: corte seco, sin fundido, sin escala, sin movimiento. Fija en pantalla, cruza cortes.
- **EDL**: `{"type": "pd_palabra", "start": 0, "dur": N, "palabras_json": "palabras.json", "estilo": "original"}` en `gfx` global.

## T2 · «Detrás» del sujeto por fusión Diferencia
- **Qué**: la capa de texto se compone con `|texto − fondo|` al 83.5 % (v1: 86 %). Sobre fondo oscuro: gris claro metálico.
  Sobre un sujeto claro (piel, blanco, sudadera clara): oscura y teñida del complementario → parece que el sujeto la tapa.
- **Requisito de material**: fondo oscuro y sujeto iluminado en el centro del cuadro. Si el material no lo tiene,
  usa la escena `pd_plano` (`fondo` 0.3, `sujeto` 1.2): oscurece todo menos la persona.
- **Pseudocódigo**: `out = bg + (|relleno − bg| − bg) · alfa · 0.835`.

## T3 · Relleno metálico liso (v2)
- Degradado por posición en la mayúscula (`"perfil": "reel"`): 1.13 → 1.17 (4 %) → 1.06 (14 %) → 1.0 (20–55 %) →
  0.97 (70–78 %) → 1.09 (90 %) → 1.30 (filo de abajo). Color `#dbd5d7` × perfil (puede pasar de 255: la fusión lo usa así).
- Bisel: filo oscuro de 2–3 px en los bordes que miran abajo (−27 %) y a la derecha (−12 %), nunca en la línea base: `a · (1 − 0.30 · blur(a − a(p + (1.5, 2.4))))`.
- Borde blando 0.6 px. Textura lisa por palabra: vetas verticales suaves (±1.6 %), manchas amplias (±2 %), rayones cortos
  de 1 px, muescas gruesas, motas; ≈ 1.1 % de la letra 25+ más oscura.
- v1 (`"estilo": "original_v1"`): degradado «metal» y rayones con esquirlas.

## T4 · Detrás de verdad (opcional, no está en el original)
- `"detras": "persona"` (todas) o `"cercana"` (solo la mancha más grande): máscara MediaPipe selfie_segmenter del
  cuadro ya dibujado, umbral 0.5, rampa 0.25, pluma 0.004 W. `max_tapado` limita cuánto de la tinta se puede tapar
  (lo que exceda queda en transparencia) para que la palabra siempre se lea. Es la base de la Versión AI Lab School.
