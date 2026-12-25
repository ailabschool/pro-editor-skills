---
name: como-encajar-bloques
description: "Úsala al planear o revisar un video hecho con varias skills de Pro Editor para decidir qué va antes y después de cada bloque, cuánto dura, cómo se une y qué quitar: curva de energía, duración por tipo de bloque, tabla de qué transición usar según lo que cambia, qué poner alrededor de 41 estilos y lista de errores que hacen que un montaje se sienta pegado. Es criterio, no código; se apoya en kit/bloques.py para comprobarlo. Necesita solo Python."
---

# Cómo encajar bloques

Un bloque embona cuando el que mira no nota la costura o cuando nota que fue a propósito. Lo demás se siente pegado. Esta skill da el criterio; `montaje-por-bloques` lo ejecuta.

![Un montaje real y su curva de energía: abre en 4, respira en 2, explota en 5 y calla en 1](ejemplo.jpg)

## 1. Primero la curva, luego los bloques
Escribe la energía de cada bloque del 1 (quieto) al 5 (ráfaga) y mírala como una línea:

- **Nunca plana**: tres bloques seguidos con la misma energía aburren, aunque sean de 5.
- **Sube de a poco, baja de golpe**: 2 → 3 → 4 → 5 → **1**. El silencio después de la ráfaga es donde pega la frase.
- **El gancho no es el pico**: abre en 4, baja a 2, y guarda el 5 para el 70–80 % del video.
- Termina en 1 o 2: el cierre se lee, no se persigue.

La imagen de arriba es `examples/montaje_bloques/montaje_curva.json`; ábrelo con `python3 kit/bloques.py montaje_curva.json --formato 16:9 --render` y cambia los bloques por los tuyos.

La imagen de arriba es `examples/montaje_bloques/montaje_curva.json`; ábrelo con `python3 kit/bloques.py examples/montaje_bloques/montaje_curva.json --formato 16:9 --render` y cambia los bloques por los tuyos.

`python3 scripts/kit/bloques.py --pieles` muestra la energía de cada estilo. Las piezas de datos y voz valen 1–2; puente y capítulo, 2; tarjetas y comparación, 3.

## 2. Cuánto dura cada bloque
| Bloque | Mínimo | Cómodo | De más |
|---|---|---|---|
| Plano de ráfaga | 2–8 cuadros | 8–16 | 24 |
| Tramo de una skill de estilo | 2 s | 4–8 s | 12 s sin cambio |
| Dato | 1.8 s | 2.5 s | 4 s |
| Comparación | 2.5 s | 3.5 s | 5 s |
| Línea de tiempo | 1.8 s por hito | 2.2 s por hito | 5 hitos |
| Cita, definición | lo que se tarda en leer | +1 s quieto | 6 s |
| Pregunta | 1.5 s | 2 s | 3 s |
| Lista | 1.2 s por punto | 1.6 s por punto | 5 puntos |
| Capítulo | 1.5 s | 2 s | 3 s |
| Puente | 0.5 s | 0.75 s con palabra | 1 s |
| Cierre | 2 s | 2.5–3 s | 4 s |

Cuenta 17 letras por segundo más medio segundo. Con voz, manda la voz.

## 3. Cómo unir, según lo que cambia
| Qué cambia | Une con | Ejemplo |
|---|---|---|
| Nada: sigue la misma idea | **Corte seco** | De la cara al dato que acaba de decir |
| El ángulo de lo mismo | Corte en la misma posición o forma (match cut) | Foto → la misma foto en tarjeta |
| El tiempo | Puente con palabra, disolvencia o línea de tiempo | «hoy», «tres años después» |
| El lugar | Barrido, puente «mientras», toma general primero | Oficina → calle |
| El tono | Un segundo de silencio o negro | Ráfaga → cita |
| El estilo, y pegan | Corte seco en el golpe de la música | Tarjetas → archivo |
| El estilo, y no pegan | Puente con la piel del que llega | Collage → neón |
| De oscuro a claro | Destello, fuga de luz o quemado | Noche → hoja blanca |
| Entrar a algo | Círculo, iris, zoom | Al ojo, a la pantalla |

**Dos transiciones vistosas por video.** Una marca el cambio más importante; la otra, el final. El resto son cortes.

