"""mide.py video.mp4 → ¿se mueve, respira y se ve como debe? Cortes por minuto, energía dentro del plano, % casi inmóvil, movimiento propio y luz.
Las metas salen de medir seis mini documentales de fundadores. Mira sobre todo ENERGÍA (que las fotos no se estacionen) y MOV. PROPIO (que haya material filmado)."""
import cv2, numpy as np, sys
p = sys.argv[1]; W, H = 320, 180; c = cv2.VideoCapture(p); f = c.get(5); R = []; pv = pb = None; G = []
while True:
    ok, x = c.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(x, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); G.append(cv2.GaussianBlur(g, (0, 0), 1)); g = g.astype(np.float32); gb = cv2.GaussianBlur(g, (0, 0), 2); hs = cv2.cvtColor(cv2.resize(x, (W, H)), cv2.COLOR_BGR2HSV)
    h = cv2.normalize(cv2.calcHist([hs], [0, 1, 2], None, [8, 8, 8], [0, 180, 0, 256, 0, 256]), None, 1, 0, cv2.NORM_L1)
    db = np.abs(gb-pb).mean() if pb is not None else 0; hd = cv2.compareHist(h, ph, cv2.HISTCMP_BHATTACHARYYA) if pb is not None else 0; cc = 0
    if pb is not None: a = gb-gb.mean(); b = pb-pb.mean(); cc = float((a*b).sum()/(np.sqrt((a*a).sum()*(b*b).sum())+1e-3))
    R.append([db, hd, cc, g.mean(), (g < 20).mean(), g.std()]); pb, ph = gb, h
R = np.array(R); n = len(R); db, hd, cc = R[:, 0], R[:, 1], R[:, 2]
cand = ((cc < .80) & (db > 4)) | ((hd > .45) & (db > 8)) | ((db > 12) & (cc < .9)); cand[0] = False; cu = []
for i in np.where(cand)[0]:
    if cu and i-cu[-1] <= 3: continue
    cu.append(i)
m2 = np.ones(n, bool)
for i in cu: m2[max(0, i-1):i+5] = False
m2[0] = False; ed = [0]+cu+[n]; L = np.diff(ed)/f; o = []
for k in range(0, n-1, 5):
    if cc[k+1] > .93 and G[k+1].std() > 12:
        fl = cv2.calcOpticalFlowFarneback(G[k], G[k+1], None, .5, 3, 21, 3, 7, 1.5, 0); g = G[k+1]; m = np.hypot(cv2.Sobel(g, 3, 1, 0), cv2.Sobel(g, 3, 0, 1)) > 25; ys, xs = np.where(m)
        if len(ys) > 300:
            s = np.random.RandomState(0).choice(len(ys), min(1500, len(ys)), replace=False); P = np.stack([xs[s], ys[s]], 1).astype(np.float32); Q = P+fl[ys[s], xs[s]]; A, _ = cv2.estimateAffinePartial2D(P, Q, method=cv2.RANSAC, ransacReprojThreshold=.35)
            if A is not None: res = np.linalg.norm(P@A[:, :2].T+A[:, 2]-Q, axis=1); o.append([k, np.linalg.norm(Q-P, axis=1).mean()/W*100*f, (res > .35).mean()*100])
o = np.array(o)
print(f"cortes/min {len(cu)/(n/f)*60:.0f} · plano mediano {np.median(L):.2f}s · >2s {100*L[L>2].sum()/L.sum():.0f}% · más largo {L.max():.1f}s")
print(f"ENERGÍA {np.median(db[m2]):.2f} (meta ≥ 1.0) · casi inmóvil {100*(db[m2]<.25).mean():.0f}% (meta ≤ 15) · velocidad {np.median(o[:,1]):.1f} %ancho/s (meta 3–6) · MOV. PROPIO {o[:,2].mean():.1f}% (meta ≥ 15; con puras fotos queda abajo)")
print(f"luminancia {R[:,3].mean():.0f} (meta 80–105) · casi negro {100*R[:,4].mean():.0f}% (meta ≤ 25) · contraste {R[:,5].mean():.0f}")
print('por tramo de 10 s (energía | mov. propio):', ' '.join(f"{np.median(db[a:a+240][m2[a:a+240]]):.2f}|{o[(o[:,0]>=a)&(o[:,0]<a+240),2].mean():.0f}" for a in range(0, n, 240)))
