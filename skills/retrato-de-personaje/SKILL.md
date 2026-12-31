---
name: retrato-de-personaje
description: "Úsala para planear y montar por código el retrato narrado de un personaje de cine, serie o anime (90–155 s) a partir de una voz: estructura del gancho a la firma, hoja de identidad visual propia de cada personaje, qué pieza usar para cada idea, pausas donde habla la obra y un comprobador que avisa si un texto se va antes de leerse; en 9:16 o 16:9. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg; trae ejemplo reproducible y verificador."
---

# Retrato de personaje, de principio a fin

Un retrato no resume la obra: defiende **una idea sobre el personaje** y la usa para hablarle a quien mira. Esta skill dice en qué orden contarla, cómo decidir la identidad visual de cada episodio y qué pieza le toca a cada frase. Sale de medir ocho episodios de la serie «Soy ese» ([fichas de los ocho](../../docs/personajes-de-cine/REFERENCIAS.md)).

**¿No sabes qué skill va en cada parte?** Empieza por [`director-de-personajes`](../director-de-personajes/SKILL.md): elige por ti, da opciones y evita que el episodio se parezca a los anteriores. El recorrido completo está en [`FLUJO.md`](../../docs/personajes-de-cine/FLUJO.md).

## La estructura
| Parte | Cuándo | Qué hace | Visto en |
|---|---|---|---|
| 1. Contradicción | 0–3 s, con cambio de imagen o de texto antes del 3 | Dos cosas del personaje que no deberían ir juntas | «Pasó diez años peleando… y cambia de vida» (Thorfinn); «los mejores consejos» de alguien «cuya vida es un desastre» (Mob) |
| 2. Quién es | hasta el 20–25 % | Hechos rápidos: oficio, defectos, pérdidas. Aquí van las listas | Miles 12–18, Thor 28–43 |
| 3. Lo que casi nadie nota | 25–55 % | El detalle que sostiene tu idea | Pingu 33–45: todo pasa en la plastilina |
| 4. Otra voz | una vez, entre el 20 y el 80 % | Un pensador, una cita o un personaje que le contesta | Arendt (Thorfinn 73), Nietzsche (Peter B. 31), Aristóteles y Séneca (Mob 41–50), el diálogo de otra serie (Thor 89–118) |
| 5. La escena | una vez, 3 a 7 s | Se calla la narración y habla la obra | Peter B. 12.8–16, Askeladd 90–96, Mob 106–119 |
| 6. De él a ti | 75–90 % | La idea pasa a quien mira, en segunda persona o en «nosotros» | Thorfinn 104–123, Miles 126–136 |
| 7. Firma | 85–95 % | La frase fija de la serie | [`firma-y-posdata-de-serie`](../firma-y-posdata-de-serie/SKILL.md) |
| 8. Llamado | final | Comentar y seguir, fuera de la emoción | Igual |

