---
name: reel-ritual-comunidad
description: "Úsala para diseñar y producir la pieza recurrente que una comunidad espera cada semana: figura de palabras en nebulosa, tarjetita del día, ritual guiado o POV de clase especial. Necesita Python (OpenCV, NumPy, Pillow, SciPy) y ffmpeg; trae sus fuentes y plantilla de ejemplo."
---

# Reel de ritual de comunidad (pieza recurrente, cósmica y poética)

## Antes de usarla: para que te salga igual

Si eres un agente, sigue estos pasos en orden y no entregues sin haber revisado los cuadros contra la imagen de referencia.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow scipy` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Fuentes**: vienen dentro de la skill (`assets/fuentes/`). No las cambies por las de tu sistema: si falta una, el script se detiene y lo dice, porque con otra fuente el texto cambia de tamaño y de lugar.
3. **Copia la skill completa** (`scripts/`, `plantillas/`, `assets/`, `referencias/`): los scripts se buscan entre sí con rutas relativas.
4. **Empieza por la plantilla de ejemplo sin tocarla** y saca una previa o unos cuadros sueltos (los comandos están más abajo). Compáralos con `formatos.jpg`: así sabes que tu instalación produce lo mismo antes de meter tu contenido.
5. **Con tu contenido** cambia textos, clips y música en el JSON; no cambies tamaños, tiempos de la rejilla ni colores del look salvo que la skill lo indique: son las medidas del formato.
6. **Baja la toma del ejemplo**: `python3 scripts/bajar_material.py`. Es un clip de Coverr: se puede usar dentro de un video (también comercial), pero no repartirse suelto, por eso **no viene en el repo**. El script lo baja, lo corta igual y comprueba con una huella que sea la misma toma. Lo que sí viene es la silueta calcada (`plantillas/silueta_ventana.json`). Crédito en `assets/CREDITOS.md`.

## Ejemplos visuales

Los ejemplos animados (WebP) y las cuadrículas de control de esta skill están en el repo `ailabschool/pro-editor-skills`, en `skills/reel-ritual-comunidad/ejemplos/`. No van dentro del plugin para que pese menos.


## El ejemplo: «lo que buscas allá afuera ya se asomó adentro»

Un hombre de espaldas a la luz, en su ventana. En 2.4 s se llena de las letras de la frase; las letras van **pegadas al cuerpo** (si la cámara se acerca, se acercan con él) y en 8.6 s la palabra «adentro» se enciende en ámbar por todo el pecho. 13 s, 24 fps, una sola toma. La persona no se identifica ni «dice» la frase: es texto del autor sobre su silueta.

Para usar **tu toma**:

1. Graba 10–20 s a contraluz: persona quieta frente a una ventana o el cielo, cámara en tripié o con acercamiento lento. Si se distingue la cara, baja la exposición. Pide permiso a quien sale.
2. Saca la silueta: `python3 scripts/silueta.py mi_toma.mp4 mi_silueta.json --ver revision.jpg` (usa MediaPipe: `pip install mediapipe`; solo hace falta para este paso) y revisa la imagen: el contorno debe seguir al cuerpo.
3. Ponla en `serie.json`, en `"toma": {"video", "silueta", "vel", "exposicion", "contraste", "saturacion", "vertical": {"centro_x"}, "horizontal": {"zoom"}}`. Las rutas se leen desde la carpeta de `serie.json`.
4. Mira la hoja en los dos formatos antes de renderizar: `python3 plantillas/figura_palabras.py episodio.json hoja.jpg --hoja --escala 0.4 --formato 16:9`.

Sin `"toma"` el motor dibuja un perfil sobre una nebulosa; sirve para probar sin internet, pero no es lo que se publica.

Un ritual es una pieza que **se repite igual** en forma y **cambia** en una sola cosa (la frase, la tarjeta, el evento). La comunidad la reconoce en el cuadro 0, la espera, la guarda y la manda. Esta skill define el ritual (qué se repite, qué cambia, cómo se numera) y lo produce por código.

Referencias analizadas (familia F4, `references/motivacionales/F4-ritual-cosmico/`):
- **F4-01** perfil humano en nebulosa, banda horizontal, frase en tres golpes con cambio de color en el remate (20 s).
- **F4-02** poema de borrado sobre blanco: cada línea conserva letras de la primera en su columna (8 s, imagen fija). *El enlace del encargo describía «poesía nocturna con motion blur»; lo descargado es este poema.*
- **F4-03** tarjetita con afirmación leída en el estudio, título de serie en dos tipografías (5.5 s, un plano).
- **F4-04** ritual guiado de año nuevo: dos anfitrionas, vela y cuadernos, carta en 4 partes (140 s).
- **F4-05** POV de clase especial: taller + clase, 50 planos de 0.57 s, foto grupal como clímax (28 s).
Detalle: `referencias/tecnicas-f4.md`. **Guion:** pasa antes por `guion-reels-motivacionales` (`02-skills/guion-reels-motivacionales/SKILL.md`): ficha de una línea, gancho 0–3 s y remate ganado.

## Cuándo usarla y cuándo no

- **Sí:** estudio, escuela, marca o creador que quiere una cita fija con su audiencia (frase del lunes, señal de la semana, carta de luna llena, clase especial del mes); piezas para guardar y compartir más que para vender.
- **Sí:** cuando se necesita publicar seguido con costo casi cero: un episodio nuevo = una frase nueva.
- **No:** lanzamientos con precio y oferta, piezas únicas sin continuidad, temas de actualidad (el ritual envejece mal si depende de la noticia). Si el texto pasa de 20 palabras, usa F2.

## Definir el ritual (obligatorio antes del primer episodio)

| | Qué es | Ejemplo |
|---|---|---|
| **Nombre de serie** | 1–2 palabras, en la cabecera de todos los episodios | «SEÑAL», «La tarjeta del lunes» |
| **Cita fija** | día y hora siempre iguales | domingo 20:00 (la gente planea la semana) |
| **Lo que se repite** | la toma y su silueta, paleta, tipografías, cabecera, pie, duración (13 s), tiempos, **motivo sonoro de 4 notas**, posición de la frase | todo lo que está en `plantillas/serie.json` |
| **Lo que cambia** | la frase (≤ 12 palabras), su palabra clave, la semilla del vuelo de las letras (= número) | `--frase … --clave …` |
| **Numeración** | «N.º 014» en la cabecera, 3 dígitos; registro en `serie.csv`; nunca se repite una frase | `nuevo_episodio.py` lo hace solo |
| **Variación de temporada** | cada mes (o estación) se puede girar el tono de la paleta ±15° o cambiar el acento; la figura no | diciembre: acento dorado; marzo: acento verde agua |
| **Puente físico** | la misma frase impresa en una tarjetita que se entrega en el lugar (estudio, tienda, aula) | pieza «tarjetita» (variante B) |
| **Evento del mes** | una clase o taller especial que se documenta en POV | variante D |
| **Cierre fijo** | la misma frase de cierre cada semana | «guárdala para el lunes» |

Regla: si alguien ve 3 segundos con el sonido apagado, debe saber que es «la de esta semana». Si cambias más de una cosa por episodio, ya no es ritual.

## Las variantes del ecosistema

| Variante | Qué se ve | Duración | Frecuencia |
|---|---|---|---|
| **A · Figura de palabras** (adaptación pedida de F4-01) | persona filmada a contraluz, llena de las letras de la frase; la palabra clave se enciende en ámbar | 13 s | semanal (pieza principal) |
| **B · Tarjetita del día** (F4-03) | sobre el hombro, manos con la tarjeta impresa; título de serie en dos tipografías | 4–7 s | semanal, el mismo día, en el lugar |
| **C · Poema de borrado** (F4-02) | frase base y líneas que conservan letras en su columna, serif de libro sobre blanco | 8 s fijo | alterna con A cada 2–4 semanas |
| **D · POV clase especial** (F4-05) | preparación → llegada → hacer → resultado → foto grupal → cierre con celular | 25–30 s | mensual |
| **E · Ritual guiado** (F4-04) | vela, cuaderno, 2 voces que enseñan un ritual en N partes con frase plantilla | 60–140 s | de temporada (año nuevo, luna llena) |

## Estructura temporal tipo · variante A (13 s)

| Tiempo | Imagen | Texto | Sonido |
|---|---|---|---|
| 0.0 | la toma ya corre y las letras ya están llegando al cuerpo (`condensa` arranca en −0.7) | cabecera «SEÑAL · N.º 014» | motivo de 4 notas (firma) + destello que sube |
| 0.0–2.4 | las letras **condensan** hasta llenar la silueta | 1.0 tarjeta 1 | cama entra |
| 2.4–8.1 | la cámara se acerca despacio; las letras siguen al cuerpo | 4.9 tarjeta 2 | cama + piano escaso |
| 8.4 | — | **remate** en ámbar, más grande | 0.2 s antes del cambio de luz: motivo otra vez + campanita |
| 8.6 | **revelación**: la palabra clave se enciende en todo el cuerpo; el resto baja | — | — |
| 10.8–13 | la figura encendida, quieta | pie fijo «guárdala para el lunes» | cola de la cama |

Variante B: 0 s manos + tarjeta + título de serie → 5 s loop. Variante C: 8 s quieto. Variante D: 50 planos de 0.4–0.7 s, foto grupal 1.5–2 s al 80 %, último plano un celular tomando la foto. Variante E: «son N partes» antes de 12 s, inserto de la plantilla cada vez que se nombra una parte, cierre con objetos y frase de sellado.

## Parámetros

- **Formato:** 1080×1920 (o 1920×1080 con `--formato 16:9`), 24 fps, una sola toma sin cortes.
- **Letras de la figura:** Anonymous Pro Bold, `letras_por_hombros` 25 (cuántas caben de hombro a hombro: menos = más grandes y más legibles), MAYÚSCULAS, separador « · », tinta `#EDE6D6`; `desvanece` [0.62, 0.79] las apaga hacia abajo para que la frase quede limpia.
- **Toma:** `exposicion` 0.86, `contraste` 1.12, `saturacion` 0.6, `vel` 0.8, `frena` [6.5, 10.5] (el acercamiento se va deteniendo para que la cabeza no alcance la cabecera). El cuerpo debe quedar casi negro: ahí se leen las letras.
- **Acento:** ámbar `#F2A64B` (palabra clave) y `#F7C07C` (remate); el resto en crema `#F3ECDD`. Un solo color encendido.
- **Frase:** Crimson Text SemiBold, 3.6 % del alto × `escala_frase` (1.4 en vertical, 1.2 en horizontal); por debajo de 1.2 no se lee en el celular. Velo suave detrás (`velo_frase`); entra y sale por corte seco.
- **Cabecera:** Poppins Light 1.85 %, un solo renglón (`cabecera.sub` agrega un subtítulo, solo si detrás hay negro toda la toma); `cabecera.velo` oscurece el cielo detrás para que no se pierda. **Pie:** es el llamado: `tam_pie` 3 %, blanco pleno.
- **Sin toma (nebulosa):** fondo `#07061A`, nubes `#3B2A8C` y `#B5487F`, 900 estrellas; figura en la caja `[0.13, 0.20, 0.74, 0.52]`, perfil dibujado o tu PNG (`"silueta": {"tipo":"png","archivo":…}`).
- **Variante B (titulo_serie.py):** sans ligera 3.2 % + serif itálica 5.4 % a y ≈ 0.44·H, usuario a 0.865·H, blanco 95 % con sombra 35 %. El evento se acomoda **solo, debajo del título**, en cualquier formato; si algo se encima, el script se detiene y dice qué mover. `python3 plantillas/titulo_serie.py --probar` lo comprueba en cinco formatos sin necesitar un clip.
- **Variante C:** serif de libro (Cormorant) negra `#1A1A1A` sobre `#FBFAF7`, lienzo 4:5, interlineado 1.75, firma abajo a la derecha.

