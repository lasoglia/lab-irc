"""I segni: oggetti del culto, della Bibbia, di Roma antica e della vita civile. Nessun volto, nessuna scritta."""
from math import cos, sin, pi, hypot
from _forme import *

# ---------- piccoli attrezzi del banco ----------
def fiamma(x, y, h, w, f="l", g="r", k=.52):
    """fiamma con la base in (x, y): fuori f, dentro g (g vuoto = un colore solo)"""
    def una(h, w, y, c):
        a = lambda u, v: f"{x + u * w:.1f} {y - v * h:.1f}"
        return P(f"M{a(0, 0)} C{a(-.60, 0)} {a(-.62, .40)} {a(-.22, .66)} C{a(-.04, .78)} {a(-.04, .88)} {a(.04, 1)} C{a(.30, .82)} {a(.64, .52)} {a(.50, .22)} C{a(.42, .06)} {a(.24, 0)} {a(0, 0)} Z", c)
    return [una(h, w, y, f)] + ([una(h * k, w * k, y - h * .07, g)] if g else [])
def _bez1(q, t):
    a, b, c, d = q; u = 1 - t
    return (u**3 * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t**3 * d[0], u**3 * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t**3 * d[1],
            u * u * (b[0] - a[0]) + 2 * u * t * (c[0] - b[0]) + t * t * (d[0] - c[0]), u * u * (b[1] - a[1]) + 2 * u * t * (c[1] - b[1]) + t * t * (d[1] - c[1]))
def _tra(w, t):
    for (a, x), (b, y) in zip(w, w[1:]):
        if t <= b: return x + (y - x) * (t - a) / (b - a)
    return w[-1][1]
def bez(pts, n=22):
    """i punti lungo cubiche concatenate (3k+1 punti di controllo)"""
    T = (len(pts) - 1) // 3; return [_bez1(pts[3 * i:3 * i + 4], j / n)[:2] for i in range(T) for j in range(n + (i == T - 1))]
