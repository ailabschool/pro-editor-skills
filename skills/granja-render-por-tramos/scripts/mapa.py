"""Dibuja quién hizo cada tramo y cuándo, a partir de la bitácora.   python3 mapa.py tramos/mi_video mapa.jpg"""
import json, sys, cv2, numpy as np
D, sale = sys.argv[1:3]; L = [json.loads(x) for x in open(D+'/bitacora.jsonl')]; T = sorted({x['tanda'] for x in L}); K = max(x['k'] for x in L)+1; COL = [(0, 122, 255), (200, 160, 70), (110, 190, 110), (170, 120, 210), (90, 200, 220), (150, 150, 150)]; W = 1400; y = 20; F = []
def t(f, s, x, y, e=.55, c=(235, 235, 235)): cv2.putText(f, s, (x, y), 0, e, c, 1, cv2.LINE_AA)
for n, r in enumerate(T):
    X = [x for x in L if x['tanda'] == r]; O = sorted({x['obrero'] for x in X}); a, b = min(x['de'] for x in X), max(x['a'] for x in X); f = np.full((46+40*len(O), W, 3), 18, np.uint8); u = (W-150)/max(.1, b-a); t(f, f"Comando {n+1}: {len(X)} de {K} tramos en {b-a:.1f} s con {len(O)} procesos", 14, 26, .62)
    for o in O:
        yy = 44+40*O.index(o); t(f, f'proceso {o+1}', 14, yy+22, .5, (170, 170, 170))
        for x in X:
            if x['obrero'] == o: p, q = int(130+(x['de']-a)*u), int(130+(x['a']-a)*u); cv2.rectangle(f, (p, yy), (max(p+4, q-3), yy+32), COL[o % 6], -1); t(f, str(x['k']), p+6, yy+22, .5, (0, 0, 0))
    F.append(f)
f = np.full((92, W, 3), 18, np.uint8); t(f, 'Video final: los mismos tramos, unidos en su orden', 14, 26, .62); Q = {x['k']: x for x in L}
for k in range(K): p, q = 130+k*(W-150)//K, 130+(k+1)*(W-150)//K; cv2.rectangle(f, (p, 44), (q-3, 76), COL[Q[k]['obrero'] % 6] if k in Q else (60, 60, 60), -1); t(f, str(k), p+6, 66, .5, (0, 0, 0))
cv2.imwrite(sale, np.vstack(F+[f]), [1, 90]); print(sale)
