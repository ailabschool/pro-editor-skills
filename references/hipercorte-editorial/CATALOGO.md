# Catálogo de escenas y transiciones

Generado desde los docstrings del código (`kit/fx/mm*.py`). Todas componen en 16:9, 9:16 y 4:3.

## Generales · `kit/fx/mm_hipercorte_editorial.py`

| Escena | Qué hace |
|---|---|
| `mm_metraje` | Toma de archivo a cuadro completo, con zoom lento y el color del plano |
| `mm_retrato` | Persona a cuadro, encuadrada por su foco |
| `mm_rafaga` | Ráfaga: planos de 1–8 cuadros. El tratamiento cambia por corte: natural, alto contraste, negativo, un color. |
| `mm_lateral` | Persona a un lado, bloque de texto grande al otro; el lado del texto se oscurece. |
| `mm_palabra` | Palabra o cifra grande sobre la toma: entra a 1.12 y asienta en 5 cuadros; sigue creciendo apenas. |
| `mm_titulo_detras` | Palabra gigante detrás de la persona: fondo → palabra → persona recortada con su mate. |
| `mm_tarjeta_blanca` | Tarjeta de solo palabras: chica y al centro (respiro) o enorme en esquinas opuestas si p.color/p.fuente o ≥2 renglones. |
| `mm_tarjeta_negra` | Tarjeta de solo palabras: chica y al centro (respiro) o enorme en esquinas opuestas si p.color/p.fuente o ≥2 renglones. |
| `mm_frase_foto` | palabras — foto — palabras: la foto cambia en cada corte y las palabras se abren hacia los lados. |
| `mm_fotos_flotantes` | Fotos que salen del centro a su lugar y derivan con paralaje; al medio la persona recortada o la frase. |
| `mm_ventana` | Video en recuadro sobre fondo: 0.68 del ancho en 16:9; el recuadro crece 4 % y las palabras quedan fuera o encima. |
| `mm_ventana_vertical` | Video en recuadro sobre fondo: 0.68 del ancho en 16:9; el recuadro crece 4 % y las palabras quedan fuera o encima. |
| `mm_panel` | 2–4 paneles que entran uno por uno; con 3 y p.y (o por defecto) se cortan en Y. En vertical se apilan. |
| `mm_muro` | Muro de pantallas oscuras con parpadeo; cámara que se acerca o se aleja; persona o palabra al frente. |
| `mm_tablero` | Tablero de investigación: un lienzo 2.4× el cuadro con papeles, fotos, chinches e hilo; la cámara viaja de pieza en pieza (látigo de 9 cuadros). |
| `mm_periodicos` | Recortes de prensa rasgados sobre texto gris; empuje lento de cámara. |
| `mm_documento` | Página muy cerca, texto serif; el resaltador cruza la frase clave y todo lo demás queda fuera de foco. |
| `mm_odometro` | Tambor mecánico: los dígitos giran con desenfoque vertical y frenan de izquierda a derecha. |
| `mm_dossier` | Expediente: persona o toma oscura con marcos de rastreo, etiquetas mono y ficha roja que se escriben solas. |
| `mm_chat` | Mensajes que suben uno por uno: entran borrosos y se enfocan; el texto grande queda al otro lado. |
| `mm_terminal` | Texto mono con cursor sobre un piso de imágenes oscuras en perspectiva. |
| `mm_grafica` | Línea que se dibuja con brillo y punta viva; la cámara sigue la punta. p.baja invierte la tendencia. |
| `mm_editorial` | Cartel: persona en trama B/N recortada, franjas del color de acento con palabras repetidas y título encima. |
| `mm_papel` | Papel claro, figura en alto contraste y tipografía mixta (chica + itálica enorme) que se arma por palabra. |
| `mm_objeto` | Objeto dibujado al centro del papel. p.objeto: cuaderno (se abre y deja ver el llamado), reloj, planeta, tarjeta. |
| `mm_titulo_cine` | Rótulo de película: toma muy oscura, título con resplandor que titila al entrar y luego respira. |
| `mm_logo` | Cierre: tres barras cruzan el cuadro, frenan y arman la marca; el nombre se abre desde el centro. |
| `mm_negro` | Negro pleno: pausa o respiro |

| Transición | Qué hace |
|---|---|
| `mm_latigo` | Barrido con desenfoque: sale la toma A y entra B en la misma dirección. 5–7 cuadros. |
| `mm_empuje` | Zoom que atraviesa: A crece y se desenfoca, B llega desde 0.8× y asienta. |
| `mm_estrobo` | Negativo de alto contraste de la toma que entra, luego blanco roto y toma limpia. |
| `mm_canales` | Canales separados que se cierran sobre la toma que entra. |

