---
name: montaje-cabeza-parlante-cortes
description: "Úsala para editar por código un video-ensayo de cabeza parlante con cortes de apoyo filmados: una persona a cámara en varios encuadres del mismo rodaje, tomas de 0.25 a 1.4 s que ilustran cada idea, subtítulo de 1–3 palabras que cambia de lugar, una palabra roja, un remate en cursiva y etalonaje que hace que clips de distinto origen parezcan del mismo día; en 16:9, 9:16 o 4:3. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Montaje «cabeza parlante con cortes de apoyo» (video-ensayo)

Referencia medida: Instagram DbDyLzSRqMI (90.6 s, 1440×1080, 24 fps). Mediciones completas en `references/analisis.md`,
una ficha por técnica en `references/escenas.md`, motor en `references/EDL.md`.
Motor: `scripts/kit/proedit.py` (EDL JSON → MP4) + plugin `scripts/kit/fx/cc_cabeza_cortes.py`.
Ejemplo: `scripts/examples/cabeza_cortes/` — «Lo que saben tus manos» (25.1 s, 39 planos, 1.55 por segundo).

![16:9 arriba, 9:16 abajo](formatos.jpg)

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). El ejemplo no recorta a nadie; `mediapipe` solo hace falta si usas `cc_cabeza` o texto con `"detras": true` (baja su modelo la primera vez). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Trae el material del ejemplo**: corre `python3 scripts/kit/material.py scripts/examples/cabeza_cortes`. Baja 27 clips de Mixkit y los corta al segundo exacto (unos 3 minutos). No vienen en el paquete porque su licencia deja usarlos dentro de un video, también comercial, pero no repartirlos sueltos.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/cabeza_cortes`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia la lista `GUION` (un renglón por plano) y los clips de `material.json`. No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La persona no se recorta, o el texto no pasa por detrás | No está MediaPipe o no pudo bajar su modelo | `pip install mediapipe` y corre una vez con internet |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Reglas medidas (no improvisar)
- **Corte**: media 0.89 s por plano, mediana 0.75 s; cabeza 1–3 s, apoyos 0.25–1.25 s; ráfagas de 6 cuadros solo en el gancho.
- **Proporción**: ~30 % del tiempo en la cabeza, ~70 % en apoyos. Patrón cabeza (1–2 s) → 2–6 apoyos → cabeza.
- **Todas las entradas por corte seco.** Nada de disolvencias ni transiciones. Movimiento solo: empuje lento ≤ 3 %/s en apoyos,
  **empuje seco** de la cabeza (×1.15–1.2 durante 2–3 cuadros o un plano entero ×1.1), reencuadres secos cada **4 cuadros**.
- **Cabeza**: plano medio frontal, cara centrada, fondo desenfocado cálido (máscara MediaPipe + desenfoque 1 % del ancho).
- **Subtítulo**: 1–3 palabras que se reemplazan cada 8–15 cuadros (~2.4 palabras/s). Inter 800, **0.084 H**, tracking −0.05,
  blanco con sombra 55 %. Sobre la cabeza en **y 0.718**; a los lados de la cara x 0.2/0.8; en pinturas y 0.37–0.51.
  Sobre papel o pantallas claras: #141414 sin sombra. En grabados se **apilan** 4–5 líneas a la derecha de la cara (x 0.60).
- **Acentos**: una palabra roja #dc2d21; remate en cursiva caligráfica (Great Vibes 0.17 H, y 0.52); etiqueta lateral pequeña
  (0.053 H, x 0.19); número grande junto a palabra (0.19 H); número vertical girado 90° en el borde derecho (0.135 H).
- **Texto detrás de la persona**: solo en palabras laterales que la mano/hombro tapan (`detras: true`).
- **Etalonaje**: sin bloom ni aberración, grano ≤ 0.02, viñeta 0.18, saturación ×0.74, contraste 1.06.

## Lo que hace que parezca filmado y no armado

1. **Una sola persona en 3 o 4 encuadres del mismo rodaje** (cerca, media, mesa, perfil). Es lo que da continuidad. Si grabas tú: dos tomas del mismo texto, una a medio cuerpo y otra más cerca, con la misma luz.
2. **Cada idea concreta se corta a una toma real**, no a un gráfico. «Un nudo» es un nudo; «la falla» es un faro que se enciende. Si no encuentras la toma, cambia la frase.
3. **Las manos o el gesto entran en el momento en que se dicen.** Escoge el segundo de entrada (`in`) por el gesto, no por el inicio del clip.
4. **Una sola intención de luz.** Todo plano lleva `cc_etalon` (tabla de abajo): negros hondos, luces cálidas, sombras apenas azuladas, menos color en los apoyos que en la cara.
5. **Se apaga lo que distrae**: `ventanas` baja la luz de un objeto (los vasos blancos del ejemplo) y `cae` deja negra la orilla de una toma pareja (los tornos de barro).
6. **El texto se quita de la cara y de las manos.** Si la mano importa, el texto va a los lados.

### Etalonaje por plano (`cc_etalon`)
`"post": [{"type": "cc_etalon", "pre": true, …}]` en el plano:

| Clave | Qué hace | Cómo se usó |
|---|---|---|
| `exp` | exposición (1 = igual) | cara 1.57; tomas oscuras 1.3–1.7; tomas claras de día 0.7–0.9 |
| `temp`, `tinte` | cálido/frío · magenta/verde | cara 0.02; tomas grises 0.14–0.24 |
| `contraste`, `pivote`, `negro` | contraste alrededor de `pivote`; `negro` hunde las sombras | cara 1.04; talleres 1.25–1.34 con `negro` .03–.045 |
| `hombro` | dónde se empiezan a doblar las altas luces | cara .62 para no quemar la piel |
| `sat` | color | cara .96; apoyos .55–.92 |
| `sombras`, `luces`, `fuerza` | tinte partido | `#16383f`, `#ffc98a`, .22 en todos |
| `cae` | `[x, y, radio, fuerza]`: caída de luz alrededor de un punto | `[.52, .5, .5, .8]` |
| `ventanas` | `[[x, y, rx, ry, q], …]`: óvalos que bajan la luz (`q` < 1) | vasos: `q` .38–.55 |

