---
name: edit-motivacional-hud-palabras
description: "Úsala para editar por código un edit motivacional cinematográfico con marco HUD de cámara y palabras rojas con resplandor que vuelan y se asientan dentro y fuera del marco: silueta que se enciende o se llena de otra toma, ráfaga de planos filmados, rostro en rebanadas, túnel de fotos del mismo rodaje, caja de enfoque en los ojos y cámara que se apaga; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Edit motivacional con marco HUD y palabras

Estilo medido cuadro por cuadro en un reel de referencia (30 s, 24 fps) y llevado a una pieza propia de 25 s: **«Lo que la cámara no graba»**,
una peleadora entre neones en 18 tomas filmadas.

**La idea manda sobre el adorno.** El marco es una cámara, así que significa algo: **adentro** van las palabras de lo que la cámara graba
(fuerza, enfoque, técnica, ritmo) y **afuera** las de lo que no (miedo, sueño, dudas, otra vez). Luego la cámara se apaga, y ella sigue.
Si tus palabras se pueden cambiar de lugar sin que pase nada, todavía no tienes la idea.

## Antes de usarla: para que te salga igual

Haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/hud_motivacional`. Baja 18 cortes de Mixkit (se usan dentro de un video, no se redistribuyen sueltos), calcula 2 mates y saca 14 fotos fijas. Tarda unos minutos la primera vez.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/hud_motivacional` debe terminar en «Todo listo».
4. **Con tu propio contenido**: copia `build_edl.py`, cambia clips, segundos de entrada y palabras. No cambies tamaños, colores ni duraciones de las reglas.
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 8`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| La silueta va desfasada de la persona | El mate se hizo de otro corte del clip | Borra `*_mate.mp4` y vuelve a correr `material.py` (o `hacer_mate.py clip.mp4 salida.mp4`) |
| Las palabras se enciman con los rótulos en vertical | Marco demasiado alto | `aspecto` 1.16 y `centro` [.5, .457]; palabras de afuera en y .158 y .755 |
| El cielo o un degradado sale en escalones | `look` muy fuerte sobre video comprimido | Baja `mix` a .6 y sube `grain` de ese plano a .045 |

## Reglas medidas

1. **Todo es corte seco.** Los golpes duran 1, 2, 3 o 6 cuadros; los planos con animación interna (HUD, rebanadas, túnel), 2.5–6 s. No hay fundidos: el cambio se marca con 1 cuadro blanco o con la silueta en blanco.
2. **Marco**: línea roja `#c93311` de 0.0024 del alto, proporción 1.78. Entra al 0.80 del ancho y se encoge con caída exponencial (τ ≈ 29 cuadros) hasta **0.621**. El video va pegado adentro y oscuro.
3. **Rótulos de cámara**: blancos, chicos, anclados al marco: código de tiempo que corre, REC, toma, minutos que quedan, formato y FPS en vivo. Nunca se animan. Que cuenten algo: el ejemplo pasa de «12 min» a «0 min».
4. **Palabras**: 8, sans negrita apretada, rojo `#ff1f1f` con doble resplandor. Adentro chicas (.026–.033 del alto); afuera grandes (.046–.050). Nada más en pantalla.
5. **Llegada**: las de adentro ya están al inicio a doble tamaño y viajan ~80 cuadros a su sitio; las de afuera entran una por una cada 16 cuadros, enormes y desenfocadas, como si pasaran junto a la cámara, y se asientan en ~34.
6. **Destellos**: con todo quieto, las de afuera se ponen blancas 2–3 cuadros, una tras otra. Es el remate de la idea.
7. **Salida**: el marco crece hasta salirse en 13 cuadros.
8. **Silueta**: en 1.5 s se vuelve blanca, negra, roja plana `#e63026` (3 cuadros) o ventana a otra toma del mismo rodaje (3 cuadros).
9. **Rebanadas**: 7 franjas del mismo rostro ampliado ×2.4–×6 que regresan a su lugar en 18–40 cuadros, frenando.
10. **Túnel**: 20 cuadros con las fotos lejanas y chicas, lanzamiento, vuelo con vaivén de ±7° y paso a blanco y negro.
11. **Color**: dos luces (rojo y azul) y negros cerrados casi todo el video; **un solo golpe cálido, al final** (el amanecer). Sin ese contraste, la pieza se siente pareja.

