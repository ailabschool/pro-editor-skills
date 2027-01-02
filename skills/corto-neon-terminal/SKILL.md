---
name: corto-neon-terminal
description: "Úsala para convertir una voz y su palabras.json en un corto terminado con edición neón y de terminal: persona recortada con contorno de color y palabra gigante detrás, letra que se arma con la voz en tipografías mezcladas, cifras que cuentan, letrero de neón que se traza, ráfagas de planos, muro de monitores, consola, cierre con llamado, música baja y un efecto por gesto; en 9:16 o 16:9. Marca, colores, textos y material son tuyos. Necesita Python (OpenCV, Pillow, NumPy, cairocffi), gcc y ffmpeg; trae ejemplo reproducible."
---

# Corto neón con terminal, de la voz al MP4

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (`rompe` congela la palabra sin tacharla). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Negro con retícula casi invisible, letra que emite luz y algo nuevo cada segundo. Tú das la voz, sus palabras con tiempos y un guion de escenas de unas 40 líneas; el motor pone cortes, subtítulo, efectos, música, mezcla y cierre.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con sonido**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/corto-neon-terminal.mp4) (720p). La voz es sintética.

```python
import sys; sys.path.insert(0, "scripts/kit/terminal")
from corto import *
v = Corto("mi_corto", voz="voz.wav", palabras="palabras.json", lib="mis_clips", golpe="veintiún")
v.recorta(0, "veintiún", [(0, "persona", .9)], [("CONTRASEÑA", "contraseña")])
v.cifra("veintiún", "Ocho letras", 0, 21, pie="SEGUNDOS", t_pie="segundos", clip=("focos", 1., "ambar", .6))
v.cierre("¿Ya cambiaste", "Sígueme", [("s", "¿Ya cambiaste"), ("N", "la tuya?")])
v.main()
```

**Donde va un tiempo cabe una frase**: la escena entra justo cuando la voz la dice. Si la voz no la dice, avisa y se detiene.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso.

1. **Instala**: `pip install opencv-python numpy pillow cairocffi`, más **ffmpeg** y **gcc**. `mediapipe` solo si vas a recortar personas de un clip sin silueta; `faster-whisper` solo para sacar los tiempos de la voz.
2. **Corre el ejemplo**: `python3 scripts/examples/corto_neon/demo.py hoja hoja.jpg` y compáralo con `formatos.jpg`. La primera vez calcula los planos propios y tarda unos minutos; después usa la caché.
3. **Tu voz**: `python3 scripts/kit/palabras.py voz.wav -o palabras.json --guion guion.txt`.
4. **Tu marca**: copia `marca.json` junto a tu guion de escenas y cámbialo.
5. **Revisa antes de renderizar**, en este orden: `edl`, `hoja`, `finales`. Al final, sin argumento.

| Comando (`python3 mi_corto.py …`) | Qué da |
|---|---|
| `edl` | Lista de planos y duración; no dibuja nada |
| `hoja h.jpg 12` | Todo el video en una hoja, un cuadro de cada 12 |
| `finales f.jpg` | El **último** cuadro de cada escena de letra: ahí se ve si algo se salió |
| `cuadros c.jpg 1.2 3.4` | Segundos sueltos |
| `audio` | Rehace solo el sonido |
| *(nada)* | `mi_corto/mi_corto.mp4`, a −14 LUFS |
| `16:9` antes de cualquiera | Lo mismo en horizontal, en `mi_corto_169/` |

## marca.json
`marca`, `cuenta`, `acento` (el color de contorno, cifras y botón), `luz` (la letra), `gris`, `campo` (lo que se escribe en el comentario), `sigue`, `seguir` [antes, después], `firma` (renglón chico final). El verde de consola y monitores es fijo.

## Escenas
`t` y `fin`: frase o segundo de la pieza. Los tiempos de adentro: frase, o segundos desde que empieza la escena.

| Escena | Para qué | Claves |
|---|---|---|
| `recorta(t, fin, segs, palabras, filas)` | Gancho: persona delante de la palabra | `segs=[(t, clip, segundo[, escala, dx, dy])]`, dos personas se turnan · `palabras=[(TEXTO, t[, y, fuente, alto, color])]` · `borra=t` la persona desaparece |
| `bloque(t, fin, filas, clip)` | Frase en tipografías mezcladas | `("s", "frase dicha")` o `("A", "TEXTO", t)`; una lista adentro mezcla letras en un renglón |
| `cifra(t, fin, a, b, pie)` | Número que cuenta | `d` segundos que tarda · `t_pie` · `nota=("supuesto…", t)` · `pre`, `suf` |
| `neon(t, fin, ["90", "AÑOS"])` | El dato que se queda | Se traza, falla dos veces y prende |
| `casillas(t, fin, "clave")` | Algo que se teclea | `tapa=t` lo vuelve puntos |
| `combinaciones(t, fin, "208", "MIL MILLONES")` | Cantidad que no cabe en la cabeza | `letras`, `largo` |
| `ciclo(t, fin, "No la hagas", "RARA", t)` | Una palabra inquieta | `rompe=t` la congela (sin raya) |
| `estira(t, fin, "Hazla", "LARGA", t)` | Una palabra que crece | A lo alto en 9:16, a lo ancho en 16:9 |
| `clip(t, toma, segundo, look)` | Toma con subtítulo | `alt=[(toma, segundo, look)]` la alterna cada `paso` cuadros |
| `rafaga(t, fin, [tomas])` · `relampago(t, [tomas])` | Velocidad; antes de un golpe | `paso` en cuadros, `looks` |
| `cierre(pregunta, sigue, filas)` | Pregunta, sígueme y firma | `clip` de fondo, `etiqueta` |