## Familia A · `kit/fx/mma_escenas.py`

| Escena | Qué hace |
|---|---|
| `mma_corcho` | Tablero de corcho en una sola toma larga: arranca en la etiqueta oscura con el año, la cámara sigue el hilo rojo de hoja en hoja (muy cerca, desenfoque entre paradas) y el resaltador se pinta al llegar. Hojas: 1 titular y foto, 2 encabezado azul oscuro, 3 rasgada con titular resaltado. |
| `mma_tapete` | Tapete de corte verde con retícula: foto con borde blanco al centro, signo arriba y frase bajo la foto; dos recortes con chincheta a los lados que salen de cuadro al acercarse recto (1→2.1). |
| `mma_cuaderno` | Cuaderno de espiral color kraft con cinta y título a mano: crece y gira apenas con palabras negras a cada lado; p.abre = cuándo la cubierta gira hacia la izquierda; p.entra = cuándo la cámara entra a la hoja crema hasta llenar el cuadro con el texto (chico, enorme, chico). |
| `mma_boceto` | Bocetos amarillos de trazo suelto sobre negro en un recuadro que deja franjas blancas laterales; cada corte lo ensancha hasta llenar el cuadro (50→80→100 %) y la hoja se desliza. |
| `mma_texto` | Toma o fondo liso + bloque de texto medido (sitio, tamaño, letra, reparto, diferencia, parche negativo, karaoke, tecleo, detrás de la persona) que no se mueve en los cortes. p.velo oscurece; p.recuadro encoge la toma. |
| `mma_mosaico_revela` | Una foto entra pixelada y se enfoca celda por celda (retícula 4×3 con líneas oscuras, de arriba-izquierda a abajo-derecha, 0.1→1.4 s; zoom 1→1.11). |
| `mma_recorte_fijo` | Recorte con filo blanco que no se mueve mientras el fondo cambia por una retícula 3×3: una celda blanca salta cada 4 cuadros y revela lo que toca; la palabra grande pasa por detrás. p.paso: arma (la foto se prende), apaga (el resto cae a negro) o fondo. |
| `mma_cabeza_abre` | Gag de recorte: corte horizontal a media frente, la tapa sube con rebote (~8 cuadros) y del hueco salen 3–5 recortes apilados; lo demás no se mueve. p.corte = altura del corte. |
| `mma_rendija` | Rostro partido por la mitad: la parte de arriba sube, la de abajo baja y en el hueco (18 % del alto) corre un mosaico de clips; texto grande encima. |
| `mma_losetas` | Persona recortada sobre negro que se descubre por cuadros blancos y grises en 3 columnas; etiqueta de color con el nombre; 3 cuadros en negativo en el segundo corte. |
| `mma_multitud_umbral` | La toma aparece por umbral: siluetas blancas sobre negro → franjas verticales de píxeles arrastrados que barren de izquierda a derecha → normal en B/N. |
| `mma_senal` | Pérdida de señal de cinta: 1 cuadro en B/N desgarrado en horizontal, 2 negro, 1 más comprimido, y negro. |
| `mma_tunel` | Zoom sin fin hacia el centro. p.modo: vortice (rayitas en espiral con nebulosa), iris (ojo macro que se abre y deja ver la toma) o remolino (túnel circular en duotono con siluetas que caen). |
| `mma_mesa_pantallas` | Plano 3D enorme cubierto de pantallas en movimiento. p.modo: aleja2x2 (cuatro tomas muy de cerca que se alejan con placa al centro y al final se inclinan), muro (la toma se aleja y era el recuadro central de una pared 4×4; al final se vuelve tarjeta blanca) o vuelo (cámara rasante con látigos que aterriza en una pantalla). |
| `mma_fotos` | Fotos sobre fondo liso según p.forma: dos_x_dos (una por cuadro, marco blanco en negativo al nacer, giro leve), pila (cada foto tapa a la anterior y asoman los bordes), orillas (recuadros cortados por los bordes alrededor de la frase), grande (una grande con marco y 6 chicas detrás y delante), hondo (retratos en profundidad que nacen como rectángulo blanco; dolly) o abanico (disco de 20 fotos que gira y crece). |
| `mma_ventanas_viajan` | Recuadros (~50 %) sobre negro: la cámara salta de uno al siguiente; el que sale gira hacia arriba-izquierda y el que entra llega de abajo-derecha y se endereza. |
| `mma_celdas` | Retícula de tomas vivas con líneas finas: nace celda por celda como rectángulo blanco de 1 cuadro (p.nace "blanco"), y la cámara entra a la celda p.foco[j] a cuadro completo y regresa. p.forma: 2x2, dos, tres, piramide, franjas, y. p.rot: etiquetas fijas por celda. |
| `mma_tarjetas_apiladas` | Dos tarjetas redondeadas apiladas sobre negro (85 %×37 %): arriba lo viejo en B/N, abajo lo nuevo a color; el texto de la segunda aparece 0.4 s antes de que se prenda. p.arriba/p.abajo: renglones {txt, est, tam}; p.t2 = cuándo empieza la segunda; p.abajo_planeta mete el estribillo de planetas. |
| `mma_ficha` | Toma con marcador incrustado abajo (dos filas con banderín de color, cifras y año): da el dato que la voz no dice. textos: una ficha por corte, campos separados por «/». |
| `mma_tele` | La toma corre dentro de una tele de tubo en cuarto oscuro (p.modo "cuarto") o ya es la pantalla casi a cuadro (p.modo "pantalla"); p.gira endereza de 18° a 0°; p.color tiñe el cuarto. |
| `mma_rueda_nombres` | Lista vertical que sube un renglón por paso con inercia y desenfoque. p.modo "rueda": el activo en blanco con halo y ◀ fijo, los demás casi negros, y a la izquierda una pila de fotos que suma una por nombre; "tambor": el activo al centro y los vecinos al 25 % borrosos sobre la toma. |
| `mma_contador` | Contadores mecánicos. p.modo: fichero (tarjetas de escritorio que caen hacia adelante, B/N con viñeta, con frenado en p.para), laminas (split-flap sobre muro de pantallas, giran las últimas cifras), rodillos (cilindros metálicos día/mes/fecha con la cifra grande delante) o cuenta (cifra serif que sube contando sobre retícula de fotos que se aleja). |
| `mma_regla_tiempo` | Regla de años sobre blanco con viñeta: el plano se encoge a tarjeta redondeada, la regla de marcas corre con estela y llega otra tarjeta con el año debajo. p.montaje: arranca con fotos encimadas que caen por golpe y la cámara se aleja ×6. |
| `mma_fieltro` | Mesa vista desde arriba. p.modo: capitulo (número y título serif cursiva con dos fichas que giran lento, siempre igual), titulo (rótulo enorme semitransparente y 3 cartas que se avientan una por una cada 8 cuadros), papel (hoja cuadriculada gris; p.que "fotos": 4 instantáneas que caen, "iconos": 4 fichas redondas con dibujo en las esquinas) o cierre (llamado en verde luminoso con sombras de ventana). |
| `mma_haz_mesas` | Negro total: se enciende un punto abajo al centro y su haz verde en abanico barre de izquierda a derecha y revela tres mesas idénticas en perspectiva. Dos segundos sin corte. |
| `mma_mesa_cenital` | Mesa verde cenital en cuarto negro con sombras de ventana y una silla por lado; cada respaldo lleva rotulado un invitado (la de abajo, la marca). p.a: a qué silla salta la cámara en cada corte (-1 = general, 0 arriba, 1 derecha, 2 izquierda). |
| `mma_pieza` | Objeto de porcelana con volumen flotando. p.solido (planeador, timon, tunel, torre, rey, vaina, bidon, frasco, notas, placa); p.modo: caida (gira y se aleja sobre negro con gotas de cristal; entra en negativo), pantalla (la toma se vuelve pantalla desenfocada que se aleja y la pieza sube en primer plano), nicho (sobre tarima en nicho cálido con haz cenital) o blanco (solo, sobre blanco puro; p.cuantos por corte). |
| `mma_piezas_numeradas` | Tres piezas de porcelana numeradas flotando en negro, cada una con su halo de color y rótulo mono: sirven de índice. p.de y p.a: vista de salida y de llegada de la cámara (0 = las tres, 1, 2, 3); entre una y otra vuela con desenfoque. p.entrada "gris": nace en negativo gris. |
| `mma_planetas` | Estribillo: dos planetas en B/N con filo luminoso, deriva muy lenta, y el texto chico en el hueco. p.cometas: un planeta y tres trazos con punta redonda que caen en diagonal casi quietos y al final arman el logo de tres barras. |
| `mma_globo` | Globo terráqueo. p.modo alambre: esfera de líneas verdes que gira sobre negro con palabras de distinto tamaño alrededor; trama: globo de puntos azules sobre papel con una palabra enorme encima; planeta: punto azul muy chico entre estrellas con texto mono. |
| `mma_reticula3d` | Retícula en perspectiva verde grisácea con figuras de alambre rojo en los bordes; el cuadro central late en blanco, luego se vuelve rojo translúcido o tarjeta (p.centro: blanco/rojo/tarjeta); palabras mono en casillas o en escalera roja; la cámara endereza ~21°. |
| `mma_lente_barril` | Texto que se teclea dentro de un círculo claro con viñeta negra y lente de barril: al centro va normal y hacia los bordes se ensancha; el último carácter deja estela. p.antes: tarjeta azul con la cifra y un trazo ámbar durante esa fracción. |
| `mma_plano_tecnico` | Planos técnicos de línea fina centrados con cotas propias: N cuadros en negro sobre blanco y 1 en blanco sobre negro (p.ritmo 4+1); cada corte cambia la vista. p.inicia "negro" invierte; p.codigo pone renglones de código detrás. |
| `mma_lineas` | Figuras de línea fina. p.modo: marana (red nerviosa roja y blanca que tiembla), nodos (red con nodos y empuje a túnel), radial (aro de cientos de líneas con hueco negro) o emblema (hélice en tubo de luz roja con rayos en ángulo recto). |
| `mma_figura_puntos` | Figuras hechas de puntos de luz. p.modo: silueta (contorno de partículas que se deshace a la izquierda y parpadea cuadro a cuadro con negro, código de barras y blanco), manos (dos manos de puntos que se acercan), esfera (puntos con agujas y rayos; cambia de polaridad por corte), polvo (nube blanca que explota desde el centro), focos (anillo de luces con rayos) o lluvia (cuadritos que se ordenan en cruz con mira roja) |
| `mma_rejilla_luces` | Rejilla de luces que se aleja: mosaico blanco (2 cuadros) → barras (1) → retícula (1) → 5×3 ventanitas que lanzan rayos volumétricos hacia afuera sobre negro. |
| `mma_tinta_crece` | Masa blanca de filamentos que nace al centro sobre negro y extiende hilos ramificados hasta los bordes en 3 s; el texto negro va encima de lo blanco. |
| `mma_constelacion` | Punto luminoso central con estrellas que se encienden al nombrarlas (p.modo puntos) o esferas translúcidas en niebla gris con la central brillante (esferas). |
| `mma_visor` | Vista de visor. p.modo: dial (brújula circular abajo a la izquierda y anillo de menú al centro; cada corte cambia de modo de imagen: p.imagen = lista de tratamientos), cajas (cajas de seguimiento con números que cambian) o laminas (láminas técnicas azules en marco reticulado). |
| `mma_mural` | Mural de papel blanco lleno de grabados a tinta (ala, poleas, balanza, ojo, montaña, columna, árbol, engranes, manuscrito) con una palabra cursiva enorme; la cámara atraviesa la palabra y llega a una carpeta chica. p.inverso lo recorre al revés y termina en «?» gigante con parpadeo. |
| `mma_carpeta` | Carpeta manila con clip abierta en 3D: a la izquierda la tapa con texto apilado, a la derecha hoja con bocetos y una foto montada que contiene video. p.mov: abre, entra (gira y se mete en la foto hasta llenar el cuadro) o sale (al revés). |
| `mma_libro` | Libro. p.modo cerrado: cuaderno rojo con grabado dorado propio sobre escritorio con planos, dos etiquetas blancas en caja negra que saltan una bajo otra; abierto: libro viejo con la foto impresa y palabras separadas a los lados. |
| `mma_pagina` | Página impresa o web propia. p.modo: ancla (la frase clave resaltada no se mueve y 5–6 documentos distintos cambian a su alrededor cada ~5 cuadros), busqueda (lista de resultados que baja a saltos con la cifra en amarillo), articulo (titular grande, firma, botones y párrafos), scroll (texto serif que sube y frena, resaltador de renglón y medio) o recibo (tarjeta blanca que crece: círculo que se traza, renglón grande  |
| `mma_tendencia` | La misma hoja de «OLA / GIGANTE» seguida hacia la derecha-abajo: una línea roja fina baja y las palabras caen en escalera sobre ella. En el primer corte (p.paso hoja) son dos palabras negras enormes en diagonal con una foto chica entre ellas. |
| `mma_expediente` | Expediente en cámara: retrato enorme que se aleja (z .64) sobre fondo oscuro con código, corchetes de enfoque, REC y batería; dos fichas con borde y etiqueta roja unidas por línea roja; subtítulo mono en caja negra que se teclea; al final se abre un rectángulo negro con la palabra siguiente. |
| `mma_collage_rojo` | Collage que llega girado 45° y se endereza: persona en B/N con filo blanco, recortes de prensa desenfocados al fondo, 5–6 cuadros en duotono rojo con detalles y palabras blancas en dos esquinas opuestas. |
| `mma_silueta_roja` | Rojo pleno con siluetas negras recortadas en acción (ola contra un muro, figura que corre) y cifras blancas muy separadas a lo ancho; acercamiento. |
| `mma_escalera` | Tarjeta blanca: primero palabras chicas separadas y luego una palabra enorme en gris claro repetida en escalera diagonal (6–8 copias, dos columnas); una franja móvil hace visible la letra negra solo dentro de ella. |
| `mma_marco_ilustrado` | Escena de recortes sobre papel en tres tiempos sin corte: figura sentada con lámpara, mueble y planta; la cámara se aleja y la escena queda dentro de un marco dorado al que se asoma otra persona de espaldas; todo se va a blanco y entra el logo. |
| `mma_cierre` | Logo propio sobre fondo vivo. p.fondo: toma (con p.cine: oscura y desenfocada, a negro en p.a_negro), azul (el último plano se tiñe y sube a azul pleno), metal (símbolo con degradado y brillo que lo recorre), papel (marca de agua gris y nombre muy espaciado) o barras (tres trazos sobre el último plano). |
| `mma_cuarto3d` | Cuarto oscuro en 3D: cada pared es una foto casi negra y la cámara, dentro del cubo, va con látigo de una a otra (izquierda, derecha, piso); en cada una se teclea un renglón mono con brillo y cursor de flecha. |
| `mma_tiras_ojos` | Retrato B/N con giro borroso de fondo; entran tres tiras horizontales con ojos a color, escalonadas (abajo-izquierda, medio-derecha, arriba-centro), y el renglón grande cae sobre la de en medio. |
| `mma_grupo_sube` | Fondo azul de plano técnico con dibujo blanco que baja; personas en B/N recortadas suben una tras otra desde abajo y se acomodan en grupo, cada una con etiqueta negra de nombre. |
| `mma_compu` | Computadora vieja de tubo de frente: el texto se teclea en verde dentro de su pantalla (p.modo compu) o página dividida estilo computadora antigua con ojo en pixeles, bloque rojo tecleado y párrafo (p.modo pagina). |
| `mma_gis` | Pizarra: diagrama de gis al centro y flechas, números y letras que se trazan solos en desorden alrededor. p.fondo "azul": dibujo científico de tiza (planta o vaina) sobre azul oscuro con la toma en transparencia; entra girado. |
| `mma_rotulo_vivo` | Rótulo de película con indicadores de videocasetera (PLAY, SP, contador): mayúsculas con resplandor que ondulan letra por letra; en el último corte las letras vuelan desordenadas y arman la palabra en arco. |
| `mma_pantallas_verdes` | Pantallas verdes de barrido repartidas sobre negro con línea láser roja; entran enormes y se alejan con salto. p.modo texto: renglones verdes de archivos que suben a los lados y atrás de una computadora. |
| `mma_diagrama_blanco` | Único plano blanco: escritorio de diseño con ventanas grises, cuadro de selección con asas, círculo azul, tira binaria y microtexto; la palabra clave en mayúsculas dentro de una barra negra que se abre letra por letra. |

| Transición | Qué hace |
|---|---|
| `mma_neg3` | Negativo de unos cuadros al entrar |
| `mma_mosaico1` | 1–2 cuadros de rectángulos irregulares (~6×4) con los colores medios de las dos tomas. |
| `mma_falla3` | Falla de rebanadas: sobreexpuesta, bloques corridos con bordes naranja y cian. |
| `mma_solar` | Solarizado breve al entrar |
| `mma_reventado` | Desenfoque reventado: sale A con gaussiano grande y altas luces quemadas; entra B desde el mismo desenfoque. |
| `mma_disuelve` | Disolvencia corta |
| `mma_sorting` | Pixel sorting vertical: columnas arrastradas desde los bordes con luz, saturadas. |
| `mma_oclusion` | Un cuerpo oscuro desenfocado barre el lente: el corte queda escondido detrás. |
| `mma_crece` | B entra como ventana al centro que crece hasta cubrir. |
| `mma_parpadeo` | Parpadeo entre los dos planos |
| `mma_atraviesa` | La cámara cae girando hacia el centro de A y B llega del fondo, girada, desde un punto. |

## Familia B · `kit/fx/mmb_escenas.py`

| Escena | Qué hace |
|---|---|
| `mmb_capas` | Mesa de capas: fondo + lista de textos, fotos, personas, objetos y figuras con entrada, salida y movimiento propios. |
| `mmb_mosaico` | Cuadro partido en celdas 3×3 (líneas negras finas). p.modo: enfoca (de pixelado a nítido con destello por celda), reemplaza (cada celda se vuelve la de otra foto, de derecha a izquierda), paneles (panel blanco translúcido que se apaga en 3 cuadros). |
| `mmb_foco_grupo` | Foto de grupo con foco: zoom a p.quien; en 10 cuadros el resto se va a gris azulado y la persona queda en color. p.destellos: segundos en que su silueta se sobreexpone 2 cuadros; p.detras: capas de texto entre el grupo y esa persona. |
| `mmb_lienzo` | Videos pegados borde con borde en un lienzo más grande que el cuadro: la cámara no corta, viaja con látigo de ~6 cuadros. p.celdas: [columna, renglón] por video; p.paradas: [segundo, celda, zoom]; p.trats: tratamiento por video. |
| `mmb_tira_ojos` | Tiras horizontales en blanco y negro con sólo los ojos: entran cruzadas; p.tachado pinta dos equis rojas de pincel en las pupilas. p.tiras: [{m, y, w}]; sobre papel o sobre la toma oscurecida (p.fondo). |
| `mmb_marco_cara` | Ráfaga con la cara siempre en el mismo punto y un marco cuadrado blanco que gira sin parar a través de los cortes; afuera, desenfoque de lente. p.g0/p.g1: ángulo inicial y final; p.fija: el marco se endereza y se queda. |
| `mmb_cilindro` | Texto enrollado en un cilindro que sube: p.modo lista (renglones verdes que avanzan a saltos y frenan en p.elige, con barra que crece) o frase (palabras enormes que ruedan sobre una imagen de ojo de pez). |
| `mmb_camino` | Mapa de recortes sobre papel blanco: un camino oscuro con raya punteada serpentea entre edificios, cada uno con su ficha negra y un candado. p.paradas: [segundo, x, y, zoom]; p.abre: los candados pasan a verde uno tras otro; la cámara viaja con látigo. |
| `mmb_lista` | Lista vertical oscura de interfaz propia: p.modo solicitudes (foto redonda, renglón y botón; el central nítido y los demás borrosos) o ranking (números e íconos: baja a toda velocidad y frena en el 1). p.ficha: perfil o ficha de tienda vista muy de cerca. |
| `mmb_piramide` | Pirámide ilustrada: pisos de figuras planas que cargan el peso, a doses; la cámara sube hasta la de la punta. En los cortes marcados franja negativa. |
| `mmb_laberinto` | Laberinto neón propio: un jabón que corre entre burbujas perseguido por gérmenes de picos; salto de escala ×2 en cada corte. |
| `mmb_silueta_lluvia` | Figura de espaldas bajo la lluvia frente a anuncios, en tinta plana azul/negro/amarillo; al segundo corte los anuncios quedan lisos y la figura se deshace en cuadros. |
| `mmb_silueta_sombrero` | Silueta plana con sombrero y lentes redondos blancos que ladea la cabeza a doses; las manos entran recortadas. |
| `mmb_perfiles_pixel` | Perfil pixelado que habla contra un cielo degradado: el lado y la paleta se invierten en cada corte; boca a 6 cuadros por segundo. |
| `mmb_quema` | Tarjeta de color donde se quema un hueco: el centro se abre como papel que arde y deja una hoja clara de orilla chamuscada. |
| `mmb_rollo` | Rollo de papel dibujado a línea que gira sin fin; en cada hoja va una publicación distinta. |
| `mmb_dedo` | Celular ilustrado con contorno grueso en una mano gris: el pulgar desliza y en cada corte la pantalla trae otro dibujo abstracto. |
| `mmb_caida` | Caída en gris: espacio de rectángulos desenfocados a varias profundidades; una figurita cae girando, con líneas finas y coordenadas que la siguen. |
| `mmb_rastreo` | Flor que cae y se deshoja sobre azul saturado: cuadros de rastreo cian con equis siguen cada pétalo y lo muestran con contorno duro. |
| `mmb_falla_cinta` | Falla de cinta en rojo-naranja: barridos quemados de 1 cuadro, una línea quebrada roja sobre negro y brasas que se apagan. El modo sale de lo que duró cada corte. |
| `mmb_tunel` | Vuelo por un túnel de engranes de alambre cian sobre negro; hojas y fotos sueltas dan tumbos, una fuga de luz rosada cruza y al final una foto se endereza. |
| `mmb_explota` | La palabra se deshace en letras blancas luminosas y chispas que orbitan y salen volando hacia la cámara, sobre la toma. |
| `mmb_neon` | Palabra de neón blanco traslúcido curvada como lente sobre la toma; entra estirada fuera de cuadro y se encoge. |
| `mmb_retratos` | Retícula de retratos con el mismo encuadre sobre negro. p.modo: recorre (la cámara la barre de derecha a izquierda), centro (empuja a la celda central, única en color; las vecinas se apagan y desenfocan), fija; p.cambia: celdas que saltan a detalles; p.mitad: sólo ocupa un lado. |
| `mmb_placas` | Ráfaga de esquinas de placas grabadas: el número brinca de esquina a esquina en cada corte de 2–6 cuadros. |
| `mmb_circulos` | Coincidencia circular: en cada corte otro objeto redondo, siempre en el mismo centro y del mismo tamaño. p.lista elige cuáles. |
| `mmb_arcos` | Coincidencia de curva: borde de planeta con sol, iris, gráfica de líneas, esfera sobre papel, mapa de puntos y tallo; el arco siempre a la misma altura. |
| `mmb_pagina` | Página de artículo limpia y propia: sello, titular, resaltador que recorre la frase clave, cuerpo de texto y foto. p.modo: normal, sube (entra desde abajo), desenrolla (doblez de página sobre la toma lavada), estira (salida en perspectiva magenta), caja (bloque que invierte una palabra). |
| `mmb_papel_maquina` | Papel verdoso con renglones enormes de máquina cortados por los bordes: arriba y abajo desenfocados; en los del centro se teclean las palabras que faltan. |
| `mmb_grafica_sube` | p.modo vertical: titular con miniatura y curva verde que va de plana a vertical con eje de meses en mono; p.modo area: área amarilla que cae, filmada de lado en pantalla azul con cintillo. |
| `mmb_ano_corre` | Cifra condensada con halo que mide dos veces el ancho y se recorre de derecha a izquierda; etiqueta chica fija al centro. |
| `mmb_contornos` | La misma palabra condensada en contorno se repite hacia abajo, una fila por golpe; una fila se rellena y el relleno salta. La persona se mueve detrás con aberración. |
| `mmb_teles` | Pirámide de seis teles viejas (1+2+3) en un campo nevado azul, cada una con su video; cae nieve y la cámara se acerca. |
| `mmb_ajedrez` | Tablero cenital ilustrado con edificios y cubos de hielo, postales en las orillas; la cámara baja y una pieza-premio aterriza encima. |
| `mmb_llanura` | Cierre: llanura nevada azul de noche con neblina; tres barras de hielo luminosas caen en diagonal y se acomodan en el símbolo. |

| Transición | Qué hace |
|---|---|
| `mmb_neg` | Negativo al entrar |
| `mmb_solar` | Solarizado al entrar |
| `mmb_antes` | El plano anterior se queda unos cuadros más, tratado (negativo, solarizado), antes de soltar el nuevo |
| `mmb_hoja` | La toma A se va hacia arriba como hoja de carrusel con borde curvo y deja ver B. |
| `mmb_parpado` | Párpado: 1 cuadro negro y la imagen baja desde el borde superior con bisel difuso. |

## Familia C · `kit/fx/mmc_escenas.py`

| Escena | Qué hace |
|---|---|
| `mmc_lamina` | Lámina por capas: papel, negro o color con fotos, figuras, objetos, trazos y bloques de texto mixto (blanco #f6f3f7, 2–5 renglones escalonados, palabra nueva en 3–5 cuadros). |
| `mmc_toma` | Toma con puntuación de 1 cuadro: solarizado + blanco con líneas, mosaico + negativo arrastrado, recuadro que crece por corte, luz que parpadea; con bloques de texto que sobreviven al corte. |
| `mmc_muro` | Muro de celdas (3×3 o 4×4) con hilos blancos: prende por celdas en 0.3–1.1 s, cambia de contenido tras el negativo, cámara de la celda central al total; tarjeta central y cifra que se escribe. |
| `mmc_domo` | Domo de 12–18 retratos encendidos uno por uno alrededor del rótulo, con halo de proyector; se rompe en tiras negras, se quema en rojo y vuelve con otro juego de fotos. |
| `mmc_contador` | Cifra que sube un valor por corte (o en curva) sobre tomas que cambian cada 1–8 cuadros; el primer valor puede ir en banda blanca; año, toneladas o tope con coma. |
| `mmc_concava` | Tarjeta cóncava: tela gris oscuro entre dos arcos blancos que se cierran como párpados en 0.7 s; sale en mosaico, negativo y acercamiento a la tela. |
| `mmc_tela` | Tela carbón vacía: silencio visual con el puro subtítulo, 0.8–1.2 s. |
| `mmc_tunel_ojo` | Planeta → iris → pupila: empuje continuo ×2.9 a través de dos formas redondas, por fundido, tras mosaico y negativos. |
| `mmc_cajas_ojo` | Ojo a cuadro completo y luego cajas cada vez más chicas (100, 82, 57, 38 % del ancho, 1–3 cuadros), cada una con otro color de ojo; el fondo alterna negro y blanco. |
| `mmc_silueta_rostro` | Silueta con resplandor sobre ámbar que salta de escala (33, 100, 300 %) hasta llenar de luz; se vuelve ojos en alto contraste, negativo y positivo. |
| `mmc_vidrio` | Estallido de vidrio: astillas con destello de arcoíris que salen del centro sobre negro, 0.9 s. |
| `mmc_celulas` | La toma nocturna se discretiza en puntos LED y termina como autómata de celdas naranja y azul que crece. |
| `mmc_carita` | Carita de píxeles en caja de línea discontinua sobre azul noche, con puntos que orbitan; empuje ×1.24. |
| `mmc_una_imagen` | Una sola imagen exprimida: «losas» (retícula 3×3 con hilos negros cuyas losas se levantan en blanco y asientan; luego foto que gira y estalla en triángulos) · «latigo» (la cámara salta de zona en zona, zona nombrada iluminada, nombre en serif). |
| `mmc_dato_polvo` | El dato se hace dibujo: dígito enorme que cambia cada 2–3 cuadros → fila de operadores que se abre → se deshace en polvo → el polvo se reagrupa como la frase siguiente. |
| `mmc_viaje_circuito` | Viaje continuo en negro: circuito a tiza con interruptores y foco → placa de pistas con luz que corre → túnel de columnas de 0 y 1; tres capas que se relevan con fundido y desenfoque; palabra al final. |
| `mmc_codigo` | Código propio en plano 3D con profundidad de campo: cambia de pantalla y acercamiento en cada corte de 4–8 cuadros; el texto corre a saltos; palabra 2.2× al centro. |
| `mmc_formulas` | Campo 3D de fórmulas a mano y en serif sobre blanco: la cámara vuela hacia delante; lo cercano y lo lejano salen de foco, con barrido radial. |
| `mmc_carrusel` | Carrusel de pantallas curvas (borde de barril) sobre papel gris: gira hacia la izquierda, una pantalla por palabra; las vecinas asoman en las orillas. |
| `mmc_renglon` | Página amarilla de libro muy cerca: el renglón dicho está en foco y negro, los demás casi invisibles y borrosos; la cámara lo recorre a la velocidad de la voz. |
| `mmc_interfaz` | Interfaz propia en tres actos por corte: caja de texto que se escribe (empuje ×1.4) · pantalla curva con «pensando» gris · resultados que corren hacia arriba hasta blanco. |
| `mmc_emblema` | Chispas con rastro que se juntan sobre azul noche hasta formar un emblema de línea luminosa; después le nacen cuadritos verdes y magenta de falla. |
| `mmc_joya` | Anillo de luces doradas visto desde arriba con hueco negro al centro (mesa como joya); empuje lento. |
| `mmc_estandarte` | Estandarte propio que ondea contra cielo azul; la palabra (1.7× el subtítulo) va encima y ondula con la tela. |
| `mmc_mensaje` | Una tarjeta de mensaje gris claro, redondeada, sobre la toma oscurecida: dos renglones que se escriben. |
| `mmc_llamado` | Cierre: pantalla blanca curva entre franjas negras, ícono de documento arriba, renglón grande que se teclea y renglón chico después. |

| Transición | Qué hace |
|---|---|
| `mmc_destello` | Destello blanco al entrar |
| `mmc_pixneg` | Pixelado en negativo |
| `mmc_negblanco` | Negativo que cae a blanco |
| `mmc_neg` | Negativo de unos cuadros |
| `mmc_doble` | Doble exposición corta entre dos tomas. |
| `mmc_nitido` | La tarjeta entra desde desenfoque de 4–6 cuadros. |

## Propias (historia con evidencia) · `kit/fx/mmo_evidencia.py`

| Escena | Qué hace |
|---|---|
| `mmo_lamina` | Grabado o documento con cámara: p.de/p.a = [x, y, z] (y p.de_v/p.a_v en vertical), tinta sobre papel o en negativo (p.neg), p.sigue=imagen alineada a la que se funde (puertas que se abren), p.vela=[x,y] luz que recorre, p.rx=trazos del cuerpo oculto. |
| `mmo_trama` | Imagen de 1 bit: se escanea renglón por renglón (p.escaneo=[q0,q1]), con p.n puntos por lado; p.zoom=[z0,z1] entra hasta ver los puntos y p.cifras escribe 0/1 en cada uno. |
| `mmo_teletipo` | Diálogo en papel continuo: textos = ["TÚ: …", "ELIZA: …"]; p.en = cuadro en que empieza cada línea; lo que dice la máquina va en color. El papel sube un renglón por línea. |
