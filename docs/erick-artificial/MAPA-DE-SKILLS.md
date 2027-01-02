# Qué skill usar para cada frase

Lee qué **hace** la frase y busca su renglón. La primera opción es la que mejor encaja con el estilo; las otras sirven para no repetirte.

Las escenas `v.…` viven en el motor de [`corto-neon-terminal`](../../skills/corto-neon-terminal/SKILL.md). Las `datos.…` se piden con `v.dato(t, fin, datos.embudo, …)` y las `trazo2.…` con `v.escena(t, fin, trazo2.margen, …)`. Las que empiezan con `co_`, `ci_`, `ea_`, `te_`, `hd_` son piezas de un EDL: se renderizan aparte y entran como un clip más.

## El núcleo: las siete que se usan siempre

| Skill | Qué aporta | Cuánto |
|---|---|---|
| [`corto-neon-terminal`](../../skills/corto-neon-terminal/SKILL.md) | El motor: recorte, bloques de letra, cifras, neón, ráfagas, subtítulo, mezcla y cierre | todo el video |
| [`texto-hecho-de-codigo`](../../skills/texto-hecho-de-codigo/SKILL.md) | La palabra del video, formada con símbolos | 1 o 2 veces |
| [`palabra-ciclo-tipografias-neon`](../../skills/palabra-ciclo-tipografias-neon/SKILL.md) | Un nombre que prueba tipografías, con golpe en negativo | 1 vez |
| [`escenas-neon-de-datos`](../../skills/escenas-neon-de-datos/SKILL.md) | 24 dibujos para relaciones que no se filman | 2 a 4 |
| [`modo-terminal-y-monitores`](../../skills/modo-terminal-y-monitores/SKILL.md) | Consola, chat, muro, alertas | 4 a 7 si el tema es de máquinas; 0 a 2 si no |
| [`laminas-tecnicas-y-planos-propios`](../../skills/laminas-tecnicas-y-planos-propios/SKILL.md) | El concepto dibujado y tomas sin problema de licencia | 3 a 5 |
| [`pantalla-analogica-tubo-vhs-codigo`](../../skills/pantalla-analogica-tubo-vhs-codigo/SKILL.md) | Un plano en cinta, en tubo o hecho de código | 1 a 3 |

## Por lo que hace la frase

| La voz… | Primera opción | Para variar |
|---|---|---|
| **abre con un hecho raro** | `v.recorta` + palabra gigante | `v.tele` que se enciende con la cifra · `v.codigo` |
| **dice una cifra** | `v.cifra` | `datos.contador` · `v.neon` si es la que se queda |
| **dice una cantidad enorme** | `v.combinaciones` | `v.muro` · `datos.rejilla` («de cien, nueve») |
| **presenta un nombre** | `v.ciclo` | `ci_ciclo` con remate · `v.neon` |
| **nombra el concepto** | `v.neon` | `v.codigo` · `co_lluvia` |
| **compara dos cosas** | `datos.versus` | `trazo2.pista` · `trazo2.dos_caminos` |
| **cuenta pasos u órdenes** | `v.consola` | `datos.tarjetas` · `datos.linea_tiempo` |
| **cita una conversación** | `v.dialogo` | `v.consola` con `"W"` |
| **dice que algo falla o se cae** | `datos.grafica` · `datos.ventanas` | `v.consola` con `falla=t` |
| **dice que algo se atora** | `datos.embudo` | `datos.tablero` |
| **dice que algo se desvía** | `datos.deriva` | `datos.partitura` |
| **habla de permisos** | `trazo2.llavero` · `v.alertas` | `trazo2.candados` · `datos.puerta` |
| **habla de dinero o margen** | `trazo2.margen` | `datos.contador` con `pre="$"` |
| **habla de medir mal** | `trazo2.medida` | `datos.entre_fotos` |
| **dice que uno coordina a muchos** | `datos.enjambre` | `datos.ruteo` |
| **dice que se borró o se ocultó** | `v.borrado` · `v.expediente` | `datos.triturar` |
| **encuentra algo escondido** | `datos.apilar` | `datos.deducir` · `v.cifra_clip` |
| **va al pasado o a una grabación** | `v.vhs` · `v.casete` | `ea_tubo` |
| **muestra que alguien vigila** | `hd_vigilancia` · `hd_rastreo` ([`hud-y-diagramas-sobre-la-toma`](../../skills/hud-y-diagramas-sobre-la-toma/SKILL.md)) | `v.tubo` |
| **dice una frase para citar** | `v.bloque` | `te_escalera` o `te_remate` ([`texto-y-escena`](../../skills/texto-y-escena/SKILL.md)) |
| **aterriza en tu negocio** | `v.clip` a color, tres tomas | `v.toma` con la frase encima |
| **acelera antes de un golpe** | `v.relampago` · `v.rafaga` | — |
| **pregunta y se despide** | `v.cierre` | — |

## De apoyo

| Necesitas… | Skill |
|---|---|
| Recortar y encuadrar a la persona del gancho | [`preparar-material-propio`](../../skills/preparar-material-propio/SKILL.md) |
| Una transición que no trae el motor | [`transiciones-generales-por-codigo`](../../skills/transiciones-generales-por-codigo/SKILL.md) |
| Que un montaje parejo agarre ritmo | [`recetas-de-ritmo-por-edl`](../../skills/recetas-de-ritmo-por-edl/SKILL.md) |
| Enseñar una app sin grabarla | [`interfaz-simulada-recorrido`](../../skills/interfaz-simulada-recorrido/SKILL.md) |
| Decidir qué debe sonar y dónde callar | [`diseno-sonoro-partitura`](../../skills/diseno-sonoro-partitura/SKILL.md) |
| Un episodio especial, con escena propia en cada frase | [`montaje-cuadro-a-cuadro`](../../skills/montaje-cuadro-a-cuadro/SKILL.md) |
| Otro registro oscuro para variar un episodio | [`montaje-documental-hipercorte`](../../skills/montaje-documental-hipercorte/SKILL.md) · [`kinetic-typography-video-ensayo`](../../skills/kinetic-typography-video-ensayo/SKILL.md) |

## Las que no van con esta cuenta

| Skill | Por qué |
|---|---|
| `montaje-collage-papel`, `cuaderno-mapa-mental-dibujado`, `animacion-papel-rojo-negro` | fondo claro o de papel |
| `ensayo-visual-objetos-tipografia` | fondo gris claro |
| `reel-animacion-ilustrada`, `comic-edit` | tono infantil o de historieta |
| `edit-motivacional-palabra-gotica`, `reels-motivacionales` | tono de frase motivacional |

## Lo que pide una raya, no se usa

La casa [prohíbe tachar, subrayar, encerrar y señalar con flecha](../REGLAS-VISUALES.md). En este flujo eso significa: `v.ciclo` **sin** `rompe`, `v.podio` **sin** `sello`, nada de `tin="rasgado"` al salir de una escena de letra (la rasgadura cruza la palabra), y el énfasis siempre en color, peso, tamaño o luz. `v.expediente` tapa renglones con barras porque esa es la historia (algo censurado); no sirve para resaltar.
