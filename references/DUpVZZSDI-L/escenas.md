# DUpVZZSDI-L — fichas por técnica / escena

Cuadros a 12 fps (cuadro = segundo × 12). Tamaños en fracción del ALTO (1080), x en fracción del ancho (1348).
Cada ficha dice qué se midió y con qué escena de `kit/fx/vo_objetos_tipo.py` se rehace.

## 1. Objeto que gira + texto gris enorme detrás (ref 8–35 · 0.67–2.92 s) → `vo_celular`
- Fondo liso `#f1f1f1`. Celular centrado, alto 0.50 → 0.47 H; 8 cuadros de giro, **una pose distinta por cuadro** (espalda → canto → frente), sin interpolar.
- Texto gris `#a9a9a9`, sans negrita (≈700), **0.28 H**, tracking −0.06, interlineado 0.93 em, alineado a x = 0.10, tres líneas. Va **detrás** del objeto (el objeto tapa letras).
- Entrada de palabras: cuadros 8, 11, 13, 18 del plano (2–5 cuadros entre palabras). Cada palabra entra 0.22 em abajo y se asienta en 2 cuadros.
- Toque (cuadro 17): anillo amarillo `#e9f01a` que crece 0.028 H por cuadro con resplandor; el texto gris se aclara 14 % por cuadro.
- Empuje al botón (cuadros 21–27): escala por cuadro ×1.2, 1.5, 2.2, 4, 6.5, 11, 17 → termina en negro `#101010` con aro + punto blancos.
- Sustitución: el dedo real del original es un puntero circular dibujado.

## 2. Luz de color que barre desde un punto (ref 36–51 · 3.00–4.33 s) → `vo_luz`
- Negro `#101010`, punto blanco fijo de radio 0.058 H en el centro.
- **Estrobo: cada cuadro es una luz distinta** (16 cuadros: 11 con luz, 5 solo punto). Tipos: cuña grande (abertura 95–215°, hacia la derecha, abajo o izquierda), halo chico (radio 0.09–0.24 H).
- Colores medidos: amarillo `#f4f03a` con borde verde `#35c04a`; blanco‑rosa `#fff1ea` con borde rojo `#ff4a1e`; rosa `#ffd8ff` con borde magenta `#c22adf`; cian `#34e6e0`.
- La cuña nace detrás de un disco negro de radio 0.07–0.34 H (borde suave σ≈0.012 H) y lleva rayas horizontales de video (filas de 1–3 px atenuadas 0–45 %).

## 3. Contador con resplandor (ref 52–65 · 4.33–5.50 s) → `vo_contador`
- Negro con retícula tenue (líneas `#1a1a1a`). Cifra blanca peso 500, **0.25 H**, tracking −0.05, centrada.
- Pop de entrada: escala 0.62 → 0.80 → 1.0 (3 cuadros). El símbolo de moneda cambia cada 1–3 cuadros (7 símbolos en 14 cuadros).
- Pelota verde `#7cf23a` (radio 0.047 H) que entra desde abajo‑izquierda en 5 cuadros y toca la cifra justo antes del corte.

## 4. Titular negro enorme en minúsculas + objeto chico (ref 66–85 · 5.50–7.17 s) → `vo_titular`
- Fondo `#f0f0f0`. Texto negro `#111`, peso 900, **0.215 H**, tracking −0.07, **interlineado 0.82 em** (las líneas casi se tocan), x = 0.085, tope y = 0.085. Tres líneas, 6 palabras: una palabra por cuadro (cuadros 1–6).
- Objeto recortado (0.20 H) con sombra corta: entra girando y se asienta abajo a la derecha (0.82, 0.775) en 6 cuadros. Luego 14 cuadros quietos (lectura).

