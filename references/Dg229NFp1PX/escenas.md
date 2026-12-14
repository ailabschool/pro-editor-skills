# Escena del loop cenital (Dg229NFp1PX) → plugin `ce_cenital.py`

Una sola escena, `ce_cenital`, 1080×1920 a 30 fps. El personaje del original NO se reproduce: la figura es un diseño
propio (casco liso con cresta y visor en V, cuerpo de cápsulas) y su «sombra» es el emblema de hexágono con rayo.

## Capas, de atrás hacia delante

| Capa | Función | Cómo se hace |
|---|---|---|
| Fondo plano | — | Color de la paleta |
| Emblema en el piso | `dibuja_piso` | Textura 1024² (hexágono macizo, rayo calado, 6 picos largos) proyectada al plano z = 0 con una homografía; sombra arrojada como elipse del color del fondo; rayado que muerde los bordes; tinta gastada |
| Texto curvo | `dibuja_muro` | Dos palabras en una textura de 360° (4096×420) pegada a un muro cilíndrico de radio 2.35 m, z de 0.30 a 1.75 m. Se traza el rayo de cada pixel a 1/4 de resolución, se toma el cruce LEJANO con el cilindro y se remapea (`cv2.remap`). El arco sale de la perspectiva, no de una deformación 2D |
| Figura | `dibuja_heroe` | Esferas y cápsulas proyectadas y ordenadas de lejos a cerca; cada pieza se pinta primero engordada en negro (contorno) y luego en color; sombra propia = figura menos ella misma desplazada hacia la luz (negro pleno a 10 %, rayado a 21 %); visor y cresta solo si el frente mira a la cámara |
| Papel arrugado | `ce_base.papel(arrugas=.8)` | Multiplica todo el cuadro |

## Claves del plano

| Clave | Valor medido | Qué hace |
|---|---|---|
| `ciclo` | 100 | Cuadros por vuelta (3.33 s a 30 fps) |
| `paletas` | `"comic"` · `"ailab"` · lista de dicts | Una por ciclo, cambia por corte. Dict: `fondo, figura, emblema, texto1, texto2, visor, tinta, acento` |
| `palabras` | 2 palabras | Lados opuestos del muro; 150° de arco cada una (`arco`) |
| `fnt` | `Anton` | Condensada pesada; `Black` (Montserrat) en la versión AI Lab School |
| `camara.dist` | [1.55, 3.5] m | Cerca / lejos |
| `camara.elev` | [58°, 52°] | Elevación sobre el horizonte |
| `camara.mira_z` | [1.50, 0.80] m | Altura a la que mira (casco / cintura) |
| `camara.aleja` / `regresa` | [.10, .42] / [.80, .98] | Fases del ciclo en que se aleja y regresa |
| `camara.vueltas` | −1 | Sentido de la órbita: con −1 el texto pasa de derecha a izquierda |
| `textura_fps` | 12 | Cadencia del rayado y de la tinta gastada |
| `arrugas` | 0.8 | Fuerza del papel arrugado |
| `pasos` | 2 | Ciclos de paso de la figura por vuelta (`paso_amp` 0.8) |

## Para cambiar el personaje

`esqueleto(fase, amp)` devuelve la lista de piezas `(tipo, a, b, radio, parte)` en metros, con la figura mirando a +x.
Cambia proporciones ahí; el visor está en `_visor_pts` y la cresta en `_cresta_pts`. Mantén el diseño propio:
nada de máscaras con ojos curvos ni patrones de red sobre el traje.
