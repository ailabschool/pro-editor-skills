# Material para «símbolo al centro y match cut al objeto final»: dónde y cómo buscarlo

Todo el formato depende de juntar muchas imágenes donde la **misma forma** cae en el centro (círculo, línea, espiral, contorno) para alinearlas por código y que el corte se sienta como una sola figura que viaja. Hacen falta muchos candidatos por forma, ya que un buen match cut descarta más de la mitad.

## Qué material pide cada escena

| Escena del formato | Qué buscar | Cómo debe verse | Mejores fuentes |
|---|---|---|---|
| Círculos | sol, luna llena, eclipse, ojo, rueda, plato, moneda, reloj, taza vista desde arriba, espejo redondo | círculo completo con borde claro; mejor si llena del 30 al 60 % del cuadro | NASA, Commons (Full moon, Solar eclipses, Circles), The Met (monedas, platos, espejos) |
| Hilo / línea | hilo rojo, cuerda, cable, horizonte, vía de tren, camino | línea que cruza el cuadro en la misma dirección en todos los planos | Commons (Threads), Openverse |
| Espirales y patrones concéntricos | concha, helecho, escalera de caracol, anillos de árbol, ondas | centro de la espiral nítido | Commons (Spirals, Concentric circles) |
| Café cenital / latte art | taza vista desde arriba, latte art de corazón o de hoja | toma cenital centrada con fondo liso | Commons (Latte art, Coffee cups) |
| Naturaleza que lleva a una forma | flores radiales, hojas, panal, gotas, cristales | forma central repetible | Commons, Art Institute (ilustración botánica) |

## Búsquedas listas

Copia la búsqueda en el buscador indicado o abre el enlace, que ya trae el tipo de archivo. En Commons, el script lee la licencia de cada archivo y deja solo dominio público, CC0 y CC BY; con `--solo-dp` deja solo dominio público y CC0. Si buscas a mano, revisa la licencia en la página de cada archivo. `haswbstatement:P6216=Q19652` filtra a dominio público declarado, pero muchos archivos que sí lo son no traen esa declaración y se quedarían fuera.