## 5. Rollo de película + texto a máquina + contador + pausa (ref 86–153 · 7.17–12.83 s) → `vo_rollo`
- Fondo degradado gris: `#cfccd0` arriba‑izq → `#b2b1b4` abajo, más claro a la derecha (`#dcdcdc`). Grano σ≈1.6.
- Caída: el cartucho (0.40 × 0.27 H) entra por arriba girado −24° y aterriza en 4 cuadros (y centro 0.845), rebote de 1 cuadro y balanceo ±3.5° que se amortigua en ~14 cuadros. Sombra elíptica bajo la base.
- La tira (ancho 0.33 H, perforaciones blancas, fotogramas café) sale hacia arriba. Un fotograma negro lleva el texto.
- Texto a máquina: blanco, peso 500, 0.034 H, 4 líneas; ~1.6 caracteres por cuadro; **bloques amarillos `#e9e032`** hacen de cursor (uno al final de la línea, otro bajo la línea siguiente).
- Cuadros 21–24: el rollo se desliza de x 0.50 a 0.79 y la tira sube 0.23 H; luego sube lento (0.024 H/cuadro).
- «+$0.25» verde `#2f7d32`, peso 500, 0.047 H, en (0.37, 0.425): entra en 3 cuadros (alfa 0.25/0.6/1), flota hacia arriba; a los 11 cuadros nace otra y la anterior queda de fantasma 2 cuadros.
- **Pausa** (cuadro 44 del plano): la imagen se congela al 11 % de brillo (+12) y entra el ícono de pausa blanco: 2 barras de 0.055 W × 0.32 H separadas 0.04 W, pop 0.72 → 0.9 → 1. Dura 24 cuadros (2 s) sin nada más: es el silencio visual del video.

## 6. Fotos impresas que caen sobre la mesa (ref 173–199 · 14.42–16.67 s) → `vo_mesa`
- Mesa de madera (`#7a6845`, tablas horizontales). Fotos con marco blanco tipo instantánea (lado 0.40 H) que caen una tras otra (cuadros 0, 2, 6, 7, 10): cada una entra ×1.35 y girada +14°, se asienta en 2 cuadros.
- El pie de la primera foto lleva el texto (peso 500), escrito palabra por palabra.
- Cuadro 11: **corte a plano inclinado cercano** (perspectiva, ×1.9) con desenfoque de profundidad en el tercio superior; sigue un empuje lento 1.2 %/cuadro.
- Sustitución: las fotos de animales/memes del original son imágenes abstractas en semitono generadas.

## 7. Cámara instantánea: giro, impresión, flash, desenfoque y texto con brillo (ref 200–247 · 16.67–20.67 s) → `vo_camara`
- Negro con foco de luz suave (`#2c2c2e` al centro → `#101010`). La cámara gira en 4 cuadros (ancho 0.5/0.28/0.6/0.86 → 1) mientras sube la luz; cuadros 3–10 sale la foto por abajo.
- Cuadros 20–22: flash (resplandor σ≈0.05 H desde la ventana del flash) y un cuadro inclinado −7°.
- Cuadro 23 en adelante: **toda la imagen se desenfoca (σ = 0.011 H) y baja a 82 %**; encima entra texto blanco peso 500, **0.075 H**, centrado, 2 líneas, con resplandor que decae en 8 cuadros hasta 40 %. Palabras en cuadros 28, 30, 32, 34.
- La última palabra pasa a **cursiva negrita** 3 cuadros después de entrar. Salida: las palabras se quitan en orden de lectura, una por cuadro (44, 45, 46). Último cuadro: destello a gris claro (+105).

## 8. El mismo objeto simplificado sobre claro + texto con una palabra en cursiva (ref 248–270 · 20.67–22.58 s) → `vo_titular` con `obj.tipo = "camara"`
- Fondo `#ededed` con piso desde y = 0.53 (12 niveles más oscuro). La cámara pierde detalle en 2 cuadros (versión plana, sombra dura) y queda abajo a la derecha (0.73, 0.70), alto 0.6 H.
- Texto negro peso 500, **0.16 H**, interlineado 1.0, x = 0.04, y = 0.04. Palabras en cuadros 2, 4, 5, 6, 7; la palabra clave cambia a cursiva negrita en el cuadro 10.