## Plantilla de texto (frase de la semana)

```
FRASE (≤ 12 palabras) = PLANTEAMIENTO … + REMATE con la PALABRA CLAVE
Tarjeta 1:  lo de afuera / lo que crees que falta        («lo que miras / allá arriba…»)
Tarjeta 2:  el giro corto                                («también está»)
Remate:     la palabra clave, que vuelve todo personal   («aquí dentro.»)
Pie fijo:   el mismo cada semana                         («guárdala para el lunes»)
```
Prueba de fuego: ¿a quién se la mandaría alguien esta semana? Si no hay nombre, cambia la frase. Escribe frases propias: nada de citas de autores con derechos ni letras de canciones (si es una idea de dominio público, reescríbela con tus palabras y sin atribuirla).

## Receta de sonido

- **Firma sonora:** motivo de 4 notas de celesta/piano (`audio.motivo`), idéntico todas las semanas, al inicio y en la revelación. Es el «jingle» del ritual.
- **Cama:** pad lento 60–70 BPM, tonalidad mayor, progresión I–IV–vi–IV, reverb 0.4, piano escaso (densidad 0.35).
- **Efectos:** destello que sube durante la condensación (0–2.4 s); campanita en la revelación. Nada más: el silencio relativo es parte del ritual.
- **Variantes B/D:** sonido del lugar a −6 dB bajo música con licencia o generada; D corta sobre el pulso (0.5 s).
- **Mezcla final:** `loudnorm=I=-14:TP=-1:LRA=11` en dos pasadas (`render.sh`), pico ≤ −1 dBTP.

