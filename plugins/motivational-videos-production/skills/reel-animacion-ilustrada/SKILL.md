---
name: reel-animacion-ilustrada
description: "Úsala para producir por código un reel vertical u horizontal de animación ilustrada 2D: trazo que se dibuja, doodle con línea hirviente, personaje luminoso, boceto a óleo y texto manuscrito. Necesita Python (OpenCV, NumPy, Pillow, SciPy) y ffmpeg; trae sus fuentes y plantilla de ejemplo."
---

# Reel de animación ilustrada (2D por código)

## Antes de usarla: para que te salga igual

Si eres un agente, sigue estos pasos en orden y no entregues sin haber revisado los cuadros contra la imagen de referencia.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow scipy` y **ffmpeg** en el PATH (Python 3.9 o más nuevo).
2. **Fuentes**: vienen dentro de la skill (`assets/fuentes/`). No las cambies por las de tu sistema: si falta una, el script se detiene y lo dice, porque con otra fuente el texto cambia de tamaño y de lugar.
3. **Copia la skill completa** (`scripts/`, `plantillas/`, `assets/`, `referencias/`): los scripts se buscan entre sí con rutas relativas.
4. **Empieza por la plantilla de ejemplo sin tocarla** y saca una previa o unos cuadros sueltos (los comandos están más abajo). Compáralos con `formatos.jpg`: así sabes que tu instalación produce lo mismo antes de meter tu contenido.
5. **Con tu contenido** cambia textos, clips y música en el JSON; no cambies tamaños, tiempos de la rejilla ni colores del look salvo que la skill lo indique: son las medidas del formato.
6. **El material lo pones tú**: esta skill no trae videos ni fotos de terceros. Lo que no encuentre lo marca en la salida (no lo inventa); revisa esos avisos antes del render final.

## Ejemplos visuales

Los ejemplos animados (WebP) y las cuadrículas de control de esta skill están en el repo `ailabschool/pro-editor-skills`, en `skills/reel-animacion-ilustrada/ejemplos/`. No van dentro del plugin para que pese menos.


Formato: una ilustración casi quieta que **se hace delante del espectador** o que **respira** (línea que hierve, personaje en ciclo), con texto manuscrito que se escribe o aparece palabra a palabra al pulso. Todo se dibuja con Python (numpy + OpenCV + Pillow) y se entrega con ffmpeg; no hace falta dibujar a mano ni usar IA generativa.

Referencias analizadas (familia F7, carpeta `references/motivacionales/F7-animacion-ilustrada/`):
- **F7-01** personaje luminoso que sube una ladera de noche cargando un costal; texto manuscrito palabra a palabra y ruleta final de adjetivos con tipografía que cambia (8.7 s).
- **F7-02** doodle en loop: personaje dibujado a mano haciendo ejercicio en el piso sobre una foto real vista por la ventana; frase de identidad fija (12.1 s).
- **F7-03** de boceto a óleo pesado (no se pudo bajar; se sabe por la caption: *timelapse* de pintura digital con empaste).
Detalle de cada técnica: `referencias/tecnicas-f7.md`.

**Guion:** antes de escribir textos pasa por la skill `guion-reels-motivacionales` (`02-skills/guion-reels-motivacionales/SKILL.md`): ficha de una línea, gancho en 0–3 s, reenganche y remate ganado.

## Cuándo usarla y cuándo no

- **Sí:** frase motivacional o reflexiva que necesita una imagen-metáfora (subir, cargar, empezar, florecer); serie de personaje propio en loop («literalmente yo…»); pieza de proceso (de boceto a pintura) para marca creativa o de arte; reels sin cámara ni actores.
- **Sí:** cuando hay que publicar seguido y barato: una escena JSON nueva = un reel nuevo.
- **No:** si el mensaje necesita personas reales, producto real o testimonios (usa F5/F6); si el texto es largo (> 25 palabras en pantalla, usa F2); si se quiere un personaje con derechos (nunca: diseña uno propio y sencillo).

## Las tres variantes

| Variante | Qué se ve | Duración | Estructura |
|---|---|---|---|
| **A · Luminoso** (F7-01) | figura que brilla en paisaje nocturno, caminando (en el sitio o por un camino), opcional carga oscura y estrellita | 8–15 s | palabras al pulso → palabra clave en otra fuente → ruleta final que acelera, sin cierre (loop) |
| **B · Doodle en loop** (F7-02) | personaje con contorno negro y relleno plano haciendo una acción cotidiana en ciclo, sobre papel o foto | 10–13 s | acción desde el cuadro 0 + frase de identidad fija; el último cuadro empata con el primero |
| **C · Boceto a óleo** (F7-03) | líneas a lápiz que se dibujan → manchas de color → pinceladas de grueso a fino → luz rasante sobre el empaste | 5–20 s | proceso completo; el «antes y después» es el gancho y el remate |

Se combinan: la prueba usa C (0–5 s) como gancho y A (5–15 s) como desarrollo y remate sobre el mismo paisaje.

**Una variante por video.** El doodle (B) es otro mundo, papel y rellenos planos: nunca cierra una pieza de colina nocturna; ahí parece de otro video.

## Estructura temporal tipo (variante A+C, 17.5 s)

| Tiempo | Imagen | Texto | Sonido |
|---|---|---|---|
| 0.0–0.3 | papel vacío, la primera línea ya se mueve | — | grafito raspando |
| 0.25–1.7 | contornos del paisaje se dibujan de arriba abajo + rayado | **gancho** manuscrito que se escribe (tinta oscura) | lápiz |
| 1.5–2.1 | lavado de color (manchas desenfocadas) | el texto se vuelve claro sobre lo oscuro | pincel |
| 2.1–4.5 | pinceladas de grueso a fino | gancho completo | pincel + música entra |
| 4.5–5.0 | luz rasante revela el empaste; empuje 5 % | sale el gancho | campanita |
| 5.0–5.5 | fundido 0.5 s al paisaje con estrellas que titilan; aparece la figura | — | música |
| 5.4–8.9 | la figura sube por el camino | frase 1 palabra a palabra al pulso (0.4 s); palabra clave 1.45× en serif | tic por palabra |
| 9.1–11.2 | sigue subiendo | frase 2, palabra final en mayúsculas | tics |
| 11.2–14.4 | llega a la cima (82 %), brazos arriba, el brillo crece | **ruleta**: 9 palabras, intervalos de 0.42 → 0.26 s, fuente distinta en cada una | tics que aceleran + destello |
| 14.4–15.5 | figura en la cima; ya dejó el costal en el suelo | última palabra de la ruleta | campanita |
| 15.3–17.5 | se sienta a ver la luna; empuje lento hacia la cima y **la colina de noche queda sola, sin texto** | — | la música respira y termina |

Variante B (12 s): 0 s acción en curso + frase fija → ciclo de 2–4 s repetido 3–4 veces → último cuadro = primero. Sin cierre.

## Parámetros

- **Formato:** 1080×1920 (o 1920×1080 con `--formato 16:9`), 30 fps de entrega, **12 dibujos/s** (`draw_fps`): el motor repite cada dibujo 2–3 cuadros. El bloque de óleo se redibuja a 30 fps para que el trazo fluya.
- **Hervor de línea:** 1–2.5 px a 1080 de ancho, 3 semillas en ciclo (`cd % 3`). Más de 3 px marea.
- **Personaje luminoso:** alto 8–12 % de la pantalla (sube por camino) o 25–35 % (en el sitio); núcleo `#FFF7DF`, brillo `#FFC46B` con tres desenfoques (0.12h, 0.45h, 1.6h). El fondo debe quedar al 15–25 % de luminancia para que el brillo mande.
- **Doodle:** contorno `#1A1414` de 4–6 px, rellenos planos (rosa `#E58FB5`, turquesa `#6FB5AE`, verde `#1F3B33`), papel `#F1E8D8` con grano 3 %.
- **Óleo:** radios de pincel `[34, 17, 9, 5]` px a 1080 (escala con la resolución), umbral de error 0.045, fases `[0, 0.30, 0.42, 0.90, 1.0]` (lápiz, lavado, pintura, relieve), relieve 0.6–0.9.
- **Texto manuscrito:** Caveat o Kalam (OFL, en `assets/fuentes/`), 3.4–6.5 % de la altura, centrado en el tercio superior (y 0.07–0.42·H), color crema/amarillo `#FFE9A8` sobre noche, grafito `#3A332C` sobre papel. Escritura a 11–14 caracteres/s. Palabra clave: otra familia (serif Cormorant Garamond itálica o mayúsculas manuscritas) a 1.4–1.5×.
- **Subtítulo fijo (variante B):** sans bold (Poppins/Inter) 2–2.4 % de la altura, blanco con sombra suave, y ≈ 0.41·H.
- **Cielo limpio tras la letra:** `sin_estrellas` [x0, y0, x1, y1] en el bloque; una estrella encima de una palabra parece acento. Las estrellas nunca caen sobre las colinas, el árbol ni la luna.
- **Cierre:** `se_sienta` (segundo en que baja los brazos y se sienta), `acercar` {`t0`, `t1`, `z` 1.14}; el costal queda en el suelo al llegar.
- **Ruleta:** solo letra manuscrita (Kalam y Caveat); una serif o una sans en medio de la frase se ve de otra pieza.
- **Grano** 3 %, **viñeta** 0.35. Sin cortes de cámara: el montaje lo hace el texto.

