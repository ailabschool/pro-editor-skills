---
name: texto-hecho-de-codigo
description: "Úsala para que una palabra o frase nazca de símbolos de código en un video editado por código con Pro Editor: lluvia que se congela en una palabra gigante, letra rellena de símbolos vivos que se vuelve sólida, frase que se descifra al ritmo de la voz, palabra que se desarma y se vuelve otra, consola que se teclea y remata en grande, persona o toma hecha de código dentro, delante o detrás de la letra, y transición entre planos por código; en verde, naranja, blanco o el color que pidas, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Texto hecho de código

La letra no aparece: se forma. Los mismos símbolos que llueven, vuelan o cubren a una persona son los que arman la palabra. Es un plugin del motor (`kit/fx/co_texto_codigo.py`), así que cada pieza se pone en cualquier plano de cualquier EDL.

```json
{"src": "black", "dur": 60, "gfx": [{"type": "co_lluvia", "texto": "TE QUIERO", "texto_v": ["TE", "QUIERO"],
  "color": "naranja", "color_lluvia": "verde", "cuaja": 10, "dur_cuaja": 20, "solido": 36}]}
```

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con sonido**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/texto-hecho-de-codigo.mp4) (17 s). El motor entrega el video sin audio; el de la muestra lo pone `scripts/examples/texto_codigo/hacer_sonido.py` con sonidos CC0 y síntesis.

## Antes de usarla: para que te salga igual

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH. Las fuentes vienen en `scripts/kit/fonts`.
2. **Material del ejemplo**: viene completo; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/texto_codigo`. Debe terminar en «Todo listo».
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 8 --escala .5` y compárala con `formatos.jpg`.

## Qué pieza usar

| Quieres | Pieza | Dónde va | Claves propias |
|---|---|---|---|
| Lluvia que cae y se congela en una palabra gigante | `co_lluvia` | `gfx` | `cuaja` 10 (cuadro en que empieza), `dur_cuaja` 20, `solido`, `sale` (cuadro en que se desmorona), `lluvia` 1, `densidad` 1 |
| Palabra de símbolos vivos que se vuelve sólida | `co_viva` | `gfx` | `entra` ruido · onda · lluvia · ya, `dur_entra` 9, `solido`, `modo` barrido · centro · golpe |
| Frase que se descifra con la voz | `co_descifra` | `gfx` | `voz` {`archivo`, `de`, `a`} en segundos, o `texto` + `tiempos` en cuadros; `clave` (palabras que van en `color_clave`), `cuerpo` .104, `alinea` centro · izq, `cursor` |
| Una palabra se desarma y se vuelve otra | `co_vuelve` | `gfx` | `pasos` [{`texto`, `en`, `color`, `fuente`…}], `dur_cambio` 16, `caos` 1, `signos` |
| Consola con cursor que remata en palabra gigante | `co_consola` | `gfx` | `lineas` [[`$` orden · `>` salida · `!` aviso, texto, cuadro]], `cps` 26, `titulo`, `remate` {`texto`, `en`, `dur`, `color`} |
| Persona o toma hecha de código, con la palabra | `co_persona` | `post` | `modo` dentro · delante · detras, `mate`, `resuelve` (cuadro en que se vuelve video), `celda` 9, `en`, `color_texto`, `fondo`, `funde` |
| Pasar de un plano a otro por código | `co_cortina` | `tin`, 12–18 cuadros | `forma` lluvia · centro · ruido · palabra, `cola` .34, `celda` 15 |

**De la palabra gigante** (todas): `texto` (o una lista: un renglón por elemento), `fuente` `anton` · `mono` · `sans` · `pixel`, `ancho` y `alto` máximos en fracción del cuadro, `x`, `y`, `sep`, `salto` 1.3 (cuánto más alto puede ser un renglón corto), `color`, `halo` 1, `lineas` .11, `celda` 13 (tamaño del símbolo), `signos` (por ejemplo `"01"`), `velo` 0–1 (cuánto se oscurece lo de atrás), `acerca` [1, 1.06], `seed`.

**Color**: `verde`, `naranja`, `blanco`, `cian`, `rojo` o `"#rrggbb"`. En `co_persona` y `co_cortina` también `"toma"`: cada símbolo lleva el color de la imagen que tiene debajo.

**Vertical**: cualquier clave con `_v` manda en 9:16 (`"texto_v"`, `"ancho_v"`, `"y_v"`). El mismo plano sirve en los dos formatos.

