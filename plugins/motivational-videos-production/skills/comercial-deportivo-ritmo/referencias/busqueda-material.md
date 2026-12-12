# Material para «comercial deportivo de ritmo»: dónde y cómo buscarlo

Hacen falta muchos planos cortos con **movimiento fuerte y legible** (golpe, salto, arranque, giro) para cortar al golpe y hacer match cuts por dirección. El archivo deportivo en dominio público (Olimpiadas antiguas, noticieros, Muybridge, Edison) da un look oscuro y granulado muy de comercial cuando se gradúa en negro con un acento de color. Para una marca real, lo mejor es grabar material propio y usar esto para la prueba o como textura.

## Qué material pide cada escena

| Escena del formato | Qué buscar | Cómo debe verse | Mejores fuentes |
|---|---|---|---|
| Atletismo / arranque / carrera | salidas, sprints, saltos, vallas | movimiento claro de izquierda a derecha o de frente; planos de 0.3 a 1 s | Commons (1924 Summer Olympics), Internet Archive (universal_newsreels) |
| Boxeo / combate | golpes, guardia, sombra, saco | primeros planos o planos medios con impacto | Commons (Boxing films), Internet Archive (silent_films) |
| Fuerza / gym de época | halterofilia, cultura física, mancuernas, Sandow | torso y esfuerzo; ideal para el preset de disciplina | Commons (Weightlifting, Physical culture, Eugen Sandow) |
| Estudios de movimiento | secuencias de Muybridge (correr, saltar, lanzar) | fondo liso que sirve para el match cut y la silueta | Commons (Eadweard Muybridge) |
| Multitud / estadio | público, gradas, banderas | para el respiro antes del remate | Internet Archive (universal_newsreels), Commons |

## Búsquedas listas

Copia la búsqueda en el buscador indicado o abre el enlace, que ya trae el tipo de archivo. En Commons, el script lee la licencia de cada archivo y deja solo dominio público, CC0 y CC BY; con `--solo-dp` deja solo dominio público y CC0. Si buscas a mano, revisa la licencia en la página de cada archivo. `haswbstatement:P6216=Q19652` filtra a dominio público declarado, pero muchos archivos que sí lo son no traen esa declaración y se quedarían fuera.

### Atletismo / arranque / carrera

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `1924 Olympics` | video | [abrir](https://commons.wikimedia.org/w/index.php?search=1924+Olympics+filetype%3Avideo&ns6=1&title=Special%3ASearch) |
| Internet Archive | `Olympic Games 1924 AND mediatype:movies` | video | [abrir](https://archive.org/search?query=Olympic+Games+1924+AND+mediatype%3Amovies) |
| Internet Archive | `collection:universal_newsreels AND (track OR race OR sprint)` | video | [abrir](https://archive.org/search?query=collection%3Auniversal_newsreels+AND+%28track+OR+race+OR+sprint%29) |

### Boxeo / combate

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `boxing` | video | [abrir](https://commons.wikimedia.org/w/index.php?search=boxing+filetype%3Avideo&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `Edison boxing` | video | [abrir](https://commons.wikimedia.org/w/index.php?search=Edison+boxing+filetype%3Avideo&ns6=1&title=Special%3ASearch) |
| Internet Archive | `boxing AND mediatype:movies AND year:[1890 TO 1930]` | video | [abrir](https://archive.org/search?query=boxing+AND+mediatype%3Amovies+AND+year%3A%5B1890+TO+1930%5D) |

### Fuerza / gym de época

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:Weightlifting` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3AWeightlifting+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `incategory:"Eugen Sandow"` | video | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Eugen+Sandow%22+filetype%3Avideo&ns6=1&title=Special%3ASearch) |
| Internet Archive | `(weightlifting OR calisthenics OR "physical culture") AND mediatype:movies AND year:[1890 TO 1940]` | video | [abrir](https://archive.org/search?query=%28weightlifting+OR+calisthenics+OR+%22physical+culture%22%29+AND+mediatype%3Amovies+AND+year%3A%5B1890+TO+1940%5D) |

### Estudios de movimiento

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Wikimedia Commons | `incategory:"Eadweard Muybridge"` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=incategory%3A%22Eadweard+Muybridge%22+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |
| Wikimedia Commons | `Muybridge animated` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=Muybridge+animated+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |

### Multitud / estadio

| Fuente | Búsqueda | Tipo | Abrir |
|---|---|---|---|
| Internet Archive | `collection:universal_newsreels AND (stadium OR crowd OR football)` | video | [abrir](https://archive.org/search?query=collection%3Auniversal_newsreels+AND+%28stadium+OR+crowd+OR+football%29) |
| Wikimedia Commons | `stadium crowd 1920s` | imagen | [abrir](https://commons.wikimedia.org/w/index.php?search=stadium+crowd+1920s+filetype%3Abitmap&ns6=1&title=Special%3ASearch) |

## Artistas y obras que funcionan para este formato

Para material en movimiento: los Juegos Olímpicos de 1924 (*The Olympic Games in Paris 1924*, en dominio público y ya probado en esta skill), los Universal Newsreels (Internet Archive), los cortos de Edison de 1890 a 1910 (boxeo, Sandow) y las secuencias de Muybridge. **Evita** *Olympia* (1938), British Pathé y las transmisiones de TV: tienen derechos.

## Prompt para un agente (cópialo y cambia lo que está entre llaves)

```text
Eres investigador de material de archivo para un reel vertical 9:16 del formato «comercial deportivo de ritmo».
Tema del reel: {TEMA}. Necesito {N} candidatos por cada tipo de escena de esta lista:
- Atletismo / arranque / carrera: salidas, sprints, saltos, vallas
- Boxeo / combate: golpes, guardia, sombra, saco
- Fuerza / gym de época: halterofilia, cultura física, mancuernas, Sandow
- Estudios de movimiento: secuencias de Muybridge (correr, saltar, lanzar)
- Multitud / estadio: público, gradas, banderas
Busca en este orden: Wikimedia Commons (video), Internet Archive (universal_newsreels, silent_films), Library of Congress. Usa las búsquedas de la sección «Búsquedas listas» de
skills/comercial-deportivo-ritmo/referencias/busqueda-material.md como punto de partida y varíalas con sinónimos
del tema (en inglés rinden más).
Acepta solo dominio público, CC0 o Public Domain Mark (CC BY solo si lo marcas para el crédito).
Descarta marcas de agua, texto quemado, logotipos, personas reconocibles en primer plano, logos de noticiero o de transmisión.
Requisitos: planos de acción con movimiento fuerte y dirección clara; muchos candidatos (al menos 40) para cortar a 0.3–0.8 s; sin marcadores, logos ni texto de noticiero en pantalla.
Entrega una tabla con: n, escena, fuente, título, autor, licencia, resolución o duración, url de la página,
url del archivo, por qué sirve (una línea) y dónde cae el recorte 9:16 (izquierda, centro o derecha, o segundos del clip).
Antes de entregar, abre cada página y confirma la licencia. Ordena de mejor a peor dentro de cada escena.
```

## Buscar y bajar con el script

```bash
# todas las búsquedas de esta skill de un jalón (deja candidatos.csv + hoja.jpg para elegir)
python3 scripts/buscar_material.py --lote plantillas/busquedas_material.json --salida material/candidatos
# una sola búsqueda, ya con descarga de originales
python3 scripts/buscar_material.py --fuente commons --q 'boxing' --tipo video --n 30 --salida material/boxeo --bajar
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