## Plantilla de texto en pantalla

```
GANCHO (se escribe, 0.25–4.5 s):  <imagen del inicio en ≤ 6 palabras>       ej. «todo empezó / con una línea»
FRASE 1 (palabra a palabra):      <idea que contradice la ansiedad>, termina en PALABRA CLAVE (otra fuente)
(vacío 0.15–0.25 s)
FRASE 2:                          <la acción mínima>, última palabra en MAYÚSCULAS
RULETA (8–12 palabras):           <arranque> + adjetivos cada vez más honestos/mejores; la última = el remate
```
Reglas: una idea por pantalla; ≤ 4 palabras por línea; la ruleta termina en la palabra que justifica todo el reel y el video corta ahí (sin logo encima).

## Receta de sonido

- **Música:** pad + piano suave generado (`scripts/musica.py`): 60–80 BPM, tonalidad mayor, progresión I–vi–IV–V, reverb 0.3, fade-in 0.4 s. Variante B: pop con pulso de corcheas (~120–128 BPM) — usa `"pulso": true`.
- **Efectos por intención:** lápiz (grafito, ráfagas de 60–180 ms) durante los contornos; pincel (barridos graves) durante la pintura; pluma suave mientras se escribe; **tic** en cada palabra que aparece (`"tics_texto": true` los pone solos, también en la ruleta); campanita al revelar el óleo y en la palabra final; destello cuando el personaje llega.
- **Silencios:** ninguno largo; el respiro es el vacío de texto de 0.15–0.25 s.
- **Mezcla:** música −8 dB bajo los efectos; final con `loudnorm=I=-14:TP=-1:LRA=11` a dos pasadas (lo hace `render.sh`). Si usas canción con licencia, pásala como 4.º argumento de `render.sh` y quita `piano`/`pulso`.
- **Voz:** el formato no la necesita. Si se agrega, va como pista externa (4.º argumento) ya mezclada; nunca generar voz dentro de la plantilla.

