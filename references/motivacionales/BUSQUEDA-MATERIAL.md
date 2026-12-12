# Buscar material libre para los reels motivacionales

Cada skill de video motivacional trae su propia guía de material en `skills/<skill>/referencias/busqueda-material.md`. En cada guía viene qué imagen, pintura o video pide cada escena, búsquedas listas con su enlace, un prompt para que un agente haga la búsqueda y las reglas de licencia. También trae su lote de búsquedas en `plantillas/busquedas_material.json`, que se corre con `scripts/buscar_material.py`.

| Skill | Qué se busca sobre todo | Guía |
|---|---|---|
| `efecto-just-start` | plano fijo de un muro o fachada con alguien que actúa; siluetas recortables | [busqueda-material.md](../../skills/efecto-just-start/referencias/busqueda-material.md) |
| `reel-imagen-quieta-frase` | luz moteada, rayos entre árboles, agua oscura, atardeceres con silueta, Friedrich, Hammershøi, home movies Super 8 | [busqueda-material.md](../../skills/reel-imagen-quieta-frase/referencias/busqueda-material.md) |
| `reel-texto-es-la-imagen` | interiores pintados con muro de color, objetos vintage, foto B/N documental, series para collage, papel | [busqueda-material.md](../../skills/reel-texto-es-la-imagen/referencias/busqueda-material.md) |
| `reel-ensayo-mixed-media` | retratos de estudio y cine mudo, carteles antiguos, grabados y mapas celestes para círculos, láminas de anatomía (cerebro), bodegones y especias, objetos redondos, texturas de pantalla | [busqueda-material.md](../../skills/reel-ensayo-mixed-media/referencias/busqueda-material.md) |
| `reel-simbolo-match-cut` | muchas imágenes con la misma forma al centro: sol, luna, eclipses, monedas, espirales, latte art, hilo | [busqueda-material.md](../../skills/reel-simbolo-match-cut/referencias/busqueda-material.md) |
| `reel-ritual-comunidad` | nebulosas (NASA), siluetas de perfil antiguas, velas, calle mojada de noche, ejercicio en grupo de época | [busqueda-material.md](../../skills/reel-ritual-comunidad/referencias/busqueda-material.md) |
| `reel-vida-vivida-montaje` | home movies (playa, viajes, fiestas), vida cotidiana de archivos nacionales, amigos, cafés | [busqueda-material.md](../../skills/reel-vida-vivida-montaje/referencias/busqueda-material.md) |
| `reel-flat-lay-producto` | objetos de museo sobre fondo neutro, flores prensadas, ilustración botánica, texturas | [busqueda-material.md](../../skills/reel-flat-lay-producto/referencias/busqueda-material.md) |
| `reel-animacion-ilustrada` | referencias de boceto, empaste, nocturnos y animación dibujada a mano de época; papel y lienzo | [busqueda-material.md](../../skills/reel-animacion-ilustrada/referencias/busqueda-material.md) |
| `comercial-deportivo-ritmo` | Olimpiadas de 1924, Universal Newsreels, boxeo de Edison, Sandow, Muybridge | [busqueda-material.md](../../skills/comercial-deportivo-ritmo/referencias/busqueda-material.md) |

`guion-reels-motivacionales` no lleva guía porque solo escribe el texto.

## Sintaxis rápida

| Buscador | Lo más útil |
|---|---|
| Wikimedia Commons (búsqueda clásica, espacio «Archivo») | `filetype:bitmap` / `filetype:video` · `incategory:"Brick walls"` · `filew:>3000` · `fileh:>2000` · `haswbstatement:P6216=Q19652` (dominio público) · `haswbstatement:P275=Q6938433` (CC0) · `-drawing` para excluir |
| Internet Archive | `collection:home_movies` · `collection:prelinger` · `collection:universal_newsreels` · `mediatype:movies` · `year:[1890 TO 1935]` · `licenseurl:*publicdomain*` · `subject:(sports)` |
| Art Institute of Chicago | web: `?q=…&is_public_domain=1` · API: `/api/v1/artworks/search?q=…&query[term][is_public_domain]=true` (imagen IIIF: `/iiif/2/{image_id}/full/1686,/0/default.jpg`) |
| The Met | web: `?q=…&showOnly=openAccess` · API: `/public/collection/v1.1/search?q=…&hasImages=true` y en cada objeto `isPublicDomain` (la búsqueda `v1/search` se retiró el 1 de octubre de 2026) |
| NASA | `images-api.nasa.gov/search?q=…&media_type=image` o `video` |
| Library of Congress | `loc.gov/photos/?q=…&fa=online-format:image` (agrega `&fo=json` para la API) |
| Openverse | `openverse.org/search/image?q=…&license=cc0,pdm` |
| Flickr The Commons | `flickr.com/search/?text=…&is_commons=true` |
| Europeana | `europeana.eu/es/search?query=…&reusability=open` |

La sintaxis de cada buscador se probó el 12 de diciembre de 2026. Las búsquedas de Internet Archive, Art Institute, The Met, NASA y Library of Congress se corrieron todas y dan resultados. En Commons se comprobó que existen las categorías que se usan y se corrieron solo algunas búsquedas, porque la API devolvió límites de tasa (HTTP 429). Si una te sale vacía, quita `incategory:` o el filtro de tamaño. Si Commons responde 429, espera uno o dos minutos: el script reintenta solo.