## 4. Qué une aunque cambie todo
Busca que los dos cuadros que se tocan compartan **al menos una** de estas cosas:
1. **Dónde está la mirada**: si el sujeto termina a la derecha, el siguiente bloque pone lo importante a la derecha.
2. **Hacia dónde se mueve**: lo que sale por la izquierda sigue hacia la izquierda.
3. **Una forma**: círculo → círculo, línea → línea.
4. **Un color**: el rojo del titular es el rojo de la barra.
5. **Una palabra**: la última del bloque abre el siguiente.
6. **El sonido**: el golpe o la voz cruzan el corte. Adelanta el sonido del bloque que llega 4–8 cuadros.

Si no comparten ninguna, necesitas puente.

## 5. Qué poner alrededor de cada estilo
| Estilo | Antes | Piezas de apoyo | Después |
|---|---|---|---|
| `montaje-documental-hipercorte` | una portada o un gancho de una frase | dato, línea, pregunta | algo lento: cita, cabeza parlante o una toma larga |
| `subtitulo-repartido-en-pantalla` | una toma con aire libre donde quepa el texto | dato, cita, cierre | una pieza quieta: el texto repartido cansa después de 8 s |
| `subtitulo-palabra-cambia-tipografia` | subtítulo repartido normal, para que el cambio sorprenda | pregunta, lista, cierre | un plano limpio sin texto, mínimo un segundo |
| `montaje-relleno-fractal` | un plano normal del mismo sujeto, sin efecto | definición, pregunta, capítulo | fondo liso y poco texto: la vista viene saturada |
| `montaje-collage-papel` | una mesa de trabajo o manos haciendo algo | tarjeta, lista, puente | tinta, papel rojo y negro u objetos sobre gris: comparten la mesa |
| `montaje-tipografia-gigante` | una toma quieta y oscura de dos segundos | dato, comparación, cierre | silencio: negro, cita o plano fijo |
| `montaje-cabeza-parlante-cortes` | el gancho dicho a cámara | cita, capítulo, dato | una toma de apoyo de al menos dos segundos |
| `montaje-palabra-centrada-viaje` | el bloque de palabras apretadas del gancho | línea, cita, tarjeta | otra toma larga: no le pongas dos piezas de texto seguidas |
| `montaje-tarjetas-apiladas` | cabeza parlante o fondo negro | dato, tarjeta, cita | un plano fijo: la ráfaga necesita dónde aterrizar |
| `cinematographic-text` | una toma etalonada en un solo color | pregunta, comparación, cierre | un corte a negro o a la misma toma sin texto |
| `cinematic-text-behind-character` | un plano cerrado oscuro, sin texto | cita, dato, puente | el mismo personaje en otra escala, sin palabra detrás |
| `animacion-papel-rojo-negro` | una pregunta dicha en voz alta | lista, barras, puente | tinta, collage o cuaderno: siguen siendo papel |
| `montaje-biografia-texto-grande` | la persona de espaldas o en silueta | línea, cita, dato | la persona hoy, en video, sin texto |
| `tinta-particulas-tipografia` | una foto que valga la pena deshacer | definición, pregunta, puente | blanco vacío un segundo antes de volver al color |
| `motion-tipografia-retro-editorial` | tarjeta de color plano | lista, capítulo, dato | una imagen pop recortada |
| `montaje-documental-archivo-tipografico` | una foto de lugar, sin gente | línea, tarjeta, cita | la misma escena hoy, a color |
| `portal-iris-zoom` | un plano cerrado de la cara, para que el ojo ya esté ahí | pregunta, dato, puente | la imagen que estaba dentro de la pupila, a cuadro completo |
| `kinetic-typography-video-ensayo` | el titular de la noticia | barras, comparación, definición | metraje real con el texto detrás de la persona |
| `siluetas-tipografia-experimental` | el arranque de la música | dato, pregunta, puente | una silueta sola, sin letra, cuatro golpes |
| `siluetas-alto-contraste` | la misma acción a color, sin efecto | dato, pregunta, puente | el plano a color: el contraste es el remate |
| `cinematic-journal-handwriting` | macro de papel, pluma o ventana | cita, tarjeta, línea | negro con la firma |
| `glitch-onirico-terminal` | pantalla negra con el cursor | definición, pregunta, puente | el paisaje quieto, sin falla, dos segundos |
| `ensayo-visual-objetos-tipografia` | el objeto solo sobre gris | lista, tarjeta, dato | el objeto en uso, en la mano de alguien |
| `edit-motivacional-palabra-gotica` | planos oscuros de medio segundo | pregunta, lista, cierre | un plano largo a contraluz, sin texto |
| `cuaderno-mapa-mental-dibujado` | el escritorio desde arriba | definición, lista, tarjeta | la mano que sigue dibujando, sin letra encima |
| `comic-edit` | el plano real antes de volverse cómic | comparación, capítulo, cierre | una viñeta quieta: tres golpes seguidos cansan |
| `subtitulo-palabra-detras` | persona sentada, con aire a los lados | cita, dato, puente | otra escala de la misma persona |
| `subtitulado-luminoso` | la persona hablando, sin gráficos, dos segundos | dato, lista, cierre | regresa a la cara antes del siguiente gráfico |
| `frase-apilada-tipografias` | silencio o una toma muy quieta | pregunta, definición, cierre | otra frase, solo si cambia el lugar del bloque |
| `comparativa-boceto-final` | el resultado final, dos segundos, como gancho | comparación, lista, cierre | el video final a cuadro completo |
| `transicion-rectangulos-revelado` | plano fijo del personaje | dato, comparación, puente | la acción a cuadro completo |
| `recomendacion-dia-n-cartel` | la ráfaga del gancho | lista, dato, cierre | el cartel completo, quieto, un segundo |
| `cabeza-parlante-texto-lateral-tv` | la idea dicha a cámara | cita, capítulo, barras | la persona en otra posición del cuadro |
| `documental-filosofia-grabado` | un grabado completo, quieto | definición, línea, cita | escultura o ruina en video |
| `ojo-pez-texto-curvo` | el plano normal, que luego se abomba | lista, pregunta, puente | un plano plano (sin lente), para que el efecto cuente |
| `video-ensayo-perfil-biografico` | la foto sobre blanco | línea, comparación, cita | metraje de archivo a cuadro completo |
| `zoom-infinito-mosaico` | el plano que será la foto chica | dato, tarjeta, puente | deja correr el último plano dos segundos |
| `ensayo-cinematico-titular-gotico` | la pantalla de cinta o el plano general | capítulo, cita, dato | la palabra serif sola, y negro |
| `edit-motivacional-hud-palabras` | la persona dentro del marco, sin palabras | dato, pregunta, cierre | la silueta sola un segundo |
| `tecleo-matriz-de-puntos` | una frase sobre papel gris | lista, comparación, cierre | el resultado real en pantalla |