## Las escenas, clave por clave

| Pieza | En el EDL | Claves principales |
|---|---|---|
| Silueta que se enciende o se llena | escena `hm_silueta` | `fondo`, `persona {src, matte, cover}` (mismas `s`, `x`, `y`, `speed` que el fondo), `tono`, `eventos [[a, b, modo, extra]]` con modo `negro`, `blanco`, `color`, `clip`, `todo_blanco` |
| Marco y palabras | escena `hm_hud` | `interior`, `ancho [a, b]`, `aspecto`, `centro`, `palabras [{t, x, y, size, in, sale, desde, viaje, curva}]`, `destellos [[cuadro, índice, dura]]`, `etiquetas`, `intro`, `zoom` |
| Cámara que se apaga | escena `hm_hud` | `"apaga": 9`: la imagen se aplasta en una línea de luz en los últimos 9 cuadros |
| Palabras sueltas sobre una toma | gráfico `hm_palabras` | `palabras [{t, x, y, size, in, out, fijo}]`; `fijo` = ya estaba en el cuadro 0 |
| Rostro en rebanadas | escena `hm_rebanadas` | `base`, `foco [x, y]`, `desfase`; con `"tin": {"type": "hm_losetas"}` |
| Túnel de fotos | escena `hm_tunel` | `tarjetas [rutas]`, `persona`, `arranque`, `bn_desde`, `cols`, `filas`, `hueco`, `borde` (0 = sin marco), `brillo` (.55: las fotos no compiten con la cara) |
| Caja de enfoque en el ojo | escena `hm_cara_codigo` | `caja {x, y, w, h}`; `x` y `y` aceptan [inicio, fin] para seguir al ojo |
| También en el plugin, sin usar en este ejemplo | `hm_circulo`, `hm_calendario`, código verde de `hm_cara_codigo`, `estela` y `cerros` de `hm_silueta` | Dibujados por código: úsalos poco; se notan junto a lo filmado |

```json
{"scene": "hm_hud", "dur": 142, "interior": {"src": "src/p_sentada.mp4", "in": 0.2, "s": [1.0, 1.10], "frames": 150, "gain": 1.34},
 "ancho": [0.7676, 0.6213], "intro": 15, "zoom": 13, "color_marco": "#c93311", "color": "#ff1f1f", "font": "bold",
 "palabras": [
   {"t": "fuerza", "x": 0.345, "y": 0.405, "size": 0.032, "in": 0, "sale": 15, "desde": [0.27, 0.25, 0.062], "viaje": 80, "curva": "s"},
   {"t": "miedo", "x": 0.098, "y": 0.30, "size": 0.050, "in": 44, "desde": [-0.10, -0.04, 0.26], "viaje": 34, "curva": "out"}],
 "destellos": [[121, 1, 3]],
 "etiquetas": {"tc": [5, 40, 12, 0], "rec": 27, "clip": "TOMA 38", "tarjeta": ["12", "min"], "formato": "4K · 24", "vivo": "Vista en vivo:"}}
```

`desde` = [x, y, alto] al aparecer; `in` = cuadro en que aparece; `sale` = cuadro en que empieza a viajar; `viaje` = cuadros hasta su sitio.

## Receta

1. **Un rodaje con la misma persona**: de frente (para la silueta y el túnel), sentada o quieta (para el marco), rostro cerrado (rebanadas y ojos), de espaldas, manos y 6 planos de acción.
2. **Escribe la idea en una frase** y saca de ahí las 8 palabras: 4 adentro, 4 afuera, en minúsculas, de una o dos palabras.
3. **Mates**: `python3 hacer_mate.py src/clip.mp4 src/clip_mate.mp4` (solo para silueta y túnel).
4. **Un solo `LOOK`** para todos los clips y otro para el golpe final.
5. Revisa cada corte de la ráfaga: si dos planos seguidos se parecen, cambia uno.

