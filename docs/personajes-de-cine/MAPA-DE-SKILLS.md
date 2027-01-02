# Mapa de skills · personajes de cine y anime

Qué skill cargar en cada etapa y en cada momento de las referencias. Todos los enlaces van al `SKILL.md` de la skill. Vuelve a la [guía](README.md) para el flujo y el QA.

## Índice

1. [Cómo leer la columna «Estado»](#cómo-leer-la-columna-estado)
2. [Skills de la familia](#skills-de-la-familia)
3. [Arranque de la serie](#arranque-de-la-serie)
4. [Por etapa del flujo](#por-etapa-del-flujo)
5. [Gancho: los primeros tres segundos](#gancho-los-primeros-tres-segundos)
6. [Thorfinn, momento por momento](#thorfinn-momento-por-momento)
7. [Askeladd, momento por momento](#askeladd-momento-por-momento)
8. [Combinaciones que cuidar](#combinaciones-que-cuidar)
9. [Otras skills útiles para un retrato](#otras-skills-útiles-para-un-retrato)
10. [Registro del montaje de Askeladd V03c por escena](#registro-del-montaje-de-askeladd-v03c-por-escena)

## Cómo leer la columna «Estado»

| Estado | Significa |
|---|---|
| **Nombrada** | Los archivos de la referencia nombran esa skill en ese momento. Aplicado. |
| **Declarada** | El editor etiquetó la escena con esa skill en el código; consta en el [registro](#registro-del-montaje-de-askeladd-v03c-por-escena). Indica intención; no prueba que la técnica se vea. |
| **Serie** | Regla de arranque de la serie: se carga siempre. Aplicado. |
| **Sugerida** | Recomendación de esta guía por parecido de técnica. No consta que el corte de referencia se haya hecho con ella. |
| **Descartada** | Se probó en ese tramo y se rechazó. Aplicado. |

Antes de usar una skill sugerida, lee su `SKILL.md` y mira su ejemplo: confirma que la técnica es la que necesitas.

## Skills de la familia

Hechas a partir de los [ocho episodios medidos](REFERENCIAS.md). Son posteriores a Thorfinn y Askeladd: en esos montajes no se usaron.

| Si la voz… | Skill | Piezas |
|---|---|---|
| todavía no tiene skill asignada | [`director-de-personajes`](../../skills/director-de-personajes/SKILL.md) | `kit/director.py` elige; la tabla completa por intención está en [FLUJO.md](FLUJO.md#paso-3-la-intención-de-cada-frase) |
| apenas se va a planear | [`retrato-de-personaje`](../../skills/retrato-de-personaje/SKILL.md) | `kit/retrato.py` revisa el montaje |
| dice la idea completa en cuatro partes | [`frase-que-rodea-la-imagen`](../../skills/frase-que-rodea-la-imagen/SKILL.md) | `pj_marco` |
| enumera | [`lista-visual-que-crece`](../../skills/lista-visual-que-crece/SKILL.md) | `pj_escalera`, `pj_franjas`, `pj_casillas` |
| insiste o exagera | [`muros-de-palabra-con-ventanas`](../../skills/muros-de-palabra-con-ventanas/SKILL.md) | `pj_muro`, `pj_corrido` |
| acusa o junta defectos | [`lista-de-cargos-que-rueda`](../../skills/lista-de-cargos-que-rueda/SKILL.md) | `pj_cargos` |
| firma y pide algo | [`firma-y-posdata-de-serie`](../../skills/firma-y-posdata-de-serie/SKILL.md) | `pj_firma`, `pj_posdata` |

## Arranque de la serie

| Skill | Para qué | Estado |
|---|---|---|
| [`pro-editor-router`](../../skills/pro-editor-router/SKILL.md) | Elegir estilo y seguir el camino de guion a video | Serie |
| [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md) | Saber qué tratamientos pueden convivir en la misma pieza | Serie |
| [`preparar-material-propio`](../../skills/preparar-material-propio/SKILL.md) | Dejar el material en el formato final, con el personaje encuadrado | Serie |
| Gancho de texto apilado | Abrir con el texto en bloque | Serie. Es la skill local `gancho-texto-apilado`. Todavía no tiene `SKILL.md` en este repo; cuando exista, enlázalo aquí. Mientras tanto, las skills más cercanas están en [Gancho](#gancho-los-primeros-tres-segundos) |

## Por etapa del flujo

Todas **sugeridas**, salvo las de arranque y las dos de «Uniones», que el registro de Askeladd declara.

| Etapa | Skill | Qué aporta |
|---|---|---|
| Guion | [`estructuras-por-tipo-de-video`](../../skills/estructuras-por-tipo-de-video/SKILL.md) | Orden y duración de cada parte de un retrato |
| Material | [`preparar-material-propio`](../../skills/preparar-material-propio/SKILL.md) | Vertical nativo y mate de la figura |
| Voz | [`revision-pronunciacion-voz`](../../skills/revision-pronunciacion-voz/SKILL.md) | Nombres propios y sílabas repetidas en voz sintética |
| Mapeo de palabras | [`voz-a-palabras-json`](../../skills/voz-a-palabras-json/SKILL.md) | El segundo en que se dice cada palabra |
| Otro gancho | [`segundo-video-misma-voz`](../../skills/segundo-video-misma-voz/SKILL.md) | Un segundo video con la misma voz, sin generarla de nuevo |
| Plan de tramos | [`como-encajar-bloques`](../../skills/como-encajar-bloques/SKILL.md) | Qué va antes y después, cuánto dura y cómo se une |
| Armado | [`montaje-por-bloques`](../../skills/montaje-por-bloques/SKILL.md) | Une tramos de varias skills y avisa si algo no cuadra |
| Montaje a mano | [`montaje-cuadro-a-cuadro`](../../skills/montaje-cuadro-a-cuadro/SKILL.md) | Una escena propia por frase, con acabado de cine |
| Ritmo | [`recetas-de-ritmo-por-edl`](../../skills/recetas-de-ritmo-por-edl/SKILL.md) | Ráfagas, ecos y pausas sobre un montaje ya armado |
| Uniones | [`transiciones-generales-por-codigo`](../../skills/transiciones-generales-por-codigo/SKILL.md), [`transiciones-de-impacto`](../../skills/transiciones-de-impacto/SKILL.md) | Transición cuando el corte seco no alcanza |
| Color | [`look-duotono-por-plano`](../../skills/look-duotono-por-plano/SKILL.md) | Que planos de distinto origen peguen |
| Render | [`granja-render-por-tramos`](../../skills/granja-render-por-tramos/SKILL.md) | Rehacer solo los segundos corregidos |
| Música | [`musica-original-ace-step`](../../skills/musica-original-ace-step/SKILL.md) | Música propia con la caída en la palabra clave |
| Efectos y mezcla | [`diseno-sonoro-partitura`](../../skills/diseno-sonoro-partitura/SKILL.md), [`diseno-sonoro-por-cortes`](../../skills/diseno-sonoro-por-cortes/SKILL.md) | Qué suena, cuándo, dónde callar; efectos en los cortes |
| Revisión final | [`revision-y-exportacion-final`](../../skills/revision-y-exportacion-final/SKILL.md) | Orillas, letra, sonido, zonas que tapa la app y entrega sin metadatos |

## Gancho: los primeros tres segundos

| Momento | Aplicado | Skill | Estado |
|---|---|---|---|
| Thorfinn 0–7.0 | Sello «Vinland Saga» desde 0 y texto apilado desde 2.2 | `gancho-texto-apilado` (local) | **Nombrada**: el código del gancho carga su motor |
| Thorfinn 0–7.0 | Lo mismo, con skills de este repo | [`frase-apilada-tipografias`](../../skills/frase-apilada-tipografias/SKILL.md), [`ensayo-cinematico-titular-gotico`](../../skills/ensayo-cinematico-titular-gotico/SKILL.md) | Sugerida |
| Thorfinn 3.4 | Palabra en letra de tiza, roja y con brillo, dentro del bloque apilado | La hace el mismo motor del gancho. En este repo: [`cinematic-journal-handwriting`](../../skills/cinematic-journal-handwriting/SKILL.md) para la letra a mano; [`cinematographic-text`](../../skills/cinematographic-text/SKILL.md) para el resplandor | Sugerida |
| Thorfinn 2.2 y 3.0 | Cortes de imagen bajo el texto, que sigue en pantalla | [`recetas-de-ritmo-por-edl`](../../skills/recetas-de-ritmo-por-edl/SKILL.md), [`transiciones-de-impacto`](../../skills/transiciones-de-impacto/SKILL.md) | Sugerida |
| Askeladd 0–2.87 | Gancho apilado | `gancho-texto-apilado` (local), [`franjas-que-arman-la-toma`](../../skills/franjas-que-arman-la-toma/SKILL.md) | Declarada |
| Askeladd 2.87 | Corte a la reacción: el ojo se abre | [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md), [`preparar-material-propio`](../../skills/preparar-material-propio/SKILL.md) | Declarada |
| Askeladd 2.87 | Lo mismo, si quieres una transición | [`transiciones-generales-por-codigo`](../../skills/transiciones-generales-por-codigo/SKILL.md); [`portal-iris-zoom`](../../skills/portal-iris-zoom/SKILL.md) si la cámara además entra por el ojo | Sugerida |

## Thorfinn, momento por momento

Referencia aprobada y prioritaria. Tiempos en segundos, tomados de la lista de cortes del proyecto; la [guía](README.md#referencias) dice qué marcas están cotejadas. Ningún archivo de la referencia nombra una skill de este repo en estos momentos: todas son sugeridas.

| Marca | Aplicado | Skill | Estado |
|---|---|---|---|
| 9.3–10.8 | Gesto completo (hachazo); rojo en 8.4 y 10.2 | [`cinematic-journal-handwriting`](../../skills/cinematic-journal-handwriting/SKILL.md) (una palabra roja por idea) o [`montaje-tipografia-gigante`](../../skills/montaje-tipografia-gigante/SKILL.md) (palabra roja a cuadro) | Sugerida |
| 33–42.6 | Collage de papel | [`montaje-collage-papel`](../../skills/montaje-collage-papel/SKILL.md) | Sugerida |
| 43.3–43.9 | VHS y CRT | [`pantalla-analogica-tubo-vhs-codigo`](../../skills/pantalla-analogica-tubo-vhs-codigo/SKILL.md) para un plano en tubo; [`frase-en-tubo-crt`](../../skills/frase-en-tubo-crt/SKILL.md) si es una frase en la tele | Sugerida |
| 47.3–57.7 | Pesadilla en rojo | [`look-duotono-por-plano`](../../skills/look-duotono-por-plano/SKILL.md) | Sugerida |
| 72.9–77.9 | Archivo: Arendt | [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md), [`montaje-documental-archivo-tipografico`](../../skills/montaje-documental-archivo-tipografico/SKILL.md), [`camara-virtual-y-tarjetas`](../../skills/camara-virtual-y-tarjetas/SKILL.md) para mover la foto o el documento | Sugerida |
| 85.9–87.4 | Órbita | [`texto-y-escena`](../../skills/texto-y-escena/SKILL.md), pieza «En órbita» | Sugerida |
| 112 | Texto con resplandor; neón en 119.7–123.4 | [`cinematographic-text`](../../skills/cinematographic-text/SKILL.md) | Sugerida |
| 130 | Mosaico (sin cotejar) | [`zoom-infinito-mosaico`](../../skills/zoom-infinito-mosaico/SKILL.md) | Sugerida |
| 135.8 | Tres tarjetas reveladas por rectángulos | [`transicion-rectangulos-revelado`](../../skills/transicion-rectangulos-revelado/SKILL.md) | Sugerida |

## Askeladd, momento por momento

Tiempos en segundos del corte mudo, antes del ajuste a la locución. Las filas «Declarada» salen del [registro](#registro-del-montaje-de-askeladd-v03c-por-escena).

| Marca | Aplicado | Skill | Estado |
|---|---|---|---|
| 12.4–15.1 | Marco HUD en la emboscada, rechazado | [`edit-motivacional-hud-palabras`](../../skills/edit-motivacional-hud-palabras/SKILL.md), [`hud-y-diagramas-sobre-la-toma`](../../skills/hud-y-diagramas-sobre-la-toma/SKILL.md) | **Descartada** en este tramo. Son las skills de HUD del repo; no consta cuál se probó |
| 12.4–15.1 | Plano vertical con el nombre legible 35 cuadros | `soy-ese-direccion-artistica` (local) | Declarada |
| 12.4–15.1 | Lo mismo, con skills de este repo | [`preparar-material-propio`](../../skills/preparar-material-propio/SKILL.md) para el encuadre; [`piezas-de-union`](../../skills/piezas-de-union/SKILL.md) para el rótulo de nombre | Sugerida |
| 37.27–41.83 | Página de papel rasgado y tres tarjetas en diagonal | `soy-ese-montaje-papel` (local), [`montaje-tarjetas-apiladas`](../../skills/montaje-tarjetas-apiladas/SKILL.md) | Declarada |
| 37.27–41.83 | Lo mismo, con skills de este repo | [`montaje-collage-papel`](../../skills/montaje-collage-papel/SKILL.md), [`camara-virtual-y-tarjetas`](../../skills/camara-virtual-y-tarjetas/SKILL.md) | Sugerida |
| 55.37–58.03 | Confesión en tinta negra sobre el cielo | [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md) | Declarada |
| 60.73–62.23 | Respuesta manuscrita en neón | [`cinematic-journal-handwriting`](../../skills/cinematic-journal-handwriting/SKILL.md) | Declarada |
| 68.47–71.37 | Marco HUD con «CABEZA» y «CANUTO» cruzando el cuadro, retirado | [`edit-motivacional-hud-palabras`](../../skills/edit-motivacional-hud-palabras/SKILL.md) (su pieza de marco) | **Descartada** en este tramo; quedó sin escena propia en el corte |
| 68.47–75.0 | «CANUTO» y «GALES» fijos y enteros, cada uno sobre su fondo (corte mudo) | [`montaje-biografia-texto-grande`](../../skills/montaje-biografia-texto-grande/SKILL.md), [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md), [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md) | Declarada |
| 68.47–75.0 | Control de orillas y contraste | [`revision-y-exportacion-final`](../../skills/revision-y-exportacion-final/SKILL.md) | Sugerida |
| 131.37–132.5 | Firma | [`pro-editor-router`](../../skills/pro-editor-router/SKILL.md), [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md); sin pieza de skill: texto sobre negro | Declarada |
| 132.5–139.67 | CTA en cartel | [`recomendacion-dia-n-cartel`](../../skills/recomendacion-dia-n-cartel/SKILL.md) | Declarada |
| 131.37–139.67 | Cierre, otras opciones | [`portadas-y-cierres`](../../skills/portadas-y-cierres/SKILL.md), [`piezas-de-union`](../../skills/piezas-de-union/SKILL.md) | Sugerida |

El HUD queda descartado **en esos dos tramos**, no en la serie: el motivo fue que competía con la acción y, en 68.47, que cortaba un nombre. La lista de cortes de Thorfinn anota un marco óptico sin rótulos en 23.1–25.1. Si un episodio lo pide, vuelve a pasar por el control «Adorno» del [QA](README.md#4-controles-por-marca).

## Combinaciones que cuidar

**Recomendación**, con una observación aplicada.

- El `SKILL.md` de [`cinematographic-text`](../../skills/cinematographic-text/SKILL.md) pide no juntarla con [`montaje-collage-papel`](../../skills/montaje-collage-papel/SKILL.md) ni con `comic-edit`. En las dos referencias papel y texto cinematográfico conviven en la misma pieza, pero **nunca en tramos contiguos**. Thorfinn tiene papel en 33–42.6 y neón en 119.7–123.4. En Askeladd el registro declara `cinematographic-text` en 27.6, 75.0 y 116.9, y papel (con la skill local de la serie) en 20.4–24.6, 37.27–41.83 y 86.63–90.83: lo más cerca que están es 3 segundos, con dos planos en medio. Deja al menos dos planos entre uno y otro.
- Un look analógico va **por plano** ([`pantalla-analogica-tubo-vhs-codigo`](../../skills/pantalla-analogica-tubo-vhs-codigo/SKILL.md)). [`vhs-filtros-analogicos`](../../skills/vhs-filtros-analogicos/SKILL.md) envejece el video ya montado; úsala solo si todo el tramo lo pide.
- Antes de sumar un tratamiento nuevo, consulta [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md) y decide la unión con [`como-encajar-bloques`](../../skills/como-encajar-bloques/SKILL.md).

## Otras skills útiles para un retrato

Las cuatro primeras están **declaradas** en el registro de Askeladd; las dos últimas son **sugeridas** y no aparecen en las referencias.

| Skill | Cuándo | Estado |
|---|---|---|
| [`cinematic-text-behind-character`](../../skills/cinematic-text-behind-character/SKILL.md) | Frase enorme detrás del personaje | Declarada en Askeladd 8.93 y 82.2 |
| [`transicion-rectangulos-revelado`](../../skills/transicion-rectangulos-revelado/SKILL.md) | Ventanas que revelan el plano siguiente, propia de edits de anime | Declarada en Askeladd 65.0 |
| [`montaje-tarjetas-apiladas`](../../skills/montaje-tarjetas-apiladas/SKILL.md) | Ráfaga de planos con la cara alineada | Declarada en Askeladd 39.37 |
| [`video-ensayo-perfil-biografico`](../../skills/video-ensayo-perfil-biografico/SKILL.md) | Perfil de cortes rápidos con texto mínimo | Declarada en Askeladd 11.0 |
| [`insertos-generados`](../../skills/insertos-generados/SKILL.md) | La voz dice algo abstracto y no hay plano de la obra | Sugerida |
| [`subtitulo-acumulativo-centrado`](../../skills/subtitulo-acumulativo-centrado/SKILL.md) | Subtítulo discreto para los tramos sin texto grande | Sugerida |

## Registro del montaje de Askeladd V03c por escena

Tiempos en segundos antes del ajuste a la locución. El registro identifica las técnicas declaradas por el editor. Para verificar el resultado, revisa en movimiento la entrada, la permanencia y la salida de cada efecto. En el corte con voz se recompusieron los nombres de Canuto y Gales: las filas 68.47–71.37 y 71.37–75.0 describen el corte mudo, y la composición que las sustituye en el corte con voz no tiene registro de skills.

Cómo leerlo:

- Son etiquetas **declaradas** (ver [Estado](#cómo-leer-la-columna-estado)), una fila por escena, 54 en total.
- El corte con voz conserva la duración y los puntos 0, 11.0 y 96.0; los demás tiempos se desplazan.
- Diez escenas no usan ninguna pieza de skill: son planos limpios o texto simple, y su etiqueta nombra el criterio con que se decidieron, no un efecto. Son 4.93–7.07, 29.37–30.9, 55.37–58.03, 58.03–60.73, 68.47–71.37, 90.83–96.0, 99.4–103.77, 122.53–124.53, 127.4–131.37 y 131.37–132.5.
- `edit-motivacional-hud-palabras` estaba en la lista del montaje y quedó sin escena propia.

| Segundos | Bloque | Técnicas del registro |
|---|---|---|
| 0.0–2.87 | P01 | `gancho-texto-apilado` (local), [`franjas-que-arman-la-toma`](../../skills/franjas-que-arman-la-toma/SKILL.md), [`pro-editor-router`](../../skills/pro-editor-router/SKILL.md) |
| 2.87–3.83 | P01 | [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md), [`preparar-material-propio`](../../skills/preparar-material-propio/SKILL.md) |
| 3.83–4.93 | P01 | [`reel-simbolo-match-cut`](../../skills/reel-simbolo-match-cut/SKILL.md), [`montaje-tipografia-gigante`](../../skills/montaje-tipografia-gigante/SKILL.md) |
| 4.93–7.07 | P01 | [`pro-editor-router`](../../skills/pro-editor-router/SKILL.md), [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md) |
| 7.07–8.93 | P01 | [`kinetic-typography-video-ensayo`](../../skills/kinetic-typography-video-ensayo/SKILL.md), [`texto-y-escena`](../../skills/texto-y-escena/SKILL.md) |
| 8.93–11.0 | P01 | [`cinematic-text-behind-character`](../../skills/cinematic-text-behind-character/SKILL.md), [`franjas-que-arman-la-toma`](../../skills/franjas-que-arman-la-toma/SKILL.md) |
| 11.0–12.4 | P02 | [`video-ensayo-perfil-biografico`](../../skills/video-ensayo-perfil-biografico/SKILL.md) |
| 12.4–15.1 | P02 | `soy-ese-direccion-artistica` (local) |
| 15.1–18.4 | P02 | [`franjas-que-arman-la-toma`](../../skills/franjas-que-arman-la-toma/SKILL.md), [`escenas-hipercorte-catalogo`](../../skills/escenas-hipercorte-catalogo/SKILL.md) |
| 18.4–20.4 | P02 | [`escenas-hipercorte-catalogo`](../../skills/escenas-hipercorte-catalogo/SKILL.md) |
| 20.4–24.6 | P02 | [`subtitulo-repartido-en-pantalla`](../../skills/subtitulo-repartido-en-pantalla/SKILL.md), `soy-ese-montaje-papel` (local), [`montaje-biografia-texto-grande`](../../skills/montaje-biografia-texto-grande/SKILL.md) |
| 24.6–26.0 | P02 | [`montaje-tipografia-gigante`](../../skills/montaje-tipografia-gigante/SKILL.md) |
| 26.0–27.6 | P02 | [`montaje-documental-archivo-tipografico`](../../skills/montaje-documental-archivo-tipografico/SKILL.md) |
| 27.6–29.37 | P02 | [`cinematographic-text`](../../skills/cinematographic-text/SKILL.md) |
| 29.37–30.9 | P02 | [`transiciones-de-impacto`](../../skills/transiciones-de-impacto/SKILL.md), [`escenas-hipercorte-catalogo`](../../skills/escenas-hipercorte-catalogo/SKILL.md) |
| 30.9–31.6 | P02 | [`siluetas-alto-contraste`](../../skills/siluetas-alto-contraste/SKILL.md), [`siluetas-tipografia-experimental`](../../skills/siluetas-tipografia-experimental/SKILL.md) |
| 31.6–33.0 | P02 | [`siluetas-alto-contraste`](../../skills/siluetas-alto-contraste/SKILL.md) |
| 33.0–35.3 | P03 | [`montaje-biografia-texto-grande`](../../skills/montaje-biografia-texto-grande/SKILL.md) |
| 35.3–36.27 | P03 | [`edit-motivacional-palabra-gotica`](../../skills/edit-motivacional-palabra-gotica/SKILL.md) |
| 36.27–37.27 | P03 | [`kinetic-typography-video-ensayo`](../../skills/kinetic-typography-video-ensayo/SKILL.md) |
| 37.27–39.37 | P03 | `soy-ese-montaje-papel` (local), [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md) |
| 39.37–41.83 | P03 | [`montaje-tarjetas-apiladas`](../../skills/montaje-tarjetas-apiladas/SKILL.md), `soy-ese-montaje-papel` (local) |
| 41.83–43.27 | P03 | [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md) |
| 43.27–45.0 | P03 | [`franjas-que-arman-la-toma`](../../skills/franjas-que-arman-la-toma/SKILL.md) |
| 45.0–49.53 | P04 | [`frase-apilada-tipografias`](../../skills/frase-apilada-tipografias/SKILL.md), `gancho-texto-apilado` (local) |
| 49.53–52.6 | P04 | [`frase-en-tubo-crt`](../../skills/frase-en-tubo-crt/SKILL.md), [`pantalla-analogica-tubo-vhs-codigo`](../../skills/pantalla-analogica-tubo-vhs-codigo/SKILL.md) |
| 52.6–55.37 | P04 | [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md), [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md) |
| 55.37–58.03 | P04 | [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md) |
| 58.03–60.73 | P04 | [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md), [`pro-editor-router`](../../skills/pro-editor-router/SKILL.md) |
| 60.73–62.23 | P04 | [`cinematic-journal-handwriting`](../../skills/cinematic-journal-handwriting/SKILL.md) |
| 62.23–65.0 | P04 | [`texto-y-escena`](../../skills/texto-y-escena/SKILL.md) |
| 65.0–68.47 | P05 | [`ensayo-cinematico-titular-gotico`](../../skills/ensayo-cinematico-titular-gotico/SKILL.md), [`transicion-rectangulos-revelado`](../../skills/transicion-rectangulos-revelado/SKILL.md) |
| 68.47–71.37 | P05 | [`montaje-biografia-texto-grande`](../../skills/montaje-biografia-texto-grande/SKILL.md), [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md) |
| 71.37–75.0 | P05 | [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md), [`montaje-biografia-texto-grande`](../../skills/montaje-biografia-texto-grande/SKILL.md) |
| 75.0–79.8 | P06 | [`cinematographic-text`](../../skills/cinematographic-text/SKILL.md), [`cinematic-journal-handwriting`](../../skills/cinematic-journal-handwriting/SKILL.md) |
| 79.8–82.2 | P06 | [`subtitulo-palabra-cambia-tipografia`](../../skills/subtitulo-palabra-cambia-tipografia/SKILL.md) |
| 82.2–84.77 | P06 | [`texto-y-escena`](../../skills/texto-y-escena/SKILL.md), [`cinematic-text-behind-character`](../../skills/cinematic-text-behind-character/SKILL.md) |
| 84.77–85.37 | P06 | [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md) |
| 85.37–86.63 | P06 | [`transiciones-de-impacto`](../../skills/transiciones-de-impacto/SKILL.md), [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md) |
| 86.63–90.83 | P06 | `soy-ese-montaje-papel` (local), [`montaje-biografia-texto-grande`](../../skills/montaje-biografia-texto-grande/SKILL.md) |
| 90.83–96.0 | P07 | [`pro-editor-router`](../../skills/pro-editor-router/SKILL.md), [`preparar-material-propio`](../../skills/preparar-material-propio/SKILL.md) |
| 96.0–99.4 | P08 | [`historia-con-evidencia`](../../skills/historia-con-evidencia/SKILL.md), [`preparar-material-propio`](../../skills/preparar-material-propio/SKILL.md) |
| 99.4–103.77 | P08 | [`montaje-biografia-texto-grande`](../../skills/montaje-biografia-texto-grande/SKILL.md) |
| 103.77–106.0 | P08 | [`subtitulo-palabra-detras`](../../skills/subtitulo-palabra-detras/SKILL.md) |
| 106.0–109.17 | P09 | [`ensayo-cinematico-titular-gotico`](../../skills/ensayo-cinematico-titular-gotico/SKILL.md) |
| 109.17–112.83 | P09 | [`montaje-palabra-centrada-viaje`](../../skills/montaje-palabra-centrada-viaje/SKILL.md) |
| 112.83–116.9 | P09 | [`texto-y-escena`](../../skills/texto-y-escena/SKILL.md) |
| 116.9–120.03 | P09 | [`cinematographic-text`](../../skills/cinematographic-text/SKILL.md) |
| 120.03–122.53 | P09 | [`cinematic-journal-handwriting`](../../skills/cinematic-journal-handwriting/SKILL.md) |
| 122.53–124.53 | P09 | [`pro-editor-router`](../../skills/pro-editor-router/SKILL.md) |
| 124.53–127.4 | P09 | [`transiciones-generales-por-codigo`](../../skills/transiciones-generales-por-codigo/SKILL.md), [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md) |
| 127.4–131.37 | P10 | [`pro-editor-router`](../../skills/pro-editor-router/SKILL.md), [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md) |
| 131.37–132.5 | P10 | [`pro-editor-router`](../../skills/pro-editor-router/SKILL.md), [`que-estilos-combinan`](../../skills/que-estilos-combinan/SKILL.md) |
| 132.5–139.67 | P10 | [`recomendacion-dia-n-cartel`](../../skills/recomendacion-dia-n-cartel/SKILL.md) |
