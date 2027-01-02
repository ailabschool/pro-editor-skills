# Revisión: la vara de calidad

Si un punto no se cumple, se corrige. No se entrega «casi».

## Con la hoja en la mano (antes del render)

- [ ] En el segundo 0 ya hay persona y palabra gigante formada. Ese cuadro sirve de portada.
- [ ] La persona tapa menos de un tercio de la palabra, y hace lo que dice la voz.
- [ ] Nada pasa de 2 segundos sin cambiar.
- [ ] Ninguna toma se repite. Ninguna escena sale más de dos veces.
- [ ] Hay una escena protagonista que solo sirve para esta historia.
- [ ] No hay más de tres escenas negras seguidas ni más de dos pantallas seguidas.
- [ ] El naranja marca una sola cosa por escena.
- [ ] Cero rayas: nada tachado, subrayado, encerrado ni con flecha.
- [ ] En `finales` ninguna letra se sale, choca o tapa una cara.
- [ ] Nada importante arriba del 11 % ni abajo del 80 % del alto: ahí van los controles de la app.
- [ ] Letra de máquina de 44 px o más.
- [ ] Lo inventado dice «ejemplo» o «recreación», y no comparte pantalla con una cifra real.
- [ ] Los fondos son negros. Ninguna toma clara quemada, ninguna tan oscura que no se entienda en un teléfono.

## Con el video terminado

| Qué | Medida | Cómo |
|---|---|---|
| Volumen final | −14 LUFS, pico menor a −1 dB | `python3 kit/revisar.py video.mp4` |
| Voz sobre la música | 12 dB o más | lo imprime el motor al terminar |
| Voz sobre los efectos | 6 dB o más | igual |
| Efectos | 3 a 4 por segundo; tope de 7 | igual |
| Destellos | nunca dos a menos de 2 s | `python3 kit/destellos.py video.mp4` |
| Licencias | ninguna restringida, ninguna repetida | `python3 kit/licencias.py --audita episodio.py` |
| Metadatos | ninguno | `python3 kit/sin_metadatos.py video.mp4 --revisa` |

- [ ] La cifra hablada es la misma que la de la fuente, la pantalla, la portada y el copy.
- [ ] Marcas y siglas se oyen bien, una sola vez.
- [ ] Alguien lo oyó de corrido con audífonos y en el teléfono. Los números no reemplazan esto.
- [ ] Erick dio el visto bueno a **este** video.

## Errores que ya pasaron

| Se dijo | Qué era | Ahora |
|---|---|---|
| «Se ve AI slop» | título fijo arriba, tarjetas, degradados | el título solo vive en el gancho |
| «Aburrido» | planos de más de 2 segundos y la misma escena repetida | un cambio por segundo |
| «No es el estilo de letra» | faltaba el resplandor y la mezcla de tipografías | `v.bloque` y `v.neon` |
| «Repites los visuales» | un clip usado dos veces | el motor lo impide |
| «La música está muy alta» | competía con la voz | va 12 dB o más por debajo |
| «Mal los sonidos» | el mismo golpe en todo | cada toma suena a lo que muestra |
| «Malísima la portada» | texto simple sobre un cuadro cualquiera | el lenguaje del gancho |

| Si pasa esto | Haz esto |
|---|---|
| La frase del neón no alcanza a prender | empieza la escena medio segundo antes de la palabra |
| La escena arranca vacía | dibuja desde el inicio la guía tenue de lo que viene |
| La palabra sale antes de decirse | la frase existe dos veces: usa una más larga |
| La cabeza sale cortada en el recorte | el clip ya la cortaba: busca otro |
| El clip se ve verdoso al aclararlo | era demasiado oscuro: cámbialo |
| El clip parece otro lugar | usa un monumento, bandera o mapa del lugar correcto |