## Errores comunes

- Palabras motivacionales genéricas repartidas al azar: es papel tapiz. Dentro y fuera tienen que querer decir algo.
- Dibujos por código en medio de tomas filmadas: se nota el cambio de mundo.
- Rótulos con marcas reales de cámara. Usa «TOMA 38», no un modelo.
- Muchos destellos seguidos: no pases de 3 por segundo en toda la pantalla; aquí los de cuadro completo son de 1 cuadro y van separados.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/edit-motivacional-hud-palabras.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

| Comando | Salida | Formato |
|---|---|---|
| `python3 build_edl.py` | `edl.json` | 16:9, 25.4 s |
| `python3 build_edl.py --formato 9:16` | `edl_916.json` | 9:16, 25.4 s |
| `python3 build_edl.py ailab` | `edl_ailab.json` | 9:16, 12.7 s, naranja `#ff7a1a` y llamado final |
| `python3 build_edl.py ailab --formato 16:9` | `edl_ailab_169.json` | 16:9 |

| Valor | 16:9 | 9:16 |
|---|---|---|
| Marco `ancho`, `aspecto`, `centro` | [.7676, .6213], 1.78, [.501, .495] | [.92, .84], 1.16, [.5, .457] |
| Palabras adentro / afuera `size` | .030–.033 / .046–.050, a los lados (x .10 y .90) | .018–.019 / .029–.031, arriba (y .158) y abajo (y .755) |
| Rótulos `etq_size` | .028 | .0125 |
| Túnel `cols`×`filas`, persona | 9×5, a cuadro completo | 7×9, `h` .60 abajo al centro |

Los tamaños son fracción del ALTO: un EDL 16:9 puesto en 9:16 sale al doble. Usa `--formato`.

## Qué cambió en esta versión

- La palabra va en blanco (`BLANCO`) cuando cae sobre piel, top rojo o silueta encendida: ahí el rojo no se lee. Las fotos del túnel van sin borde y 35 % más oscuras.
- Ejemplo nuevo, filmado y a color, con una idea; antes era archivo en blanco y negro de 1947 con dibujos por código.
- `apaga` en `hm_hud`, gráfico `hm_palabras`, caja que sigue al ojo y mates a cualquier resolución.
- El material de la versión anterior sigue en `src/` porque es de dominio público; el EDL ya no lo usa.

## Límites conocidos

- La caja del ojo se mueve en línea recta entre dos posiciones: si el rostro se mueve mucho, corta el plano más corto.
- El reel tiene más mundos (nieve, fuego, atardecer, pizarrón); aquí son dos: el ring y el amanecer. Gana continuidad y pierde sorpresa.
- El fuego y el estudio del reel son puesta en escena con cámara propia; con clips de stock hay que buscar un rodaje que dé esa variedad.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien la persona dentro del marco, sin palabras; después, la silueta sola un segundo. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Dato.** Cuenta regresiva o marca personal.
   ```json
   {"pieza": "dato", "dur": 48, "valor": 100, "sufijo": "", "texto": "días *seguidos*", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "edit-motivacional-hud-palabras"}
   ```
2. **Pregunta.** La orden, en rojo.
   ```json
   {"pieza": "pregunta", "dur": 42, "texto": "¿Vas a *parar*?", "piel": "edit-motivacional-hud-palabras"}
   ```
3. **Cierre.** Remate con el marco puesto.
   ```json
   {"pieza": "cierre", "dur": 54, "texto": "Sigue *corriendo*", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "edit-motivacional-hud-palabras"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "edit-motivacional-hud-palabras", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua edit-motivacional-hud-palabras
python3 scripts/kit/bloques.py --combina edit-motivacional-hud-palabras
```

- **Pega directo con**: `montaje-relleno-fractal`, `glitch-onirico-terminal`, `ai-lab-school`, `montaje-documental-hipercorte`, `montaje-tipografia-gigante`.
- **Con puente**: `kinetic-typography-video-ensayo`, `subtitulo-repartido-en-pantalla`, `motion-tipografia-retro-editorial`.
- **Evita juntarla con**: `montaje-collage-papel`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