En la consola, lo que no cabe baja de renglón; usa un espacio duro (`\u00a0`) para no separar dos palabras.

**Tiempos**: en cuadros desde que entra el plano. Solo `voz` va en segundos, los de tu `palabras.json` (`[{"w", "s", "e"}]`, skill `voz-a-palabras-json`); `de` es el segundo de la voz en que empieza el plano.

## Reglas
1. **La palabra manda.** Una o dos palabras por plano. Si la frase es larga, es `co_descifra`, no letra gigante.
2. **Que se alcance a leer sólida**: de `solido` al corte, 14 cuadros o más. Mientras son símbolos se adivina; la lectura llega al final.
3. **Verde es la máquina, naranja lo que importa, blanco lo humano.** Si todo es verde, no hay remate.
4. **El símbolo tiene que verse como símbolo**: `celda` de 12 a 16 en letra gigante. Debajo de 10 se vuelve textura; arriba de 20 se pierden los huecos de la A y la R.
5. **`signos` con sentido.** Si dices bits, que sean ceros y unos, y que sean los de esa palabra: el ejemplo los calcula.
6. **La toma de `co_persona` pide una cara o una silueta con contraste** y ocupar buena parte del cuadro.
7. **En vertical, una toma 4:3 recorta mucho a la persona**: baja la cámara a `s` .74, súbela o bájala con `y`, y apaga la orilla con `funde`. Deja la letra en la parte negra.
8. **Detrás de la persona** pide `mate`: un video en blanco y negro con el mismo encuadre (`preparar-material-propio`). Deja aire en el texto (`"TÚ       SÍ"`) para que la cabeza no tape la palabra.
9. **Dos cortinas de código como mucho seguidas**, y con distinta `forma`. Entre medio, un corte seco.
10. **Calla el sonido una vez.** En la muestra, «SIN VOZ» se queda en silencio.

`co_cortina` recibe los dos planos ya con su letra y sus efectos. Para que otra transición de plugin haga lo mismo, ponle `"capas": true` en `tin`.

## Con qué embona
- **Antes**: `modo-terminal-y-monitores` (alguien escribe) o `pantalla-analogica-tubo-vhs-codigo` (la pantalla se enciende). **Después**: un plano limpio y claro, para que se note la salida del código.
- La frase con `co_descifra` puede ir sobre tomas de `montaje-cabeza-parlante-cortes` o `glitch-onirico-terminal`.
- `ea_codigo` y `ea_matriz` siguen en `pantalla-analogica-tubo-vhs-codigo` para el efecto simple; aquí la letra y la toma trabajan juntas.

## Cómo usarla
1. Escribe qué palabra se queda al final. Todo lo demás la prepara.
2. Copia el plano que más se parezca de `scripts/examples/texto_codigo/build_edl.py` (`--formato 16:9` o `9:16`; sin la opción, los dos).
3. Hoja de cuadros en los dos formatos y luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. Sonido: teclas al escribir, un barrido corto mientras vuelan los símbolos y un golpe en `solido`. `hacer_sonido.py` es la plantilla.

Para usarla con otra skill del kit copia `co_texto_codigo.py` y `ea_analogico.py` a su `scripts/kit/fx/`, las fuentes `ce/`, `gt/`, `pv/`, `ea/` y `Inter-var.ttf` a su `scripts/kit/fonts/`, y el `proedit.py` de aquí. Con un `proedit.py` anterior todo funciona, salvo que la cortina no se lleva la letra del plano que sale.

## Errores comunes
| Se ve | Pasa | Arreglo |
|---|---|---|
| La palabra queda chica en vertical | Un solo renglón largo | `texto_v` con dos renglones |
| No se lee mientras son símbolos | `celda` grande o fondo claro | `celda` 12–13 y sube `velo` |
| La letra se siente pegada encima | El plano de atrás compite | `velo` .6 o más, o `co_persona` con `fondo` .3 |
| La frase va tarde contra la voz | `de` no coincide con el corte | `de` = segundo de la voz en que entra ese plano |
| Orilla clara alrededor de la persona | El mate trae fondo | Sube `orilla` (7 → 11) |

**Nivel de paridad**: look propio hecho con código; no reproduce un reel medido.

## Formatos: 16:9 y 9:16
`python3 build_edl.py` escribe `edl.json` y `edl_916.json`. Todas las piezas componen en los dos: en horizontal la palabra va en un renglón y la persona a un lado; en vertical, en dos o tres renglones y con la persona arriba o abajo de la letra.
