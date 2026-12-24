---
name: cinematic-text-behind-character
description: "Úsala para editar por código un «character edit» cinematográfico: frase enorme en serif condensada o sans negrita colocada DETRÁS de la persona (recorte con MediaPipe), que entra parpadeando de blanco a rojo, con subtítulo caligráfico, plano oscuro y cierre en negro con marca; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Texto cinematográfico detrás del personaje

Estilo medido cuadro por cuadro en un reel de referencia (11 s, 1888×1080, 60 fps, un solo plano) y rehecho completo con material
de dominio público. La reconstrucción mide en HyperFrames r = 0.967 con desfase 0 y `same_look: true`. Solo visual: no trae voz ni audio.

Lee `references/analisis.md` (mediciones y tabla de paridad) y `references/escenas.md` (una ficha por técnica) antes de cambiar números.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: el paquete no incluye todos sus clips (la ficha de origen no trae una marca explícita de dominio público, así que no se redistribuyen). Corre `python3 scripts/kit/material.py scripts/examples/texto_detras`: los baja de archive.org y los corta igual que el original. Sirven para probar; para publicar usa tu propio material (ver `CREDITS.md`).
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/texto_detras`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La persona no se recorta, o el texto no pasa por detrás | No está MediaPipe o no pudo bajar su modelo | `pip install mediapipe` y corre una vez con internet |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Qué es el estilo (reglas medidas)

1. **Un solo plano** de una persona en plano medio, oscuro, sin cortes. El ritmo lo dan las frases, no la cámara.
   No hay empuje, zoom ni sacudida añadidos (escala medida 1.0000).
2. **Frase enorme en mayúsculas, 2–3 palabras (7–12 caracteres)**: ocupa 77–89 % del ancho, pegada arriba (margen 7–9 %).
   Didona ultracondensada: altura de mayúscula ≈ 50 % del alto del cuadro, letras 2.5× más altas que anchas.
   Variante sans negrita extendida: altura 30 % del alto, y .19–.49.
3. **El texto va DETRÁS de la persona**: cabeza y hombros lo tapan (1–2 letras). El subtítulo también.
4. **Color puro**: rojo `#ff0000` y blanco `#ffffff` sin grano, sombra ni brillo. El texto se pinta después del etalonaje.
5. **Entrada con parpadeo** (cuadros a 60 fps): fantasmas desenfocados 4–6 → blanco 1 → color 5–7 → blanco 5–7 → color fijo.
   Fantasma = blanco con alfa .25–.6 y desenfoque de 0.8–1.2 % del alto. **Salida por corte seco.**
6. **Subtítulo pequeño** bajo la frase, alineado a su borde izquierdo, 0.6–0.9 s después: caligráfico blanco (línea base 5–6 % bajo
   el pie de la frase) o sans fina en mayúsculas (6 % del alto). Entra con su propio parpadeo corto.
7. **Duraciones**: frase corta 0.7 s; frase con subtítulo 1.4–2.6 s; un **hueco sin texto de ≈1 s** a media pieza.
8. **Etalonaje**: mediana de luma ≈ 20/255, p99 ≈ 140; sombras rojizas, piel desaturada, viñeta suave. Sin letterbox.
9. **Marca de agua** diminuta (1.2 % del alto, tracking .3) centrada en y .90 durante todo el plano.
10. **Cierre**: negro puro 2 s con una palabra de marca pequeña (4.8 % del alto) que se escribe letra por letra en ≈0.4 s.

## Técnicas → función / EDL

Todo está en `scripts/kit/fx/tb_texto_detras.py` (plugin del motor `scripts/kit/proedit.py`; referencia del EDL en `references/EDL.md`).

| Técnica | Dónde | Clave |
|---|---|---|
| Plano + etalonaje + frases detrás + marca | SHOTS `tb_plano` | `src`, `in`, `plate_cam`, `etalonaje`, `mascara`, `frases[]`, `marca` |
| Frase ajustada a una caja (condensada) | `frases[]` | `texto`, `fuente` (`didona`/`sans`/`black`/ruta .ttf), `caja [x0,y0,x1,y1]`, `ajuste` (`caja` deforma, `ancho` conserva proporción), `tracking`, `grosor` |
| Parpadeo de entrada | `frases[].estados` | `auto`, `relevo`, `golpe`, `tras_hueco`, `corte` o lista `[[cuadros, "in"/"color"/"off", alfa, blur], ...]` |
| Cambio de color | `frases[]` | `color` (fijo), `color_in` (estado de entrada) |
| Subtítulo caligráfico / sans | `frases[].sub` | `texto`, `estilo`, `x`, `y` (línea base), `alto` (altura de mayúscula), `start`, `estados` (`sub`, `sub_suave`), `detras` |
| Recorte de la persona | `mascara` | `modelo` (`multiclase`/`persona`), `suaviza`, `contrae`, `umbral`, `cache` |
| Cierre en negro con palabra escrita | SHOTS `tb_cierre` | `lineas[]`: `texto`, `fuente`, `x`, `y`, `alto`, `start`, `cada` (cuadros por letra), `color` |
| Texto detrás sobre cualquier plano del motor | GFX / POST `tb_texto_detras` | mismas claves que una frase, o `frases[]` |

