# Montajes: en qué orden van las escenas

Cinco órdenes para un corto de 65 a 80 segundos. Los cuatro primeros salen de episodios terminados, resumidos; el quinto es una recomendación, todavía sin un episodio propio que lo respalde. Los segundos son guía: **manda la voz**.

Todos comparten esqueleto: gancho con persona y palabra gigante → algo nuevo cada segundo → una pausa antes del concepto → tu negocio → cierre fijo.

| Tu tema | Usa |
|---|---|
| Un ataque, una filtración, un permiso mal dado | [A · La máquina por dentro](#a--la-máquina-por-dentro) |
| Empresas, dinero, costos, quién ganó y quién perdió | [B · La cifra que cae](#b--la-cifra-que-cae) |
| Un modelo que hizo trampa, mintió o aprendió raro | [C · Lo que no querían enseñar](#c--lo-que-no-querían-enseñar) |
| Algo que le pasó a una persona o un caso curioso | [D · Uno contra muchos](#d--uno-contra-muchos) |
| Explicar SQL, agentes, limpieza o gobierno de datos | [E · El concepto en una lámina](#e--el-concepto-en-una-lámina) |

## A · La máquina por dentro
Para seguridad y agentes. Es el que más usa pantallas.

| Segundos | Qué dice | Escena | Skill |
|---|---|---|---|
| 0–3 | El hecho raro, con cifra | Monitor de tubo que se enciende con la cifra (`tele`) | [`modo-terminal-y-monitores`](../../skills/modo-terminal-y-monitores/SKILL.md) |
| 3–7 | Quién lo hizo | Persona en cinta grabada (`vhs`), luego hecha de código (`cifra_clip`) | [`pantalla-analogica-tubo-vhs-codigo`](../../skills/pantalla-analogica-tubo-vhs-codigo/SKILL.md) |
| 7–14 | Cómo entró | Relámpago + lámina técnica | [`laminas-tecnicas-y-planos-propios`](../../skills/laminas-tecnicas-y-planos-propios/SKILL.md) |
| 14–24 | A cuántos les pasó | Palabra gigante + muro de monitores (`muro`) | `modo-terminal-y-monitores` |
| 24–34 | La palabra del video | La lluvia se congela en la palabra (`codigo`) | [`texto-hecho-de-codigo`](../../skills/texto-hecho-de-codigo/SKILL.md) |
| 34–46 | La conversación | Chat con el agente (`dialogo`) partido por una toma | `modo-terminal-y-monitores` |
| 46–58 | El concepto | Lámina de llaves o candados (`trazo2.llavero`, `trazo2.candados`) + neón | `laminas-tecnicas-y-planos-propios` |
| 58–66 | Tu negocio | Toma real a color + palabra gigante | [`corto-neon-terminal`](../../skills/corto-neon-terminal/SKILL.md) |
| 66–76 | Cierre | Relámpago + `cierre` | `corto-neon-terminal` |

## B · La cifra que cae
Para dinero, costos y comparaciones.

| Segundos | Qué dice | Escena | Skill |
|---|---|---|---|
| 0–3 | Cuántos empezaron y cuántos quedan | Persona recortada + cifra que rueda (`recorta`, `cifra`) | `corto-neon-terminal` |
| 3–10 | En qué consistió | Lámina + contador (`datos.contador`) | [`escenas-neon-de-datos`](../../skills/escenas-neon-de-datos/SKILL.md) |
| 10–20 | Lo que pasó mientras corría | Consola y muro de monitores que se apagan uno por uno | `modo-terminal-y-monitores` |
| 20–28 | El caso más raro | Cinta grabada + lámina con los dos casos iguales | `pantalla-analogica-tubo-vhs-codigo` |
| 28–38 | La palabra del video | Palabra hecha de código + bloque de letra | `texto-hecho-de-codigo` |
| 38–50 | El concepto | El precio al que se le caen rebanadas (`trazo2.margen`) | `laminas-tecnicas-y-planos-propios` |
| 50–60 | Tu negocio | Tres tomas a color: mostrador, bodega, caja | `corto-neon-terminal` |
| 60–66 | Remate | Persona hecha de código que se vuelve video | `pantalla-analogica-tubo-vhs-codigo` |
| 66–76 | Cierre | Relámpago + `cierre` | `corto-neon-terminal` |

## C · Lo que no querían enseñar
Para pruebas, evaluaciones y comportamiento raro de un modelo.

| Segundos | Qué dice | Escena | Skill |
|---|---|---|---|
| 0–3 | La palabra incómoda | Palabra hecha de código, ya formada | `texto-hecho-de-codigo` |
| 3–8 | Dónde pasó | Cámara que vigila con cajas que siguen (`hd_vigilancia`) | [`hud-y-diagramas-sobre-la-toma`](../../skills/hud-y-diagramas-sobre-la-toma/SKILL.md) |
| 8–14 | Lo que se ocultó | Bitácora tapada (`expediente`), con «recreación» en pantalla | `modo-terminal-y-monitores` |
| 14–24 | De qué tamaño fue | Dos contadores con una toma en medio | `escenas-neon-de-datos` |
| 24–34 | Cómo lo descubrieron | Lámina + consola con una alerta (`"!"`) | `modo-terminal-y-monitores` |
| 34–46 | El concepto | La medida sube y lo que querías se cae (`trazo2.medida`) | `laminas-tecnicas-y-planos-propios` |
| 46–58 | Tu negocio | Tres tomas a color + bloque de letra | `corto-neon-terminal` |
| 58–66 | Remate | Monitor que se apaga | `modo-terminal-y-monitores` |
| 66–76 | Cierre | Relámpago + `cierre` | `corto-neon-terminal` |

## D · Uno contra muchos
Para un caso con una persona, o agentes que se coordinan. Es el menos «terminal».

| Segundos | Qué dice | Escena | Skill |
|---|---|---|---|
| 0–3 | Lo que hizo | Persona **haciendo eso**, recortada, con la palabra detrás | `corto-neon-terminal` |
| 3–8 | Cómo suena o se ve | Onda de la voz real (`datos.onda`) | `escenas-neon-de-datos` |
| 8–12 | El nombre | Palabra que cicla tipografías | [`palabra-ciclo-tipografias-neon`](../../skills/palabra-ciclo-tipografias-neon/SKILL.md) |
| 12–22 | La escala | Mosaico de tomas + contador | `corto-neon-terminal` |
| 22–34 | Cómo funciona | Uno reparte a muchos (`datos.enjambre`) | `escenas-neon-de-datos` |
| 34–46 | Qué sale mal | Orden que se descompone (`datos.partitura`) | `escenas-neon-de-datos` |
| 46–58 | Tu negocio | Frase en niveles sobre la toma (`te_escalera`) | [`texto-y-escena`](../../skills/texto-y-escena/SKILL.md) |
| 58–66 | Remate | Todos se juntan en uno (`enjambre` con `junta`) | `escenas-neon-de-datos` |
| 66–76 | Cierre | Relámpago + `cierre` | `corto-neon-terminal` |

## E · El concepto en una lámina
Recomendación para explicativos.

| Segundos | Qué dice | Escena | Skill |
|---|---|---|---|
| 0–3 | El error que todos cometen | Persona frente a su pantalla, recortada, con el error detrás | `corto-neon-terminal` |
| 3–12 | Cómo se ve el problema | Tablero que se acelera o embudo (`datos.tablero`, `datos.embudo`) | `escenas-neon-de-datos` |
| 12–24 | La orden, paso a paso | Consola que se teclea, un renglón por frase | `modo-terminal-y-monitores` |
| 24–40 | Por qué funciona | **Una** lámina propia que se construye con la voz | `laminas-tecnicas-y-planos-propios` |
| 40–50 | Antes y después | Dos lados frente a frente (`datos.versus`) | `escenas-neon-de-datos` |
| 50–60 | Tu negocio | Tomas a color + neón con el término | `corto-neon-terminal` |
| 60–70 | Cierre | Relámpago + `cierre` | `corto-neon-terminal` |

## Reglas de ritmo

- **Nada pasa de 2 segundos sin cambiar.** La mediana de los planos queda entre 18 y 30 cuadros, con ráfagas de 3 a 7.
- **Relámpago** (`v.relampago(t, [tres clips])`) antes de una lámina o un golpe: de 4 a 6 por video.
- **Alterna**: recorte → letra sobre negro → toma con datos → lámina → pantalla. No más de tres escenas negras seguidas ni más de dos pantallas seguidas.
- **Una técnica por plano.** Dos capas de datos encimadas son ruido.
- **Transiciones**: corte seco casi siempre. Una especial cada dos o tres cambios; las analógicas, dos o tres por video.
- **Empuje suave y continuo** en las tomas. Nada de golpes de zoom en cada corte.
- **No repitas el orden del episodio anterior.** Cambia el gancho, la escena protagonista y el tipo de remate.

## El cierre completo

`v.cierre(...)` trae pregunta, sígueme y firma. Si la voz también dice los cursos y la consultoría, agrega dos bloques; la plantilla ya lo hace:

```python
v.cierre("¿Le revisas", "Sígueme", [("s", "¿Le revisas"), ("N", "los permisos?")])
v.bloque("Los cursos", "y para consultoría", [("s", "Los cursos de"), ("A", "AI LAB SCHOOL", .5), ("T", "están en mi perfil")])
v.bloque("y para consultoría", v.vend + .12, [("s", "y para consultoría"), ("N", "MENSAJE DIRECTO", "escríbeme")])
```
