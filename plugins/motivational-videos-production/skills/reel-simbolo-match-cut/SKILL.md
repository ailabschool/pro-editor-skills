---
name: reel-simbolo-match-cut
description: Úsala para producir por código un reel con un símbolo fijo al centro (hilo, círculo, forma) que atraviesa planos rápidos y aterriza por match cut en un logotipo u objeto final. Necesita Python (OpenCV, NumPy, Pillow) y ffmpeg; trae sus fuentes y plantilla de ejemplo.
---

# Reel · símbolo al centro y match cut al objeto final

## Antes de usarla: para que te salga igual

Si eres un agente, sigue estos pasos en orden y no entregues sin haber revisado los cuadros contra la imagen de referencia.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Fuentes**: vienen dentro de la skill (`assets/fuentes/`). No las cambies por las de tu sistema: si falta una, el script se detiene y lo dice, porque con otra fuente el texto cambia de tamaño y de lugar.
3. **Copia la skill completa** (`scripts/`, `plantillas/`, `assets/`, `referencias/`): los scripts se buscan entre sí con rutas relativas.
4. **Empieza por la plantilla de ejemplo sin tocarla** y saca una previa o unos cuadros sueltos (los comandos están más abajo). Compáralos con `formatos.jpg`: así sabes que tu instalación produce lo mismo antes de meter tu contenido.
5. **Con tu contenido** cambia textos, clips y música en el JSON; no cambies tamaños, tiempos de la rejilla ni colores del look salvo que la skill lo indique: son las medidas del formato.
6. **Baja el material del ejemplo**: `python3 scripts/bajar_material.py`. Son cinco clips de Mixkit y tres fotos de Unsplash: se pueden usar dentro de un video (también comercial), pero los clips no se pueden repartir sueltos, por eso **no vienen en el repo**. El script los baja, los corta igual y comprueba con una huella que sean las mismas tomas. Créditos en `assets/CREDITOS.md`.

## El ejemplo: «todo lo que vuelve es redondo»

*cada mes* (luna llena) · *cada mañana* (café visto desde arriba) · *cada hora* (reloj) · *cada año* (anillos de un tronco). Luego una ráfaga que se acelera, de 8 a 3 cuadros por plano: «todo lo que vuelve es redondo.» El último corte cae en la etiqueta de un disco que gira y frena derecha: es el logotipo, **vuelta**, discos usados. «hay canciones que también.»

**Lo que hace que funcione, y lo que lo echa a perder:**
- **El círculo se mide, no se calcula a ojo.** `--medir` vuelve a detectar el símbolo en la toma original y dice cuántos px se aparta; en el ejemplo, 1.6 % del ancho en el peor corte. Arriba de 2 % se nota el brinco.
- **Tomas vivas.** Una luna que cruza el cuadro o un reloj al que se acerca la cámara quedan clavados porque el motor sigue el círculo y ajusta una curva suave. Si la detección brinca (una cámara en la mano, por ejemplo), escribe `"claves"`: `[[cuadro, cx, cy, diámetro], …]`.
- **Cada objeto tiene que volver.** La rima de forma sola es un truco; aquí todos los objetos son ciclos y por eso el logotipo significa algo. Encuentra primero qué tienen en común.
- **Mundos distintos, misma luz.** `luz` y `color` por plano para emparejar la exposición; fondos oscuros, un solo rojo al final.
- **Planos dibujados por código matan el efecto**: el gusto está en que cosas reales coincidan. `generar_demo.py` queda solo para probar tiempos sin internet.

Formato: un **símbolo** (una línea roja, un círculo, una espiral, una huella, una taza) se queda **en el mismo lugar y tamaño de la pantalla** mientras todo lo demás cambia en cortes muy rápidos. El cerebro lee un solo objeto que viaja por mundos distintos y el último corte **aterriza en el logotipo u objeto final** con la misma forma. La plantilla hace el match **por código**: detecta el símbolo en cada imagen (centroide, tamaño, eje o altura de línea) y la transforma para que caiga exacto en el «ancla».

