# De7QfA0T7fO — ficha por técnica

Todas las escenas `sa_*` de la familia A se dibujan al tamaño de la franja (1080×704) en gris, pasan por sacudida → estrobo →
1 bit (`umbral`) y se pegan sobre negro. Claves comunes: `banda`, `umbral {contraste, pivote, gamma, bloom, radio, corte, grano, suave}`,
`sacudida {px, cada, eje, deriva, golpes}`, `estrobo {cada, gain}`, `invertir`. Pon siempre `"clean": true` y `"look": "none"`.

| # | Cuadros ref. | Qué se ve | Escena | Claves propias |
|---|---|---|---|---|
| 1 | 0–6, 222 | Tarjeta blanca con dos figuras diminutas al centro | `sa_blanco` | `alto` |
| 2 | 7–18, 123–128 | Figura de frente con los brazos abiertos, blanca y con halo, sobre negro | `sa_figura` modo `cruz` | `valor`, `brazos` |
| 3 | 19–33 | Contador digital inclinado 17°, centésimas nuevas en cada cuadro, placas con rótulos | `sa_contador` | `base`, `base2`, `baja`, `rz`, `escala`, `rotulo`, `caja`, `botones` |
| 4 | 34–49, 64–108… | Material real llevado a 1 bit | `sa_plano` | `src`, `in`, `speed`, `camara`, `niveles [negro, blanco]`, `espejo` |
| 5 | 50–63 | Plano quieto y golpe de cámara (52 px, 41 px, regreso) | `sa_plano` + `sacudida.golpes` | `[[cuadro, dx, dy, cuadros], …]` |
| 6 | 109–115 | Letreros octagonales con una palabra que se multiplican (2→8), un acomodo por cuadro | `sa_letreros` | `palabra`, `cuenta`, `rz`, `ruido` |
| 7 | 116–122 | Remolino con disco oscuro | `sa_espiral` | `brazos`, `giro`, `cx`, `cy` |
| 8 | 143–150 | Busto: masa blanca abajo, cabeza ovalada | `sa_figura` modo `busto` | |
| 9 | 151–164 | Ojo en primer plano sobre blanco | `sa_ojo` | |
| 10 | 186–194 | Abanico de rayos con estrobo | `sa_espiral` modo `rayos` + `estrobo` | |
| 11 | 195–200 | Esfera de retícula | `sa_esfera` | |
| 12 | 208–215 | Figura pequeña y lejana con halo | `sa_figura` modo `lejos` | |

Material de sustitución usado en la reconstrucción: lanzamiento, Tierra y huracán (NASA), fábrica, multitud, pantalla de radar, barco,
orador (Prelinger) y nubes (NPS). Ver `examples/siluetas_contraste/CREDITS.md`.
