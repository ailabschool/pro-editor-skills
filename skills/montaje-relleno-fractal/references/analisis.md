# Análisis cuadro a cuadro — reel DdRkI5hMu64 (relleno fractal en máscara)

Original: 1620x1080, 23.976 fps, 192 cuadros (8.01 s), VP9. Medido sobre los 192 cuadros a 540x360
(diferencia contra la mediana de cada escena + color medio de los píxeles que cambian) y con hojas de 12 fps.
Nombres de estilo: letra del análisis = nombre en `kit/fx/texturas_fractales.py` (ver `texturas.md`).

## Planos

| # | Cuadro inicial | Cuadros | Sujeto | Fondo | Cámara |
|---|---|---|---|---|---|
| 1 | 0 | 19 | Ojo en macro (iris relleno; pupila y brillo se conservan) | Piel cálida rojo-naranja, lado derecho negro (viñeta fuerte) | Casi fija, deriva mínima; ojo cerrado 0-2, se abre en 3-4 |
| 2 | 19 | 19 | Silueta de perfil (busto, mira a la derecha, cabeza algo agachada) | Blanco #fcfafd (253,250,252 BGR) | Fija |
| 3 | 38 | 18 | Persona sentada de espaldas/3⁄4 en un cuarto | Cuarto en penumbra rosa-malva, cortinas, primer plano izquierdo desenfocado con fuga de luz verde | Fija, levemente suave |
| 4 | 56 | 24 | Dos manos (abajo-izq. apuntando a la derecha; arriba-der.) | Negro puro con campo de estrellas muy tenue y un brillo cálido pequeño al centro que late | Fija |
| 5 | 80 | 27 | Silueta negra frontal de busto con mano levantada | Halo circular cian claro→lavanda (centro ~0.49,0.5; r ≈ 0.36 H) sobre azul noche, esquinas casi negras | Fija |
| — | 107 | 1 | Destello | El plano del campo INVERTIDO (cielo salmón BGR ~111,134,212; suelo casi blanco ~220,225,230) con un estallido de luz blanca en el centro del horizonte (254) | — |
| 6 | 108 | 84 | Persona de espaldas caminando en una llanura (camisa clara, pantalón oscuro) | Cielo cian uniforme (BGR ~146,124,42), horizonte a 0.68 H, suelo casi negro con grano, lucecitas rojas lejanas | Fija; la persona se aleja despacio |

Cortes HyperFrames: 19, 38, 56, 80 (+ destello en 4.458 s = cuadro 107).

## Mediciones

- **Duración de cada textura: 1 cuadro** (no 2: la hoja a 12 fps lo escondía). Ciclo de 9 estilos, siempre en el
  mismo orden: S abismo → C cian → G oro → P lavanda → Z espiral → K rosa → R mandala → W marfil → L cobre.
  La fase salta en algunos cortes (ojo: S en el cuadro 7; perfil: S en 21; cuarto: S en 38; manos: S en 56; halo: S en 80).
- **Patrón prendido/apagado**:
  - Ojo, perfil, cuarto, manos: siempre prendido (en el ojo el párpado lo tapa en 0-2; en 3 ya se ve bajo el párpado).
  - Halo (80-106): `111111111 0 1111 0 111 000 111 000` → un ciclo completo, luego tramos de 4-3-3 con huecos 1-1-3-3.
  - Campo (108-191): `1111 00 11111 00 1111 0000 11111 0000 1111 0000000 11111 00000000 111 00000000000 111 0000000000000`.
    Encendidos de 3-5 cuadros; apagados que crecen 2,2,4,4,7,8,11,13 → se va frenando hasta quedarse apagado los últimos 13.
  - Al apagar y volver a prender, el ciclo sigue desde donde iba con saltos ocasionales (p. ej. 110 P → 111 K sin Z).
- **Borde de la máscara**: duro, antialias de ~1-1.5 px (compresión aparte). En siluetas sobre blanco el relleno se aclara
  levemente hacia el borde (envoltura de luz del fondo, ~6-10 px).
- **Movimiento de la textura**: no se mueve dentro de la máscara; cada cuadro es otra textura, composición radial centrada
  en el sujeto y escalada a su caja (p. ej. el centro de la espiral cae en el cuello/pecho).
- **Sombreado**: lo REEMPLAZA plano y opaco (no hay multiply/overlay; no se ve la ropa ni la piel debajo). En el ojo la pupila
  queda negra, el brillo especular encima, el párpado superior tapa el borde superior del iris y el anillo se oscurece hacia el limbo.
