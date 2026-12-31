# Reglas visuales de la casa

Valen para **todas** las skills de este repo y para cualquier video que se arme con ellas.

## 1. Prohibido marcar con rayas

No se tacha, no se subraya, no se encierra en un círculo, no se enmarca a mano y no se señala con flecha: ni una palabra ni una parte de la toma. Tampoco va una raya bajo la frase final. Esas líneas hacen que el video se vea generado con plantilla.

| En lugar de… | Haz esto |
|---|---|
| Subrayar la palabra clave | Dale el color de acento, más peso o más tamaño |
| Tachar lo que se desmiente | Apágalo (baja a gris) y deja que la corrección entre en color |
| Encerrar o señalar un detalle | Acerca la cámara hasta que el detalle llene el cuadro |
| Raya bajo la firma | Un segundo de imagen sola antes de la frase |

**Cómo se cumple**

- El motor ya no las dibuja: `te_tachado` apaga la frase en vez de cruzarla; `jw_trazo` solo conserva `puntos` (el contorno de una persona); `hd_neon` solo conserva la palabra a mano; `tg_garabatos` queda en corte seco; el énfasis `subrayado`, `circulo` y `tachado` de las pieles no traza nada; el cuaderno no tacha ramas; el sello gótico no lleva raya; en `pj_titular` la marca `=…=` no hace nada y `-…-` apaga.
- `python3 kit/sin_rayas.py carpeta/` revisa un EDL o una carpeta y termina con FALLA si alguno todavía las pide.

**Pendiente.** Los EDL de ejemplo, las imágenes y los videos de muestra de estas skills se hicieron antes de la regla y todavía enseñan rayas: `texto-y-escena`, `cinematic-journal-handwriting`, `hud-y-diagramas-sobre-la-toma`, `cuaderno-mapa-mental-dibujado`, `motion-tipografia-retro-editorial`, `tinta-particulas-tipografia`, `transiciones-generales-por-codigo`, `insertos-generados`, `ensayo-cinematico-titular-gotico`, `portadas-y-cierres` y `corto-neon-terminal`. Si renderizas hoy sus ejemplos, ya salen sin rayas.

## 2. Sin golpe de zoom en cada corte

El corte llega con un barrido corto o con una transición, y la cámara cambia de movimiento de una toma a la siguiente. Un salto de zoom repetido cansa.
