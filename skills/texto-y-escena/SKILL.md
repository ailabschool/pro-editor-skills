---
name: texto-y-escena
description: "Úsala cuando el texto de un video editado por código con Pro Editor tenga que convivir con la imagen y no solo ir encima: palabra detrás de la persona o del horizonte, letra hueca donde la cruza, frase que gira alrededor de la cabeza, palabra que no se deja leer hasta que se resuelve, lista que se junta entre cortes, tachado a pluma, palabra rellena de video, letras de recorte, fichas con icono, remate en cursiva o cielo liso para escribir; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy y, solo para recortar personas a color, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Texto que convive con la escena

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (`te_tachado` apaga la frase). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Skill general (no es un estilo): técnicas de texto que se meten **en** la toma. Casi todas son gráficos (`gfx`) que van sobre cualquier plano de cualquier skill del kit.

El ejemplo es una pieza completa, «La palabra más difícil tiene seis letras» (20 s): una palabra que no se deja leer, las que ponemos en su lugar y el momento en que por fin se dice. **Cada técnica entra porque una frase la pide**; esa es la parte que hay que copiar.

| Segundo | Lo que dice | Técnica | Por qué esa |
|---|---|---|---|
| 0–2.7 | La palabra más difícil tiene seis letras | `te_descifra` detrás de los dos, sigue igual en el corte | La palabra existe, pero nadie la dice: no se resuelve |
| 2.7–5.5 | No es «te amo». Tampoco «adiós» | `te_apagado`: la frase se queda y baja a gris | Se propone y se descarta |
| 5.5–9.8 | «No fue para tanto», «tú también», «luego hablamos» | `te_lista` sobre la espalda, a lo largo de tres planos | Las excusas se acumulan |
| 9.8–13 | La escribes, la borras | `te_orbita` en anillo | Le da vueltas en la cabeza |
| 13–15 | Crece el orgullo | `te_hueca` | Llena donde hay ciudad, hueca donde los cruza |
| 16–18.4 | Perdón | `te_descifra` que ahora sí se resuelve, detrás de ellos, con el amanecer | El único cambio de luz se guarda para esta palabra |
| 18.4–20.8 | Dila tú primero | `te_remate` en cursiva | Cierre |

Las demás técnicas están en `edl_catalogo_169.json` y `edl_catalogo_916.json`, con el mismo rodaje.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). `pip install mediapipe` solo si vas a poner `"mascara": "persona"`; la primera vez baja su modelo. Las fuentes vienen en `scripts/kit/fonts`: no las cambies.
2. **Trae las tomas**: `python3 scripts/kit/material.py scripts/examples/texto_escena` (internet y ffmpeg, unos minutos). Son clips con licencia gratuita que se usan dentro de un video pero no se reparten sueltos; por eso no vienen en el paquete.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/texto_escena`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | Falta el paso 2 o el EDL nombra un clip que no está | Corre `material.py`, o pon tu archivo con ese nombre |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La letra tapa a la persona en vez de quedar detrás | La máscara no la encontró | Ver «Qué queda delante del texto» |

## Con qué toma funciona

Elige la toma antes que la técnica. Lo que mejor recibe texto es una **silueta contra un fondo con luz**: el negro del cuerpo ya es una zona limpia para letra chica y su orilla corta la letra grande sin necesidad de recorte por IA.

- **Letra grande detrás**: la figura ocupa entre 25 y 50 % del ancho y deja cielo o ciudad a los lados. La palabra va a la altura de la cabeza o un poco arriba.
- **Letra chica encima**: ponla sobre el negro del cuerpo, no sobre las luces. En el ejemplo la lista de excusas va en la espalda.
- **Fondo con luces fuertes**: bájalas con `look` antes de escribir. El ejemplo usa un mapa que deja el blanco en `#d3a561`; con el blanco original la letra se pierde.

```json
"look": {"stops": [[0, "#010204"], [0.12, "#11293c"], [0.45, "#54432c"], [1, "#d3a561"]], "mix": 0.7, "gamma": 1.0}
```

## Qué queda delante del texto (`mascara`)

| Valor | Para qué | Notas |
|---|---|---|
| `"oscuro"` + `"piso": true` | Siluetas | No usa IA. `umbral` va entre el negro de la figura y el cielo, medido **después** del `look` (en el ejemplo la figura está en 0–3 de 255 y el cielo desde 18: `umbral` .04, `suave` .02). `piso` deja solo lo que toca la orilla de abajo, así una ventana apagada del fondo no muerde la letra |
| `"persona"` | Personas a color | MediaPipe; busca fondo que contraste con el pelo |
| `"cielo"` | Cerros, árboles, edificios de día | Pide un horizonte visible |
| `"claro"` | Figura clara sobre fondo oscuro | `umbral` .62 |
| `"abajo:0.62"` | Horizonte recto a esa altura | |
| ruta de un PNG | Mate propio | |