Referencias analizadas (en `references/motivacionales/F3-simbolo-match-cut/`):
- **F3-01** hilo rojo horizontal a media altura en ~74 planos de 4 cuadros; remate en dos manos unidas (12 s).
- **F3-02** patrones concéntricos centrados en ~78 planos; abre y cierra con una huella dactilar (12 s).
- **F3-03** taza cenital centrada con texto dentro del café, voz en off, una sola toma (24 s).
- **F3-04** collage sobre blanco: frase palabra por palabra, ráfaga de espirales alineadas, dípticos de rima, cierre en forma circular/logotipo (27 s).
- **F3-05** taza cenital en stop-motion (leche → espresso → hielo) y entrada de música con el plano abierto (14 s).
Tiempos y técnicas: `referencias/tecnicas_f3.md`.

## Cuándo usarla y cuándo no
- **Sí:** revelar un logotipo o producto («todo lleva a esto»), campañas de concepto («todo está conectado», «lo pequeño cuenta»), aperturas de marca, piezas de comunidad con un símbolo propio, latte art → logotipo de cafetería, naturaleza → forma de la marca.
- **Sí:** cuando hay muchas imágenes sueltas (archivo, IA, stock, generadas) que comparten una forma.
- **No:** si el mensaje necesita explicación larga o demostración del producto en uso; si no existe una forma clara que se repita (sin rima visual el corte rápido es ruido).
- **No:** si el logotipo no tiene una silueta simple (círculo, línea, figura llena): primero simplifica la marca a un símbolo.

## Variantes
| Variante | Símbolo / método | Ritmo | Ejemplo de adaptación |
|---|---|---|---|
| A · Hilo / línea | línea de color a altura fija (`linea`) | 3–5 cuadros por plano | el hilo cruza mundos y termina **amarrado al objeto** (taza, regalo, producto) |
| B · Rima de forma | círculo/objeto centrado (`circulo`, `objeto`, `brillo`) | 4–5 cuadros | naturaleza (anillos, olas, luna, naranja) que **lleva a la forma** del logotipo |
| C · Objeto cotidiano centrado | taza / plato cenital (`circulo`) + texto dentro o encima | 1 toma o secuencia | **latte art que se dibuja** con la silueta del logotipo y **match cut al logotipo** |
| D · Collage sobre blanco | piezas recortadas + palabra por palabra | 1 pieza por tiempo | dípticos piel ↔ naturaleza y cierre en emblema |
Se combinan: la prueba de la skill encadena A → B → C → logotipo en 12.5 s.

## Estructura temporal tipo (12–15 s, 9:16)
| Segundo | Qué pasa | Por qué |
|---|---|---|
| 0.0–0.4 | Primer plano un poco más largo (10–12 cuadros) con el símbolo ya en el ancla y texto pequeño espaciado | el ojo encuentra el símbolo antes de que empiece la ráfaga |
| 0.4–2.5 | Ráfaga A o B: 12–20 planos de 4 cuadros, mundos muy distintos (escala, temperatura, textura) | la constancia del símbolo contra el caos retiene |
| 2.5–3.0 | Plano «bisagra» de 14–16 cuadros: el símbolo cambia de papel (el hilo abraza una taza) | primer remate y cambio de variante |
| 3–4.5 | Segunda ráfaga con otro símbolo alineado al nuevo objeto (círculos ↔ taza) | reenganche antes del 30 % |
| 4.5–8.5 | Plano lento: el objeto cotidiano se transforma (latte art que se dibuja) con frase corta | respiro y promesa |
| 8.5 | **Match cut**: misma forma, mismo lugar → logotipo | el «clic» que da sentido |
| 8.5–12.5 | Logotipo con empuje leve (1.00→1.04) + nombre y descriptor | firma; el loop vuelve al plano 1 |

Variantes: 7–9 s (solo A o B + logotipo); 20–30 s (D, collage, con frase palabra por palabra en tiempos de 0.67 s).

