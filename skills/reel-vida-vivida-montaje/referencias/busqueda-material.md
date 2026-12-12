# Material para «vida vivida (montaje, recap, vlog)»: dónde y cómo buscarlo

Lo ideal es material propio: fotos y clips del usuario. Si no hay, o para probar la plantilla, los home movies y la foto de vida cotidiana de archivos nacionales dan justo esa textura de recuerdo. Busca acciones cortas y reconocibles: reír, brindar, correr al mar, viajar, leer, tomar café.

## Qué material pide cada escena

| Escena del formato | Qué buscar | Cómo debe verse | Mejores fuentes |
|---|---|---|---|
| Momentos de verano / viaje | playa, alberca, carretera, tren, campamento | tomas de 1 a 3 s con movimiento y color de época | Internet Archive (home_movies), Flickr Commons |
| Celebraciones | cumpleaños, boda, brindis, baile | acción clara que se entienda en un segundo | Internet Archive (home_movies), Commons (Weddings) |
| Amigos / grupo | grupos riendo, abrazos, foto grupal | plano medio, sin primeros planos de una sola persona | Commons (Friends, Picnics), Library of Congress |
| Días lentos | café, libro, ventana, lluvia, cocina | luz suave e interior | Commons (Cafés, Reading, Rain at night) |
| Fotos de época para el recap | vida cotidiana de los años 30 a 70 | series coherentes por década | Flickr Commons (Nationaal Archief), Library of Congress |

## Búsquedas listas

Copia la búsqueda en el buscador indicado o abre el enlace, que ya trae el tipo de archivo. En Commons, el script lee la licencia de cada archivo y deja solo dominio público, CC0 y CC BY; con `--solo-dp` deja solo dominio público y CC0. Si buscas a mano, revisa la licencia en la página de cada archivo. `haswbstatement:P6216=Q19652` filtra a dominio público declarado, pero muchos archivos que sí lo son no traen esa declaración y se quedarían fuera.

### Momentos de verano / viaje

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Internet Archive | `collection:home_movies AND (beach OR swimming OR pool)` | video | [abrir](https://archive.org/search?query=collection%3Ahome_movies+AND+%28beach+OR+swimming+OR+pool%29) |
| Internet Archive | `collection:home_movies AND (vacation OR trip OR train)` | video | [abrir](https://archive.org/search?query=collection%3Ahome_movies+AND+%28vacation+OR+trip+OR+train%29) |
| Flickr The Commons | `beach 1960s` | imagen | [abrir](https://www.flickr.com/search/?text=beach+1960s&is_commons=true) |

### Celebraciones

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Internet Archive | `collection:home_movies AND (birthday OR party OR wedding)` | video | [abrir](https://archive.org/search?query=collection%3Ahome_movies+AND+%28birthday+OR+party+OR+wedding%29) |
| Wikimedia Commons | `incategory:Weddings 1950s` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3AWeddings+1950s+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |

### Amigos / grupo

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:Friends` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3AFriends+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `incategory:Picnics` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3APicnics+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Library of Congress | `friends laughing` | imagen | [abrir](https://www.loc.gov/photos/?q=friends+laughing&fa=online-format%3Aimage) |

### Días lentos

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:Cafés interior` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3ACaf%C3%A9s+interior+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `incategory:Reading` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3AReading+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `coffee cup window rain` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=coffee+cup+window+rain+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |

### Fotos de época para el recap

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Flickr The Commons | `Nationaal Archief 1960` | imagen | [abrir](https://www.flickr.com/search/?text=Nationaal+Archief+1960&is_commons=true) |
| Wikimedia Commons | `incategory:"Nationaal Archief"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Nationaal+Archief%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Library of Congress | `farm security administration kitchen` | imagen | [abrir](https://www.loc.gov/photos/?q=farm+security+administration+kitchen&fa=online-format%3Aimage) |

## Prompt para un agente (cópialo y cambia lo que está entre llaves)

```text
Eres investigador de material de archivo para un reel vertical 9:16 del formato «vida vivida (montaje, recap, vlog)».
Tema del reel: {TEMA}. Necesito {N} candidatos por cada tipo de escena de esta lista:
- Momentos de verano / viaje: playa, alberca, carretera, tren, campamento
- Celebraciones: cumpleaños, boda, brindis, baile
- Amigos / grupo: grupos riendo, abrazos, foto grupal
- Días lentos: café, libro, ventana, lluvia, cocina
- Fotos de época para el recap: vida cotidiana de los años 30 a 70
Busca en este orden: Internet Archive (home_movies), Flickr The Commons, Wikimedia Commons, Library of Congress. Usa las búsquedas de la sección «Búsquedas listas» de
skills/reel-vida-vivida-montaje/referencias/busqueda-material.md como punto de partida y varíalas con sinónimos
del tema (en inglés rinden más).
Acepta solo dominio público, CC0 o Public Domain Mark (CC BY solo si lo marcas para el crédito).
Descarta marcas de agua, texto quemado, logotipos, personas reconocibles en primer plano, personas reconocibles en primer plano si la pieza es de marca.
Requisitos: acciones cortas que se entiendan en 1 s; varias tomas por tema para cortar al golpe; misma época y textura dentro del reel.
Entrega una tabla con: n, escena, fuente, título, autor, licencia, resolución o duración, url de la página,
url del archivo, por qué sirve (una línea) y dónde cae el recorte 9:16 (izquierda, centro o derecha, o segundos del clip).
Antes de entregar, abre cada página y confirma la licencia. Ordena de mejor a peor dentro de cada escena.
```

## Buscar y bajar con el script

```bash
# todas las búsquedas de esta skill de un jalón (deja candidatos.csv + hoja.jpg para elegir)
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
# una sola búsqueda, ya con descarga de originales
python3 scripts/buscar_material.py --fuente commons --q 'collection:home_movies AND beach' --tipo video --n 30 --salida material/verano --bajar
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
