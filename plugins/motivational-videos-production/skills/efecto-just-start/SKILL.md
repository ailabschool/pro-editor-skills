---
name: efecto-just-start
description: Úsala para hacer un reel de plano fijo con una palabra que cambia en el pulso («empieza ___»), clic, respiro y remate centrado; opcional silueta negra sobre color con ventanas. Necesita Python (OpenCV, NumPy, Pillow, SciPy) y ffmpeg; trae sus fuentes y plantilla de ejemplo.
---

# Efecto «just start»: palabra en ranura + pulso + remate

## Antes de usarla: para que te salga igual

Si eres un agente, sigue estos pasos en orden y no entregues sin haber revisado los cuadros contra la imagen de referencia.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow scipy` y **ffmpeg** en el PATH (Python 3.9 o más nuevo); para la variante de silueta agrega `rembg` (baja su modelo la primera vez).
2. **Fuentes**: vienen dentro de la skill (`assets/fuentes/`). No las cambies por las de tu sistema: si falta una, el script se detiene y lo dice, porque con otra fuente el texto cambia de tamaño y de lugar.
3. **Copia la skill completa** (`scripts/`, `plantillas/`, `assets/`, `referencias/`): los scripts se buscan entre sí con rutas relativas.
4. **Empieza por la plantilla de ejemplo sin tocarla** y saca una previa o unos cuadros sueltos (los comandos están más abajo). Compáralos con `formatos.jpg`: así sabes que tu instalación produce lo mismo antes de meter tu contenido.
5. **Con tu contenido** cambia textos, clips y música en el JSON; no cambies tamaños, tiempos de la rejilla ni colores del look salvo que la skill lo indique: son las medidas del formato.
6. **Baja las tomas de los ejemplos**: `python3 scripts/bajar_material.py`. Son un clip de Mixkit y uno de Coverr: se pueden usar dentro de un video (también comercial), pero no repartir sueltos, por eso **no vienen en el repo**. El script los baja, los corta igual y comprueba con una huella que sean las mismas tomas. Créditos en `assets/CREDITOS.md`.

## El ejemplo: «ya empezaste»

Una corredora en la línea de salida. Mientras el texto enlista pretextos (**empiezo** mañana / el lunes / en enero / cuando sepa / cuando pueda) ella levanta la vista, se acomoda y sube la cadera. Medio respiro sin texto. Arranca hacia la cámara y en ese cuadro cae el remate: **ya** empezaste. Queda la pista vacía.

**Lo que hace que funcione, y lo que lo echa a perder:**
- **El gesto decisivo cae en el remate, al cuadro.** Busca primero la toma donde alguien duda y luego actúa; mide el segundo en que arranca y recorta el clip (`inicio_clip` o `ini` en `material.json`) para que coincida con el remate (4.53 s a 75 bpm en el ejemplo).
- **Que la imagen no se pueda leer mal.** Este ejemplo empezó con un hombre solo al borde de un trampolín: la foto era más bonita, pero sin agua ni clavado podía entenderse como alguien en peligro. Se cambió. Antes de publicar pregúntate qué vería ahí alguien que está pasando un mal día.
- **Plano fijo de verdad.** Si la cámara deriva, `"formato": {"estabilizar": true}` la clava. En vertical, `"centro_x": [0.95, 0.74]` sigue a quien se mueve, sin que se note.
- **Letra que se lea en el celular:** 7 a 9 % del lado corto cuando hay una persona en cuadro, con `"velo": 0.25–0.42` (sombra ancha y suave, no caja) si cae sobre ropa o rejas.
- **Marcas en la ropa.** Bórralas con `"borrar"` (claves de una caja que sigue al logotipo). Funciona con letras claras sobre tela oscura; revisa cuadro por cuadro.
- Un muñeco o una escena dibujada mata el formato: nadie se reconoce en ella. `escena_demo.py` queda solo para probar tiempos sin internet.

La variante silueta (`config_silueta.json`) usa a un hombre a contraluz en un túnel que da al mar: **me quedo** un rato / donde siempre / por si acaso / otro año → **o** salgo. A contraluz basta `"metodo": "umbral"`, sin recorte por IA. El color, un paso más apagado de lo que uno recuerda (`#B8702A`), y el negativo de la ventana en gris (`"negativo": "gris"`): a color, un cielo azul sale turquesa y parece error.