### Encuadre en los dos formatos
`encuadre(fx, fy, s, cx, cy)` de `build_edl.py` pone el punto (fx, fy) del clip en (cx, cy) del cuadro con zoom `s` y nunca deja orillas vacías. `foco1` acompaña a quien se mueve. En vertical cada plano puede llevar su propio foco: en 9:16 solo entra un tercio del ancho del clip.

## Técnicas → función / EDL
| Técnica | EDL |
|---|---|
| Persona filmada a color (lo que usa el ejemplo) | plano normal `{"src":..,"in":..,"cam":{..},"look":"none","post":[{"type":"cc_etalon","pre":true,..}]}` |
| Cabeza en blanco y negro o sin fondo desenfocado | `{"scene":"cc_cabeza","src":"clip.mp4","in":3.0,"s":1.0,"blur":.010}` (`"color":"natural"` si la fuente ya es a color) |
| Empuje seco | plano `cc_cabeza` de 2–3 cuadros con `"s":1.18` + el mismo plano a `s:1.0` (in continuo) |
| Subtítulo / apilado / rojo / cursiva / vertical / detrás | GFX `cc_texto` con `items:[{t,at,until,x,y,size,kind:"black"|"script",color,anchor,rot,detras}]` |
| Número relleno de pintura sobre la pintura en negativo | `{"scene":"cc_negativo_numero","img":..,"numero":"1956","at":6,"planeta":..}` |
| Grabado en tira / primer plano sobre papel arrugado | `{"scene":"cc_papel","capas":[{img,crop,box:[cx,cy,w,h|null],mezcla:"multiplicar",sombra:0}]}` |
| Flecha roja a mano | GFX `cc_flecha` `{x,y,size,start}` |
| Reencuadres secos cada 4 cuadros | capa con `"pasos":[[4,box],[8,box]]` |
| Mapa rasgado con pines | capa `"borde":"rasgado"` + `"pines":[{x,y,at}]` |
| Grabado de cerca y luego sobre papel | dos planos normales de 12 cuadros sobre el grabado + `cc_papel` con `"arruga":.35` y la palabra roja al lado |
| Pregunta que se queda alrededor de la cara | `items` con `at` escalonado y sin `until`; corte a una toma y regreso con las mismas palabras en `at: 0` más la última |
| Pila de páginas | varias capas con `at` cada 4 cuadros y `sombra:.4` |
| Libros que vuelan (montón / chorro) | GFX `cc_libros` `modo:"monton"|"chorro"`, `n`, `cada`, `zona`, `vel` |
| Artículo web con desenfoque de bordes | `{"scene":"cc_articulo","img":..,"dof":.8,"cam_s":[1.12,1.15]}` |
| Resaltado progresivo azul | `cc_articulo` `"modo":"resaltado","frase":..,"hl_at":3,"hl_fin":44` |
| Celular que sale con video | GFX `cc_telefono` `{x:[.72,1.3],frames:9,video,rz:-14}` |
| Chat de los 2000 que se escribe | `{"scene":"cc_chat","escribe":"..","cps":.6}` |
| Mano de alambre girada | `{"scene":"cc_alambre","rz":28}` |
| Pintura girada con esquinas negras | plano normal `"cam":{"s":[.99,.99],"rz":[-8,-8]}` |

