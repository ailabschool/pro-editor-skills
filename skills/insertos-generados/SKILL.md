---
name: insertos-generados
description: "Úsala cuando la voz de un video dice algo que no se puede filmar (un olor, un recuerdo, los nervios, los años): genera por código insertos de 1 a 3 s que parecen planos rodados: humo que sube de una mecha, dibujo de crayón que se llena de color, película de casa, señales que encienden una red de nervios, aro de luz, doble exposición, lápiz que subraya un diccionario, rostro en positivo y negativo, papel rasgado, pintura, tinta y fuego, más 5 transiciones (papel que se quema, recorte, motas); en 16:9 o 9:16. Necesita Python (OpenCV, Pillow, NumPy, MediaPipe) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Insertos generados

> **Sin rayas.** En este repo está prohibido tachar, subrayar, encerrar o señalar con flecha para marcar algo: el motor ya no dibuja esas líneas aunque el EDL las pida (en `ig_punta` el lápiz ya no deja raya). Las imágenes de esta página son anteriores a la regla. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

Skill general: 12 escenas, 5 transiciones, un gráfico y un efecto para ilustrar una frase cuando no hay con qué. Se dibujan por código, pero con las reglas de un plano filmado: luz de un solo lado, foco corto, grano y una cámara que apenas se mueve.

```json
{"scene": "ig_doble", "dur": 58, "src": "src/perfil.mp4", "relleno": "src/pastel.mp4", "origen": [0.55, 0.40], "relleno_en": [0.33, 0.40], "zoom_relleno": 0.8, "relleno_hasta": 0.54}
```

El ejemplo cuenta por qué un olor te regresa a la infancia (22.5 s). Un olor no se puede filmar, así que cada inserto entra donde la frase lo pide:

| Segundo | Se ve | Frase en pantalla |
|---|---|---|
| 0.0 | tres velas de pastel que se apagan (toma) | Apagas las velas |
| 2.0 | el humo sale de las mismas mechas (`ig_humo`) | y el humo te alcanza. |
| 3.8 | ella, con los ojos cerrados (toma) | Cierras los ojos. |
| 4.9 | crayón sobre papel, con la sombra de la mano (`ig_simbolico`, `dibujo`) | La casa de tu *abuela.* |
| 7.2 | película de casa (`ig_pelicula` con `src`) | Tienes siete años. |
| 8.8 | cuatro señales esperan, la quinta enciende la red (`ig_simbolico`, `ramas`) | Los otros sentidos hacen fila. / El olfato entra *directo* |
| 11.9 | el aro no se mueve, cambian las tomas (`ig_aro`) | a donde guardas lo que *sentiste.* |
| 13.9 | el pastel se revela dentro de ella (`ig_doble`) | Por eso no lo recuerdas: *regresas.* |
| 16.3 | la cámara recorre «efecto Proust» en un diccionario (`ig_diccionario`) | (la página) |
| 18.8 | la página se quema y ella abre los ojos (`ig_quema`) | Dura lo que dura el humo. |
| 20.6 | la primera toma al revés: las velas se encienden y el video empata con su inicio | *Otra vez.* |

Las demás escenas y transiciones están en `edl_catalogo_169.json` y `edl_catalogo_916.json`.

## Antes de usarla: para que te salga igual

Si eres un agente, no te saltes ningún paso ni entregues con una FALLA abierta.