Los porcentajes son lo que se ve en estos ocho, no una fórmula. Snoopy y Pingu se saltan partes y funcionan. **No uses este orden en todos los episodios:** hay seis rutas en [`FLUJO.md`](../../docs/personajes-de-cine/FLUJO.md#que-no-se-vean-iguales).

## La hoja de identidad
Antes de montar, decide esto en seis renglones. Es lo que hace que cada episodio se vea **del personaje** y no de una plantilla.

| Decisión | Pregunta | Ejemplos medidos |
|---|---|---|
| Fondo dominante | ¿Su mundo es claro u oscuro? | Snoopy: papel y amarillo (80 % de cuadros claros). Miles: casi todo negro (78 % oscuros) |
| Acento | ¿Qué color ya es suyo? | Amarillo en Snoopy, vino en Mob, rojo en Miles |
| Letra que grita | ¿Cómo suena cuando se enoja? | Condensada pesada en Peter B.; Montserrat ancha en Thorfinn y Pingu |
| Letra que susurra | ¿Y cuando piensa? | Cursiva con remates en Pingu, Peter B., Miles y Snoopy |
| Ventana o a sangre | ¿Lo miras de lejos o lo tienes enfrente? | A sangre casi siempre en Thor; en ventana en Pingu y Peter B. |
| Un gesto propio | ¿Qué recurso solo puede ser de este episodio? | La tira cómica que se subraya (Snoopy), la lista de crímenes (Mob) |

`piel` y las claves `fuerte`, `suave` y `acento` de las piezas `pj_` llevan esa hoja a todo el video: ponlas igual en cada plano.

## Qué pieza para cada frase
| La voz… | Pieza | Skill |
|---|---|---|
| dice la idea completa en cuatro partes | `pj_marco` | [`frase-que-rodea-la-imagen`](../frase-que-rodea-la-imagen/SKILL.md) |
| enumera rasgos o razones | `pj_escalera` | [`lista-visual-que-crece`](../lista-visual-que-crece/SKILL.md) |
| cuenta varias cosas a la vez | `pj_franjas` | misma |
| da una palabra y luego la explica | `pj_casillas` | misma |
| insiste, repite, exagera | `pj_muro`, `pj_corrido` | [`muros-de-palabra-con-ventanas`](../muros-de-palabra-con-ventanas/SKILL.md) |
| acusa o hace un chiste largo | `pj_cargos` | [`lista-de-cargos-que-rueda`](../lista-de-cargos-que-rueda/SKILL.md) |
| suelta una palabra que pega sola | palabra roja a cuadro | [`montaje-tipografia-gigante`](../montaje-tipografia-gigante/SKILL.md) |
| nombra al personaje | palabra detrás de él | [`cinematic-text-behind-character`](../cinematic-text-behind-character/SKILL.md) |
| cita a un autor | retrato, nombre y obra | [`historia-con-evidencia`](../historia-con-evidencia/SKILL.md) |
| recuerda, sueña o tiene miedo | tubo, VHS o color plano | [`pantalla-analogica-tubo-vhs-codigo`](../pantalla-analogica-tubo-vhs-codigo/SKILL.md), [`look-duotono-por-plano`](../look-duotono-por-plano/SKILL.md) |
| llega a lo que duele | nada: la toma limpia y texto chico | |

## Ritmo
Cambios visibles de imagen (muestreo a 5 cuadros por segundo; cuenta también saltos fuertes dentro de una toma, así que no son cortes exactos):

| Episodio | Dura | Cambios | Por minuto |
|---|---|---|---|
| Thor | 143 s | 172 | 72 |
| Thorfinn | 145 s | 152 | 63 |
| Peter B. Parker | 149 s | 142 | 57 |
| Mob | 143 s | 124 | 52 |
| Askeladd | 140 s | 96 | 41 |
| Miles Morales | 155 s | 102 | 39 |
| Pingu | 91 s | 55 | 36 |
| Snoopy | 116 s | 39 | 20 |

El ritmo sigue al personaje: el que pelea corta el triple que el que escribe en su techo. No le pongas el de Thor a Snoopy.

## Flujo
1. **Idea** en una línea: «_personaje_ parece _A_, pero en realidad _B_, y por eso a ti _C_».
2. **Guion** hablado y **voz** final. Palabras con tiempo: [`voz-a-palabras-json`](../voz-a-palabras-json/SKILL.md).
3. **Hoja de identidad** (arriba).
4. **Tabla de tramos**: la saca `python3 kit/director.py plan ficha.json --opciones 3`. Una pieza por idea.
5. **EDL** a partir de `examples/personajes_retrato/build_edl.py`; los `en` salen de los tiempos de la voz.
6. `python3 kit/retrato.py edl.json` y corrige las FALLA. Luego hoja de cuadros en el formato final.
7. Render de prueba, revisión **en movimiento** ([QA con marcas](../../docs/personajes-de-cine/README.md#qa-en-movimiento-con-marcas)), sonido y máster.

## Qué lo echa a perder
- **Una pieza distinta en cada frase.** En las referencias, entre dos piezas vistosas hay tomas con texto chico o sin texto.
- Contar la trama completa. Si una escena no sostiene la idea, sobra.
- Texto que se va antes de leerse. Cuenta 0.28 s por palabra después de que queda completo.
- Datos inexactos de la obra: revisa nombres, orden de los hechos y quién dijo qué antes de generar la voz.
- La firma pegada a la frase anterior. Necesita un segundo de imagen sola.

**Derechos.** Las obras y sus personajes son de sus titulares; decide qué material usas y con qué permiso. El ejemplo de este repo usa solo cine de dominio público.

## Antes de usarla: para que te salga igual
1. **Instala**: `pip install opencv-python numpy pillow` y **ffmpeg** en el PATH (Python 3.9 o más nuevo). Las fuentes vienen en `kit/fonts`.
2. **Material**: viene completo en `examples/personajes_retrato/src/`; no hay nada que bajar.
3. **Comprueba tu máquina**: `python3 kit/verificar.py examples/personajes_retrato` debe terminar en «Todo listo».
4. **Mira antes de renderizar**: `python3 kit/proedit.py tu_edl.json --sheet hoja.jpg --every 12`.
5. **Revisa tiempos de lectura**: `python3 kit/retrato.py tu_edl.json`.

| Si pasa esto | Haz esto |
|---|---|
| El papel sale gris | Le falta `"clean": true` al plano: sin eso recibe el acabado de película |
| «escena desconocida» | Falta `kit/fx/pj_personajes.py` |
| La cara queda fuera de la ventana | Mueve `foco` ([x, y] de 0 a 1) o sube `zoom` |
| Una ventana se congela | El clip es más corto que el plano: baja `speed` o usa `srcs` |

## El ejemplo
[`examples/personajes_retrato`](../../examples/personajes_retrato): retrato de 49.5 s de Johnnie Gray, el maquinista de «The General» (1926, dominio público). `build_edl.py` genera los dos formatos; `sonido.json` trae la música y los golpes para `kit/sonoriza.py`.

![La misma pieza en 16:9 y 9:16](formatos.jpg)

**Nivel de paridad.** Las medidas salen de ocho shorts de la serie «Soy ese»: cuatro sobre el archivo final y cuatro leídos en el reproductor. Se compararon hojas de cuadros a ojo; no es una reconstrucción cuadro por cuadro de los originales. El motor entrega el video sin audio.

Guía de la familia: [personajes de cine](../../docs/personajes-de-cine/README.md).
