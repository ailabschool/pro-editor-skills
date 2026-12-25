#!/bin/bash
# instala.sh [carpeta]  → compila acestep.cpp para CPU y baja los cuatro modelos (unos 5.6 GB). Necesita git, cmake, un compilador C++ y pip.
set -eu
D=${1:-$HOME/acestep.cpp}
[ -d "$D" ] || git clone --recurse-submodules https://github.com/ServeurpersoCom/acestep.cpp.git "$D"
cd "$D"; [ -x build/ace-synth ] || ./buildcpu.sh
pip install -q hf 2>/dev/null || pip install -q huggingface_hub
for f in acestep-5Hz-lm-1.7B-Q8_0.gguf Qwen3-Embedding-0.6B-Q8_0.gguf acestep-v15-turbo-Q8_0.gguf vae-BF16.gguf; do [ -f "models/$f" ] || hf download Serveurperso/ACE-Step-1.5-GGUF "$f" --local-dir models; done
echo "Listo. Usa:  python3 cola.py pedidos/ pistas/ --ace $D"
