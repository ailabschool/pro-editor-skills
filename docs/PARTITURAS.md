# Las 30 partituras, con su réplica en los dos formatos

Cada vista recorre **todo el video**, de principio a fin: a la izquierda el formato original y a la derecha el otro, los mismos momentos. Es nuestra réplica, con tema, texto, voz y material propios; nunca el video de referencia.

**Rehacer cualquiera, completa y con sonido, es un comando** (el material ya viene en el repo):

```bash
python3 kit/replica.py --lista                       # las 30
python3 kit/replica.py 12                            # la 12, en su formato original
python3 kit/replica.py 12 --formato 16:9 --p 1080    # la misma edición en el otro formato, a 1080p
python3 kit/replica.py 12 --hoja                     # solo una hoja de cuadros, en segundos
```

**Para hacer la tuya:** copia la partitura, cambia los textos y las etiquetas de material, y sigue [`hipercorte-editorial-partituras`](../skills/hipercorte-editorial-partituras). Qué es dato real y qué es recreación en estas muestras: [DATOS.md](../references/hipercorte-editorial/DATOS.md).

## Elige por lo que buscas

| Busco… | Mira |
|---|---|
| Mucho corte y adrenalina | [3](#3), [16](#16), [25](#25), [10](#10) |
| Collage, papel y objetos | [2](#2), [5](#5), [6](#6), [30](#30) |
| Vertical limpio, tipográfico | [4](#4), [20](#20), [24](#24), [26](#26) |
| Vertical con color y gráfica | [11](#11), [12](#12), [21](#21), [28](#28) |
| Suspenso, pocos cortes al inicio | [17](#17), [23](#23), [29](#29) |
| Explicar un tema con método | [8](#8), [24](#24), [27](#27) |

<a id="1"></a>
## 1 · John Harrison y el reloj del mar

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/01.webp" width="560" alt="Réplica 1 en sus dos formatos">

**Qué la distingue:** La palabra clave «explota» a 3 o 4 veces su tamaño sin moverse del centro, y las enumeraciones caen con el corte.

4:3 original · 99 s · 146 planos · plano típico 0.56 s · parecido con la referencia: igual · [partitura](../references/hipercorte-editorial/partituras/DZaSDottv8a.json) · [sonido](../references/hipercorte-editorial/sonido/DZaSDottv8a.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#1)

`python3 kit/replica.py 1`

<a id="2"></a>
## 2 · Las programadoras de la ENIAC

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/02.webp" width="560" alt="Réplica 2 en sus dos formatos">

**Qué la distingue:** Una sola foto sostiene 21 segundos: mosaico, marco, recortes y acercamiento con título.

16:9 original · 94 s · 72 planos · plano típico 1.06 s · parecido con la referencia: igual · [partitura](../references/hipercorte-editorial/partituras/DaIoeJuhUOE.json) · [sonido](../references/hipercorte-editorial/sonido/DaIoeJuhUOE.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#2)

`python3 kit/replica.py 2`

<a id="3"></a>
## 3 · Robert Goddard, el cohete del que se rieron

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/03.webp" width="560" alt="Réplica 3 en sus dos formatos">

**Qué la distingue:** Firma de tres cuadros en cada giro: negativo de lo que sale, primer cuadro de lo que entra y casi negro.

16:9 original · 110 s · 275 planos · plano típico 0.33 s · parecido con la referencia: igual · [partitura](../references/hipercorte-editorial/partituras/DfNWN82R0wR.json) · [sonido](../references/hipercorte-editorial/sonido/DfNWN82R0wR.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#3)

`python3 kit/replica.py 3`

<a id="4"></a>
## 4 · Los inventos que ganan son un sistema

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/04.webp" width="560" alt="Réplica 4 en sus dos formatos">

**Qué la distingue:** Tres voces tipográficas y un mismo plano que vuelve como estribillo.

9:16 original · 49 s · 34 planos · plano típico 1.12 s · parecido con la referencia: igual · [partitura](../references/hipercorte-editorial/partituras/DM5EqooNNOP.json) · [sonido](../references/hipercorte-editorial/sonido/DM5EqooNNOP.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#4)

`python3 kit/replica.py 4`

<a id="5"></a>
## 5 · El alcalde y la compuerta de Fudai

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/05.webp" width="560" alt="Réplica 5 en sus dos formatos">

**Qué la distingue:** Un mosaico de color de 1 cuadro pega las escenas, y cada escena es un aparato distinto: expediente, contador, tablero.

16:9 original · 73 s · 178 planos · plano típico 0.28 s · parecido con la referencia: igual · [partitura](../references/hipercorte-editorial/partituras/DgK4AA8heJV.json) · [sonido](../references/hipercorte-editorial/sonido/DgK4AA8heJV.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#5)

`python3 kit/replica.py 5`

<a id="6"></a>
## 6 · La Sociedad Lunar

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/06.webp" width="560" alt="Réplica 6 en sus dos formatos">

**Qué la distingue:** Cadena de «esto era aquello»: la toma se vuelve tarjeta, la tarjeta hoja y la hoja objeto.

16:9 original · 78 s · 98 planos · plano típico 0.67 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DclpjyxhKF6.json) · [sonido](../references/hipercorte-editorial/sonido/DclpjyxhKF6.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#6)

`python3 kit/replica.py 6`

<a id="7"></a>
## 7 · Los Wright y el número equivocado

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/07.webp" width="560" alt="Réplica 7 en sus dos formatos">

**Qué la distingue:** Gancho por repetición y retícula que se enciende celda por celda.

16:9 original · 104 s · 174 planos · plano típico 0.38 s · parecido con la referencia: igual · [partitura](../references/hipercorte-editorial/partituras/Dc803cWhYln.json) · [sonido](../references/hipercorte-editorial/sonido/Dc803cWhYln.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#7)

`python3 kit/replica.py 7`

<a id="8"></a>
## 8 · Descubrimientos por accidente

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/08.webp" width="560" alt="Réplica 8 en sus dos formatos">

**Qué la distingue:** Cartón de capítulo siempre igual, que ordena el video en tres partes.

4:3 original · 70 s · 119 planos · plano típico 0.48 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DaDhP4JNAq9.json) · [sonido](../references/hipercorte-editorial/sonido/DaDhP4JNAq9.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#8)

`python3 kit/replica.py 8`

<a id="9"></a>
## 9 · La foto de Bruselas, 1927

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/09.webp" width="560" alt="Réplica 9 en sus dos formatos">

**Qué la distingue:** Una foto de grupo es la columna vertebral: regresa siete veces y cada vez alguien distinto queda a color.

16:9 original · 80 s · 190 planos · plano típico 0.38 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DfFsUfUx0dZ.json) · [sonido](../references/hipercorte-editorial/sonido/DfFsUfUx0dZ.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#9)

`python3 kit/replica.py 9`

<a id="10"></a>
## 10 · Semmelweis: tener razón y no saber contarla

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/10.webp" width="560" alt="Réplica 10 en sus dos formatos">

**Qué la distingue:** Salto propio de tres cuadros (solarizado, blanco, toma nueva) y un sujeto recortado que sobrevive a varios fondos.

16:9 original · 95 s · 215 planos · plano típico 0.24 s · parecido con la referencia: igual · [partitura](../references/hipercorte-editorial/partituras/DdHKc5GBqT-.json) · [sonido](../references/hipercorte-editorial/sonido/DdHKc5GBqT-.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#10)

`python3 kit/replica.py 10`

<a id="11"></a>
## 11 · El Rey del Hielo

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/11.webp" width="560" alt="Réplica 11 en sus dos formatos">

**Qué la distingue:** Un solo sistema: papel blanco, láminas curvas, aqua y letra condensada; los videos pasan como hojas de un carrusel.

9:16 original · 103 s · 87 planos · plano típico 0.67 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DXo87Pvj3Q6.json) · [sonido](../references/hipercorte-editorial/sonido/DXo87Pvj3Q6.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#11)

`python3 kit/replica.py 11`

<a id="12"></a>
## 12 · El foco de 1901 y el cártel de los focos

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/12.webp" width="560" alt="Réplica 12 en sus dos formatos">

**Qué la distingue:** Fondos planos que rotan bajo la misma textura de impresión, y un título fijo con el objeto que cambia.

9:16 original · 103 s · 92 planos · plano típico 0.84 s · parecido con la referencia: igual · [partitura](../references/hipercorte-editorial/partituras/DT7-oUKAWHj.json) · [sonido](../references/hipercorte-editorial/sonido/DT7-oUKAWHj.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#12)

`python3 kit/replica.py 12`

<a id="13"></a>
## 13 · Semmelweis: el mensajero antes que los datos

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/13.webp" width="560" alt="Réplica 13 en sus dos formatos">

**Qué la distingue:** Un papel gigante que la cámara recorre a latigazos, con parches en negativo sobre la palabra.

9:16 original · 54 s · 108 planos · plano típico 0.25 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DSSabF0CL1W.json) · [sonido](../references/hipercorte-editorial/sonido/DSSabF0CL1W.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#13)

`python3 kit/replica.py 13`

<a id="14"></a>
## 14 · La novela de 1865 que empujó a los cohetes

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/14.webp" width="560" alt="Réplica 14 en sus dos formatos">

**Qué la distingue:** Una regla de años que va y viene, y un desenfoque reventado para salir de la palabra gigante.

16:9 original · 75 s · 93 planos · plano típico 0.68 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/Dasq8-6tbt9.json) · [sonido](../references/hipercorte-editorial/sonido/Dasq8-6tbt9.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#14)

`python3 kit/replica.py 14`

<a id="15"></a>
## 15 · Los guisantes de Mendel

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/15.webp" width="560" alt="Réplica 15 en sus dos formatos">

**Qué la distingue:** Una barra en negativo acompaña al texto y una cifra cuenta mientras la retícula se aleja.

9:16 original · 55 s · 113 planos · plano típico 0.4 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DRmh_HjCOo6.json) · [sonido](../references/hipercorte-editorial/sonido/DRmh_HjCOo6.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#15)

`python3 kit/replica.py 15`

<a id="16"></a>
## 16 · Gutenberg pierde su taller

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/16.webp" width="560" alt="Réplica 16 en sus dos formatos">

**Qué la distingue:** Dos transiciones con regla: destello al cambiar de párrafo, pixel en negativo dentro de él.

16:9 original · 89 s · 241 planos · plano típico 0.13 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DfxH1gUoKlp.json) · [sonido](../references/hipercorte-editorial/sonido/DfxH1gUoKlp.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#16)

`python3 kit/replica.py 16`

<a id="17"></a>
## 17 · El cable del Atlántico

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/17.webp" width="560" alt="Réplica 17 en sus dos formatos">

**Qué la distingue:** Metrónomo de 13 cuadros exactos y luego quietud; las tomas de la derrota regresan con otro sentido.

16:9 original · 116 s · 78 planos · plano típico 1.12 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DZX6oZmtadq.json) · [sonido](../references/hipercorte-editorial/sonido/DZX6oZmtadq.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#17)

`python3 kit/replica.py 17`

<a id="18"></a>
## 18 · Wegener y el mapa que se mueve

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/18.webp" width="560" alt="Réplica 18 en sus dos formatos">

**Qué la distingue:** Una imagen exprimida 10 segundos, y el plano anterior convertido en objeto del siguiente.

16:9 original · 119 s · 116 planos · plano típico 0.8 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/Dee-mp9BJqG.json) · [sonido](../references/hipercorte-editorial/sonido/Dee-mp9BJqG.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#18)

`python3 kit/replica.py 18`

<a id="19"></a>
## 19 · Thomas Midgley, el inventor más dañino

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/19.webp" width="560" alt="Réplica 19 en sus dos formatos">

**Qué la distingue:** Un retrato clavado al centro mientras el fondo cambia cada 2 a 9 cuadros.

16:9 original · 97 s · 157 planos · plano típico 0.33 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/Df2Q7Gso5UL.json) · [sonido](../references/hipercorte-editorial/sonido/Df2Q7Gso5UL.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#19)

`python3 kit/replica.py 19`

<a id="20"></a>
## 20 · El vinilo que volvió sin cambiar

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/20.webp" width="560" alt="Réplica 20 en sus dos formatos">

**Qué la distingue:** Sin subtítulo: cada frase es un bloque de tamaños mezclados que se arma sobre la toma.

9:16 original · 51 s · 35 planos · plano típico 1.28 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DXJ91GVhakc.json) · [sonido](../references/hipercorte-editorial/sonido/DXJ91GVhakc.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#20)

`python3 kit/replica.py 20`

<a id="21"></a>
## 21 · El hielo como capricho

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/21.webp" width="560" alt="Réplica 21 en sus dos formatos">

**Qué la distingue:** Papel blanco contra negro con grano, y letra enorme cortada por la orilla.

9:16 original · 41 s · 107 planos · plano típico 0.16 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DOvSTHYiFup.json) · [sonido](../references/hipercorte-editorial/sonido/DOvSTHYiFup.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#21)

`python3 kit/replica.py 21`

<a id="22"></a>
## 22 · Los Wright: tres jugadas para volar

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/22.webp" width="560" alt="Réplica 22 en sus dos formatos">

**Qué la distingue:** El negativo como percusión: 35 entradas, algunas de un cuadro sí y uno no.

16:9 original · 84 s · 195 planos · plano típico 0.24 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DhDnRoxxzit.json) · [sonido](../references/hipercorte-editorial/sonido/DhDnRoxxzit.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#22)

`python3 kit/replica.py 22`

<a id="23"></a>
## 23 · Wegener, el intruso

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/23.webp" width="560" alt="Réplica 23 en sus dos formatos">

**Qué la distingue:** Un minuto de espera con texto tecleado y después 38 cortes en 14 segundos.

16:9 original · 110 s · 76 planos · plano típico 0.94 s · parecido con la referencia: igual · [partitura](../references/hipercorte-editorial/partituras/Df41qjAIlmG.json) · [sonido](../references/hipercorte-editorial/sonido/Df41qjAIlmG.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#23)

`python3 kit/replica.py 23`

<a id="24"></a>
## 24 · Cómo recordar lo que estudias

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/24.webp" width="560" alt="Réplica 24 en sus dos formatos">

**Qué la distingue:** El bloque blanco enseña el paso y la toma lo prueba.

9:16 original · 46 s · 42 planos · plano típico 0.83 s · parecido con la referencia: igual · [partitura](../references/hipercorte-editorial/partituras/DL5D1W2CX2r.json) · [sonido](../references/hipercorte-editorial/sonido/DL5D1W2CX2r.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#24)

`python3 kit/replica.py 24`

<a id="25"></a>
## 25 · Thomas Newcomen, antes que Watt

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/25.webp" width="560" alt="Réplica 25 en sus dos formatos">

**Qué la distingue:** Dos cuadros de puntuación al cerrar cada bloque, y un gancho que crece cambiando de retrato.

16:9 original · 81 s · 238 planos · plano típico 0.28 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/Dg-fjk4o3X1.json) · [sonido](../references/hipercorte-editorial/sonido/Dg-fjk4o3X1.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#25)

`python3 kit/replica.py 25`

<a id="26"></a>
## 26 · La curva del olvido

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/26.webp" width="560" alt="Réplica 26 en sus dos formatos">

**Qué la distingue:** Dos letras por bloque: negrita para lo que pesa, cursiva para lo suave.

9:16 original · 50 s · 26 planos · plano típico 1.56 s · parecido con la referencia: igual · [partitura](../references/hipercorte-editorial/partituras/DM2gpnuNibz.json) · [sonido](../references/hipercorte-editorial/sonido/DM2gpnuNibz.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#26)

`python3 kit/replica.py 26`

<a id="27"></a>
## 27 · George Boole y el pensamiento en álgebra

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/27.webp" width="560" alt="Réplica 27 en sus dos formatos">

**Qué la distingue:** Un bucle: la última frase la completa el primer cuadro.

16:9 original · 65 s · 54 planos · plano típico 0.9 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/Ddy9H_LIZgr.json) · [sonido](../references/hipercorte-editorial/sonido/Ddy9H_LIZgr.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#27)

`python3 kit/replica.py 27`

<a id="28"></a>
## 28 · La bicicleta que casi no ha cambiado

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/28.webp" width="560" alt="Réplica 28 en sus dos formatos">

**Qué la distingue:** Un símbolo quieto cuyo dibujo cambia, y un punto azul que hace de cursor.

9:16 original · 45 s · 52 planos · plano típico 0.8 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DOqWXP8iO3l.json) · [sonido](../references/hipercorte-editorial/sonido/DOqWXP8iO3l.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#28)

`python3 kit/replica.py 28`

<a id="29"></a>
## 29 · Medir dos veces (personaje ficticio)

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/29.webp" width="560" alt="Réplica 29 en sus dos formatos">

**Qué la distingue:** Dos voces en dos lugares: la pregunta al centro, la respuesta a la izquierda.

16:9 original · 29 s · 28 planos · plano típico 0.62 s · parecido con la referencia: casi · [partitura](../references/hipercorte-editorial/partituras/DgdeNj9R-Kg.json) · [sonido](../references/hipercorte-editorial/sonido/DgdeNj9R-Kg.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#29)

`python3 kit/replica.py 29`

<a id="30"></a>
## 30 · Parmentier y la papa vigilada

<img src="https://raw.githubusercontent.com/ailabschool/pro-editor-skills/main/docs/partituras/30.webp" width="560" alt="Réplica 30 en sus dos formatos">

**Qué la distingue:** Un marco gira alrededor de la cara mientras las fotos cambian cada 3 cuadros.

16:9 original · 71 s · 100 planos · plano típico 0.44 s · parecido con la referencia: igual · [partitura](../references/hipercorte-editorial/partituras/Da5jDu6twVc.json) · [sonido](../references/hipercorte-editorial/sonido/Da5jDu6twVc.json) · [datos y fuentes](../references/hipercorte-editorial/DATOS.md#30)

`python3 kit/replica.py 30`
