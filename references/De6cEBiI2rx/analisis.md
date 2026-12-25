# Análisis de De6cEBiI2rx — «revelado por rectángulos»

Reel vertical 1080×1920, 24 fps, 392 cuadros (16.36 s). Todo el contenido vive en una **franja apaisada de 1080×608 px**
(razón 1.776, filas 656–1263, centrada) sobre negro puro. Sin texto, sin subtítulo, sin logotipo.
Solo se analiza lo visual. Medido cuadro por cuadro (`ffmpeg -vsync 0`, diferencias entre cuadros y cajas por
componentes conexas); las coordenadas van en fracción de la franja (x de 0 a 1 sobre 1080, y de 0 a 1 sobre 608).

## La técnica en una frase
El plano B no entra por corte: se **asoma por rectángulos de borde duro** encima del plano A. Cada rectángulo es una
ventana a B (B sigue corriendo debajo). La ventana salta de sitio o suma bloques cada 2–6 cuadros, a ratos se apaga
1–2 cuadros, y al final B queda «casi completo» (encogido, con A asomando como marco) y **parpadea A/B de a 1 cuadro**.
El corte real al siguiente par A/B es seco.

## Reglas medidas
| Qué | Valor |
|---|---|
| Borde de la ventana | Duro, 0 px de difuminado. **Sin marco, sin sombra, sin desfase de color** (ampliado ×3) |
| «Borde de color» aparente | Es el plano A asomando alrededor de B encogido. B casi completo ocupa x 0.051–0.949, y 0.051–0.949 (89.8 %) en 3 de 6 revelados; 0.081–0.919 (84 %), 0.016–0.985 (97 %) y 0.022–0.967 × 0.13–1.0 en los otros |
| Registro | En 6 de 9 tramos la ventana enseña el trozo de B que quedará justo ahí (diferencia media 2–10 niveles contra el cuadro final). En 3 tramos (tiras, retrato chico) la ventana **reencuadra**: muestra otro recorte de B, más cerrado |
| Duración de cada estado | 1–8 cuadros; lo más común 3 y 4 cuadros (0.125–0.167 s). Mediana 4 |
| Espera antes de la 1.ª ventana | 2–9 cuadros de A limpio (7, 9, 8, 9, 2, 3, 3, 4) |
| Duración del revelado (1.ª ventana → B casi completo) | 33, 20, 18, 24, 21, 27 cuadros (0.75–1.4 s) |
| Apagones (A solo en medio del revelado) | 1–6 cuadros |
| Estrobo final A/B | 5–13 alternancias de **1 cuadro** (5, 12, 7 y 13 en los cuatro tramos que lo llevan) |
| Brinco de 1 cuadro | En 6 pasos la ventana aparece corrida 0.012–0.05 del ancho en su primer cuadro y luego se asienta |
| Golpe de zoom en A | Al cambiar de ventana A salta de escala (×1.12–1.6) en 5 pasos; no hay zoom continuo |
| Giro | Solo en el último tramo: recuadro de 0.55 × 0.86 girado **33.5°** en sentido horario, contenido girado con él |
| Grano | Las ventanas de B llevan grano visible (σ ≈ 8–10 niveles); A casi limpio. En las cajitas el grano es fuerte (σ ≈ 25) |
| Aberración cromática / viñeta / bloom | No hay (bordes limpios). Solo resplandor en el plano oscuro que «se enciende» |
| Look (HyperFrames) | luma 29, contraste 55.1, saturación 0.162, calidez −1.6. Colores planos muy saturados, negros profundos |
| Cortes secos reales | cuadros 50, 97, 145, 196, 230, 236, 243, 244, 293, 345 (planos de 0.04–2.17 s) |

