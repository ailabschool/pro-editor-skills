---
name: cinematic-text-behind-character
description: "Úsala para editar por código un «character edit» cinematográfico: frase enorme en serif condensada o sans negrita colocada DETRÁS de una persona filmada, con recorte limpio en movimiento, pegada a la pared mientras la cámara se mueve, que entra parpadeando de blanco a rojo, con subtítulo caligráfico y cierre en negro con marca; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Texto cinematográfico detrás del personaje

Estilo medido cuadro por cuadro en un reel de referencia (11 s, 60 fps) y llevado a una pieza propia de 21.7 s: un duelo de ajedrez de noche,
con las mismas dos personas en doce tomas del mismo rodaje. Medido con la misma vara contra el reel:

| | Cambios fuertes por s | Cuadros quietos | Luz media | Contraste | Saturación |
|---|---|---|---|---|---|
| Reel | 1.37 | .71 | 28 | 25 | 135 |
| Ejemplo 16:9 | 1.38 | .71 | 29 | 28 | 118 |

Solo visual: no trae voz ni audio. Lee `references/analisis.md` y `references/escenas.md` (mediciones del reel) antes de cambiar números.

## Antes de usarla: para que te salga igual

Haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (16 MB). Las fuentes vienen en `scripts/kit/fonts`: si falta una, el motor se detiene y te lo dice.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/texto_detras`. Son 13 cortes de Mixkit: se pueden usar dentro de un video, pero no redistribuir sueltos, por eso no vienen en el paquete.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/texto_detras` debe terminar en «Todo listo».
4. **Con tu propio contenido**: copia `build_edl.py` y cambia clip, segundo de entrada, duración y frase de cada `plano(...)`. No cambies tamaños, estados ni colores: son las medidas del estilo.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 24`. La primera pasada es lenta (calcula y guarda el recorte en `_cache_tb/`); las siguientes, no.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| La letra pasa por encima de la cara | No está MediaPipe o no pudo bajar su modelo | `pip install mediapipe` y corre una vez con internet |
| El borde del pelo queda borroso o con nubes | Pelo negro sobre fondo negro | `zona` más ceñida a la persona, `sombras` .55 y `contorno` .003 (ver abajo) |
| La letra desaparece junto a la persona | El modelo confundió una silla o una estatua con ella | Un polígono en `quita` |
| La letra «nada» sobre la pared | La cámara de la toma se mueve | `"ancla": 1.0` en el plano |
| No se lee la frase | La cabeza tapa más de dos letras | Parte la frase en dos `frases` con la misma escala de letra y deja la cabeza en el hueco («NADIE ▮ PIERDE»). Si no cabe, corre la toma con `plate_cam.x` y apaga el lado que queda vacío con `sombra_x` |

## Qué es el estilo (reglas medidas)

1. **La persona manda.** Tomas filmadas, oscuras, luz de un solo lado, fondo que cae a negro. Alguien que piensa, voltea, extiende la mano. Una sonrisa a cámara lo arruina.
2. **Frase enorme en mayúsculas, 2–3 palabras (7–13 letras)**: 85–90 % del ancho, pegada arriba. Didona condensada con mayúsculas de ~50 % del alto, letras 2.5–4 veces más altas que anchas. Variante sans negrita, 30–40 % del alto, para romper.
3. **Va DETRÁS**: cabeza, hombros y manos la tapan. Máximo dos letras completas ocultas. El renglón chico va delante, para que se lea entero.
4. **Rojo puro `#ff0000` y blanco**, sin grano ni textura. Lo que la integra es la luz: tiñe apenas la pared y el filo del pelo (`luz`).
5. **Entra parpadeando** (cuadros a 60 fps): fantasma desenfocado 4–6 → blanco 1 → rojo 5–7 → blanco 5–7 → rojo fijo. **Sale por corte.**
6. **Subtítulo** 0.6–0.9 s después: caligráfico blanco bajo la frase, o sans fina en mayúsculas.
7. **Respiro**: al menos un plano cerrado sin texto (aquí, los ojos, 1.5 s) y negro con la marca al final.
8. **Entre frase y frase, manos y objetos** (0.4–0.8 s): la pieza, el reloj, la mano que barre el tablero. Son el corte que hace avanzar la historia.
9. **El primer cuadro ya trae la frase** y sirve de portada; el parpadeo llega 9 cuadros después.

## La escena, clave por clave

Todo está en `scripts/kit/fx/tb_texto_detras.py`.

```json
{"scene": "tb_plano", "dur": 204, "src": "src/h_mano.mp4", "in": 0.25,
 "plate_cam": {"s": [1.10, 1.14], "x": 0.10, "y": 0.05},
 "etalonaje": {"mix": 0.30, "exposicion": 1.03, "vineta": 0.42},
 "ancla": 1.0, "luz": {"halo": 0.13, "borde": 0.42, "radio": 0.04},
 "mascara": {"zona": [0.24, 0, 0.76, 0.92], "sombras": 0.55, "limpia": true, "tiempo": true, "contorno": 0.003, "umbral": 0.56, "rampa": 0.12,
             "quita": [[[0.585, 0], [0.61, 0.27], [0.73, 0.6], [1, 0.6], [1, 0]]]},
 "frases": [{"texto": "NADIE PIERDE", "fuente": "didona", "peso": 900, "optico": 11, "tracking": 0.05, "caja": [0.07, 0.085, 0.90, 0.545],
             "start": 0, "dur": 204, "color": "#ff0000", "estados": "auto",
             "sub": {"texto": "en la última jugada", "estilo": "caligrafica", "x": 0.072, "y": 0.63, "alto": 0.09, "start": 62, "detras": false}}]}
```