def nastro(pts, w, f, t0=0, t1=1, n=44):
    """striscia che cambia spessore lungo la curva; w = [(t, spessore), …]; t0-t1 = solo un tratto"""
    T, A, B = (len(pts) - 1) // 3, [], []
    for j in range(n + 1):
        t = t0 + (t1 - t0) * j / n; i = min(int(t * T), T - 1); x, y, dx, dy = _bez1(pts[3 * i:3 * i + 4], t * T - i); q = hypot(dx, dy) or 1; s = _tra(w, t) / 2
        A.append((x - dy / q * s, y + dx / q * s)); B.append((x + dy / q * s, y - dx / q * s))
    return P("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in A + B[::-1]) + "Z", f)
def foglia(x, y, l, w, a, f):
    """mandorla che parte da (x, y) verso l'angolo a (gradi, 0 = destra, senso orario)"""
    c, s = cos(a * pi / 180), sin(a * pi / 180); q = lambda u, v: f"{x + u * c - v * s:.1f} {y + u * s + v * c:.1f}"
    return P(f"M{q(0, 0)} C{q(l * .25, -w * .62)} {q(l * .68, -w * .58)} {q(l, 0)} C{q(l * .68, w * .58)} {q(l * .25, w * .62)} {q(0, 0)} Z", f)
def asta(x0, y0, x1, y1, w0, w1, f):
    """barra dritta che si allarga da w0 a w1"""
    q = hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / q, (x1 - x0) / q
    return P(f"M{x0 + nx * w0 / 2:.2f} {y0 + ny * w0 / 2:.2f} L{x1 + nx * w1 / 2:.2f} {y1 + ny * w1 / 2:.2f} L{x1 - nx * w1 / 2:.2f} {y1 - ny * w1 / 2:.2f} L{x0 - nx * w0 / 2:.2f} {y0 - ny * w0 / 2:.2f} Z", f)
def giro(cx, cy, r, f, w): return S(f"M{cx - r} {cy} a{r} {r} 0 1 1 {2 * r} 0 a{r} {r} 0 1 1 {-2 * r} 0 Z", f, w)
def goccia(x, y, h, w, f):
    """goccia con la punta in (x, y)"""
    return P(f"M{x} {y} C{x + w * .12:.1f} {y + h * .30:.1f} {x + w * .5:.1f} {y + h * .46:.1f} {x + w * .5:.1f} {y + h - w * .5:.1f} A{w / 2} {w / 2} 0 0 1 {x - w * .5:.1f} {y + h - w * .5:.1f} C{x - w * .5:.1f} {y + h * .46:.1f} {x - w * .12:.1f} {y + h * .30:.1f} {x} {y} Z", f)
def poli(pts, giri=0, dx=0, dy=0):
    """punti [(x, y)] girati di tanti gradi attorno a (0, 0) e spostati"""
    c, s = cos(giri * pi / 180), sin(giri * pi / 180); return [(x * c - y * s + dx, x * s + y * c + dy) for x, y in pts]
def sotto(pts, y0):
    """la parte del poligono sotto la quota y0: serve per i liquidi, che restano in piano"""
    o = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        if y1 >= y0: o.append((x1, y1))
        if (y1 >= y0) != (y2 >= y0): o.append((x1 + (x2 - x1) * (y0 - y1) / (y2 - y1), y0))
    return o
def T(pts, f): return P("M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + "Z", f)
def nel_tondo(pts, r, n=72):
    """taglia un poligono con un cerchio di raggio r al centro del quadrato"""
    for k in range(n):
        a = 2 * pi * k / n; cx, cy = cos(a), sin(a); d = lambda p: (p[0] - 50) * cx + (p[1] - 50) * cy - r; o = []
        for p, q in zip(pts, pts[1:] + pts[:1]):
            if d(p) <= 0: o.append(p)
            if (d(p) <= 0) != (d(q) <= 0): t = d(p) / (d(p) - d(q)); o.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        pts = o
    return pts
def smussa(pts, r, n=5):
    """arrotonda gli angoli di un poligono"""
    o = []
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]; u = lambda q: (p[0] + (q[0] - p[0]) * min(.5, r / hypot(q[0] - p[0], q[1] - p[1])), p[1] + (q[1] - p[1]) * min(.5, r / hypot(q[0] - p[0], q[1] - p[1]))); A, B = u(a), u(b)
        o += [((1 - t) ** 2 * A[0] + 2 * t * (1 - t) * p[0] + t * t * B[0], (1 - t) ** 2 * A[1] + 2 * t * (1 - t) * p[1] + t * t * B[1]) for t in [k / n for k in range(n + 1)]]
    return o
def spirale(cx, cy, r0, r1, a0, a1, n=60):
    """solo il tracciato: dal raggio r0 all'angolo a0 fino a r1 in a1 (gradi)"""
    return "M" + "L".join(f"{cx + (r0 + (r1 - r0) * i / n) * cos((a0 + (a1 - a0) * i / n) * pi / 180):.2f} {cy + (r0 + (r1 - r0) * i / n) * sin((a0 + (a1 - a0) * i / n) * pi / 180):.2f}" for i in range(n + 1))
FILO = 1.1   # una linea sottile come il filo d'oro dei contorni: per le pieghe e i dettagli

FIGURE = {}

# ---------- la menorah: sette bracci, sette luci ----------
FIGURE["menorah"] = ("Menorah", [S(arco(50, 38, r, 0, 180), "o", 4.8) for r in (11.7, 23.4, 35.1)] + [S("M50 38 V78", "o", 6)]
    + [P("M38 81 Q50 71 62 81 L65 86 H35 Z", "o"), R(29, 84.5, 42, 6, "a", 1.5)] + [C(50, y, 2.6, "r") for y in (50.4, 61.6, 73)]
    + [x for k in (-35.1, -23.4, -11.7, 0, 11.7, 23.4, 35.1) for x in [P(f"M{50 + k - 4.6:.1f} 32 H{50 + k + 4.6:.1f} L{50 + k + 2.7:.1f} 39 H{50 + k - 2.7:.1f} Z", "b")] + fiamma(50 + k, 31.5, 15.5, 8.6, "l", "")])

# ---------- pane azzimo e coppa di vino ----------
def _sfoglia(x, y, r, f, k=0):
    """tondo tirato a mano, appena storto"""
    return T([(x + q * cos(t), y + q * sin(t)) for t in [i * pi / 45 for i in range(90)] for q in [r * (1 + .017 * sin(3 * t + 1 + k) + .015 * sin(5 * t + .6 + k) + .009 * sin(8 * t + 2 * k))]], f)
FIGURE["pane-azzimo"] = ("Pane azzimo e coppa di vino", [_sfoglia(41, 42, 30.6, "s"), _sfoglia(41, 42, 26.6, "b", .4)]
    + [C(41 + 9.2 * i, 42 + 9.2 * j, 1.8, "m") for i in range(-2, 3) for j in range(-2, 3) if hypot(i, j) < 2.6 and not (i >= 1 and j >= 1)]
    + [P("M50 47 Q49 68 67 70 Q85 68 84 47 Z", "o"), E(67, 47, 17, 5.4, "r"), P("M50.8 55 Q67 61.5 83.2 55 L81.4 61.4 Q67 68 52.6 61.4 Z", "a"), R(63.6, 68, 6.8, 12, "o"), C(67, 74, 5, "o"), P("M53 88 Q54 79 67 78 Q80 79 81 88 Z", "o")])

# ---------- pane spezzato ----------
_sx = [P("M43 24 C24 21 7 33 7 51.5 C7 70 23 80.5 43 78 Z", "m"), P("M43 24 C28 23 12.5 34 12.5 50 C12.5 65 26 75 43 73.5 Z", "g"), P("M42 23 Q47.5 26 46 32.5 Q52 37 48 44 Q54 50 48.5 56.5 Q53 63 47.5 69 Q49 75.5 42 79 C36 71.5 33 62.5 33 51 C33 39.5 35.5 30 42 23 Z", "b"), S("M27 35 Q23 45 25 57 M18.5 40 Q15.8 48 17 56", "b", 3.8)]
_dx = [P("M57 24 C76 21 93 33 93 51.5 C93 70 77 80.5 57 78 Z", "m"), P("M57 24 C72 23 87.5 34 87.5 50 C87.5 65 74 75 57 73.5 Z", "g"), P("M58 23 Q52 28 54.5 33.5 Q49 38.5 53 45 Q47 51 52.5 57.5 Q48 64 53.5 70 Q52 76 58 79 C64 71.5 67 62.5 67 51 C67 39.5 64.5 30 58 23 Z", "b"), S("M73 35 Q77 45 75 57 M81.5 40 Q84.2 48 83 56", "b", 3.8)]
FIGURE["pane-spezzato"] = ("Pane spezzato", [sposta(gira("".join(_sx), -14, 45, 78) + gira("".join(_dx), 14, 55, 78), 4.5, 3, .91), C(50, 80, 2.7, "b"), C(43, 85, 2.3, "b"), C(57.5, 85.5, 2.3, "b")])

# ---------- calice e pane ----------
FIGURE["calice-pane"] = ("Calice e pane", [S(" ".join(f"M{50 + 19.5 * cos(a * pi / 180):.1f} {31 + 19.5 * sin(a * pi / 180):.1f} L{50 + 25 * cos(a * pi / 180):.1f} {31 + 25 * sin(a * pi / 180):.1f}" for a in (-174, -146, -118, -90, -62, -34, -6)), "l", 3.8)]
    + [C(50, 31, 15.2, "b"), S("M50 22.5 V39.5 M41.5 31 H58.5", "r", 4.2)]
    + [P("M27 44 H73 Q73 65 50 67 Q27 65 27 44 Z", "o"), P("M32.5 51 H67.5 Q64.5 62.5 50 63.5 Q35.5 62.5 32.5 51 Z", "r"), R(46.4, 66, 7.2, 14, "o"), E(50, 72.8, 8, 5, "a"), P("M29 91 Q30 81.5 50 79.5 Q70 81.5 71 91 Z", "o")])

# ---------- ampolla dell'olio ----------
def _ampolla():
    v = bez([(-4.6, -40), (-4.6, -35), (-4.6, -33), (-4.6, -30), (-4.6, -20), (-23, -20), (-23, 1), (-23, 14), (-13, 23), (0, 23), (13, 23), (23, 14), (23, 1), (23, -20), (4.6, -20), (4.6, -30), (4.6, -33), (4.6, -35), (4.6, -40)])
    g, x, y = 122, 38, 39; q = lambda l: T(poli(l, g, x, y), "o"); v = poli(v, g, x, y)
    return [S("M50 24 C66 14 80 30 63 46", "o", 4.8), q([(-10, 21), (10, 21), (12, 27), (-12, 27)]), T(v, "b"), T(sotto(v, 38), "g"), q([(-6.4, -27), (6.4, -27), (6.4, -31.5), (-6.4, -31.5)]), q([(-6, -38), (6, -38), (9.5, -44), (-9.5, -44)]),
        S("M25 29 Q29 23 36 21.5", "o", 2.6), goccia(79, 66, 19, 12.5, "l"),
        S("M22 78 Q38 80 54 72", "v", 3.4), foglia(31, 78, 15, 7, 58, "v"), foglia(40, 77, 15, 7, 52, "v"), foglia(34, 78, 14, 7, -52, "v"), C(53, 80, 4, "u")]
FIGURE["ampolla-olio"] = ("Ampolla dell'olio", _ampolla())

# ---------- candela sul piattino ----------
FIGURE["candela"] = ("Candela accesa", [giro(80, 72, 6.6, "o", 4.6)] + fiamma(47, 35, 26, 16.5) + [P("M36 41 Q41 35 47 37 Q54 35 58 41 V74 H36 Z", "b"), S("M37 45 Q39.5 52 42.4 45.6 Q45 42 47 47 V55 Q49.5 59.5 52 54.5 V46.4 Q54.4 42 57 45", "o", FILO), P("M15 70 H79 Q77 83 60 84 H34 Q17 83 15 70 Z", "o"), P("M34 84 H60 L63 90 H31 Z", "a")])

# ---------- cero pasquale ----------
FIGURE["cero-pasquale"] = ("Cero pasquale", fiamma(50, 28, 20, 14) + [P("M34.5 31 Q42 25 50 27.5 Q58 25 65.5 31 V84 H34.5 Z", "b"), P("M46.8 34.5 H53.2 V42.5 H60.4 V48.6 H53.2 V61 H46.8 V48.6 H39.6 V42.5 H46.8 Z", "r"), R(32.5, 65.5, 35, 10, "o", 1.5), C(50, 70.5, 3.2, "r"), C(40.5, 70.5, 2.7, "a"), C(59.5, 70.5, 2.7, "a"),
    P("M24 81 H76 Q74 91 58 91 H42 Q26 91 24 81 Z", "o")])

# ---------- croce d'oro con raggi ----------
FIGURE["croce"] = ("Croce d'oro", [asta(50 + 12 * cos(a * pi / 180), 37 + 12 * sin(a * pi / 180), 50 + r * cos(a * pi / 180), 37 + r * sin(a * pi / 180), 5.6, 1.4, "l") for b in (45, 135, 225, 315) for a, r in ((b - 21, 28), (b, 35), (b + 21, 28))]
    + [P("M45.4 32.4 L42 9 H58 L54.6 32.4 L83 29 V45 L54.6 41.6 L59 91 H41 L45.4 41.6 L17 45 V29 Z", "o"), C(50, 37, 9.6, "o"), C(50, 37, 5.6, "r")])

# ---------- croce con il telo ----------
FIGURE["croce-telo"] = ("Croce con il telo", [P("M24 88 Q36 77 50 77 Q64 77 76 88 Q50 94 24 88 Z", "v"), R(44.4, 9, 11.2, 74, "m"), R(13, 25, 74, 11.2, "m"),
    P("M17 22.5 H35 C36 40 42 49 50 49 C58 49 64 40 65 22.5 H83 C81 38 85 52 82 67 Q76 62 69 68 C71 60 70 53 69 47 C64 62 58 67 50 67 C42 67 36 62 31 47 C30 58 33 66 31 76 Q24 70 16 75 C19 58 15 38 17 22.5 Z", "b"),
    S("M23 27 C22 44 25 56 22 70 M28.5 27 C28 44 30 54 27 69 M77 27 C78 40 79 50 77 62 M71.5 27 C71.5 40 74 50 73 63 M32.5 36 C37 54 43 58 50 58 C57 58 63 54 67.5 36", "o", FILO)])

# ---------- àncora ----------
FIGURE["ancora"] = ("Àncora", [S(arco(50, 48, 36, 22, 158), "b", 8.4), P("M91 60 L85 43 L71 57 Z", "b"), P("M9 60 L15 43 L29 57 Z", "b"), R(45.8, 24, 8.4, 62, "b"), R(27, 27.5, 46, 7.4, "o", 3.7), C(27, 31.2, 5.2, "o"), C(73, 31.2, 5.2, "o"), giro(50, 16.5, 6.6, "o", 5),
    R(43.4, 42, 13.2, 4.6, "o", 2), C(50, 84, 6.8, "o"), C(50, 84, 3.8, "r")])

# ---------- chi-rho ----------
FIGURE["chi-rho"] = ("Chi-Rho", [C(50, 50, 43, "o"), C(50, 50, 37.5, "a"), asta(50, 60, 25.5, 38, 4.6, 8.4, "o"), asta(50, 60, 74.5, 38, 4.6, 8.4, "o"), asta(50, 60, 31, 79, 4.6, 8.4, "o"), asta(50, 60, 69, 79, 4.6, 8.4, "o"), asta(50, 40, 50, 15.5, 5, 6, "o"), asta(50, 40, 50, 84.5, 5, 7.6, "o"), S("M50 18.8 H56 A10.6 10.6 0 0 1 56 40 H50", "o", 5.2)])

# ---------- corona ----------
FIGURE["corona"] = ("Corona", [P("M20 66 Q20 30 50 29 Q80 30 80 66 Z", "r"), P("M15 70 L9.5 38 L27 53 L30.5 27 L42.5 48 L50 20 L57.5 48 L69.5 27 L73 53 L90.5 38 L85 70 Q50 80 15 70 Z", "o"), P("M15 70 Q50 80 85 70 L83.5 80 Q50 90 16.5 80 Z", "b")]
    + [C(x, y, 4.3, "b") for x, y in ((10, 37), (30.5, 25.5), (50, 18.5), (69.5, 25.5), (90, 37))] + [C(50, 81.5, 4, "r"), C(33, 80.3, 3.4, "a"), C(67, 80.3, 3.4, "a"), C(50, 60, 5.6, "a"), C(30, 60, 4.2, "v"), C(70, 60, 4.2, "v")])

# ---------- corona di spine ----------
def _spine():
    R0, A, n = 28.5, 4.9, 6; q = lambda s, t: (R0 + s * A * sin(n * t)); xy = lambda s, t: f"{50 + q(s, t) * cos(t):.2f} {50 + q(s, t) * sin(t):.2f}"
    giri = lambda s, a, b, k: "M" + "L".join(xy(s, a + (b - a) * i / k) for i in range(k + 1)); o = []
    for i in range(12):
        t = (i + .5) * pi / 6; d = .20 if i % 2 else -.20; f = lambda r, a: f"{50 + r * cos(a):.1f} {50 + r * sin(a):.1f}"
        o.append(P(f"M{f(33, t - .085)} L{f(44.5, t + d)} L{f(33, t + .085)} Z", "o"))
        if i % 2 == 0: o.append(P(f"M{f(24, t - .12)} L{f(14.5, t + d * 1.2)} L{f(24, t + .12)} Z", "o"))
    o += [S(giri(-1, 0, 2 * pi, 240) + "Z", "s", 7), S(giri(1, 0, 2 * pi, 240) + "Z", "m", 7)]
    return o + [S(giri(-1, (k - .5) * pi / n, (k + .5) * pi / n, 20), "s", 7, False) for k in range(1, 12, 2)]
FIGURE["corona-spine"] = ("Corona di spine", _spine())

# ---------- mitra e pastorale ----------
FIGURE["mitra-pastorale"] = ("Mitra e pastorale", [P("M17 74 C7 60 5 51 9 43 C14 31 29 20 37.5 7 C46 20 61 31 66 43 C70 51 68 60 58 74 Z", "r"), P("M18 74 C11.5 61 10 53 14 46.5 C18 36 30.5 26 37.5 14.5 C44.5 26 57 36 61 46.5 C65 53 63.5 61 57 74 Z", "b"),
    S("M23 66 C19 57 18.5 52 22 46 C24 42 27 38 30 34.5 M52 66 C56 57 56.5 52 53 46 C51 42 48 38 45 34.5", "o", FILO), P("M33.5 21 L37.5 14.5 L41.5 21 V72 H33.5 Z", "o"), P("M37.5 39 L40.6 44.5 L37.5 50 L34.4 44.5 Z", "r"), P("M15.5 68 Q37.5 75 59.5 68 L59 80 Q37.5 87 16 80 Z", "o"), C(37.5, 78, 3.4, "a"), C(26, 76.8, 2.8, "r"), C(49, 76.8, 2.8, "r"),
    S("M79 87 V24", "o", 5.4), S(spirale(68, 24, 11, 3.2, 0, -415), "o", 4.6), C(79, 43, 4.8, "a")])

# ---------- due chiavi incrociate ----------
def _chiave(f): return "".join([P("M52 12 H68 V20 H61.5 V25.5 H68 V35 H52 Z", f), R(46.8, 11, 6.4, 60, f), C(50, 11, 4.4, f), R(43, 62.5, 14, 4.6, f, 1.5), giro(50, 79, 9.6, f, 6)])
FIGURE["chiavi"] = ("Due chiavi incrociate", [specchia(gira(_chiave("b"), 43, 50, 50)), gira(_chiave("o"), 43, 50, 50)])

# ---------- anello con sigillo ----------
def _spiga(x, y, k, f): return [S(f"M{x} {y + 10 * k:.1f} V{y - 3 * k:.1f}", f, 2.2 * k)] + [foglia(x, y + d * k, 7.6 * k, 4.6 * k, a, f) for d in (7.4, 1.6) for a in (-140, -40)] + [foglia(x, y - 2 * k, 8.4 * k, 5 * k, -90, f)]
FIGURE["anello-sigillo"] = ("Anello con sigillo", [P("M42 24 C62 24 72 40 72 56 C72 73 59 86 42 86 C25 86 12 73 12 56 C12 40 22 24 42 24 Z M42 38 C29 38 19 45 19 57.5 C19 70 29 80 42 80 C55 80 65 70 65 57.5 C65 45 55 38 42 38 Z", "o").replace("/>", ' fill-rule="evenodd"/>'), P("M20 36 L27 22 H57 L64 36 L55 41 H29 Z", "o"), E(42, 27, 18.5, 14.8, "o"), E(42, 27, 14, 10.4, "a")] + _spiga(42, 26.4, .86, "l")
    + [P("M71 54 C77 52 80 56 84 58 C89 61 88 66 89.5 71 C91 77 87 80 85 84 C82 89 77 88 72 90 C67 91.5 63 88 59 86 C54 83 55 78 53.5 73 C52 68 55 64 58 60 C61 56 66 56 71 54 Z", "r"), giro(71.5, 72, 12.6, "o", FILO)] + _spiga(71.5, 71.6, .95, "o"))

# ---------- shofar ----------
_corno = [(13, 37), (12, 84), (68, 106), (72, 47)]; _lar = [(0, 5), (.3, 10), (.6, 16), (.85, 23), (1, 31)]; _orlo = [(a, b + 1.8) for a, b in _lar]
FIGURE["shofar"] = ("Shofar che suona", [nastro(_corno, _lar, "s"), nastro(_corno, _orlo, "o", 0, .07), C(13, 36.5, 3.8, "o")] + [nastro(_corno, _lar, "m", a, a + .055) for a in (.20, .33, .46, .59)] + [nastro(_corno, _orlo, "o", .75, .82), E(72, 47, 15.8, 6, "o", 3), E(72, 47, 12.4, 3.6, "n", 3),
    S(arco(70, 50, 19, -134, -46), "l", 4.2), S(arco(70, 50, 28, -134, -46), "l", 4.2), S(arco(70, 50, 37, -126, -62), "l", 4.2)])

# ---------- arca sulle onde ----------
FIGURE["arca-onde"] = ("Arca sulle onde", [P("M20 32 L33 16 H67 L80 32 Z", "r"), R(26, 31, 48, 18, "s"), R(31.5, 36, 8, 7.5, "l"), R(60.5, 36, 8, 7.5, "l"), P("M45 48 V40 Q45 35 50 35 Q55 35 55 40 V48 Z", "n"),
    P("M12 50 H88 C86 66 78 76 66 77 H34 C22 76 14 66 12 50 Z", "m"), S("M15.5 60 H84.5", "o", FILO), R(9.5, 46.5, 81, 6, "o", 3),
    P("M11.5 69 Q18 61 25 68 T39 68 T53 68 T67 68 T81 68 Q86 64 88.5 69 A43 43 0 0 1 11.5 69 Z", "t"), P("M20 80 Q26 74 33 80 T47 80 T61 80 T75 80 L80 80 A43 43 0 0 1 20 80 Z", "a")])

# ---------- sandali e bastone ----------
def _sandalo(): return "".join([P("M30 20 C41 19 44.5 30 43.5 41 C42.5 50 39.5 54 40 62 C41 73 37 80 30 80 C23 80 19.5 73 20.5 62 C21 54 17.5 49 16.5 41 C15.5 30 19 21 30 20 Z", "m"), P("M30 24.5 C37.5 24 40.5 32 39.5 41 C38.5 49 35.8 54 36.2 62 C37 70 34.5 75.5 30 75.5 C25.5 75.5 23.5 70 24.2 62 C24.6 54 21.5 49 20.5 41 C19.5 32 22.5 25 30 24.5 Z", "s"),
    S("M17.5 48 Q26 41.5 30.5 32 Q34.5 41.5 43 48 M20.5 65 Q30 59 40 65", "r", 5)])
_legno = [(81, 86), (83, 70), (79, 54), (82, 34), (85, 13), (61, 4), (59.5, 19), (59, 24), (54, 25.5), (51, 21.5)]
FIGURE["sandali-bastone"] = ("Sandali e bastone", [sposta(_sandalo(), -4.6, 13.4, .92), sposta(specchia(_sandalo(), 30), 24.6, 10.4, .92), nastro(_legno, [(0, 5), (.4, 7.6), (.66, 7), (1, 3)], "m"), nastro(_legno, [(0, 6.4), (1, 6.4)], "o", 0, .05), nastro(_legno, [(0, 9), (1, 9)], "o", .27, .31)])

# ---------- cetra appesa ----------
FIGURE["cetra"] = ("Cetra appesa a un ramo", [foglia(x, y, 18, 7.4, a, "v") for x, y, a in ((14, 26, 84), (21, 20, 106), (30, 15.5, 66), (85.5, 20, 98), (78, 15.5, 72), (70, 12.5, 112))] + [nastro([(12, 28), (28, 11), (64, 7), (88, 21)], [(0, 2.6), (.08, 6.6), (.9, 5.4), (1, 1.6)], "m"), S("M50 12 V38", "o", 3.2), C(50, 12.5, 4.4, "o"),
    S("M36 74 C18 64 19 51 27 44 C33 38 33 33 27 29 M64 74 C82 64 81 51 73 44 C67 38 67 33 73 29", "o", 6), P("M29 70 Q50 60 71 70 C72 83 62 91 50 91 C38 91 28 83 29 70 Z", "r"), S("M41.5 42 V81 M47.2 42 V81 M52.8 42 V81 M58.5 42 V81", "o", 1.5), R(24, 38, 52, 5.8, "o", 2.9), R(37, 79, 26, 4.6, "o", 2.3)])

# ---------- braciere romano ----------
FIGURE["altare-incenso"] = ("Braciere con incenso", [nastro([(37, 42), (28, 37), (43, 32), (34, 26), (28, 21.5), (34, 18), (32, 13)], [(0, 5.4), (.5, 4.8), (1, 1.6)], "p"), nastro([(64, 42), (73, 37), (57, 32), (66, 25), (72, 20.5), (65, 17), (67, 12)], [(0, 5.4), (.5, 4.8), (1, 1.6)], "p"), nastro([(50, 40), (37, 34), (62, 28), (49, 19), (41, 13), (53, 10), (50, 4.5)], [(0, 6.6), (.5, 5.8), (1, 1.6)], "b"),
    P("M26 47 Q28 36 37 40 Q43 32 50 37 Q57 32 63 40 Q72 36 74 47 Z", "r"), C(38, 45, 2.8, "l"), C(50, 42, 2.8, "l"), C(62, 45, 2.8, "l"), P("M22 50 H78 Q74 66 50 67 Q26 66 22 50 Z", "o"), R(18, 46, 64, 6.4, "o", 3.2), P("M40 66 H60 L58 79 H42 Z", "b"), R(34, 78, 32, 5, "o", 1), R(28, 83, 44, 6.6, "p", 1), P("M23.4 54.4 H76.6 Q75.4 58 72 60.6 H28 Q24.6 58 23.4 54.4 Z", "a"),
    C(81, 21, 2.9, "l"), C(84, 30, 2.9, "l"), C(80, 38.5, 2.9, "l")])

# ---------- fonte battesimale ----------
FIGURE["fonte-battesimo"] = ("Fonte battesimale", [goccia(50, 7, 18, 11, "t"), goccia(33, 13, 15, 9.5, "t"), goccia(67, 13, 15, 9.5, "t"), P("M13 43 Q16 63 40 69 H60 Q84 63 87 43 Z", "b"), S("M32 49 L41 69 M68 49 L59 69", "o", 3), E(50, 42, 37, 10, "p"), E(50, 42, 31, 6.8, "t"), S("M34 42 Q42 38.6 50 42 T66 42", "b", 2.6),
    P("M42 69 H58 L56 80 H44 Z", "p"), P("M28 90 L34 79.5 H66 L72 90 Z", "b"), P("M48 53.5 H52 V56.5 H55 V60 H52 V66 H48 V60 H45 V56.5 H48 Z", "r")])

# ---------- icona ----------
_anta = P("M31.5 86 V33 Q19 31 11.5 45 V82 Z", "m") + P("M27.5 79.5 V38.5 Q20.5 38 15.8 47.5 V77 Z", "a") + stella(21.6, 60, 5.2, "l", 8, .42) + C(21.6, 48.5, 1.9, "l") + C(21.6, 71.5, 1.9, "l")
FIGURE["icona"] = ("Un trittico con la croce", [_anta, specchia(_anta), P("M31.5 88 V37 Q31.5 10 50 10 Q68.5 10 68.5 37 V88 Z", "m"), P("M36.5 82 V38 Q36.5 15.5 50 15.5 Q63.5 15.5 63.5 38 V82 Z", "o"), P("M46.6 32 H53.4 V43 H60 V49.8 H53.4 V74 H46.6 V49.8 H40 V43 H46.6 Z", "r"), R(29, 87, 42, 5.5, "o", 1.5)])

# ---------- saio con cordone ----------
def _nodo(y): return R(52.2, y - 3.5, 10, 7, "b", 3.2) + S(f"M53 {y} H61.4", "o", .6)
FIGURE["saio"] = ("Saio con cordone a tre nodi", [P("M39 29 L10 41 L15 58 L34.5 52 L27 87 Q50 92.5 73 87 L65.5 52 L85 58 L90 41 L61 29 Q50 36 39 29 Z", "m"), P("M50 8 C39 10 35 22.5 37 33 Q50 45 63 33 C65 22.5 61 10 50 8 Z", "m"), S("M37 32.5 Q50 46 63 32.5", "o", 3), P("M50 14.5 C44 16.5 42 24.5 43.5 31 Q50 35 56.5 31 C58 24.5 56 16.5 50 14.5 Z", "n"),
    gira(R(34, 67, 10, 9.5, "s"), -8, 39, 72), S("M33.5 55 Q50 60 66.5 55", "b", 4.8), S("M57.2 57 V88", "b", 2.8), _nodo(65), _nodo(74.6), _nodo(84.2)])

# ---------- moneta antica ----------
FIGURE["moneta"] = ("Moneta antica", [P("M50 6.5 C64 6 78 12 86 25 C94 38 95 56 88 70 C80 85 66 93 51 93.5 C35 94 20 87 12 73 C4 59 5 40 13 27 C21 14 36 7 50 6.5 Z", "o"), C(50, 50, 38.5, "p")]
    + [C(50 + 33.4 * cos(i * pi / 13), 50 + 33.4 * sin(i * pi / 13), 2.4, "o") for i in range(26)]
    + [sposta(P("M58 76 C56 71 56 68 57 65 L64 65 C67 65 68 62 67 59 C67 57 68 56 67.5 54 L72 52 C70 48 67.5 45 67 42 C67 34 61 27 50 27 C37 27 30 36 31 47 C31.5 54 36 58 38 62 C39 67 37 72 33 76 Q46 82 58 76 Z", "b")
    + "".join(foglia(x, y, 10.5, 6, a, "v") for x, y, a in ((36, 52, -118), (35, 43, -80), (40, 36, -50), (48, 33, -22), (57, 34, 12))), 3, 2, .93)])

# ---------- sacchetto con monete ----------
def _soldo(x, y, r=8.6): return C(x, y, r, "o") + C(x, y, r - 1.5, "l") + giro(x, y, r - 4.3, "o", FILO)
FIGURE["sacchetto-monete"] = ("Sacchetto di monete", [E(49, 37, 22, 8, "n"), _soldo(50, 17), _soldo(37, 25), _soldo(62, 25), _soldo(50, 30), _soldo(35, 37), _soldo(64, 37),
    P("M25 36 Q48 53 73 36 Q71 43 65 48 C81 55 88 66 83 79 C78 90 21 90 16 79 C11 66 17 55 33 48 Q27 43 25 36 Z", "m"), S("M36 55 Q31 60 30 67 M49 58 V70 M62 55 Q65 58 66.5 62", "o", FILO), S("M32 48.5 Q49 56 66 48.5", "r", 4.8), _soldo(66, 74, 10), _soldo(80, 80, 8.6)])

# ---------- pile di monete ----------
def _pila(x, n, y=75, h=6, w=20.5):
    storto = lambda i: (0, .6, -.5, .3, -.4)[i % 5]; t = y - h * n; c = x + storto(n - 1)
    return [P(f"M{x + storto(i) - w / 2} {y - h * (i + 1)} V{y - h * i} A{w / 2} 3.6 0 0 0 {x + storto(i) + w / 2} {y - h * i} V{y - h * (i + 1)} Z", "o" if (n - i) % 2 else "l") for i in range(n)] + [E(c, t, w / 2, 3.7, "l"), S(f"M{c - 5.6} {t} a5.6 1.6 0 1 0 11.2 0 a5.6 1.6 0 1 0 -11.2 0", "o", .8)]
FIGURE["monete-pila"] = ("Pile di monete diseguali", [R(15.5, 73, 69, 7, "m", 1.5)] + _pila(26, 3) + _pila(50, 9) + _pila(74, 1))

# ---------- bilancia ----------
def _piatto(x, f): return [P(f"M{x - 9.5} 60 Q{x - 9} 49 {x} 49 Q{x + 9} 49 {x + 9.5} 60 Z", f), S(f"M{x} 33 L{x - 12.5} 60 M{x} 33 L{x + 12.5} 60", "o", 2.2), P(f"M{x - 15} 59 H{x + 15} Q{x + 12} 72 {x} 72 Q{x - 12} 72 {x - 15} 59 Z", "b")]
FIGURE["bilancia"] = ("Bilancia in equilibrio", _piatto(22, "r") + _piatto(78, "a") + [R(46.8, 22, 6.4, 58, "o"), P("M18 28 Q36 23 50 27 Q64 23 82 28 L82 34 Q66 30 50 35 Q34 30 18 34 Z", "o"), C(22, 31.5, 4, "o"), C(78, 31.5, 4, "o"), C(50, 31, 6.4, "o"), C(50, 31, 3.4, "r"), P("M45.5 24 Q50 8 54.5 24 Z", "o"), P("M31 89 Q33 79 50 78 Q67 79 69 89 Z", "o")])

# ---------- scudo ----------
FIGURE["scudo"] = ("Scudo", [P("M16 18 Q34 22 50 13 Q66 22 84 18 V46 C84 68 68 83 50 93 C32 83 16 68 16 46 Z", "o"), P("M22 24.6 Q37 26.5 50 20 V48 H22 Z", "a"), P("M78 24.6 Q63 26.5 50 20 V48 H78 Z", "b"), P("M22 48 H50 V86 C34 77 22 64 22 48 Z", "b"), P("M78 48 H50 V86 C66 77 78 64 78 48 Z", "a"), S("M50 20 V86 M22 48 H78", "o", 4.6, False), C(50, 48, 11.5, "o"), C(50, 48, 7, "r")])

# ---------- elmo romano ----------
FIGURE["elmo"] = ("Elmo romano", [P("M17 41 C14 18 33 7 53 7 C76 7 91 22 90 48 L79 49 C79 32 69 19 52 19 C38 19 28 27 27 41 Z", "r"), S("M22 36 L27.5 38 M23 25 L31 29 M33 14.5 L38 22 M48 8 L49 18 M64 9 L61 19.5 M77 17 L70.5 26 M86 30 L77 36 M89.5 43 L79 45", "o", FILO), S("M27 42 C28 27 38 19 52 19 C69 19 79 32 79 49", "o", 3.4),
    P("M24 57 C22 38 33 25.5 51 25.5 C69 25.5 79 38 79 57 Z", "p"), S("M24.5 47.5 H78.5", "o", FILO), P("M67 60 H79 C79 69 84 75 92 77 L88 83 C75 84 68 76 67 60 Z", "p"), P("M31 60 H62 C64 72 60 84 48 89.5 C43 87 40 82 39.5 77 C34 75 31 70 31 60 Z", "b"), S("M36.5 63 C37 68 39.5 71 44 72.5 C44 77 46 81 49.5 83.5 C56 79 58 72 57 63", "o", FILO), R(16, 53.5, 65, 7.6, "o", 3.5)])

# ---------- insegna romana ----------
FIGURE["stendardo"] = ("Insegna romana", [S("M50 14 V90", "o", 5), P("M23 32 H77 V69 H23 Z", "r"), S("M28 36.5 H72 V64.5 H28 Z", "o", FILO)] + [R(23 + 9.2 * i, 69, 8, 8, "l") for i in range(6)] + [R(23, 66.5, 54, 4, "o"), R(16, 28, 68, 6, "o", 3), C(16.5, 31, 4.6, "o"), C(83.5, 31, 4.6, "o"), foglia(50, 27, 19, 11, -90, "o")]
    + [foglia(50 + 10.2 * cos(a), 50.5 + 10.2 * sin(a), 8.6, 5, a * 180 / pi + (-62 if s > 0 else 62), "o") for s in (1, -1) for i in range(5) for a in [pi / 2 - s * (.30 + i * .52)]] + [C(50, 60.6, 2.5, "l")])

# ---------- catena spezzata ----------
def _spezzata():
    an = lambda u, a, h: f"M{u - a} {-h} H{u + a} A{h} {h} 0 0 1 {u + a} {h} H{u - a} A{h} {h} 0 0 1 {u - a} {-h} Z"; w = 6.6
    mezzo = "M-5 -13 L-12 -10.5 A10.5 10.5 0 0 0 -12 10.5 L-6 12.5"; m2 = "M5 -12.5 L12 -10.5 A10.5 10.5 0 0 1 12 10.5 L5.5 13.5"
    luci = " ".join(f"M{x0} {y0} L{x1} {y1}" for x0, y0, x1, y1 in ((0, -18, 0, -31), (-9, -20, -14, -30), (9, -20, 14, -30), (0, 18, 0, 31), (-9, 20, -14, 30), (9, 20, 14, 30)))
    p = [S(luci, "l", 4), S(an(-28.5, 5, 7.5), "b", w), S(an(28.5, 5, 7.5), "b", w), S(mezzo, "o", w + .4, False), S(m2, "o", w + .4, False), S("M-30 -7.5 H-19", "b", w, False), S("M19 7.5 H30", "b", w, False)]
    return [f'<g transform="translate(50 50) rotate(-34)">{"".join(p)}</g>']
FIGURE["catena-spezzata"] = ("Catena spezzata", _spezzata())

# ---------- lucchetto ----------
FIGURE["lucchetto"] = ("Lucchetto chiuso", [S("M32 48 V31 A18 18 0 0 1 68 31 V48", "b", 9), R(20, 44, 60, 43, "o", 9), R(26, 50, 48, 31, "a", 5), R(27, 40.5, 10, 6, "o"), R(63, 40.5, 10, 6, "o"), C(50, 65.5, 13.4, "o"), P("M50 56 A5.4 5.4 0 0 1 53 66 L55 75 H45 L47 66 A5.4 5.4 0 0 1 50 56 Z", "n")] + [C(x, y, 1.8, "o") for x in (31.5, 68.5) for y in (55.5, 75.5)])

# ---------- una chiave ----------
FIGURE["chiave"] = ("Chiave ornata", [gira("".join([R(46.2, 40, 7.6, 47, "o"), C(50, 87.5, 4.8, "o"), P("M52 64 H74 V71.5 H67 V76.5 H74 V86 H52 Z", "o"), R(41, 43.5, 18, 6, "o", 3), C(50, 7.6, 4.4, "b"), C(31.6, 26, 4.4, "b"), C(68.4, 26, 4.4, "b"), C(50, 26, 16, "o")] + [C(50 + dx, 26 + dy, 4.9, "r") for dx, dy in ((6, 0), (-6, 0), (0, 6), (0, -6))] + [C(50, 26, 3.4, "o")]), 45, 50, 48)])

# ---------- urna del voto ----------
FIGURE["urna-voto"] = ("Urna e scheda", [P("M27 41 H73 L81 52 H19 Z", "s"), P("M34 44.5 H66 L67.5 48.5 H32.5 Z", "n"), gira(R(36, 10, 28, 37, "b", 1) + S("M43.5 17.5 L56.5 30.5 M56.5 17.5 L43.5 30.5", "r", 4.2) + S("M42 38 H58", "o", 2.6), 5, 50, 47), P("M31.5 47.5 H68.5 L69.5 52 H30.5 Z", "s"),
    R(21, 51, 58, 36, "m", 1.5), R(17, 49.5, 66, 5.6, "o", 2), R(21, 55, 7, 32, "o"), R(72, 55, 7, 32, "o"), P("M50 60 L60 64 V71 Q60 79 50 83 Q40 79 40 71 V64 Z", "o"), C(50, 69, 3.2, "n"), R(48.4, 70, 3.2, 7, "n")])

# ---------- bandiera bianca ----------
FIGURE["bandiera-bianca"] = ("Bandiera bianca", [S("M27 86 V18", "m", 5.6), P("M29 19.5 C39 12.5 48 15 56 19.5 C65 24.5 74 25 83.5 20 C80 32 81 44 84.5 56.5 C74.5 62 65 61.5 56 56.5 C47.5 52 39 50.5 29 57 Z", "b"), P("M49.5 16.6 C52 17.4 54.5 18.6 56.8 19.9 C52 31 51.5 41 53 50.5 C48.5 40.5 47 29 49.5 16.6 Z", "p"), P("M66 60 C69 60.8 72.5 60.8 75.5 60.2 C71.5 50 71.5 40 75 30 C68.5 38.5 65 49 66 60 Z", "p"), C(27, 15.8, 4.9, "o"), R(22.8, 20.5, 8.4, 4, "o", 1.5), R(22.8, 51, 8.4, 4, "o", 1.5)])

# ---------- pietra d'inciampo ----------
def _selciato():
    sassi = [((2, 2), (31, 4), (30, 28.5), (2, 28)), ((34.5, 2), (64, 3), (66, 28), (33.5, 28.5)), ((68, 4), (98, 3), (97, 30), (69.5, 28.5)), ((1, 32), (29, 32), (28.5, 65.5), (1, 67)), ((71.5, 32), (99, 34), (98, 68), (71, 66.5)), ((2, 71), (30.5, 69.5), (29.5, 97), (3, 98)), ((34, 71.5), (67, 71), (65, 98), (33, 97)), ((70.5, 70.5), (98, 72), (97, 98), (69, 97))]
    return [T(nel_tondo(poli([(x - 50, y - 50) for x, y in smussa(list(q), 6)], -11, 50, 50), 43), "p") for q in sassi]
FIGURE["pietra-inciampo"] = ("Pietra d'inciampo", [C(50, 50, 44.5, "n")] + _selciato() + [gira(R(32, 32, 36, 36, "o", 2) + S("M39.5 40.5 H60.5 M39.5 47.5 H56.5 M39.5 54.5 H60.5 M39.5 61 H51", "m", 3, False), -11)])

# ---------- valigia ----------
FIGURE["valigia"] = ("Valigia di cartone", [S("M39 36 V29 Q39 23 45 23 H55 Q61 23 61 29 V36", "m", 6), R(14.5, 34, 71, 46, "s", 6), S("M15 48 H85", "o", FILO), R(27, 34, 9, 46, "m"), R(64, 34, 9, 46, "m")] + [P(d, "o") for d in ("M14.5 45 V40 A6 6 0 0 1 20.5 34 H25 Q24 43 14.5 45 Z", "M85.5 45 V40 A6 6 0 0 0 79.5 34 H75 Q76 43 85.5 45 Z", "M14.5 69 V74 A6 6 0 0 0 20.5 80 H25 Q24 71 14.5 69 Z", "M85.5 69 V74 A6 6 0 0 1 79.5 80 H75 Q76 71 85.5 69 Z")]
    + [x for k in (31.5, 68.5) for x in (R(k - 7, 54, 14, 11, "o", 2), R(k - 3.4, 57, 6.8, 5, "m"))] + [R(36, 32, 6, 5, "o", 1), R(58, 32, 6, 5, "o", 1)])

# ---------- ogni figura al suo posto: scala e spostamento perché stia centrata nel tondo, dentro il raggio di 45 ----------
POSTO = {
 "menorah": (.95, 2.4, 4.4), "pane-azzimo": (.975, 1, -1.8), "pane-spezzato": (1, 0, -2.6), "calice-pane": (.972, 1.4, 1.4), "ampolla-olio": (.973, .2, 2), "candela": (1, -2, -1.6), "cetra": (.945, 2.8, 3.2), "icona": (.965, 1.75, 1.75), "bandiera-bianca": (.985, -.4, .8), "corona": (.972, 1.4, 2.4),
 "mitra-pastorale": (.955, .3, 1), "chiavi": (1, 0, 1), "anello-sigillo": (1, -4.6, -1.8), "shofar": (.977, -2.7, 5), "sandali-bastone": (.94, 1.7, 1.6), "altare-incenso": (.985, .4, 1), "fonte-battesimo": (1, 0, -1), "sacchetto-monete": (.98, -2, -2),
 "scudo": (.985, .75, 2), "elmo": (.977, -4.6, 1.8), "chiave": (1, -.8, 1.4), "urna-voto": (1, 0, -2.2),
}
for _k, (_q, _x, _y) in POSTO.items(): FIGURE[_k] = (FIGURE[_k][0], [sposta("".join(FIGURE[_k][1]), _x, _y, _q)])