1. **Instala lo que usa**: `pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). MediaPipe recorta a la persona; la primera vez baja su modelo (unos MB, necesita internet). Las fuentes vienen en `scripts/kit/fonts`: no las cambies; si falta una, el motor se detiene y lo dice.
2. **Trae el material del ejemplo**: `python3 scripts/kit/material.py scripts/examples/insertos_generados`. Son 10 cortes de Mixkit: se pueden usar dentro de un video, pero no redistribuir sueltos, por eso no vienen en el paquete.
3. **Comprueba tu máquina**: `python3 scripts/kit/verificar.py scripts/examples/insertos_generados`. Debe terminar en «Todo listo». Si marca FALLA, el mensaje dice cómo corregirlo; no sigas hasta que pase.
4. **Mira antes de renderizar todo**: `python3 scripts/kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12` y compárala con `formatos.jpg`.

| Si pasa esto | Es por esto | Haz esto |
|---|---|---|
| «Falta el archivo de material…» | El EDL nombra un clip que no está | Corre el paso 2, o pon tu archivo con ese nombre (la ruta es relativa al EDL) |
| «falta la fuente…» | Copiaste el kit sin `fonts/` | Vuelve a copiar la carpeta `scripts/kit` completa |
| «escena desconocida» o el gráfico no aparece | Falta el plugin en `scripts/kit/fx/` | Copia el kit completo; el nombre se escribe tal cual aparece aquí |
| El texto queda chico o cortado en vertical | Cambiaste `w`/`h` a mano | Genera el EDL con `build_edl.py --formato 9:16` (o `16:9`) |
| La persona no se recorta | No está MediaPipe o no pudo bajar su modelo | `pip install mediapipe` y corre una vez con internet; mientras, `"silueta": "oscura"` en `ig_doble` |
| El humo no sale de la mecha | `focos` va en fracción **de la toma**, no del cuadro, cuando hay `src` | Mide la punta de la mecha en un cuadro de tu clip y repite `foco` y `zoom` del plano anterior |

## Con qué medidas se ve bien
- **Duración a 24 cuadros por segundo**: humo 42, película 40, aro 48 (4 tomas de 12), dibujo 54, doble exposición 58, lápiz 58, red de nervios 74. Menos de 1 s no se entiende; más de 3 s se vuelve demostración.
- **Una frase corta por inserto**, en serif chica: 4.4 % del lado corto en 16:9 y 5.5 % en 9:16 (altura de la mayúscula). Nada que haya que leer baja de 2.6 %.
- **Una sola luz.** En el ejemplo todo lo alumbra una vela: papel y página llevan `vela` [x, y] fuera del cuadro, y el humo, `lado`. Pon la misma en todos tus insertos.
- **Una paleta**: negro café `#050303`, hueso `#d9cdb2`, ámbar `#ffab5e` y un óxido `#8f2f1d`. El color de tus tomas se acerca con `look` y `mix` de .36 a .55.
- **Doble exposición**: la persona, más oscura que su fondo; el relleno, sobre negro y puesto en la frente o los ojos. `relleno_hasta` lo deshace hacia abajo para que no se vea cortado.
- **Aro**: radio de 20.5 % del lado corto (25.5 % en vertical), línea de 0.3 % y una toma cada 12 cuadros con lo importante en el mismo punto (`foco`).

## Qué lo echa a perder
- Un inserto que no dice lo mismo que la frase. Si hay que explicarlo, es el equivocado.
- Neón de colores, fondos planos o letra gruesa: se vuelve plantilla. La versión anterior de este ejemplo fallaba por eso.
- Texto encima de la llama, de la red encendida o de la página impresa. Muévelo a la sombra.
- Dos insertos seguidos sin una cara o una toma real cerca. En el ejemplo ella aparece cada 4 a 9 s.
- Subir el daño de la película hasta que tape la toma: `dano` 1 es suficiente.

