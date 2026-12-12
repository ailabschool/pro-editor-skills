# Material para «animación ilustrada 2D»: dónde y cómo buscarlo

La skill dibuja por código; el material libre sirve de **referencia de estilo y de textura**: bocetos para el trazo, óleos con empaste para el paso de boceto a pintura, nocturnos para la paleta de la colina de noche y las primeras animaciones a mano para el ritmo del doodle. También sirve de capa: papel y lienzo encima del dibujo.

## Qué material pide cada escena

| Escena del formato | Qué buscar | Cómo debe verse | Mejores fuentes |
|---|---|---|---|
| Boceto / trazo | dibujos a lápiz o tinta, estudios de figura | línea clara sobre papel claro | Commons (Sketches, Drawings by Leonardo da Vinci), Art Institute, The Met |
| Óleo con empaste | pinturas con pincelada visible y textura gruesa | detalle de pincelada en alta resolución | Commons (Impasto, Paintings by Vincent van Gogh), Art Institute |
| Nocturno / colina de noche | paisaje nocturno, luna, figura pequeña con luz | azules profundos y un punto de luz | Commons (Nocturnes (paintings), Paintings by Arkhip Kuindzhi), Art Institute |
| Animación dibujada a mano de época | primeros dibujos animados hechos a mano | para estudiar el ritmo y el trazo que «hierve» | Internet Archive (animationandcartoons), Commons (Gertie the Dinosaur) |
| Texturas de soporte | papel, cartulina, lienzo | plano y en alta resolución | Commons (Paper textures) |

## Búsquedas listas

Copia la búsqueda en el buscador indicado o abre el enlace, que ya trae el tipo de archivo. En Commons, el script lee la licencia de cada archivo y deja solo dominio público, CC0 y CC BY; con `--solo-dp` deja solo dominio público y CC0. Si buscas a mano, revisa la licencia en la página de cada archivo. `haswbstatement:P6216=Q19652` filtra a dominio público declarado, pero muchos archivos que sí lo son no traen esa declaración y se quedarían fuera.

### Boceto / trazo

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:Sketches figure` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3ASketches+figure+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Art Institute of Chicago | `sketch figure study` | imagen | [abrir](https://www.artic.edu/collection?q=sketch+figure+study&is_public_domain=1) |
| The Met (Open Access) | `drawing study` | imagen | [abrir](https://www.metmuseum.org/art/collection/search?q=drawing+study&showOnly=openAccess) |

### Óleo con empaste

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:Impasto` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3AImpasto+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `Van Gogh brushstrokes detail` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=Van+Gogh+brushstrokes+detail+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Art Institute of Chicago | `Van Gogh` | imagen | [abrir](https://www.artic.edu/collection?q=Van+Gogh&is_public_domain=1) |

### Nocturno / colina de noche

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:"Nocturnes (paintings)"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Nocturnes+%28paintings%29%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `incategory:"Paintings by Arkhip Kuindzhi"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Paintings+by+Arkhip+Kuindzhi%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Art Institute of Chicago | `moonlight night` | imagen | [abrir](https://www.artic.edu/collection?q=moonlight+night&is_public_domain=1) |

### Animación dibujada a mano de época

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Internet Archive | `(Fantasmagorie OR "Gertie the Dinosaur" OR "Winsor McCay") AND mediatype:movies` | video | [abrir](https://archive.org/search?query=%28Fantasmagorie+OR+%22Gertie+the+Dinosaur%22+OR+%22Winsor+McCay%22%29+AND+mediatype%3Amovies) |
| Wikimedia Commons | `incategory:"Gertie the Dinosaur"` | video | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Gertie+the+Dinosaur%22+filetype%3Avideo&ns6=1&title=Special%3ASearch) |

Úsalas como referencia o como pequeño homenaje con crédito, no como material central del reel.

### Texturas de soporte

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:"Paper textures"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Paper+textures%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `canvas texture` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=canvas+texture+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |

## Artistas y obras que funcionan para este formato

Vincent van Gogh (empaste, noches), Arkhip Kuindzhi (luz de luna), Leonardo da Vinci y Rembrandt (bocetos), Winsor McCay y Émile Cohl (primeras animaciones). Todos son de dominio público.

## Prompt para un agente (cópialo y cambia lo que está entre llaves)

```text
Eres investigador de material de archivo para un reel vertical 9:16 del formato «animación ilustrada 2D».
Tema del reel: {TEMA}. Necesito {N} candidatos por cada tipo de escena de esta lista:
- Boceto / trazo: dibujos a lápiz o tinta, estudios de figura
- Óleo con empaste: pinturas con pincelada visible y textura gruesa
- Nocturno / colina de noche: paisaje nocturno, luna, figura pequeña con luz
- Animación dibujada a mano de época: primeros dibujos animados hechos a mano
- Texturas de soporte: papel, cartulina, lienzo
Busca en este orden: Wikimedia Commons, Art Institute of Chicago, The Met, Internet Archive. Usa las búsquedas de la sección «Búsquedas listas» de
skills/reel-animacion-ilustrada/referencias/busqueda-material.md como punto de partida y varíalas con sinónimos
del tema (en inglés rinden más).
Acepta solo dominio público, CC0 o Public Domain Mark (CC BY solo si lo marcas para el crédito).
Descarta marcas de agua, texto quemado, logotipos, personas reconocibles en primer plano.
Requisitos: referencias de trazo, pincelada y paleta en alta resolución; texturas planas para superponer.
Entrega una tabla con: n, escena, fuente, título, autor, licencia, resolución o duración, url de la página,
url del archivo, por qué sirve (una línea) y dónde cae el recorte 9:16 (izquierda, centro o derecha, o segundos del clip).
Antes de entregar, abre cada página y confirma la licencia. Ordena de mejor a peor dentro de cada escena.
```

## Buscar y bajar con el script

```bash
# todas las búsquedas de esta skill de un jalón (deja candidatos.csv + hoja.jpg para elegir)
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
# una sola búsqueda, ya con descarga de originales
python3 scripts/buscar_material.py --fuente commons --q 'incategory:Impasto' --tipo imagen --n 30 --salida material/empaste --bajar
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
