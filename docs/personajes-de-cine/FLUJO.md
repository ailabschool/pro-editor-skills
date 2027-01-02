# El flujo, paso a paso

De «quiero un video de este personaje» al archivo publicado, siempre igual de ordenado y nunca igual de parecido. Cada paso dice qué entra, qué skill se carga, qué sale y qué tiene que cumplir para pasar al siguiente.

La skill que lo conduce es [`director-de-personajes`](../../skills/director-de-personajes/SKILL.md). Si solo quieres consultar técnicas, ve al [mapa](MAPA-DE-SKILLS.md); si quieres ver qué hizo cada episodio, a las [referencias](REFERENCIAS.md).

```mermaid
flowchart LR
  A[Personaje e idea] --> B[Ruta] --> C[Guion por intenciones] --> D[Voz y palabras]
  D --> E[Director: 3 opciones] --> F[Borrador visto y elegido] --> G[Material]
  G --> H[Montaje por tramos] --> I[Revisión] --> J[Sonido] --> K[Máster]
  K --> L[Cierra: historial] --> M[Retención publicada]
  M -. ajusta .-> E
  L -. impide repetir .-> E
```

## Los once pasos

| # | Paso | Entra | Skill o comando | Sale | No sigas si… |
|---|---|---|---|---|---|
| 1 | Idea | un personaje | [`retrato-de-personaje`](../../skills/retrato-de-personaje/SKILL.md) | «parece A, pero es B, y por eso a ti C» | la idea sirve igual para otro personaje |
| 2 | Ruta | la idea | `python3 kit/director.py nuevo carpeta/ --personaje "…"` | `ficha.json` con la ruta que menos se ha usado | es la misma ruta de los dos últimos |
| 3 | Guion | la ruta | [`estructuras-por-tipo-de-video`](../../skills/estructuras-por-tipo-de-video/SKILL.md) si te atoras | una frase y **una intención** por tramo | hay un dato de la obra sin comprobar |
| 4 | Voz | guion aprobado | [`revision-pronunciacion-voz`](../../skills/revision-pronunciacion-voz/SKILL.md), [`voz-a-palabras-json`](../../skills/voz-a-palabras-json/SKILL.md) | voz final y `palabras.json` | un nombre propio suena mal |
| 5 | Plan | ficha y palabras | `python3 kit/director.py plan carpeta/ficha.json --opciones 3` | tres planes y tres borradores | queda una FALLA |
| 6 | Elección | los borradores | `python3 kit/proedit.py carpeta/borrador_916.json ver.mp4 --escala .4` | un plan elegido **viéndolo** con la voz | te aburres en algún momento: ahí se va la gente |
| 7 | Material | lista «Tomas por conseguir» del plan | [`preparar-material-propio`](../../skills/preparar-material-propio/SKILL.md) | clips encuadrados, en el formato final | falta la toma del gesto propio, o más del 20 % son fotos fijas |
| 8 | Montaje | plan y clips | las skills que nombra el plan, en su orden; las une [`montaje-por-bloques`](../../skills/montaje-por-bloques/SKILL.md). Si cada frase lleva escena propia, [`montaje-cuadro-a-cuadro`](../../skills/montaje-cuadro-a-cuadro/SKILL.md) | el video mudo | queda un tramo que nadie ha visto en movimiento |
| 9 | Revisión | EDL y video | `kit/retrato.py`, `kit/destellos.py` y el [QA en movimiento](README.md#qa-en-movimiento-con-marcas) | tramos aprobados | un texto no se alcanza a leer, o una escena [se puede entender mal](../REGLAS-VISUALES.md#5-revisa-qué-se-puede-entender-mal) |
| 10 | Sonido y máster | video aprobado | [`diseno-sonoro-partitura`](../../skills/diseno-sonoro-partitura/SKILL.md), [`revision-y-exportacion-final`](../../skills/revision-y-exportacion-final/SKILL.md) | archivo final, sin metadatos | la música tapa la voz |
| 11 | Memoria | video publicado | `director.py cierra` y, con la curva, `director.py retencion` | historial al día | — |

El borrador del paso 6 ya trae la letra, el color, el fondo y los cambios de toma de este personaje: tú marcas en la frase qué palabra pesa (`*así*`) y cuál va en color (`_así_`), y el director pone lo demás según la pieza. El paso 8 lo afina; donde quieras el acabado completo de una técnica, monta ese tramo con su skill. Tres videos salidos así, sin montar nada a mano: [Sintel](../../examples/personajes_sintel/plan.md), [el conejo](../../examples/personajes_conejo/plan.md) y [Spring](../../examples/personajes_spring/plan.md).

## Dos maneras de montar (paso 8)

| | Desde la ficha | Cuadro a cuadro |
|---|---|---|
| Qué es | El director llena un EDL y tú ajustas | Cada bloque es un módulo de Python con su propia escena por frase |
| Conviene | series frecuentes, entrega rápida, decidir con borradores | el episodio que quieres que destaque |
| Corregir | se cambia el EDL y se renderiza | se rehacen solo los cuadros que fallan |
| Skill | [`director-de-personajes`](../../skills/director-de-personajes/SKILL.md) | [`montaje-cuadro-a-cuadro`](../../skills/montaje-cuadro-a-cuadro/SKILL.md) |

Se combinan: el plan del director dice qué técnica le toca a cada frase y el módulo la construye con tu material. En los dos casos, toda toma lleva el [empuje continuo de 0.20](../REGLAS-VISUALES.md#3-empuje-continuo-de-020).

**Enseña una hoja de cuadros antes del render final.** Es donde sale barato cambiar de idea.

## Un episodio, dos videos

Cuando la voz trae una segunda frase fuerte, sale otro video sin generar voz: [`segundo-video-misma-voz`](../../skills/segundo-video-misma-voz/SKILL.md). Cambia el gancho, la imagen de cada frase, la música, el título y la portada. Reordenar el mismo montaje no cuenta como otro video.

## Paso 3: la intención de cada frase

El guion se escribe en tramos de 2 a 7 segundos. A cada uno le toca una sola intención; de ahí sale la skill. El que decide la intención eres tú: es leer qué **hace** la frase, no de qué habla.

| Intención | La voz… | Se resuelve con, en orden de preferencia |
|---|---|---|
| `contradice` ↻ | junta dos cosas que no deberían ir juntas (el gancho). «Da los mejores consejos y su vida es un desastre» | [apilado](../../skills/frase-apilada-tipografias/SKILL.md) · [detras](../../skills/cinematic-text-behind-character/SKILL.md) · [biografia](../../skills/montaje-biografia-texto-grande/SKILL.md) · [titular](../../skills/ensayo-cinematico-titular-gotico/SKILL.md) · [rellena](../../skills/texto-y-escena/SKILL.md) · [gigante](../../skills/montaje-tipografia-gigante/SKILL.md) · [marco](../../skills/frase-que-rodea-la-imagen/SKILL.md) · [siluetas](../../skills/siluetas-alto-contraste/SKILL.md) |
| `pregunta` ↻ | abre una duda que el video va a contestar. «¿Por qué no se defiende?» | [titular](../../skills/ensayo-cinematico-titular-gotico/SKILL.md) · [remate](../../skills/texto-y-escena/SKILL.md) · [tubo](../../skills/frase-en-tubo-crt/SKILL.md) · [repartido](../../skills/subtitulo-repartido-en-pantalla/SKILL.md) · [apagado](../../skills/texto-y-escena/SKILL.md) · [neon](../../skills/cinematographic-text/SKILL.md) |
| `presenta` | dice quién es. «Es maquinista. Nadie lo toma en serio» | [detras](../../skills/cinematic-text-behind-character/SKILL.md) · [biografia](../../skills/montaje-biografia-texto-grande/SKILL.md) · [repartido](../../skills/subtitulo-repartido-en-pantalla/SKILL.md) · [camara](../../skills/camara-virtual-y-tarjetas/SKILL.md) · [orbita](../../skills/texto-y-escena/SKILL.md) |
| `enumera` | suma tres o cuatro rasgos o razones. «Corre, en lo que encuentre, y roba otro tren» | [escalera](../../skills/lista-visual-que-crece/SKILL.md) · [tarjetas](../../skills/montaje-tarjetas-apiladas/SKILL.md) · [corrido](../../skills/muros-de-palabra-con-ventanas/SKILL.md) · [collage](../../skills/montaje-collage-papel/SKILL.md) |
| `a_la_vez` | cuenta cosas que pasan juntas. «Quita los troncos, acomoda la leña…» | [franjas](../../skills/lista-visual-que-crece/SKILL.md) · [pila](../../skills/pila-de-fotos-que-crece/SKILL.md) · [collage](../../skills/montaje-collage-papel/SKILL.md) · [tarjetas](../../skills/montaje-tarjetas-apiladas/SKILL.md) |
| `define` | da una palabra y luego la explica. «Valiente: sin que nadie se lo pidiera» | [casillas](../../skills/lista-visual-que-crece/SKILL.md) · [rellena](../../skills/texto-y-escena/SKILL.md) · [cuaderno](../../skills/cuaderno-mapa-mental-dibujado/SKILL.md) · [orbita](../../skills/texto-y-escena/SKILL.md) |
| `resume` | dice la idea completa en tres o cuatro partes. «Tenía dos amores y perdió a los dos» | [marco](../../skills/frase-que-rodea-la-imagen/SKILL.md) · [neon](../../skills/cinematographic-text/SKILL.md) · [repartido](../../skills/subtitulo-repartido-en-pantalla/SKILL.md) · [collage](../../skills/montaje-collage-papel/SKILL.md) |
| `insiste` | repite, exagera o cuenta una multitud. «Insiste. Insiste. Insiste» | [muro](../../skills/muros-de-palabra-con-ventanas/SKILL.md) · [corrido](../../skills/muros-de-palabra-con-ventanas/SKILL.md) · [gigante](../../skills/montaje-tipografia-gigante/SKILL.md) |
| `tramite` | encadena pasos. «Se forma, da su nombre, lo rechazan» | [corrido](../../skills/muros-de-palabra-con-ventanas/SKILL.md) · [escalera](../../skills/lista-visual-que-crece/SKILL.md) · [franjas](../../skills/lista-visual-que-crece/SKILL.md) |
| `acusa` ↻ | junta defectos en broma o en serio. «Cobarde, no se formó, le mintió» | [cargos](../../skills/lista-de-cargos-que-rueda/SKILL.md) · [tarjetas](../../skills/montaje-tarjetas-apiladas/SKILL.md) · [escalera](../../skills/lista-visual-que-crece/SKILL.md) |
| `golpe` ↻ | suelta una palabra que pega sola. «Arruinó» | [gigante](../../skills/montaje-tipografia-gigante/SKILL.md) · [rellena](../../skills/texto-y-escena/SKILL.md) · [tubo](../../skills/frase-en-tubo-crt/SKILL.md) · [neon](../../skills/cinematographic-text/SKILL.md) · [siluetas](../../skills/siluetas-alto-contraste/SKILL.md) |
| `cita` ↻ | trae a un autor. «Hannah Arendt decía…» | [evidencia](../../skills/historia-con-evidencia/SKILL.md) · [archivo](../../skills/montaje-documental-archivo-tipografico/SKILL.md) · [grabado](../../skills/documental-filosofia-grabado/SKILL.md) |
| `recuerda` | va al pasado. «De niño vio morir a su padre» | [pantalla](../../skills/pantalla-analogica-tubo-vhs-codigo/SKILL.md) · [duotono](../../skills/look-duotono-por-plano/SKILL.md) · [collage](../../skills/montaje-collage-papel/SKILL.md) · [insertos](../../skills/insertos-generados/SKILL.md) · [iris](../../skills/portal-iris-zoom/SKILL.md) |
| `teme` ↻ | habla de miedo, culpa o pesadilla. «Todas las noches los vuelve a ver» | [siluetas](../../skills/siluetas-alto-contraste/SKILL.md) · [duotono](../../skills/look-duotono-por-plano/SKILL.md) · [iris](../../skills/portal-iris-zoom/SKILL.md) · [tubo](../../skills/frase-en-tubo-crt/SKILL.md) |
| `confiesa` | baja la voz. «La verdad es que tenía miedo» | [manuscrito](../../skills/cinematic-journal-handwriting/SKILL.md) · [remate](../../skills/texto-y-escena/SKILL.md) · [neon](../../skills/cinematographic-text/SKILL.md) · [repartido](../../skills/subtitulo-repartido-en-pantalla/SKILL.md) |
| `abstracto` | dice algo que no se puede filmar. «Los años pasan» | [insertos](../../skills/insertos-generados/SKILL.md) · [manuscrito](../../skills/cinematic-journal-handwriting/SKILL.md) · [rellena](../../skills/texto-y-escena/SKILL.md) |
| `detalle` ↻ | señala algo que casi nadie nota. «Fíjate en sus manos» | [camara](../../skills/camara-virtual-y-tarjetas/SKILL.md) · [senala](../../skills/hud-y-diagramas-sobre-la-toma/SKILL.md) · [compara](../../skills/piezas-de-datos/SKILL.md) |
| `compara` | enfrenta dos cosas o dos momentos. «Antes peleaba; ahora siembra» | [compara](../../skills/piezas-de-datos/SKILL.md) · [cuaderno](../../skills/cuaderno-mapa-mental-dibujado/SKILL.md) · [franjas](../../skills/lista-visual-que-crece/SKILL.md) · [apagado](../../skills/texto-y-escena/SKILL.md) |
| `corrige` ↻ | se desdice o rompe un mito. «No es cobarde. Es que no lo dejaron» | [apagado](../../skills/texto-y-escena/SKILL.md) · [cuaderno](../../skills/cuaderno-mapa-mental-dibujado/SKILL.md) · [remate](../../skills/texto-y-escena/SKILL.md) · [gigante](../../skills/montaje-tipografia-gigante/SKILL.md) |
| `narra` | cuenta un hecho y ya. «Llega a la estación» | [linea](../../skills/subtitulo-acumulativo-centrado/SKILL.md) · [repartido](../../skills/subtitulo-repartido-en-pantalla/SKILL.md) · [camara](../../skills/camara-virtual-y-tarjetas/SKILL.md) · [duotono](../../skills/look-duotono-por-plano/SKILL.md) |
| `escena` ↻ | se calla para que hable la obra. Un diálogo o una acción completa | escena |
| `duele` | llega a lo que duele. «No discute. Se sienta» | [linea](../../skills/subtitulo-acumulativo-centrado/SKILL.md) · limpia · [manuscrito](../../skills/cinematic-journal-handwriting/SKILL.md) |
| `a_ti` ↻ | pasa del personaje a quien mira. «Tú también te has quedado callado» | [neon](../../skills/cinematographic-text/SKILL.md) · [repartido](../../skills/subtitulo-repartido-en-pantalla/SKILL.md) · [remate](../../skills/texto-y-escena/SKILL.md) · [apilado](../../skills/frase-apilada-tipografias/SKILL.md) · [linea](../../skills/subtitulo-acumulativo-centrado/SKILL.md) |
| `respira` | no dice nada. Un segundo de imagen sola | limpia |
| `firma` | dice la frase fija de la serie. «Yo soy ese» | [firma](../../skills/firma-y-posdata-de-serie/SKILL.md) |
| `llamado` | pide algo. «Sígueme para el siguiente» | [posdata](../../skills/firma-y-posdata-de-serie/SKILL.md) |

↻ = renueva la atención: abre algo, señala algo o cambia de voz.

## Que no se vean iguales

Cada episodio cerrado se guarda en el `historial.json` de tu serie, con sus piezas en orden. Contra eso se compara el siguiente. La primera vez, `director.py nuevo` lo crea junto a la carpeta del video a partir de [los ocho episodios medidos](historial.json); guárdalo con la serie, porque sin él se pierde la memoria. La serie se reconoce por la voz, la firma y la posdata; todo lo demás cambia.

| Regla | Límite |
|---|---|
| Parecido del orden visual con cualquier episodio anterior | 60 % es FALLA; el director busca quedarse en 50 % o menos |
| Tres piezas seguidas en el mismo orden que otro episodio | casi prohibido |
| Dos piezas seguidas iguales a las de los cuatro últimos | se evita |
| Pieza del gancho | distinta de las tres últimas |
| Composición de cada pieza (lado por el que empieza, papel o noche, disposición de ventanas) | la que menos se ha usado |
| La misma pieza dos veces en un video | se evita; si sale, que la segunda contradiga a la primera |
| Fondo, acento y letra | no los tres iguales al episodio anterior |
| Ruta del guion | no la de los dos últimos |
| Gesto propio | uno por episodio, y solo de ese personaje |

Las seis rutas, para que tampoco se repita el orden de la historia:

| Ruta | Qué hace | Orden |
|---|---|---|
| `contradiccion` | Abre con lo que no cuadra y lo resuelve al final | contradice → presenta → enumera → detalle → cita → escena → a_ti → firma |
| `escena_primero` | Los primeros segundos son de la obra; la voz entra después | escena → contradice → presenta → detalle → corrige → cita → a_ti → firma |
| `pistas` | Una duda y tres pistas; la respuesta llega pasado el 60 % | pregunta → detalle → narra → detalle → corrige → escena → a_ti → firma |
| `juicio` | Primero la acusación, después la defensa | acusa → golpe → corrige → enumera → cita → escena → a_ti → firma |
| `antes_despues` | La misma imagen vuelve con sentido contrario | compara → recuerda → golpe → narra → define → escena → compara → a_ti → firma |
| `cuenta_atras` | Di cómo acaba y regresa a explicar cómo llegó ahí | golpe → presenta → insiste → enumera → duele → escena → resume → a_ti → firma |

## Prohibido: rayas para marcar

Nada de tachar, subrayar, encerrar en un círculo, enmarcar a mano ni señalar con flecha. Tampoco la raya bajo la firma. Se ve a plantilla. Lo que importa se marca con **color, peso, tamaño, luz, encuadre o silencio**; lo que se desmiente, se apaga. El motor ya no dibuja esas rayas en ninguna skill, y `python3 kit/sin_rayas.py carpeta/` avisa si un EDL todavía las pide. Regla completa: [REGLAS-VISUALES.md](../REGLAS-VISUALES.md).

## Que se queden hasta el final

Reglas de montaje que el plan revisa solo:

1. **Antes del segundo 3 cambia algo** y ya hay una promesa.
2. **Una pregunta abierta** desde los tres primeros tramos, contestada después del 60 %. Va en la ficha: `"pregunta": {"abre": 1, "cierra": 12}`.
3. **Algo nuevo cada cierto tiempo.** Límite según el ritmo: 9 s si el personaje pelea, 12 s en medio, 18 s si es de calma. No todo lo nuevo es ruido: puede ser un detalle señalado o la escena sola.
4. **Cada cuarto del video abre algo.** El bache suele estar entre el 40 y el 70 %: ahí va el gesto propio.
5. **Dos golpes seguidos se anulan.** Después de una pieza llena, una vacía.
6. **Cada corte cambia el fondo o el lugar del texto.** Si los dos siguen igual, el ojo no nota que hubo corte.
7. **La toma cambia más o menos cada** 0.6 s (pelea), 0.85 s (medio) o 1.4 s (calma); el gancho corta como ritmo medio aunque el video sea calmado, y nunca sostiene una sola toma, y el corte cae en una palabra. Una toma puede volver una vez, más cerca.
8. **Las uniones no son todas corte seco.** Hasta tres transiciones fuertes por video, cada una de un tipo (fuga de luz, papel rasgado, quemado, rectángulos, iris a la firma), y una ligera en una de cada dos de las demás. Están en `uniones` de `kit/director.json`.
9. **La cámara no repite movimiento** en dos tomas seguidas (entra, sale, panea, sube). Nada de golpe de zoom en cada corte.
10. **El llamado, corto** y después de la firma: 12 s como máximo.

De dónde salen: el ritmo de toma viene de los [ocho episodios medidos](REFERENCIAS.md); los demás límites son criterio de esta guía. **No tenemos la curva de retención de esos episodios**, así que ninguna de estas reglas está probada con espectadores todavía. Para eso es el paso 11.

## Paso 11: aprender de la curva

En YouTube Studio, abre la retención del video y copia segundo y porcentaje a un archivo:

```
segundo,porcentaje
0,100
3,81
6,74
```

```bash
python3 kit/director.py cierra carpeta/ficha.json              # una vez, al aprobar el video (--opcion 2 si montaste la segunda)
python3 kit/director.py retencion carpeta/ficha.json curva.csv # cuando ya hay datos
```

Dice en qué tramos se fue más gente que lo normal **de ese mismo video** y en cuáles aguantó. Cuando una pieza junta tres mediciones, empieza a pesar en la elección. Con uno o dos videos es anécdota y no cambia nada.

## Con qué pedirlo

> Usa `director-de-personajes`. Personaje: ___. Idea: parece ___, pero ___. Este es el guion / esta es la voz. Dame tres opciones y enséñame los borradores antes de montar.
