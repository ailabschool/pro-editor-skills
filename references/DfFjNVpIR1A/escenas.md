# Fichas de técnica · DfFjNVpIR1A

Todas viven en `kit/fx/tb_texto_detras.py`. Cuadros a 60 fps (con otro fps se escalan solos).

## T1 · Frase didona detrás del sujeto (`tb_plano` → `frases[]`, `fuente: "didona"`)
- Qué se ve: 2–3 palabras en mayúsculas, letras 2.5× más altas que anchas, 77–89 % del ancho, altura de mayúscula ≈ 50 % del alto,
  margen superior 7–9 %. La cabeza tapa 1–2 letras.
- Cómo: `capa_texto()` dibuja Bodoni Moda (700 / óptico 18) y la deforma hasta llenar `caja`; `grosor` 0.0022 engrosa los filetes.
  `pinta()` multiplica el alfa del texto por (255 − máscara de la persona).
- EDL: `{"texto": "NO ES MAGIA", "fuente": "didona", "tracking": .05, "start": 35, "dur": 43, "caja": [.103,.069,.872,.584], "color": "#ff0000", "estados": "auto"}`

## T2 · Frase sans negrita extendida (`fuente: "sans"`)
- Qué se ve: 1–2 palabras, altura 30 % del alto, 89 % del ancho, más abajo (y .19–.49).
- EDL: `{"texto": "A DIARIO", "fuente": "sans", "start": 234, "dur": 83, "caja": [.044,.19,.933,.494], "estados": "golpe"}`

## T3 · Parpadeo de entrada (`estados`)
- Presets medidos: `auto` (primera frase), `relevo` (sustituye a otra frase sin hueco), `golpe` (sans), `tras_hueco`, `corte`.
- Formato propio: `[[cuadros, "in"|"color"|"off", alfa, desenfoque], ...]`; el último con 0 cuadros dura hasta el final.
- Regla: fantasmas 4–6 → blanco 1 → color 5–7 → blanco 5–7 → color fijo. Salida siempre por corte.

## T4 · Subtítulo caligráfico o sans (`frases[].sub`)
- Caligráfico: blanco, línea base 5–6 % bajo el pie de la frase, x = borde izquierdo de la frase − 3 %, entra 37–53 cuadros después.
- Sans: mayúsculas finas, altura 6 % del alto. Ambos detrás de la persona (`"detras": true`).
- EDL: `"sub": {"texto": "un prompt cada mañana", "estilo": "caligrafica", "x": .066, "y": .636, "alto": .1, "start": 53, "estados": "sub"}`
  (`alto` = altura de mayúscula; en Great Vibes .1 da una x minúscula de ≈ 3.5 % del alto).

## T5 · Hueco sin texto
- 63 cuadros (1.05 s) de plano limpio entre la frase 3 y la 4. No se rellena con nada.

## T6 · Etalonaje oscuro (`etalonaje`)
- Curva por luma a 5 puntos (#0d0809 → #23110f → #573427 → #a98972 → #e8dccb), exposición 0.86, viñeta 0.4.
  Objetivo: mediana de luma ≈ 20/255, p99 ≈ 140. El texto se pinta después: no se oscurece.

## T7 · Marca de agua (`marca`) y cierre (`tb_cierre`)
- Marca: mayúsculas de 1.2 % del alto, tracking .3, centrada en y .90, todo el plano, delante de la persona.
- Cierre: negro puro 121 cuadros; palabra sans negrita de 4.8 % del alto centrada en y .517, una letra cada 1.6 cuadros.

## T8 · Sobre cualquier plano del motor (GFX / POST `tb_texto_detras`)
- `{"type": "tb_texto_detras", "start": 0, "dur": 120, "texto": "...", "caja": [...], ...}` en `gfx` del plano o global:
  recorta a la persona del cuadro ya dibujado (sirve con `cam`, `look`, transiciones). El acabado (`finish`) le cae encima;
  para rojo puro usa `finish` neutro o `"over_finish": true`.
