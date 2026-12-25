---
name: frase-apilada-tipografias
description: Úsala para hacer por código un reel de frase sobre fondo liso que se arma palabra por palabra en un bloque chico apilado y escalonado (serif chica + sans negrita apretada), con reemplazo de bloque en seco y una palabra final que cicla tipografías cada ~8 cuadros; en 9:16 o 16:9. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador.
---

# Frase apilada con tipografías mezcladas

Estilo medido cuadro por cuadro en el reel de Instagram DS5JwJEjAAD (8.43 s, 720×1280, 30 fps) y rehecho completo con el
motor `proedit` + el plugin `fa_frase_apilada`. La reconstrucción pone los 24 cambios de texto en los mismos 24 cuadros
que el original (desfase 0) y el color a ±2 niveles; **la frase es propia**: otra idea y otra construcción, no una
traducción. Solo visual: la voz o la música van aparte.

**La idea**: una sola frase, dicha despacio, sobre negro. La pantalla casi vacía obliga a leer; cada palabra llega en
el cuadro en que se dice, con la «voz» tipográfica que le toca (callada = serif chica, fuerte = sans negrita). El remate
es la última palabra probándose 9 tipografías: es lo único que se mueve en todo el video. En el ejemplo el gesto **dice**
algo: «Primero copias a todos. / Luego te sale mal. / Y un martes cualquiera aparece / al fin tu **voz**.», y «voz» se
prueba nueve letras hasta quedarse con una.

## Antes de usarla: para que te salga igual

Esta skill se midió sobre un ejemplo concreto. Para que tu resultado sea el de las imágenes (y no «algo parecido»), haz esto **antes** de editar. Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies ni instales otras; si falta una, el motor se detiene y te lo dice (nunca la sustituye).
2. **Material del ejemplo**: viene completo en `src/` dentro del paquete; no hay nada que bajar.
3. **Comprueba que tu máquina reproduce la referencia**: `python3 scripts/kit/verificar.py scripts/examples/frase_apilada`. Revisa librerías, ffmpeg, fuentes y material, renderiza unos cuadros de cada formato y los compara con la huella guardada (`esperado.json`). Debe terminar en «Todo listo». Si marca FALLA, el mismo mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Con tu propio contenido**: copia `build_edl.py` y cambia solo el contenido (textos, clips, tiempos, palabras). No cambies tamaños, posiciones, fuentes, colores ni duraciones de las reglas: son las medidas del video de referencia, y moverlas es la causa más común de que «no se parezca».
5. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` saca una hoja de cuadros en segundos. Compárala con `formatos.jpg`; el MP4 completo va al final.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | `material.py` sobre la carpeta del ejemplo, o pon tu clip con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` o sin `fonts/sis/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| `verificar.py` dice «sale distinto» | Cambiaste material, fuentes o medidas; o un modelo no bajó | Lee los mensajes de arriba; compara la imagen `verificar_*.png` con `formatos.jpg` |
| El texto se corta o queda chico en vertical | Cambiaste `w`/`h` a mano en un EDL hecho para otro formato | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| Las líneas de QA con `npx hyperframes` no corren | Es una herramienta aparte (Node) para medir contra el video original | Son opcionales: la comprobación que cuenta es `verificar.py` y la hoja de cuadros |

## Qué hay en la skill
- `scripts/kit/proedit.py` (motor EDL → MP4), `scripts/kit/fx/fa_frase_apilada.py` (plugin), `scripts/kit/fonts/`
  (Montserrat, Inter, `fa/`: EB Garamond, Arimo, Abril Fatface, Chango, Barlow Condensed; y las del ciclo; todas libres).
- `scripts/examples/frase_apilada/`: `build_edl.py` genera `edl.json` (reconstrucción fiel) y `edl_ailab.json` (versión
  AI Lab School 9:16 con CTA; `--formato 16:9` saca las dos en 1920×1080). No necesita material: todo es tipografía.
- `references/analisis.md` (medidas y tabla de paridad), `references/escenas.md` (ficha por técnica), `references/EDL.md`.

## Reglas medidas (no las cambies sin motivo)
**Lo que no hay**: fundidos, escala, rebote, grano, brillo, sombra, viñeta, zoom, cortes de imagen. Cada palabra aparece
completa en 1 cuadro. Si agregas cualquiera de esas cosas ya es otro estilo.

**Color**: un solo color de texto, crema **#f7f0d8**, sobre **#000000**. En el EDL usa `#fcf2db` (el MP4 baja ~4 niveles y
cae en el medido). `soft` 0.45 para el borde.

