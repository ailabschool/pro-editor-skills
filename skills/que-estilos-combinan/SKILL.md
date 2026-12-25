---
name: que-estilos-combinan
description: "Úsala antes de mezclar dos o más skills de estilo de Pro Editor en un video, para saber cuáles pegan directo, cuáles necesitan un puente y cuáles no conviene juntar, con el porqué: compara luz del fondo, color de acento, textura, letra, tono y energía de 41 estilos y da una nota de 0 a 100. También sirve para elegir el estilo invitado de un montaje o la identidad de una serie. Necesita solo Python; trae tabla, imagen con todas las parejas y comando para consultar."
---

# Qué estilos combinan

```bash
python3 scripts/kit/bloques.py --combina montaje-collage-papel                                      # con quién pega
python3 scripts/kit/bloques.py --combina montaje-collage-papel cinematographic-text                 # esa pareja y el porqué
```

Nueve casos con cuadros reales:

![Nueve parejas de estilos con su nota](parejas.jpg)

Todas las parejas:

![Tabla con la nota de cada pareja de estilos](matriz.jpg)

No hay que instalar nada: `bloques.py --combina` usa solo Python 3.9 o más nuevo.

## Regla corta
1. **Un estilo manda** (70 % del video) y máximo dos invitados.
2. El invitado sale de la **misma familia** o entra por un puente.
3. **Un solo color de acento** en toda la pieza, aunque cambie el estilo: `"piel": {"como": "estilo-invitado", "acento": "#el-tuyo"}`.
4. Dos letras con mucho carácter (gótica, caligráfica, cómic, a mano) no conviven. Una con carácter y una sans, siempre.
5. Si dudas, corta a una toma sin texto de un segundo entre los dos.

## Familias
- **Digital** (limpio o de pantalla): `ai-lab-school`, `comparativa-boceto-final`, `edit-motivacional-hud-palabras`, `glitch-onirico-terminal`, `montaje-relleno-fractal`, `recomendacion-dia-n-cartel`, `subtitulado-luminoso`, `tecleo-matriz-de-puntos`
- **Película** (oscura, con grano): `cabeza-parlante-texto-lateral-tv`, `cinematic-journal-handwriting`, `cinematic-text-behind-character`, `cinematographic-text`, `edit-motivacional-palabra-gotica`, `ensayo-cinematico-titular-gotico`, `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico`, `montaje-documental-hipercorte`, `montaje-palabra-centrada-viaje`, `montaje-tarjetas-apiladas`, `montaje-tipografia-gigante`, `ojo-pez-texto-curvo`, `portal-iris-zoom`, `subtitulo-palabra-detras`, `subtitulo-repartido-en-pantalla`, `video-ensayo-perfil-biografico`, `zoom-infinito-mosaico`
- **Papel** (claro, hecho a mano): `animacion-papel-rojo-negro`, `comic-edit`, `cuaderno-mapa-mental-dibujado`, `documental-filosofia-grabado`, `montaje-collage-papel`, `tinta-particulas-tipografia`
- **Plano** (color liso, gráfico): `ensayo-visual-objetos-tipografia`, `frase-apilada-tipografias`, `kinetic-typography-video-ensayo`, `montaje-biografia-texto-grande`, `motion-tipografia-retro-editorial`, `siluetas-tipografia-experimental`, `transicion-rectangulos-revelado`
- **Blanco y negro puro**: `siluetas-alto-contraste`

Dentro de una familia el corte seco casi siempre funciona. Entre película y plano, o plano y digital, depende del color. **Papel y digital se pelean**: uno presume la mano y el otro la máquina; júntalos solo si ese contraste es el tema.

## Cómo se calcula la nota
| Se compara | Puntos | Por qué importa en el corte |
|---|---|---|
| Textura | 24 | Es lo que el ojo reconoce como «otro video» |
| Acento | 20 | Dos acentos opuestos compiten por la palabra clave |
| Letra | 18 | La letra es la voz visual de la pieza |
| Luz del fondo | 16 | De oscuro a claro, el corte seco deslumbra |
| Tono | 16 | Serio junto a divertido le quita peso a los dos |
| Energía | 6 | De 5 a 2 se siente como si se hubiera trabado |

