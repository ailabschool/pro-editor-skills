# De9p0GAKVAV · fichas por técnica

Cuadros del original (24 fps, 2556×1440). Posiciones en fracción del cuadro (x sobre el ancho, y y tamaños sobre el alto).
Escenas del plugin `kit/fx/hm_hud_motivacional.py`.

## 1 · Silueta rellena sobre atardecer (0–28) → `hm_silueta`
- Plano general fijo: cielo rosa con nubes, ciudad abajo, persona de espaldas a la izquierda (x ≈ 0.20, ocupa de y 0.33 al borde).
- El recorte (mate) de la persona y el de un edificio alternan «golpes» de 1 a 3 cuadros; entre golpes el plano se ve normal 2–3 cuadros.
- Secuencia medida (cuadro: qué): 3 negro · 4 blanco · 5 negro (edificio) · 6–8 persona rellena con OTRO clip (atardecer naranja) · 9–10 normal ·
  11 blanco · 12–13 negro · 14–16 rojo plano (edificio) · 17–19 otro clip dentro de la persona · 20 blanco · 21–22 negro ·
  **23–25 persona roja plana `#e63026` con una palabra gótica negra encima** (alto de la palabra ≈ 0.13, cruza el torso y el mate la recorta) · 26–28 otro clip.
- Sin fundidos: todo es corte seco. El rojo es plano, sin sombra ni textura.

## Perfil contra el cielo (29–57) → `hm_silueta` con `estela` y `eco`
- 29–31: perfil desenfocado con barrido horizontal creciente; 32: un cuadro blanco completo; 33–47: perfil oscuro quieto, cielo azul con nube rosa,
  estela de avión (línea que se adelgaza hacia la cola, y ≈ 0.20, x 0.40→0.66) y luna creciente a su derecha.
- 48–56: otro perfil más claro; los 3 primeros cuadros llevan 2 copias fantasma de la figura corridas ~0.035 a la izquierda que se cierran; 57: mate en blanco.

## 2 · Persona en círculo sobre planos (58–106) → `hm_circulo`
| Cuadros | Fondo | Disco | Persona |
|---|---|---|---|
| 58–63 (6) | planos blancos sobre negro (A) | verde `#46cf85`, r 0.365, centro (0.475, 0.585), borde suave | silueta negra con contorno blanco y dibujo técnico adentro |
| 64–65 (2) | blanco `#f0f6fa` | — | silueta gris oscuro |
| 66–71 (6) | pizarra gris azulada | blanco **rayado** de gis (trama a −58° y 22° que hierve), r 0.40 | silueta del color de la pizarra con contorno |
| 72–77 (6) | planos (B) | verde `#36bc65`, r 0.40, centro (0.50, 0.54) | negra |
| 78–79 (2) | pizarra | blanco liso `#eff5fb` | boceto |
| 80–88 (9) | plano real (persona en su cuarto); el primer cuadro lleva el mate en blanco | — | — |
| 89–90 (2) | planos (A) | verde | blanca |
| 91 (1) | desenfoque radial fuerte | amarillo `#fcde02` | — |
| 92–93 (2) | planos (A) | amarillo, r 0.36, centro (0.51, 0.49) | foto en blanco y negro |
| 94–99 (6) | pizarra | blanco, r 0.395 | blanco y negro |
| 100–105 (6) | planos (B) | cian `#00f9f7`, r 0.362 | negra; los 2 últimos cuadros se deshacen |
| 106 (1) | cuadro de fuego barrido (destello) | | |
- Los planos derivan despacio (≈ 0.0015 del ancho por cuadro) y hay dos láminas que alternan.
- El disco se ve casi entero: la cabeza queda en su tercio superior y los hombros lo cortan abajo.

## 3 · Marco HUD + palabras rojas (107–239) → `hm_hud`
- **Entrada (107–123, 17 cuadros)**: 107 negro; luego marco y palabras parpadean (brillo 0.35–0.95), polvo luminoso, lente abombada en 2–3 cuadros
  sueltos; 123 casi negro; 124 un cuadro «fantasma» desenfocado; 125 en adelante limpio.
- **Marco**: rectángulo de línea roja `#c93311`, grosor 0.0024 del alto (3 px a 1440), proporción 1.78. Centro (0.501, 0.495).
  Ancho: 0.80 (108) → 0.768 (126) → 0.734 (136) → 0.703 (146) → 0.679 (156) → 0.659 (166) → 0.644 (176) → 0.632 (186) → 0.624 (196) → **0.621 (206, quieto)**.
  Es una caída exponencial (τ ≈ 29 cuadros). El video de adentro está pegado al marco (se encoge con él).
- **Etiquetas** blancas `#eeeef0`, sans regular, alto de cifra 0.028, ancladas al marco: arriba a la izquierda código de tiempo que corre
  (a 4.9 altos del borde) y punto rojo + tiempo de grabación (3.4 altos); abajo: nombre de clip (1.6 altos), ícono de tarjeta + «206 / min»,
  formato al 65 % del ancho y «Live view: / NN.N FPS» al 87 % (el número cambia: 12, 13, 15, 17, 20).
