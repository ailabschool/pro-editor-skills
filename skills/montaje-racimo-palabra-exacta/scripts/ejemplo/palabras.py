"""Escribe palabras.json SIN voz: reparte el guion del ejemplo con un ritmo fijo. Con una voz de verdad, usa voz-a-palabras-json."""
import json, os
FRASES = [('Para llegar a la Luna,', .28), ('las naves Apolo', .06), ('llevaban una computadora', .10), ('con setenta y dos kilobytes de memoria fija.', .42), ('Una foto de tu celular', .10), ('pesa cuarenta veces más.', .55), ('No faltó memoria.', .50), ('Sobró ingenio.', 0)]
t, W = .04, []
for frase, pausa in FRASES:
    for w in frase.split(): d = .12+.036*len(w.strip('.,')); W.append(dict(w=w, s=round(t, 2), e=round(t+d, 2))); t += d+.03
    t += pausa
json.dump(W, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'palabras.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(len(W), 'palabras ·', W[-1]['e'], 's')