Un plano fijo (o una imagen), una palabra fija en negrita que no se mueve y una segunda
palabra que cambia en cada pulso de la música con un clic seco. La música empieza
adelgazada, como radio vieja; en la penúltima palabra se calla y en la última entra
completa con graves. Tras un respiro de ¾ de pulso aparece el remate centrado sobre un
acorde nuevo, y la cola queda limpia para el loop. Variante: el remate
convierte el plano en **silueta negra sobre un color sólido** con tres ventanas
rectangulares en tartamudeo.

Referencias medidas: `references/motivacionales/F1-imagen-quieta-frase/` → F1 «just start» (efecto
principal), F1 silueta roja (variante) y F1 tutorial de CapCut (pasos). Tiempos cuadro a
cuadro en `referencias/medidas.md`.

## Cuándo usarla

- Mensajes de permiso o arranque: «empieza ___», «publica ___», «hazlo ___», «inténtalo ___».
  Una lista de 3 a 6 miedos o condiciones y un remate de 2 o 3 palabras que los resuelve.
- Tienes un plano fijo con espacio liso (muro, cielo, mar) y un sujeto que hace algo, o
  una sola imagen fuerte.
- Quieres una pieza de 10 a 14 s que se vea en loop y se mande a alguien («esto eres tú»).

## Cuándo no

- Si el mensaje necesita más de una idea o una frase larga: usa la skill de frase editorial (F2).
- Si el material tiene cámara en mano fuerte o muchos cortes: la ranura pierde el efecto
  (el ojo necesita que nada se mueva salvo el sujeto y la palabra).
- Si no puedes alinear el texto con un pulso (voz en off continua): el clic y la caída son la mitad del efecto.

## Estructura temporal (por defecto a 70 bpm, pulso b = 0.857 s)

| t (s) | pulsos | imagen | texto | sonido |
|---|---|---|---|---|
| 0.00 | — | plano fijo, el sujeto ya en movimiento | `fija var1` ya visible en el cuadro 0 | intro adelgazada (300 Hz–3 kHz) + siseo + crujidos |
| 0.75 | 0.875 b | sujeto actúa la palabra 2 | cambia a `var2` (corte duro) | clic 1 cuadro antes |
| 1.61 | +1 b | acción 3 | `var3` | clic |
| 2.46 | +1 b | acción 4 | `var4` | clic + **corte seco del agudo: casi silencio** |
| 3.32 | +1 b (caída) | acción 5 | `var5` | clic + **entra la mezcla completa con graves y bombo** |
| 4.18 | +1 b | plano limpio | la lista sale en 2 cuadros | acorde sostenido |
| 4.82 | +1.75 b | el sujeto arranca decidido | **remate centrado** (corte duro) | acorde nuevo adelantado ¼ de pulso |
| 7.61 | +3.25 b | sigue la acción | remate sale por corte | música |
| 7.61–12.4 | 4.8 s | cola limpia | nada | música, fundido de 0.3 s al final |

Reglas: una palabra = un pulso. La primera dura 0.875 b para que el video arranque ya en
marcha. El respiro entre lista y remate es ¾ de pulso (3 semicorcheas). Con 4 o 6 palabras
todo se recorre igual: la caída siempre cae en la última palabra de la lista.

**Variante silueta** (`look.modo = "silueta"`): dentro del respiro, en las 3 semicorcheas
antes del remate, aparecen 3 ventanas duras con el nuevo look (columna angosta central →
banda baja ancha en **negativo** → bloque arriba-derecha); en el remate cambia todo el
cuadro a silueta negra sobre color. Cada ventana lleva un golpe de audio tartamudeado.
Otras opciones: `cambiar_en: "caida"` o un número de segundos; `direccion: "a_natural"`
para empezar en silueta y volver al color real (como la referencia, que cierra en espejo).

Variantes de estructura:
- **Imagen fija**: misma estructura; la imagen recibe un empuje lento del 3% (`look.empuje_imagen`).
- **Banda 4:3** en 9:16 (`formato.encuadre = "banda"`): el plano va al centro con fondo negro, como se ve la referencia en el feed.
- **Orden invertido** (`texto.orden = "fija_despues"`): «___ empieza»: la palabra variable se alinea a la derecha de la fija.

## Parámetros