- **Palabras**: sans negrita apretada (tracking −0.02), rojo `#ff1f1f` con dos resplandores (radio 0.006 y 0.024 del alto). 8 palabras.
  Posición final (cuadro 200) y alto: (0.339, 0.412) 0.022 · (0.572, 0.407) 0.022 · (0.533, 0.567) 0.026 · (0.420, 0.675) 0.031 ·
  (0.741, 0.755) 0.051 · (0.219, 0.550) 0.050 [cruza el borde izquierdo] · (0.286, 0.137) 0.054 y (0.813, 0.135) 0.053 [arriba, FUERA del marco].
- **Movimiento**: 4 palabras están desde el inicio al doble o triple de tamaño y viajan ~84 cuadros hasta su sitio (dos de ellas se cruzan).
  Las otras 4 llegan «desde la cámara»: entran enormes (alto 0.12–0.30) y desenfocadas por una esquina y se asientan en 28–70 cuadros:
  cuadro 124 (arriba), 128 (abajo-derecha), 146 (abajo-izquierda), 150 (arriba-izquierda). Desenfoque proporcional al tamaño.
- **Destellos**: 178–186, cada 2 cuadros una palabra distinta se pone blanca con halo blanco durante 2–3 cuadros.
- **Salida (227–239)**: las palabras y etiquetas se cortan, el marco crece (0.62 → 0.67 → fuera de cuadro en 4 cuadros) y la cámara entra al video.

## 4 · Calendario y fuego (240–392) → `hm_calendario` y `hm_silueta`
- 240–330: pared roja oscura, hoja de calendario clara (x 0.33–0.71, y 0.05–0.55) con iniciales de los días y números en sans negrita,
  banda de luz horizontal blanca y suave en y ≈ 0.33 (alto 0.05), figura sentada abajo con la cabeza en llamas, chispas. Empuje continuo que acelera (×1 → ×3.3).
- 330–351: sigue una brasa; 352–392: hoguera al atardecer con figura encapuchada de espaldas (silueta) a la izquierda.

## 5 · Rostro en rebanadas (393–475) → `hm_losetas` + `hm_rebanadas`
- 393–403: rejilla 3×3 con costuras negras; cada cuadro una loseta cambia del plano anterior al nuevo (orden: abajo-izq, arriba-der, arriba-izq, …, centro al final).
- 404–470: el retrato frontal oscuro se muestra en **7 franjas** (bordes en y 0.13, 0.26, 0.34, 0.62, 0.68, 0.80; algunas partidas en x 0.50). Cada franja es el
  mismo plano ampliado (×6, ×5.2, ×3.1, ×3, ×2.9, ×2.6, ×2.4) y corrido hasta 0.30 del ancho, más clara (ganancia 1.3–2.2). En 18–40 cuadros
  cada una vuelve a ×1 con frenado; la más ampliada dura solo 2 cuadros.
- 444–470: quedan 3 barras residuales sin ampliar, corridas 0.06–0.16 y más claras (boca 444–453, ojos 450–459, frente 464–473).

## 6 · Túnel de cuadros (476–555) → `hm_tunel`
- 476: mate de la persona en blanco (1 cuadro). 478–498: aparecen cuadros diminutos (alto ≈ 0.05) en retícula por todo el cuadro, con fundido.
- 499–503: la cámara se lanza; desde ahí los cuadros (borde blanco, proporción ≈ 3:4) pasan volando hacia la cámara por ambos lados de la cabeza,
  con vaivén de ±7–9°, desenfoque al acercarse y atenuación con la distancia. Columna central libre. En pantalla: ~40 visibles, los cercanos de alto 0.4–0.6.
- 536: todo pasa a blanco y negro (persona incluida); 548–556: los últimos cuadros se van y queda el plano siguiente.

## 7 · Rostro en blanco y negro + código (556–650) → `hm_cara_codigo`
- 556–621: primer plano en blanco y negro, suave, con una caja de línea blanca fina sobre los ojos (ancho 0.115, alto 0.05) que tiembla.
- 622–650: parpadeo: verde con código (6 cuadros) · B/N (4) · ruido con barrido (4) · verde (12) · verde quemado (3).
  El verde es un virado `#2c5f55 → #9fd8c4` con renglones de texto monoespaciado verde claro **espejeado** (como proyectado), de varios tamaños,
  con resplandor, barras de luz y saltos horizontales de un tramo.

## 8 · Silueta negra sobre cielo con estela (651–719) → `hm_silueta` con `fijo: "negro"`
- Cielo teal `#16444e` con nube naranja `#f58a2a`, cerros negros (y ≈ 0.84), silueta negra de cabeza y hombros abajo a la derecha (x ≈ 0.68),
  estela (y 0.165, x 0.50→0.70) y luna. Plano quieto 69 cuadros; 720 negro.