## Implementación por código

```
plantillas/ilustrada.py          motor (bloques boceto_a_oleo · colina_nocturna · doodle_loop; textos escritura · fijo · palabras · ruleta)
plantillas/escena_ejemplo.json   escena editable (la de la prueba)
plantillas/escena_doodle.json    variante B: doodle en loop con frase fija
scripts/musica.py                música y efectos generados (lee "audio" de la escena)
scripts/render.sh                video + audio + loudnorm 2 pasadas + entrega sin metadatos + QA
scripts/qa.py                    mide resolución, fps, LUFS, pico, metadatos y saca cuadrícula
```

Flujo:
1. Copia `escena_ejemplo.json` y edita: `paisaje.paleta`, `cima`, `luna`; bloques y tiempos; textos; `audio`.
2. Revisa cuadros sueltos a baja resolución: `python3 plantillas/ilustrada.py escena.json /tmp/c.jpg --escala 0.4 --cuadro 7.0` (el óleo se reconstruye en orden hasta T).
3. Render final: `bash scripts/render.sh escena.json salida.mp4 1.0` (unos 8–15 min en 2 núcleos para 15 s; la generación de pinceladas es la parte lenta).

Claves del JSON: `draw_fps`, `grano`, `vineta`, `papel`; en `colina_nocturna`: `recorrido` [0–1 del camino], `llega_en` (fracción del bloque), `altura_personaje`, `carga`, `tam_carga`, `estrella`, `fondo: "pintado"|"objetivo"`, `oscurecer`; en `doodle_loop`: `poses` (lista de poses clave en ciclo), `ciclos_por_s`, `x`, `y`, `giro`, `relleno`, `tinta`; en textos: `modo`, `t0`, `t1`, `fuente`, `tam`, `y`, `color`, `color_sobre_oscuro`, `cps`, `eventos` [{t, txt, linea, fuente, escala}], `palabras`, `fuentes`, `intervalos`.

Para usar **una imagen propia** como objetivo del óleo (foto, render, ilustración libre), sustituye `Paisaje.objetivo()` por la imagen cargada al tamaño del cuadro (1080×1920 o 1920×1080, float 0–1); el resto del bloque funciona igual. El personaje luminoso necesita un camino: define `self.camino` con puntos en pantalla.

