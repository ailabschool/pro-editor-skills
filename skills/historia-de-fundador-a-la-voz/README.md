# Historia de fundador a la voz

Mini documental de cómo nació una empresa, con ritmo de hipercorte y cortado a la palabra de la narración. Fotos que nunca se quedan quietas, insertos filmados, mosaicos, paneles, collage, letras gigantes, cifras con su fuente y cierre con pregunta. En 16:9 y 9:16, con tu voz mezclada a −14 LUFS y entrega sin metadatos.

## Así se ve

El mismo ejemplo en los dos formatos, hecho con fotos de dominio público de la NASA:

![Ejemplo completo en movimiento, 16:9 y 9:16](vista.webp)

▶ Verlo en grande (sin sonido): [horizontal](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/skills/historia-de-fundador-a-la-voz/ejemplo/videos/ejemplo-16x9.mp4) · [vertical](https://cdn.jsdelivr.net/gh/ailabschool/pro-editor-skills@main/skills/historia-de-fundador-a-la-voz/ejemplo/videos/ejemplo-9x16.mp4)

## Documentos que dibuja

Solicitud que se llena de sellos y estado de cuenta donde la tasa se queda encendida, de un banco inventado:

![Documentos en movimiento, 16:9 y 9:16](documentos.webp)

## Cuadro por cuadro

![Cuadros del ejemplo en 16:9 y 9:16](formatos.jpg)

## Úsala

- **Instalarla en Claude:** descarga [`historia-de-fundador-a-la-voz.skill`](../../dist/historia-de-fundador-a-la-voz.skill).
- **Guía completa:** [`SKILL.md`](SKILL.md) (guion, cámara, documentos, transiciones y reglas).
- **Empezar tu historia:** un comando deja guion, montaje de 17 líneas, fuentes y sonido listos para llenar.

```bash
python3 scripts/nuevo.py mi_video
cd mi_video && python3 edicion.py info               # tiempos, imágenes que faltan y avisos
```

- **Rehacer el ejemplo:**

```bash
pip install opencv-contrib-python numpy pillow      # y ffmpeg
cd ejemplo
python3 montaje_demo.py entrega h.mp4               # 16:9
python3 montaje_demo.py entrega v.mp4 v             # 9:16
```

## Qué trae

| Archivo | Para qué |
|---|---|
| `scripts/nuevo.py` | arranca un proyecto |
| `scripts/alinea.py` | saca el tiempo de cada palabra de tu voz y el video se vuelve a cortar |
| `scripts/mezcla.py` | música, efectos, ambientes y voz a −14 LUFS |
| `scripts/mide.py` | ritmo, movimiento y luz contra las metas |
| `scripts/montaje.py` | el lenguaje del montaje; `entrega` saca el archivo final sin metadatos |