`python3 scripts/kit/bloques.py --continua <estilo>` imprime esas piezas listas para pegar.

## 6. Errores que se sienten «pegados»
- **Dos ganchos seguidos**: portada, luego pregunta, luego dato. Elige uno.
- **Texto sobre texto**: subtítulo repartido y encima una cita. Una sola capa de lectura a la vez.
- **La pieza repite la voz completa**: la pantalla dice la idea en cinco palabras; la voz la explica.
- **Puente sin cambio**: si lo quitas y se entiende igual, sobraba.
- **Todo con énfasis**: una palabra marcada por pantalla.
- **Cada bloque con su acento**: escoge un color al principio y no lo sueltes.
- **El cierre llega cuando ya se fueron**: si el último dato es el mejor, súbelo a la primera mitad.

## 7. Revisión en tres pasadas
1. **Sin sonido**: ¿se entiende el orden? ¿Alguna unión te hizo parpadear?
2. **Solo los cuadros de unión**: `python3 scripts/kit/proedit.py montaje_916.json --range a:b --sheet uniones.jpg --every 1` en cada corte. Los dos cuadros que se tocan deben compartir algo de la sección 4.
3. **Quita un bloque**: el que menos extrañes. Casi siempre el video mejora.

`python3 scripts/kit/bloques.py montaje.json` hace la parte medible: lectura, destellos, estilos que chocan y texto de más. Lo de la mirada, la forma y el sonido lo revisas tú.

## Qué hay en la skill
`scripts/kit/bloques.py`, `scripts/kit/pieles.json` y `scripts/kit/continuaciones.json`. Para renderizar hace falta `montaje-por-bloques`. Van de la mano `que-estilos-combinan` (cuáles juntar) y `estructuras-por-tipo-de-video` (en qué orden). Para elegir cada corte por intención, `cortes-de-edicion-por-intencion`, si la tienes instalada.