## 9. Cortina a negro + texto chico con resplandor (ref 271–291 · 22.58–24.33 s) → `vo_titular` + `tin: vo_cortina`
- Cortina vertical seca de 2 cuadros (el negro entra por la izquierda).
- Texto blanco peso 400, **0.058 H**, centrado (0.5, 0.435), 2 líneas, interlineado 0.9. Resplandor ancho al entrar (radio ≈0.085 H, +20 niveles a 0.2 H del texto) que se apaga en 9 cuadros. Queda quieto 1 s. Salida: la primera palabra se va un cuadro antes.

## 10. Asterisco + texto pequeño (ref 313–335 · 26.08–28.00 s) → `vo_titular` con `aster: true`
- 5 cuadros de negro vacío; luego asterisco de 8 puntas + 2 líneas blancas peso 400, 0.066 H, en (0.585, 0.20). Cada palabra entra de gris a blanco en 4 cuadros (alfa 0.35/0.6/0.8/1). Segunda línea 7 y 11 cuadros después.

## 11. Pila de fotos que se duplica en diagonal (ref 336–375 · 28.00–31.33 s) → `vo_estela`
- Negro. Foto cuadrada B/N de alto contraste (lado 0.256 H) con borde blanco fino. Cada 2–4 cuadros aparece una copia **detrás**, desplazada (+0.077 W, −0.058 H): cuadros 1, 3, 7, 10, 13, 15, 17, 19, 22, 24, 26 → estela de hasta 11 copias que sale del cuadro.
- La base salta de posición en seco (y 0.37 → 0.47 → 0.36).
- Texto mono de píxel (VT323), ≈0.05 H, alineado a la derecha contra el borde izquierdo de la foto, 3 líneas, palabra por palabra.

## 12. Brazo en nube de puntos + celular que estalla + dos textos (ref 393–444 · 32.75–37.08 s) → `vo_brazo`
- Brazo como nube de puntos blancos (semitono estocástico, celda 3 px, la semilla cambia cada cuadro → hormigueo). Entra desde arriba a la derecha en 4 cuadros y baja la mano 0.03 H.
- Celular acostado (paralelogramo claro) abajo a la izquierda, entra en los cuadros 3–7.
- Cuadro 12: chispa → bola (6 cuadros) → hongo (9 cuadros) → columna de llama amarilla que parpadea (alto ≈0.2 H).
- Texto chico arriba a la izquierda: blanco peso 400, **0.05 H**, tracking −0.08, interlineado 0.9, 4 líneas en (0.05, 0.06), palabra por palabra durante 29 cuadros.
- Texto grande abajo a la derecha: blanco peso 400, **0.115 H**, alineado a la derecha en x = 0.946, y = 0.735; palabras en 19, 20, 21, 23, 24.
- Últimos 4 cuadros: todo baja a 35 %.

## 13. Cierre (ref 446–469 · 37.17–39.17 s) → `vo_titular`
- Negro. 2 líneas blancas peso 400 centradas, **0.062 H**, interlineado 0.97, con 2–3 palabras en cursiva. Una palabra por cuadro (10 cuadros), resplandor que decae en 6. Fundido a 30 % en los últimos 8 cuadros.

## No reconstruidas (y por qué)
- 0–7: mano real con celular y destello → persona real.
- 154–172: mono recortado + «saldo» → meme; el texto grande arriba‑izquierda ya está en la ficha 8 y la salida es un giro 3D de 3 cuadros.
- 292–312: capturas de tienda en scroll + caricatura meme → marcas y meme. Técnica: lista que sube a saltos cada 3–4 cuadros con dos recortes fijos encima.
- 376–392: la estela se recoge (opción `retira` de `vo_estela`) y nace una segunda estela hacia arriba‑izquierda.