## Material: dónde buscarlo

En [`referencias/busqueda-material.md`](referencias/busqueda-material.md) está qué tipo de imagen, pintura o video pide cada escena de este formato, las búsquedas listas para Wikimedia Commons, Internet Archive, Art Institute, The Met, NASA, Library of Congress, Openverse y Flickr Commons, un prompt para que un agente haga la búsqueda y las reglas de licencia. Para correr todas las búsquedas de un jalón y elegir en una hoja de contacto:

```bash
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
```

## Formatos: 9:16 y 16:9

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Por defecto 1080×1920. Horizontal 1920×1080, sin tocar la escena:

```bash
python3 plantillas/ilustrada.py escena.json v.mp4 --formato 16:9       # también 1:1, 4:5 o ANCHOxALTO
FORMATO=16:9 sh scripts/render.sh escena.json final.mp4                # render completo + QA con esa resolución
```
o en el JSON: `"W": 1920, "H": 1080` o `"formato": "16:9"`.

Qué cambia en horizontal:
- **Paisaje, camino, luna y props** van en fracción del cuadro: la colina se abre a lo ancho. Los radios de `circulo` se miden contra el lado corto.
- **Texto:** `tam` se mide contra el lado corto × 16/9 (misma letra que en vertical: 0.04 → 77 px) y una línea que no cabe en el 92 % del ancho se encoge sola. Las `y` siguen siendo fracción del alto.
- **Personaje luminoso:** misma altura en píxeles que en vertical (0.075 → 144 px). El doodle se mide contra el alto (0.3 → 324 px) para no pisar su texto.
- **Ajustes por formato:** cualquier texto o bloque acepta `"horizontal": {"y": ..., "tam": ...}`, valores que solo aplican en cuadro apaisado. `escena_ejemplo.json` lo usa en la ruleta (`y` 0.174) porque los renglones quedan más separados respecto al alto.

En vertical, para Reels/TikTok, el texto va entre 13 % y 76 % del alto; el ejemplo lo pone más arriba (`y` 0.075–0.135) como en la referencia: bájalo a ≥ 0.14 si la pieza va con interfaz encima.

## Lista de verificación final

- [ ] Primera palabra legible antes de 0.5 s y la primera línea dibujándose en el cuadro 0.
- [ ] Ninguna palabra encima de la luna, la cima o el personaje (mira 4 cuadros: gancho, mitad, llegada, final).
- [ ] Texto claro sobre fondo oscuro en todo momento (usa `color_sobre_oscuro` si el fondo cambia de papel a pintura).
- [ ] El personaje se lee a tamaño celular (≥ 8 % de alto) y el brillo no quema el texto.
- [ ] Hervor visible pero calmado (≤ 2.5 px); 12 dibujos/s, no 30.
- [ ] Ruleta: intervalos que bajan, una fuente distinta por palabra, termina en la palabra-remate y el video corta ahí.
- [ ] Loop: el final empata con el inicio (variante B) o corta en el pico (variante A).
- [ ] `qa.py` en verde: 1080×1920 (o 1920×1080), 30 fps, H.264 + AAC, −14 ±1 LUFS, pico ≤ −1 dBTP, sin metadatos.
- [ ] Créditos de fuentes y música en `assets/CREDITOS.md` si cambiaste algo.

## Errores conocidos (vistos en la prueba)

- **Escenas oscuras sin bordes:** Canny no ve colinas azul sobre azul. El motor ecualiza (CLAHE) antes de buscar contornos; si aún faltan, sube el contraste de la paleta (cielo bajo más claro, colina más oscura).
- **Huecos de papel en el óleo:** la primera capa de pincel debe cubrir todo (ya lo hace); la imprimatura (objetivo desenfocado) evita bordes blancos.
- **Último carácter cortado al escribir:** la máscara de revelado debe pasar el ancho del texto + 0.4 em (corregido).
- **Texto oscuro ilegible al entrar la pintura:** usar `color_sobre_oscuro`.
- **`--cuadro` salta cuadros:** el fondo pintado se completa solo al pasar al bloque nocturno (corregido).
- **Relieve demasiado fuerte** parece arrugado: baja `relieve` a 0.6 en cielos lisos.
- La generación de pinceladas a 1080×1920 tarda: itera con `--escala 0.4` y renderiza una sola vez.

## Entrega sin metadatos

`render.sh` ya entrega con `-map_metadata -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact`, H.264 `-preset veryfast -crf 20`, AAC 192 k, `+faststart`. No subas el JSON ni los WAV intermedios; el nombre del archivo final no debe llevar datos personales.