## Parámetros
- **Formato:** 1080×1920 o 1920×1080 (`--formato 16:9`), 24 fps con tomas de cine, 30 con celular. `marco.tipo = "banda"` con `aspecto` 1.5 para el look de las referencias (3:2 con barras negras).
- **Ancla:** `cx 0.5`, `cy 0.45–0.50`, `tam 0.55–0.65` del ancho (diámetro del símbolo). Línea: altura `cy` y ángulo 0°, grosor 0.6–1.5 % del alto.
- **Duración de plano:** ráfaga 3–5 cuadros (`"4f"`), bisagra 12–16 cuadros, plano lento 3–5 s, logotipo 3–4 s. Varía 3/4/5 cuadros para que no sea mecánico.
- **Color:** el símbolo es el único elemento muy saturado (rojo `#C8141E` en el hilo) o el único claro sobre oscuro; el resto con saturación media.
- **Look:** grano 3–4 %, viñeta 20–30 %, negros levantados 2–4 %, calidez leve. Sin transiciones: corte seco (la referencia nunca disuelve). `destello` o `iris` solo en el match final si el logotipo no comparte forma exacta.
- **Texto:** serif pequeña espaciada en mayúsculas (Instrument Serif, tracking 0.3–0.45, 1.8–2 % del alto) arriba (y≈0.2) en la ráfaga; frase en serif itálica (Cormorant Garamond Italic, 3–3.6 %) en el plano lento; nombre de marca en sans condensada (Oswald) espaciada + descriptor itálico debajo del logotipo (y 0.72 / 0.765). Fundidos de 0.15–0.3 s; nunca encima del símbolo.
- **Relleno:** si la imagen alineada no cubre el cuadro, `reflejar` (texturas), `desenfoque` (fotos) o `color` (fondos lisos). Mejor: material vertical con margen (el símbolo no más de 50 % del lado corto).

## Plantilla de guion / texto en pantalla
Pasa primero por `../guion-reels-motivacionales/SKILL.md` (gancho 0–3 s, reenganche, identificable → compartible). En este formato el texto es mínimo:
```
[0.1–2.9]  IDEA (2–4 palabras, mayúsculas espaciadas)   «TODO ESTÁ CONECTADO»
[4.9–8.3]  GIRO HUMANO (3–5 palabras, itálica)           «lo pequeño también cuenta»
[8.8–fin]  MARCA + DESCRIPTOR                            «QUIETO» / «café de barrio»
Copy: la leyenda o explicación larga va en la descripción, no en pantalla.
```
Elige el símbolo por su significado: hilo = vínculo; círculo/anillos = ciclo, tiempo; espiral = crecimiento; huella = identidad; taza = ritual diario.

## Receta de sonido
- **Música:** 85–95 bpm, emotiva o ambiental (pad + piano disperso + pulso grave): `scripts/musica.py --estilo pad`. Los cortes de la ráfaga van en subdivisión rápida (no en cada golpe); el match final cae **en un tiempo fuerte**.
- **Silencio y entrada:** opcional 0.3–2 s casi sin música al inicio (como F3-05) y que la música entre en el primer corte de ráfaga.
- **Efectos:** el evento `match` (plano con `"final": true`) dispara golpe grave + aire de 1.2 s; `sube` (riser) antes del match si se añade a los eventos. Los cortes de ráfaga no llevan efecto (sería metralleta).
- **Voz:** solo en la variante C (taza con texto dicho); pásala como 4.º argumento de `mezcla.sh` para que la música baje por sidechain.
- **Mezcla final:** `scripts/mezcla.sh` → **−14 LUFS integrados**, **pico ≤ −1 dBTP** (limitador, queda ≈ −1.5), AAC 192 k.