**Estructura y ritmo** (30 fps)
1. 5 cuadros de negro y entra la primera palabra.
2. Bloques de **3–5 palabras en 3 renglones**; cada bloque dura 47–66 cuadros (1.6–2.2 s); el último, 89 (3 s) con el ciclo.
3. Una palabra cada **14–17 cuadros** en el primer bloque, 12–13 en el segundo, 10 en el tercero, 8–9 en el último: el
   ritmo acelera (≈ 2.7 palabras/s en total). Con voz, cada palabra entra en el cuadro en que se dice.
4. El bloque nuevo reemplaza al anterior **en el mismo cuadro**, ya con su primera palabra (nunca hay negro en medio).
   La última palabra de un bloque se queda 10–15 cuadros antes del reemplazo.

**Bloque**
- Chico y centrado: ancho **0.19–0.47** del cuadro, alto 0.09–0.15, centro en **(0.50, 0.495)**. El vacío es el estilo.
- Alto de x por palabra: **0.019–0.034** del alto (chica 0.019–0.024, fuerte 0.027–0.034, 1.25–1.6× la chica).
- Renglones apretados: el tope de la x del renglón siguiente queda **0.009 del alto** bajo la línea base del anterior.
  Apretado no es encimado: si una letra alta (l, d, t), un punto de i o la cola de una p, q o g cae justo sobre otra letra,
  recorre el renglón de lado o ábrelo 0.004–0.006. En 16:9 el bloque se ve más grande y el roce se nota el doble.
- Escalera: cada renglón arranca más a la derecha (+0.03 a +0.16 del ancho) y el último se pega al borde derecho del
  bloque. Nunca centres los renglones.
- Dos voces alternadas por renglón: `serif` (EB Garamond 560, tracking −0.045 em) y `sans` (Arimo 700, tracking −0.065 em,
  letras que se tocan). Una tipografía por renglón; 1–2 palabras por renglón, separadas 0.35–0.95 × alto de x.
- Signos (comillas rectas, dos puntos, punto final) en la sans, pegados a la palabra.

**Ciclo de la última palabra**
- La palabra entra enorme en sans negrita (alto de x **0.048**, 9 cuadros) y luego cambia en seco **cada 7–9 cuadros**
  (`[9,8,9,8,8,7,9,7,7]`, media 8 = 0.27 s): plumón → didona gorda → brocha → mayúsculas finas → Cooper → manuscrita →
  mayúsculas estrechas → cursiva fina (se queda en la última).
- De la 2 en adelante todas se ajustan al **mismo ancho**: ≈ 0.055 del cuadro por letra (0.11 en el reel con dos letras,
  0.164 en el ejemplo con tres), centradas en el mismo punto: la palabra cambia de carácter, no de lugar.
- Ancla: con comilla de cierre, el tope de la x a la misma altura (`top`); con **punto final**, la misma línea base
  (`misma_base()` en `build_edl.py` calcula el `dy` de cada variante), porque el punto delata cualquier brinco.
- Alterna contraste en cada cambio (gruesa ↔ delgada, minúsculas ↔ mayúsculas, recta ↔ inclinada); no repitas fuente.
- Todo lo demás queda inmóvil, incluido el signo de cierre (va como palabra aparte). El punto entra con la segunda
  variante, cuando la palabra deja de taparlo.
- Solo una palabra cicla en todo el video: la última, la que carga el sentido.

## Técnicas → función / EDL
| Técnica | Dónde | Clave EDL |
|---|---|---|
| Bloque apilado palabra por palabra | escena `fa_frase` (un plano por bloque) | `{"scene":"fa_frase","dur":66,"bg":"#000000","color":"#fcf2db","look":"none","clean":true,"soft":0.45,"words":[{"w","font","f","x","y","xh"}]}` |
| Palabra | elemento de `words` | `w` texto · `font` clave o ruta .ttf · `f` cuadro de entrada (relativo al plano) · `x` borde izq. de la tinta · `y` línea base · `xh` alto de x (fracción del alto) · `color`, `tracking`, `out` opcionales |
| Reemplazo de bloque | corte entre planos | primera palabra del plano nuevo con `"f": 0` |
| Ciclo de tipografías | palabra con `cycle` | `"cycle":[{"font","s","dy","color"}]` o `true` (los 9 medidos) · `"cycle_frames":[9,8,…]` o un entero · `"fit_w"` ancho común · `"cx"`, `"top"` ancla · `"first_big":true` · `"loop"` · `"cycle_colors"` |
| Signo fijo | palabra aparte | punto: `{"w":".","font":"sans","f":26,"x":0.593,"y":0.55,"xh":0.037}` (misma `y` que la palabra) · comilla: con `"top"` en vez de `"y"` (se ancla por el tope de su tinta) |
| Bloque sobre otro material | gfx `fa_bloque` | `{"type":"fa_bloque","over_finish":true,"start":0,"dur":90,"color":"#ffffff","words":[…]}` |
| Bloque más grande | plano o gfx | `"scale":1.5,"cx":0.5,"cy":0.495` (escala alrededor de ese punto) |
| Acomodo automático | `build_edl.py` | `fa.fa_layout(rows, cx, cy, W, H, scale)` + `fa.fa_tiempos(words, frames)` |