La máscara se calcula una vez por cuadro de la FUENTE (un clip de 24 fps en un video de 60 fps solo segmenta 24 veces por segundo)
y se guarda en `<carpeta del EDL>/_cache_tb/`. Las tildes sobre mayúsculas sobresalen de la caja sin encoger la frase.

## Receta

1. **Material**: una persona en plano medio, fondo oscuro o que aguante oscurecerse, que se mueva poco. Dominio público
   (Prelinger: conferencias, discursos) o material propio; nunca un personaje de serie con derechos. Guarda la fuente en `CREDITS.md`.
   La cabeza debe quedar entre y .05 y .45 y la persona hacia un lado: ajusta `plate_cam` (`s`, `x`, `y`).
2. **Texto**: 3–4 frases de 2–3 palabras que formen una idea; una en sans para romper; subtítulo de 3–5 palabras en 2 de ellas.
3. Copia `scripts/examples/texto_detras/build_edl.py`, cambia `SRC`, las frases y sus `start`/`dur` (cuadros). Deja un hueco de ≈1 s.
4. Valida con stills antes de renderizar:
   ```bash
   cd scripts/examples/texto_detras
   python3 build_edl.py
   python3 ../../kit/proedit.py edl.json --still 200 /tmp/prueba.png      # un cuadro con frase y subtítulo
   python3 ../../kit/proedit.py edl.json --sheet /tmp/hoja.jpg --range 30:100 --every 1   # el parpadeo cuadro a cuadro
   nice python3 ../../kit/proedit.py edl.json salida.mp4
   ```
5. Necesita `mediapipe`, `opencv-python`, `numpy`, `Pillow` y `ffmpeg`. Modelos: `scripts/models/selfie_segmenter.tflite` viene incluido;
   si pones `selfie_multiclass_256x256.tflite` (16 MB) en esa carpeta o en `TB_MODELS`, se usa ese (mejor en pelo y hombros).
   Sin MediaPipe el plugin avisa y pinta el texto DELANTE: no lo entregues así.
6. `finish` del EDL neutro (`vignette 0, grain 0, bloom 0, soft 0, ca 0, cap 1`): si no, el rojo deja de ser puro.

## QA

- [ ] La cabeza tapa letras en TODOS los cuadros con texto (revisa 1 de cada 12); ningún cuadro con el texto encima de la cara.
- [ ] Borde del recorte sin halo claro ni mordidas: sube `suaviza` (.002–.004) o `contrae` (.001–.003).
- [ ] La frase se lee aunque la persona tape 1–2 letras: si tapa una palabra entera, mueve `plate_cam.x` o cambia la frase.
- [ ] Rojo medido `#ff0000` ±2 y blanco 255 en el estado blanco.
- [ ] Hoja cuadro a cuadro de cada entrada: fantasmas → blanco → color → blanco → color; salida por corte.
- [ ] Mediana de luma del plano sin texto 15–25; el subtítulo no cae sobre una zona clara.
- [ ] Hay un hueco sin texto y el cierre es negro puro.
- [ ] Paridad contra una referencia: `npx hyperframes measure energy REF.mp4 TUYO.mp4` (r ≥ 0.9, lag 0) y `measure look REF.mp4 --compare TUYO.mp4`.

## Versión AI Lab School

`python3 build_edl.py ailab` genera `edl_ailab.json` (vertical 1080×1920).

- **Tipografía**: Montserrat Black (`"fuente": "black"`, `"ajuste": "ancho"`, sin deformar) o la didona condensada si la pieza es más editorial.
- **Color**: naranja `#ff7a1a` fijo, blanco en el estado de entrada, negro de fondo. Nada de rojo.
- **Título solo en el gancho**: la frase enorme detrás de la persona aparece en los primeros 3–4 s (una o dos frases con `auto` y `relevo`)
  y no vuelve; el resto del video va con subtítulo normal.
