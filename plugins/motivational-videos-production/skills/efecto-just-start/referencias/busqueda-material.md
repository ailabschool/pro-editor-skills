# Material para «efecto just start (plano fijo + palabra en el pulso)»: dónde y cómo buscarlo

El efecto se sostiene en un solo plano fijo. Hay un muro o una fachada con aire arriba para el texto, y un sujeto pequeño que cruza o actúa cada palabra. La variante silueta pide una figura que se pueda recortar limpia. La música y los efectos se generan por código, así que aquí solo se busca imagen.

## Qué material pide cada escena

| Escena del formato | Qué buscar | Cómo debe verse | Mejores fuentes |
|---|---|---|---|
| Plano fijo con sujeto que actúa | video en trípode de una persona que camina, se detiene, duda o arranca frente a un muro, una puerta o una fachada | cámara quieta de 8 s o más, sujeto chico en un tercio y muro limpio arriba | Internet Archive (home_movies, prelinger), Commons video |
| Fondo fijo para componer tu propio sujeto | foto de muro, fachada, puerta o banqueta con luz dura y sombras largas | horizontal de 3400 px o más para sacar el 9:16, sin gente, con un plano de piso visible | Commons (Brick walls, Facades), Library of Congress |
| Variante silueta sobre color | figura completa a contraluz o sobre fondo liso | contorno nítido, pose legible (caminar, saltar, brazos abiertos) | Commons (Silhouettes of people), Openverse CC0 |

## Búsquedas listas

Copia la búsqueda en el buscador indicado o abre el enlace, que ya trae el tipo de archivo. En Commons, el script lee la licencia de cada archivo y deja solo dominio público, CC0 y CC BY; con `--solo-dp` deja solo dominio público y CC0. Si buscas a mano, revisa la licencia en la página de cada archivo. `haswbstatement:P6216=Q19652` filtra a dominio público declarado, pero muchos archivos que sí lo son no traen esa declaración y se quedarían fuera.

### Plano fijo con sujeto que actúa

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Internet Archive | `collection:home_movies AND (sidewalk OR street OR wall OR doorway)` | video | [abrir](https://archive.org/search?query=collection%3Ahome_movies+AND+%28sidewalk+OR+street+OR+wall+OR+doorway%29) |
| Internet Archive | `collection:prelinger AND subject:(pedestrians OR streets)` | video | [abrir](https://archive.org/search?query=collection%3Aprelinger+AND+subject%3A%28pedestrians+OR+streets%29) |
| Wikimedia Commons | `Lumière film street` | video | [abrir](https://commons.wikimedia.org/w/index.php?search=Lumi%C3%A8re+film+street+filetype%3Avideo&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `man walking past wall` | video | [abrir](https://commons.wikimedia.org/w/index.php?search=man+walking+past+wall+filetype%3Avideo&ns6=1&title=Special%3ASearch) |

En los home movies busca tramos donde la cámara se quedó quieta; muchos duran poco, así que conviene revisar con la hoja de contacto de `ffmpeg` o con el visor de Archive.

### Fondo fijo para componer tu propio sujeto

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:"Brick walls" sunlight shadow filew:>3000` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Brick+walls%22+sunlight+shadow+filew%3A%3E3000+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `incategory:Facades doorway shadow filew:>3000` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3AFacades+doorway+shadow+filew%3A%3E3000+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `sunlit wall long shadow` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=sunlit+wall+long+shadow+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Library of Congress | `street corner wall shadow` | imagen | [abrir](https://www.loc.gov/photos/?q=street+corner+wall+shadow&fa=online-format%3Aimage) |

### Variante silueta sobre color

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:"Silhouettes of people"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Silhouettes+of+people%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `silhouette person backlit jumping` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=silhouette+person+backlit+jumping+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Openverse | `silhouette person walking` | imagen | [abrir](https://openverse.org/search/image?q=silhouette+person+walking&license=cc0%2Cpdm) |

## Prompt para un agente (cópialo y cambia lo que está entre llaves)

```text
Eres investigador de material de archivo para un reel vertical 9:16 del formato «efecto just start (plano fijo + palabra en el pulso)».
Tema del reel: {TEMA}. Necesito {N} candidatos por cada tipo de escena de esta lista:
- Plano fijo con sujeto que actúa: video en trípode de una persona que camina, se detiene, duda o arranca frente a un muro, una puerta o una fachada
- Fondo fijo para componer tu propio sujeto: foto de muro, fachada, puerta o banqueta con luz dura y sombras largas
- Variante silueta sobre color: figura completa a contraluz o sobre fondo liso
Busca en este orden: Internet Archive, Wikimedia Commons, Library of Congress, Openverse. Usa las búsquedas de la sección «Búsquedas listas» de
skills/efecto-just-start/referencias/busqueda-material.md como punto de partida y varíalas con sinónimos
del tema (en inglés rinden más).
Acepta solo dominio público, CC0 o Public Domain Mark (CC BY solo si lo marcas para el crédito).
Descarta marcas de agua, texto quemado, logotipos, personas reconocibles en primer plano.
Requisitos: plano fijo sin movimiento de cámara; sujeto que actúe (duda, tropieza, arranca); muro claro para texto blanco en negrita.
Entrega una tabla con: n, escena, fuente, título, autor, licencia, resolución o duración, url de la página,
url del archivo, por qué sirve (una línea) y dónde cae el recorte 9:16 (izquierda, centro o derecha, o segundos del clip).
Antes de entregar, abre cada página y confirma la licencia. Ordena de mejor a peor dentro de cada escena.
```

## Buscar y bajar con el script

```bash
# todas las búsquedas de esta skill de un jalón (deja candidatos.csv + hoja.jpg para elegir)
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
# una sola búsqueda, ya con descarga de originales
python3 scripts/buscar_material.py --fuente commons --q 'Lumière film street' --tipo video --n 30 --salida material/plano_fijo --bajar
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