Se restan 4 puntos si uno se mueve a pasos (12 cuadros por segundo) y el otro es continuo.
**72 o más**: pega directo. **48–71**: con puente. **Menos de 48**: no conviene.

Es un **criterio de edición escrito como cuenta**, no una medición de audiencia: los pesos son nuestros. Si tu ojo dice otra cosa al ver los dos cuadros juntos, gana tu ojo.

## Tabla rápida
| Estilo | Pega directo con | Evita |
|---|---|---|
| `ai-lab-school` | `subtitulado-luminoso`, `frase-apilada-tipografias`, `recomendacion-dia-n-cartel`, `edit-motivacional-hud-palabras`, `montaje-cabeza-parlante-cortes` | `tinta-particulas-tipografia`, `comic-edit`, `montaje-collage-papel` |
| `animacion-papel-rojo-negro` | `cuaderno-mapa-mental-dibujado`, `tinta-particulas-tipografia`, `comic-edit`, `montaje-collage-papel`, `documental-filosofia-grabado` | `comparativa-boceto-final`, `montaje-relleno-fractal`, `glitch-onirico-terminal` |
| `cabeza-parlante-texto-lateral-tv` | `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico`, `cinematic-journal-handwriting`, `video-ensayo-perfil-biografico`, `montaje-documental-hipercorte` | `comic-edit` |
| `cinematic-journal-handwriting` | `montaje-cabeza-parlante-cortes`, `cabeza-parlante-texto-lateral-tv`, `montaje-documental-hipercorte`, `subtitulo-repartido-en-pantalla`, `montaje-documental-archivo-tipografico` | `comic-edit` |
| `cinematic-text-behind-character` | `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico`, `siluetas-alto-contraste` | `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `tecleo-matriz-de-puntos` |
| `cinematographic-text` | `montaje-tarjetas-apiladas`, `montaje-documental-hipercorte`, `subtitulo-repartido-en-pantalla`, `montaje-tipografia-gigante`, `montaje-documental-archivo-tipografico` | `montaje-collage-papel`, `comic-edit` |
| `comic-edit` | `animacion-papel-rojo-negro`, `ensayo-visual-objetos-tipografia`, `montaje-collage-papel` | `comparativa-boceto-final`, `subtitulo-palabra-detras`, `glitch-onirico-terminal` |
| `comparativa-boceto-final` | `montaje-biografia-texto-grande`, `frase-apilada-tipografias`, `subtitulo-palabra-detras`, `tecleo-matriz-de-puntos`, `ai-lab-school` | `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `comic-edit` |
| `cuaderno-mapa-mental-dibujado` | `animacion-papel-rojo-negro`, `tinta-particulas-tipografia`, `montaje-collage-papel`, `documental-filosofia-grabado`, `ensayo-visual-objetos-tipografia` | `montaje-relleno-fractal`, `recomendacion-dia-n-cartel`, `glitch-onirico-terminal` |
| `documental-filosofia-grabado` | `subtitulo-repartido-en-pantalla`, `montaje-tarjetas-apiladas`, `cinematographic-text`, `frase-apilada-tipografias`, `montaje-documental-archivo-tipografico` | `tecleo-matriz-de-puntos`, `glitch-onirico-terminal`, `comic-edit` |
| `edit-motivacional-hud-palabras` | `montaje-relleno-fractal`, `glitch-onirico-terminal`, `ai-lab-school`, `montaje-documental-hipercorte`, `montaje-tipografia-gigante` | `montaje-collage-papel`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado` |
| `edit-motivacional-palabra-gotica` | `ensayo-cinematico-titular-gotico`, `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `montaje-tarjetas-apiladas`, `cinematographic-text` | `comic-edit`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado` |
| `ensayo-cinematico-titular-gotico` | `edit-motivacional-palabra-gotica`, `montaje-documental-archivo-tipografico`, `cabeza-parlante-texto-lateral-tv`, `video-ensayo-perfil-biografico`, `montaje-documental-hipercorte` | `transicion-rectangulos-revelado`, `comic-edit` |
| `ensayo-visual-objetos-tipografia` | `kinetic-typography-video-ensayo`, `ai-lab-school`, `subtitulado-luminoso`, `montaje-collage-papel`, `tecleo-matriz-de-puntos` | `edit-motivacional-palabra-gotica` |
| `frase-apilada-tipografias` | `ai-lab-school`, `montaje-biografia-texto-grande`, `subtitulado-luminoso`, `comparativa-boceto-final`, `montaje-relleno-fractal` | `comic-edit` |
| `glitch-onirico-terminal` | `montaje-relleno-fractal`, `edit-motivacional-hud-palabras`, `ai-lab-school`, `montaje-biografia-texto-grande`, `subtitulado-luminoso` | `comic-edit`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado` |
| `kinetic-typography-video-ensayo` | `ai-lab-school`, `transicion-rectangulos-revelado`, `recomendacion-dia-n-cartel`, `ensayo-visual-objetos-tipografia`, `tecleo-matriz-de-puntos` | — |
| `montaje-biografia-texto-grande` | `comparativa-boceto-final`, `frase-apilada-tipografias`, `subtitulo-palabra-detras`, `tecleo-matriz-de-puntos`, `montaje-relleno-fractal` | `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `comic-edit` |
| `montaje-cabeza-parlante-cortes` | `cinematic-journal-handwriting`, `cabeza-parlante-texto-lateral-tv`, `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `siluetas-alto-contraste` | `comic-edit` |
| `montaje-collage-papel` | `tinta-particulas-tipografia`, `ensayo-visual-objetos-tipografia`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `comic-edit` | `ai-lab-school`, `edit-motivacional-hud-palabras`, `recomendacion-dia-n-cartel` |
| `montaje-documental-archivo-tipografico` | `cabeza-parlante-texto-lateral-tv`, `video-ensayo-perfil-biografico`, `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `siluetas-alto-contraste` | `comic-edit` |
| `montaje-documental-hipercorte` | `montaje-tipografia-gigante`, `montaje-tarjetas-apiladas`, `siluetas-alto-contraste`, `video-ensayo-perfil-biografico`, `montaje-cabeza-parlante-cortes` | `comic-edit` |
| `montaje-palabra-centrada-viaje` | `subtitulo-repartido-en-pantalla`, `motion-tipografia-retro-editorial`, `cabeza-parlante-texto-lateral-tv`, `ojo-pez-texto-curvo`, `portal-iris-zoom` | `glitch-onirico-terminal`, `tinta-particulas-tipografia`, `comic-edit` |
| `montaje-relleno-fractal` | `glitch-onirico-terminal`, `edit-motivacional-hud-palabras`, `frase-apilada-tipografias`, `ai-lab-school`, `montaje-biografia-texto-grande` | `comic-edit`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado` |
| `montaje-tarjetas-apiladas` | `montaje-documental-hipercorte`, `subtitulo-repartido-en-pantalla`, `cinematographic-text`, `montaje-tipografia-gigante`, `montaje-documental-archivo-tipografico` | `comic-edit` |
| `montaje-tipografia-gigante` | `montaje-documental-hipercorte`, `siluetas-alto-contraste`, `video-ensayo-perfil-biografico`, `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico` | `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `tecleo-matriz-de-puntos` |
| `motion-tipografia-retro-editorial` | `montaje-palabra-centrada-viaje`, `ai-lab-school`, `subtitulado-luminoso`, `recomendacion-dia-n-cartel`, `subtitulo-repartido-en-pantalla` | `montaje-collage-papel`, `tinta-particulas-tipografia`, `comic-edit` |
| `ojo-pez-texto-curvo` | `subtitulo-repartido-en-pantalla`, `cinematographic-text`, `portal-iris-zoom`, `recomendacion-dia-n-cartel`, `montaje-tarjetas-apiladas` | `montaje-collage-papel`, `cuaderno-mapa-mental-dibujado` |
| `portal-iris-zoom` | `montaje-documental-hipercorte`, `subtitulo-repartido-en-pantalla`, `montaje-tipografia-gigante`, `montaje-tarjetas-apiladas`, `cinematographic-text` | `comic-edit`, `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado` |
| `recomendacion-dia-n-cartel` | `transicion-rectangulos-revelado`, `ai-lab-school`, `subtitulado-luminoso`, `ojo-pez-texto-curvo`, `kinetic-typography-video-ensayo` | `tinta-particulas-tipografia`, `montaje-collage-papel`, `cuaderno-mapa-mental-dibujado` |
| `siluetas-alto-contraste` | `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `video-ensayo-perfil-biografico`, `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico` | `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `tecleo-matriz-de-puntos` |
| `siluetas-tipografia-experimental` | `transicion-rectangulos-revelado`, `recomendacion-dia-n-cartel`, `edit-motivacional-hud-palabras`, `cinematographic-text`, `portal-iris-zoom` | `cuaderno-mapa-mental-dibujado`, `comic-edit`, `montaje-collage-papel` |
| `subtitulado-luminoso` | `ai-lab-school`, `frase-apilada-tipografias`, `recomendacion-dia-n-cartel`, `montaje-cabeza-parlante-cortes`, `montaje-documental-archivo-tipografico` | `comic-edit` |
| `subtitulo-palabra-detras` | `montaje-biografia-texto-grande`, `comparativa-boceto-final`, `edit-motivacional-palabra-gotica`, `frase-apilada-tipografias`, `subtitulo-repartido-en-pantalla` | `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `comic-edit` |
| `subtitulo-repartido-en-pantalla` | `montaje-tarjetas-apiladas`, `montaje-cabeza-parlante-cortes`, `cinematographic-text`, `montaje-documental-archivo-tipografico`, `portal-iris-zoom` | `comic-edit` |
| `tecleo-matriz-de-puntos` | `montaje-biografia-texto-grande`, `comparativa-boceto-final`, `kinetic-typography-video-ensayo`, `frase-apilada-tipografias`, `ensayo-visual-objetos-tipografia` | `documental-filosofia-grabado`, `comic-edit`, `cinematic-text-behind-character` |
| `tinta-particulas-tipografia` | `animacion-papel-rojo-negro`, `cuaderno-mapa-mental-dibujado`, `montaje-collage-papel`, `ensayo-visual-objetos-tipografia`, `kinetic-typography-video-ensayo` | `motion-tipografia-retro-editorial`, `comparativa-boceto-final`, `recomendacion-dia-n-cartel` |
| `transicion-rectangulos-revelado` | `recomendacion-dia-n-cartel`, `siluetas-tipografia-experimental`, `kinetic-typography-video-ensayo`, `ai-lab-school`, `subtitulado-luminoso` | `ensayo-cinematico-titular-gotico`, `montaje-collage-papel`, `cuaderno-mapa-mental-dibujado` |
| `video-ensayo-perfil-biografico` | `montaje-documental-hipercorte`, `montaje-tipografia-gigante`, `montaje-documental-archivo-tipografico`, `siluetas-alto-contraste`, `cabeza-parlante-texto-lateral-tv` | `comic-edit` |
| `zoom-infinito-mosaico` | `subtitulo-repartido-en-pantalla`, `montaje-tarjetas-apiladas`, `cinematographic-text`, `portal-iris-zoom`, `ojo-pez-texto-curvo` | `comic-edit` |

## Cuando no conviene pero lo necesitas
- **Viste al invitado**: usa la pieza del segundo estilo con la piel del primero. Una lista de cómic con piel de documental ya no pelea.
- **Puente con palabra** en el color del que llega (`{"puente": "pero"}`).
- **Iguala una sola cosa**: el mismo etalonaje (`look`), el mismo acento o la misma letra. Con una basta para que se lean como parientes.
- **Hazlo evidente**: si el choque es la idea (antes/después, sueño/realidad), corta en seco a la mitad exacta y no lo repitas.

## Qué hay en la skill
`scripts/kit/bloques.py`, `scripts/kit/pieles.json` (colores, letra, textura, tono y energía de cada estilo: edítalo para agregar el tuyo) y `scripts/kit/continuaciones.json`. Para armar el montaje ya decidido: `montaje-por-bloques`. Para el orden y la duración: `como-encajar-bloques`.
