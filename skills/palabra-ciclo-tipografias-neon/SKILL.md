---
name: palabra-ciclo-tipografias-neon
description: "Úsala para que una palabra encendida, al centro de un fondo negro con retícula de puntos o sobre una toma oscura, se pruebe tipografías cada 2 o 3 cuadros (gótica, pixel, condensada, serif, mono…), entre en bloques pixelados que se afinan, lleve debajo un renglón de guiones que termina en clave Morse, dé golpes en negativo con candado de destellos y remate con la frase chica arriba y una palabra gigante; sirve para palabra sola, frase que se acumula, cifra que rueda y nombre propio letra por letra, al ritmo de la voz o por cuadros, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Palabra que cicla tipografías, en neón

Una palabra se enciende al centro, prueba varias caras y cae el remate en grande. Dura de uno a tres segundos y se usa para presentar un nombre, una cifra o la palabra que sostiene el video. Es un plugin (`kit/fx/ci_ciclo_neon.py`): se pone como gráfico en cualquier plano de cualquier EDL.

```json
{"src": "black", "dur": 66, "gfx": [{"type": "ci_ciclo", "palabras": [["5", 0], ["letras", 13]], "rueda": 1, "acumula": 1,
  "guiones": "morse", "remate": {"texto": "LUCÍA", "en": 31}}]}
```

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con sonido**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/palabra-ciclo-tipografias-neon.mp4) (14 s, con destellos). El motor entrega el video sin audio; el de la muestra lo pone `scripts/examples/ciclo_neon/hacer_sonido.py` con sonidos CC0 y síntesis.

## Aviso: destellos y fotosensibilidad

El negativo de cuadro completo es un destello y puede hacer daño a personas con epilepsia fotosensible.

- **Candado**: el plugin cuenta los negativos de todo el video, junto con los acentos `white` e `invert` del motor, y quita los que pasen de **3 en cualquier segundo**. Avisa en la terminal cuántos quitó. Ese tope no se puede subir.
- **Bajarlos**: `"negativos": 1` en la raíz del EDL permite uno por segundo en todo el video.
- **Apagarlos**: `"negativos": 0` en la raíz, o `"negativo": false` en un gráfico. El gesto funciona igual sin ellos.
- **Compruébalo siempre** en el MP4: `python3 scripts/kit/destellos.py final.mp4`. El candado no ve los cortes entre una toma clara y una oscura; esa revisión sí. No sustituye a un análisis certificado.
- Si dejas negativos, avísalo en la descripción del video.

## Antes de usarla: para que te salga igual

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH. Las fuentes vienen en `scripts/kit/fonts`.
2. **Material del ejemplo**: viene completo; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/ciclo_neon`. Debe terminar en «Todo listo».
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 3 --escala .5`. Con `--every 3` ves cada tipografía.

## ¿Esta o una de sus parecidas?

| Skill | Qué cambia | Cuándo |
|---|---|---|
| **`palabra-ciclo-tipografias-neon`** | Una palabra **grande y sola** al centro, encendida, con pixelado, guiones, negativo y remate gigante | Presentar un nombre o una cifra; gancho de 1 a 3 s |
| `subtitulo-palabra-cambia-tipografia` | Una palabra **dentro del subtítulo** cambia de letra y las demás siguen quietas | Subtitular un video completo con voz |
| `frase-apilada-tipografias` | Un **bloque de frase** se apila sobre fondo liso y solo la última palabra cicla, sin prisa | Un reel que es solo una frase |

## El gráfico `ci_ciclo`

| Parte | Claves |
|---|---|
| Qué dice | `palabras` [[palabra, cuadro]…], o `texto` + `tiempos`, o `voz` {`archivo`: palabras.json, `de`, `a`} en segundos |
| Ciclo | `fuentes` (lista), `cada` 3 cuadros, `dura` 15 cuadros, `queda` (en cuál se detiene; si no, la primera) |
| Pixelado | `pixela` [34, 18]: tamaño del bloque en cada cuadro de entrada; con más valores tarda más en afinarse. `pixela_sale` 1 la rompe igual al irse |
| Guiones | `guiones` `baila` · `morse` (baila y se queda en la clave real de la palabra) · `false`; `color_guiones` |
| Negativo | `negativo` `auto` (al entrar y en el remate) · [cuadros] · `false`; `dur_negativo` 1 (máx. 3) |
| Remate | `remate` {`texto`, `en`, `color`, `fuente`, `ancho`, `alto`, `x`, `y`}; `frase` 0 quita el renglón de arriba |
| Acomodo | `ancho`, `alto`, `x`, `y`, `y_frase`, `cuerpo` .115, `color` |
| Fondo | `velo` 1 (0.3 deja ver la toma), `reticula` 1, `acerca` [1, 1.04] |