## Escenas (`"scene"`)
| Escena | Qué se ve | Para decir | Claves |
|---|---|---|---|
| `ig_humo` | Hilos de humo que suben, se tuercen y se deshacen; la mecha queda roja un momento | se acabó, un olor, algo que se va | `src`, `focos` [[x, y], …], `sube`, `sigue` |
| `ig_simbolico` `"ramas"` | Señales que hacen fila ante una puerta y una que entra directo y enciende todo | atajo, conexión, idea | `rotulos`, `rotulo_directo`, `enciende_en` |
| `ig_simbolico` `"dibujo"` | Crayón sobre papel: primero la línea, luego el color | infancia, plan, hogar | `figura` (`casa`, `montana`, `corazon`, `llave`, `foco`), `vela` |
| `ig_simbolico` `"ojos"` | Franjas de miradas filmadas que se abren en lo negro | ser visto, vigilancia | `src`, `ojos` [x0, y0, x1, y1], `cuantas` |
| `ig_pelicula` | Con `src`, proyector de casa: ventanilla redonda, rayas, empalmes. Sin `src`, película rayada | pasó el tiempo, recuerdo | `src`, `empalmes`, `dano`, `fuga` |
| `ig_aro` | Un aro fijo; dentro, la imagen se acerca como en una lupa | lo que no cambia, el centro del asunto | `srcs` [{`src`, `in`, `foco`}], `cada` |
| `ig_doble` | Otra toma se revela en la sombra de una persona | lo que alguien lleva dentro | `src`, `relleno`, `origen`, `relleno_en`, `hilo` |
| `ig_diccionario` | La cámara recorre de cerca una palabra impresa y se aleja (sin lápiz ni raya; `ig_punta` es el nombre viejo, con lápiz) | definición, prueba, nombre | `texto`, `entradas` [[palabra, abreviatura, definición], …] |
| `ig_rostro` | Retrato en positivo y negativo, luego franjas de los ojos | conflicto, encierro | `src`, `cara`, `rebanadas_en` |
| `ig_materia` | Papel rasgado, brochazos, fuego y tinta | cambio, emoción | `cada`, `paleta`, `orden` (0 papel, 1 brochazos, 2 fuego, 3 un brochazo, 4 tinta) |
| `ig_grano` | Campo de trazos que fluye, con o sin frase | pausa, respiro | `texto`, `colores` |
| `ig_metamorfosis` | Una mancha de luz se vuelve llama mientras cambian las tomas | transformarse | `srcs`, `cada`, `forma` |
| `ig_pintura` | Pintura simétrica que invade, se vuelve luz y colapsa a una forma | llegar a la esencia | `src`, `forma` (`gota`, `estrella`, `corazon`, `rombo`, `cuadro`, `circulo`) |
| `ig_fichas` | palabra · ícono · palabra, y luego 4 → 16 → 64 íconos | demasiado de algo | `fichas` [{`a`, `icono`, `b`}], `remate` |

Íconos: `vela`, `bandeja`, `avion`, `caja`, `foco`, `reloj`, `sobre`, `moneda`, `rayo`, `corazon`.

**Transiciones** (`"tin"` del plano que entra): `ig_quema` (24–30 cuadros: el plano que sale se quema como papel desde `origen`), `ig_adelantado` (10–14: la persona del plano nuevo entra antes que su fondo), `ig_motas` (8–12), `ig_astillas` (8–12) e `ig_remolino` (10–14).

**Gráfico**: `ig_frase` (`texto`, `x`, `y`, `an`, `fuente`, `alto`, `cada` o `tiempos`). `*palabra*` va en cursiva; `|` corta renglón. **Subtítulo fijo** en cualquier escena: `"sub": "texto"` y `"sub_estilo"`: `"frase"` o `"maquina"` (máquina de escribir amarilla).

**Efecto** (`"post"`): `{"type": "ig_estrobo", "start": 30, "dur": 18}`: normal, quemado, negro y franja invertida, 2 cuadros cada uno.

## Para afinar

| Pieza | Parámetros para afinarla |
|---|---|
| `ig_humo` | `abre` (qué tanto se tuerce), `dura`, `viento`, `luz`, `lado`, `brasa`, `sigue` (cuánto sube la cámara, .34) |
| `dibujo` | `dibuja` (cuadros en que se termina), `papel`, `linea`, `vela`, `alcance`, `piso`, `foco_corto` |
| `ramas` | `puerta`, `centro`, `fila` (cuentas por rama), `viaje`, `avance`, `color`, `color_fila` |
| `ig_pelicula` | `cuadros_s` (16), `margen`, `fuga_x`, `color_fuga` |
| `ig_aro` | `x`, `y`, `radio`, `oscurece` (.46 afuera), `aumento` (.17 dentro), `traza`, `pulso`, `repite` |
| `ig_doble` | `entra`, `zoom_relleno`, `relleno_luz`, `relleno_hasta`, `deshace`, `fondo_luz`, `negro`, `afuera` |
| `ig_diccionario` | `acaba`, `cerca`, `lejos`, `columna`, `color`, `grueso`, `lapiz` (false = sin lápiz), `inclina` |
| `ig_quema` | `origen`, `otros` [[x, y, retraso]], `chispas`, `color` |
| `ig_rostro` | `lineas`, `trazos` (garabatos de tiza, 0 de fábrica), `cambia_cada`, `llena`, `palabra` |

