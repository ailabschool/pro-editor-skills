# Fichas por técnica · DgNl2dyTFm7

Todas se dibujan con un solo gráfico global `ct_texto` (plugin `kit/fx/ct_texto_cinematografico.py`); el fondo son planos normales del EDL.

## 1. Golpe (una palabra grande por vez)
- Qué es: una sola palabra en mayúsculas, sans condensada extra-negra amarilla con resplandor, al centro exacto. Dura 2–14 cuadros y la siguiente la sustituye por corte.
- Cuándo: arranque del gancho ("THIS / IS"), remate ("AT / LEAST") y puentes ("AND / IF / YOU'VE / SEEN / IT"). Las palabras cortas duran 2–4 c; la última de la serie dura más (8–14 c).
- EDL: `{"t":"golpe","fin":16,"lineas":[{"e":"golpe","p":[["ESTA",2]]}]}` · ayuda `golpes("ESTA ES", [2,16], 20)`.

## 2. Bloque compuesto (se arma palabra por palabra)
- Qué es: 4 renglones centrados: serif chica (regular + *negrita cursiva*) / PALABRA GRANDE blanca / PALABRA GRANDE blanca / serif chica. Cada palabra entra por corte en su lugar final; el bloque ya completo se queda 15 cuadros mientras el fondo corta cada 3.
- Ritmo: 4–14 cuadros entre palabras (20, 24, 38, 50, 59, 66, 72).
- EDL: `{"t":"bloque","fin":87,"lineas":[{"e":"serif","p":[["la",20],["*mayor*",24]]},{"e":"grande","p":[["VENTAJA",38]]},{"e":"grande","p":[["LABORAL",50]]},{"e":"serif","p":[["de",59],["*esta*",66],["*década*",72]]}]}`.

## 3. Frase neón serif (subtítulo del gancho)
- Qué es: 2–3 renglones centrados de 2–4 palabras, serif amarilla con resplandor, palabras clave en negrita cursiva. Palabra por palabra, por corte, en posición final. Centro en y 0.4955.
- `esc: 1.16` para frases cortas de 4 palabras.
- EDL: `{"t":"frase","fin":175,"lineas":[{"e":"serif","p":[["cuando",121],["por",123],["*fin*",126]]}, ...]}` · ayuda `frase("cuando por *fin* / *aprendí* *a* usar *agentes* / de IA", [...], 175)`.

## 4. Subtítulo pequeño (resto del video)
- Qué es: una frase completa de 3–5 palabras en un renglón, serif amarilla chica con sombra negra apretada, sin resplandor, en y 0.68. Entra completa por corte y dura ~1.1 s.
- EDL: `{"t":"sub","fin":279,"lineas":[{"e":"sub","p":[["Este",243],["es",243],...]}]}` · ayuda `sub("Este es el episodio siete de", 243, 279)`.

## 5. Resplandor
- Capa por estado (n palabras visibles), cacheada: sombra negra `k·e^(−(d/Ls)²)` → resplandor `a0·e^(−d/L)` en mezcla normal hacia el color → núcleo plano. `d` sale de `cv2.distanceTransform` sobre la caja de la pieza. Por cuadro: un `multiply` + `add` en uint8 sobre la caja.

## 6. Fondo de sustitución
- Material PD con mapa de color saturado y oscuro (rojo, teal, verde, morado, noche) o `{"scene":"ct_fondo"}` (luces desenfocadas generadas). El texto va con `over_finish: true` para que el amarillo llegue limpio.
