---
name: hud-y-diagramas-sobre-la-toma
description: "Úsala para poner datos encima de una toma filmada en un video editado por código con Pro Editor: cajas que siguen el balón o a la persona con su coordenada y su estela, puntos rastreados, geometría y cotas que se trazan sobre la imagen, círculo y palabra a mano con lápiz de luz sobre umbral, cifra que cuenta con su fuente, recuadro con un segundo video y ráfaga de titulares; sirve con cualquier skill del kit, en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# HUD y diagramas sobre la toma

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (`hd_neon` solo conserva `texto`). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Skill general: 7 gráficos, 1 escena y 2 efectos para que una toma con acción se pueda **leer**: qué mirar, cuánto mide, qué pasó. Trazo de dos píxeles, letra chica sin placas y un solo color de acento.

```json
{"src": "src/red.mp4", "dur": 46, "in": 0.22, "speed": 0.52, "post": [{"type": "hd_tono", "pre": true, "verde": 0.52}],
 "gfx": [{"type": "hd_vigilancia", "start": 0, "pistas": [{"claves": [[0.26, 0.146, 0.47, 0.016, 0.03], [0.64, 0.222, 0.07, 0.062, 0.115]], "nombre": "BALÓN", "estela": 0.5}]}]}
```

El ejemplo explica por qué el portero casi siempre se lanza en un penal, aunque le convenga quedarse (21 s). Cada dato sale cuando la frase lo pide:

| Segundo | Se ve | Frase en pantalla |
|---|---|---|
| 0.0 | caja y guías sobre el balón (`hd_vigilancia`) | Once metros. Un penal. |
| 1.8 | cinco puntos rastreados en la carrera (`hd_rastreo`) | Él ya decidió a dónde. |
| 3.5 | el balón con su estela y el portero en su caja | El portero no se lanza. |
| 5.4 | golpe de umbral, círculo y palabra a mano (`hd_umbral`, `hd_neon`) | gol |
| 6.1 | once titulares, 3 cuadros cada uno (`hd_titulares`) | ¿Por qué no se *lanzó?* |
| 7.5 | cifra que cuenta, con su fuente (`hd_cintillo`) | 94 % de las veces, el portero sí se lanza. |
| 10.0 | el ángulo sale del balón, a escala (`hd_diagrama`) | Tiene que elegir *antes de ver* a dónde va. |
| 12.8 | la portería de frente, en tres zonas (`hd_diagrama`) | Si se lanza, ataja uno de cada siete. / Si se queda, *uno de cada tres.* |
| 16.2 | la jugada otra vez, con el otro ángulo en un recuadro (`hd_testigo`) | Quedarse quieto era lo mejor. |
| 18.3 | él, de espaldas, sin nada encima | Pero un gol duele más *si no te moviste.* |