- **Sin zooms repetidos**: `plate_cam` fijo; el movimiento es el parpadeo del texto.
- **Cierre**: `tb_cierre` con dos líneas: «COMENTA «IA»» en naranja y «y síguenos: AI Lab School» en blanco.
- En vertical la persona llena más cuadro: elige un plano donde la cabeza empiece debajo del 12 % del alto y pon la caja de la frase
  en y .06–.20 para que la cabeza tape solo el pie de las letras; el subtítulo va a un lado libre de la cabeza.

## Límites conocidos

- La didona es Bodoni Moda comprimida por código, no una condensada de fundición: los remates quedan más finos que en la referencia.
- Great Vibes es más ligera que la caligráfica del original; para más cuerpo usa otra copperplate libre con `"fuente": "ruta.ttf"` en `sub`.
- El recorte es por cuadro, sin suavizado temporal: con movimiento brusco o pelo suelto puede vibrar el borde.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Los dos ejemplos existen en ambos formatos (el EDL lleva `"w"`/`"h"`; `caja`, `x`, `y` y `alto` son fracción del cuadro y `alto` es fracción del ALTO):

| Comando | Salida | Formato |
|---|---|---|
| `python3 build_edl.py` | `edl.json` | 16:9 (reconstrucción medida) |
| `python3 build_edl.py --formato 9:16` | `edl_916.json` | 9:16 |
| `python3 build_edl.py ailab` | `edl_ailab.json` | 9:16 (AI Lab School) |
| `python3 build_edl.py ailab --formato 16:9` | `edl_ailab_169.json` | 16:9 |

- **16:9**: la frase en un renglón dentro de `caja` ≈ [.09, .08, .91, .59] (didona, `ajuste: "caja"`); subtítulo caligráfico `alto` .10, sans .058; marca en y .90.
- **9:16**: la didona NO se mete en una caja angosta y alta (queda como código de barras). Parte la frase en DOS renglones (dos `frases` con el mismo `start`, `dur` y `estados`), cada uno con caja de ancho .07–.93 y alto .20 (y .135–.335 y .36–.56); una palabra corta («ES») lleva caja más angosta. Sans y Montserrat: `ajuste: "ancho"`. Subtítulo caligráfico `alto` .056, sans .031 (lo mismo en px respecto al lado corto), en y ≤ .64; marca en y .745 y cierre `alto` .027: todo dentro del área segura de Reels (y .13–.76).
- **AI Lab School 16:9**: palabra Montserrat Black naranja en caja [.19, .09, .81, .40] con `ajuste: "ancho"`, subtítulo `alto` .089, cierre `alto` .053 / .025.
- Para pasar medidas de un formato al otro: alturas × 1080/1920 (0.5625) al ir a vertical, × 1.78 al ir a horizontal. Si un subtítulo, la marca o el cierre no caben a lo ancho, el plugin los reduce hasta que quepan; sin `caja`, la frase usa una por formato (`caja_defecto`).
- `plate_cam` cambia con el formato: en vertical el recorte del material es mucho más cerrado; mueve `x` hasta que la cabeza tape parte de la frase sin esconder un renglón entero.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien un plano cerrado oscuro, sin texto; después, el mismo personaje en otra escala, sin palabra detrás. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Cita.** Quién es: nombre, frase y nada más.
   ```json
   {"pieza": "cita", "dur": 93, "texto": "Nadie me vio *entrenar*. Todos me vieron ganar.", "autor": "El personaje", "cargo": "", "piel": "cinematic-text-behind-character"}
   ```
2. **Dato.** El número que lo define, con la misma letra roja.
   ```json
   {"pieza": "dato", "dur": 60, "valor": 10000, "sufijo": "", "texto": " horas *en silencio*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "cinematic-text-behind-character"}
   ```
3. **Puente «hasta que».** Pasa a la siguiente escena por negro, con una palabra.
   ```json
   {"puente": "hasta que", "dur": 18, "piel": "cinematic-text-behind-character"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "cinematic-text-behind-character", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua cinematic-text-behind-character
python3 scripts/kit/bloques.py --combina cinematic-text-behind-character
```

- **Pega directo con**: `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico`, `siluetas-alto-contraste`.
- **Con puente**: `ai-lab-school`, `montaje-relleno-fractal`, `subtitulado-luminoso`.
- **Evita juntarla con**: `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `tecleo-matriz-de-puntos`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
