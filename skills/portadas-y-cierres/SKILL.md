---
name: portadas-y-cierres
description: "Úsala para abrir, presentar o cerrar un video editado por código con Pro Editor: toma que nace de una trama de puntos, título de serie que se corta, cartel que se arma en tiras, muro curvo de pantallas, tríptico, hoja impresa con foto viva, match cut en el mismo marco, producto revelado desde negro, cortinilla con objeto 3D, diagonal con variantes, tarjeta, zigzag, pantalla partida, emblemas de luz y cierre con marca; en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Portadas, carteles y cierres

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (el rótulo que cambia va sin subrayado). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Skill general: 14 escenas y 2 gráficos para el principio, los cambios de tema y el final de una pieza. Parten de **una toma filmada**; el papel, la trama, la luz y la letra se hacen por código con tu texto.

```json
{"src": "src/silla.mp4", "dur": 58, "gfx": [{"type": "pc_titulo", "texto": "SEIS CORTES", "corta": "CORTES", "sub": "una serie documental", "start": 2, "dur": 56, "corta_en": 22}]}
```

El ejemplo es el arranque de una serie documental sobre la silla del barbero (22.4 s). Cada técnica sale donde la frase la pide:

| Segundo | Se ve | Frase en pantalla |
|---|---|---|
| 0.0 | la trama de imprenta se vuelve película (`pc_apertura`) | Cada quince días |
| 1.5 | navaja en el cuello, luego la mirada del barbero | le entregas el cuello / a un *desconocido.* |
| 3.8 | tres detalles de 7 cuadros; la capa tapa el cuadro | |
| 5.8 | título sobre la silla vacía; a los 6.8 s un filo lo corta (`pc_titulo`) | SEIS CORTES |
| 8.2 | muro de 60 pantallas (`pc_muro`) | Por esta silla pasa todo el barrio. |
| 10.0 | la cara se aleja y era una de tres (`pc_triptico`) | Hay cortes que no se olvidan: el primero, el de la boda, el del adiós |
| 13.0 | misma cabeza, mismo sitio, otra persona (`pc_matchcut`) | Entras siendo *uno.* / Sales siendo *otro.* |
| 15.5 | el diario del barrio (`pc_hoja`) | Lo que se dice en la silla no sale en el periódico |
| 18.0 | seis tiras caen y arman el cartel (`pc_cartel`) | SEIS CORTES |
| 20.4 | la silla vacía, casi apagada, y la marca chica (`pc_cierre`) | Siéntate. Te toca. |