## Línea de tiempo (cuadro global → estado)
**1) 0–49 «salta»**: A 0–6 · ventana vertical der. (0.52–0.746 × 0.115–0.895) 7–12 · vertical izq. (0.256–0.504) 13–16, A salta de
escala · media superior (0.252–0.761 × 0.105–0.618) 17–22, corrida +0.04 en el cuadro 17 · media inferior (0.243–0.752 × 0.487–0.979)
23–27 · A solo 28–29 · tira (0.027–0.969 × 0.347–0.637) 30–33 · A 34 · tira baja (y 0.623–0.947) 35–37 · A 38–39 · B casi completo
40–44 · estrobo A/B 45–49.
**2) 50–96 «silueta roja»**: plano casi negro con contornos rojos 50–58 · ventana chica (0.535–0.687 × 0.196–0.446) 59–62 ·
(0.343–0.687 × 0.401–0.651) 63–66 · (0.326–0.687 × 0.661–0.911) 67–70 · grande (0.286–0.687 × 0.196–0.924) 71–78 · B al 89.8 %
79–81 · destello azul 82–83 · B 84–85 · rojo 86 · B 87–96.
**3) 97–144 «acumula»**: A 97–104 · bloque (0.326–0.683 × 0.628–0.987) 105–110 · columna (y 0.02–0.987) 111–113 · + bloque
(0.683–0.984 × 0.02–0.52) 114–116 · todo a la derecha 117–119 · + bloque (0.017–0.326 × 0.45–0.987) 120–122 · B al 97 % 123–144.
**4) 145–195 «se enciende»**: A oscuro 145–153 · tira reencuadrada (0.045–0.908 × 0.107–0.431) 154–161 · cuadritos 2×2 de 0.21 × 0.31:
162–163, 164–167, 168, 169–170 (A sube de brillo en cada uno) · ventana (0.30–0.77 × 0.07–0.72) 171 · A con resplandor 172–177 ·
B al 89.8 % 178–183 · estrobo A/B 184–195, los últimos 4 con falla digital (barras corridas, bloques verdes y rojos).
**5) 196–229 «columna»**: luna 196–197 · columna (0.40–0.593 × 0.349–0.967) 198–199 · A 200–201 · cajita (y 0.026–0.184) 202–203 ·
A 204 · columna completa (y 0.026–0.957) 205–209 · A 210–213 · mitad derecha (0.50–0.949 × 0.051–0.949) 214–218 · B al 89.8 %
219–225 · A 226–229.
**6) 230–243**: ventana 4:3 (x 0.14–0.86) sobre gris #222222 con duotono azul/naranja, dos planos de 6 y 7 cuadros; inserto de 1 cuadro.
**7) 244–292 «L»**: A con HUD rojo translúcido 244–246 · retrato chico reencuadrado (0.72–0.93 × 0.20–0.57) 247–250 · se alarga
(y hasta 0.92) 251–253 · salta al centro (0.41–0.665 × 0.17–0.57) 254–257 · se ensancha (0.185–0.665) 258–261 · L 262–265 ·
bloque completo (y hasta 0.92) 266–269 · A 270–273 · B al 84 % 274–277 · estrobo 278–284 · A 285–292.
**8) 293–344 «cajas»**: A 293–295 · 9 cajitas (0.05–0.13 de ancho × 0.05–0.10 de alto, fila y 0.34–0.53) con el MISMO plano lavado y
con grano: prende 296, 298, 300–301, 307–311 · se suman 4 cajas grandes debajo, una cada 3 cuadros (312, 315, 318, 321) · tira
sólida (0.014–0.985 × 0.336–0.724) 324–325 · parpadeo 326–330 · A 331–336 · tira 337–344.
**9) 345–391 «tiras + giro»**: A 345–348 · tiras de 0.57 × 0.28 reencuadradas: 349–352, 353–357 (corrida +0.05 en 353),
358–361, 362–365 · recuadro girado 33.5° centro (0.805, 0.82) 366–369 · centro (0.605, 0.60) 370–372 · A 373–378 · estrobo del
recuadro 379–391.

## El ejemplo de hoy
`examples/rectangulos_revelado` ya no calca el reel plano por plano: aplica sus nueve patrones, sus tiempos y sus medidas a tomas
filmadas («Las dos», 420 cuadros). Cambia a propósito tres cosas: llena el cuadro (sin franja), limita el golpe final a 5 cuadros
por seguridad de quien es fotosensible y no usa animación. La tabla que sigue es de la reconstrucción de 392 cuadros con la que se
comprobó el plugin; quedó en el historial del repo.

## Paridad de la reconstrucción anterior (392 cuadros)
HyperFrames 0.10.36: **energy r = 0.902, lag 0 s**, mean_ratio 1.07, peak_ratio 0.72. **look same_look = true**: luma 0.96,
contraste 0.93, saturación 1.20, calidez +0.8. Cortes reales detectados en ambos: 97, 145, 230, 243, 293, 345 (6 de 6).

| Técnica | Estado | Nota |
|---|---|---|
| Franja 1080×608 sobre negro | IGUAL | misma caja |
| Ventana registrada de borde duro | IGUAL | mismas coordenadas y cuadros |
| Ventana que salta + apagones | IGUAL | |
| Acumulación de bloques | IGUAL | |
| B casi completo con A de marco (inset) | IGUAL | 4 insets medidos |
| Estrobo A/B de 1 cuadro | IGUAL | |
| Brinco de 1 cuadro (`dx`) | IGUAL | |
| Ventana reencuadrada (tiras, retrato) | IGUAL | el recorte exacto depende del material |
| Recuadro girado 33.5° | IGUAL | |
| Cajitas que se multiplican → tira | CASI | en el original cada cajita encierra un objeto del plano; aquí van en las mismas posiciones pero no siguen objetos |
| Silueta oscura con contorno rojo | CASI | se hace por código (bordes de Canny); el original es un dibujo |
| Plano que se enciende (resplandor) | CASI | sube ganancia y halo de todo el plano; en el original brillan sobre todo los ojos |
| Falla digital | CASI | barras y bloques de ruido propios, no el mismo patrón |
| Golpes de zoom en A | CASI | mismos cuadros; escalas aproximadas |
| HUD translúcido | CASI | panel propio con cifras; no se copian los rótulos del original |
| Dibujo / animación | NO SE COPIA | material de dominio público con look de celdas por código, a propósito |
