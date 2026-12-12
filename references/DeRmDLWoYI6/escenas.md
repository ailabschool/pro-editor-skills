# Fichas por técnica · DeRmDLWoYI6

## 1. Frase serif espaciada, una palabra por corte, entre capas (`cm_gancho`)
- Qué se ve: toma fija de escritorio; palabras blancas enormes (alto de mayúscula 0.186 H) muy abiertas, centradas en
  (0.497, 0.473); cambian por corte cada 5–12 cuadros; la última dura 23. El lápiz pasa por delante de las letras.
- Cómo: `placa` (video o imagen con su `cam`), `tinte` (LUT cálida), `palabras: [[cuadro, "TEXTO", tracking?], …]`,
  `texto {alto, tracking, ancho_max .847, x, y, fuente}`, `frente` (máscara de lo que tapa al texto: banda de brillo + zona)
  y/o `lapiz` (lápiz por código que gira delante del texto).
- Reglas: sin sombra, sin animación; 3 cuadros sin texto al inicio; nunca dos palabras a la vez salvo pares cortos.

## 2. Mapa mental en fotos fijas (`cm_hoja` + `cm_mapa` en la raíz del EDL)
- Qué se ve: 17 fotos de 5–9 cuadros; cada una agrega una palabra y cambia encuadre, giro y luz.
- Cómo: `cm_mapa {nodos:[{t,x,y}], lineas:[{de,a,curva}], fuente, size, grosor, papel, mesa}`; cada plano
  `{"scene":"cm_hoja","hasta":n,"tachadas":[…],"garabatos":[…],"vista":{x,y,ancho,rz},"luz":{ang,lo,hi,vig}}`.
- Variante: `"traza":[f0,f1]` dibuja sola la línea (primera mitad) y escribe la palabra (segunda mitad);
  `"vista_a"` mueve el encuadre dentro del plano. El original no usa ninguna de las dos.

## 3. Tachado y garabato
- `tachadas`: 1–2 rayas a mano sobre la palabra. `garabatos`: rayas + rizo apretado. Acumulativos de plano a plano.

## 4. Dibujo en cámara rápida (`cm_dibujo`)
- Hoja en perspectiva (`quad`), garabato que avanza por longitud de arco (`avance:[.5,.8]`), lápiz con temblor por cuadro,
  mano en silueta, fondo oscuro con bultos desenfocados, desenfoque en la parte lejana.

## 5. Ojo que se abre (`cm_ojo`)
- `placa` con un ojo, `ojo {cx,cy,rx,ry,piel}`, `abre` (cuadro), `abre_n` (cuadros que tarda), `sombra_izq`.

## 6. Hoja que se hace bola y revela el dibujo (`cm_arrugado`)
- Cuaderno cenital generado (`dibujo`: imagen que se convierte a lápiz y se multiplica sobre el papel);
  la hoja del mapa se deforma con un campo de ruido y sombras de pliegue (`arruga:[0,22]`), se encoge a ~25 % y sale
  lanzada con barrido (`sale:[24,48]`).

## 7. Palabra final de color (`cm_palabra`, gráfico)
- `{"type":"cm_palabra","t":"…","start":51,"dur":21,"alto":.187,"color":"#fdcd0a","over_finish":true}`: corte seco de
  entrada y salida, 21 cuadros, y luego 30 cuadros de imagen sola.
