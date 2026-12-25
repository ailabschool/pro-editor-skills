# DUpVZZSDI-L — análisis medido

Reel de Instagram DUpVZZSDI-L · 39.2 s · 1348×1080 (5:4) · **12 fps** · 470 cuadros. Solo se analiza lo visual.
Herramientas: ffmpeg (todos los cuadros), diferencia media entre cuadros consecutivos, cajas de texto por umbral, HyperFrames 0.10.36.

## Cadencia

- El archivo está a 12 fps y **452 de 470 cuadros son distintos** (solo 18 repetidos, todos en momentos quietos: pausa, lectura final).
  No es animación a 24 fps con cuadros dobles: la sensación de stop‑motion viene de animar «a unos» a 12 fps, con poses que saltan.
- Los movimientos duran 2–8 cuadros. Entradas de objeto: 4–8 cuadros. Entradas de palabra: 1–2 cuadros.

## Mapa de tiempos (cuadro = segundo × 12)

| Cuadros | Segundos | Fondo | Qué pasa |
|---|---|---|---|
| 0–7 | 0.00–0.67 | negro | mano con celular entra desde abajo‑izq.; destello en el cuadro 7 |
| 8–35 | 0.67–3.00 | claro `#f1f1f1` | celular gira 8 cuadros; texto gris enorme detrás (palabras en 16, 19, 21, 26); dedo toca (22–25); anillo amarillo (25–29); empuje al botón (29–35) |
| 36–51 | 3.00–4.33 | negro | punto blanco + luz de color distinta cada cuadro (11 de 16 cuadros con luz) |
| 52–65 | 4.33–5.50 | negro + retícula | contador «0.0» con símbolo que cicla (7 símbolos); pelota verde entra (61–65) |
| 66–85 | 5.50–7.17 | claro `#f0f0f0` | titular negro enorme, 6 palabras en 6 cuadros; objeto chico se asienta abajo‑der.; 14 cuadros quieto |
| 86–129 | 7.17–10.83 | degradado gris | rollo cae (86–90), se mece; texto a máquina con bloques amarillos (98–120); se desliza a la derecha (107–110); «+$0.25» (109, 120) |
| 130–153 | 10.83–12.83 | misma imagen al ~11 % | ícono de pausa gigante (pop 3 cuadros), 2 s quieto |
| 154–172 | 12.83–14.42 | degradado gris | recorte + cifra grande arriba‑izq.; sale girando en 3D (170–172) |
| 173–199 | 14.42–16.67 | mesa de madera | fotos impresas caen (173, 175, 179, 180, 183); corte a plano inclinado con desenfoque (184) |
| 200–247 | 16.67–20.67 | negro con foco | cámara instantánea gira (200–203), imprime (203–210), flash (220–222), desenfoque (223) + texto con brillo (228–234), salida palabra a palabra (244–246), destello (247) |
| 248–270 | 20.67–22.58 | claro `#ededed` | cámara simplificada; texto arriba‑izq. (250–255); palabra pasa a cursiva (258) |
| 271–291 | 22.58–24.33 | negro | cortina de 2 cuadros; texto chico centrado con resplandor (271–278); quieto 1 s |
| 292–312 | 24.33–26.08 | claro | capturas de tienda en scroll a saltos + caricaturas (no se reconstruye) |
| 313–335 | 26.08–28.00 | negro | 5 cuadros vacíos; asterisco + texto pequeño arriba‑der. (318, 319, 326, 330) |
| 336–392 | 28.00–32.75 | negro | pila de fotos que se duplica en diagonal + texto mono; segunda estela; se recoge |
| 393–444 | 32.75–37.08 | negro | brazo en nube de puntos; celular acostado; chispa (405) → hongo → llama; texto chico arriba‑izq. y grande abajo‑der. (412–417); baja a 35 % (442–445) |
| 446–469 | 37.17–39.17 | negro | cierre: 2 líneas centradas con cursivas (446–455); fundido (463–469) |