Fuentes del plugin: `serif`, `sans`; ciclo `mano`, `gorda`, `brocha`, `fina`, `cooper`, `mano2`, `estrecha`, `italica`;
Montserrat `m_reg`, `m_med`, `m_semi`, `m_bold`, `m_xbold`, `m_black`, sus cursivas `m_semi_it`, `m_xbold_it`, `m_black_it`
y mayúsculas `m_reg_up`, `m_black_up`.

## Receta
1. **Escribe tu frase**: 12–18 palabras, una idea que avanza (primero… luego… y al final…), partida en 3–5 bloques de 3–5
   palabras. No calques la del reel ni su construcción. La última palabra debe ser corta (2–4 letras, de preferencia sin
   acento), cargar el sentido y **merecer el ciclo**: algo que se prueba, se elige o cambia de cara («voz», «tuya», «casa»).
   Cuida qué cae debajo de qué: los renglones 2 y 3 del último bloque van mejor sin letras con cola (p, q, g, y).
2. **Reparte voces**: por bloque, 3 renglones; marca qué palabra es la fuerte (sans, más grande) y cuáles las calladas
   (serif, chicas). Alterna renglón a renglón.
3. **Tiempos**: con voz, saca el cuadro de cada palabra de la transcripción por palabra (30 fps). Sin voz, usa los del
   original: `[5,22,37,51] [0,12,24,37] [0,10,20,30,40] [0,8,17]` con planos de 66, 47, 51 y 89 cuadros.
4. **Acomoda**: copia `scripts/examples/frase_apilada/build_edl.py`. Para calcar el original usa `fila(x, base, [...])`
   con medidas en píxeles de 720×1280; para texto libre usa `fa_layout` (renglones con `dx` o `right`, `gap_y` para el
   aire entre renglones), que centra el bloque y lo encoge si pasa de 0.86 del ancho.
5. **Ciclo**: en la última palabra pon `cycle`, `fit_w` (el ancho de la palabra a tamaño normal), `cx` y `top`.
6. **Render**: `python3 build_edl.py && python3 ../../kit/proedit.py edl.json salida.mp4` (8 s se hacen en ~5 s).
   Revisa antes con `--still N prueba.png` en un cuadro de cada bloque y en 3 variantes del ciclo.

## QA
- Resta cuadros consecutivos: solo debe haber cambio en los cuadros de entrada (nada de fundidos accidentales).
- Ninguna palabra cortada por el borde; el bloque no pasa de 0.5 del ancho.
- Ningún renglón encimado: mira el último cuadro de cada bloque en **16:9** a tamaño real; si una letra toca a otra de
  otro renglón, cambia `dx`, abre el renglón o cambia la palabra.
- En el ciclo: la palabra no brinca de lugar ni cambia de ancho; revisa que cada fuente tenga los acentos (á é í ó ú ñ)
  de tu palabra; si no, cámbiala por otra del mismo carácter.
- `npx hyperframes measure energy REF.mp4 TUYO.mp4` contra el original (opcional): desfase 0 si usaste sus tiempos.
- Fondo en 0 y sin acabado: `"look":"none"`, `"clean":true`, `finish` en ceros.

## Formatos: 16:9 y 9:16

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/frase-apilada-tipografias.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.
- **Cómo pedirlo:** `python3 build_edl.py` → `edl.json` y `edl_ailab.json` (1080×1920, lo medido);
  `python3 build_edl.py --formato 16:9` → `edl_169.json` y `edl_ailab_169.json` (1920×1080). A mano: cambia `"w"`/`"h"`.
- **Qué hace el plugin:** las `x`, `y`, `xh`, `fit_w` del bloque están medidas sobre un cuadro 9:16. Fuera de 9:16 el
  bloque se dibuja sobre un **lienzo 9:16 virtual centrado** (ancho = lado corto; × 1.25 en horizontal: 1350×2400 px en
  1920×1080), así conserva su forma, su escalonado y su tamaño de lectura. No hay que recalcular nada.