| Clave | Qué hace |
|---|---|
| `mascara.zona` | Recorta la toma a la persona antes de segmentar: el borde sale 2–3 veces más fino. Que quede casi cuadrada en píxeles |
| `mascara.sombras` | Levanta las sombras solo para el modelo (la imagen no cambia). .55 en tomas oscuras |
| `mascara.contorno` + `tiempo` | Rotoscopia: promedia con los cuadros vecinos, suaviza el contorno y corta firme. Sin esto el borde hierve |
| `mascara.limpia` | Tira las manchas sueltas que no son la persona |
| `mascara.quita` | Mate de basura: polígonos (fracción de la toma) que nunca son persona. También `{"poli": [...], "de": s, "a": s}` para que valga solo un rato |
| `ancla` | 0–1. Sigue el movimiento de la cámara en el fondo y pega ahí la letra. `fija` en la frase dice en qué momento la caja cae exacta |
| `luz` | `halo` en la pared, `borde` en el filo de la persona, `radio` del resplandor |
| `sombra` | `[y0, y1]`: la toma nace del negro entre esas alturas. Da techo para la frase en vertical |
| `sombra_x` | `[x0, x1]`: la toma se apaga de x0 a x1. Deja correr a la persona a un lado y da pared negra a la frase |
| `frases[].estados` | `auto`, `relevo`, `golpe`, `tras_hueco`, `corte` o lista `[[cuadros, "in"/"color"/"off", alfa, desenfoque], ...]` |
| `frases[].ajuste` | `caja` deforma hasta llenar (didona); `ancho` respeta la proporción |
| `etalonaje.mix` | .30 conserva el color de la toma; 1 la vira entera (material en blanco y negro) |
| escena `tb_cierre` | `lineas[]`: `texto`, `fuente`, `x`, `y`, `alto`, `start`, `cada` (cuadros por letra) |
| gfx o post `tb_texto_detras` | La misma frase sobre cualquier plano del motor |

## Receta

1. **Busca un rodaje, no clips sueltos**: la misma persona en 6–12 tomas (abierta, media, cerrada, manos, objeto). Es lo que hace que parezca una pieza.
2. **Escribe una idea con giro**, una frase por plano. La del ejemplo: «Nadie pierde en la última jugada. Se pierde mucho antes. La prisa juega en tu contra. El que espera también está jugando. Mira. Piensa. Mueve. Tu turno.»
3. **Elige por plano qué letra tapa la cabeza** antes de fijar la caja. Prueba con `--still`.
4. **Traza `quita` solo donde haga falta**: sube el brillo de un cuadro, mira qué silla o estatua se coló y dibuja el polígono.
5. `finish` del EDL neutro (`vignette 0, grain 0, bloom 0, soft 0, ca 0, cap 1`): si no, el rojo deja de ser puro.

## Errores comunes

- Persona de banco de imágenes, sonriente y bien iluminada: el rojo se ve pegado. Necesita sombra.
- Frase en cada plano: cansa. Alterna con manos y un respiro.
- Subtítulo detrás de un brazo que se mueve: se pierde media palabra. Ponlo delante.
- En vertical, frase a media altura: la cara la tapa toda. Ver la sección de formatos.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/cinematic-text-behind-character.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

| Comando | Salida | Formato |
|---|---|---|
| `python3 build_edl.py` | `edl.json` | 16:9, 21.7 s |
| `python3 build_edl.py --formato 9:16` | `edl_916.json` | 9:16, 21.7 s |
| `python3 build_edl.py ailab` | `edl_ailab.json` | 9:16, 11.4 s, naranja `#ff7a1a` y llamado final |
| `python3 build_edl.py ailab --formato 16:9` | `edl_ailab_169.json` | 16:9 |

- **16:9**: frase en `caja` ≈ [.07, .085, .90, .545]; caligráfico `alto` .09, sans fina .05.
- **9:16**: no recortes el horizontal. Baja la toma (`plate_cam.y` .12–.20), dale techo con `sombra` [.02, .28] y pon la frase en **un** renglón, `caja` [.06, .135, .94, .305]: las letras conservan la proporción del horizontal y la cabeza solo les muerde el pie. Subtítulo centrado en y .70–.73, `alto` .046 (caligráfico) o .024 (sans). Todo queda dentro del área segura (y .13–.76).

## Qué cambió en esta versión

- Ejemplo nuevo, filmado, a color y con historia; antes era un solo plano de archivo de los años cincuenta.
- Recorte: `zona`, `sombras`, `contorno`, `tiempo`, `limpia` y `quita`. La caché ya distingue si cambias un clip y conservas su nombre.
- `ancla` pega la letra a la pared cuando la cámara se mueve; `luz` la hace alumbrar; `sombra` da techo en vertical; `sombra_x` da pared negra a un lado.
- En 16:9 la cabeza cae entre las palabras: antes tapaba tres letras de «NADIE PIERDE» y «SE PIERDE», y «LA PRISA» se leía «la risa». Las caras suben un 9 % de luz.
- Didona con `peso` y `optico` propios, sin engrosar los filetes por código.

## Límites conocidos

- El reel usa una didona condensada de fundición; aquí es Bodoni Moda comprimida: los remates son más rectos.
- Donde el pelo negro se funde con un fondo negro, el contorno es una buena aproximación, no pelo por pelo.
- Una mano muy rápida puede arrastrar 1–2 cuadros un borde oscuro alrededor.
- El movimiento de cámara se sigue como desplazamiento, giro y escala: con paralaje fuerte baja `ancla` a .6.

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