## Implementación por código

```
plantillas/figura_palabras.py   variante A: toma + letras pegadas al cuerpo + tarjetas + cabecera/pie
plantillas/silueta_ventana.json silueta calcada de la toma del ejemplo
scripts/silueta.py              saca la silueta de tu toma (MediaPipe)
scripts/bajar_material.py       baja la toma del ejemplo y comprueba que sea la misma
plantillas/serie.json           lo FIJO de la serie (no se toca)
plantillas/nuevo_episodio.py    arma episodio_NNN.json desde serie.json + frase; lleva serie.csv; impide repetir frases
plantillas/episodio_ejemplo.json episodio armado (el de la prueba)
plantillas/titulo_serie.py      variantes B/D/E: firma de serie sobre un clip grabado (recorte 9:16 o 16:9, loudnorm, sin metadatos)
plantillas/poema_borrado.py     variante C: poema de borrado posicional → PNG 4:5 y MP4 de 8 s
scripts/musica.py               pad + piano + motivo de 4 notas + efectos (lee "audio")
scripts/render.sh               episodio → video + audio + loudnorm 2 pasadas + entrega sin metadatos + QA
scripts/qa.py                   resolución, fps, LUFS, pico, metadatos, cuadrícula
```

Flujo semanal (5 minutos de trabajo humano):
1. `python3 plantillas/nuevo_episodio.py mi_serie/serie.json --frase "…" --clave "…" --tarjetas "a|b|c"`
2. Revisa 3 cuadros: `python3 plantillas/figura_palabras.py mi_serie/episodio_015.json /tmp/c.jpg --escala 0.5 --cuadro 11`
3. `bash scripts/render.sh mi_serie/episodio_015.json SENAL_015.mp4 1.0` (≈ 5–10 min en 2 núcleos).
4. Imprime la misma frase para la tarjetita (variante B) y graba 6 s en el lugar; `titulo_serie.py clip.mp4 tarjeta_015.mp4 --linea1 "Señal" --linea2 "de la semana" --numero 15 --usuario "@tucuenta"`.