### Círculos

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| NASA Image and Video Library | `sun` | imagen | [abrir](https://images.nasa.gov/search?q=sun&media=image) |
| NASA Image and Video Library | `full moon` | imagen | [abrir](https://images.nasa.gov/search?q=full+moon&media=image) |
| Wikimedia Commons | `incategory:"Full moon"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Full+moon%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `incategory:"Solar eclipses"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Solar+eclipses%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| The Met (Open Access) | `coin` | imagen | [abrir](https://www.metmuseum.org/art/collection/search?q=coin&showOnly=openAccess) |
| The Met (Open Access) | `mirror` | imagen | [abrir](https://www.metmuseum.org/art/collection/search?q=mirror&showOnly=openAccess) |
| Wikimedia Commons | `incategory:Circles` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3ACircles+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |

### Hilo / línea

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:Threads` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3AThreads+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `red string` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=red+string+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Openverse | `red thread` | imagen | [abrir](https://openverse.org/search/image?q=red+thread&license=cc0%2Cpdm) |

### Espirales y patrones concéntricos

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:Spirals` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3ASpirals+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `incategory:"Concentric circles"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Concentric+circles%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `spiral staircase from below` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=spiral+staircase+from+below+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `nautilus shell` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=nautilus+shell+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |

### Café cenital / latte art

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:"Latte art"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Latte+art%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `incategory:"Coffee cups" top view` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Coffee+cups%22+top+view+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |

### Naturaleza que lleva a una forma

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `flower top view radial` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=flower+top+view+radial+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Art Institute of Chicago | `botanical` | imagen | [abrir](https://www.artic.edu/collection?q=botanical&is_public_domain=1) |
| Wikimedia Commons | `honeycomb` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=honeycomb+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |

## Prompt para un agente (cópialo y cambia lo que está entre llaves)

```text
Eres investigador de material de archivo para un reel vertical 9:16 del formato «símbolo al centro y match cut al objeto final».
Tema del reel: {TEMA}. Necesito {N} candidatos por cada tipo de escena de esta lista:
- Círculos: sol, luna llena, eclipse, ojo, rueda, plato, moneda, reloj, taza vista desde arriba, espejo redondo
- Hilo / línea: hilo rojo, cuerda, cable, horizonte, vía de tren, camino
- Espirales y patrones concéntricos: concha, helecho, escalera de caracol, anillos de árbol, ondas
- Café cenital / latte art: taza vista desde arriba, latte art de corazón o de hoja
- Naturaleza que lleva a una forma: flores radiales, hojas, panal, gotas, cristales
Busca en este orden: NASA, Wikimedia Commons, The Met, Art Institute of Chicago, Openverse. Usa las búsquedas de la sección «Búsquedas listas» de
skills/reel-simbolo-match-cut/referencias/busqueda-material.md como punto de partida y varíalas con sinónimos
del tema (en inglés rinden más).
Acepta solo dominio público, CC0 o Public Domain Mark (CC BY solo si lo marcas para el crédito).
Descarta marcas de agua, texto quemado, logotipos, personas reconocibles en primer plano.
Requisitos: la forma (círculo, línea o espiral) bien definida y fácil de detectar; para cada forma, al menos 15 imágenes distintas que se puedan alinear.
Entrega una tabla con: n, escena, fuente, título, autor, licencia, resolución o duración, url de la página,
url del archivo, por qué sirve (una línea) y dónde cae el recorte 9:16 (izquierda, centro o derecha, o segundos del clip).
Antes de entregar, abre cada página y confirma la licencia. Ordena de mejor a peor dentro de cada escena.
```

## Buscar y bajar con el script

```bash
# todas las búsquedas de esta skill de un jalón (deja candidatos.csv + hoja.jpg para elegir)
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
# una sola búsqueda, ya con descarga de originales
python3 scripts/buscar_material.py --fuente commons --q 'full moon' --tipo imagen --n 30 --salida material/circulos --bajar
```
Mira `hoja.jpg`, apunta los números que sirven y baja solo esos (o vuelve a correr con `--bajar` y borra lo que no).
Copia autor, licencia y página de cada archivo usado a `assets/CREDITOS.md` (o a los créditos del proyecto).

## Requisitos técnicos para 9:16 (1080×1920)

- **Imagen:** la idea es que, ya recortada a 9:16, mida al menos 1080 px de ancho. Una foto horizontal necesita unos 3400 px de ancho para sacar de ella un recorte vertical completo; una vertical u obra de proporción alta, desde 1080 px. En Commons se filtra así: `fileh:>2000` (alto) y `filew:>3000` (ancho).
- **Video de archivo:** 480p sirve si el formato pide grano o Super 8, porque el defecto se vuelve estilo. Si va limpio, mínimo 720p. Revisa que el plano dure lo que vas a necesitar (+1 s de colchón) y que no traiga cortes internos ni texto quemado.
- **Encuadre:** busca planos con el sujeto en un tercio y aire arriba o abajo para el texto. Con material horizontal, piensa desde antes dónde cae el recorte vertical.
- **Coherencia:** en un mismo reel, junta material de la misma época, paleta y textura. Mezclar foto digital nítida con archivo de 1920 se nota (salvo que sea la idea).
- **Descarta** marcas de agua, bordes con logotipos de museo o archivo, compresión con bloques, subtítulos quemados y reencuadres raros.

## Licencias: qué sí y qué no

| Sí, sin pedir permiso | Sí, con crédito en `assets/CREDITOS.md` | No |
|---|---|---|
| Dominio público (PD, PD-old, PD-US, PD-Art), CC0, «Public Domain Mark», NASA (si el crédito no es de ESA o de terceros), obras del gobierno de EE. UU. | CC BY (cualquier versión): autor, título, licencia y enlace. CC BY-SA solo si aceptas que el clip editado quede también en CC BY-SA. | CC BY-NC, CC BY-ND, «todos los derechos reservados», marcas de agua, British Pathé, Getty, AP, Reuters, fotogramas de películas o series con derechos, música comercial. |

- En Internet Archive la licencia **no está garantizada**: `opensource_movies` y `stock_footage` son subidas de usuarios. Abre la página, revisa «licenseurl» y la descripción y anota la fuente. Si dudas, descártalo.
- Que algo sea «dominio público en EE. UU.» (PD-US) no lo hace dominio público en todo el mundo. Para piezas de marca usa PD-old, CC0 o material de antes de 1929.
- Personas reconocibles en anuncios o piezas de marca: aunque la imagen sea de dominio público, la persona conserva derechos de imagen. Prefiere siluetas, espaldas, multitudes o gente fallecida hace mucho, y nunca la pongas «recomendando» un producto.
- No uses logotipos, marcas ni textos legibles de terceros que aparezcan en el material.

## Fuentes y filtros (para buscar a mano)

| Fuente | Qué tiene bueno para reels | Filtro de licencia |
|---|---|---|
| [Wikimedia Commons](https://commons.wikimedia.org) | De todo: fotos, pinturas, video WebM, categorías temáticas | Revisa la licencia en cada archivo (el script lo hace solo). Opcional: `haswbstatement:P6216=Q19652` (dominio público declarado, se pierden muchos) o `haswbstatement:P275=Q6938433` (CC0). Además: `filetype:bitmap` o `filetype:video`; tamaño con `filew:>` y `fileh:>`; por tema con `incategory:"…"` |
| [Internet Archive](https://archive.org) | Cine de archivo y home movies: colecciones `prelinger`, `home_movies`, `universal_newsreels`, `silent_films`, `animationandcartoons`, `ephemera` | `licenseurl:*publicdomain*` (no todos lo declaran; revisa la página) |
| [Art Institute of Chicago](https://www.artic.edu/collection) | Pinturas y dibujos en alta resolución (IIIF) | `is_public_domain=1` en la web; `query[term][is_public_domain]=true` en la API |
| [The Met](https://www.metmuseum.org/art/collection) | Pinturas, objetos, fotos antiguas | `showOnly=openAccess`; en la API, `isPublicDomain` de cada objeto |
| [NASA](https://images.nasa.gov) | Cielo, nebulosas, Tierra, Sol y Luna, en foto y video | En general libre; revisa si el crédito es de ESA, JPL-Caltech con terceros, etc. |
| [Library of Congress](https://www.loc.gov/photos/) | Fotografía documental (FSA/OWI, Detroit Publishing), vida cotidiana | «No known restrictions»: revisa el «Rights Advisory» de cada foto |
| [Flickr The Commons](https://www.flickr.com/commons) | Archivos nacionales (Nationaal Archief, Suecia, Smithsonian): vida cotidiana de 1900 a 1970 | `is_commons=true` (sin restricciones de copyright conocidas) |
| [Openverse](https://openverse.org) | Buscador que reúne fuentes CC | `license=cc0,pdm` |
| [Europeana](https://www.europeana.eu) | Museos y archivos europeos | `reusability=open` |
| [Smithsonian Open Access](https://www.si.edu/openaccess) | Objetos y fotos | Filtro «CC0» |
