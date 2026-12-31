# Videos de personajes de cine y anime · serie «Soy ese»

> **¿Vas a hacer un video?** Abre [FLUJO.md](FLUJO.md) o pídele al agente que use [`director-de-personajes`](../../skills/director-de-personajes/SKILL.md). Esta página es el detalle de las referencias y del QA.

Guía práctica para montar el retrato de un personaje de principio a fin con las skills de este repo: qué se hace en cada paso, qué skill cargar y cómo revisar el corte **en movimiento**, con marcas de tiempo.

Actualizado: 30 de diciembre de 2026.

## Índice

1. [Skills propias de esta familia](#skills-propias-de-esta-familia)
2. [Cómo leer esta guía: aplicado y recomendación](#cómo-leer-esta-guía-aplicado-y-recomendación)
3. [Flujo de inicio a fin](#flujo-de-inicio-a-fin)
4. [Skills](#skills)
5. [Voz, música, efectos y mapeo de palabras](#voz-música-efectos-y-mapeo-de-palabras)
6. [Referencias](#referencias)
   - [Thorfinn (aprobado, referencia prioritaria)](#thorfinn-aprobado-referencia-prioritaria)
   - [Askeladd](#askeladd)
7. [QA en movimiento con marcas](#qa-en-movimiento-con-marcas)
8. [Qué no cubre esta guía](#qué-no-cubre-esta-guía)

Archivos de esta carpeta:

| Archivo | Para qué |
|---|---|
| [README.md](README.md) | Esta guía: flujo, referencias y QA |
| [REGLAS-VISUALES.md](../REGLAS-VISUALES.md) | Lo que no se hace en ningún video: rayas para marcar y golpes de zoom repetidos |
| [**FLUJO.md**](FLUJO.md) | **El sistema, en once pasos:** de la idea al video publicado, qué skill elegir según lo que hace cada frase, cómo no repetirse y cómo sostener la atención |
| [historial.json](historial.json) | El orden visual de cada episodio; contra él se compara el siguiente |
| [MAPA-DE-SKILLS.md](MAPA-DE-SKILLS.md) | Qué skill cargar en cada etapa y en cada momento de las referencias, con enlace a su `SKILL.md`. Incluye el [registro por escena de Askeladd](MAPA-DE-SKILLS.md#registro-del-montaje-de-askeladd-v03c-por-escena) |
| [REFERENCIAS.md](REFERENCIAS.md) | Los ocho episodios de la serie medidos: idea, identidad visual, recursos por segundo y qué reutilizar de cada uno |

Volver al [README del repo](../../README.md).

## Skills propias de esta familia

Salen de medir ocho episodios de la serie. Todas comparten motor (`kit/fx/pj_personajes.py`) y cuatro ejemplos completos: [Johnnie Gray](../../examples/personajes_retrato), en dominio público, y [Sintel](../../examples/personajes_sintel), [el conejo](../../examples/personajes_conejo) y [Spring](../../examples/personajes_spring), con películas abiertas de la Blender Foundation.

![Tres personajes, tres videos distintos](../galeria/ligera/director-de-personajes-formatos.webp)

| Skill | Para qué |
|---|---|
| [`director-de-personajes`](../../skills/director-de-personajes/SKILL.md) | **Empieza aquí.** Elige la skill de cada tramo, da opciones que se ven y evita repetir episodios |
| [`retrato-de-personaje`](../../skills/retrato-de-personaje/SKILL.md) | Estructura, hoja de identidad, qué pieza para cada frase y comprobador de lectura |
| [`frase-que-rodea-la-imagen`](../../skills/frase-que-rodea-la-imagen/SKILL.md) | La frase clave por los cuatro lados de la imagen |
| [`lista-visual-que-crece`](../../skills/lista-visual-que-crece/SKILL.md) | Enumerar con imágenes vivas: zigzag, franjas o casillas |
| [`muros-de-palabra-con-ventanas`](../../skills/muros-de-palabra-con-ventanas/SKILL.md) | Una palabra que llena el cuadro y ventanas que caen encima |
| [`lista-de-cargos-que-rueda`](../../skills/lista-de-cargos-que-rueda/SKILL.md) | Lo que se dice de él, rodando junto a su retrato |
| [`firma-y-posdata-de-serie`](../../skills/firma-y-posdata-de-serie/SKILL.md) | Cerrar con la frase de la serie y el llamado aparte |

![Muestra del ejemplo en 16:9 y 9:16](../galeria/ligera/retrato-de-personaje-formatos.webp)

## Cómo leer esta guía: aplicado y recomendación

Todo lo que sigue lleva una de estas tres etiquetas. No las mezcles al tomar decisiones.

| Etiqueta | Qué significa |
|---|---|
| **Aplicado** | Se ve en un corte de referencia verificado, en el segundo indicado. Es un hecho del video, no una regla para todos los episodios. |
| **Recomendación** | Criterio de esta guía: una skill que cubre esa técnica, un orden de trabajo o un control de revisión. No consta que el corte de referencia lo haya hecho así. |
| **Declarado** | Etiqueta de skill que el editor puso en el código de una escena, recogida en el [registro de Askeladd](MAPA-DE-SKILLS.md#registro-del-montaje-de-askeladd-v03c-por-escena). Indica intención; no prueba que la técnica se vea en el cuadro. |

Tres límites para no leer de más:

- Las marcas dicen **qué se ve y cuándo**. No dicen con qué motor ni con qué skill se hizo cada tramo; cuando el mapa propone una skill, es una recomendación salvo que diga «nombrada» o «declarada».
- Thorfinn es la referencia aprobada. Sus efectos pertenecen a ese episodio: cada personaje pide los suyos.
- Los videos de referencia no viven en este repo. Aquí se documenta la gramática, no el material.

## Flujo de inicio a fin

El orden que se usa hoy, con comandos y condiciones para avanzar, está en [FLUJO.md](FLUJO.md). La tabla de abajo es la que salió de Thorfinn y Askeladd, y se conserva porque dice qué parte está comprobada. La columna «Visto en las referencias» dice qué parte de cada paso está **aplicada**.

| Paso | Qué haces | Skill | Visto en las referencias |
|---|---|---|---|
| 1 | Cargar las skills de arranque de la serie | [`pro-editor-router`](../../skills/pro-editor-router/SKILL.md), [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md), [`preparar-material-propio`](../../skills/preparar-material-propio/SKILL.md) y el gancho de texto apilado | Regla de la serie: las cuatro se cargan siempre |
| 2 | Cerrar el guion: tesis del retrato, firma de la serie y CTA al final | [`estructuras-por-tipo-de-video`](../../skills/estructuras-por-tipo-de-video/SKILL.md) | Firma y después CTA, en ese orden |
| 3 | Dejar el material en vertical nativo, con el personaje bien encuadrado | [`preparar-material-propio`](../../skills/preparar-material-propio/SKILL.md) | Askeladd 12.4–15.1: plano vertical en lugar del marco HUD |
| 4 | Generar la voz desde el guion con etiquetas y revisar nombres propios | [`revision-pronunciacion-voz`](../../skills/revision-pronunciacion-voz/SKILL.md) | Locución sintetizada desde el guion etiquetado |
| 5 | Sacar el mapeo de palabras de la voz final | [`voz-a-palabras-json`](../../skills/voz-a-palabras-json/SKILL.md) | Mapeo de palabras. Askeladd se montó con un reloj provisional y se ajustó a la voz después (ver notas) |
| 6 | Escribir la tabla de marcas: segundo, frase de la voz, técnica y qué debe leerse | [`como-encajar-bloques`](../../skills/como-encajar-bloques/SKILL.md), [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md) | Las dos tablas de [Referencias](#referencias) |
| 7 | Montar el gancho: texto apilado y primer cambio antes del segundo 3 | Ver [mapa](MAPA-DE-SKILLS.md#gancho-los-primeros-tres-segundos) | Thorfinn: apilado en 2.2–7.0, con cortes de imagen en 2.2 y 3.0; Askeladd 0–2.87 |
| 8 | Montar el cuerpo por tramos, una técnica por idea | [`montaje-por-bloques`](../../skills/montaje-por-bloques/SKILL.md) y las de cada tramo | Todas las marcas de ambas referencias |
| 9 | Mirar hoja de cuadros y cuadros sueltos antes de renderizar | [`pro-editor-router`](../../skills/pro-editor-router/SKILL.md) (pasos 6 y 7 de su tabla) | — |
| 10 | Render de prueba en baja resolución y primera pasada de QA | [`granja-render-por-tramos`](../../skills/granja-render-por-tramos/SKILL.md) si tarda o se corta | Thorfinn: prueba en baja antes del máster |
| 11 | Música original y efectos sobre los cortes; mezcla con la voz al frente | [`diseno-sonoro-partitura`](../../skills/diseno-sonoro-partitura/SKILL.md), [`diseno-sonoro-por-cortes`](../../skills/diseno-sonoro-por-cortes/SKILL.md) | Música original y efectos |
| 12 | [QA en movimiento con marcas](#qa-en-movimiento-con-marcas), con y sin sonido | — | Correcciones de Askeladd 12.4–15.1 y 68.47–75.0 |
| 13 | Corregir, repetir el QA de los tramos tocados y hacer el máster | [`revision-y-exportacion-final`](../../skills/revision-y-exportacion-final/SKILL.md) | — |

Notas del flujo (**recomendación**):

- **El paso 6 manda.** Si un tramo no tiene marca escrita, no hay contra qué revisarlo después.
- **Vertical nativo.** El router lo pone como regla fija: un clip vertical se compone en vertical; no se mete un video horizontal dentro de un cuadro vertical. La corrección de Askeladd en 12.4–15.1 va en la misma dirección.
- **Una técnica por idea.** Las referencias cambian de tratamiento cuando cambia la idea del guion, no cada pocos segundos por variar.
- **El paso 13 se repite.** Cualquier mezcla o render nuevo vuelve a pasar por el QA de los tramos que cambiaron.

Lo que se hizo en Askeladd (**aplicado**), distinto del orden recomendado: el corte se montó mudo, con un reloj provisional de palabras, y después se ajustó a la voz final remapeando los cuadros del video ya renderizado. La duración total y los puntos 11.0 y 96.0 quedaron fijos; las marcas intermedias se desplazaron. Ese remapeo repite o salta cuadros, así que obliga a un QA en movimiento posterior.

## Skills

El detalle, con enlaces a cada `SKILL.md`, está en el [mapa de skills](MAPA-DE-SKILLS.md). Resumen:

| Necesidad | Skill | Estado |
|---|---|---|
| Elegir y combinar estilos | [`pro-editor-router`](../../skills/pro-editor-router/SKILL.md), [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md) | Aplicado (arranque de la serie) |
| Material en vertical | [`preparar-material-propio`](../../skills/preparar-material-propio/SKILL.md) | Aplicado (arranque de la serie) |
| Texto cinematográfico | [`cinematographic-text`](../../skills/cinematographic-text/SKILL.md) | Declarado en Askeladd 27.6, 75.0 y 116.9 |
| Manuscrito en neón | [`cinematic-journal-handwriting`](../../skills/cinematic-journal-handwriting/SKILL.md) | Declarado en Askeladd 60.73 y 120.03 |
| Papel y tarjetas | [`montaje-collage-papel`](../../skills/montaje-collage-papel/SKILL.md) | Recomendación. El papel de Askeladd se declara con una skill local de la serie |
| Pantalla de tubo | [`frase-en-tubo-crt`](../../skills/frase-en-tubo-crt/SKILL.md), [`pantalla-analogica-tubo-vhs-codigo`](../../skills/pantalla-analogica-tubo-vhs-codigo/SKILL.md) | Declarado en Askeladd 49.53 |
| Texto en órbita | [`texto-y-escena`](../../skills/texto-y-escena/SKILL.md) | Declarado en Askeladd 82.2 |
| Mosaico | [`zoom-infinito-mosaico`](../../skills/zoom-infinito-mosaico/SKILL.md) | Recomendación |
| Mapeo de palabras | [`voz-a-palabras-json`](../../skills/voz-a-palabras-json/SKILL.md) | Recomendación |
| Sonido | [`diseno-sonoro-partitura`](../../skills/diseno-sonoro-partitura/SKILL.md) | Recomendación |
| Revisión final | [`revision-y-exportacion-final`](../../skills/revision-y-exportacion-final/SKILL.md) | Recomendación |

## Voz, música, efectos y mapeo de palabras

**Aplicado** en las referencias:

- **Voz:** locución del autor de la serie, sintetizada desde el guion con etiquetas de interpretación.
- **Música:** original, hecha para la pieza.
- **Efectos:** efectos de sonido sobre el montaje.
- **Mapeo de palabras:** cada palabra de la voz tiene su tiempo; el texto en pantalla y los cortes se colocan contra ese mapa.

**Recomendación** para repetirlo:

| Tema | Qué hacer | Skill |
|---|---|---|
| Guion con etiquetas | Guarda dos versiones: la etiquetada, que va a la voz, y la limpia, que sirve para corregir el mapeo. Las etiquetas no son palabras dichas. | — |
| Autorización de voz | Confírmala para cada episodio antes de generar. La de un episodio no cubre el siguiente. | — |
| Nombres propios | Escucha uno por uno los nombres del personaje, la obra y los lugares antes de montar. Un nombre mal dicho obliga a regenerar y a rehacer el mapeo. | [`revision-pronunciacion-voz`](../../skills/revision-pronunciacion-voz/SKILL.md) |
| Mapeo | Sácalo de la **voz final**, no de una toma anterior. Si la voz cambia, el mapeo se rehace completo. | [`voz-a-palabras-json`](../../skills/voz-a-palabras-json/SKILL.md) |
| Música | La caída o el cambio de la música va en la palabra clave del tramo, no en un compás cualquiera. Esta guía no registra con qué herramienta se compuso la música de las referencias; en el repo, la skill para generarla es la enlazada. | [`musica-original-ace-step`](../../skills/musica-original-ace-step/SKILL.md) |
| Efectos | Uno por corte o gesto que lo pida. Revisa primero la imagen con los efectos solos y después el archivo con voz y música. | [`diseno-sonoro-partitura`](../../skills/diseno-sonoro-partitura/SKILL.md), [`diseno-sonoro-por-cortes`](../../skills/diseno-sonoro-por-cortes/SKILL.md) |
| Mezcla | La voz domina. Si un tramo se siente plano, baja la textura antes del énfasis en vez de subir todo. | [`diseno-sonoro-partitura`](../../skills/diseno-sonoro-partitura/SKILL.md) |

## Referencias

Tiempos en segundos desde el inicio del corte, a 30 cuadros por segundo. «Aplicado» es lo que se ve; «Skill» apunta al [mapa](MAPA-DE-SKILLS.md), donde se distingue la skill nombrada o declarada de la sugerida.

La columna «Cotejo» dice contra qué se comprobó cada marca. «Lista de cortes» es la lista de cortes del proyecto de Thorfinn: sus tiempos son exactos, pero sus descripciones son notas de dirección, así que confirma en el video antes de copiar una cifra. «Registro» es el [registro por escena de Askeladd](MAPA-DE-SKILLS.md#registro-del-montaje-de-askeladd-v03c-por-escena). «Sin cotejar» es una marca anotada al ver el corte que ningún archivo del proyecto respalda todavía.

### Thorfinn (aprobado, referencia prioritaria)

Retrato de Thorfinn, de *Vinland Saga*. Es el corte aprobado: cuando esta guía y otra referencia no coincidan, manda Thorfinn.

| Marca | Aplicado | Cotejo | Skill |
|---|---|---|---|
| 0 | Sello «Vinland Saga» desde el primer cuadro | Lista de cortes | [Gancho](MAPA-DE-SKILLS.md#gancho-los-primeros-tres-segundos) |
| 2.2–7.0 | Gancho de texto apilado. En 3.4 entra una palabra en letra de tiza, roja y con brillo | Lista de cortes | [Gancho](MAPA-DE-SKILLS.md#gancho-los-primeros-tres-segundos) |
| 3.0 | Corte de imagen bajo el texto; el apilado sigue en pantalla | Lista de cortes | [Gancho](MAPA-DE-SKILLS.md#gancho-los-primeros-tres-segundos) |
| 9.3–10.8 | Gesto completo del personaje (el hachazo). Hay texto rojo en 8.4 y en 10.2; el «verbo en rojo» anotado en 9 queda sin cotejar | Lista de cortes, en parte | [Thorfinn](MAPA-DE-SKILLS.md#thorfinn-momento-por-momento) |
| 33–42.6 | Collage de papel (fondo de papel en todo el tramo) | Lista de cortes | [Thorfinn](MAPA-DE-SKILLS.md#thorfinn-momento-por-momento) |
| 43.3–43.9 | VHS y pantalla de tubo (CRT), 20 cuadros | Lista de cortes | [Thorfinn](MAPA-DE-SKILLS.md#thorfinn-momento-por-momento) |
| 47.3–57.7 | Pesadilla en rojo | Lista de cortes | [Thorfinn](MAPA-DE-SKILLS.md#thorfinn-momento-por-momento) |
| 72.9–77.9 (1:13–1:18) | Material de archivo: Arendt | Lista de cortes | [Thorfinn](MAPA-DE-SKILLS.md#thorfinn-momento-por-momento) |
| 85.9–87.4 (1:26) | Texto en órbita | Lista de cortes | [Thorfinn](MAPA-DE-SKILLS.md#thorfinn-momento-por-momento) |
| 112 (1:52) | Texto con resplandor. La lista de cortes solo nombra neón en 119.7–123.4 | Lista de cortes, en parte | [Thorfinn](MAPA-DE-SKILLS.md#thorfinn-momento-por-momento) |
| 130 (2:10) | Mosaico. La lista de cortes describe dos paneles en 130.4 y tres tarjetas reveladas por rectángulos en 135.8 | Sin cotejar | [Thorfinn](MAPA-DE-SKILLS.md#thorfinn-momento-por-momento) |
| 126.2–145.3 | Cierre: firma de la serie (126.2) y después CTA (127.5 al final) | Lista de cortes | [Thorfinn](MAPA-DE-SKILLS.md#thorfinn-momento-por-momento) |

### Askeladd

Retrato de Askeladd, de *Vinland Saga*. Sirve sobre todo por sus **correcciones**: dos tramos se rechazaron o fallaron en revisión y quedaron arreglados.

Las marcas de Askeladd están en el reloj del corte mudo, **antes del ajuste a la locución**, y todas se cotejaron con el registro y con el informe de la corrección. En el corte con voz se desplazan; solo coinciden el inicio, 11.0, 96.0 y el final. Las cuentas de cuadros también son del corte mudo.

| Marca | Aplicado | Skill |
|---|---|---|
| 2.87 | Corte del gancho a la reacción: el ojo se abre a cuadro completo | [Askeladd](MAPA-DE-SKILLS.md#askeladd-momento-por-momento) |
| 12.4–15.1 | Emboscada. **Rechazado:** marco HUD. **Queda:** plano vertical con el nombre legible durante 35 cuadros | [Askeladd](MAPA-DE-SKILLS.md#askeladd-momento-por-momento) |
| 37.27–41.83 | Papel: página rasgada (hasta 39.37) y tres tarjetas en diagonal | [Askeladd](MAPA-DE-SKILLS.md#askeladd-momento-por-momento) |
| 55.37–58.03 | Confesión en tinta negra sobre el cielo | [Askeladd](MAPA-DE-SKILLS.md#askeladd-momento-por-momento) |
| 60.73–62.23 (1:01) | Respuesta manuscrita en neón | [Askeladd](MAPA-DE-SKILLS.md#askeladd-momento-por-momento) |
| 68.47–75.0 (1:08–1:15) | **Corregido:** «CANUTO» salía recortado y «GALES» tenía poco contraste. En el corte con voz este tramo lleva otra composición | [Askeladd](MAPA-DE-SKILLS.md#askeladd-momento-por-momento) |
| 131.37–139.67 | Cierre: firma de la serie (hasta 132.5) y CTA | [Askeladd](MAPA-DE-SKILLS.md#askeladd-momento-por-momento) |

Lo que enseñan esas dos correcciones (**recomendación**):

- **Un adorno que tapa al personaje se quita.** El marco HUD competía con la emboscada; el plano vertical limpio la deja ver.
- **Un nombre necesita tiempo.** 35 cuadros (1.17 s a 30 fps) fue lo aplicado para ese nombre en ese plano. Úsalo como punto de partida y compruébalo leyendo a velocidad normal; pásalo a segundos con los fps de tu pieza.
- **Un nombre quieto se lee; uno que cruza, no.** «CANUTO» falló con 18 cuadros en pantalla mientras cruzaba el cuadro. Corregido, entra entero y queda fijo 127 cuadros (4.2 s); «GALES», 69 (2.3 s). Los dos caben con márgenes de 30 px sobre 360 de ancho, cada uno en la tinta que contrasta con su fondo.
- **Texto recortado y texto sin contraste no se ven en la hoja de cuadros** si el cuadro elegido cae en otro momento. Se detectan mirando el tramo completo.

## QA en movimiento con marcas

**Recomendación.** Una hoja de cuadros confirma que cada plano existe; no confirma que se lea, que el gesto termine ni que el corte caiga en la palabra. Eso solo se ve reproduciendo.

### 1. Prepara la tabla de marcas

Parte de la tabla del paso 6 del flujo y añade dos columnas: «qué debe verse» y «resultado». Usa las tablas de [Referencias](#referencias) como modelo.

### 2. Saca un clip por marca, con margen

Incluye dos segundos antes y dos después: el fallo suele estar en la entrada o en la salida.

```bash
# ejemplo: una marca en 33–39, con margen: de 31 a 41
ffmpeg -ss 31 -t 10 -i corte.mp4 tramo-33-39.mp4
# el mismo tramo sin sonido, para mirar solo la imagen
ffmpeg -ss 31 -t 10 -i corte.mp4 -an tramo-33-39-mudo.mp4
```

### 3. Mira cada clip tres veces

| Pasada | Cómo | Qué buscas |
|---|---|---|
| Imagen | Sin sonido, velocidad normal | Lectura, gesto, encuadre, entradas y salidas |
| Palabra | Con voz, velocidad normal | Que cada texto y cada corte caigan en su palabra |
| Mezcla | Con voz, música y efectos | Que la voz se entienda y el efecto acompañe al corte |

Pausar o ir cuadro por cuadro sirve para localizar un fallo, no para aprobar: se aprueba a velocidad normal.

### 4. Controles por marca

| Control | Pregunta | De dónde sale |
|---|---|---|
| Texto completo | ¿Alguna letra toca la orilla o queda cortada en algún momento del movimiento? | Askeladd 68.47–75.0, «CANUTO» |
| Contraste | ¿Se lee sobre el plano más claro y el más oscuro que pasan por debajo? | Askeladd 68.47–75.0, «GALES» |
| Tiempo de lectura | ¿Alcanzas a leer el nombre o la frase una vez, sin pausar? | Askeladd 12.4–15.1, 35 cuadros |
| Adorno | ¿El marco, HUD o textura tapa la acción o la cara? | Askeladd 12.4–15.1, HUD rechazado |
| Gancho | ¿Hay un cambio claro antes del segundo 3? | Thorfinn 2.2 y 3.0; Askeladd 2.87 |
| Gesto completo | ¿El gesto termina antes del corte o del remate? | Thorfinn 9.3–10.8 |
| Palabra en su sitio | ¿La palabra aparece cuando se dice y no antes? | Mapeo de palabras |
| Revelación | ¿La imagen adelanta algo que la voz todavía no dice? | Criterio de revisión de la serie |
| Entradas | ¿Tarjetas y recortes entran completos y dejan espacio al texto mientras se mueven? | Thorfinn 33–42.6; Askeladd 37.27–41.83 |
| Cambio de tratamiento | ¿El paso a CRT, archivo, órbita o mosaico coincide con un cambio de idea? | Thorfinn 43.3, 72.9 y 85.9 |
| Vecinos | ¿El tramo pega con el plano anterior y el siguiente? | — |
| Ajuste a la voz | Si el video se remapeó a la locución, ¿algún movimiento se traba por cuadros repetidos o salta por cuadros perdidos? ¿Los nombres siguen en pantalla el tiempo previsto? | Askeladd, corte con voz |
| Cierre | ¿Se ve la firma y después el CTA, legibles los dos? | Cierre de ambas referencias |

### 5. Registra y repite

- Anota por marca: pasa, o falla con el segundo exacto y lo que se ve.
- Tras corregir, repite las tres pasadas del tramo tocado **y de sus dos vecinos**.
- Si cambió la voz, rehaz el mapeo y revisa todas las marcas de texto.
- Al final, una pasada completa de principio a fin, sin pausas, antes de [`revision-y-exportacion-final`](../../skills/revision-y-exportacion-final/SKILL.md).

## Qué no cubre esta guía

- **Publicación.** Termina en el archivo revisado. Publicar, programar y redactar el copy quedan fuera.
- **Derechos del material.** Las obras y sus personajes pertenecen a sus titulares. Cada pieza decide qué material usa y con qué permiso.
- **Aprobación.** Pasar el QA no aprueba un corte: la aprobación es de quien encarga la pieza.
- **Una plantilla.** Las marcas de Thorfinn y Askeladd son ejemplos medidos, no cuotas para el siguiente personaje.
