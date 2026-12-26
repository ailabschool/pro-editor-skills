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
6. **El material lo pones tú**: esta skill no trae videos ni fotos de terceros. Lo que no encuentre lo marca en la salida (no lo inventa); revisa esos avisos antes del render final.

## Ejemplos visuales

<p><img src="ejemplos/prueba.webp" width="200" alt="prueba"></p>
Renders de prueba hechos con esta skill (material propio, generado o de dominio público). Cuadrícula de control: [`cuadricula.jpg`](ejemplos/cuadricula.jpg).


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
| **Lo que se repite** | figura (silueta), paleta, tipografías, cabecera, pie, duración (15 s), tiempos, **motivo sonoro de 4 notas**, posición de la frase | todo lo que está en `plantillas/serie.json` |
| **Lo que cambia** | la frase (≤ 12 palabras), su palabra clave, la semilla de la nebulosa (= número) | `--frase … --clave …` |
| **Numeración** | «N.º 014» en la cabecera, 3 dígitos; registro en `serie.csv`; nunca se repite una frase | `nuevo_episodio.py` lo hace solo |
| **Variación de temporada** | cada mes (o estación) se puede girar el tono de la paleta ±15° o cambiar el acento; la figura no | diciembre: acento dorado; marzo: acento verde agua |
| **Puente físico** | la misma frase impresa en una tarjetita que se entrega en el lugar (estudio, tienda, aula) | pieza «tarjetita» (variante B) |
| **Evento del mes** | una clase o taller especial que se documenta en POV | variante D |
| **Cierre fijo** | la misma frase de cierre cada semana | «guárdala para el lunes» |

Regla: si alguien ve 3 segundos con el sonido apagado, debe saber que es «la de esta semana». Si cambias más de una cosa por episodio, ya no es ritual.

## Las variantes del ecosistema

| Variante | Qué se ve | Duración | Frecuencia |
|---|---|---|---|
| **A · Figura de palabras** (adaptación pedida de F4-01) | silueta fija al centro hecha con las letras de la frase (tipo ASCII), nebulosa y estrellas detrás; la palabra clave se enciende en dorado | 15 s | semanal (pieza principal) |
| **B · Tarjetita del día** (F4-03) | sobre el hombro, manos con la tarjeta impresa; título de serie en dos tipografías | 4–7 s | semanal, el mismo día, en el lugar |
| **C · Poema de borrado** (F4-02) | frase base y líneas que conservan letras en su columna, serif de libro sobre blanco | 8 s fijo | alterna con A cada 2–4 semanas |
| **D · POV clase especial** (F4-05) | preparación → llegada → hacer → resultado → foto grupal → cierre con celular | 25–30 s | mensual |
| **E · Ritual guiado** (F4-04) | vela, cuaderno, 2 voces que enseñan un ritual en N partes con frase plantilla | 60–140 s | de temporada (año nuevo, luna llena) |

## Estructura temporal tipo · variante A (15 s)

| Tiempo | Imagen | Texto | Sonido |
|---|---|---|---|
| 0.0 | letras dispersas en la nebulosa ya volando; cabecera «S E Ñ A L · N.º 014» visible | cabecera | motivo de 4 notas (firma) + destello que sube |
| 0.0–2.6 | las letras **condensan** en la figura (del centro hacia afuera) | — | pad entra |
| 1.0–5.0 | figura completa, letras titilan, halo violeta | tarjeta 1 (serif lavanda) | pad + piano escaso |
| 5.3–9.2 | una ola de luz recorre la figura de abajo arriba | tarjeta 2 | — |
| 9.4 | **revelación**: todas las apariciones de la palabra clave se encienden en dorado; el resto baja 30 % | **remate** en dorado, 1.2× más grande (entra 0.2 s antes del cambio de luz) | motivo de 4 notas otra vez + campanita |
| 12.5–15 | figura dorada respirando | pie fijo «guárdala para el lunes» | cola del pad (corta en loop) |

Variante B: 0 s manos + tarjeta + título de serie → 5 s loop. Variante C: 8 s quieto. Variante D: 50 planos de 0.4–0.7 s, foto grupal 1.5–2 s al 80 %, último plano un celular tomando la foto. Variante E: «son N partes» antes de 12 s, inserto de la plantilla cada vez que se nombra una parte, cierre con objetos y frase de sellado.

## Parámetros