Todo plano lleva `"look":"none"` (si no, el motor aplica `teal`).

## Receta
1. Escribe el guion en frases de 1 a 3 palabras. Primera frase: algo que le pasa a quien mira («Tus manos saben algo que tú no puedes explicar»). A la mitad, un giro. Al final, una pregunta.
2. Marca una palabra para el rojo, una para la cursiva y dos para tamaño grande (0.115–0.135). Nada más.
3. Por cada frase escoge la toma. Reparte ~40 % persona y ~60 % apoyos; una ráfaga de 6 tomas de 6 cuadros sin texto después del gancho.
4. Tiempo: cuenta unas 6.3 sílabas por segundo (3.8 cuadros por sílaba) o usa el `palabras.json` de tu voz.
5. Cambia `GUION` y `material.json`; revisa `--sheet hoja.jpg --every 12` en los dos formatos antes de renderizar.
6. Render: `python3 scripts/kit/proedit.py edl_169.json salida.mp4` (~1.5 min para 25 s en 2 núcleos).

**Material.** Mixkit tiene dos licencias y hay que mirar la ficha de cada clip: con *Stock Video Free License* puedes usarlo en redes de empresa, YouTube y anuncios; con *Stock Video Restricted License* (los que solo existen en 720p) solo en proyectos personales. Todos los clips del ejemplo son de la primera. Busca series del mismo rodaje: ids seguidos suelen ser la misma persona.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/montaje-cabeza-parlante-cortes.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, seis momentos del ejemplo en 16:9; abajo, los mismos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- Cómo pedirlo: `python3 build_edl.py --formato 16:9` → `edl_169.json` (1920×1080); `--formato 9:16` → `edl_916.json` (1080×1920); sin argumento, el 4:3 medido (`edl.json`, 1440×1080). En un EDL propio: `"w"`/`"h"` o `"formato": "9:16"`, y **`"adapta": true` en cada gráfico `cc_*`**.
- `"adapta": true` (lo pone `build_edl.py` en los dos formatos nuevos) hace que `cc_texto`, `cc_libros` y `cc_flecha` midan en vertical fracción de 1.15 × ancho (subtítulo 0.084 → 104 px) y que ningún texto pase de 0.94 del ancho ni se salga del cuadro (se reduce y se recorre solo; `"libre": true` en el elemento lo evita). Sin la clave los gráficos miden fracción del alto, como siempre: los EDL ya calibrados a mano no cambian.
- `cc_papel`: una caja sin alto (`[cx, cy, w, null]`) mide sobre alto × 4/3 en 16:9 y sobre el ancho en 9:16; con alto conserva la proporción que tenía en 4:3 (el mapa 0.50×0.90 queda de 972×1313 en vertical) y los pines la siguen. A cuadro completo (1×1) recorta en vez de estirar.
- `cc_articulo` en vertical dibuja la página «móvil»: título en dos renglones, tarjeta con imagen a todo el ancho, un hueco en blanco para el rótulo (`"hueco": 170`) y el texto debajo; la vista se centra sola en la tarjeta o en la frase resaltada (`"vista": [x, y, zoom]`, `"vista_y": 0.40`).
- `cc_chat` en vertical deja el registro como franja a la izquierda y el chat ocupa el ancho. `cc_alambre` conserva su proporción 4:3 girada. `cc_negativo_numero` reduce el número para caber en el ancho. `cc_telefono` (con `adapta`) no pasa de ~media pantalla de ancho.
- Composición del ejemplo (`F(apaisado, vertical)` en `build_edl.py`): en 16:9 las palabras van a los lados de la cara (x 0.19 y 0.82, y 0.43); en 9:16 no hay lado libre, así que bajan al hombro (y 0.515) o al pecho (y 0.655). El grabado pasa de izquierda + palabra a la derecha, a arriba + palabra abajo. Todo el texto queda entre 0.17 y 0.74 del alto (área segura).
- El 4:3 de la referencia sigue disponible: `python3 build_edl.py` sin argumento.