- **`ig_diccionario` sin `entradas` usa un diccionario inventado** con «efecto Proust»: para otra palabra manda las tuyas, y que la definición sea cierta.
- `dibujo` con otra escena propia: copia `_casita` del plugin y cambia los trazos.

## Reglas
- Un inserto dura 1 a 3 s y **dice lo mismo que la voz en ese momento**.
- En una pieza real, máximo 3 tipos distintos. El ejemplo usa ocho porque el tema es justo lo que no se puede filmar.
- `ig_materia`, `ig_rostro` e `ig_estrobo` destellan rápido: no los pongas seguidos y avisa si la pieza va a una pantalla pública.
- En `ig_rostro`, `ig_doble` y `ojos` usa a personas que dieron permiso y no les pongas palabras. La cara se busca sola; si falla, da `"cara": [x, y de los ojos, ancho]` en fracción de la toma.

## Con qué embona
- Va **encima de la voz**, entre dos planos de quien habla o de tu material. Antes: la cara. Después: la cara otra vez o una toma real.
- `dibujo`, `ig_diccionario`, `ig_quema` e `ig_materia` pegan con los estilos de papel; `ig_humo`, `ig_pelicula`, `ig_doble`, `ig_aro` y `ramas`, con los de película.
- Para una idea que sí tiene número o cita, mejor `piezas-de-datos` o `piezas-de-voz`.

## Formatos: 16:9 y 9:16
`python3 build_edl.py --formato 16:9` o `--formato 9:16` (sin la opción, los dos). Los tamaños van en fracción del lado corto, el texto se queda en el área segura y cada inserto tiene composición propia en vertical: las ramas bajan en vez de entrar de lado, la columna del diccionario se angosta y el dibujo se acomoda a la hoja parada. `formatos.jpg` muestra los dos.

![Salida de esta skill en 16:9 (arriba) y 9:16 (abajo)](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/insertos-generados.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

## Cómo usarla
1. Arma tu EDL con la skill de estilo que toque (o empieza de `scripts/examples/insertos_generados/build_edl.py`). **Para combinarla con otra skill del kit**, copia `scripts/kit/fx/ig_insertos.py` a la carpeta `scripts/kit/fx/` de esa skill, y a su `scripts/kit/fonts/` las fuentes que falten: el motor carga solo los plugins que encuentra ahí. En el repo completo ya están juntos.
2. Copia del ejemplo solo la entrada que necesitas y cambia textos, clips, `foco` y tiempos.
3. Hoja de cuadros en los dos formatos; luego `python3 scripts/kit/proedit.py edl.json salida.mp4`.
4. Sonido con `diseno-sonoro-por-cortes` y revisión con `revision-y-exportacion-final`.

## Qué cambió en esta versión
- Los insertos ahora viven dentro de un ensayo filmado y comparten luz, paleta y letra con él.
- Nuevos: `ig_humo`, `ig_quema`, `ig_frase`, `ig_pelicula` con tu toma y `ojos` con miradas filmadas. Rehechos: `dibujo`, `ramas`, `ig_aro`, `ig_doble` e `ig_punta`.
- `trazos` sigue funcionando como nombre de `ramas`. En `ig_doble`, `fondo` y `lava` ya no se usan: la persona conserva su propio fondo, oscurecido con `fondo_luz`.

## Qué hay en la skill
- `scripts/kit/fx/ig_insertos.py`: el plugin; su encabezado resume los parámetros. `scripts/kit/proedit.py`: el motor.
- `scripts/examples/insertos_generados/`: la pieza y el catálogo en los dos formatos, con su huella (`esperado.json`), `material.json` y `CREDITS.md` (ahí están también las fuentes de lo que se afirma del olfato).
- `references/mina-referencias.md`: de qué reel salió cada técnica y en qué segundo. `references/EDL.md`: todo lo que acepta un EDL.

**Nivel de paridad**: son técnicas generales inspiradas en lo que hacen los reels de referencia, revisadas a ojo contra ellos con hojas de cuadros; no son una reconstrucción medida cuadro por cuadro.