- **Gradación por escena**: ojo cálido rojo-naranja (piel BGR ~68,103,189, sombras 3,18,65) con viñeta lateral muy fuerte;
  perfil sin gradación (blanco limpio); cuarto rosa-malva suave (BGR ~86,117,106 a 224,191,191); manos negro puro;
  halo azul noche + cian; campo azul-cian frío (crepúsculo).
- **Párpado (0-3)**: 0-2 ojo cerrado (párpado con pestañas abajo), 3 abierto a la mitad con el relleno ya visible bajo el
  párpado, 4 abierto del todo.
- **Destello (107 ≈ 4.46 s)**: un solo cuadro entre el halo y el campo: negativo del primer cuadro del campo (255 − cielo cian = salmón, 255 − suelo negro = casi blanco) más un bloom radial blanco centrado en el horizonte (x≈0.5, y≈0.66). HyperFrames lo marca como flash, no como corte.

## Cuadro a cuadro (192)

| Cuadro | s | Escena | Relleno | Estilo | Nombre | Nota |
|---|---|---|---|---|---|---|
| 0 | 0.000 | ojo | 1 | G | oro | párpado cerrado (relleno tapado) |
| 1 | 0.042 | ojo | 1 | P | lavanda | párpado cerrado (relleno tapado) |
| 2 | 0.083 | ojo | 1 | Z | espiral | párpado cerrado (relleno tapado) |
| 3 | 0.125 | ojo | 1 | K | rosa | medio abierto |
| 4 | 0.167 | ojo | 1 | R | mandala |  |
| 5 | 0.209 | ojo | 1 | W | marfil |  |
| 6 | 0.250 | ojo | 1 | L | cobre |  |
| 7 | 0.292 | ojo | 1 | S | abismo |  |
| 8 | 0.334 | ojo | 1 | C | cian |  |
| 9 | 0.375 | ojo | 1 | G | oro |  |
| 10 | 0.417 | ojo | 1 | P | lavanda |  |
| 11 | 0.459 | ojo | 1 | Z | espiral |  |
| 12 | 0.501 | ojo | 1 | K | rosa |  |
| 13 | 0.542 | ojo | 1 | R | mandala |  |
| 14 | 0.584 | ojo | 1 | W | marfil |  |
| 15 | 0.626 | ojo | 1 | L | cobre |  |
| 16 | 0.667 | ojo | 1 | S | abismo |  |
| 17 | 0.709 | ojo | 1 | C | cian |  |
| 18 | 0.751 | ojo | 1 | G | oro |  |
| 19 | 0.792 | perfil | 1 | W | marfil |  |
| 20 | 0.834 | perfil | 1 | L | cobre |  |
| 21 | 0.876 | perfil | 1 | S | abismo |  |
| 22 | 0.918 | perfil | 1 | C | cian |  |
| 23 | 0.959 | perfil | 1 | G | oro |  |
| 24 | 1.001 | perfil | 1 | P | lavanda |  |
| 25 | 1.043 | perfil | 1 | Z | espiral |  |
| 26 | 1.084 | perfil | 1 | K | rosa |  |
| 27 | 1.126 | perfil | 1 | R | mandala |  |
| 28 | 1.168 | perfil | 1 | W | marfil |  |
| 29 | 1.210 | perfil | 1 | L | cobre |  |
| 30 | 1.251 | perfil | 1 | S | abismo |  |
| 31 | 1.293 | perfil | 1 | C | cian |  |
| 32 | 1.335 | perfil | 1 | G | oro |  |
| 33 | 1.376 | perfil | 1 | P | lavanda |  |
| 34 | 1.418 | perfil | 1 | Z | espiral |  |
| 35 | 1.460 | perfil | 1 | K | rosa |  |
| 36 | 1.502 | perfil | 1 | R | mandala |  |
| 37 | 1.543 | perfil | 1 | W | marfil |  |
| 38 | 1.585 | cuarto | 1 | S | abismo |  |
| 39 | 1.627 | cuarto | 1 | C | cian |  |
| 40 | 1.668 | cuarto | 1 | G | oro |  |
| 41 | 1.710 | cuarto | 1 | P | lavanda |  |
| 42 | 1.752 | cuarto | 1 | Z | espiral |  |
| 43 | 1.793 | cuarto | 1 | K | rosa |  |
| 44 | 1.835 | cuarto | 1 | R | mandala |  |
| 45 | 1.877 | cuarto | 1 | W | marfil |  |
| 46 | 1.919 | cuarto | 1 | L | cobre |  |
| 47 | 1.960 | cuarto | 1 | S | abismo |  |
| 48 | 2.002 | cuarto | 1 | C | cian |  |
| 49 | 2.044 | cuarto | 1 | G | oro |  |
| 50 | 2.085 | cuarto | 1 | P | lavanda |  |
| 51 | 2.127 | cuarto | 1 | Z | espiral |  |
| 52 | 2.169 | cuarto | 1 | K | rosa |  |
| 53 | 2.211 | cuarto | 1 | R | mandala |  |
| 54 | 2.252 | cuarto | 1 | W | marfil |  |
| 55 | 2.294 | cuarto | 1 | L | cobre |  |
| 56 | 2.336 | manos | 1 | S | abismo |  |
| 57 | 2.377 | manos | 1 | C | cian |  |
| 58 | 2.419 | manos | 1 | G | oro |  |
| 59 | 2.461 | manos | 1 | P | lavanda |  |
| 60 | 2.503 | manos | 1 | Z | espiral |  |
| 61 | 2.544 | manos | 1 | K | rosa |  |
| 62 | 2.586 | manos | 1 | R | mandala |  |
| 63 | 2.628 | manos | 1 | W | marfil |  |
| 64 | 2.669 | manos | 1 | L | cobre |  |
| 65 | 2.711 | manos | 1 | S | abismo |  |
| 66 | 2.753 | manos | 1 | C | cian |  |
| 67 | 2.794 | manos | 1 | G | oro |  |
| 68 | 2.836 | manos | 1 | P | lavanda |  |
| 69 | 2.878 | manos | 1 | Z | espiral |  |
| 70 | 2.920 | manos | 1 | K | rosa |  |
| 71 | 2.961 | manos | 1 | R | mandala |  |
| 72 | 3.003 | manos | 1 | W | marfil |  |
| 73 | 3.045 | manos | 1 | L | cobre |  |
| 74 | 3.086 | manos | 1 | S | abismo |  |
| 75 | 3.128 | manos | 1 | C | cian |  |
| 76 | 3.170 | manos | 1 | G | oro |  |
| 77 | 3.212 | manos | 1 | P | lavanda |  |
| 78 | 3.253 | manos | 1 | Z | espiral |  |
| 79 | 3.295 | manos | 1 | K | rosa |  |
| 80 | 3.337 | halo | 1 | S | abismo |  |
| 81 | 3.378 | halo | 1 | C | cian |  |
| 82 | 3.420 | halo | 1 | G | oro |  |
| 83 | 3.462 | halo | 1 | P | lavanda |  |
| 84 | 3.504 | halo | 1 | Z | espiral |  |
| 85 | 3.545 | halo | 1 | K | rosa |  |
| 86 | 3.587 | halo | 1 | R | mandala |  |
| 87 | 3.629 | halo | 1 | W | marfil |  |
| 88 | 3.670 | halo | 1 | L | cobre |  |
| 89 | 3.712 | halo | 0 | - | - |  |
| 90 | 3.754 | halo | 1 | S | abismo |  |
| 91 | 3.795 | halo | 1 | C | cian |  |
| 92 | 3.837 | halo | 1 | G | oro |  |
| 93 | 3.879 | halo | 1 | P | lavanda |  |
| 94 | 3.921 | halo | 0 | - | - |  |
| 95 | 3.962 | halo | 1 | C | cian |  |
| 96 | 4.004 | halo | 1 | G | oro |  |
| 97 | 4.046 | halo | 1 | P | lavanda |  |
| 98 | 4.087 | halo | 0 | - | - |  |
| 99 | 4.129 | halo | 0 | - | - |  |
| 100 | 4.171 | halo | 0 | - | - |  |
| 101 | 4.213 | halo | 1 | C | cian |  |
| 102 | 4.254 | halo | 1 | G | oro |  |
| 103 | 4.296 | halo | 1 | P | lavanda |  |
| 104 | 4.338 | halo | 0 | - | - |  |
| 105 | 4.379 | halo | 0 | - | - |  |
| 106 | 4.421 | halo | 0 | - | - |  |
| 107 | 4.463 | destello | 0 | - | - | campo invertido + bloom en el horizonte |
| 108 | 4.505 | campo | 1 | C | cian |  |
| 109 | 4.546 | campo | 1 | G | oro |  |
| 110 | 4.588 | campo | 1 | P | lavanda |  |
| 111 | 4.630 | campo | 1 | K | rosa |  |
| 112 | 4.671 | campo | 0 | - | - |  |
| 113 | 4.713 | campo | 0 | - | - |  |
| 114 | 4.755 | campo | 1 | Z | espiral |  |
| 115 | 4.796 | campo | 1 | K | rosa |  |
| 116 | 4.838 | campo | 1 | R | mandala |  |
| 117 | 4.880 | campo | 1 | W | marfil |  |
| 118 | 4.922 | campo | 1 | L | cobre |  |
| 119 | 4.963 | campo | 0 | - | - |  |
| 120 | 5.005 | campo | 0 | - | - |  |
| 121 | 5.047 | campo | 1 | S | abismo |  |
| 122 | 5.088 | campo | 1 | C | cian |  |
| 123 | 5.130 | campo | 1 | G | oro |  |
| 124 | 5.172 | campo | 1 | P | lavanda |  |
| 125 | 5.214 | campo | 0 | - | - |  |
| 126 | 5.255 | campo | 0 | - | - |  |
| 127 | 5.297 | campo | 0 | - | - |  |
| 128 | 5.339 | campo | 0 | - | - |  |
| 129 | 5.380 | campo | 1 | Z | espiral |  |
| 130 | 5.422 | campo | 1 | K | rosa |  |
| 131 | 5.464 | campo | 1 | R | mandala |  |
| 132 | 5.506 | campo | 1 | W | marfil |  |
| 133 | 5.547 | campo | 1 | L | cobre |  |
| 134 | 5.589 | campo | 0 | - | - |  |
| 135 | 5.631 | campo | 0 | - | - |  |
| 136 | 5.672 | campo | 0 | - | - |  |
| 137 | 5.714 | campo | 0 | - | - |  |
| 138 | 5.756 | campo | 1 | S | abismo |  |
| 139 | 5.797 | campo | 1 | C | cian |  |
| 140 | 5.839 | campo | 1 | G | oro |  |
| 141 | 5.881 | campo | 1 | P | lavanda |  |
| 142 | 5.923 | campo | 0 | - | - |  |
| 143 | 5.964 | campo | 0 | - | - |  |
| 144 | 6.006 | campo | 0 | - | - |  |
| 145 | 6.048 | campo | 0 | - | - |  |
| 146 | 6.089 | campo | 0 | - | - |  |
| 147 | 6.131 | campo | 0 | - | - |  |
| 148 | 6.173 | campo | 0 | - | - |  |
| 149 | 6.215 | campo | 1 | Z | espiral |  |
| 150 | 6.256 | campo | 1 | K | rosa |  |
| 151 | 6.298 | campo | 1 | R | mandala |  |
| 152 | 6.340 | campo | 1 | W | marfil |  |
| 153 | 6.381 | campo | 1 | L | cobre |  |
| 154 | 6.423 | campo | 0 | - | - |  |
| 155 | 6.465 | campo | 0 | - | - |  |
| 156 | 6.507 | campo | 0 | - | - |  |
| 157 | 6.548 | campo | 0 | - | - |  |
| 158 | 6.590 | campo | 0 | - | - |  |
| 159 | 6.632 | campo | 0 | - | - |  |
| 160 | 6.673 | campo | 0 | - | - |  |
| 161 | 6.715 | campo | 0 | - | - |  |
| 162 | 6.757 | campo | 1 | C | cian |  |
| 163 | 6.798 | campo | 1 | G | oro |  |
| 164 | 6.840 | campo | 1 | P | lavanda |  |
| 165 | 6.882 | campo | 0 | - | - |  |
| 166 | 6.924 | campo | 0 | - | - |  |
| 167 | 6.965 | campo | 0 | - | - |  |
| 168 | 7.007 | campo | 0 | - | - |  |
| 169 | 7.049 | campo | 0 | - | - |  |
| 170 | 7.090 | campo | 0 | - | - |  |
| 171 | 7.132 | campo | 0 | - | - |  |
| 172 | 7.174 | campo | 0 | - | - |  |
| 173 | 7.216 | campo | 0 | - | - |  |
| 174 | 7.257 | campo | 0 | - | - |  |
| 175 | 7.299 | campo | 0 | - | - |  |
| 176 | 7.341 | campo | 1 | R | mandala |  |
| 177 | 7.382 | campo | 1 | W | marfil |  |
| 178 | 7.424 | campo | 1 | L | cobre |  |
| 179 | 7.466 | campo | 0 | - | - |  |
| 180 | 7.508 | campo | 0 | - | - |  |
| 181 | 7.549 | campo | 0 | - | - |  |
| 182 | 7.591 | campo | 0 | - | - |  |
| 183 | 7.633 | campo | 0 | - | - |  |
| 184 | 7.674 | campo | 0 | - | - |  |
| 185 | 7.716 | campo | 0 | - | - |  |
| 186 | 7.758 | campo | 0 | - | - |  |
| 187 | 7.799 | campo | 0 | - | - |  |
| 188 | 7.841 | campo | 0 | - | - |  |
| 189 | 7.883 | campo | 0 | - | - |  |
| 190 | 7.925 | campo | 0 | - | - |  |
| 191 | 7.966 | campo | 0 | - | - |  |