`"integra": 0.4` hace que el detalle fino de la toma (gotas, reja, humo) muerda la letra.

## Las técnicas (`"type"` dentro de `gfx`)

Medidas en fracción del lado corto del cuadro. Las de la columna «Se ve bien» son las del ejemplo.

| Técnica | Qué se ve | Se ve bien | La echa a perder |
|---|---|---|---|
| `te_descifra` con `fuente` | Una palabra ya en su letra: cada lugar cambia de letra hasta que se resuelve | `alto` .38–.46, `cambia` 3–4, `resuelve` 12, `desde` = cuadro en que se empieza a leer (sin él, nunca se lee) | Letras altas en `abc` si llevas renglón arriba: chocan. Más de 3 s sin resolver ni cortar |
| `te_detras` | Palabra que la figura tapa | Que cubra 1–2 letras; 60–85 % del ancho | Taparla a la mitad: ya no se lee |
| `te_hueca` | Llena fuera de la figura, contorno donde la cruza | `alto` .34–.50, `grosor` .002 (1–2 px), 20–50 cuadros, `crece` .09–.16 | Contorno grueso; una sola figura chica al centro |
| `te_apagado` | Frase que se propone y se apaga a gris (sin raya) | `alto` .22–.25, `borra` false, `raya` 14–16 (cuadro en que se apaga), `apaga` .5 | Apagarla antes de que se alcance a leer (deja 12 cuadros o más) |
| `te_lista` | Renglones que se suman y se quedan | `alto` .052–.062, `centro` sobre una zona limpia, un renglón por golpe de voz | Más de 4 renglones; viñetas, números o barras |
| `te_orbita` `"modo": "anillo"` | La frase rodea la cabeza: pasa por atrás y por adelante | `radio` 1.2 veces el de la cabeza, `alto` .052–.072, `gira` 46 | Frases de más de 3 palabras; girar tan rápido que no se lea |
| `te_orbita` | Palabras sueltas alrededor de una cara | 5–7 palabras, `radio` .36 | Una palabra sobre los ojos |
| `te_remate` | Última frase en serif cursiva | 3–5 palabras, `oscurece` 0 si el cielo ya está limpio | Ponerla sobre la figura |
| `te_rellena` | Un video corre dentro de la palabra | Fondo casi negro, video de un solo tono (cielo, agua), 5–7 letras | Video con mucho detalle; degradados de colores |
| `te_cruza` | Renglón que crece y se recentra con cada palabra | `alto` .098–.108, 5–8 palabras, una en cursiva (`claves`) | Dos claves en la misma frase |
| `te_enumera` | Una palabra por plano y por golpe | Planos de 12–14 cuadros, 3–4 palabras | Más de 5; contador (`contador`) si no estás contando |
| `te_escalera` | Chico, artículo y golpe | `tamanos` [.056, .10, .40] | El golpe en rojo o amarillo |
| `te_recortes` | Letras de recorte de papel | `alto` .19, `paleta` sacada de la toma | Los cinco colores de fábrica sobre una toma que ya tiene muchos |
| `te_fichas` | Palabra con uno o dos iconos | Un icono por paso, `foco` 0 | Acento de neón; más de 2 iconos |
| `te_cielo` | El cielo se vuelve papel y ahí se escribe | Con siluetas usa la misma `mascara` `"oscuro"` | Cielos con nubes negras sin máscara |

Escena completa: `{"scene": "te_barrido", "src": "…", "texto": "empieza|tú", "ancho": .46}`: la foto pasa y deja la frase (`"modo": "descubre"`) o la empuja (`"empuja"`).

**Comunes a todas**: `velo` (0–1, oscurece suave detrás de la letra), `sombra` (0–1; de fábrica .3), `fade_out`, `integra`, `color`.

**Renglón que abre la frase**: `"antes": "no es"` pone una línea chica a plomo con la palabra grande en `te_descifra`, `te_detras`, `te_hueca` y `te_apagado`. `alto_antes` .046–.056, `cada_antes` 0 la muestra completa desde el primer cuadro (útil en el arranque, que también es la miniatura); `|` la parte en dos renglones.

