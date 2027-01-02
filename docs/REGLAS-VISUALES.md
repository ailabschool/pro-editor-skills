# Reglas visuales de la casa

Valen para **todas** las skills de este repo y para cualquier video que se arme con ellas.

## 1. Prohibido marcar con rayas

No se tacha, no se subraya, no se encierra en un círculo, no se enmarca a mano y no se señala con flecha: ni una palabra ni una parte de la toma. Tampoco va una raya bajo la frase final. Esas líneas hacen que el video se vea generado con plantilla.

| En lugar de… | Haz esto |
|---|---|
| Subrayar la palabra clave | Dale el color de acento, más peso o más tamaño |
| Tachar lo que se desmiente | Apágalo (baja a gris) y deja que la corrección entre en color |
| Encerrar o señalar un detalle | Acerca la cámara hasta que el detalle llene el cuadro |
| Raya bajo la firma | Un segundo de imagen sola antes de la frase |
| Romper una palabra con una grieta que la cruza (se lee como tachado) | Que las letras pierdan el piso y caigan, cada una a su tiempo |

**Cómo se cumple**

- El motor ya no las dibuja: `te_apagado` (antes `te_tachado`) apaga la frase en vez de cruzarla; `bt_etiqueta` (antes `bt_flecha`) deja solo el nombre; `ig_diccionario` recorre la palabra sin lápiz; el óvalo y el tachón de las tarjetas retro no se trazan; `jw_trazo` solo conserva `puntos` (el contorno de una persona); `hd_neon` solo conserva la palabra a mano; `tg_garabatos` queda en corte seco; el énfasis `subrayado`, `circulo` y `tachado` de las pieles no traza nada; el cuaderno no tacha ramas; el sello gótico no lleva raya; en `pj_titular` la marca `=…=` no hace nada y `-…-` apaga.
- `python3 kit/sin_rayas.py carpeta/` revisa un EDL o una carpeta y termina con FALLA si alguno todavía las pide.

**Estado de las muestras.** Los ejemplos, imágenes, videos y piezas de `texto-y-escena`, `cinematic-journal-handwriting`, `hud-y-diagramas-sobre-la-toma`, `cuaderno-mapa-mental-dibujado`, `motion-tipografia-retro-editorial`, `tinta-particulas-tipografia`, `transiciones-generales-por-codigo`, `insertos-generados`, `ensayo-cinematico-titular-gotico`, `portadas-y-cierres` y `montaje-biografia-texto-grande` ya se rehicieron sin rayas, y `python3 kit/sin_rayas.py examples` pasa limpio.

**Pendiente.** El video y las imágenes de `corto-neon-terminal` todavía muestran un segundo de palabra tachada: su ejemplo necesita una voz y una biblioteca de tomas que no vienen en el repo. Los paquetes `dist/` de `cinematic-journal-handwriting`, `cuaderno-mapa-mental-dibujado`, `montaje-biografia-texto-grande`, `montaje-collage-papel` y `corto-neon-terminal` son anteriores a la regla; el código de `kit/` de este repo es el vigente.

## 2. Sin golpe de zoom en cada corte, y nada quieto más de dos segundos

El corte llega con un barrido corto o con una transición, y la cámara cambia de movimiento de una toma a la siguiente. Un salto de zoom repetido cansa. Una lista o un mosaico sobre papel también se mueven: la toma cambia con cada renglón, las casillas entran una por una y todo el cuadro empuja despacio.

## 3. Empuje continuo de 0.20

Toda toma, filmada o fija, recorre 0.20 de acercamiento mientras está en pantalla: de 1.00 a 1.20, suave y sin golpes. De vez en cuando, al revés. Se mueve la imagen; la letra no se sale ni se corta. En código: `zoom20(n, desde, hasta)` de `kit/cuadro.py`.

## 4. Video antes que fotos

Las fotos fijas no pasan del 20 % del tiempo y van en capas (figura, fondo, luz), nunca como una sola imagen que se acerca. Un montaje hecho solo de fotos se ve generado.

## 5. Revisa qué se puede entender mal

Mira cada escena sin sonido y piensa en quien no conoce tu intención. Lo claro y lo oscuro no representan lo bueno y lo malo, y menos con personas: para decir que algo se corrompe o se pierde, quítale el **color de acento**, no lo pases de blanco a negro.

## 6. Se entrega sin metadatos

El archivo final no lleva firma de programas, título ni fecha. `revisar.py --exportar` ya lo hace; para cualquier otro MP4, `python3 kit/sin_metadatos.py final.mp4 listo.mp4`.