## QA
- Planos de 0.25–1.6 s, media ≈ 0.7 s; ningún corte con transición.
- Hoja de un cuadro por plano: ¿se entiende la idea sin leer?, ¿algún clip se nota de otro video? Si sí, corrige `exp`, `temp` y `sat` de ese plano, no los de todos.
- Stills de 3 planos de la persona: subtítulo sin tapar ojos, boca ni manos; letras casi tocándose; nunca dos frases a la vez.
- Palabra `detras`: comprobar que la máscara solo tapa donde hay cuerpo (si tapa toda la palabra, muévela al lado).
- Papel: el grabado en `multiplicar` no debe dejar rectángulo blanco; el mapa rasgado lleva sombra.
- `measure look --compare` contra la referencia: `same_look: true`.
- Medidas del ejemplo contra el reel (mismo medidor): cortes por segundo 1.5 contra 1.7; movimiento 7.4 contra 6.9; contraste 56 contra 47; luz 72 contra 96 (el estudio del ejemplo es más oscuro que la casa del reel).

## Versión AI Lab School
- Tipografía **Montserrat**: en `cc_texto` usa `"kind":"montserrat"` (ExtraBold; `"montserrat-Black"` para el número) en lugar de `"black"`;
  blanco / negro; la palabra de acento en **naranja #ff7a1a** en vez de rojo (también la flecha y el resaltado).
- **Título en pantalla solo en el gancho** (primer apoyo tipo «número relleno de pintura»); después, solo subtítulo.
- **Sin zooms repetidos**: un solo empuje seco de cabeza por video; el resto, cortes.
- Pantallas dibujadas con temas de IA (artículo sobre aprendizaje automático, chat con un asistente genérico, celular con un reel propio).
- Cierre: cabeza a cámara con CTA de **comentar y seguir** (p. ej. «Comenta AGENTE» en cursiva naranja + «Sígueme para más» en Montserrat).

## Limitaciones conocidas
- En el ejemplo la persona no dice el guion: es material de archivo y sus labios no coinciden con la voz. Por eso los planos de cara duran poco. Con tu propia grabación usa el audio de la toma.
- En 9:16 el clip apaisado se recorta a un tercio de su ancho y se amplía 1.8×: se ve bien en el teléfono, pero es menos nítido que material grabado en vertical.
- Libros que vuelan, celular, chat y manos de alambre (`cc_libros`, `cc_telefono`, `cc_chat`, `cc_alambre`) siguen en el plugin, pero son ilustración simple por código: úsalos solo si no consigues la toma.

## Qué cambió
Ejemplo nuevo: antes era un conferencista de 1960 en blanco y negro con dibujos por código; ahora es una persona filmada en cuatro encuadres y 23 tomas a color de manos trabajando. Nuevos en el plugin: `cc_etalon` (etalonaje por plano con caída de luz y ventanas) y `"arruga"` en `cc_papel`.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien el gancho dicho a cámara; después, una toma de apoyo de al menos dos segundos. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Cita.** Quien habla cita a alguien: dale su propia pantalla en vez de leerlo a cuadro.
   ```json
   {"pieza": "cita", "dur": 140, "texto": "Lo que se mide se puede *mejorar*, si alguien lo mira.", "autor": "Nombre del autor", "cargo": "de dónde sale la frase", "piel": "montaje-cabeza-parlante-cortes"}
   ```
2. **Capítulo.** Marca el cambio de tema para que el corte no parezca error.
   ```json
   {"pieza": "capitulo", "dur": 54, "numero": 2, "de": 3, "titulo": "Lo que *nadie* explicó", "etiqueta": "Parte", "piel": "montaje-cabeza-parlante-cortes"}
   ```
3. **Dato.** El dato que sostiene el argumento, separado de la cara.
   ```json
   {"pieza": "dato", "dur": 60, "valor": 2, "sufijo": "", "texto": "de cada *tres* lo abandonan", "fuente": "Dato de ejemplo: pon el tuyo y su fuente", "piel": "montaje-cabeza-parlante-cortes"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "montaje-cabeza-parlante-cortes", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua montaje-cabeza-parlante-cortes
python3 scripts/kit/bloques.py --combina montaje-cabeza-parlante-cortes
```

- **Pega directo con**: `cinematic-journal-handwriting`, `cabeza-parlante-texto-lateral-tv`, `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `siluetas-alto-contraste`.
- **Con puente**: `montaje-biografia-texto-grande`, `comparativa-boceto-final`, `documental-filosofia-grabado`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
