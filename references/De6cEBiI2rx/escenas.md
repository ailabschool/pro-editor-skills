# Fichas de técnica — De6cEBiI2rx

Todo se hace con la escena `rr_revelado` (plugin `kit/fx/rr_rectangulos_revelado.py`). Coordenadas en fracción de la franja (del cuadro, si
no hay franja). Los fragmentos de EDL son los de la reconstrucción del reel; en `build_edl.py` está cada patrón puesto sobre tomas filmadas.

## 1. Ventana que salta («salta»)
- Qué se ve: un solo rectángulo de B que cambia de sitio y de formato (vertical, medio cuadro, tira) cada 4–6 cuadros.
- Números: 4 ventanas + 2 tiras en 31 cuadros; apagones de 1–2 cuadros; B casi completo 5 cuadros; estrobo de 5.
- EDL: `"pasos": [{"f": 7, "rects": [[.52,.115,.746,.895]]}, {"f": 13, "rects": [[.256,.115,.504,.895]], "za": {"s": 1.18}}, ...]`
  o `"pasos": {"auto": "salta", "inicio": 7, "cuadros": 43, "paso": 4, "estrobo": 5}`.

## 2. Silueta con contorno rojo que se enciende por ventanas
- Qué se ve: el mismo plano dos veces: A casi negro con contornos rojos (turquesa a la derecha), B iluminado. Las ventanas
  «prenden la luz» por zonas. Dos insertos de A alterado (destello azul 2 cuadros, rojo 1 cuadro) ya con B puesto.
- EDL: A y B con el mismo `src` e `in`; `"a": {..., "neon": {...}}`, `"b": {..., "toon": {...}}`, `"alts"` + `{"f": 32, "alt": "destello"}`.

## 3. Acumulación («acumula»)
- Qué se ve: un bloque de 0.36 × 0.36 que cada 3 cuadros suma un bloque vecino (columna, L, mitad, L invertida) hasta cubrir.
- Números: 5 estados en 18 cuadros (6, 3, 3, 3, 3); B queda al 97 % 22 cuadros.
- EDL: `"rects": [c1, c2]` (varios rectángulos por paso) o `"pasos": {"auto": "acumula", "paso": 3}`.

## 4. Plano oscuro que se enciende + estrobo con falla
- Qué se ve: tira reencuadrada, cuatro cuadritos en 2×2 (2, 4, 1 y 2 cuadros), A sube de brillo en cada paso, 6 cuadros de A
  con resplandor, B, y 12 alternancias A/B; las últimas 4 con falla digital.
- EDL: `"gan": 1.25 … 2.3` por paso, `"glitch": true`, `{"r": [...], "de": [...]}` para la tira.

## 5. Columna que vuelve (luna)
- Qué se ve: una columna de 0.19 de ancho aparece 2 cuadros, se apaga 2, vuelve como cajita arriba, se apaga 1, vuelve completa
  5 cuadros, se apaga 4, media pantalla 5 cuadros, B 7 cuadros y regreso a A.
- EDL: pasos vacíos `{"f": 4}` entre ventanas; placas `{"gen": "luna"}` y `{"gen": "noche"}` (por código).

## 6. Ventana 4:3 sobre gris + inserto de 1 cuadro
- EDL: `"a": {..., "caja": {"ar": 1.333, "fondo": "#222222"}}`, planos de 6, 7 y 1 cuadros sin `pasos`.

## 7. Retrato chico que crece en L
- Qué se ve: ventana reencuadrada de 0.21 × 0.37 a la derecha, se alarga, salta al centro, se ensancha, suma un bloque abajo (L),
  se completa; apagón de 4; B al 84 %; estrobo.
- EDL: rectángulos con `"de"` y `"inset": [.081,.082,.919,.918]`; HUD con `"hud": {...}`.

## 8. Cajitas que se multiplican
- Qué se ve: 9 cajitas con el mismo plano lavado y granulado; parpadean 1-1-1-1-2 cuadros, quedan 5, se suman 4 cajas
  grandes cada 3 cuadros y todo cierra en una tira sólida que parpadea.
- EDL: A y B con el mismo `src`; B con `"lavado"` y `"grano": .30`, `"inset": [0,0,1,1]`; `"pasos": {"auto": "cajas"}`.

## 9. Tiras reencuadradas + recuadro girado
- Qué se ve: tiras de 0.57 × 0.28 que saltan arriba/abajo cada 4–5 cuadros, luego un recuadro de 0.55 × 0.86 girado 33.5°
  que entra por la esquina, se centra y parpadea.
- EDL: `{"c": [.605,.60], "w": .55, "h": .86, "rz": 33.5, "de": [.18,0,.82,1]}` o `"pasos": {"auto": "tiras"}`.