- **Duración**: 11–14 s (12.4 s por defecto). Formato 1080×1920 (o 1920×1080 con `--formato 16:9`), 24 fps si la toma es de cine, 30 si es de celular.
- **Cámara**: inmóvil. Una deriva lenta se corrige con `formato.estabilizar` (y `zoom` 1.08–1.12 en horizontal, para tener margen); con paneos el efecto se rompe.
- **Encuadre**: sujeto pequeño o medio (20–35% de la altura) en un tercio; el texto vive en
  la zona lisa a la altura del pecho del sujeto (`y_base` 0.50–0.60). El texto va **encima** del sujeto, no detrás.
- **Tipografía**: neo-grotesca (Inter Display o Helvetica/Arial), minúsculas. Palabra fija
  **Bold**, variable **Regular**, mismo tamaño: 4–5% del ancho (`tam_rel_ancho` 0.045–0.05).
  Blanco #FFFFFF, sin sombra ni caja. Si el fondo es claro, baja la exposición del fondo, no le pongas sombra al texto.
- **Ancla**: la palabra fija no se mueve nunca. Por defecto se centra la combinación más
  larga (`x_ancla: null`); el remate siempre va centrado.
- **Color y grano**: grade de tarde (sombras azul marino, altas ámbar, contraste 1.12,
  saturación 1.08) y grano fino 3%. Variante silueta: color pleno elegido (`look.color`, p. ej.
  #D0000A rojo, #0047FF azul, #FF5A00 naranja), sombras del fondo al 16% de ese color, viñeta 35%, sujeto 0,0,0.
- **Ritmo**: 60–80 bpm. Más lento = más contemplativo; más rápido de 85 bpm las palabras no se alcanzan a leer.

## Plantilla de texto

```
fija:      <verbo en imperativo, 1 palabra>          empieza / publica / hazlo / sal
variables: <3–6 adjetivos o frases de 1–2 palabras que nombren miedos o condiciones>
           chiquito · con dudas · con miedo · torpe · lento
remate:    [<palabra en negrita>, <resto en regular>] solo · empieza   /   pero · empieza
```
Escribe la lista de lo más pequeño a lo más vergonzoso y deja la palabra que el sujeto
mejor pueda actuar para la caída (palabra 4 o 5). Elige o corta el clip para que el
movimiento decisivo empiece exactamente en el remate. No copies la frase de la referencia como lema propio.

## Receta de sonido

1. **Intro adelgazada** (0 → penúltima palabra): la música pasada por pasa-altos 300 Hz y
   pasa-bajos 3 kHz, más siseo agudo (−30 dB) y crujidos sueltos.
2. **Clic** de 30 ms (ruido pasa-altos 2.5 kHz, caída exponencial) 1 cuadro antes de cada cambio de palabra.
3. **Respiro**: desde la penúltima palabra hasta la caída, la música al 8% y sin siseo (corte seco).
4. **Caída** en la última palabra: mezcla completa (pad, teclas, bajo y bombo en cada pulso).
5. **Remate**: acorde nuevo adelantado ¼ de pulso para que caiga con el texto; shaker suave en contratiempos.
6. Variante silueta: 3 golpes de 90 ms tomados del acorde del remate + clic, 25 ms antes de cada ventana.
7. Cola con fundido de 0.3 s. **Mezcla final −14 LUFS integrados, pico ≤ −1 dBTP**: loudnorm de 2 pasadas a −1.5 dBTP
   + limitador con sobremuestreo 4× (el AAC sube los picos ~0.5 dB), todo dentro de `render.py`.

`scripts/musica.py` genera todo con numpy (CC0). Con pista propia (`audio.musica: "ruta.wav"`)
el render aplica los mismos filtros por tramo y suma los clics; elige un fragmento cuyo
tiempo fuerte caiga en la caída (`audio.inicio_pista`) y ajusta `ritmo.bpm` al tempo de la pista.

## Implementación por código

```
scripts/render.py config.json --hoja h.jpg   # un cuadro por cada estado del texto (--formato 16:9 para la otra)
scripts/render.py config.json [--preview]   # render completo (video + audio + mezcla + entrega sin metadatos)
scripts/musica.py                           # música y efectos generados (lo usa render.py)
scripts/qa.py video.mp4 --grid c.jpg [--ref ref.mp4 --cmp comp.jpg]   # LUFS, pico, formato, cuadrícula, comparación
scripts/escena_demo.py salida.mp4           # material de prueba propio (muro + figura que actúa la lista)
scripts/remezclar_audio.py video.mp4        # rehace sólo el audio (lee <video>_tiempos.json) sin re-renderizar
scripts/bajar_material.py                   # baja, corta y comprueba la toma del ejemplo
plantillas/config_ejemplo.json              # el ejemplo de la portada: la corredora, modo natural
plantillas/config_silueta.json              # variante silueta con ventanas: el túnel
```
Campos clave del JSON: `entrada` (video o imagen), `inicio_clip`, `formato` (w, h, fps,
encuadre llenar|banda, centro_x), `texto` (fija, variables, remate, orden, fuentes,
tam_rel_ancho, color, x_ancla, y_base), `ritmo` (bpm, primer_cambio, …), `look` (modo,
grade, color, grano…), `silueta` (cambiar_en, direccion, metodo, ventanas), `audio`.
`render.py` escribe además `<salida>_tiempos.json` con todos los tiempos calculados. Las rutas
relativas del JSON se resuelven desde la carpeta del JSON. `"vertical": {…}` y `"horizontal": {…}` pisan
lo demás solo en ese formato (`formato.centro_x`, `formato.zoom`, `texto.y_base`, `texto.x_ancla`…).

**Separar sujeto y fondo (variante silueta)**, todo en CPU, en `silueta.metodo`:
- `rembg` (por defecto, modelo `u2netp` de 4.6 MB; `u2net_human_seg` es mejor para personas
  pero pesa 176 MB). Se calcula sólo en los cuadros que lo necesitan y se guarda en `carpeta_mascaras`.
- `fondo_fijo`: diferencia contra la mediana del plano (ideal para trípode); `umbral_dif` y
  `max_luz_sujeto` evitan que la sombra proyectada entre en la máscara.
- `umbral`: el sujeto es más oscuro que el fondo (contraluz, cielo).
- **Máscara manual**: pon en `carpeta_mascaras` PNG en escala de grises `m00000.png,
  m00001.png…` (blanco = sujeto, numeradas por cuadro del render); el render las usa y no
  calcula nada. Se pueden pintar en cualquier editor o exportar de CapCut/DaVinci como mate.
Toda máscara pasa por `refinar()`: `endurecer` [0.25, 0.6] (bájalo a [0.15, 0.45] si quedan zonas grises),
cierre de huecos y `rellenar_oscuro` (80: suma los píxeles más oscuros que ese valor pegados al sujeto; 0 lo apaga,
úsalo en 0 con máscaras manuales). Revisa siempre 3 cuadros de máscara (`material/mascaras/`): si el sujeto se corta, sube
`pluma_px` o cambia de método; si se cuela fondo, baja el umbral.

Tiempo de render en 2 núcleos: ~1 min el modo natural; la variante con rembg suma ~0.3 s por cuadro con máscara.

## Cómo hacerlo en CapCut (móvil o escritorio)

Modo natural (efecto principal):
1. Importa el plano fijo. Extrae el audio de tu música y marca los pulsos (Beats → marcar manual o automático).
2. Texto 1: la palabra fija en Bold. Texto 2: la variable en Regular, pegada a la derecha. Ambos blancos, sin sombra.
3. Duplica sólo el texto variable en cada pulso y cambia la palabra (la fija dura toda la lista; no la dupliques para que no tiemble).
4. Deja ¾ de pulso vacío y pon el remate centrado (Bold + Regular), 3 pulsos de duración.
5. Audio: en la intro aplica Efectos de voz/audio → «Radio» o «Teléfono» a la música hasta la penúltima palabra; corta el audio ahí (silencio) y vuelve a la pista original en la última palabra. Agrega un clic (biblioteca de efectos: «click», «tick») en cada cambio.

Variante silueta (lo que enseña el tutorial F1, en este orden):
1. Overlay → imagen sólida del color elegido, escalada a todo el cuadro y a todo el clip; modo de mezcla Oscurecer/Multiplicar.
2. Duplica el clip y pásalo a overlay encima del color → Quitar fondo → Automático.
3. Ajustes → Curvas (canal blanco): baja el punto superior derecho hasta salida 0 → el recorte queda negro: silueta.
4. Corta (Dividir) el color y la silueta donde debe empezar o terminar la versión estilizada.
5. Duplica otra vez el clip original como capa superior y córtalo en trozos de 4–6 cuadros en los golpes.
6. A cada trozo: Máscara → Rectángulo o Espejo (banda), sin pluma, en otra posición; Organizar capas → al frente.
7. A uno de los trozos: Filtros → «Negativo». El último golpe va sin máscara (cuadro completo).
Orden de capas de abajo arriba: clip natural · color · silueta negra · trozos enmascarados.

## Material: dónde buscarlo

En [`referencias/busqueda-material.md`](referencias/busqueda-material.md) está qué tipo de imagen, pintura o video pide cada escena de este formato, las búsquedas listas para Wikimedia Commons, Internet Archive, Art Institute, The Met, NASA, Library of Congress, Openverse y Flickr Commons, un prompt para que un agente haga la búsqueda y las reglas de licencia. Para correr todas las búsquedas de un jalón y elegir en una hoja de contacto:

```bash
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
```

## Formatos: 9:16 y 16:9

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, seis momentos del ejemplo en 16:9; abajo, los mismos en 9:16, con su propio encuadre. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Por defecto 1080×1920. Horizontal 1920×1080: `python3 scripts/render.py config.json --formato 16:9` (también `1:1`, `4:5` o `ANCHOxALTO`), o en el JSON `"formato": {"w": 1920, "h": 1080, ...}`. `--salida ruta.mp4` evita pisar la versión vertical; `--preview` rinde a la mitad (540×960 o 960×540).

Qué cambia en horizontal:
- **Texto:** `tam_rel_ancho` es fracción del **lado corto** (0.05 → 54 px en los dos formatos). La combinación más larga se centra sola y respeta 6 % de margen a cada lado; `y_base` 0.51–0.60 sirve igual.
- **Plano:** `encuadre: "llenar"` recorta a 16:9 (elige un plano fijo ya horizontal y mueve `centro_x` si el sujeto queda cortado); `"banda"` 4:3 solo tiene sentido en vertical.
- **Ventanas de la transición a silueta:** van en fracción del cuadro, así que la tira central (18 % del ancho) y los dos rectángulos se conservan; si quieres ventanas más cuadradas, define `silueta.ventanas` a mano.
- **Material de prueba:** `python3 scripts/escena_demo.py demo_h.mp4 --w 1920 --h 1080` dibuja la misma escena centrada con el muro más ancho.

En vertical el texto debe quedar entre 13 % y 76 % del alto (zona libre de Reels/TikTok); el `y_base` 0.6 del ejemplo lo cumple.

## Lista de verificación final

- [ ] El texto está en el cuadro 0 y cada cambio cae en un pulso (revisa `_tiempos.json` y escucha los clics).
- [ ] La palabra fija no se mueve ni un píxel entre cambios.
- [ ] La penúltima palabra corta el agudo; la última trae los graves; el remate cae en el acorde.
- [ ] El sujeto actúa algo distinto en cada palabra y arranca justo en el remate.
- [ ] Respiro sin texto de ¾ de pulso; cola limpia de 4–5 s.
- [ ] Texto legible en móvil: si se pierde sobre el fondo, oscurece la zona del fondo (no sombra).
- [ ] Variante silueta: máscara sin huecos ni halo; ventanas de 5–7 cuadros; una en negativo.
- [ ] `qa.py`: 1080×1920 (o 1920×1080), 24 o 30 fps, −14 LUFS ±0.5, pico ≤ −1 dBTP, sin metadatos (sólo la marca del contenedor).

## Errores conocidos

- **Texto que «baila»**: pasa si la combinación se centra por palabra; la fija debe estar anclada (el script la ancla).
- **Clip más corto que la pieza**: el render congela el último cuadro; mejor elige `inicio_clip` o alarga la cola en el material.
- **rembg con figuras dibujadas o muy pequeñas**: falla; usa `fondo_fijo` o `umbral`. Con personas reales `u2netp` va bien si el sujeto ocupa >15% del alto.
- **La sombra del sujeto se vuelve negra en silueta** con `fondo_fijo`: baja `max_luz_sujeto`.
- **Preview** (`--preview`) usa loudnorm de una pasada: el nivel final sólo vale en el render completo.
- Más de 85 bpm: las palabras no se alcanzan a leer. Menos de 55: se siente lento y la caída pierde fuerza.

## Entrega

`render.py` entrega H.264 `-preset veryfast -crf 20`, AAC 192k, 48 kHz, con
`-map_metadata -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact`.
Sin música con derechos dentro del paquete: la generada es CC0 (ver `assets/CREDITOS.md`).
