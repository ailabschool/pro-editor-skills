#!/usr/bin/env python3
"""Genera material de prueba propio (CC0): plano fijo de un muro al sol con una
figura que camina, duda, retrocede, tropieza, va lento y luego se va decidida.

Sirve para probar la skill sin usar material con derechos. Los tiempos de las
acciones están pensados para la frase de ejemplo (5 palabras a 70 bpm).

Uso:
  python3 escena_demo.py salida.mp4 [--w 1080 --h 1920 --fps 30 --dur 12.4]
  python3 escena_demo.py salida.mp4 --w 1920 --h 1080     # horizontal: misma escena centrada, muro más ancho
"""
import argparse, math, subprocess
import numpy as np
import cv2

ap = argparse.ArgumentParser()
ap.add_argument("salida")
ap.add_argument("--w", type=int, default=1080)
ap.add_argument("--h", type=int, default=1920)
ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--dur", type=float, default=12.4)
ap.add_argument("--seed", type=int, default=7)
a = ap.parse_args()
W, H, FPS = a.w, a.h, a.fps
S = min(W, H) / 1080.0              # escala respecto al diseño a 1080 de lado corto (= ancho en vertical)
HORIZ = W > H
OX = (W - 1080 * S) / 2 if HORIZ else 0.0   # en horizontal la escena de 1080 de ancho va centrada
rng = np.random.default_rng(a.seed)

GROUND = int(1420 * S) if not HORIZ else int(H * 0.80)   # línea donde pisa la figura
Y = (lambda v: int(v * S)) if not HORIZ else (lambda v: GROUND - int((1420 - v) * S))   # alturas del diseño vertical

# ---------- fondo estático ----------
def fondo():
    img = np.zeros((H, W, 3), np.float32)
    # muro: beige cálido con gradiente de luz de tarde (BGR)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array([112, 160, 196], np.float32)
    luz = 0.92 + 0.10 * (xx / W) - 0.05 * (yy / H)
    img[:] = base * luz[..., None]
    tex = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2) * 6
    img += tex[..., None]
    # juntas de bloques
    bh, bw = int(170 * S), int(400 * S)
    for r, y in enumerate(range(int(60 * S), GROUND, bh)):
        cv2.line(img, (0, y), (W, y), (95, 135, 168), max(1, int(2 * S)), cv2.LINE_AA)
        off = (r % 2) * bw // 2
        for x in range(-bw + off, W, bw):
            cv2.line(img, (x, y), (x, min(y + bh, GROUND)), (98, 139, 172), max(1, int(2 * S)), cv2.LINE_AA)
    # puerta oscura con marco
    x0, x1, y0 = int(OX + 80 * S), int(OX + 330 * S), Y(760)
    cv2.rectangle(img, (x0 - int(14 * S), y0 - int(40 * S)), (x1 + int(14 * S), GROUND), (40, 38, 36), -1)
    cv2.rectangle(img, (x0, y0), (x1, GROUND), (22, 14, 8), -1)
    cv2.rectangle(img, (x0, y0), (x1, y0 + int(26 * S)), (90, 96, 104), -1)
    # placa pequeña a la derecha
    cv2.rectangle(img, (int(OX + 960 * S), Y(880)), (int(OX + 1040 * S), Y(1380)), (60, 62, 66), -1)
    # banqueta y pista
    cv2.rectangle(img, (0, GROUND), (W, GROUND + int(70 * S)), (70, 92, 110), -1)
    cv2.rectangle(img, (0, GROUND + int(70 * S)), (W, H), (78, 62, 18), -1)
    for k in range(7):
        y = GROUND + int((140 + k * 95) * S)
        cv2.line(img, (0, y + int(60 * S)), (W, y - int(40 * S)), (150, 140, 120), max(1, int(3 * S)), cv2.LINE_AA)
    # sombra de la cornisa arriba
    img[: int(60 * S)] *= 0.55
    return np.clip(img, 0, 255)

BG = fondo()

# ---------- figura articulada ----------
L = dict(thigh=105, shin=100, foot=34, torso=150, upper=84, fore=80, head=31)
FIG = 1.4                             # tamaño de la figura
L = {k: v * S * FIG for k, v in L.items()}
CLOTH = (34, 30, 28); PANTS = (20, 18, 18); SKIN = (70, 92, 122); CAP = (28, 26, 26)

