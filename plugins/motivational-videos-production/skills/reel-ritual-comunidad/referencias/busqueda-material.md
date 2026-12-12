# Material para «ritual cósmico y poético (pieza recurrente de comunidad)»: dónde y cómo buscarlo

Cada semana sale una pieza que la comunidad espera. Lleva un fondo cósmico o íntimo que cambia poco (nebulosa, noche, vela) y una figura fija. El perfil de la figura de palabras se puede sacar de siluetas de retrato del siglo XVIII o XIX, que están en dominio público.

## Qué material pide cada escena

| Escena del formato | Qué buscar | Cómo debe verse | Mejores fuentes |
|---|---|---|---|
| Nebulosa / campo de estrellas | nebulosas, cúmulos, Vía Láctea | oscura, con zonas de color suave; foto o video | NASA, Commons (Nebulae, Night sky, Stars) |
| Perfil humano para la figura de palabras | silueta de perfil, retrato de perfil | contorno limpio y una sola cabeza de perfil | Commons (Silhouette portraits, Silhouettes) |
| Vela / intimidad | vela encendida, mesa con cuadernos, manos escribiendo | luz cálida y mucho negro | Commons (Candles, Notebooks) |
| Calle mojada de noche | pavimento mojado con reflejos, lluvia nocturna | luces desenfocadas y tonos fríos | Commons (Rain at night, Wet roads, Streets at night) |
| Clase o grupo (ritual de estudio) | gente haciendo ejercicio en grupo, pilates, calistenia de época | plano general sin rostros en primer plano | Internet Archive, Commons (Pilates, Calisthenics) |

## Búsquedas listas

Copia la búsqueda en el buscador indicado o abre el enlace, que ya trae el tipo de archivo. En Commons, el script lee la licencia de cada archivo y deja solo dominio público, CC0 y CC BY; con `--solo-dp` deja solo dominio público y CC0. Si buscas a mano, revisa la licencia en la página de cada archivo. `haswbstatement:P6216=Q19652` filtra a dominio público declarado, pero muchos archivos que sí lo son no traen esa declaración y se quedarían fuera.

### Nebulosa / campo de estrellas

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| NASA Image and Video Library | `nebula` | imagen | [abrir](https://images.nasa.gov/search?q=nebula&media=image) |
| NASA Image and Video Library | `nebula` | video | [abrir](https://images.nasa.gov/search?q=nebula&media=video) |
| Wikimedia Commons | `incategory:Nebulae` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3ANebulae+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `incategory:"Night sky" stars` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Night+sky%22+stars+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |

Hubble y Webb vía ESA están en CC BY 4.0: van con crédito (ESA/Hubble o ESA/Webb). Las de NASA/JPL en general no llevan derechos.

### Perfil humano para la figura de palabras

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:"Silhouette portraits"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Silhouette+portraits%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `profile silhouette portrait 18th century` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=profile+silhouette+portrait+18th+century+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| The Met (Open Access) | `silhouette portrait` | imagen | [abrir](https://www.metmuseum.org/art/collection/search?q=silhouette+portrait&showOnly=openAccess) |

### Vela / intimidad

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:Candles dark` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3ACandles+dark+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `candle flame` | video | [abrir](https://commons.wikimedia.org/w/index.php?search=candle+flame+filetype%3Avideo&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `incategory:Notebooks` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3ANotebooks+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |

### Calle mojada de noche

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:"Rain at night"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Rain+at+night%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `incategory:"Wet roads"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Wet+roads%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `rain night street` | video | [abrir](https://commons.wikimedia.org/w/index.php?search=rain+night+street+filetype%3Avideo&ns6=1&title=Special%3ASearch) |

### Clase o grupo (ritual de estudio)

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Internet Archive | `(calisthenics OR exercise OR gymnastics) AND mediatype:movies AND year:[1900 TO 1950]` | video | [abrir](https://archive.org/search?query=%28calisthenics+OR+exercise+OR+gymnastics%29+AND+mediatype%3Amovies+AND+year%3A%5B1900+TO+1950%5D) |
| Wikimedia Commons | `incategory:Pilates` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3APilates+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `incategory:Calisthenics` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3ACalisthenics+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |

## Prompt para un agente (cópialo y cambia lo que está entre llaves)

```text
Eres investigador de material de archivo para un reel vertical 9:16 del formato «ritual cósmico y poético (pieza recurrente de comunidad)».
Tema del reel: {TEMA}. Necesito {N} candidatos por cada tipo de escena de esta lista:
- Nebulosa / campo de estrellas: nebulosas, cúmulos, Vía Láctea
- Perfil humano para la figura de palabras: silueta de perfil, retrato de perfil
- Vela / intimidad: vela encendida, mesa con cuadernos, manos escribiendo
- Calle mojada de noche: pavimento mojado con reflejos, lluvia nocturna
- Clase o grupo (ritual de estudio): gente haciendo ejercicio en grupo, pilates, calistenia de época
Busca en este orden: NASA, Wikimedia Commons, Internet Archive, The Met. Usa las búsquedas de la sección «Búsquedas listas» de
skills/reel-ritual-comunidad/referencias/busqueda-material.md como punto de partida y varíalas con sinónimos
del tema (en inglés rinden más).
Acepta solo dominio público, CC0 o Public Domain Mark (CC BY solo si lo marcas para el crédito).
Descarta marcas de agua, texto quemado, logotipos, personas reconocibles en primer plano.
Requisitos: fondo que funcione cada semana sin cansar; figura de perfil limpia; tonos oscuros con un acento cálido o dorado.
Entrega una tabla con: n, escena, fuente, título, autor, licencia, resolución o duración, url de la página,
url del archivo, por qué sirve (una línea) y dónde cae el recorte 9:16 (izquierda, centro o derecha, o segundos del clip).
Antes de entregar, abre cada página y confirma la licencia. Ordena de mejor a peor dentro de cada escena.
```

## Buscar y bajar con el script

```bash
# todas las búsquedas de esta skill de un jalón (deja candidatos.csv + hoja.jpg para elegir)
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
# una sola búsqueda, ya con descarga de originales
python3 scripts/buscar_material.py --fuente commons --q 'nebula' --tipo imagen --n 30 --salida material/nebulosas --bajar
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
