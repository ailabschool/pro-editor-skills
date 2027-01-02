---
name: pro-editor-router
description: Úsala al empezar cualquier edición de video por código que deba verse como la de un editor profesional (reels, documentales cortos, explicativos de corte rápido), para elegir el estilo y cargar las skills de técnica del repo PRO EDITOR SKILLS.
---

# Pro Editor: por dónde empezar

> **Regla para cualquier skill que elijas: sin rayas.** Prohibido tachar, subrayar, encerrar en un círculo o señalar con flecha para marcar algo. El énfasis va en color, peso, tamaño, luz o encuadre. Antes de renderizar: `python3 kit/sin_rayas.py carpeta/`. Ver [REGLAS-VISUALES.md](../../docs/REGLAS-VISUALES.md).

1. **¿Hay un video de referencia nuevo?** Carga `ingenieria-inversa-video-a-skill` y conviértelo en skills antes de editar.
2. **¿El pedido se parece a un estilo ya medido?** Carga la skill de estilo; ella dice qué técnicas usar.
3. **¿Solo falta una técnica?** Carga la skill de técnica.
4. **¿No sabes cómo se ve cada una?** Mira la lámina de abajo. En movimiento y en los dos formatos: `docs/FORMATOS.md`. Las 30 ediciones completas: `docs/PARTITURAS.md`. Enséñasela a quien pide el video: elegir viendo es más rápido que elegir leyendo.

![Un cuadro real de cada skill visual, con su nombre](../../docs/galeria/todas.jpg)

## El camino completo, de un guion a un video publicable

Las skills de estilo solo hacen la imagen. Para que alguien que llega con su guion y su material termine con un video que se puede publicar, el orden es este; no te saltes pasos ni entregues con una FALLA abierta.

| Paso | Qué haces | Con qué |
|---|---|---|
| 1 | Elegir el estilo | la tabla de abajo |
| 2 | Comprobar que tu máquina reproduce la referencia | `python3 scripts/kit/verificar.py scripts/examples/<ejemplo>` de la skill elegida |
| 3 | Dejar tu material en el formato del video final (y el mate de la persona si la skill lo usa) | `preparar-material-propio` |
| 4 | Sacar el `palabras.json` de la voz, corregido con el guion | `voz-a-palabras-json` |
| 5 | Copiar el `build_edl.py` del ejemplo y cambiar solo contenido: textos, clips, tiempos | la skill de estilo |
| 6 | Mirar una hoja de cuadros antes del render completo | `proedit.py tu_edl.json --sheet hoja.jpg --every 12` |
| 7 | Renderizar | `proedit.py tu_edl.json video.mp4` |
| 6b | Si el video lleva más de un estilo o necesita datos, citas o cierre: arma un `montaje.json` y resuelve sus avisos | `montaje-por-bloques` (criterio: `que-estilos-combinan`, `como-encajar-bloques`) |
| 7c | Si el montaje se siente parejo: recetas de ritmo sobre el EDL; si una unión pide transición: `tin` general | `recetas-de-ritmo-por-edl` · `transiciones-generales-por-codigo` |
| 7b | Opcional: look analógico sobre el MP4 ya renderizado (antes del sonido y de los subtítulos chicos) | `vhs-filtros-analogicos` |
| 8 | Poner sonido que sigue los cortes; mezclar voz y música | `diseno-sonoro-por-cortes` |
| 9 | Revisar el archivo final y exportar para redes, sin metadatos | `revision-y-exportacion-final` |

