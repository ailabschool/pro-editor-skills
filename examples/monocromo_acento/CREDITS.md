# Créditos del material (monocromo_acento)

Todo es material filmado de [Mixkit](https://mixkit.co/) bajo la Mixkit Stock Video Free License: se puede usar dentro de un video, pero no
redistribuir el clip suelto, así que no viene en el repo. Bájalo con `python3 kit/material.py examples/monocromo_acento`.
Nada sale de los reels de referencia: ni cuadros, ni personas, ni marcas, ni textos.

| Archivo (`src/`) | Clip de Mixkit |
|---|---|
| `dribla.mp4` | [2272](https://mixkit.co/free-stock-video/2272/) |
| `salto.mp4` | [2288](https://mixkit.co/free-stock-video/2288/) |
| `alza.mp4` | [2283](https://mixkit.co/free-stock-video/2283/) |
| `aro.mp4` | [2275](https://mixkit.co/free-stock-video/2275/) |
| `cruza.mp4` | [2273](https://mixkit.co/free-stock-video/2273/) |
| `aerea.mp4`, `aerea_vacia.mp4` | [749](https://mixkit.co/free-stock-video/749/) |
| `retrato.mp4` | [28305](https://mixkit.co/free-stock-video/28305/) |

- `*_mate.mp4`: se calculan en tu máquina con `hacer_matte.py`: persona con U²-Net entrenada en personas (`u2net_human_seg.onnx`, Apache 2.0, se baja sola de las publicaciones de `rembg`) y balón por color o con las claves de `balon_claves.json`.
- Los clips traían letreros en el balón, la calceta y la playera; el ejemplo los borra (`liso`, `letras`, `apaga`).
- **Dibujado por código** (`kit/fx/mo_grafico.py`): la cancha y su asfalto, el macro del cuero, el polvo, los recuadros y las costuras del balón en dos planos.
- Letra: Libre Caslon Text (SIL OFL 1.1, `kit/fonts`). Texto propio.
