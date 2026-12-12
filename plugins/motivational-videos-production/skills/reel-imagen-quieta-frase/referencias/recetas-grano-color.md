# Recetas de grano y gradación (por código)

Todas están implementadas en `scripts/look.py` (clase `Look`, cuadro a cuadro, fina) y como cadena de ffmpeg en `ffmpeg_look()` (rápida, para metraje largo). Los valores de abajo son los del diccionario `LOOKS`; cópialos y ajusta.

## Orden de operaciones (importa)

1. Ganancia → lift (levanta negros) → gamma → contraste (curva S alrededor de 0.5).
2. Temperatura (R×(1+t), B×(1−t)) y saturación (mezcla con la luminancia).
3. Split-toning: tinte de sombras y de altas mezclado al 25 % según luminancia.
4. Halación: altas luces (L > 0.72) → desenfoque gaussiano de σ = 2.5 % del ancho → teñido (rojo-naranja en película, blanco en digicam) → se suma.
5. Desenfoque leve (Super 8: σ 0.6 px a 1080).
6. Flicker: brillo × (1 + ruido suavizado σ 1.5–3.5 %).
7. Viñeta radial (fuerza 10–45 %).
8. Grano: ruido gaussiano de un banco de 16 cuadros, desenfocado según tamaño de grano, amplitud × (0.35 + 0.65·(1−|2L−1|)) → más grano en medios tonos.
9. Polvo y pelos: puntos claros/oscuros de 1–3 px (Poisson λ = polvo por cuadro) y un pelo curvo de vez en cuando.
10. Gate weave: desplazamiento aleatorio suavizado de 0.8–1.6 px.

## Super 8 casero (F1-01)

- `sat 0.80, contraste 1.12, lift 0.05, gamma 0.95, temp +0.10`
- sombras `(0.16, 0.13, 0.10)`, altas `(1.0, 0.88, 0.70)` → cálido amarillento
- `grano 0.065, grano_px 1.8, halacion 0.28 (roja), vineta 0.38, flicker 0.035, weave 1.6, polvo 1.2, desenfoque 0.6`
- Formato: ventanilla 5:4 con radio 5 % del ancho y borde desenfocado 0.7 %. Cadencia: 24 fps o duplicar cuadros (fps=12 → 24) para el tirón de cámara de cuerda.
- Sonido: traqueteo de proyector a −26 dB (`ambiente: proyector`).
- ffmpeg rápido: `curves=…,eq=saturation=0.8:contrast=1.1,gblur=sigma=0.8,noise=alls=22:allf=t+u,vignette=PI/4`

## 16 mm

- Igual que Super 8 pero `grano 0.045 (1.4 px), halación 0.18, weave 0.8, polvo 0.4, flicker 0.015`. Recto, sin ventanilla redondeada (o con radio 1 %).

## Luz moteada / komorebi (F1-04, F1-05, F1-06)

- Look `moteado`: `sat 0.92, lift 0.02, temp +0.04`, sombras gris azulado `(0.30, 0.34, 0.40)`, altas crema `(1.0, 0.93, 0.80)`, grano fino 0.018.
- Generador `gen:moteado`: paralelogramo de ventana inclinado (`ventana`, `inclinacion`) + dos capas de follaje (ruido de pocas octavas, celdas grandes) que se mecen con senos lentos (`viento` 0.6–1.5). Parámetros útiles: `densidad` 0.45 (más luz) – 0.6 (más sombra); `pared` #E9E2D6 (blanco cálido) o #D9C9B0 (beige); `luz` #FFD39A.
- Para grabarlo de verdad: pared clara orientada al poniente, 16:30–18:30, exposición para las altas (−1 EV), trípode, 3–5 s por plano, sin estabilizador.

## Luz dorada (F1-06, F1-15/16)

- Look `dorado`: negros levantados 3.5 %, sombras verde-azuladas `(0.12, 0.20, 0.24)`, altas ámbar `(1.0, 0.86, 0.62)`, `sat 0.88`, halación 0.10, grano 0.03.
- Encuadre: figura de espaldas en el tercio inferior, horizonte en el tercio superior, sol fuera de cuadro o en el borde.

## Azul nocturno / película expirada (F1-12)

- Look `noche-azul`: sombras `(0.04, 0.12, 0.38)`, altas `(1.0, 0.72, 0.45)`, `sat 1.05, contraste 1.10`, grano grueso 0.07 (2 px), polvo 0.8.
- Alterna planos azules fríos con soles naranjas; el contraste de temperatura es el ritmo.

## Digicam (F1-03)

- `gamma 0.92, gain 1.06` (sobreexpuesto), `croma 0.04` (ruido de color por bloques de 4 px), halación blanca 0.2, sin split-toning.

## Sepia de proyector (F1-07)

- `sat 0.62`, sombras `(0.17, 0.15, 0.08)`, altas `(0.98, 0.88, 0.66)`, viñeta 0.45, ventanilla 4:3 con radio 4 %.

## Errores típicos

- Grano a resolución de borrador se ve el doble de grueso: juzga el grano solo en el render final o en recortes 1:1.
- Halación + fondo blanco = todo lavado: baja a ≤ 0.1 con cielos claros.
- Viñeta > 0.4 con texto en esquinas lo vuelve ilegible: el texto va al centro.