| Si piden… | Carga |
|---|---|
| convertir una voz grabada en el `palabras.json` que piden las skills de subtítulo, o repararlo | `voz-a-palabras-json` |
| preparar videos de celular o fotos propias: formato, encuadre en la persona, ritmo constante, mate | `preparar-material-propio` |
| una transición entre dos planos (iris de color, fuga de luz, papel rasgado, mancha, garabatos, persiana, radial, tapa, temblor) en cualquier estilo | `transiciones-generales-por-codigo` |
| texto que convive con la imagen: detrás de la persona o del horizonte, hueco, en órbita, relleno de video, lista que se acumula, tachado, de recorte, remate en cursiva | `texto-y-escena` |
| datos encima de un plano: HUD de cámara, rastreo con coordenadas, geometría, neón a mano, cintillo de noticia, segundo video en recuadro, ráfaga de titulares | `hud-y-diagramas-sobre-la-toma` |
| juntar en un video partes de varias skills, o meter piezas de apoyo entre planos | `montaje-por-bloques` |
| saber qué estilos se pueden mezclar y cuáles no | `que-estilos-combinan` |
| decidir qué va antes o después, cuánto dura cada parte o cómo se unen | `como-encajar-bloques` |
| no saber en qué orden contar un tutorial, biografía, noticia, venta, documental… | `estructuras-por-tipo-de-video` |
| una cifra, comparación, barras o línea de tiempo con el estilo del montaje | `piezas-de-datos` |
| una cita, pregunta, lista, definición o capítulo con el estilo del montaje | `piezas-de-voz` |
| un puente entre dos partes, tarjeta con foto, rótulo de nombre o cierre | `piezas-de-union` |
| mostrar una app, un proceso o un antes y después sin grabar pantalla | `interfaz-simulada-recorrido` |
| portada, cortinilla de episodio, cartel, presentación de producto o cierre con marca | `portadas-y-cierres` |
| la voz dice algo abstracto y no hay imagen: insertos dibujados por código | `insertos-generados` |
| darle ritmo a un montaje ya armado: ráfaga, parpadeo de dos planos, insertos relámpago, segunda vuelta, cierre que repite el gancho, un corte por frase | `recetas-de-ritmo-por-edl` |
| pieza de pura tipografía que se teclea, con matriz de puntos, capturas de sitios, llamas, cohete | `tecleo-matriz-de-puntos` |
| poner efectos de sonido en los cortes, mezclar voz y música, dejar el volumen para redes | `diseno-sonoro-por-cortes` |
| revisar el MP4 final (negro, congelado, texto cortado, zonas de la app, volumen), exportarlo y quitarle los metadatos | `revision-y-exportacion-final` |
| un corto con acabado de cine donde cada frase tiene su escena, montado como módulos de Python; rehacer solo unos cuadros | `montaje-cuadro-a-cuadro` |
| otro video con una voz que ya existe, con otro gancho y sin generarla de nuevo | `segundo-video-misma-voz` |
| darle a un video ya montado look de tele de tubo, VHS, monitor ámbar, glitch en los cortes, grano o fugas de luz (looks `als-…` de Ai Lab School; filtros de VHS Productions, MIT) | `vhs-filtros-analogicos` |
| osciloscopio filmado en un cuarto oscuro donde un haz cian dibuja figuras y un mensaje | `osciloscopio-mensaje` |
| dilemas, escenarios hipotéticos, datos y alertas en una pantalla de tubo ámbar, sola o dentro de un pupitre retrofuturista; también presenta o proyecta un video tuyo (solo 16:9) | `curso-pupitre-dilema` |
| frases que hablan al espectador en letra blanca sobre un tubo de tele, con estática | `frase-en-tubo-crt` |
| créditos, cortinillas o explicativos animados a puro código en un monitor ámbar: figuras dibujadas de barras encendidas y texto de matriz tecleado, sin video | `monitor-fosforo-ambar` |
| aperturas, créditos o cortinillas con metraje como pantalla de monitor ámbar a cuadro completo: video hecho de barras de luz, palabra grande y rótulo tecleado | `video-en-barras-de-fosforo` |
| datamosh abstracto: un motivo central que se transforma sin cuadro clave, con color y textura rotos | `datamosh-macrobloques` |
| una toma filmada vuelta nube de puntos 3D que la cámara rodea; memoria, recuerdo, escaneo | `toma-en-nube-de-puntos` |
| concierto o baile redibujado a mano, con un mundo de crayón distinto cada pocos cuadros | `rotoscopia-garabato` |
| decenas de piezas gráficas (grabados, fotocopias, letras) que se apilan al centro y se van hasta dejar una | `pila-de-fotos-que-crece` |
| videocámara de cinta con la pantallita abierta: menús, batería, fallas en bloques y contenido dentro de la pantalla | `visor-de-videocamara` |
| paisaje luminoso que se arma a corte seco con figura recortada, franjas y ventanas | `franjas-que-arman-la-toma` |
| comercial deportivo gráfico en blanco y negro puros, con un solo objeto rojo que se enciende | `deporte-monocromo-un-acento` |
| varias personas en mundos de un solo color, cruzadas por gesto y dirección, sin texto | `mundos-de-color` |
| un video de Erick Artificial, de principio a fin | la guía [`docs/erick-artificial`](../../docs/erick-artificial/README.md) (flujo, montajes, mapa de skills y plantilla), sobre `corto-neon-terminal` |
| un corto o reel completo desde una voz, estilo Matrix/neón: letra que se escribe, persona recortada, cifras, monitores y cierre con llamado | `corto-neon-terminal` |
| empezar un video de un personaje de cine, serie o anime: qué skill va en cada tramo, con opciones que se ven y sin repetir episodios anteriores | `director-de-personajes` |
| el retrato narrado de un personaje de cine, serie o anime: estructura, identidad visual y qué pieza usar para cada frase | `retrato-de-personaje` |
| una frase que rodea la imagen por sus cuatro lados, un lado por golpe de voz | `frase-que-rodea-la-imagen` |
| enumerar con imágenes vivas: zigzag con rótulos, franjas a la vez con su frase o casillas que se vuelven palabra | `lista-visual-que-crece` |
| una palabra repetida que llena el cuadro, o renglones que corren, con ventanas de video encima | `muros-de-palabra-con-ventanas` |
| una lista larga que rueda como créditos junto a un retrato fijo: acusaciones, defectos, pretextos | `lista-de-cargos-que-rueda` |
| cerrar un episodio de una serie: silencio, frase que firma y posdata «Ah, antes de que se me olvide» | `firma-y-posdata-de-serie` |
| texto como código: lluvia de símbolos que forma una palabra, frase que se descifra, persona hecha de código, transición por código | `texto-hecho-de-codigo` |
| una palabra que cambia de tipografía en cada golpe sobre negro, con pixel, guiones, destello en negativo y remate gigante | `palabra-ciclo-tipografias-neon` |
| una idea que no se puede filmar (crece, se atora, se reparte, se desvía) dibujada en neón: 24 escenas | `escenas-neon-de-datos` |
| un plano (no el video entero) en monitor de tubo, cinta VHS con contador o hecho de código; transición de cambio de canal, tubo que se apaga, cinta que se desgarra | `pantalla-analogica-tubo-vhs-codigo` |
| lo que pasa adentro de una computadora: consola, chat con un agente, muro de monitores, alertas, datos que se borran; o sonido real por escena (9:16) | `modo-terminal-y-monitores` |
| explicar una idea con un dibujo técnico que se traza, o una toma de servidores, código, planetas o agujero negro sin depender de un banco (9:16) | `laminas-tecnicas-y-planos-propios` |
| saber si los clips de Mixkit de un video permiten uso comercial, si se repiten o si hay uno que no conviene | `licencias-de-clips` |
| editar un video completo con este montaje (todo en uno, instalable) | `montaje-documental-hipercorte` |
| un ensayo documental de hipercorte **completo**, con la edición medida de un video entero (30 partituras: cortes, transiciones, color, sonido), con otro tema y en 16:9 o 9:16 | `hipercorte-editorial-partituras` |
| una historia real de ciencia, tecnología o IA contada con documentos y archivo, estilo propio | `historia-con-evidencia` |
| la historia de un fundador o una startup al ritmo de la voz | `historia-de-fundador-a-la-voz` |
| efectos y música original que siguen cada transición del EDL, con voz a −14 LUFS | `diseno-sonoro-partitura` |
| explicativo o noticia con voz en off donde cada palabra entra justo cuando se dice, en racimo junto al sujeto, con ventanas, una palabra enorme y una idea dibujada por frase (escenas como funciones de Python, sin EDL) | `montaje-racimo-palabra-exacta` |
| música original generada en la computadora (ACE-Step), medirla contra referencias, poner la caída en la palabra clave | `musica-original-ace-step` |
| una sigla o marca que la voz sintética dice raro o con una sílaba repetida, o revisar una voz antes de publicar | `revision-pronunciacion-voz` |
| un render que tarda, se corta o hay que rehacer solo en parte; llevarlo a otra computadora | `granja-render-por-tramos` |
| siluetas, ojos, manos o caminantes rellenos de texturas fractales que cambian cada cuadro (estilo «relleno fractal», ref. DdRkI5hMu64) | `montaje-relleno-fractal` |
| collage sobre papel crema: fotos y video en marcos que cambian por corte, letra a mano, garabatos, recortes rasgados, personajes de papel (ref. DfsWa0dpXb5) | `montaje-collage-papel` |
| «como el reel de la carrera de la IA», documental de corte rápido con archivo, texto mínimo al centro, 16:9 o 9:16 | `edit-documental-hipercorte` |
| subtítulo de una línea que se arma palabra por palabra | `subtitulo-acumulativo-centrado` |
| subtítulo con el texto repartido en distintas partes de la pantalla, palabras de tamaños mezclados en cascada o renglones (ref. DdNV-5dRAqI, Df_HqhsOl46) | `subtitulo-repartido-en-pantalla` |
| lo mismo y además una palabra clave que cambia de tipografía muchas veces (ref. DdNV-5dRAqI) | `subtitulo-palabra-cambia-tipografia` |
| destellos, negativos, losetas, empujes, pixelado, disolvencias | `transiciones-de-impacto` |
| color por plano, duotonos, viñeta, acabado | `look-duotono-por-plano` |
| mover cámara sobre fotos, capturas o documentos; tarjetas; pantalla partida | `camara-virtual-y-tarjetas` |
| contador, fechas gigantes, logotipo que se construye, HUD, barras, cierre | `graficos-contador-marca-datos` |
| una escena concreta: campo 3D de fórmulas, tarjeta CRT, zambullida, túnel con tarjetas, split-flap, símbolo que gira, pantalla virtual 3D, muro de tarjetas, muro duotono con recortes, match cut de círculos, tarjeta con esquinas, HUD, tablero | `escenas-hipercorte-catalogo` |
| palabras rojas gigantes que llenan el cuadro, montaje rápido en tungsteno, destellos de 1 cuadro | `montaje-tipografia-gigante` |
| video-ensayo de cabeza parlante con el texto en distintas partes del cuadro e hipercortes de apoyo cada 1–3 s (ref. DbDyLzSRqMI) | `montaje-cabeza-parlante-cortes` |
| B-roll de viaje con una sola palabra blanca al centro | `montaje-palabra-centrada-viaje` |
| ráfaga de match cuts con la cara alineada o tarjetas que se acomodan en pantalla | `montaje-tarjetas-apiladas` |
| texto tipo neón, golpes de una palabra, bloque serif + sans que se arma | `cinematographic-text` |
| frase enorme detrás de la persona («character edit») | `cinematic-text-behind-character` |
| explicativo dibujado en rojo y negro sobre papel arrugado | `animacion-papel-rojo-negro` |
| mini-biografía 16:9 con texto sans gigante y archivo | `montaje-biografia-texto-grande` |
| blanco y negro con un color, fotos que se deshacen en partículas, tinta | `tinta-particulas-tipografia` |
| motion typography retro editorial con tarjetas de color plano | `motion-tipografia-retro-editorial` |
| mini-documental de archivo de los 50–60 con virado por plano | `montaje-documental-archivo-tipografico` |
| zoom a un ojo que se vuelve portal a otra imagen | `portal-iris-zoom` |
| video-ensayo de noticias con tipografía cinética | `kinetic-typography-video-ensayo` |
| siluetas con video dentro de letras gigantes, video musical experimental | `siluetas-tipografia-experimental` |
| siluetas 1-bit en alto contraste o silueta negra sobre rojo con ventanas rectangulares que revelan el plano natural | `siluetas-alto-contraste` |
| diario cinematográfico rojo-ámbar con letra a mano | `cinematic-journal-handwriting` |
| glitch onírico con estrobo y texto de terminal | `glitch-onirico-terminal` |
| video-ensayo de objetos dibujados a 12 fps con texto enorme detrás | `ensayo-visual-objetos-tipografia` |
| edit motivacional oscuro con palabra gótica gigante | `edit-motivacional-palabra-gotica` |
| cuaderno y escritorio, mapa mental que crece foto a foto, hoja que se hace bola | `cuaderno-mapa-mental-dibujado` |
| montaje estilo cómic: periódico, viñetas con trama, cajas de texto, letras con video dentro, glitch, loop cenital de héroe | `comic-edit` |
| subtítulo de una palabra en mayúsculas al centro que parece ir detrás de la persona | `subtitulo-palabra-detras` |
| subtítulo luminoso de podcast o entrevista: palabra por palabra con halo, palabra clave neón, pastel con porcentajes, rótulo de nombre | `subtitulado-luminoso` |
| frase sobre negro armada palabra por palabra en bloque apilado con tipografías mezcladas; palabra final que cambia de fuente | `frase-apilada-tipografias` |
| comparativa «boceto vs video final» en dos tarjetas | `comparativa-boceto-final` |
| transición por rectángulos que revelan el plano siguiente (edit de anime) | `transicion-rectangulos-revelado` |
| reel «recomendación del día N» (película, libro, herramienta) con cartel y subtítulo por bloques | `recomendacion-dia-n-cartel` |
| cabeza parlante con palabras grises grandes al lado, TV antigua con imágenes y cortes a película | `cabeza-parlante-texto-lateral-tv` |
| mini-documental de filosofía o historia clásica: grabados que se dibujan, espiral áurea, letras griegas doradas, sepia | `documental-filosofia-grabado` |
| efecto ojo de pez con texto curvo en arco, fichas 1-2-3 sobre fondo borroso | `ojo-pez-texto-curvo` |
| perfil biográfico de cortes rápidos con subtítulo mínimo al centro y virados de color | `video-ensayo-perfil-biografico` |
| zoom infinito de foto en foto, mosaico de fotos que se aleja | `zoom-infinito-mosaico` |
| ensayo cinematográfico oscuro con titulares apilados y palabra gótica roja, subtítulo de máquina de escribir, VHS | `ensayo-cinematico-titular-gotico` |
| edit motivacional con marco HUD de cámara y palabras rojas que vuelan, silueta roja, rostro en rebanadas, túnel de cuadros | `edit-motivacional-hud-palabras` |
| reel motivacional: imagen casi quieta con una frase, grano, banda entre barras, Super 8 | `reel-imagen-quieta-frase` |
| efecto «just start»: una palabra fija y otra que cambia en el pulso, remate centrado; silueta sobre color | `efecto-just-start` |
| la frase es la imagen: tipografía editorial, palabra por palabra con voz, collage 3×3, díptico | `reel-texto-es-la-imagen` |
| ensayo con voz en off, texto palabra por palabra que cambia de layout en cada frase, insertos (tarjeta inclinada, círculo, sticker, estampilla), VHS, marca o producto integrado; también ensayo vertical con subtítulo y palabra gótica | `reel-ensayo-mixed-media` |
| símbolo al centro que lleva por match cut a un logo u objeto (hilo, círculo, latte art) | `reel-simbolo-match-cut` |
| pieza recurrente de una comunidad, serie numerada, figura hecha de palabras | `reel-ritual-comunidad` |
| montaje de vida vivida, recap, vlog, film your life, cortado al golpe de una canción | `reel-vida-vivida-montaje` |
| flat lay o producto cenital sobre color sólido | `reel-flat-lay-producto` |
| animación ilustrada 2D: boceto que pasa a óleo, doodle, personaje luminoso, texto manuscrito | `reel-animacion-ilustrada` |
| comercial deportivo o de gym de ritmo: cortes al beat, flashes, split, tagline | `comercial-deportivo-ritmo` |
| guion o texto en pantalla de cualquier reel motivacional | `guion-reels-motivacionales` |
| dónde buscar imágenes, pinturas o video libres para un reel motivacional (Commons, Internet Archive, museos, NASA) | la guía `referencias/busqueda-material.md` de la skill del formato, o el índice `references/motivacionales/BUSQUEDA-MATERIAL.md` |

