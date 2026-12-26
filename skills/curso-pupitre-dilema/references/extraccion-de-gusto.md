# Cómo se obtuvo el gusto

El registro no se inventó: se midió antes de dibujar nada, siguiendo el método de [`extract-taste`](https://github.com/ibelick/skills) (ibelick/skills, licencia MIT). Aquí está el recorrido, para repetirlo con otra referencia o discutir una decisión.

## Qué hay en esta carpeta

| Archivo | Qué trae |
|---|---|
| `perfil.md` | El perfil en una página: color, tubo, aparato, luz, cámara, movimiento, tono y **las dos listas** (qué se puede tomar, qué tiene dueño) |
| `perfil.json` | Los 56 rasgos (R01 a R56) con valor, unidad, fuente, método y si está verificado o estimado a ojo |
| `paleta_*.png` | Las muestras de color con su proporción: pantallas, aparatos y cuartos |
| `medir.py` | El medidor, para comparar un cuadro tuyo con el perfil |
| `sistema.md` | Lo propio: qué significa cada parte del pupitre y los cuatro pasos del dilema |

## Dos pasadas

1. **La primera se descartó.** Con `extract-taste` y su `measure.mjs` se midió el manual animado: caricatura plana en oliva y turquesa. Los números eran correctos, la referencia no: el registro que se buscaba es retrofuturista y analógico, de máquina y cuarto institucional. Lección: medir bien la referencia equivocada da un sistema equivocado; confirma primero **qué** se mide.
2. **La segunda es la vigente.** Mismo método (valores antes que adjetivos, cada rasgo con su fuente), sobre 9 imágenes de referencia, cuadros de pantallas y de sets, y un reel de pantallas. Se hizo con `medir.py`, no con el lienzo HTML de la skill, porque hacían falta medidas que ella no saca: halo a un trazo, malla, desfase de color, porcentaje de negro.

No se pudo abrir el video de orientación en movimiento, así que nada de aquí lo cita. El material de referencia no se incluye.

## Del rasgo a la decisión

| Rasgo medido | Decisión en el motor |
|---|---|
| R04: negro de 56 a 90 % en primer plano, 41 a 69 % en cuarto | Luces bajas, materiales oscuros; `largo.py` marca la escena que se sale |
| R06: casi nada toca el blanco | Hombro en `acabado.py` con techo de .92 |
| R14 y R15: rejilla de paso 4.2 a 6 % y contraste bajo | Rejilla del tubo cada 12 px, apenas visible |
| R18: una sola barra en inverso por pantalla | La respuesta, el estado o la alerta; nunca dos |
| R23 y R24: cuerpo #d59141, llenos #f3bd55, luces cálidas | Color del fósforo; el rojo de alerta es el #cd1c16 de R01 |
| R25, R26 y R28: desfase, malla y vidrio bombeado | `Tubo.luz()` y la curvatura de la pantalla completa |
| R38: aparato cálido ante fondo frío | Lamas verdosas al fondo del cuarto |
| R45, R48, R51 y R52: tecleo irregular, bloques de golpe, dibujos a dos cuadros | 8 caracteres por segundo, todo cambio en cuadro par, cursor fijo |
| R49: la cámara avanza mientras la pantalla salta | Acercamiento continuo; se bajó a 1 % por segundo por decisión propia |
| R53: lo terrible cabe en un campo | «ESTADO:» en inverso, con la misma letra que la fecha |

## Qué corrigió la comparación

La primera versión del pupitre se midió contra la referencia y falló: de 30 a 40 % de negro en las pantallas cuando la meta era 56 a 90, luces tirando a limón (a* negativo, meta de +4 a +19) y velo café en el fondo del tubo. Con los ajustes, las ocho muestras quedaron de 80 a 89 % en primer plano y 42.5 % en el aula. También se rehicieron dos pantallas que repetían la composición de una referencia concreta.

## Qué sigue abierto

En una prueba a ciegas con un modelo (no con personas, y alcanzó a ver una pista en el nombre de la ruta), el aula y la consola llevaron primero a la serie de referencia; la pantalla sola se leyó como terminal ámbar genérica. El registro lo cargan el cuarto y la máquina.