- **Medidas en 16:9:** alto de x 0.019–0.034 → 46–82 px; el bloque ocupa 0.13–0.35 del ancho, chico y centrado, como en el
  reel. No lo agrandes para «llenar».
- Lo que vive lejos del bloque se recoloca: una palabra cuya línea base caería fuera del cuadro se sujeta a y 0.07–0.94;
  para ponerla donde quieres usa `y_lienzo = 0.5 + (y_real − 0.5)·alto/alto_lienzo` (la marca en y 0.90 → 0.68; ver `a_169`).
- `fa_layout` se sigue llamando con `W=1080, H=1920` (el lienzo), también para 16:9.
- Escapes: `"lienzo_w": px` cambia el ancho del lienzo (bloque más grande o más chico); `"lienzo": "cuadro"` vuelve a
  fracciones del cuadro real. 1:1 y 4:5 usan lienzo de 1080×1920 centrado.

## Versión AI Lab School
`edl_ailab.json` (1080×1920, 30 fps, 10.9 s) es el mismo estilo con otra frase propia: «Veinte versiones en segundos: eso
lo hace la **IA**. / Elegir cuál vale la pena es cosa **tuya**.» («tuya» pasa por nueve versiones y se queda con una). Reglas:
- **Mismo tamaño y mismas dos familias que la base.** Agrandar la letra o meter una sans pesada convierte la pieza en
  plantilla: aquí el lujo es el vacío. (Las claves `m_*` de Montserrat siguen en el plugin por si otra marca las pide.)
- **Naranja en una sola palabra por frase**, y un paso más apagado que el de la marca: **#e07a2a**. En la frase que termina
  en el ciclo, la palabra naranja es la que cicla, siempre del mismo color. Todo lo demás, en la crema de la base.
- **El primer bloque es el gancho**; no dejes título fijo ni lo repitas después. Sin zooms ni movimiento de cámara.
- **Cierre (75 cuadros)**: un solo renglón serif chico (alto de x 0.011, menos de 60 % del ancho), palabra por palabra: «Comenta “PALABRA” y
  síguenos», con la palabra clave en naranja, y «AI LAB SCHOOL» diminuto en y 0.90. En el copy agrega los cursos en el
  perfil y la consultoría por DM.
- Textos propios en español de México; nunca copies la frase del reel de referencia ni su molde.

## Piezas que embonan

![Piezas de apoyo con esta misma piel, en 16:9 y 9:16](embona.jpg)

Esta skill es un **bloque**: se junta con otras en un mismo video. Antes le va bien silencio o una toma muy quieta; después, otra frase, solo si cambia el lugar del bloque. Estas 3 piezas salen ya con su fondo, letra, color y movimiento:

1. **Pregunta.** La pregunta que la frase contesta.
   ```json
   {"pieza": "pregunta", "dur": 48, "texto": "¿A quién *copias*?", "piel": "frase-apilada-tipografias"}
   ```
2. **Definición.** La palabra, definida.
   ```json
   {"pieza": "definicion", "dur": 89, "palabra": "voz", "clase": "sustantivo", "texto": "Lo que queda cuando dejas de *imitar*.", "piel": "frase-apilada-tipografias"}
   ```
3. **Cierre.** Firma sobre negro.
   ```json
   {"pieza": "cierre", "dur": 54, "texto": "Sigue *probando*", "marca": "Tu marca", "cuenta": "@tucuenta", "piel": "frase-apilada-tipografias"}
   ```

Los textos y números son de relleno: pon los tuyos, con su fuente. Para armar el video, junta tus planos y estas piezas en un `montaje.json` y deja que el ensamblador elija las uniones y avise si algo no cuadra:

```json
{"piel": "frase-apilada-tipografias", "fps": 24, "bloques": [{"edl": "scripts/examples/…/edl_169.json", "de": 0, "a": 96}, {"pieza": "…", "dur": 60}, {"src": "tu-toma.mp4", "dur": 72}]}
```

```bash
python3 scripts/kit/bloques.py montaje.json --formato 9:16 --render
python3 scripts/kit/bloques.py --continua frase-apilada-tipografias
python3 scripts/kit/bloques.py --combina frase-apilada-tipografias
```

- **Pega directo con**: `ai-lab-school`, `montaje-biografia-texto-grande`, `subtitulado-luminoso`, `comparativa-boceto-final`, `montaje-relleno-fractal`.
- **Con puente**: `montaje-tipografia-gigante`, `siluetas-alto-contraste`, `montaje-collage-papel`.
- **Evita juntarla con**: `comic-edit`.

Más sobre esto en `montaje-por-bloques`, `que-estilos-combinan` y `como-encajar-bloques`.