**Variantes**: `acumula` 1 (lo ya dicho sube a un renglón chico) · `rueda` 1 (los números giran y se detienen de izquierda a derecha) · `por_letra` 1 (cada letra con su tipografía; se asientan una por una) · `rotulo` (renglón chico fijo que da contexto).

**Tipografías**: `gotica`, `pixel`, `condensada`, `serif`, `mono`, `bloque`, `arcade`, `ancha`, `sans`, `fina`, `garamond`, `tiza`, `mano`, `comic`, `retro`, `capital`. Si a una le falta una letra de tu palabra (eñe, acento, signo), se la salta sola.

**También**: `ci_negativo` en `post` ({`en`: [cuadros], `dur`}) da solo el golpe en negativo a cualquier plano, con el mismo candado; `ci_reticula` en `gfx` pone solo el fondo de puntos.

Las claves con `_v` mandan en vertical (`"ancho_v"`, `"y_v"`). Los tiempos son cuadros desde que entra el plano; solo `voz` va en segundos.

## Reglas
1. **Que el cambio diga algo.** En el ejemplo cada letra es la voz de alguien: cursiva para la mamá, gis para la escuela, mono para el banco. Si cambia solo por cambiar, bastan tres tipografías.
2. **Vecinas distintas**: gruesa junto a fina, limpia junto a rota. Nunca dos sans seguidas.
3. **3 cuadros por tipografía** se alcanzan a ver; 2 es prisa; 1 es ruido.
4. **Se detiene antes de irse**: 6 cuadros quieta como mínimo, y 18 o más para el remate.
5. **Una palabra corta, de 2 a 8 letras.** Más larga queda chica en vertical.
6. **Un negativo en la entrada y otro en el remate.** Con más, el golpe se gasta.
7. **Un color para el remate** y blanco para lo demás. Los guiones van siempre chicos.
8. **Sobre una toma, no tapes la cara**: `x`, `y` y sus versiones `_v`, con `velo` de .3 a .5.

## Con qué embona
- **Antes**: una toma con movimiento, cortada en seco. **Después**: un plano tranquilo de un segundo, sin letra grande.
- `texto-hecho-de-codigo` y `modo-terminal-y-monitores` comparten el negro y el brillo. `hud-y-diagramas-sobre-la-toma` sirve para seguir con datos.
- No la pongas junto a `glitch-onirico-terminal` ni a `transiciones-de-impacto`: suman destellos.

## Cómo usarla
1. Decide la palabra del remate y la frase corta que la presenta (una a tres palabras).
2. Copia el plano que más se parezca de `scripts/examples/ciclo_neon/build_edl.py` (`--formato 16:9` o `9:16`; sin la opción, los dos).
3. Hoja de cuadros en los dos formatos, render con `python3 scripts/kit/proedit.py edl.json salida.mp4` y revisión con `destellos.py`.
4. Sonido: un clic por tipografía, un obturador en cada negativo y un golpe grave en el remate. `hacer_sonido.py` es la plantilla.

Para usarla con otra skill del kit copia `ci_ciclo_neon.py`, `co_texto_codigo.py` y `ea_analogico.py` a su `scripts/kit/fx/`, y la carpeta `scripts/kit/fonts` completa.

## Errores comunes
| Se ve | Pasa | Arreglo |
|---|---|---|
| Un negativo no sale | Lo quitó el candado | Sepáralos: no más de 3 por segundo en todo el video |
| La palabra salta de tamaño | `alto` limita unas letras y `ancho` otras | Baja `ancho` o sube `alto` |
| El subtítulo desaparece un cuadro | El subtítulo del motor es blanco y se dibuja encima del negativo | Quita el subtítulo en ese plano |
| Los guiones no son Morse | La palabra no tiene letras ni números | Usa `baila` |

**Nivel de paridad**: look propio hecho con código; no reproduce un reel medido.

## Formatos: 16:9 y 9:16
`python3 build_edl.py` escribe `edl.json` y `edl_916.json`. En horizontal la palabra va a un lado de la persona; en vertical, debajo de la cara y arriba de la interfaz de la app.