## Material: dónde buscarlo

En [`referencias/busqueda-material.md`](referencias/busqueda-material.md) está qué tipo de imagen, pintura o video pide cada escena de este formato, las búsquedas listas para Wikimedia Commons, Internet Archive, Art Institute, The Met, NASA, Library of Congress, Openverse y Flickr Commons, un prompt para que un agente haga la búsqueda y las reglas de licencia. Para correr todas las búsquedas de un jalón y elegir en una hoja de contacto:

```bash
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
```

## Formatos: 9:16 y 16:9

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, seis momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Por defecto 1080×1920. Horizontal 1920×1080:

```bash
python3 plantillas/figura_palabras.py episodio.json v.mp4 --formato 16:9 [--cuadro 7 c.jpg]
FORMATO=16:9 sh scripts/render.sh episodio.json final.mp4          # render completo + QA con esa resolución
python3 plantillas/nuevo_episodio.py serie.json --frase "…" --clave "…" --formato 16:9   # queda en el episodio
python3 plantillas/titulo_serie.py clip.mp4 out.mp4 --linea1 "…" --linea2 "…" --formato 16:9
python3 plantillas/poema_borrado.py poema.json poema.png --video poema.mp4 --formato 16:9
```
o en el JSON: `"W": 1920, "H": 1080` o `"formato": "16:9"`. Si la serie es horizontal, ponlo en `serie.json` para que todos los episodios salgan iguales.

