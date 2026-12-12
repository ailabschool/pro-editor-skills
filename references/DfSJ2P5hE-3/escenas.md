# DfSJ2P5hE-3 — fichas por técnica

Todas viven en la escena `ip_portal` (`kit/fx/ip_portal_iris.py`). Cuadros locales al plano.

## 1. Látigo a la piel / al ojo
- Qué es: barrido vertical de 4 cuadros desde la piel sobre la ceja hasta el ojo (y al revés al final).
- EDL: `"pan": [[0,1.5],[3,1.47],[4,1.2],[5,.62],[6,.30],[7,.08],[8,0]]` (altos de cuadro). El desenfoque vertical sale solo:
  longitud = cambio de `pan` × alto × `obturador` (0.5).
- Regla: desacelera (cada cuadro recorre la mitad del anterior). No lo alargues: 4 cuadros.

## 2. Espera
- 15 cuadros de ojo quieto antes de abrir la ventana (10 al cerrar). `radio` 0.117 → 0.118.
- Es el único lugar para un título (versión AI Lab School).

## 3. Parpadeo de la pupila
- `contenido`: `[23,{"gen":"blanco"}], [24,{"gen":"negro"}], [25,{"gen":"blanco"}]`, con `"ventana": [23, 152]`.

## 4. Ventana en la pupila + empuje
- La ventana se dibuja en el centro de la pupila con radio `radio[f]`; el ojo se escala r/0.117 anclado ahí.
- Empuje lineal en radio: +0.0235 H por cuadro (32 → 60). Regreso: −0.0185 H por cuadro (118 → 150).
- `dentado` 0.018 (irregularidad), sin `borde` en el original.
- `escala_contenido` 0.6: tamaño del contenido cuando la ventana es chica; llega a 1 en `r_lleno` 0.78.

## 5. Corte a cuadro completo
- `"lleno": [61, 118]`: en esos cuadros solo se ve el contenido. La ventana no termina de crecer: se corta en r ≈ 0.76 H.

## 6. Ráfaga pos/neg
- Cada entrada de `contenido` es `[cuadro, {"gen": ..., "var": "pos|neg|gris|osc|negc", "z": 1.0, "blur": 0, "dx": 0, "dy": 0}]`.
- Receta por motivo (6 cuadros): `tres(f, item)` en `build_edl.py` = pos · neg · pos, 2 cuadros cada uno.
- Variantes: `neg` negativo puro · `gris` sin color · `osc` gris oscurecido · `negc` gris con papel claro.
- Salto de escala: `"z": 1.25` en uno de los cuadros. Disolvencia fija: `"mezcla": [otro_item, 0.6]`.
  Mancha gris central: `"bulto": 0.2`.

## 7. Motivos (generadores `gen`)
| gen | Qué dibuja |
|---|---|
| `blanco`, `negro` | plano liso |
| `marmol`, `nube` | texturas de ruido en gris |
| `venas` | árbol de venas recursivo (`seed`, `raices`, `grosor`) |
| `multitud` | siluetas caminando (`n`, `alto`, `seed`) |
| `ojo_ascii`, `ojo_puntos` | el mismo ojo generado, en caracteres o en trama de puntos |
| `malla` | lentes de alambre 3D + líneas de flujo |
| `manos_lineas`, `termico` | dos manos que casi se tocan: líneas de escaneo / falso color |
| `rayosx` | radiografía de mano (huesos por falange) |
| `figura_ondas`, `tunel` | figura de pie entre ondas simétricas / túnel de rayas de color con figura |
| `imagen` | archivo PD/CC0: `src`, `recorte`, `inv`, `espejo`, `duotono` [tinta, papel], `acentos` [[x,y,r,color,k]] |

## 8. Ojo
- Por código: `"ojo": {}` (parámetros en `OJO`: `cx`, `cy`, `r_pupila`, `r_iris`, colores). La placa se genera una vez
  (≈10 s en 1080p) y queda en la carpeta temporal.
- Con foto propia o CC0: `"ojo": {"src": "src/ojo.jpg", "centro": [x, y], "r_pupila": r}` (fracciones de la foto;
  `r_pupila` en altos de la foto). La foto necesita piel arriba si se usa el látigo; si no, deja `pan` vacío.
