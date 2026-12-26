# El sistema: qué significa cada parte

## Las cuatro piezas

| Pieza | Qué es | Qué significa |
|---|---|---|
| **Tubo** | Pantalla ámbar de 42 × 16 celdas, letra de mapa de bits | La institución que pregunta. Habla en rótulos cortos y mayúsculas; nunca opina ni consuela |
| **Bancos** | Dos placas de 7 × 6 focos, A a la izquierda y B a la derecha | Cada foco es una persona afectada. Encendido: está. Apagado: lo que costó decidir |
| **Palanca** | Vara al centro del tablero, con topes en A y en B | La decisión tiene peso: se resiste, cede de golpe y pega. Una mano que no se ve |
| **Aula** | El mismo pupitre repetido bajo techo de casetones | El caso es trámite: le toca a cualquiera |

La matriz de puntos de la pantalla y el banco de focos son la misma cuenta: el punto 7 es el foco 7. La persona de la ficha es uno de ellos.

## Los cuatro pasos

1. **Se presenta** (`aula`, `examen`). A oscuras enciende un solo pupitre; el tubo calienta. El caso entra por bloques, de golpe, y al final se teclea el pie: `RESPUESTA:`.
2. **Opciones y afectados** (`examen`, `banco`, `ficha`, `esquema`). A y B lado a lado, del mismo tamaño, cada una con su cuenta. Después una de las luces deja de ser un punto: tiene cara, algo que pierde y algo que conserva.
3. **Decidir** (`palanca`). La palanca va a un lado y, un cuarto de segundo después, cae el banco contrario. Luego va al otro lado y cae el primero. Se enseñan **las dos** decisiones, con la misma duración y el mismo golpe.
4. **Queda abierto** (`palanca` a `centro`, `abierto`). La palanca regresa sola, los dos bancos quedan a media luz y `RESPUESTA:` sigue vacía, con el cursor fijo.

## Cómo repartir el peso
- Los afectados salen del guion aprobado. Si un lado tiene más de 42, usa una escala y dila en `nota`, por ejemplo `[1 FOCO = N PERSONAS]`.
- Alterna el orden. Si `banco` y `ficha` son de A, `esquema` es de B.
- Lo terrible cabe en un campo: `ESTADO:` y una palabra en inverso, con la misma letra que la fecha (R53, estimado).

## Movimiento
24 cuadros/s; todo cambio cae en cuadro par (doce dibujos por segundo) y se sostiene. Corte seco entre tomas; nada se funde dentro del tubo (R48). La cámara solo deriva: hasta 1 % por segundo y 3 % por toma. La referencia llega a 3.6 %/s (R49); aquí se eligió menos.

## Sonido
`sonido.py` lo sintetiza todo desde `out/eventos.json`: cama de transformador y ventilador, encendido, tecla, relevador (A a la izquierda, B a la derecha), arrastre y tope de palanca, y la caída del banco 0.25 s después. No hay música. Ajustes: `--vol tecla=-3 cama=+2` (dB que se suman), `--semilla 8`, `--lufs -14`, `--lista` para ver qué sonaría.

## Qué no hacer
- **Resolver el dilema**: ni palomita, ni color de «correcto», ni una opción más grande, más larga o mejor iluminada que la otra, ni un cierre con la palanca en un lado.
- **Usar elementos con dueño**: la lista está en `SKILL.md`.
- **Escribir contenido sin guion aprobado**: va entre corchetes, como `[OPCIÓN A]`.
- **Más de una masa en vídeo inverso por pantalla** (R18). En el examen, las letras A y B van en inverso como par; juntas suman menos del 1 % de la pantalla.
- **Blanco o amarillo limón**: el ámbar tira a naranja (R23, R24) y casi nada toca el blanco (R06).
- **Adornos sin cita**: si un detalle no puede señalar un rasgo del perfil, sale.
