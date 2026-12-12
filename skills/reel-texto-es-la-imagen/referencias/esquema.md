# Esquema del proyecto JSON (`texto_imagen.py`)

Coordenadas y tamaños son **fracciones**: `caja` = `[x, y, ancho, alto]` relativos al marco de la escena; `tam` = tamaño de fuente como fracción del **ancho** del marco. Tiempos en segundos; dentro de una escena, los tiempos de `aparicion`, `visible`, `desde` son relativos al `inicio` de la escena.

```jsonc
{
  "lienzo": {"w": 1080, "h": 1920, "fps": 30, "dur": 12.0, "fondo": "#000000"},
  "words": "words.json",                // opcional: tiempos por palabra de la voz (words@1)
  "fuentes": {"mi_serif": "fonts/MiSerif.ttf"},   // opcional: alias extra (ruta relativa al proyecto)
  "marco": {"tipo": "completo"},        // completo | banda {alto, y} | caja {caja}; también por escena; "radio" redondea
  "acabado": {"grano": 0.03, "vineta": 0, "parpadeo": 0, "desenfoque": 0},   // también por escena
  "escenas": [ {
      "inicio": 0, "fin": 3.6,
      "marco": {"tipo": "banda", "alto": 0.32},
      "fondo": {...}  |  "fondos": [{...}, {...}], "alternar": "palabra" | 1.2,
      "entrada": {"tipo": "fundido" | "flash", "dur": 0.2, "color": "#000"},
      "capas": [ ... ]
  } ]
}
```

## Fondos (`fondo`, `fondos[]`, `rect.fondo`)
- `{"tipo":"color","color":"#7A1E2C"}`
- `{"tipo":"textura","clase":"papel|rayado|acuarela|doblado|arrugado","color":"#F8ECEF","semilla":1}` — generadas por código.
- `{"tipo":"imagen","src":"material/x.jpg","foco":[0.5,0.4],"kenburns":[1.0,1.06],"filtro":{...}}`
- `{"tipo":"video","src":"material/x.mp4","inicio_clip":0,"kenburns":[1,1.05]}` (se repite en bucle)
- `filtro`: `{"invertir":true,"bn":true,"tinte":"#7A1E2C","tinte_fuerza":0.6,"brillo":1.0,"contraste":1.1}`

`alternar:"palabra"` cambia de fondo con cada palabra nueva de la **primera** capa de texto de la escena; con un número, cada N segundos. `color_por_fondo` en la capa de texto da el color para cada fondo (mismo orden).

## Capa `texto`
| Clave | Valores |
|---|---|
| `texto` | palabras separadas por espacio; ` / ` o salto de línea = renglón nuevo; `{alias}palabra` usa `estilos[alias]`; `*palabra*` = palabra clave |
| `modo` | `lineas` (ajuste por ancho + cortes) · `justificado` · `escalonado` (`paso_escalon`, `centrar_bloque`) · `disperso` (`posiciones` [[fx,fy]…] o anillo automático, `semilla`) · `crawl` (`crawl:{desde,hasta}` en fracción de la altura) |
| `caja`, `alinear`, `vertical` | `izq/centro/der/justificar`; `arriba/centro/abajo` |
| `fuente`, `tam`, `color`, `mayus`, `interlineado`, `espacio` | estilo base; `espacio` = hueco entre palabras en fracción del tamaño (0.28) |
| `estilos`, `estilos_linea` | diccionario de estilos y lista de alias por renglón |
| `contorno` | `{"color":"#000","px":4}` · `hueco: true` = solo contorno |
| `halo`, `sombra` | blur del brillo (px) · `{"blur":6,"opacidad":0.5,"dx":0,"dy":4}` |
| `aparicion` | `{"tipo":"todo","desde":0}` · `{"tipo":"palabra","modo":"uniforme","intervalo":0.3,"desde":0}` · `{"modo":"beat","bpm":100,"subdivision":2,"cada":1}` · `{"modo":"words","adelanto":0.03}` · `{"modo":"lista","tiempos":[…]}` |
| `entrada_palabra` | `{"tipo":"corte"}` (por defecto) · `fundido` · `subir` (`px`) con `dur` |
| `clave` | `{"variantes":[{"fuente":…,"tam":…,"hueco":…,"mayus":…}], "ciclo":0.25, "espera":0, "vueltas":2, "parar_en":0, "anclar":"centro"}` |
| `color_por_fondo` | lista de colores sincronizada con `fondos` |
| `visible` | `[t0, t1]` relativo a la escena |

## Otras capas
- `imagen`: `src` o `secuencia` + `intervalo` + `desfase`; `caja`, `radio`, `kenburns`, `filtro`, `sombra`, `visible`.
- `rejilla`: `caja`, `columnas`, `filas`, `hueco`, `celdas:[{src, pie, t?}]`, `orden` (índices de celda, 4 = centro), `desde`, `intervalo`, `fundido`, `tam_pie`, `pie_y`, `fuente_pie`, `color_pie`, `pie_alinear`, `filtro`.
- `libreta`: `caja`, `izq[]`, `der[]`, `intervalo`, `desfase`, `lomo`, `anillos`, `color_lomo`, `filtro`.
- `patron`: `texto`, `caja`, `fuente`, `tam`, `interlineado`, `color`, `mayus`.
- `pila`: `caja`, `fotos[]`, `intervalo`, `desde`, `rotacion`, `caida`, `escala_inicial`, `borde`, `color_borde`, `filtro`, `semilla`.
- `rect`: `caja`, `fondo`, `radio`, `opacidad`, `sombra`.

Orden de dibujo = orden en `capas`. Las capas de texto se maquetan una sola vez con la frase completa.