def seg(p, ang, length):
    """ángulo en grados desde la vertical hacia abajo; + = hacia adelante."""
    r = math.radians(ang)
    return (p[0] + math.sin(r) * length, p[1] + math.cos(r) * length)

def capsule(img, p, q, w, col):
    w = w * FIG
    cv2.line(img, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), col, max(1, int(w)), cv2.LINE_AA)

def draw_figure(img, x, pose, facing, col_override=None):
    """facing: -1 mira a la izquierda, +1 a la derecha."""
    f = facing
    hip = (x, GROUND - (L["thigh"] + L["shin"]) * pose.get("leg_ext", 0.985) - pose.get("bob", 0))
    lean = pose.get("lean", 0)
    neck = seg(hip, 180 - lean * f, L["torso"])
    def leg(th, kn):
        k = seg(hip, th * f, L["thigh"]); a = seg(k, (th - kn) * f, L["shin"])
        t = (a[0] + f * L["foot"], a[1]); return k, a, t
    def arm(sh, el):
        sp = (neck[0], neck[1] + 10 * S * FIG)
        e = seg(sp, (sh + lean) * f, L["upper"]); h = seg(e, (sh + el + lean) * f, L["fore"])
        return sp, e, h
    c = lambda col: col if col_override is None else col_override
    # brazo y pierna de atrás (más oscuros)
    back = tuple(int(v * 0.75) for v in CLOTH)
    k, an, t = leg(pose["thR"], pose["knR"])
    capsule(img, hip, k, 34 * S, c(tuple(int(v * .7) for v in PANTS))); capsule(img, k, an, 30 * S, c(PANTS)); capsule(img, an, t, 18 * S, c((15, 15, 15)))
    sp, e, h = arm(pose["shR"], pose["elR"])
    capsule(img, sp, e, 26 * S, c(back)); capsule(img, e, h, 22 * S, c(back)); cv2.circle(img, (int(h[0]), int(h[1])), int(11 * S * FIG), c(SKIN), -1, cv2.LINE_AA)
    # torso
    capsule(img, hip, neck, 74 * S, c(CLOTH))
    # mochila
    bp = seg(hip, 180 - lean * f, L["torso"] * 0.55)
    cv2.ellipse(img, (int(bp[0] - f * 40 * S * FIG), int(bp[1])), (int(26 * S * FIG), int(52 * S * FIG)), -lean * f, 0, 360, c((22, 22, 24)), -1, cv2.LINE_AA)
    # cabeza + gorra
    hc = seg(neck, 180 - (lean + pose.get("head", 0)) * f, L["head"] + 12 * S * FIG)
    cv2.circle(img, (int(hc[0]), int(hc[1])), int(L["head"]), c(SKIN), -1, cv2.LINE_AA)
    cv2.ellipse(img, (int(hc[0] - f * 4 * S * FIG), int(hc[1] - 10 * S * FIG)), (int(33 * S * FIG), int(22 * S * FIG)), 0, 180, 360, c(CAP), -1, cv2.LINE_AA)
    capsule(img, (hc[0], hc[1] - 10 * S * FIG), (hc[0] + f * 44 * S * FIG, hc[1] - 8 * S * FIG), 8 * S, c(CAP))
    # pierna y brazo de adelante
    k, an, t = leg(pose["thL"], pose["knL"])
    capsule(img, hip, k, 36 * S, c(PANTS)); capsule(img, k, an, 31 * S, c(PANTS)); capsule(img, an, t, 18 * S, c((12, 12, 12)))
    sp, e, h = arm(pose["shL"], pose["elL"])
    capsule(img, sp, e, 28 * S, c(CLOTH)); capsule(img, e, h, 24 * S, c(CLOTH)); cv2.circle(img, (int(h[0]), int(h[1])), int(12 * S * FIG), c(SKIN), -1, cv2.LINE_AA)

def walk_pose(ph, amp=24, lean=4):
    s = math.sin(ph)
    return dict(thL=amp * s, knL=max(0, 45 * math.sin(ph + 1.9)), thR=-amp * s, knR=max(0, 45 * math.sin(ph + 1.9 + math.pi)),
                shL=-0.9 * amp * s, elL=-18, shR=0.9 * amp * s, elR=-18, lean=lean, bob=5 * S * abs(math.cos(ph)))

