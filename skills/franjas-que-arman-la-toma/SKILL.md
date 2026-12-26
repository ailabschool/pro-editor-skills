---
name: franjas-que-arman-la-toma
description: "Úsala para editar por código un corto de cine luminoso, sin palabras, en el que cada plano se arma sobre el anterior a cortes secos: primero aparece la figura recortada, luego su lugar en franjas verticales, bandas horizontales o una ventana, dentro de un marco con orilla negra o de la toma previa, alternando oro y azul frío. Para western, campo, viajes, deporte o una historia visual, en 16:9 o 9:16. No es la de rectángulos que revelan otra imagen: aquí las piezas son partes de la misma toma. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Franjas que arman la toma

Una toma no entra: se arma. Primero la persona, luego su paisaje por pedazos, y de golpe la pantalla completa. Todo a corte seco; la vida la pone lo filmado.

Referencia medida: reel `DW-V__YsCiF` (10 s, 16:9, 30 fps), solo lo visual. Plano por plano en [PARTITURA.md](PARTITURA.md).

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala**: `pip install opencv-contrib-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Baja el material** (Coverr y Mixkit, no viene en el repo): `python3 kit/material.py examples/franjas`. También calcula las cinco siluetas; tarda unos minutos.
3. **Comprueba tu máquina**: `python3 kit/verificar.py examples/franjas` debe terminar en «Todo listo».
4. **Con tu contenido**: cambia en `build_edl.py` las tomas, sus encuadres (`c`, `c_v`) y sus piezas.
5. **Mira antes del render**: `python3 kit/proedit.py edl.json --sheet hoja.jpg --every 8 --escala 0.4`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| Parece presentación de diapositivas | Las piezas se deslizan o se disuelven | Todo aparece de un cuadro al otro, en su sitio |
| Se ve oscuro y café | Tomas a contraluz del mismo color | Cielo claro en casi todos los planos y turno de oro y azul |
| El recorte trae pedazos del campo | Umbral flojo en `hacer_matte.py` | Ropa u objeto oscuro sobre campo claro: modo `oscuro` o `persona_oscura`; sujeto claro contra cielo azul: `color` |
| El pasto sale naranja o verde limón | Etalonaje parejo a todo el cuadro | `dorar` (0–1) mueve solo rojos y amarillos; el cielo no cambia |
| El cielo sale blanco vacío | Toma nublada quemada | `cielo` pone otra sierra detrás del horizonte |

## Las reglas medidas
1. **Primero la figura, después el lugar**: el sujeto recortado vive 6 a 13 cuadros sobre el plano anterior.
2. **Cortes secos**: ninguna pieza se desliza. Las franjas aparecen cada 4 a 8 cuadros (4, 8, 14, 22 en la primera).
3. **Marco**: 83 a 86 % del cuadro, con orilla negra solo en la apertura; después la orilla es la toma anterior.
4. **Hueco**: 1.1 % del lado corto, deja ver lo de atrás; se cierra 5 a 10 cuadros después de la última franja y a los 5 salta a pantalla completa.
5. **Una manera distinta por plano**: 4 franjas verticales, banda central, 4 bandas de abajo hacia arriba, ventana que crece en 2 saltos.
6. **Dos temperaturas**: trigo (tono 35–45°) y cielo azul o cian, alternados. Luz media 43 de 100, contraste 68, saturación 43.
7. **Escala que respira**: general, cara, general, y uno o dos macros (una mano, una bota) que entran a corte limpio y duran 0.7 s.
8. **Ritmo**: un plano cada 0.7 a 1.7 s; con piezas y figuras, unos 3 eventos por segundo.
9. Sin texto y sin destellos.

## Receta
1. Escribe una historia que se entienda sin palabras: sale, busca, pregunta, sube, toca, encuentra, vuelve.
2. Reúne 9 a 12 tomas: 5 con figura que se pueda recortar, 2 macros dorados, 2 paisajes fríos y una con sol para cerrar.
3. Saca las siluetas (`hacer_matte.py`).
4. Un plano del EDL por toma; `de` es el plano anterior, que sigue corriendo debajo:

```json
{"scene": "fr_corte", "dur": 46, "look": "none", "sujeto": 0, "todo": 33,
 "a": {"src": "src/fr_cuesta.mp4", "mate": "src/fr_cuesta_mate.mp4", "expo": 1.2, "cont": 0.3, "dorar": 0.5, "c": [0.5, 0.52], "zoom": 1.12},
 "de": {"src": "src/fr_vaquero.mp4", "expo": 1.2, "calor": 0.35, "dur": 33},
 "piezas": [{"en": 2, "cada": 5, "n": 4, "eje": "h", "orden": [3, 2, 1, 0], "caja": [0.08, 0.04, 0.91, 0.90], "cierra": 27}]}
```

5. Render: `python3 kit/proedit.py edl.json salida.mp4 --crf 17`. Sale mudo: un golpe seco por franja y viento, con `diseno-sonoro-partitura`.

## Parámetros de `fr_corte`
| Clave | Qué hace |
|---|---|
| `sujeto` | cuadro en que aparece la figura (necesita `mate`); `marco` y `marco_v` la achican si va sola en negro |
| `todo` | cuadro en que la toma llena la pantalla (0 = corte limpio) |
| `piezas[]` | `en`, `fin`, `caja` y `caja_v` [x0, y0, x1, y1], `n` y `n_v`, `eje` v/h, `cada`, `orden`, `hueco`, `cierra`; con `escala: true` traen el cuadro completo en chico, sin ella son una mirilla a su sitio |
| toma (`a`, `de`) | `src`, `in`, `vel`, `mate`, `c`, `c_v`, `zoom`, `zoom_v`, `sigue_v` [x inicial, x final], `empuja` |
| luz de la toma | `expo` (1 = igual), `cont`, `calor` (+ oro, − azul), `sat`, `dorar` |
| `fondo` | otra toma detrás del sujeto recortado, con `desenfoque` |
| `cielo` | otra toma en el cielo quemado: `umbral`, `hasta` (alto máximo) y su propio encuadre |

La escena anterior `fr_franjas` (todo en oro, franjas que se deslizan; modos `abre`, `tiras`, `sujeto`, `ventana`, `suelta`) sigue en el kit para una pieza lenta y a contraluz.

## Errores comunes
- Recortar con la orilla del fondo original: revisa el mate sobre un color chillón antes de seguir.
- Poner ventanas en todos los cuadros: cada toma debe quedar completa al menos 0.4 s.
- Dos planos seguidos de la misma temperatura.
- Usar gente que sonríe a la cámara: aquí nadie mira al lente.

## Formatos: 16:9 y 9:16
`python3 build_edl.py` escribe `edl.json` (16:9) y `edl_916.json` (9:16). En vertical cada toma lleva su encuadre (`c_v`, `zoom_v`, `sigue_v`), las franjas verticales son 3 en vez de 4 y las cajas van entre el 10 % y el 84 % del alto.

![formatos](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/franjas-que-arman-la-toma.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

**Nivel de paridad**: mismo armado, luz, color y contraste que el reel. Sigue por debajo en el reparto: allá los mismos personajes vuelven en varios planos y hay cabalgata en grupo; aquí son tomas de rodajes distintos, unidas por el color.
