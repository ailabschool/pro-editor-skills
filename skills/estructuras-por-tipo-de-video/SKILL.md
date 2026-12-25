---
name: estructuras-por-tipo-de-video
description: "Úsala al empezar un video con Pro Editor cuando ya sabes de qué va pero no en qué orden: da la estructura de bloques para tutorial, biografía, noticia, motivacional, venta, lista o top, documental, ensayo a cámara, dato suelto y explicativo de papel, con duración, estilo sugerido y el montaje.json listo para llenar. Sirve en 16:9 y 9:16. Para sacar la plantilla necesita solo Python; para renderizar, la skill montaje-por-bloques."
---

# Estructuras por tipo de video

```bash
python3 scripts/kit/bloques.py --plantilla                          # la lista
python3 scripts/kit/bloques.py --plantilla biografia > montaje.json # el plan para llenar
```

![Las diez estructuras a escala de tiempo](estructuras.jpg)

## Cómo usarla
1. Elige por **lo que el que mira debe hacer al final**, no por el tema: aprender (tutorial, papel), conocer (biografía, documental), entender (noticia, ensayo, dato), moverse (motivacional), comprar (venta), guardar (lista).
2. Saca la plantilla y llena textos, datos y rutas. Los de fábrica son de relleno: **ningún número, nombre ni frase de la plantilla es real**.
3. Cambia la `piel` por el estilo que toque. `que-estilos-combinan` ayuda si vas a mezclar.
4. Las duraciones son el mínimo. **Para alargar, estira las tomas, no las piezas**; para acortar, quita bloques enteros.
5. Arma con `montaje-por-bloques` y resuelve los avisos.

## Las estructuras
### `tutorial`: enseñar a hacer algo en 3 a 5 pasos
toma → **pregunta** → **lista** → toma → toma → toma → **comparación** → **cierre** · esqueleto de 23 s · piel `comparativa-boceto-final`

Resultado primero, luego los pasos. Una toma entre cada dos piezas de texto.

### `biografia`: contar quién es alguien
*estilo* → **dato** → **línea de tiempo** → toma → **cita** → *estilo* → **cierre** · esqueleto de 26 s · piel `montaje-biografia-texto-grande`

Empieza por el logro, no por el nacimiento. La línea de tiempo va después del gancho.

### `noticia`: explicar una noticia y por qué importa
*estilo* → **dato** → toma → **definición** → **comparación** → **pregunta** → **cierre** · esqueleto de 22 s · piel `kinetic-typography-video-ensayo`

Qué pasó, el dato, qué cambia para ti. Si no hay fuente, no hay dato.

### `motivacional`: mover a la acción
*estilo* → **pregunta** → toma → **lista** → toma → **cierre** · esqueleto de 18 s · piel `edit-motivacional-palabra-gotica`

Sube la energía, corta a silencio, remata. Un solo texto largo en todo el video.

### `venta`: ofrecer un servicio sin sonar a anuncio
**pregunta** → **comparación** → toma → **lista** → **cita** → **cierre** · esqueleto de 22 s · piel `ai-lab-school`

Problema con número, prueba, y un solo llamado.

### `lista`: top 3 o recomendaciones
**pregunta** → **capítulo** → toma → **capítulo** → toma → **capítulo** → toma → **cierre** · esqueleto de 17 s · piel `recomendacion-dia-n-cartel`

Del 3 al 1. Cada punto lleva su imagen; el número manda.

### `documental`: historia con archivo
*estilo* → **línea de tiempo** → toma → **tarjeta** → **cita** → puente «hoy» → toma → **cierre** · esqueleto de 28 s · piel `montaje-documental-archivo-tipografico`

Fecha, lugar, conflicto. Máximo dos estilos: el de archivo y uno invitado.

### `ensayo`: defender una idea a cámara
*estilo* → **capítulo** → *estilo* → **cita** → *estilo* → **barras** → *estilo* → **cierre** · esqueleto de 32 s · piel `cabeza-parlante-texto-lateral-tv`

Una idea por capítulo. Vuelve a la cara después de cada pieza.

### `dato`: un solo dato bien contado
**pregunta** → **dato** → toma → **cierre** · esqueleto de 8 s · piel `subtitulado-luminoso`

Pregunta, cifra, qué significa. Nada más.

### `papel`: explicar con las manos: papel, tinta, cuaderno
*estilo* → **lista** → puente «entonces» → *estilo* → **tarjeta** → puente → *estilo* → **cierre** · esqueleto de 28 s · piel `animacion-papel-rojo-negro`

Los tres estilos de papel conviven; el puente siempre es rasgado o mancha.

## Reglas que valen para todas
- **El primer bloque promete y el penúltimo cumple.** Si no coinciden, cambia el primero.
- En los primeros 3 s: una cara, un resultado o una pregunta. Nunca el logotipo.
- Entre dos piezas de texto va una toma. Si no tienes, ponle `"toma"` de fondo a una.
- En vertical, un bloque menos que en horizontal: se ve parado y con el pulgar listo.
- Un llamado, al final, con una sola acción.
- Noticia y biografía: cada dato con su fuente. Venta: solo resultados y testimonios reales, con permiso.

## Para variar sin romperla
- **Empieza por el final**: mueve el dato o la cita más fuerte al segundo 0 y vuelve a la pregunta.
- **Cambia dato por comparación** cuando el número solo no dice nada.
- **Cambia lista por capítulos** si cada punto necesita más de 5 s.
- **Serie**: misma estructura y piel en todos los episodios; cambia solo la portada (`portadas-y-cierres`).

## Qué hay en la skill
`scripts/kit/bloques.py`, `scripts/kit/continuaciones.json` (ahí están las plantillas: agrega las tuyas en `plantillas`) y `scripts/kit/pieles.json`.
