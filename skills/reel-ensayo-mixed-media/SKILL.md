---
name: reel-ensayo-mixed-media
description: Úsala para producir un reel-ensayo con voz en off, texto palabra por palabra que cambia de layout en cada frase, insertos de imagen, scanlines VHS e integración de marca o producto. Necesita Python (NumPy, Pillow) y ffmpeg; trae sus fuentes y plantilla de ejemplo.
---

# Reel «ensayo mixed media» (voz + layouts que rotan + insertos)

## Antes de usarla: para que te salga igual

Si eres un agente, sigue estos pasos en orden y no entregues sin haber revisado los cuadros contra la imagen de referencia.

1. **Instala lo que usa**: `pip install numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo); para sincronizar el texto con una voz agrega `faster-whisper` (baja su modelo la primera vez).
2. **Fuentes**: vienen dentro de la skill (`assets/fonts/`). No las cambies por las de tu sistema: si falta una, el script se detiene y lo dice, porque con otra fuente el texto cambia de tamaño y de lugar.
3. **Copia la skill completa** (`scripts/`, `plantillas/`, `assets/`, `referencias/`): los scripts se buscan entre sí con rutas relativas.
4. **Empieza por la plantilla de ejemplo sin tocarla** y saca una previa o unos cuadros sueltos (los comandos están más abajo). Compáralos con `formatos.jpg`: así sabes que tu instalación produce lo mismo antes de meter tu contenido.
5. **Con tu contenido** cambia textos, clips y música en el JSON; no cambies tamaños, tiempos de la rejilla ni colores del look salvo que la skill lo indique: son las medidas del formato.
6. **El material lo pones tú**: esta skill no trae videos ni fotos de terceros. Lo que no encuentre lo marca en la salida (no lo inventa); revisa esos avisos antes del render final.

## Ejemplos visuales

<p><img src="ejemplos/prueba.webp" width="200" alt="prueba"></p>
Render de prueba hecho con esta skill (marca inventada, pinturas y grabados de dominio público, voz simulada con tics). Cuadrícula de control: [`cuadricula.jpg`](ejemplos/cuadricula.jpg). Un cuadro por preset y formato:

![presets](ejemplos/presets.jpg)

Ensayo corto (30–50 s) narrado por una voz en primera persona. Cada palabra aparece cuando la voz la dice y cada frase estrena un layout distinto: bloque chico arriba y palabra clave enorme en amarillo abajo, papel blanco con conectores rojos, imagen a media pantalla tras un barrido de color, tarjeta inclinada, recorte circular con estrobo, columna de íconos, sticker rasgado, tarjeta-estampilla en ráfaga, pantalla VHS pop-art. Todo sobre negro con scanlines. A dos tercios la tesis aterriza en una categoría y gira a la marca como ejemplo de esa idea. Se produce desde cero con `plantillas/ensayo.py` (Python + Pillow + numpy + ffmpeg) a partir de un proyecto JSON y del `words.json` de la voz.

Referencias (análisis en `references/motivacionales/F9-ensayo-mixed-media/` del repo y en `01-referencias/` del encargo):
- **F9-01**: ensayo 4:3 de 46.5 s, «no caber en una sola caja», con marca de comida integrada. Es la base de esta skill.
- **F2-03**: negro con tipografía crema escalonada, serif + grotesca, remate con cambio de fuente. Da los tamaños, el escalonado y el ritmo del layout `escalonado`.
- **F9-02 y F9-03**: ensayos verticales con voz, un corte por segundo, subtítulo chico centrado y palabra clave en gótica gigante. De ahí sale el preset `voz_vertical`.

## Cuándo usarla y cuándo no

Úsala cuando:
- Hay una opinión o tesis que se puede contar en 80–140 palabras con ejemplos concretos (identidad, hábitos, gustos, trabajo, creatividad).
- Se quiere integrar una marca o un producto sin que suene a anuncio: la marca entra como ejemplo de la tesis.
- Hay una locución (propia, clonada o de TTS) o se puede grabar. Sin voz el formato pierde la mitad.
- El material es heterogéneo (retratos, grabados, comida, producto): los insertos lo unifican.

No la uses cuando:
- La pieza es una frase de 5–15 s sin voz: usa `reel-texto-es-la-imagen`.
- La historia depende de acción filmada continua o de una persona a cámara: usa montaje (`reel-vida-vivida-montaje`).
- No hay tiempo de cuidar el ritmo: 18–30 escenas por minuto exigen revisar cuadro por cuadro.

## Guion primero

Escribe con `../guion-reels-motivacionales/SKILL.md` (gancho 0–3 s, reenganche antes de 25 s, identificable → compartible). Estructura propia del ensayo con marca, en 9 pasos (plantilla completa y ejemplos en [`referencias/guion-ensayo.md`](referencias/guion-ensayo.md)):

| # | Paso | % del video | Qué dice |
|---|---|---|---|
| 1 | Gancho de opinión | 0–7 % | Primera persona contra un hábito común: «Me cansa que…», «Odio cuando…». |
| 2 | Lista o contraste | 7–11 % | 3–4 etiquetas o ejemplos del hábito. Primer cambio fuerte de fondo (papel blanco). |
| 3 | Tesis | 11–16 % | La idea en una frase. |
| 4 | Ejemplos en pares | 16–32 % | 2–3 pares contrastantes («puedes ser X y también Y»). Un layout por par. |
| 5 | Generalización con número | 32–39 % | «Puedes ser 100 cosas y seguir siendo tú». Reenganche visual. |
| 6 | Reformulación | 39–49 % | «Eso es ser humano: probar, equivocarse, tener gustos raros». |
| 7 | Puente a la categoría | 49–63 % | «Piensa en la comida / la música / la ropa…» + 3–4 variantes con la misma muletilla; la última es sorpresa. |
| 8 | Giro a la marca | 63–82 % | «Esa es la idea detrás de [marca]» + producto + 2–3 beneficios cortos. |
| 9 | Cierre con callback | 82–90 % | Vuelve a la palabra del gancho con la clave más grande del video. Luego, tarjeta de marca 3–4 s sin voz. |

Reglas: 2.8–3.2 palabras por segundo; frases de 3–9 palabras (una frase = una escena); una palabra clave por frase (la que carga el sentido); la marca no se nombra antes del paso 8.

## Estructura temporal tipo (40 s)

| Tiempo | Escena | Layout sugerido |
|---|---|---|
| 0.0–1.8 | Gancho, entra con iris dorado | `centrado` con paréntesis, fondo de imagen en duotono azul |
| 1.8–4.5 | Gancho (2.ª mitad) | `diagonal` |
| 4.5–6.5 | Lista | `papel` blanco con conector rojo |
| 6.5–9.0 | Tesis | `escalonado` o `diagonal` con óvalo |
| 9–16 | Pares | `media` con barrido azul → `media` con barrido rojo → `tarjeta` → `circulo` |
| 16–19 | Número | `columna` sobre papel rojo |
| 19–21 | Reformulación | `diagonal` con óvalo |
| 21–26 | Puente + variantes | `centrado` → `sticker` → `estampilla` derecha → `estampilla` izquierda (ráfaga) |
| 26–33 | Marca | `revelacion` (producto + bloque mostaza) → `media` con producto contenido |
| 33–37 | Cierre | `vhs_pop` → `diagonal` con corchetes |
| 37–40 | Tarjeta de marca | `final`, fundido 0.4 s, sólo música |

Reglas de rotación: nunca el mismo layout en dos frases seguidas, salvo `diagonal`, que hace de estribillo cada 3–5 frases. Alterna fondo oscuro y claro al menos cada 4 escenas. Las ráfagas (cambio de foto cada 4–5 cuadros) van en los listados, no en la tesis.

## Formatos: 9:16 y 16:9

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

Arriba, tres momentos del ejemplo en 16:9; abajo, los mismos momentos en 9:16. Si tu material es otro, revisa el encuadre de cada plano igual: una hoja de cuadros por formato antes de renderizar.

Se elige con `lienzo.formato` o con `--formato` (manda sobre el JSON y descarta su `w`/`h`):

```bash
python <skill>/plantillas/ensayo.py proyecto.json -o mudo.mp4 --formato 16:9
```

- **`4:3_en_9:16`** (por defecto, igual que la referencia): escenario de 1080×810 centrado en 1080×1920 con barras negras; en las barras cabe una nota chica (`barras.arriba`, p. ej. «post 3/10»). Se ve como «pantalla dentro del teléfono».
- **`9:16`** nativo: los mismos layouts se reacomodan en vertical (imagen arriba y texto abajo, círculo arriba, estampilla arriba con el conector hacia el texto).
- **`16:9`** nativo (1920×1080): los layouts horizontales a todo el cuadro (imagen a la izquierda y texto a la derecha, tarjeta al centro, estampilla con conector lateral). Los tamaños se miden contra el lado corto, así la letra es la misma que en 4:3.
- **`4:3_en_16:9`** (1920×1080): el escenario 4:3 de 1440×1080 centrado con barras a los lados; sin notas en las barras.
- **`4:3`** nativo (1440×1080) para YouTube o carrusel horizontal.

`voz_vertical` también funciona en 16:9 (subtítulo en `y_sub` 0.80 y clave gótica al centro), pero pide planos horizontales. En 9:16 nativo deja el texto fuera del 13 % superior y del 24 % inferior; en `4:3_en_9:16` el escenario ya cae dentro de la zona libre.

## Layouts (`layout` de cada escena)

| Layout | Qué hace | Parámetros propios |
|---|---|---|
| `diagonal` | Grupo 1 chico arriba-izquierda, grupo 2 abajo-derecha con la clave grande; reglas finas grises | `reglas`, `ovalo`, `corchetes` |
| `centrado` | Bloque centrado; apertura con paréntesis gigantes | `parentesis`, `tam_texto` |
| `papel` | Papel blanco o crema; grupo 1 a la izquierda, línea roja que se dibuja hasta la clave roja itálica | `fondo.tipo: papel`, `color_texto` |
| `escalonado` | (F2-03) bloque chico centrado en escalera, `{g}serif` + grotesca, crema sobre negro; la clave cicla fuentes | `paso_escalon`, `interlineado`, `clave.ciclo` |
| `media` | Imagen a media pantalla que descubre un panel inclinado de color; texto al otro lado | `panel`, `ancho_imagen`, `contener` + `color_bloque` (producto) |
| `tarjeta` | Tarjeta inclinada con respaldo de color desplazado sobre papel saturado | `giro`, `respaldo`, `intervalo` |
| `circulo` | Recorte circular con aro dorado; las fotos estroban dentro | `lado`, `intervalo` (0.13–0.17) |
| `columna` | Columna de íconos circulares que sube; número enorme abajo | `velocidad` |
| `sticker` | Recorte con borde rasgado y filo blanco; estallido rojo detrás de la clave | `giro`, `color_estallido` |
| `estampilla` | Tarjeta con borde dentado de color, ráfaga de fotos, círculo conector con línea al texto | `lado`, `color_borde`, `circulo_conector` |
| `vhs_pop` | Pantalla azul con franjas; cuadro pop-art que rota colores + círculo que estroba | `imagen_pop`, `intervalo_pop` |
| `revelacion` | Producto a la izquierda (o arriba) y bloque de color con el texto | `contener`, `color_imagen`, `color_bloque` |
| `lamina` | Ilustración o foto a pantalla completa con etiqueta y título script (ficha del producto) | `etiqueta`, `titulo` |
| `voz_vertical` | (F9-02/03) plano completo que cambia cada ~1 s, subtítulo máquina de escribir centrado, clave en gótica gigante | `fondo.intervalo`, `y_sub`, `color_clave`, `vineta` |
| `final` | Logo (PNG o texto) + eslogan con fundido | `logo`, `eslogan`, `ancho_logo` |

Entradas (`entrada`): `corte` (por defecto), `iris` (círculo dorado que abre), `barrido` (paralelogramo de color), `destello` (2 cuadros blancos, para `voz_vertical`), `fundido`, `negro`.

## Parámetros

- **Ritmo**: escena = frase de la voz (1.0–2.7 s; media 1.5 s). Ráfagas a 0.13–0.15 s por foto. Tarjeta final de 3–4.5 s.
- **Sincronía**: cada palabra aparece en el `start` de su palabra en `words.json` (la referencia mide mediana +0.01 s, ±2 cuadros). Las escenas sin `inicio`/`fin` se calculan solas: empiezan 0.08 s antes de su primera palabra (`pre_escena`) y terminan donde empieza la siguiente.
- **Tipografía** (todas OFL, en `assets/fonts/`; tamaños en fracción del lado corto del escenario):
  - texto chico y mediano → `base` (Bricolage Grotesque Bold), 0.055–0.10, mayúsculas, interlineado 0.22;
  - clave → `clave` (Barlow Condensed ExtraBold), 0.12–0.16; sobre papel `clave_it` (itálica) en rojo; número enorme → `impacto` (Anton) 0.22;
  - escalonado → `serif` / `serif_it` (Cormorant Garamond) mezclada con `base`;
  - vertical → `mono` (Courier Prime) para el subtítulo y `gotica` (UnifrakturMaguntia) para la clave.
- **Color** (hex medidos en F9-01): negro #080808, blanco #F7F8FB, amarillo clave #F5D157, rojo #D22024 (sobre papel #F8F8F8), rojo #C62017 (sobre crema #E8E0B0), rojo claro #FA4244 (sobre negro), papel azul #0848E8, papel rojo #E82828, azul VHS #1828D8, mostaza #D9A21B, aro dorado #C9A24A. Crema del escalonado #F8F8D8. Se cambian en `paleta`.
- **VHS**: scanlines cada 2.1 % del alto (`vhs.periodo`), 0.32 % de grosor, opacidad 0.16, deriva 1 px por cuadro; grano 0.02; desplazamiento horizontal de una franja en el 4 % de los cuadros (`vhs.jitter`). `sin_vhs: true` lo quita en una escena.
- **Adornos de clave**: `ovalo` (se dibuja en 0.25 s), `corchetes`, `chispa` (estrella de 4 puntas, 0.3 s, activa por defecto).

## Marcas de texto

`texto` usa ` / ` para renglón y ` | ` para pasar al grupo 2 (que cada layout pone en otro lugar). `*palabra*` = clave (puede cruzar renglones: `*ESTRE- / LLAS*`); `_palabra_` = acento (rojo itálica del mismo tamaño); `{g}palabra` = serif minúscula, `{gi}` serif itálica, `{s}` grotesca y `{c}` condensada. El texto en pantalla sigue el orden de la voz: puedes omitir palabras, no reordenarlas.

## Implementación por código

```bash
cd mi-reel/                                   # material/ + proyecto.json (copia un preset de plantillas/ejemplos/)
python <skill>/scripts/words_simulados.py proyecto.json -o words.json --ppm 190 --pausa_punto 0.5   # mientras no hay voz
python <skill>/scripts/transcribir.py voz.wav -o words.json                                        # cuando llega la voz
python <skill>/plantillas/ensayo.py proyecto.json --escala 0.5 --cuadro 12.3 -o previa.png        # revisar cuadros
python <skill>/plantillas/ensayo.py proyecto.json --marcas marcas.json                            # tiempos de escenas y claves
python <skill>/plantillas/ensayo.py proyecto.json -o mudo.mp4                                     # ~1.5 s de render por s de video en 2 núcleos
python <skill>/scripts/sonido.py marcas.json -o musica.wav --dur <dur> --revelacion <t> --cola <t_final> [--tics]
python <skill>/scripts/mezcla.py mudo.mp4 musica.wav -o final.mp4 --voz voz.wav
python <skill>/scripts/qa.py final.mp4 --cuadricula cuadricula.jpg        # --res 1440x1080 si es 4:3 nativo; 1920x1080 si es 16:9 o 4:3_en_16:9
```

Presets en `plantillas/ejemplos/`: `01_ensayo_4x3_en_9x16`, `02_ensayo_9x16_nativo`, `03_ensayo_4x3_nativo` (el mismo ensayo de prueba, 19 escenas), `04_voz_vertical` (F9-02/03), `05_escalonado_negro` (F2-03). Si falta una imagen, el motor dibuja un marcador con su nombre para que puedas maquetar antes de tener el material. Producto o logo de marcador: `scripts/producto_generico.py`. Esquema completo en [`referencias/esquema.md`](referencias/esquema.md).

Relación con `reel-texto-es-la-imagen` (F2): esta skill toma de su motor la idea del alineado con `words.json`, la maqueta fija con la frase completa y el ciclo de fuentes de la clave. Las reescribe en un motor propio y no importa ni modifica el de F2. Si sólo necesitas una frase sin voz, usa F2.

## Receta de sonido

- **Voz** al frente: cercana, conversacional, sin pausas largas (0.2–0.4 s entre frases). Si es TTS, una sola toma para todo el guion. Sin créditos de voz, `--tics` marca cada palabra con un clic suave para revisar la sincronía.
- **Cama** lo-fi a 95–105 BPM (Rhodes en séptimas, bombo suave, hi-hat, crujido de vinilo), generada por `sonido.py`. Baja sola bajo la voz (`mezcla.py --voz`: sidechain, música unos −16 dB bajo la voz). Sube +3 dB desde la revelación de la marca y queda sola en la tarjeta final.
- **Golpes**: un pop grave corto en cada palabra clave (−6 dB respecto a la cama), «whoosh» en entradas con barrido o iris y una subida de 1.6 s que remata en la revelación.
- **Mezcla final**: −14 LUFS integrados en dos pasadas, pico verdadero ≤ −1 dBTP (la referencia llega a +0.7 dBTP: no la imites), AAC 192 kbps a 48 kHz.

## Material: dónde buscarlo

No se usan fotogramas ni pósters de películas, personajes ni marcas de terceros. Los «ejemplos pop» se sustituyen por retratos de estudio y carteles de dominio público. La comida sale de bodegones de museo, los círculos de grabados y mapas celestes, y el cerebro de láminas de anatomía antiguas. Búsquedas listas, licencias y requisitos en [`referencias/busqueda-material.md`](referencias/busqueda-material.md):

```bash
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
```

## Lista de verificación final

- [ ] Cuadro 0 con texto o imagen (iris ya abriendo); gancho legible sin sonido en 3 s.
- [ ] Ninguna frase repite el layout de la anterior (salvo `diagonal`); fondo claro al menos cada 4 escenas.
- [ ] Cada palabra a ±2 cuadros de su sonido (`--marcas` + `--cuadro` en 3–4 palabras); ninguna escena arranca vacía más de 0.1 s.
- [ ] La clave de cada frase se lee a 1/3 de tamaño (prueba en `--escala 0.33`).
- [ ] Ráfagas con 5–6 fotos del mismo tipo de toma; recortes circulares con el sujeto al centro.
- [ ] La marca aparece por primera vez después del puente; tarjeta final de 3–4.5 s.
- [ ] Nada de fotogramas de cine, personajes o logotipos de terceros; créditos de cada imagen en `CREDITOS.md` del proyecto.
- [ ] `qa.py` en OK: resolución, 30 fps, −14 ±1 LUFS, pico ≤ −1 dBTP, «metadatos: ninguno».

## Errores conocidos

- La transcripción cambia nombres propios y de marca (en F9-01 confundió el nombre de la marca y el del producto). El alineador busca 4 palabras adelante e interpola, pero corrige `words.json` a mano o escribe el nombre como lo oye el modelo.
- En `words_simulados.py` cada escena cierra frase, así que la voz real suele ir más rápida en las frases largas. Vuelve a correr `--marcas` con el `words.json` real antes del render final.
- Las claves largas en `media` o `circulo` se salen del escenario: pártelas con guion (`*ESTRE- / LLAS*`) o baja `clave.tam`.
- El `escalonado` con interlineado menor de 0.08 encima los renglones cuando mezclas serif minúscula con mayúsculas.
- AIC IIIF sólo sirve 843 o 1686 px de ancho; Commons limita la tasa (HTTP 429): espera y reintenta, no lances búsquedas en paralelo.
- faster-whisper con algunas versiones de PyAV falla al abrir el .wav: `transcribir.py` decodifica con ffmpeg y le pasa un arreglo numpy.
- ffmpeg escribe la etiqueta `encoder` aun con `bitexact`: `mezcla.py` hace un remux final que la quita junto con el SEI de x264.

## Entrega sin metadatos

`mezcla.py` entrega H.264 (`-preset veryfast -crf 20`, yuv420p, 30 fps) + AAC 192k con `-map_metadata -1 -map_chapters -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact`, remux con `filter_units=remove_types=6` y `encoder=` vacío, y `+faststart`. `qa.py` debe decir «metadatos: ninguno».

## Archivos

- `plantillas/ensayo.py`: el motor. `plantillas/ejemplos/`: 5 presets y sus `words_*.json` simulados. `plantillas/busquedas_material.json`.
- `scripts/`: `words_simulados.py`, `transcribir.py`, `sonido.py`, `mezcla.py`, `qa.py`, `producto_generico.py`, `buscar_material.py`.
- `assets/fonts/` (OFL) con `assets/CREDITOS.md`.
- `referencias/`: `guion-ensayo.md`, `esquema.md`, `busqueda-material.md`, `mapa-referencias.md`.
