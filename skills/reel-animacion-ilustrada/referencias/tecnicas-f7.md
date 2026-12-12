# Técnicas de la familia F7 (animación ilustrada)

Fuente: `references/motivacionales/F7-animacion-ilustrada/<video>/techniques.json` y `diagnostico.md`. Aquí van agrupadas, con parámetros listos para la plantilla.

## F7-01 · Personaje luminoso que sube con su carga (8.7 s, 25 fps, 1 plano)

| Técnica | Qué hace | Parámetros |
|---|---|---|
| Personaje luminoso con carga | la luz está en la persona; el costal oscuro es el peso (sobrepensar) | cuerpo `#F7E27A`/`#FFF7DF`, glow 0.12h/0.45h/1.6h; costal `#2A2018` con borde iluminado; fondo al 15–25 % de luminancia |
| Caminar en el sitio sobre ladera | la cámara y el personaje no avanzan: loop perfecto, protagonismo al texto | diagonal 25–35°, ciclo 0.8–1.2 s, 12 dibujos/s, cadera a ~0.68·H |
| Texto palabra a palabra al pulso | cada palabra entra por corte seco sobre un pulso, apiladas y centradas; se limpia la pantalla entre frases | manuscrita amarilla `#F2D64B` 3.2–3.6 % de alto, y 0.24–0.42·H; vacío de 0.1–0.2 s entre frases |
| Palabra clave con otra tipografía | la palabra que carga el sentido sale en otra familia y 1.3–1.6× | una por frase |
| Ruleta de adjetivos que acelera | la última palabra cambia en cada pulso por un sinónimo mejor, con fuente distinta; el video corta en plena ruleta | 10–14 palabras; intervalos 0.40 → 0.24 s; 5–6 fuentes |
| Pulsos que aceleran | la pista marca pulsos cada vez más juntos (0.56 → 0.23 s) | un tic por palabra ±1 cuadro |
| Marca de agua manuscrita | la cuenta firma en la misma letra | 2 % de alto, y ≈ 0.89·H |

Línea de tiempo medida: «Si» 0.24 · «Vas a» 0.72 · palabra clave 1.28 · «Hazlo» 1.76 · vacío 2.08 · frase 2 de 2.24 a 3.44 (clave en serif) · frase 3 de 3.84 a ~4.9 · ruleta 5.12–8.72 (13 cambios).

## F7-02 · Doodle en loop (12.1 s, 30 fps, 1 plano)

| Técnica | Qué hace | Parámetros |
|---|---|---|
| Doodle sobre foto real | interior y personaje dibujados sobre una foto de ciudad por la ventana; contraste gris real / rosa dibujado | foto desaturada 30–40 %; contorno 4–6 px `#1A1414`; rellenos planos con textura de crayón |
| Animación a dos y tres cuadros | el dibujo cambia cada 2–3 cuadros | 12 dibujos/s sobre 30 fps |
| Línea hirviente sutil | el contorno se redibuja con variación aunque el personaje esté quieto | 1.5–2.5 px, 3 semillas en ciclo |
| Loop de acción cotidiana | una acción repetitiva; el último cuadro empata con el primero | ciclo 2–4 s, total 10–13 s |
| Subtítulo identificable mínimo | frase de identidad fija, pequeña | sans bold 2–2.4 %, blanco con sombra, y ≈ 0.41·H |
| Detalles de vida | 4–6 props que cuentan quién es el personaje | uno con movimiento secundario |

## F7-03 · De boceto a óleo pesado (no descargado)

Sabido por la caption: *timelapse* de pintura digital con estilo de óleo pesado (luz dramática, textura). En la plantilla (`boceto_a_oleo`):

| Fase | Qué se ve | Cómo lo hace el motor |
|---|---|---|
| Lápiz (0–36 %) | contornos que se dibujan de arriba abajo + rayado en zonas oscuras | Canny sobre luminancia ecualizada (CLAHE) → contornos ordenados por altura, revelados por longitud acumulada; rayado diagonal |
| Lavado (36–46 %) | manchas de color desenfocadas sobre el papel | imprimatura = objetivo desenfocado (σ = 3.5 % del ancho) mezclado con el papel |
| Pintura (36–92 %) | pinceladas de grueso a fino | pintura por error tipo Hertzmann: radios 34/17/9/5 px, la 1.ª capa cubre todo, trazos curvos que siguen la perpendicular al gradiente, cerdas finas a los lados |
| Empaste (92–100 %) | luz rasante revela el relieve; empuje de cámara 5 % | mapa de alturas de cada pincelada → Sobel → sombreado (relieve 0.6–0.9) |

## Reglas que salen de las tres

1. **El montaje lo hace el texto, no la cámara**: un solo plano, cero cortes.
2. **12 dibujos por segundo** y línea que hierve: lo que hace que «se sienta hecho a mano».
3. **Mucho espacio negativo arriba** para el texto; el personaje en el tercio inferior.
4. **Loop**: termina donde empieza o corta en el pico.
5. **Una metáfora visual** (subir, cargar, pintar) que ilustra la frase sin explicarla.