También funcionan las de `modo-terminal-y-monitores` (`consola`, `muro`, `tele`, `dialogo`, `alertas`…) y las láminas de `laminas-tecnicas-y-planos-propios` con `v.escena(...)`.

- **Letras de `bloque` y `cierre`**: `s` sans · `S` serif cursiva · `T` serif de acento · `A` condensada gigante · `N` gigante de acento · `V X R I` gigante verde, roja, rosa, cian · `C D` condensada que sube · `W` ancha · `P L Q` pixel · `M` mono · `G` gótica · `F` redonda rosa.
- **`filas`**: `[("frase dicha", alto 0 a 1, tamaño, "palabras en acento")]`.
- **Tomas**: nombre de archivo dentro de `lib`, ruta, o número de un plano propio (900001…). Fondo de letra: `(toma, segundo, tono, ganancia)` con tono `teal`, `ambar`, `rojo`, `verde`, `violeta`, `gris`, `azul` o `rosa`.
- **Transiciones** (`tin=`): `losetas` · `bloques` · `latigo` · `quemado` · `fuga` · `iris` · `persiana` · `radial` · `tapa` · `temblor` · `rasgado` · `glitch` · `destello` · `canal` · `apaga` · `cinta` · `matriz`.

## Recorte de persona
Si junto a `toma.mp4` hay `toma_matte.mp4` (silueta blanca sobre negro), se usa esa. Si no, la calcula MediaPipe y baja su modelo una vez. La persona debe verse de la cintura para arriba, con la cabeza completa.

## Sonido
- Cada gesto suena a lo que es: teclas al teclear, trazo y zumbido en el neón, papel al rasgar. Tope de 7 por segundo.
- `golpe="frase"`: ahí entra la música completa. `v.sec("frase", "tension")` cambia de sección: `gancho`, `lleno`, `medio`, `tension`, `silencio`, `cierre`.
- La base musical se sintetiza (nadie la puede reclamar). `musica="mi_pista.mp3"` usa la tuya, `musica=None` la quita.
- Al terminar imprime cuánto queda la voz por encima. Busca **12 dB o más** sobre la música y **6 o más** sobre los efectos.

## Reglas
1. **Segundo 0**: ya hay persona y palabra gigante formada. Tiempo negativo en la primera palabra (`-.2`) para que el primer cuadro sirva de portada.
2. La persona tapa menos de un tercio de la palabra.
3. **Nada pasa de 2 segundos sin cambiar.** Mediana de los planos entre 18 y 30 cuadros.
4. No más de tres escenas negras seguidas: entre ellas, ráfaga, monitores o toma.
5. Ninguna toma se repite; el motor lo impide.
6. Un solo color de acento; los demás, para una palabra cada uno.
7. Lo supuesto se dice en pantalla (`nota=` o un renglón `#` en la consola).
8. Destellos: el motor no deja dos acentos a menos de 2 s, pero `recorta`, `cifra` y `neon` traen el suyo. Compruébalo con `python3 scripts/kit/destellos.py mi_corto/mi_corto.mp4`.

| Si pasa esto | Haz esto |
|---|---|
| «la voz no dice…» | Copia la frase como está en `palabras.json`; los números van con letra |
| Un renglón choca con la cifra | Baja su alto (`.655` en 9:16, `.80` en 16:9) |
| La cabeza no toca la palabra | Sube la escala del segmento o baja la `y` de la palabra |
| Una frase corta deja vacío | Junta dos frases en una escena o mete `rafaga` antes |
| El subtítulo tapa una cara | `Corto(..., subtitulo=.70)` |
| Cambiaste una escena y no se ve | Borra `.cache/terminal/cine` |

## Formatos: 9:16 y 16:9
El mismo guion sirve para los dos, y cada escena compone distinto: en horizontal la persona va a la derecha con la palabra cruzando todo el ancho, las casillas en una fila, la pregunta a la izquierda y el comentario a la derecha. Usa `V` (verdadero en vertical) para lo que quieras cambiar: `cols=2 if V else 4`. De las escenas heredadas, en 16:9 se probaron `consola` y `muro`; `tele`, `dialogo`, `podio`, `casete` y las láminas están compuestas para vertical.

**Una cuenta completa hecha con esta skill**: [flujo, montajes y plantilla de Erick Artificial](https://github.com/ailabschool/pro-editor-skills/tree/main/docs/erick-artificial).

**Nivel de paridad**: estilo propio; no reproduce un reel medido.