**Tiempo de las palabras**: `cada` (cuadros por palabra desde `inicio`) o `tiempos` (lista de cuadros locales). Con voz, sácalos de `palabras.json`: `cuadro = segundo × fps − cuadro de arranque`.

## Recetas

**La palabra sobrevive al corte.** Ponla en el `gfx` global del EDL, no en el del plano, con la duración de los dos planos. La letra se queda quieta y lo que cambia es quién le pasa por delante:

```json
"gfx": [{"type": "te_descifra", "start": 0, "dur": 66, "texto": "perdón", "fuente": "serif", "alto": 0.46, "x": 0.44, "y": 0.295,
         "cambia": 4, "entra": 1, "abc": "acegmnopqrsuvxyz", "antes": "la palabra más difícil tiene seis letras", "cada_antes": 0,
         "mascara": "oscuro", "umbral": 0.04, "suave": 0.02, "piso": true}]
```

**El anillo sigue en un acercamiento.** Son dos entradas: la segunda empieza con `inicio` negativo y `desde` igual a los grados que ya giró la primera (`gira` × segundos). El centro va en la sien y, si la persona se mueve, `"sigue": [[cuadro, x, y], …]`.

**Lo que no se deja leer, se lee al final.** La misma palabra dos veces: primero sin `desde`, al final con `desde` y otra luz. Entre las dos no la vuelvas a mostrar.

## Reglas
- Una familia para lo chico (Inter media) y otra para el golpe (Instrument Serif). Nada más.
- Hueso `#fff6e4` en lugar de blanco puro; ningún color de acento si la toma ya tiene uno.
- La palabra que importa se lee completa. Si la figura tapa más de dos letras, sube la palabra o cambia de plano.
- Deja un plano sin letra antes del momento fuerte (en el ejemplo, las manos).
- No repitas técnica en planos seguidos, salvo que sea la misma palabra que continúa.
- 3–6 cuadros por palabra si no hay voz; con voz, manda la voz.

## Con qué embona
- `te_detras` y `te_hueca` van bien dentro de `cinematic-text-behind-character`, `subtitulo-palabra-detras` y `montaje-tipografia-gigante`; `te_recortes`, en `montaje-collage-papel`; `te_remate`, como último plano antes de `bl_cierre`.
- No la encimes con un subtítulo repartido: una sola capa de lectura a la vez.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). No es el mismo encuadre recortado: en vertical el ejemplo usa tomas verticales nativas cuando las hay, la palabra ocupa 79–86 % del ancho, el renglón de arranque se parte en dos y la lista va al centro. `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/texto-y-escena.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Cómo usarla
1. Escribe primero la frase y marca qué palabra importa. La técnica sale de lo que dice la frase, no al revés.
2. Arma tu EDL con la skill de estilo que toque o parte de `scripts/examples/texto_escena/build_edl.py`. **Para combinarla con otra skill del kit**, copia `scripts/kit/fx/te_texto_escena.py` a la carpeta `scripts/kit/fx/` de esa skill y las fuentes que falten a su `scripts/kit/fonts/`. En el repo completo ya están juntos.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. Sonido con `diseno-sonoro-por-cortes` y revisión con `revision-y-exportacion-final`.

## Qué hay en la skill
- `scripts/kit/fx/te_texto_escena.py`: el plugin; su encabezado resume los parámetros. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/texto_escena/`: la pieza (`edl_169.json`, `edl_916.json`), el catálogo (`edl_catalogo_169.json`, `edl_catalogo_916.json`), `material.json`, su huella (`esperado.json`) y `CREDITS.md`.
- `references/mina-referencias.md`: de qué reel salió cada técnica y en qué segundo. `references/EDL.md`: todo lo que acepta un EDL.

**Qué cambió en esta versión**: el ejemplo dejó de ser una muestra de 17 técnicas y ahora es una pieza filmada; `te_descifra`, `te_orbita`, `te_apagado` (antes `te_tachado`) y `te_lista` se reescribieron (letra final desde el principio, anillo que rodea la cabeza, frase que se apaga sin raya, renglones que cruzan cortes); se quitaron de fábrica el rojo, el amarillo, el verde neón y las sombras duras; nuevos `antes`, `integra`, `sigue`, `piso` y `suave`. Un EDL anterior sigue corriendo, pero se verá más sobrio; para el aspecto viejo pon `acento`, `fuente` y `sombra` a mano.

**Nivel de paridad**: son técnicas generales inspiradas en lo que hacen los reels de referencia, revisadas a ojo contra ellos con hojas de cuadros; no son una reconstrucción medida cuadro por cuadro.