Las demás escenas están en `edl_catalogo_169.json` y `edl_catalogo_916.json`, con el mismo material.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/portadas_cierres`. Son 36 cortes de Mixkit: se pueden usar dentro de un video, pero no redistribuir sueltos, por eso no vienen en el paquete.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/portadas_cierres`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | Corre el paso 2, o pon tu archivo con ese nombre (la ruta es relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La cara queda fuera del panel o del vertical | La toma se recorta al centro | Mueve `foco` ([x, y] de 0 a 1) hacia la cara |

## Con qué medidas se ve bien
- **Letra chica.** Altura de la mayúscula sobre el lado corto del cuadro: frases y rótulos 3.4 % (4.3 a 4.5 % en vertical), línea bajo el título 3.2 % (4 %), título de serie 8.2 % (9.6 %), marca del cierre 4.4 % (6 %). Nada que haya que leer baja de 2.6 %: en un celular se pierde.
- **Una familia y un golpe.** Inter Medium para lo que se lee, Bodoni para título, diario y cartel, y una sola palabra en cursiva por frase (`*así*`), a 1.24 de tamaño.
- **Oscuro, no apagado.** En las tomas con cara, la luz media del cuadro queda entre 30 y 50 de 255 (medida en el ejemplo). Se sube con `finish.contrast` 1.15 y `pivot` 16, que da luz sin levantar el negro; en una toma suelta, con `fx.gain`.
- **Un solo etalonaje.** Sombra fría, piel cálida, color contenido: `look` con los cuatro tonos de `build_edl.py` y `mix` de .40 a .60. Papel hueso `#cdbfa5`, nunca blanco; negro `#0b0908`, nunca gris. El rojo óxido solo en la capitular y en el filo.
- **Duraciones a 24 cuadros por segundo**: trama 11 cuadros, título 58 (se corta en el 22), muro 42, tríptico 74 (se aleja en 17), match cut 60 (corta en el 27), hoja 58 (barre en 12), cartel 58 (tiras cada 2, caen en 8; deja al menos 10 cuadros con el cartel ya entero), cierre 48.
- **Match cut**: que nariz y barbilla caigan en el mismo punto. Saca un cuadro de cada toma, ponles una cuadrícula y corrige con `zoom`, `foco` y `giro` hasta que coincidan a menos de 3 % del cuadro.

## Qué lo echa a perder
- Fondo de color plano saturado, estrellas, sellos, rayos, barras o borde blanco: se vuelve plantilla. La versión anterior de este ejemplo fallaba por eso.
- Título de lado a lado. Una serie presenta; no grita.
- Frase sobre los puntos grandes de la trama. Ponla en zona oscura o abre un `hueco`.
- Muro con pantallas iguales de claras. Las de atrás de la frase se apagan solas; tú varía planos abiertos y detalles.
- Tríptico con tres tomas de distinta luz. Empareja con `looks` (uno por panel) antes de moverlo.
- Usar cinco escenas seguidas sin una toma limpia en medio.

## Escenas (`"scene"`)
| Escena | Qué se ve | Úsala para | Claves |
|---|---|---|---|
| `pc_apertura` | La toma nace en puntos grandes que se afinan hasta ser película | Abrir | `src`, `aclara`, `foco`, `hueco` [x, y, ancho, alto, fuerza], `lineas` |
| `pc_muro` | Pared curva de pantallas; las de detrás de la frase se apagan | «Hay muchos» | `srcs`, `palabra`, `palabra_en` |
| `pc_triptico` | La toma se aleja y es la del centro de tres | Tres casos, comparar | `src`, `lados`, `focos`, `rotulos`, `looks` |
| `pc_matchcut` | Dos tomas a sangre con el sujeto en el mismo sitio | Antes y después | `src`, `src2`, `corte`, `zoom`, `foco`, `giro` (y con 2) |
| `pc_hoja` | Una página de diario barre la escena; la foto está viva | Noticia, prueba | `src`, `src2`, `titulo`, `texto`, `cabecera` |
| `pc_cartel` | Con `tiras`, el cartel llega en tiras que embonan. Sin ella, lámina donde las fotos caen | Estreno, evento | `tiras`, `src`, `titulo`, `corta`, `pared` · `imagenes` |
| `pc_cierre` | Marca chica en negro, una línea y silencio | Cerrar | `marca`, `corta`, `lema`, `aliado`, `src` |
| `pc_revelado` | Caja o libro que gira desde negro; la luz recorre la cara | Presentar un producto | `titulo`, `sub`, `palabras` o `src` |
| `pc_objeto3d` | Objeto con grosor que gira junto al título | Cortinilla de capítulo | `cara`, `serie`, `titulo`, `fuente` |
| `pc_diagonal` | La toma a un lado de una diagonal, el dato al otro | 2 a 4 opciones | `variantes` [{`src`, `titulo`, `detalle`, `foco`}], `cada` |
| `pc_tarjeta` | Tarjeta impresa; solo cambia la palabra, con un corte | Una cita, una fecha | `src`, `linea`, `palabras`, `pie` |
| `pc_zigzag` | Pasos que alternan arriba y abajo, unidos por un hilo | Proceso de 2 a 5 pasos | `items` [{`src`, `titulo`, `texto`, `foco`}] |
| `pc_partida` | Media pantalla cambia de toma; en la otra se junta la frase | Frase con ritmo | `srcs`, `texto`, `rota`, `lado` |
| `pc_emblemas` | Íconos de línea que se trazan con luz | Etapas, herramientas | `formas`, `rotulos`, `src` |

Gráficos (`"type"` en `gfx`): `pc_titulo` (`texto`, `corta`, `corta_en`, `sub`) y `pc_frase` (`texto`, `x`, `y`, `an`, `tiempos`), que van sobre cualquier toma de cualquier skill del kit.

`formas` acepta `navaja`, `tijera`, `peine`, `hexagono`, `rayo`, `gota`, `rombo`, `circulo`, `escudo`, `montana`, `destello` y `estrella`.

**Comunes a todas**: `fuente` (`bodoni`, `serif`, `cursiva`, `lectura`, `sans`, `sans_negrita` o la ruta de un .ttf), `fuente_texto`, `alto` (altura de la mayúscula sobre el lado corto), `*palabra*` en cursiva y `|` para cortar renglón. Una fuente de video es `"src/x.mp4"` o `["src/x.mp4", segundo]`.

## Para afinar

| Pieza | Parámetros para afinarla |
|---|---|
| `pc_titulo` | `angulo` (−3.5), `abre` (.009), `velo` (.26, oscurece detrás), `letras`, `sub_alto` |
| `pc_frase` | `cada` o `tiempos` (cuadro de cada palabra), `ancho`, `sombra` (.55), `sale` |
| `pc_apertura` | `velocidad`, `papel`, `tinta`, `zoom` [de, a]; sin `src` queda la versión de estudio sobre color |
| `pc_muro` | `cols`, `rows`, `celda`, `aire`, `luz`, `vuelta`, `entra` |
| `pc_triptico` | `inicio`, `aleja`, `final` (ancho del panel central; alto en vertical), `zoom`, `rotulos_en` |
| `pc_matchcut` | `respiro` (cuadros quietos antes del corte), `empuje`; `"estilo": "album"` lo pone en una foto con esquineros |
| `pc_hoja` | `camara` [[momento, x, y, zoom], …], `giro`, `barre`, `luz`, `foco_corto` |
| `pc_cartel` | `banda` (parte de papel para el título; 0 = foto completa), `brillo`, `contraste`, `cada`, `cae` |
| `pc_cierre` | `falla` (cuadros de tropiezo al entrar), `quema` y `quema_sale` (0 = sin quemado), `toma_luz` |
| `pc_revelado` | `giro` [de, a], `luz_en`, `luz`, `grosor`, `color`, `lomo` |
| `pc_diagonal` | `corte` [arriba, abajo] ([izquierda, derecha] en vertical), `barre`, `reflejo` |
| `pc_emblemas` | `lado`, `traza`, `borra`, `grosor`, `halo`, `toma_luz` |

- **`pc_hoja` sin `texto` pone una crónica inventada**: en una pieza real manda siempre el tuyo.
- En vertical, una toma horizontal pierde los lados: revisa `foco` en cada escena.

## Reglas
- **Una portada, un cierre** y, si la pieza pasa de 40 s, 1–2 cortinillas de tema. Más que eso la frena. El ejemplo junta varias porque es, todo él, una apertura.
- La portada debe entenderse en el primer segundo y sin sonido.
- Deja la marca quieta 1.5 a 3 s al final.
- Usa solo marcas, productos y logotipos propios o con permiso, y no le pongas palabras a una persona real.

## Con qué embona
- **Portada → pregunta o toma**, nunca portada → otra portada. `pc_apertura`, `pc_titulo`, `pc_muro`, `pc_revelado` y `pc_objeto3d` empatan con estilos de película; `pc_cartel`, `pc_hoja`, `pc_tarjeta` y `pc_matchcut` en álbum, con los de papel.
- Si quieres que la portada lleve la letra y el color exactos de una skill de estilo, usa `bl_capitulo` y `bl_cierre` (skills `piezas-de-voz` y `piezas-de-union`) con su piel.
- Usa `pc_cierre` **o** `bl_cierre`, no los dos.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto, el texto se queda en el área segura y cada escena tiene composición propia en vertical: el tríptico se apila, el muro cambia a 6 × 10, el título va en dos renglones, la diagonal corta de lado a lado. En el ejemplo, dos tomas del vertical son distintas porque se filmaron verticales. `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/portadas-y-cierres.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Cómo usarla
1. Arma tu EDL con la skill de estilo que toque (o empieza de `scripts/examples/portadas_cierres/build_edl.py`). **Para combinarla con otra skill del kit**, copia `scripts/kit/fx/pc_portadas_cierres.py` a la carpeta `scripts/kit/fx/` de esa skill, y a su `scripts/kit/fonts/` las fuentes que falten: el motor carga solo los plugins que encuentra ahí. En el repo completo ya están juntos.
2. Copia del ejemplo solo la entrada que necesitas y cambia textos, clips, `foco` y tiempos.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. Sonido con `diseno-sonoro-por-cortes` y revisión con `revision-y-exportacion-final`.

## Qué cambió en esta versión
- Las escenas parten de tomas filmadas y la letra es mucho más chica. Se fueron los fondos cian, rojo y amarillo, la estrella, los rayos, los destellos y el quemado automático.
- Nuevos: `pc_titulo`, `pc_frase`, cartel en tiras, match cut a sangre, `hueco` en la trama e íconos de línea.
- Las claves de antes siguen valiendo, salvo tres que se quitaron por lo mismo: `estilo: "rayos"` en `pc_partida`, `color` por variante en `pc_diagonal` y `colores` en `pc_emblemas`.

## Qué hay en la skill
- `scripts/kit/fx/pc_portadas_cierres.py`: el plugin; su encabezado resume los parámetros. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/portadas_cierres/`: la pieza y el catálogo en los dos formatos, con su huella (`esperado.json`), `material.json` y `CREDITS.md`.
- `references/mina-referencias.md`: de qué reel salió cada técnica y en qué segundo. `references/EDL.md`: todo lo que acepta un EDL.

**Nivel de paridad**: son técnicas generales inspiradas en lo que hacen los reels de referencia, revisadas a ojo contra ellos con hojas de cuadros; no son una reconstrucción medida cuadro por cuadro.