- **Formato:** 1080×1920 (o 1920×1080 con `--formato 16:9`), 30 fps, sin cortes en A (la figura no se mueve; la cámara tampoco).
- **Figura:** caja `[0.13, 0.20, 0.74, 0.52]` (centro del cuadro, deja arriba la cabecera y abajo la frase); perfil procedural mirando a la derecha y 8° hacia arriba, o tu PNG (`"silueta": {"tipo":"png","archivo":…}`: alfa o negro sobre blanco).
- **Tinta de letras:** Anonymous Pro Bold (monoespaciada, OFL), 1.25–1.65 % de la altura (≈ 1 100–1 200 letras), MAYÚSCULAS, separador « · », interlineado 1.06. Brillo por letra = luz de borde (de arriba a la derecha) + luminancia de la nebulosa; titileo ±22 %.
- **Nebulosa:** fondo `#07061A`, nubes `#3B2A8C` y `#B5487F`, filamentos `#5FB3E8`; 900 estrellas, 7 % con destello en cruz; deriva 6 px/s. La figura oscurece la nebulosa 55 % detrás de las letras y lleva halo `#6B5BD6`.
- **Acento:** dorado `#FFD27A` (palabra clave) y `#FFE7A3` (remate). Frases de planteamiento en lavanda `#C9C2FF` (color del cielo); el remate cambia al color del acento (técnica de F4-01).
- **Frase:** Crimson Text SemiBold 3.6 % de alto (remate 4.4 %), centrada en y ≈ 0.785·H con velo oscuro suave detrás; entra y sale por corte seco.
- **Cabecera:** Poppins Light 1.65 % con tracking abierto + subtítulo en Cormorant itálica; **pie:** Poppins Light 1.6 % a y ≈ 0.935·H.
- **Variante B (titulo_serie.py):** sans ligera 3.2 % + serif itálica 5.4 % a y ≈ 0.44·H, usuario a 0.865·H, blanco 95 % con sombra 35 %.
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
plantillas/figura_palabras.py   variante A: silueta + letras-tinta + nebulosa + tarjetas + cabecera/pie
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

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/reel-ritual-comunidad.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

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
- **Figura de palabras:** pasa de «figura arriba, frase debajo» a **figura a la izquierda y frase a la derecha**: caja `[0.12, 0.13, 0.33, 0.74]`, `x_frase` 0.70, `y_frase` 0.40, velo oscuro detrás de la columna de la frase. La letra de la figura se ajusta para dar las mismas ~38 filas. `"horizontal": {"silueta": {...}, "x_frase": ..., "y_frase": ...}` cambia esos valores.
- **Cabecera, pie y tarjetas:** misma letra que en vertical (se miden contra el lado corto × 16/9); la tarjeta se encoge si no cabe en su columna.
- **`titulo_serie.py`:** recorta el clip a 1920×1080, título a `y` 0.38 y el evento a 0.60.
- **`poema_borrado.py`:** la lámina 4:5 entra completa y centrada (864×1080) sobre su mismo fondo.

En vertical, lo que deba leerse va entre 13 % y 76 % del alto. La cabecera (`y` 0.06), la frase (`y_frase` 0.785) y el usuario (0.865) del ejemplo siguen a la referencia y quedan bajo la interfaz de Reels: muévelos si hace falta.

## Lista de verificación final

- [ ] Cabecera con nombre de serie y número legible en el cuadro 0; número correcto según `serie.csv`.
- [ ] La figura se reconoce como silueta a tamaño celular (si no, sube `tam_letra` o la caja).
- [ ] La palabra clave aparece completa al menos 6 veces dentro de la figura (si sale cortada, ajusta la frase o el separador).
- [ ] Remate dorado entra 0.2 s antes de la revelación; las tarjetas no se pisan con la cabecera ni con el pie.
- [ ] Motivo sonoro idéntico al de los episodios anteriores (mismas notas, mismo volumen).
- [ ] Frase propia, ≤ 12 palabras, no repetida (lo verifica `nuevo_episodio.py`).
- [ ] `qa.py` en verde: 1080×1920 (o 1920×1080), 30 fps, H.264 + AAC, −14 ±1 LUFS, pico ≤ −1 dBTP, sin metadatos.
- [ ] Variantes B/D: permiso de las personas que salen; sin logos ni música de terceros sin licencia.

## Errores conocidos (vistos en la prueba)

- **Nebulosa como estática de TV:** la escala del ruido es en píxeles por celda; para nubes usa 380–700 px (a 1080 de ancho), nunca < 50.
- **Silueta que parece una papa:** con suavizado fuerte (Chaikin ×3) el perfil pierde nariz y barbilla; usa ×2 y exagera nariz/labios/mentón en `PERFIL`.
- **Letras apagadas que no dibujan la figura:** brillo base ≥ 0.55, tinta casi blanca (65 % blanco + 35 % color de nebulosa) y oscurecer la nebulosa detrás de la figura 50–60 %.
- **Gancho vacío:** si las letras arrancan lejos y tenues no se ve nada en 0–1 s; algunas deben ir volando desde el cuadro 0 y con 85 % de opacidad.
- **Al revelar se pierde la figura:** no bajes las letras no clave más de 30 %.
- **Poema de borrado con palabras rotas:** busca grupos de letras enteros; sólo las letras sueltas se reparten.
- Render de A: ~1 200 glifos por cuadro en Python; itera con `--escala 0.5` y un solo render final.

## Entrega sin metadatos

Todos los scripts entregan H.264 `-preset veryfast -crf 20`, AAC 192 k, `+faststart`, `-map_metadata -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact`. Nombra los archivos por serie y número (`SENAL_015.mp4`), sin datos personales.
