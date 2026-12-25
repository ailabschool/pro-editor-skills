---
name: preparar-material-propio
description: "Úsala antes de editar con cualquier skill de Pro Editor cuando el material es propio (videos de celular o cámara, fotos, capturas), para dejarlo en el formato que el motor espera: 9:16, 16:9, 1:1 o 4:5 encuadrado en la persona, ritmo constante, H.264 sin rotación escondida, y el mate de la persona si la skill lo usa. Necesita Python (OpenCV, NumPy, Pillow, MediaPipe) y ffmpeg."
---

# Preparar tu propio material

Los ejemplos de las skills traen clips ya limpios. Un video de celular casi nunca viene así: ritmo variable, girado en los metadatos, 4K en HEVC, 10 bits. Meterlo tal cual es la causa más común de cortes desfasados respecto a la voz, imagen de lado, planos estirados o renders lentísimos. Esta skill deja copias listas; **los originales no se tocan**.

![La misma toma: el recorte que eligió, su versión 9:16, el mate de la persona y la 1:1](ejemplo.jpg)

## Antes de usarla

`pip install opencv-python numpy pillow mediapipe` y **ffmpeg** en el PATH. MediaPipe busca a la persona para encuadrar y hace el mate; la primera vez baja dos modelos pequeños (necesita internet). Sin MediaPipe encuadra al centro y te lo dice.

## Pasos

1. **Mira cómo viene**: `python3 scripts/kit/preparar.py mi_toma.mov --ver`. Dice tamaño, ritmo, duración y los problemas que tiene.
2. **Prepáralo al formato del video final**, no al de origen:
   `python3 scripts/kit/preparar.py mi_toma.mov -o src/ --formato 9:16 --seg 5-17`
   - `--formato` `9:16`, `16:9`, `1:1`, `4:5` u `original` (solo limpia, sin recortar).
   - `--seg 5-17` corta del segundo 5 al 17. Corta aquí lo que vas a usar: clips cortos renderizan mucho más rápido.
   - `--fps 30` (predeterminado). Usa el mismo valor que el `"fps"` de tu EDL.
3. **Lee el encuadre que eligió**. Dice «encuadre en la persona (x, y)» o «al centro (no vi a una persona clara)». Si la persona se mueve mucho de lado a lado, el recorte fijo la puede cortar: saca un cuadro y míralo. Para fijarlo a mano: `--centro 0.62,0.40` (fracción del ancho y del alto).
4. **Si la skill pone texto detrás de la persona o usa su silueta**, agrega `--mate`: escribe `mi_toma_matte.mp4` (persona en blanco, fondo en negro) con los mismos cuadros que el clip. Lee el porcentaje que reporta: menos de 3 % o más de 85 % significa que el mate salió mal (persona muy lejos o fondo confuso).
5. **Pon los archivos donde los busca la skill** (`src/` del ejemplo copiado) y cambia los nombres en tu copia de `build_edl.py`.

Varios a la vez: `python3 scripts/kit/preparar.py fotos/*.jpg clips/*.mp4 -o src/ --formato 9:16`. Las fotos respetan su orientación EXIF y salen en JPG.

## Reglas

- **Aviso «se agrandó N×»**: la fuente es más chica que el formato y se verá blanda. Más de 1.35× ya se nota. Graba más cerca o en más resolución; no lo arregles subiendo nitidez.
- De horizontal a vertical se pierde más de la mitad del cuadro. Si lo importante no cabe, cambia de plano o usa la skill en 16:9.
- El mate sirve para personas de medio cuerpo o más cerca, con fondo distinguible. Pelo suelto y manos rápidas dejan borde: la skill de estilo lo disimula con su propio suavizado, no con más pasadas aquí.
- No reutilices un mate con otro recorte del mismo clip: clip y mate deben salir de la misma corrida.
- Material de terceros: esta skill no revisa licencias. Para archivo libre usa `public-domain-footage-sourcing` o el `material.py` del ejemplo.
