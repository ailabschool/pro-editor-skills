# DdmKrMEN_b- — fichas por técnica

Todas viven en `kit/fx/sa_siluetas_contraste.py`, escena **`sa_silueta_reel`** (= `sa_silueta_roja` con `"perfil": "reel"`).
Los valores medidos son los predeterminados (`REEL`, `MAPAS`, `NIVELES`); cada clave se puede cambiar en el plano.

## 1. Rojo de un canal con curva
- **Qué es**: la luminancia del plano natural pasada por `R = exp(a + k·Y)`; G = 0; al saturar vira a rosa; la persona, negro puro.
- **Claves**: `rojo` (#ff0000), `curva` [a, k] ([2.663, 0.0139] abierto · [3.181, 0.0113] cerrado), `vineta` (0.124 abierto · 0 cerrado),
  `tope` (#fe0025), `negro` (1.0).
- **Ejemplo**: `{"scene":"sa_silueta_reel","dur":36,"src":"src/cielo_nubes.jpg","figura":{"modo":"abierto","brazos":0},"patron":[[36,"silueta"]],"clean":true,"look":"none"}`
- **QA**: canal verde en 0; mediana del rojo entre #8b0000 y #a30000; menos del 6 % del cuadro con R > 250.

## 2. Plano natural por mapa de degradado
- **Qué es**: el material se pasa a gris, se igualan sus percentiles 1·5·25·50·75·95·99 a los del reel (sin contar a la persona) y se
  colorea con el mapa luminancia → color. Así cualquier cielo (incluso en blanco y negro) sale con la paleta medida.
- **Claves**: `natural` `{"mapa": "cielo_azul" | "cielo_gris" | [[Y, "#hex"], …], "niveles": nombre | 7 valores | false}`; `natural: false`
  deja el material como viene. `suave` = desenfoque en px (14 cerrado, 3.2 abierto). `recorte` [x0, y0, x1, y1] y `flip_v` eligen la zona de la foto.
- **QA**: cielo mediano #96a9d7 (cerrado) o #9ea8bb (abierto) ±6 por canal.

## 3. Ventana fija que cambia por corte
- **Qué es**: un rectángulo quieto que muestra otro acabado durante 5–7 cuadros; la siguiente ventana entra por corte.
- **Pieza del patrón**: `[cuadros, estado, ventana]` con ventana `{"tipo":"rect","x0":…,"y0":…,"x1":…,"y1":…}` (fracciones del cuadro).
  - Con `"dentro": "claro" | "negativo" | "color" | "silueta"`: el `estado` queda fuera y `dentro` se ve en la ventana.
  - Sin `dentro` (uso anterior): el `estado` se ve dentro y fuera queda el plano a color.
  - `gain`: brillo del acabado de dentro (0.9 natural, 0.93 rojo). `filo`: `{"lado":"arriba","px":[4,8],"color":"#000000"}`.
- **Ejemplo plano 1**: `[5,"silueta",{"tipo":"rect","x0":0.4094,"y0":0,"x1":0.5906,"y1":1,"dentro":"claro"}]`
- **Ejemplo plano 2**: `[7,"silueta",{"tipo":"rect","x0":0.3245,"y0":0.4139,"x1":0.7083,"y1":0.6056}]`
- **Regla**: tres ventanas seguidas, cada una en otro sitio y con más área que la anterior; después, el acabado a cuadro completo.

## 4. Acabados de revelado
- **claro**: persona recortada sobre `#fcfcfc` (`claro` `{fondo, gain 3.2, desat 0.6, sube 4}`).
- **negativo**: luminancia invertida con tono conservado (`negativo` `{sat 1.5, tono 6, luz 0.89}`).
- **color**: el plano natural; **silueta**: el rojo.

## 5. Persona por código
- **`figura` `{"modo":"busto"}`**: cabeza rizada y hombros de espaldas; `sube` = cuadros clave del descenso de la cabeza en fracción del alto
  (`[[0,.178],[14,.105],[29,.054],[57,0],[121,-.018]]`).
- **`figura` `{"modo":"abierto"}`**: cuerpo entero lejos; `brazos` = cuadros clave del ángulo bajo la horizontal
  (`[[0,52],[43,29],[87,16],[105,8],[140,0]]`).
- Comunes: `x`, `y`, `escala`, `seed`. Sin `figura`, la escena usa `matte` (video de máscara) o MediaPipe en vivo, igual que antes.

## 6. Montaje completo
`python3 build_edl_reel.py` escribe los dos planos con sus patrones: `58·5·5·5·49` y `88·7·5·5·36` cuadros a 29.97 fps.
Variantes: `ailab` (naranja, gancho y CTA) y `vertical` (1080×1920; mueve figura y ventanas con la misma transformación).
