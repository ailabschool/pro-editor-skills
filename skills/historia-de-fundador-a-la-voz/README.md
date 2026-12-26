# Historia de fundador a la voz

Mini documental de cómo nació una empresa, cortado a la palabra de la narración. Fotos fijas con cámara virtual, subtítulo chico, cifras grandes con su fuente y cierre con pregunta. En 16:9 y 9:16.

## Así se ve

El mismo ejemplo en los dos formatos, hecho con fotos de dominio público de la NASA:

![Ejemplo completo en movimiento, 16:9 y 9:16](vista.webp)

▶ Verlo en grande (sin sonido): [horizontal](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/skills/historia-de-fundador-a-la-voz/ejemplo/videos/ejemplo-16x9.mp4) · [vertical](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/skills/historia-de-fundador-a-la-voz/ejemplo/videos/ejemplo-9x16.mp4)

## Documentos que dibuja

Solicitud que se llena de sellos y estado de cuenta con la tasa resaltada, de un banco inventado:

![Documentos en movimiento, 16:9 y 9:16](documentos.webp)

## Cuadro por cuadro

![Cuadros del ejemplo en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** descarga [`historia-de-fundador-a-la-voz.skill`](../../dist/historia-de-fundador-a-la-voz.skill).
- **Guía completa:** [`SKILL.md`](SKILL.md) (guion, cámara, documentos, transiciones y reglas).
- **Rehacer el ejemplo:**

```bash
pip install opencv-contrib-python numpy pillow      # y ffmpeg
cd ejemplo
python3 montaje_demo.py rinde h.mp4                 # 16:9
python3 montaje_demo.py rinde v.mp4 v               # 9:16
```
