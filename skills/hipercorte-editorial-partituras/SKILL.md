---
name: hipercorte-editorial-partituras
description: Úsala para editar por código un ensayo documental de hipercorte completo, de principio a fin, tomando la partitura medida de 30 videos (cortes, transiciones, cámara, color, sonido) y poniéndole tu tema, texto y material, en 16:9, 9:16 o 4:3. Necesita Python (OpenCV, Pillow, NumPy) y ffmpeg.
---

# Hipercorte editorial por partituras

Una **partitura** es la edición completa de un video separada de su contenido: cuántos cuadros dura cada plano, con qué transición entra, cómo se mueve la cámara, qué color tiene, qué suena y qué clase de escena es. El motor la vuelve a tocar con otro tema, otro texto y otro material. Hay 30, medidas cuadro por cuadro y completas (39 minutos, 3,539 planos): `references/hipercorte-editorial/partituras/`.

Sirve para dos cosas distintas:
- **Tocar una partitura**: quieres ese ritmo exacto con tu tema. Sigue «Tocar una partitura».
- **Componer lo tuyo**: ya entiendes el estilo y quieres una pieza propia. Usa las escenas y las reglas de aquí, y la skill `historia-con-evidencia`.

**Antes de elegir, míralas moverse:** [`docs/PARTITURAS.md`](https://github.com/ailabschool/pro-editor-skills/blob/main/docs/PARTITURAS.md) trae las 30 réplicas animadas, de principio a fin y en los dos formatos.

## La muestra: «Mide dos veces»

`examples/hipercorte_editorial/` toca completa la partitura 29 (29 s, 28 planos) con tomas filmadas de un taller de carpintería y tema propio. Empieza lento a propósito (una toma de 5.2 s), luego corta cada 13 a 15 cuadros, se calla en el taller vacío («Mide», «Marca», «Otra vez», cada vez más grande) y remata con tres palabras en un segundo.

```bash
python3 kit/material.py examples/hipercorte_editorial     # baja y corta las tomas (Mixkit: no se pueden repartir sueltas)
python3 examples/hipercorte_editorial/build_edl.py        # edl.json (16:9) y edl_916.json
```

Tres claves de su `partitura.json` que puedes usar en la tuya con ese `build_edl.py`:
- `reparto`: qué clip va en cada plano (`clip`, `in`, `foco`), decidido a mano. Repartir por etiquetas sirve para probar; para publicar, elige tú.
- `look`: un solo color para todas las tomas, para que rodajes distintos parezcan el mismo día.
- `base`: sombra suave en la parte baja, para que el subtítulo se lea sin sombra propia.

De las 30 réplicas, mira primero la **5** (hipercorte con documentos), la **8** (explicar con método) y la **13** (vertical de papel y recortes). Las demás son estudios de ritmo hechos con archivo de dominio público: varias comparten clips y enseñan la edición, no el acabado.

## Primero, oye una completa

En el repo viene todo lo necesario (182 clips y fotos de dominio público, voz de muestra y partitura). Un comando la rehace con sonido:

```bash
python3 kit/replica.py --lista                       # las 30
python3 kit/replica.py 12                            # la 12, en su formato original
python3 kit/replica.py 12 --formato 16:9 --p 1080    # la misma edición en el otro formato
python3 kit/replica.py 12 --hoja                     # solo una hoja de cuadros, en segundos
```

Eso funciona con el repo clonado. El paquete `.skill` no trae la biblioteca ni ese comando por su peso; con él, usa tu material como se explica abajo.

## Antes de usarla

1. `pip install opencv-python numpy pillow` y ffmpeg en el PATH. SciPy es opcional (sonido).
2. Las letras vienen en `kit/fonts`; no las cambies.
3. Reúne material: una carpeta con clips de 4–6 s sin cortes ni rótulos y su `indice.json`:
   `[{"f":"manos_01.mp4","tags":["manos"],"foco":[0.5,0.4],"dur":5,"mate":"opcional_matte.mp4"}]`.
   `foco` es el centro del sujeto: de ahí se encuadra en vertical. `mate` es el recorte de la persona (skill `preparar-material-propio`). Con 80–150 clips variados no se repiten.
   Algunas partituras traen escrito el nombre del clip que usó la réplica (`p.clip`, `p.clips`). Si tu biblioteca no lo tiene, la escena toma otro con la misma etiqueta; para dirigirla tú, escribe ahí el nombre de tu archivo.
   Para ver un ejemplo que ya funciona: `examples/hipercorte_editorial/` (`python3 build_edl.py`). El origen y la licencia de cada clip de las réplicas están en `material/hipercorte/CREDITS.md`.
4. `python3 kit/verificar.py examples/hipercorte_editorial` debe terminar en «Todo listo».

## Tocar una partitura

```bash
python3 kit/partitura.py references/hipercorte-editorial/partituras/<id>.json --lib mi_material --formato 9:16 -o edl.json --p 1080
python3 kit/proedit.py edl.json --sheet hoja.jpg --every 12        # mírala antes de renderizar
python3 kit/proedit.py edl.json mudo.mp4
python3 kit/sonido_partitura.py edl.json mudo.mp4 -o final.mp4 --voz voz.wav --efectos references/hipercorte-editorial/sonido/<id>.json
```

Elige la partitura por lo que tu historia necesita, no por la primera de la lista: tabla con formato, duración y ritmo en `references/hipercorte-editorial/SINTESIS.md`.

Para cambiar el contenido edita en la partitura:
- `escenas[].textos`: los textos grandes, con el mismo número de renglones.
- `escenas[].tags`: qué material pide cada escena.
- `voz_guion`: `[{"s","e","txt"}]`. Si ya grabaste, agrega `"t"` con el segundo de cada palabra y el subtítulo cae exacto.
- `escenas[].tin` / `tins`: una transición a mano (`{}` = corte seco). `reusa`: repite la misma toma más adelante.

**Qué es real en las muestras:** los hechos de los guiones se revisaron con fuentes (`references/hipercorte-editorial/DATOS.md`, con matices por tema). Los titulares, periódicos, informes y chats que se ven en pantalla son recreaciones, y la voz es sintética. Antes de publicar una de esas historias, cambia los titulares por documentos reales o quítalos, y graba tu voz.

## Reglas del estilo (medidas)

1. **Ritmo bimodal.** Plano mediano de 0.42 s, pero no parejo: ráfaga de planos de 1–8 cuadros y enseguida uno que se sostiene 2–6 s. La ráfaga anuncia el giro; el sostenido lo deja entender.
2. **56 % de los cortes son secos.** Barrido o zoom 17 %, destello 10 %, negativo 6 %, desenfoque 4 %, negro 3 %, disolvencia 3 %. La transición marca que cambió la idea.
3. **Una idea por escena, un recurso por idea.** El año es un odómetro; la prueba, un documento subrayado; la duda, una tarjeta casi vacía. Nunca dos escenas gráficas iguales seguidas.
4. **La toma manda.** Metraje y retrato ocupan cerca de 40 % del tiempo. Lo gráfico es la excepción que sorprende.
5. **Subtítulo mínimo:** 1–3 palabras al centro, 3–4 % del alto; blanco sobre toma y negro sobre papel. Se calla cuando la escena ya trae texto.
6. **Una palabra crece** cuando importa: salta de 3 % a 13–20 % del alto y vuelve.
7. **El blanco respira.** Papel con viñeta gris, nunca blanco plano, después de un tramo oscuro.
8. **Todo se mueve un poco:** zoom de 3–8 % a lo largo del plano. Nada de golpes de zoom repetidos.
9. **Eco:** una imagen del principio regresa al final con otro significado.
10. **El sonido no va en cada corte.** Ver `diseno-sonoro-partitura`.

## Escenas

Cada una compone sola en horizontal y en vertical. Lista completa con lo que hace cada una: `references/hipercorte-editorial/CATALOGO.md`.

| Para decir… | Escena |
|---|---|
| un año o una cifra | `mm_odometro`, `mm_grafica` |
| una prueba | `mm_documento`, `mm_periodicos`, `mm_tablero`, `mm_dossier` |
| quién es | `mm_titulo_detras`, `mm_editorial`, `mm_lateral`, `mm_retrato` |
| cuántos o en todas partes | `mm_muro`, `mm_fotos_flotantes`, `mm_panel`, `mm_rafaga` |
| una duda o un remate | `mm_tarjeta_negra`, `mm_tarjeta_blanca`, `mm_palabra` |
| lo que alguien escribió | `mm_chat`, `mm_terminal` |
| cierre | `mm_objeto` (cuaderno que se abre), `mm_logo` |

En un EDL propio: `{"scene":"mm_odometro","dur":36,"gi":0,"gn":36,"j":0,"jn":1,"tomas":[null],"textos":["1769"],"p":{}}`. `gi`/`gn` hacen que una escena siga viva al cruzar cortes. Color y letra de todo el video: `"mm":{"acento":"#ff7a1a","fuente":"Montserrat","marca":"AI LAB SCHOOL"}` en la raíz.

## Formatos: 16:9, 9:16 y 4:3

![Los mismos momentos en horizontal y vertical](formatos.jpg)

**Muestra con música y efectos**: [ver el video](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/docs/videos/hipercorte-editorial-partituras.mp4) (720p). El motor entrega el video sin audio; el sonido se pone después con `diseno-sonoro-partitura` o `diseno-sonoro-por-cortes`.

Las dos versiones salen de la misma partitura con `--formato`; la vertical se **recompone** (los paneles se apilan, el texto lateral baja, el encuadre busca el `foco`), no se recorta. En vertical revisa la hoja: texto entre 7–93 % del ancho y 13–76 % del alto.

## Revisión antes de entregar

- Hoja de cuadros completa, no solo el principio: compara el tercio final con el mismo cuidado.
- Ningún texto cortado, encimado o a medio escribir en su último cuadro.
- Lo que se ve dice lo que dice la voz en ese segundo.
- Personas y marcas: material propio o libre. No presentes la foto de una persona real identificada como si fuera otra.
- `revision-y-exportacion-final` sobre el MP4.