Qué cambia en horizontal:
- **Figura de palabras:** pasa de «figura arriba, frase debajo» a **figura a la izquierda y frase a la derecha**: con toma, la persona queda donde esté en el clip (`toma.horizontal.zoom`) y la frase en `x_frase` 0.835, `y_frase` 0.42; sin toma, caja `[0.12, 0.13, 0.33, 0.74]` y `x_frase` 0.70. `"horizontal": {"silueta": {...}, "x_frase": ..., "y_frase": ...}` cambia esos valores.
- **Cabecera, pie y tarjetas:** misma letra que en vertical (se miden contra el lado corto × 16/9); la tarjeta se encoge si no cabe en su columna.
- **`titulo_serie.py`:** recorta el clip a 1920×1080, título a `y` 0.38; el evento se coloca solo debajo.
- **`poema_borrado.py`:** la lámina 4:5 entra completa y centrada (864×1080) sobre su mismo fondo.

En vertical, lo que deba leerse va entre 13 % y 76 % del alto. La cabecera (`y` 0.055), la frase (`y_frase` 0.775), el pie (0.875) y el usuario (0.865) del ejemplo siguen a la referencia y quedan bajo la interfaz de Reels: muévelos si hace falta.

## Lista de verificación final

- [ ] Cabecera con nombre de serie y número legible en el cuadro 0; número correcto según `serie.csv`.
- [ ] La figura se reconoce como silueta a tamaño celular (si no, oscurece más el cuerpo o baja `letras_por_hombros`).
- [ ] La palabra clave aparece completa al menos 6 veces dentro de la figura (si sale cortada, ajusta la frase o el separador).
- [ ] Remate dorado entra 0.2 s antes de la revelación; las tarjetas no se pisan con la cabecera ni con el pie.
- [ ] Motivo sonoro idéntico al de los episodios anteriores (mismas notas, mismo volumen).
- [ ] Frase propia, ≤ 12 palabras, no repetida (lo verifica `nuevo_episodio.py`).
- [ ] `qa.py` en verde: 1080×1920 (o 1920×1080), 24 fps, H.264 + AAC, −14 ±1 LUFS, pico ≤ −1 dBTP, sin metadatos.
- [ ] Variantes B/D: permiso de las personas que salen; sin logos ni música de terceros sin licencia.

## Errores conocidos (vistos en la prueba)

- **Letras que se salen del cuerpo:** la silueta se fugó al marco de la ventana; vuelve a sacarla con `silueta.py` y mira el contorno antes de seguir.
- **Nebulosa como estática de TV:** la escala del ruido es en píxeles por celda; para nubes usa 380–700 px (a 1080 de ancho), nunca < 50.
- **Silueta que parece una papa:** con suavizado fuerte (Chaikin ×3) el perfil pierde nariz y barbilla; usa ×2 y exagera nariz/labios/mentón en `PERFIL`.
- **Letras apagadas que no dibujan la figura:** brillo base ≥ 0.55, tinta casi blanca (65 % blanco + 35 % color de nebulosa) y oscurecer la nebulosa detrás de la figura 50–60 %.
- **Gancho vacío:** si las letras arrancan lejos y tenues no se ve nada en 0–1 s; algunas deben ir volando desde el cuadro 0 y con 85 % de opacidad.
- **Al revelar se pierde la figura:** no bajes las letras no clave más de 30 %.
- **Poema de borrado con palabras rotas:** busca grupos de letras enteros; sólo las letras sueltas se reparten.
- Render de A: ~1 200 glifos por cuadro en Python; itera con `--escala 0.5` y un solo render final.

## Entrega sin metadatos

Todos los scripts entregan H.264 `-preset veryfast -crf 20`, AAC 192 k, `+faststart`, `-map_metadata -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact`. Nombra los archivos por serie y número (`SENAL_015.mp4`), sin datos personales.