## Implementación por código
```
plantillas/simbolo.py        motor: detección + alineación + ráfagas + secuencias + texto + look -> ffmpeg
plantillas/alinear.py        detección del símbolo (objeto, alfa, circulo, color, linea, brillo, manual) + matriz de similitud
plantillas/generar_demo.py   material de prueba por código: hilos, círculos naturales, taza, logotipo y latte art
                             que se vierte con la silueta del logotipo (--logo mi_figura.png)
plantillas/proyecto_ejemplo.json   el ejemplo filmado: luna, café, reloj, tronco → disco
plantillas/material.json     de dónde sale cada toma, qué trozo y su huella
scripts/bajar_material.py    baja, corta y comprueba ese material
scripts/musica.py, mezcla.sh, qa.py, render.sh
```
Flujo:
```bash
cp <skill>/plantillas/proyecto_ejemplo.json proyecto.json         # edita planos, ancla, textos
python3 <skill>/plantillas/alinear.py material/x.png circulo r_min=0.2 r_max=0.32   # prueba un método (escribe x_debug.jpg)
python3 <skill>/plantillas/simbolo.py proyecto.json --preview 0.5 --hoja             # hoja_alineacion.jpg: detección y resultado por plano
python3 <skill>/plantillas/simbolo.py proyecto.json --medir                          # desvío del símbolo en px, por corte
python3 <skill>/plantillas/simbolo.py proyecto.json --preview 0.4 --cuadros 20       # hoja de cuadros compuestos
bash <skill>/scripts/render.sh proyecto.json pad 50                                  # render + música + mezcla + QA
```
Claves del JSON:
- `ancla` global y por plano; `marco` (`completo` | `banda` + `aspecto`); `look`; `relleno`.
- Plano: `video` (con `desde` y `vel`) | `imagen` | `secuencia` (glob, con `fps_secuencia`, `bucle`) | `rafaga` (lista de globs que se expande en planos iguales); `dur` (`"4f"`, `"b0.5"`, segundos); `simbolo` (`{"metodo": …, parámetros}`); `rotar` (alinear también el eje); `zoom` `[de, a]`; `transicion` (`corte` | `disolver` | `iris` | `destello`) y `dur_transicion`; `fondo` (para PNG con alfa); `final: true` (evento de match).
- `"vertical": {…}` u `"horizontal": {…}`, en la raíz o dentro de un plano: otra ancla, otra toma u otro encuadre solo en ese formato. `relleno: "espejo"` completa texturas (corteza, granos) sin que se note.
- `velo` (en un texto, 0–0.6): oscurece un poco la toma detrás de la frase, sin caja; úsalo si cae sobre granos, hojas o telas con mucho dibujo.
- `etiqueta` (en el plano final): imprime la marca en el círculo; `color`, `tinta`, `textos` (`y`, `tam`, `tracking`, `fuente`), `vueltas`, `frena` (s en que queda derecha). Conserva la luz de la foto.
- Métodos: `linea` (`color`, `tol_tono`), `circulo` (`r_min`, `r_max`, `elegir` votos|centro|mayor, `concentrico` interior|exterior), `objeto` (`tol`, `medida` diametro|alto|ancho|caja), `alfa` (`rellenar`), `color`, `brillo` (`region` [x,y,w,h], `oscuro`), `manual`, `igual_que` (`imagen`: reutiliza la geometría de otra toma con la misma cámara).
- Tiempos de texto: segundos, `"p12"` (inicio del plano 12), `"p12+0.3"`, `"fin"`.
- Corrección a mano: `alineacion.json` junto al proyecto, `{"material/x.png": {"cx": px, "cy": px, "tam": px, "angulo": grados}}`.

**Latte art → logotipo (adaptación pedida):** `generar_demo.py --logo figura.png` crea la secuencia de la taza en la que la espuma se vierte y termina con la silueta exacta de la figura del logotipo, ocupando respecto al círculo del café la misma fracción que la figura respecto al anillo del logotipo (0.564 en la demo). Con fotos reales: graba la taza cenital en tripié, detecta el círculo del café en el primer cuadro (`detectar: "primero"`) y aplica la misma transformación a toda la secuencia; el logotipo se alinea por `alfa` (anillo relleno = disco).

**Hilo → objeto:** el último plano de la ráfaga A es una toma del objeto con el hilo que llega y lo abraza; se alinea con `igual_que` a la toma limpia del objeto para que el siguiente bloque (círculos o logotipo) caiga en el mismo lugar.

Rendimiento medido: 12.5 s a 1080×1920 ≈ 2.5–3 min en 2 núcleos (imágenes de 1400×2400).

## Material: dónde buscarlo

En [`referencias/busqueda-material.md`](referencias/busqueda-material.md) está qué tipo de imagen, pintura o video pide cada escena de este formato, las búsquedas listas para Wikimedia Commons, Internet Archive, Art Institute, The Met, NASA, Library of Congress, Openverse y Flickr Commons, un prompt para que un agente haga la búsqueda y las reglas de licencia. Para correr todas las búsquedas de un jalón y elegir en una hoja de contacto:

```bash
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
```

## Formatos: 9:16 y 16:9

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, seis momentos del ejemplo en 16:9; abajo, los mismos en 9:16, con su propia composición. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Por defecto 1080×1920. Horizontal 1920×1080:

```bash
python3 plantillas/simbolo.py proyecto.json --formato 16:9 [--preview 0.33 | --frame 3.2 | --hoja]
FORMATO=16:9 bash scripts/render.sh carpeta/proyecto.json            # hoja + render + música + QA
```
o en el JSON: `"salida": {"ancho": 1920, "alto": 1080}` o `"salida": {"formato": "16:9"}`.

Qué cambia en horizontal:
- **Símbolo:** sigue en el ancla (centro); `ancla.tam` es fracción del lado corto (0.62 → 670 px en ambos formatos).
- **Textos a los costados:** los que en vertical iban arriba del símbolo pasan a la columna izquierda (un poco arriba del ancla) y los de abajo, a la derecha (un poco abajo); conservan su separación y se encogen si no caben en la columna. Un texto con `x` propia o con `"horizontal": {"x": ..., "y": ..., "tam": ...}` se queda donde diga; `"salida": {"textos_a_los_lados": false}` lo apaga.
- **Relleno:** con material vertical el reflejo duplicaría el símbolo, así que los costados se llenan con el borde de la imagen extendido y desenfocado. Lo mejor sigue siendo material horizontal con margen.
- **Marco `banda`:** si la banda (3:2) no cabe a lo ancho, queda centrada con barras a los lados.

`qa.py` acepta 1080×1920 y 1920×1080 (`--res` para otra). En vertical, texto entre 13 % y 76 % del alto.

## Lista de verificación final
- [ ] `hoja_alineacion.jpg`: en todos los planos el círculo verde del ancla coincide con el símbolo (si uno falla, corrige el método o escribe `alineacion.json`).
- [ ] La línea del hilo no salta más de ±1 % de alto entre planos; ningún plano tiene el hilo cortado o fuera del ancla.
- [ ] El match final: misma silueta, mismo centro, mismo tamaño (revisa el cuadro anterior y el siguiente al corte, superpuestos al 50 %).
- [ ] Ningún borde reflejado visible en planos de más de 6 cuadros (en ráfagas de 4 cuadros se tolera).
- [ ] Texto fuera del símbolo y legible en el cuadro 0.
- [ ] Música entra/acentúa en el match; `qa.py` en verde (1080×1920 o 1920×1080, 24 o 30 fps, −14 ±1 LUFS, TP ≤ −1, sin metadatos); mira `cuadricula.jpg`.

## Errores conocidos (y su arreglo)
- **Hough elige el círculo equivocado** (borde de la taza en vez del café, o uno gigante fantasma): por defecto se toma el de más votos; acota `r_min/r_max` y usa `concentrico`. Si el hilo rodea el borde, la toma se confunde: usa `igual_que` con la toma limpia (pasó en la prueba).
- **Formas con halo** (sol con resplandor, flores con pétalos): `objeto` mide el halo/pétalos; usa `medida: "caja"` o `circulo`.
- **Imagen alineada que no cubre el cuadro:** genera/recorta material vertical con margen o cambia `relleno`.
- **Orientación sin sentido en círculos:** deja `rotar: false` salvo símbolos con eje claro (hoja, huella, línea).
- **El último plano de una ráfaga de 4 cuadros no se lee:** el plano que remata dura 3× (12–16 cuadros).
- **Archivo enorme por el grano:** con grano 3.5 % cambiando cada cuadro la prueba pesó 66 MB en 12.5 s (crf 20). Usa `grano` ≤ 0.025 y `grano_cada: 2` (por defecto ahora) o sube a crf 22 si la plataforma lo permite.
- **Pico verdadero > −1 dBTP tras AAC:** `mezcla.sh` limita y re-mide; no lo saltes.

## Entrega sin metadatos
`mezcla.sh` quita etiquetas globales y de pista, capítulos y el SEI del codificador (`-map_metadata -1 -map_metadata:s -1 -fflags +bitexact`, `filter_units=remove_types=6`); `qa.py` falla si queda alguna.

## Qué no copiar de las referencias
Las imágenes (generadas o fotografiadas por terceros), sus músicas y la canción de F3-05, la voz y el texto de F3-03, el logotipo de F3-04 y cualquier interfaz de app real (si quieres un «reproductor», diséñalo genérico).