## Estilos medidos

| Id de referencia | Estilo | Skill | Análisis |
|---|---|---|---|
| `DgseSddIpQy` | Documental de hipercorte, 16:9, 75.7 s, 137 planos | `edit-documental-hipercorte` | `references/DgseSddIpQy/SINTESIS.md` |
| `motivacionales` (84 reels) | 9 familias de reels motivacionales + anexo de guion | las 11 de la tabla de arriba, de `reel-imagen-quieta-frase` a `guion-reels-motivacionales` | `references/motivacionales/README.md` |
| `DdRkI5hMu64` | Relleno fractal en máscara | `montaje-relleno-fractal` | `references/DdRkI5hMu64/` |
| `DfsWa0dpXb5` | Collage sobre papel | `montaje-collage-papel` | `references/DfsWa0dpXb5/` |
| `DcGS94iz3xD` | Tipografía gigante en tungsteno | `montaje-tipografia-gigante` | `references/DcGS94iz3xD/` |
| `DbDyLzSRqMI` | Cabeza parlante con cortes de apoyo | `montaje-cabeza-parlante-cortes` | `references/DbDyLzSRqMI/` |
| `DdNV-5dRAqI, Df_HqhsOl46` | B-roll de viaje con palabra centrada | `montaje-palabra-centrada-viaje` | `references/DdNV-5dRAqI/` |
| `DdNV-5dRAqI, Df_HqhsOl46` | Subtítulo repartido en pantalla | `subtitulo-repartido-en-pantalla` | `references/DdNV-5dRAqI/subtitulo-repartido.md` |
| `DdNV-5dRAqI` | Palabra que cambia de tipografía | `subtitulo-palabra-cambia-tipografia` | `references/DdNV-5dRAqI/subtitulo-repartido.md` |
| `DfTSYM_NBV7` | Match cuts y tarjetas apiladas | `montaje-tarjetas-apiladas` | `references/DfTSYM_NBV7/` |
| `DgNl2dyTFm7` | Texto cinematográfico neón | `cinematographic-text` | `references/DgNl2dyTFm7/` |
| `DfFjNVpIR1A` | Texto detrás del personaje | `cinematic-text-behind-character` | `references/DfFjNVpIR1A/` |
| `Dgfh5SEx-fc` | Papel rojo y negro | `animacion-papel-rojo-negro` | `references/Dgfh5SEx-fc/` |
| `DfnpMzdP3nC` | Biografía con texto grande | `montaje-biografia-texto-grande` | `references/DfnpMzdP3nC/` |
| `DdwyJtRKnIk` | Tinta y partículas | `tinta-particulas-tipografia` | `references/DdwyJtRKnIk/` |
| `Dgkd_jJS0pW` | Tipografía retro editorial | `motion-tipografia-retro-editorial` | `references/Dgkd_jJS0pW/` |
| `DfhzVs8q9NH, DgLsl-oOTR_` | Documental de archivo tipográfico | `montaje-documental-archivo-tipografico` | `references/DfhzVs8q9NH/` |
| `DfSJ2P5hE-3` | Portal en el iris | `portal-iris-zoom` | `references/DfSJ2P5hE-3/` |
| `DgrNN8aPHGM` | Tipografía cinética de noticias | `kinetic-typography-video-ensayo` | `references/DgrNN8aPHGM/` |
| `Dfph8HIJt_d, DXB-_QLCAEs` | Siluetas y tipografía experimental | `siluetas-tipografia-experimental` | `references/Dfph8HIJt_d/` |
| `De7QfA0T7fO, DdpGgJpO6Gs` | Siluetas en alto contraste | `siluetas-alto-contraste` | `references/De7QfA0T7fO/` |
| `DXFPWGTkXUW` | Diario cinematográfico a mano | `cinematic-journal-handwriting` | `references/DXFPWGTkXUW/` |
| `DfHtML4IP_9` | Glitch onírico con terminal | `glitch-onirico-terminal` | `references/DfHtML4IP_9/` |
| `DUpVZZSDI-L` | Ensayo visual de objetos | `ensayo-visual-objetos-tipografia` | `references/DUpVZZSDI-L/` |
| `DfuhFHFRuPM` | Motivacional con palabra gótica | `edit-motivacional-palabra-gotica` | `references/DfuhFHFRuPM/` |
| `DeRmDLWoYI6` | Cuaderno con mapa mental | `cuaderno-mapa-mental-dibujado` | `references/DeRmDLWoYI6/` |
| `DduRKPCy5Bd, Dg229NFp1PX` | Comic edit y loop cenital | `comic-edit` | `references/DduRKPCy5Bd/` |
| `DgqYwEnh0Mt` | Palabra única detrás del sujeto | `subtitulo-palabra-detras` | `references/DgqYwEnh0Mt/` |
| `DgiUvTtNNJ-` | Subtitulado luminoso de podcast | `subtitulado-luminoso` | `references/DgiUvTtNNJ-/` |
| `x2135465401618223314` | Tipografía tecleada con matriz de puntos | `tecleo-matriz-de-puntos` | `references/x2135465401618223314/` |
| `DS5JwJEjAAD` | Frase apilada con tipografías mezcladas | `frase-apilada-tipografias` | `references/DS5JwJEjAAD/` |
| `DfMzGyNBdUH` | Boceto vs video final | `comparativa-boceto-final` | `references/DfMzGyNBdUH/` |
| `De6cEBiI2rx` | Revelado por rectángulos | `transicion-rectangulos-revelado` | `references/De6cEBiI2rx/` |
| `DPr3iaLjNdA` | Recomendación del día N | `recomendacion-dia-n-cartel` | `references/DPr3iaLjNdA/` |
| `Dfa75PJgdta` | Cabeza parlante con texto lateral y TV | `cabeza-parlante-texto-lateral-tv` | `references/Dfa75PJgdta/` |
| `DdmKrMEN_b-` | Silueta roja con ventanas | `siluetas-alto-contraste` | `references/DdmKrMEN_b-/` |
| `Df6wRnfh9lL` | Palabra que cambia en el pulso («just start») | `efecto-just-start` | sección de motivacionales |
| `DffQDSRx4Z5` | Documental de filosofía con grabados | `documental-filosofia-grabado` | `references/DffQDSRx4Z5/` |
| `Dehjq7QqHeo` | Ojo de pez y texto curvo | `ojo-pez-texto-curvo` | `references/Dehjq7QqHeo/` |
| `De9yb6rMm2s` | Perfil biográfico de cortes rápidos | `video-ensayo-perfil-biografico` | `references/De9yb6rMm2s/` |
| `Dg3i1LDR2KE` | Zoom infinito y mosaico | `zoom-infinito-mosaico` | `references/Dg3i1LDR2KE/` |
| `DgXVKKvx6mW` | Ensayo con titular gótico | `ensayo-cinematico-titular-gotico` | `references/DgXVKKvx6mW/` |
| `De9p0GAKVAV` | Edit motivacional con HUD de palabras | `edit-motivacional-hud-palabras` | `references/De9p0GAKVAV/` |