15 planos en 39.2 s (media 2.6 s); el más corto 1.1 s, el más largo 3.7 s. Dentro de cada plano hay un evento cada 1–3 cuadros.

## Tipografía

- Una sola familia grotesca muy apretada (equivalente libre: **Inter Tight**, OFL) en 3 usos: negra 900 en minúsculas (titular), 400–500 (lectura) y cursiva negrita de la misma familia para la palabra clave. La cursiva **no es serif**.
- Tracking medido ≈ −0.06 em (titular −0.07, texto chico −0.08: las letras se tocan). Interlineado 0.82 em en el titular (0.176 H de línea a línea con fuente 0.215 H), 0.9–1.0 en lectura.
- Fuente mono de píxel en la estela (equivalente: VT323, OFL).
- Cajas medidas (fracción del cuadro): titular negro x 0.085–0.88, y 0.104–0.619 · contador y 0.392–0.607 · pausa x 0.423–0.574, y 0.34–0.66 · texto con brillo sobre cámara x 0.261–0.733, y 0.417–0.566 · texto sobre claro líneas en y 0.056–0.174 y 0.214–0.337 · chico centrado x 0.329–0.668, y 0.438–0.545 · asterisco+texto x 0.509–0.852, y 0.206–0.33 · chico arriba‑izq. x 0.05–0.459, y 0.066–0.249 · grande abajo‑der. x 0.576–0.946, y 0.74–0.938 · cierre x 0.171–0.829, y 0.441–0.557.

## Color

| Elemento | Hex |
|---|---|
| Negro de fondo | `#101010` (nunca `#000`) |
| Claro | `#f0f0f0` / `#f1f1f1` / `#ededed` |
| Degradado gris | `#cfccd0` (arriba‑izq.) · `#d8d8d8` (arriba‑der.) · `#b2b1b4` (abajo‑izq.) · `#c8c8c8` (abajo‑der.) |
| Texto gris detrás | `#a9a9a9` |
| Amarillo de acento (anillo, bloques, cartucho) | `#e9f01a` / `#e9e032` |
| Verde del contador «+» / pelota | `#2f7d32` / `#7cf23a` |
| Luces | amarillo `#f4f03a`, verde `#35c04a`, magenta `#c22adf`, rosa `#ffd8ff`, rojo `#ff4a1e`, cian `#34e6e0` |
| Pausa (fondo) | `#232323`–`#262626` |

## Resplandor del texto blanco

Perfil vertical medido en el centro del cuadro durante la entrada del texto chico (cuadro 274): +3 niveles a 0.24 H del texto, +8 a 0.15 H, +21 a 0.06 H.
Cuatro cuadros después ya solo hay +3 a 0.03 H y a los 10 cuadros es 0. Es decir: halo ancho (σ ≈ 0.08 H) al entrar que se apaga en ~9 cuadros.

## Textura

Grano mínimo: σ 0.2 (negro), 0.4 (pausa), 0.7 (claro), 1.6 (degradado gris). Suavizado leve y franja de color de 1 px en bordes de alto contraste (aspecto de video).
Las luces de color llevan rayas horizontales (filas desplazadas/atenuadas). Sin viñeta.

## Paridad del ejemplo `examples/objetos_tipo` («La foto que falta», 241 cuadros)
Tema y texto propios; fotos de Mixkit.

| Técnica | Estado | Nota |
|---|---|---|
| Cadencia de 12 fps, texto palabra por palabra, tracking, tamaños | IGUAL | |
| Texto gris detrás del celular, anillo, empuje, luz de color, contador, pausa | IGUAL | |
| Instantáneas, mesa inclinada, negativos y estela con fotos reales | IGUAL | |
| Celular y cámara | CASI | dibujados por código; el reel usa modelos 3D y una mano filmada |
| Recortes de humor (mono, memes, tienda), brazo y explosión | NO | se quitaron de la pieza; `vo_brazo` sigue en el plugin |