def idle_pose(t, head=0, lean=0):
    b = 1.5 * math.sin(t * 2.2)
    return dict(thL=3, knL=4, thR=-3, knR=4, shL=4 + b, elL=-10, shR=-4 - b, elR=-10, lean=lean, head=head, bob=0)

def mix(p, q, k):
    return {key: p.get(key, 0) * (1 - k) + q.get(key, 0) * k for key in set(p) | set(q)}

def ease(u):
    u = min(max(u, 0), 1); return u * u * (3 - 2 * u)

# ---------- guion de acciones (segundos) ----------
def estado(t):
    """devuelve x, pose, facing."""
    sp = 200 * S                       # px/s caminata normal
    if t < 0.95:                       # entra con pasos chiquitos
        x = 1060 * S - 150 * S * t
        return x, walk_pose(t * 2 * math.pi * 1.6, amp=13), -1
    x1 = 1060 * S - 150 * S * 0.95
    if t < 1.75:                       # se detiene y mira atrás (duda)
        u = t - 0.95
        head = 35 * math.sin(min(u / 0.8, 1) * math.pi * 2)
        fac = +1 if 0.25 < u < 0.55 else -1
        return x1, idle_pose(t, head=head if fac < 0 else 0), fac
    if t < 2.5:                        # un paso hacia atrás, encogido (miedo)
        u = ease((t - 1.75) / 0.5)
        x = x1 + 55 * S * u
        p = mix(idle_pose(t), dict(thL=-12, knL=10, thR=8, knR=6, shL=30, elL=-110, shR=25, elR=-110, lean=-8, bob=10 * S), min(u * 1.4, 1))
        return x, p, -1
    x2 = x1 + 55 * S
    if t < 3.35:                       # tropieza (torpe)
        u = (t - 2.5) / 0.85
        x = x2 - 120 * S * ease(u)
        w = walk_pose(t * 2 * math.pi * 1.8, amp=22)
        trip = math.sin(min(u / 0.7, 1) * math.pi)
        fl = dict(thL=-25, knL=60, thR=35, knR=5, shL=-150, elL=-30, shR=150, elR=-30, lean=32, bob=-8 * S)
        return x, mix(w, fl, 0.85 * trip), -1
    x3 = x2 - 120 * S
    if t < 4.2:                        # camina lento
        u = t - 3.35
        return x3 - 55 * S * u, walk_pose(u * 2 * math.pi * 0.75, amp=12, lean=2), -1
    x4 = x3 - 55 * S * 0.85
    if t < 4.82:                       # quieto (el hueco antes del remate)
        return x4, idle_pose(t), -1
    # remate: se va decidido hacia la puerta y se queda frente a ella
    u = t - 4.82
    dist = x4 - 300 * S
    tt = dist / sp
    if u < tt:
        return x4 - sp * u, walk_pose(u * 2 * math.pi * 1.25, amp=27, lean=6), -1
    return 300 * S, idle_pose(t), -1

# ---------- render ----------
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", a.salida]
pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
N = int(round(a.dur * FPS))
for i in range(N):
    t = i / FPS
    x, pose, fac = estado(t)
    x += OX
    fr = BG.copy()
    # sombra dura del sol sobre el muro (desplazada a la derecha y arriba)
    sh = np.zeros((H, W), np.uint8)
    tmp = np.zeros((H, W, 3), np.uint8)
    draw_figure(tmp, x, pose, fac, col_override=(255, 255, 255))
    M = np.float32([[1, -0.35, 0.35 * GROUND + 22 * S], [0, 1, -6 * S]])
    sh = cv2.warpAffine(tmp[..., 0], M, (W, H))
    sh[GROUND:] = 0
    sh = cv2.GaussianBlur(sh, (0, 0), 2.5 * S).astype(np.float32) / 255
    fr *= (1 - 0.42 * sh)[..., None]
    fr8 = fr.astype(np.uint8)
    draw_figure(fr8, x, pose, fac)
    pr.stdin.write(fr8.tobytes())
pr.stdin.close(); pr.wait()
print("ok", a.salida, N, "cuadros")