Al añadir un estilo, agrega su fila aquí.

## Formato del video: 16:9 o 9:16

Todas las skills del repo editan en horizontal (1920×1080) y en vertical (1080×1920). Antes de cargar la skill de estilo:
1. Decide el formato por el destino: Reels, TikTok y Shorts → 9:16; YouTube largo, web y presentaciones → 16:9. Si no lo dicen y no se deduce, pregunta una vez.
2. Pásalo a la skill: `python3 build_edl.py --formato 9:16` (o `16:9`) en su ejemplo, o `"w"`/`"h"` (o `"formato": "9:16"`) en la raíz del EDL.
3. Lee la sección «Formatos» de su `SKILL.md`: dice qué cambia de composición y las medidas de cada formato.
4. Un clip vertical se compone en vertical nativo; nunca se mete un video horizontal dentro de un cuadro vertical.

## Reglas fijas

- Las skills de videos motivacionales son la excepción: cada una edita con sus propias `plantillas/` y `scripts/` y trae su receta de sonido.
- Se edita con `kit/proedit.py` y un EDL (`kit/EDL.md`). Si una técnica no existe en el motor, se añade al motor y a su skill; no se resuelve con un script suelto.
- Antes de enseñar nada: hoja de contacto (`--sheet`) y 6–8 cuadros a tamaño real (`--still`).
- Paridad con números: HyperFrames `measure energy` (mismo movimiento en los mismos cuadros) y `measure look` (contraste, saturación) contra la referencia.
- El material decide el nivel final: fotos y video reales en HD. Lo dibujado por código o el archivo de 480p dejan la escena en «casi».
- No se copian personas, marcas, logotipos ni textos del video de referencia.