Tiempos del 16:9; el 9:16 va 4 cuadros más largo. Las cifras son de un estudio de 2007, citado en `CREDITS.md`. Las demás formas y tramas están en `edl_catalogo_169.json` y `edl_catalogo_916.json`.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/hud_diagramas`. Son 5 cortes de Mixkit: se pueden usar dentro de un video, pero no redistribuir sueltos, por eso no vienen en el paquete.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/hud_diagramas`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | Corre el paso 2, o pon tu archivo con ese nombre (la ruta es relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La caja se despega de lo que sigue | Las `claves` se midieron en otro corte o en otra velocidad | Mide otra vez el centro y el tamaño en el clip ya cortado: el segundo es el de la toma, no el del plano |

## Con qué medidas se ve bien
- **Trazo**: 0.16 a 0.18 % del lado corto (2 px a 1080). El lápiz de luz, 0.48 %.
- **Letra**: datos y coordenadas 2.1 a 2.6 % (2.5 a 3 % en vertical), frase 3.8 % (4.7 %), cifra 8.8 % (10.5 %). Es la altura de la mayúscula sobre el lado corto.
- **Un solo acento** (`#ff6a2b`), y solo en lo que hay que mirar. Lo demás, hueso `#e9e6dc`.
- **La toma se prepara primero** con `hd_tono`: en el ejemplo el pasto se queda con 52 % de su color y 74 % de su luz. Así la línea fina se lee sin contorno ni placa.
- **Pocos puntos**: 5 como máximo en `hd_rastreo`; una o dos cajas en `hd_vigilancia`.
- **Duraciones a 24 cuadros por segundo**: caja 40 a 46, umbral 16, titulares 33, cifra 60, diagrama 68 a 82 (el último trazo entra al menos 1 s antes del corte).

## Qué lo echa a perder
- HUD de adorno: si la caja no sigue nada o el número no dice nada, quítalo.
- Verde fosforescente, placas negras, marcos, alertas rojas, marcatextos amarillo. La versión anterior de este ejemplo fallaba por eso.
- Una cifra sin fuente, o un dibujo «a escala» que no lo está.
- Texto sobre el balón, la cal o la red clara. Muévelo a la sombra o usa `franja` en `hd_frase`.
- Dato en todos los planos. El último del ejemplo va limpio, y por eso pega.

## Gráficos (`"type"` en `gfx`)
| Gráfico | Qué se ve | Úsalo para | Claves |
|---|---|---|---|
| `hd_vigilancia` | Esquinas finas que siguen algo, guías a la orilla, nombre, dato y estela | Señalar quién o qué | `pistas` [{`claves`, `nombre`, `dato`, `estela`, `principal`, `guias`, `arriba`}] o `auto` / `puntos` |
| `hd_rastreo` | Puntos unidos por líneas, con coordenadas | Análisis, cálculo | `auto`, `separa`, `traza`, `recortes` (0 = sin losetas en negativo) |
| `hd_diagrama` | Líneas, arcos, zonas, cotas y textos que se trazan en orden | Medidas, ángulos, comparaciones | `trazos`, `sobre` (`"toma"` pega el dibujo a la imagen) o `figuras` |
| `hd_neon` | Trazo a mano con lápiz de luz que hierve | Un golpe | `forma` (`marco`, `subrayado`, `flecha`, `circulo`, `tache`, `corona`, `texto`), `texto`, `espejo` |
| `hd_cintillo` | Línea que se abre, fuente en chico y cifra que cuenta | Un dato con su origen | `cifra`, `sufijo`, `texto`, `seccion`, `fecha` |
| `hd_testigo` | Segundo video que se abre desde una línea | Otro ángulo, mientras tanto | `src`, `in`, `velocidad`, `foco`, `x`, `y`, `ancho`, `rotulo` |
| `hd_frase` | Frase chica, palabra por palabra | La voz | `texto`, `x`, `y`, `an`, `tiempos`, `franja` |

**Escena**: `{"scene": "hd_titulares", "titulares": […], "cada": 3, "sub": "pregunta", "medios": […], "fotos": […]}`. Inventa los nombres de los periódicos: nunca uses uno real.

**Efectos** (`"post"`, con `"pre": true` para que corran antes de los gráficos): `hd_tono` (`verde`, `azul`, `rojo`: cuánto color les queda; `luz_verde`…, `luz`, `desenfoque`, `centro`) y `hd_umbral` (`trama`: `grano`, `lineas`, `puntos`, `plana`; `umbral`, `luz`).

**Trazos de `hd_diagrama`**: `{"linea": [[x, y], …]}`, `{"arco": [x, y, radio, de, a]}` en grados, `{"zona": [[x, y], …]}`, `{"punto": [x, y]}` y `{"texto": "…", "en": [x, y]}`. En cada uno: `en_cuadro`, `dura`, `acento`, `tenue`, `guiones`, `topes`, `cota` y `lado`. `figuras` conserva `circulo`, `ejes`, `triangulo`, `angulo`, `espiral` y `formula`.

**Cómo medir una pista**: corta el clip, saca un cuadro cada 0.04 a 0.4 s según qué tan rápido va, y anota `[segundo, centro x, centro y, ancho, alto]` en fracción de la toma. La cámara y la velocidad del plano ya se descuentan solas.

## Para afinar

| Pieza | Parámetros para afinarla |
|---|---|
| Todos | `color`, `acento`, `alto`, `trazo` |
| `hd_vigilancia` | `caja` (tamaño con `auto` o `puntos`), `sigue`, `entra` y `dura` por pista |
| `hd_diagrama` | `cada`, `inicio`, `fuente`, `alto` por texto, `luz` por zona |
| `hd_neon` | `traza`, `grosor`, `brillo`, `apaga`, `hierve`, `quema` |
| `hd_cintillo` | `y`, `cuenta`, `decimales`, `alto_cifra`, `velo` |
| `hd_testigo` | `esquina`, `aspecto`, `zoom`, `look`, `tono` |
| `hd_titulares` | `alto` [de, a], `alto_sub`, `sub_y`, `resalta`, `acento`, `fecha`, `desfase` |

## Reglas
- Un dato por plano, y el dato dice lo mismo que la frase.
- Toda cifra real lleva su fuente en pantalla o en la descripción.
- El umbral y los titulares cambian rápido: uno solo por pieza y nunca seguidos de otro destello.
- A una persona real no la acuses ni le pongas palabras: la caja dice «portero», no su nombre.

## Con qué embona
- **Antes**: la toma limpia, medio segundo. **Después**: otra vez la toma, o una cara.
- `hd_vigilancia` y `hd_rastreo` van con estilos de película y documental; `hd_titulares`, con los de papel; `hd_neon`, con siluetas y alto contraste.
- Si el dato es lo importante y no la toma, usa `piezas-de-datos`.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto y cada plano tiene su encuadre: en vertical el balón y el portero no caben juntos, así que el vuelo se parte en dos planos; el recuadro baja y el ángulo se abre. `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/hud-y-diagramas-sobre-la-toma.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Cómo usarla
1. Arma tu EDL con la skill de estilo que toque (o empieza de `scripts/examples/hud_diagramas/build_edl.py`). **Para combinarla con otra skill del kit**, copia `scripts/kit/fx/hd_hud_diagramas.py` a la carpeta `scripts/kit/fx/` de esa skill, y a su `scripts/kit/fonts/` las fuentes que falten: el motor carga solo los plugins que encuentra ahí. En el repo completo ya están juntos.
2. Copia del ejemplo solo la entrada que necesitas y cambia textos, clips, `foco` y tiempos.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. Sonido con `diseno-sonoro-por-cortes` y revisión con `revision-y-exportacion-final`.

## Qué cambió en esta versión
- De ocho técnicas sueltas a una jugada contada de principio a fin.
- Nuevos: `pistas` con estela, `trazos` libres, `hd_tono`, `hd_frase` y la trama `grano`. Rehechos: `hd_vigilancia`, `hd_rastreo`, `hd_diagrama`, `hd_cintillo` y `hd_testigo`.
- Se quitaron `rotulo` y `alerta` de `hd_vigilancia` y `negativos` de `hd_rastreo`. En `hd_diagrama`, `fondo` lo reemplaza `hd_tono`.

## Qué hay en la skill
- `scripts/kit/fx/hd_hud_diagramas.py`: el plugin; su encabezado resume los parámetros. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/hud_diagramas/`: la pieza y el catálogo en los dos formatos, con su huella (`esperado.json`), `material.json` y `CREDITS.md` (con la fuente de las cifras).
- `references/mina-referencias.md`: de qué reel salió cada técnica y en qué segundo. `references/EDL.md`: todo lo que acepta un EDL.

**Nivel de paridad**: son técnicas generales inspiradas en lo que hacen los reels de referencia, revisadas a ojo contra ellos con hojas de cuadros; no son una reconstrucción medida cuadro por cuadro.
