"""Scienza, tecnica e vita di ogni giorno: cielo, strumenti, cose di scuola, di casa e di lavoro."""
from _forme import *
from math import sqrt, exp, log, atan2, hypot

# ---------- piccoli attrezzi del banco ----------
def _t(x): return f"{x:.2f}".rstrip("0").rstrip(".")
def _pt(cx, cy, r, a):
    """punto sul cerchio: 0 = in alto, gradi in senso orario"""
    a = a * pi / 180; return cx + r * sin(a), cy - r * cos(a)
def _xy(p): return f"{_t(p[0])} {_t(p[1])}"
def _poli(pts, f): return P("M" + "L".join(_xy(p) for p in pts) + "Z", f)
def _liscia(pts, chiusa=False):
    """tracciato morbido che passa per tutti i punti"""
    n = len(pts); g = (lambda i: pts[i % n]) if chiusa else (lambda i: pts[max(0, min(n - 1, i))]); d = "M" + _xy(pts[0])
    for i in range(n if chiusa else n - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += f"C{_t(b[0] + (c[0] - a[0]) / 6)} {_t(b[1] + (c[1] - a[1]) / 6)} {_t(c[0] - (e[0] - b[0]) / 6)} {_t(c[1] - (e[1] - b[1]) / 6)} {_xy(c)}"
    return d + ("Z" if chiusa else "")
def _nastro(pts, larg, f):
    """striscia morbida di larghezza variabile lungo i punti"""
    su, giu = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; q = hypot(dx, dy) or 1; w = larg[i] / 2
        su.append((x - dy / q * w, y + dx / q * w)); giu.append((x + dy / q * w, y - dx / q * w))
    return P(_liscia(su) + "L" + _liscia(giu[::-1])[1:] + "Z", f)
def _via(pts, k=14):
    """gli stessi punti, infittiti lungo una curva morbida"""
    out, n = [], len(pts); g = lambda i: pts[max(0, min(n - 1, i))]
    for i in range(n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        out += [tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in (0, 1)) for t in (j / k for j in range(k))]
    return out + [pts[-1]]
def _fascia(cx, cy, r, y0, y1, f):
    """una fascia orizzontale di un disco (y rispetto al centro)"""
    a, b = sqrt(max(0, r * r - y0 * y0)), sqrt(max(0, r * r - y1 * y1))
    return P(f"M{_t(cx - a)} {_t(cy + y0)} L{_t(cx + a)} {_t(cy + y0)} A{r} {r} 0 0 1 {_t(cx + b)} {_t(cy + y1)} L{_t(cx - b)} {_t(cy + y1)} A{r} {r} 0 0 1 {_t(cx - a)} {_t(cy + y0)} Z", f)
def _spicchio(cx, cy, r0, r1, a0, a1, f):
    """settore di corona: 0 = in alto, gradi in senso orario"""
    l = 1 if a1 - a0 > 180 else 0; p = [_xy(_pt(cx, cy, r, a)) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))]
    return P(f"M{p[0]} L{p[1]} A{r1} {r1} 0 {l} 1 {p[2]} L{p[3]} A{r0} {r0} 0 {l} 0 {p[0]} Z", f)
def _fase(cx, cy, r, k, f):
    """la parte in luce di un disco, dal lato sinistro: k = -1 niente, 0 metà, 1 pieno"""
    return P(f"M{_t(cx)} {_t(cy - r)} A{r} {r} 0 0 0 {_t(cx)} {_t(cy + r)} A{_t(max(.01, abs(k) * r))} {r} 0 0 {0 if k > 0 else 1} {_t(cx)} {_t(cy - r)} Z", f)
def _ruota(cx, cy, r, n, f, fase=0, h=6):
    """ingranaggio: r = raggio di contatto, fase = direzione di un dente (0 = in alto)"""
    p = 360 / n; r0, r1 = r - h / 2, r + h / 2; d = ""
    for i in range(n):
        a = fase + i * p; q = [_pt(cx, cy, r0, a - .31 * p), _pt(cx, cy, r1, a - .16 * p), _pt(cx, cy, r1, a + .16 * p), _pt(cx, cy, r0, a + .31 * p)]
        d += (f"A{_t(r0)} {_t(r0)} 0 0 1 " if d else "M") + _xy(q[0]) + "L" + _xy(q[1]) + f"A{_t(r1)} {_t(r1)} 0 0 1 " + _xy(q[2]) + "L" + _xy(q[3])
    return P(d + f"A{_t(r0)} {_t(r0)} 0 0 1 " + _xy(_pt(cx, cy, r0, fase - .31 * p)) + "Z", f)
def _raggio(cx, cy, r0, r1, a, w, f):
    """lingua di luce: larga w gradi alla base, a punta in fuori"""
    b, c, e = _pt(cx, cy, r0, a - w), _pt(cx, cy, r1, a), _pt(cx, cy, r0, a + w); m = r0 + (r1 - r0) * .42
    return P(f"M{_xy(b)} Q{_xy(_pt(cx, cy, m, a - w * .62))} {_xy(c)} Q{_xy(_pt(cx, cy, m, a + w * .62))} {_xy(e)} Z", f)

# ---------- il cielo ----------
def _spirale(a0, r0, r1, giri, w0, w1, f, sy=.74, rot=-24, n=26):
    pts, larg = [], []
    for i in range(n + 1):
        t = i / n; r = r0 * (r1 / r0) ** t; x, y = _pt(0, 0, r, a0 + 360 * giri * t); y *= sy; q = rot * pi / 180
        pts.append((50 + x * cos(q) - y * sin(q), 50 + x * sin(q) + y * cos(q))); larg.append((w0 + (w1 - w0) * t) * min(1, .35 + 3 * t) * (1 if t < .8 else max(.03, (1 - t) / .2)))
    return _nastro(pts, larg, f)
_osservatorio = [P("M19 57 A31 31 0 0 1 81 57 Z", "b"), S("M47 26.2 Q31 35 30 57", "o", 2.8),
    gira(P("M41.5 60 V27.2 A31 31 0 0 1 58.5 27.2 V60 Z", "n"), 36, 50, 57), gira(R(44.6, 11, 10.8, 46, "o") + R(44.6, 23, 10.8, 6.4, "r") + R(42, 4.6, 16, 7.4, "o", 2), 36, 50, 57),
    R(22, 57, 56, 20, "p")] + [P(f"M{x} 73.5 V67 A4.6 4.6 0 0 1 {x + 9.2} 67 V73.5 Z", "l") for x in (29.4, 45.4, 61.4)] + [
    S("M18.5 57.5 H81.5", "o", 4.8), R(17, 77, 66, 7.4, "b", 1), stella(21, 26, 8.5, "l"), stella(38.5, 11.5, 6.6, "l"), stella(12, 43, 5, "l", 6, .45)]
_giove = [gira("".join([_fascia(50, 50, 28, *b) for b in ((-27.99, -17, "s"), (-17, -9.5, "m"), (-9.5, 0, "b"), (0, 9, "g"), (9, 16.5, "b"), (16.5, 27.99, "s"))]) + E(61, 60, 7.4, 4.6, "r")
    + C(5.5, 50, 4, "b") + C(15.5, 50, 3.6, "l") + C(85, 50, 4.8, "l") + C(95.5, 50, 4, "b"), -22)]
_venere = [f'<g transform="rotate(-9 50 44)">{S("M50 17 A31 27.5 0 0 1 50 72 A31 27.5 0 0 1 50 17 Z", "o", 2.6)}</g>', stella(50, 41, 14, "o", 12, .62), C(50, 41, 7, "l"),
    C(46, 16, 9.6, "l"), C(80.6, 37, 12.6, "n"), gira(_fase(80.6, 37, 12.6, .5, "l"), 6, 80.6, 37), C(19, 49, 14.6, "n"), gira(_fase(19, 49, 14.6, 0, "l"), 172, 19, 49), C(54, 73, 20, "n"), gira(_fase(54, 73, 20, -.5, "l"), 84, 54, 73)]
def _pianeta(r, a, q, f): return C(*map(lambda v: round(v, 2), _pt(50, 50, r, a)), q, f)
_sx, _sy = _pt(50, 50, 38, 128)
_sistema = [C(50, 50, 46, "n")] + [S(arco(50, 50, r, 0, 359.9), "o", 1.8) for r in (18.5, 28, 38)] + [stella(50, 50, 13.5, "o", 12, .62), C(50, 50, 7.4, "l"),
    _pianeta(18.5, 60, 4.4, "b"), _pianeta(28, 205, 6, "t"), _pianeta(38, 318, 9, "g"), C(round(_sx, 2), round(_sy, 2), 7, "l"), gira(S(f"M{_t(_sx - 12)} {_t(_sy)} H{_t(_sx + 12)}", "b", 3.4), -24, _sx, _sy)]
def _fiamma(cx, cy, r0, r1, a, w, f, onda=2.6):
    """lingua di fuoco ondulata, come nei soli degli araldi"""
    pts, larg = [], []
    for i in range(13):
        t = i / 12; x, y = _pt(cx, cy, r0 + (r1 - r0) * t, a); q = onda * sin(2 * pi * t) * min(1, 1.6 * t); b = a * pi / 180; pts.append((x + q * cos(b), y + q * sin(b))); larg.append(w * (1 - t) ** .8 + .1)
    return _nastro(pts, larg, f)
_eclissi = [_fiamma(50, 50, 24, 43, 22.5 + i * 45, 11, "g", 2.8) for i in range(8)] + [_raggio(50, 50, 24, 48, i * 45, 15, "l") for i in range(8)] + [C(50, 50, 29.5, "b"), C(50, 50, 24.5, "n"), stella(67.6, 32.4, 14, "b", 4, .3)]
_galassia = [_spirale(98, 9, 40, .62, 6, 6, "t"), _spirale(278, 9, 40, .62, 6, 6, "t"), _spirale(0, 8, 48, .84, 12, 7, "b"), _spirale(180, 8, 48, .84, 12, 7, "b"), gira(E(50, 50, 14, 10.5, "l"), -24), stella(79, 19, 7, "l"), stella(21, 81, 7, "l"), C(26, 19, 3, "b"), C(74, 81, 3, "b")]
def _scintilla(a, r0, r1, q, coda, testa):
    """una scintilla che vola in fuori: coda sottile verso il centro, testa tonda"""
    x, y = _pt(50, 50, r1, a)
    return [P(f"M{_xy(_pt(50, 50, r0, a))} L{_xy((x + q * cos(a * pi / 180), y + q * sin(a * pi / 180)))} A{q} {q} 0 0 0 {_xy((x - q * cos(a * pi / 180), y - q * sin(a * pi / 180)))} Z", coda), C(round(x, 2), round(y, 2), q, testa)]
_origine = [x for i in range(14) for x in (_scintilla(i * 360 / 14, 12, 28, 3.8, "g", "l") if i % 2 else _scintilla(i * 360 / 14, 12, 40, 5.4, "l", "brtbrtr"[i // 2]))] + [stella(50, 50, 17, "o", 14, .68), C(50, 50, 9.4, "b")]

# ---------- gli strumenti ----------
_microscopio = [S("M54 28 Q83 34 81 58 Q80 72 68 80", "o", 8), R(20, 78, 60, 8, "m", 4), S("M60 65 H79", "o", 5), C(82.5, 49, 5.8, "r"), S("M43 71 V79", "o", 3.4), E(43, 72.5, 6.4, 3.6, "l", -24),
    R(36.6, 9, 13, 9, "n", 1.5), R(34, 16, 18.4, 6.4, "o", 1.6), R(35.6, 22, 15.2, 26, "b"), R(34, 31, 18.4, 5.4, "o"), R(34, 46, 18.4, 5.4, "o", 1.6), P("M37.6 51 H48.8 L46.2 59.6 H40.2 Z", "l"),
    R(22, 62.6, 42, 5.6, "p", 1), R(33, 59, 20.4, 3.9, "t")]
def _elica():
    L, A = 76, 16; T = L / 3; q = lambda v: -A * sin(pi * v / T)
    f = lambda s, a, b, n=20: _liscia([(50 + s * q(a + (b - a) * i / n), 50 + a + (b - a) * i / n) for i in range(n + 1)]); out = []
    for i, v in enumerate((-36.4, -31.2, -18.7, -12.67, -6.6, 6.6, 12.67, 18.7, 31.2, 36.4)):
        x = abs(q(v)); c, d = (("r", "l"), ("l", "v"))[i % 2]; out += [R(_t(50 - x), _t(50 + v - 2.2), _t(x), 4.4, c), R(50, _t(50 + v - 2.2), _t(x), 4.4, d)]
    out += [S(f(1, -L / 2, L / 2, 40), "b", 8.4), S(f(-1, -L / 2, L / 2, 40), "t", 8.4)] + [S(f(1, c - 4.8, c + 4.8, 6), "b", 8.4, False) for c in (-T, T)]
    return [gira("".join(out), 28)]
def _ammonite():
    cx, cy, fase, k, R0 = 47, 51, 92, .5, 41; b = log(1 / k) / 360; r = lambda a: R0 * exp(-b * a); p = lambda a, m=1: _pt(cx, cy, r(a) * m, fase - a)
    giro = lambda a, f: P(_liscia([p(a + i * 15) for i in range(25)]) + "L" + _xy(p(a + 360)) + "Z", f); costa = lambda a, w: S(f"M{_xy(p(a + 360))} Q{_xy(_pt(cx, cy, (r(a) + r(a + 360)) / 2, fase - a - 6))} {_xy(p(a))}", "o", w)
    return [giro(0, "s")] + [costa(18 + i * 22.8, 2.6) for i in range(15)] + [giro(360, "b")] + [costa(366 + i * 40, 2.2) for i in range(9)] + [giro(720, "l"), S(_liscia([p(a) for a in range(0, 1141, 15)]), "o", 2.8), C(cx, cy, 2.6, "o")]
_roccia = [P("M8 40 L19 22 L36 17 L47 6 L74 12 L82 24 L94 44 L88 60 L90 72 L70 90 L51 88 L33 95 L15 80 L14 62 Z", "p")]
_fringuello = [S("M9 81 Q34 75 58 79 T92 73", "m", 7.5), P("M70 77 Q74 62 90 60 Q90 74 70 77 Z", "v"), P("M24 79 Q22 92 38 93 Q38 82 24 79 Z", "v"), S("M45 66 L43 77 M55 65 L55 77", "o", 3.4),
    P("M71 22 Q63 11 50 14 Q36 18 33 33 Q28 46 7 58 L13 68 Q27 65 35 66 Q48 73 60 66 Q74 57 74 38 Z", "g"), P("M74 38 Q74 57 60 66 Q48 73 35 66 Q50 62 57 50 Q61 41 74 38 Z", "b"),
    P("M34 33 Q50 31 55 44 Q47 60 20 59 Q31 48 34 33 Z", "m"), S("M37 41 Q44 40 48 45 M32 49 Q39 48 43 53", "o", 2.4),
    P("M70 20 Q84 17 92 32 Q83 40 73 39.5 Q68 30 70 20 Z", "l"), S("M72 31 Q81 29 90 32", "o", 2.4), C(62, 25, 3.6, "n")]
_barometro = [P("M40 86 Q54 72 60 53 Q66 32 73 29 Q79 27 84 43 Q88 58 95 67 Q93 79 85 86 Z", "v"), P("M63.4 43 Q68 31 73 29 Q78.6 27.6 82.4 39 L77.6 46.4 L72.6 40.4 L67.8 47.4 Z", "b"),
    R(18, 8, 31, 68, "m", 3), P("M9 74 H58 V78 Q58 88 48 88 H19 Q9 88 9 78 Z", "b"), S("M7.6 71 V77.6 Q7.6 88.4 18.4 88.4 H48.6 Q59.4 88.4 59.4 77.6 V71", "o", 4.4), P("M23.4 82 V21 A8 8 0 0 1 39.4 21 V82 Z", "o"), P("M26 40 V21 A5.4 5.4 0 0 1 36.8 21 V40 Z", "t"), R(26, 31, 10.8, 52, "b"), S("M42.4 22 H46.4 M42.4 31 H46.4 M42.4 40 H46.4 M42.4 49 H46.4 M42.4 58 H46.4 M42.4 67 H46.4", "o", 2.8)]
_schermo = [P("M42 66 H58 L61 78 H39 Z", "p"), R(29, 77, 42, 7, "o", 3.5), R(13, 18, 74, 50, "o", 6), R(19, 24, 62, 36, "n", 2), S("M26 32 H50", "l", 4.4), S("M26 41.5 H70", "b", 4.4), S("M26 51 H60", "t", 4.4), S("M70 51 H71", "r", 4.4), C(50, 64, 2.6, "r")]
_telefono = [R(27, 9, 46, 82, "o", 9), R(32, 17, 36, 62, "n", 2.5), P("M36 24 H58 Q61 24 61 27 V38 Q61 41 58 41 H45 L37.5 48 V41 Q35 41 35 38 V27 Q35 24 37.5 24 Z", "b"), P("M64 50 H45 Q42 50 42 53 V62 Q42 65 45 65 H56 L62.5 72 V65 Q65 65 65 62 V53 Q65 50 62.5 50 Z", "t"), S("M41 32.5 H55", "r", 3.6), S("M48 57.5 H59", "l", 3.6), C(50, 85, 3.4, "r"), S("M46 13 H54", "n", 2.4)]
_a1, _a2 = 40, 152; _c1 = (36.5, 60); _c2 = _pt(*_c1, 35.7, _a1); _c3 = _pt(*_c2, 28.9, _a2)
_ingranaggi = [_ruota(*_c1, 20.4, 12, "o", _a1), C(*_c1, 11.5, "r"), C(*_c1, 5, "o"), _ruota(*_c2, 15.3, 9, "t", _a1 + 180 + 20), C(*_c2, 6, "o"), _ruota(*_c3, 13.6, 8, "b", _a2 + 180), C(*_c3, 5.4, "o")]
_nodi = [(48, 49, 11, "l"), (27, 20, 7.4, "r"), (64, 14, 6.4, "b"), (88, 41, 7.4, "t"), (73, 79, 8.6, "v"), (36, 86, 6.4, "b"), (11, 57, 7.4, "g")]
_rete = [S("".join(f"M{_nodi[a][0]} {_nodi[a][1]} L{_nodi[b][0]} {_nodi[b][1]}" for a, b in ((0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (1, 2), (3, 4), (5, 6), (2, 3), (1, 6))), "o", 3)] + [C(*n) for n in _nodi]

_lampadina = [S("".join(f"M{_xy(_pt(50, 42, 28, a))} L{_xy(_pt(50, 42, 36, a))}" for a in (-116, -78, -39, 0, 39, 78, 116)), "o", 4.6), P("M50 19 A23 23 0 0 1 62.6 61.2 Q59.4 64 59.4 69 H40.6 Q40.6 64 37.4 61.2 A23 23 0 0 1 50 19 Z", "l"),
    S("M44 68 V52 L41 44 L46 38 L50 45 L54 38 L59 44 L56 52 V68", "r", 3.2), P("M40 68 H60 V80 L55.5 85.5 H44.5 L40 80 Z", "p"), S("M39 69 H61 M39.6 75 H60.4 M41.4 81 H58.6", "o", 2.8), C(50, 88, 3.2, "o")]
def _lato(a, b, v, q=5, k=2.7):
    """bordo di una tessera: v = 1 dente a sinistra di chi cammina, -1 a destra, 0 dritto"""
    if not v: return "L" + _xy(b)
    dx, dy = (b[0] - a[0]), (b[1] - a[1]); l = hypot(dx, dy); dx, dy = dx / l, dy / l; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    return f"L{_xy((m[0] - dx * k, m[1] - dy * k))} A{q} {q} 0 1 {1 if v > 0 else 0} {_xy((m[0] + dx * k, m[1] + dy * k))} L{_xy(b)}"
def _tessera(x, y, l, lati, f):
    v = [(x, y), (x + l, y), (x + l, y + l), (x, y + l)]; return P("M" + _xy(v[0]) + "".join(_lato(v[i], v[(i + 1) % 4], lati[i]) for i in range(4)) + "Z", f)
_q = 27
_puzzle = [_tessera(15, 32, _q, (0, -1, 1, 0), "r"), _tessera(15, 32 + _q, _q, (-1, -1, 0, 0), "v"), _tessera(15 + _q, 32 + _q, _q, (1, 0, 0, 1), "a"), sposta(gira(_tessera(15 + _q, 32, _q, (0, 0, -1, 1), "l"), 10, 15 + 1.5 * _q, 32 + .5 * _q), 11, -11)]
_mappa = [P("M12 32 L37 23 V72 L12 81 Z", "b"), P("M37 23 L63 32 V81 L37 72 Z", "l"), P("M63 32 L88 23 V72 L63 81 Z", "b"), P("M12 58 Q22 52 27 61 Q30 70 37 66 V72 L12 81 Z", "v"), P("M37 23 L52 28.2 Q50 38 43 39 Q38 39 37 43 Z", "t"), P("M63 81 V70 Q72 66 77 70 Q83 72 88 66 V72 Z", "v"),
    S("M20 45 L24 48 M31 53 L36 56 M43 59 L49 61 M56 60 L61 57 M67 53.5 L70 51", "r", 4.4), P("M75 51 Q62 36 62 26 A13 13 0 0 1 88 26 Q88 36 75 51 Z", "r"), C(75, 26, 5.4, "b")]
_globo = [C(50, 42, 27.5, "a"), P("M37 18 Q48 12.6 60 16.4 Q70 21 74.6 30 Q68 34 62 30.4 Q58 35 53 31 Q46 34 42 29 Q34 27 37 18 Z", "v"), P("M41 37 Q50 32 59 37 Q65 42 61 48 Q58 54 55 61 Q51 65 48 58 Q47 51 41 49 Q34 43 41 37 Z", "v"), P("M23.4 36 Q31 38 33 46 Q32.6 55 29 60 Q23 52 22.5 43 Z", "v"),
    S(arco(50, 42, 34, -66, 114), "o", 5), S("M50 76 V82", "o", 6), P("M30 87.5 Q31 80.6 41 80.6 H59 Q69 80.6 70 87.5 Z", "m"), C(*[round(v, 2) for v in _pt(50, 42, 31, 24)], 3.6, "o"), C(*[round(v, 2) for v in _pt(50, 42, 31, 204)], 3.6, "o")]
_calendario = [R(17, 20, 66, 63, "b", 3), P("M17 38 V23 Q17 20 20 20 H80 Q83 20 83 23 V38 Z", "r"), S("M17 38 H83", "o", 3)] + [R(x, y, 9.4, 8, "p", 1) for y in (44, 56, 68) for x in (24, 38.2, 52.4, 66.6) if (x, y) != (52.4, 56)] + [C(57.1, 60, 9.6, "r"), stella(57.1, 60, 7.4, "l"), S("M33 13 V27 M50 13 V27 M67 13 V27", "o", 5.4)]
_clessidra = [P("M32 19 H68 Q68 38 53.4 50 Q68 62 68 81 H32 Q32 62 46.6 50 Q32 38 32 19 Z", "t"), P("M35.4 33 Q43 36.4 50 33 T64.6 33 Q60.6 43 51.6 50 H48.4 Q39.4 43 35.4 33 Z", "l"), S("M50 48 V68", "l", 2.8, False), P("M32 81 Q33 74 50 63 Q67 74 68 81 Z", "l"),
    S("M26 19 V81 M74 19 V81", "o", 4.6), R(20, 11, 60, 8.6, "m", 3), R(20, 80.4, 60, 8.6, "m", 3), C(26, 15.3, 2.5, "o"), C(74, 15.3, 2.5, "o"), C(26, 84.7, 2.5, "o"), C(74, 84.7, 2.5, "o")]
_cx, _cy = 50, 43
_orologio = [P("M35 70 H65 V84 L58.6 92 H41.4 L35 84 Z", "m"), R(41, 77, 18, 10.4, "n", 2.4), C(50, 82, 4.6, "o"), _poli([_pt(_cx, _cy, 39, 22.5 + 45 * i) for i in range(8)], "m"), C(_cx, _cy, 31, "o"), C(_cx, _cy, 26, "b")] + [
    _spicchio(_cx, _cy, 17.6, 23.8, i * 30 - 6, i * 30 + 6, "r") if i % 3 == 0 else C(*[round(v, 2) for v in _pt(_cx, _cy, 21, i * 30)], 2.2, "a") for i in range(12)] + [
    gira(P("M47.8 43 L46.8 34 L50 27.4 L53.2 34 L52.2 43 Z", "n"), -56, _cx, _cy), gira(P("M48 43 L47 29 L50 20.6 L53 29 L52 43 Z", "n"), 62, _cx, _cy), C(_cx, _cy, 4.4, "o")] + [C(*[round(v, 2) for v in _pt(_cx, _cy, 35, 22.5 + 45 * i)], 1.9, "o") for i in range(8)]
_tavolozza = [P("M45 15 Q76 12 87 36 Q94 58 77 65 Q63 67 64 76 Q63 88 46 87 Q12 84 11 52 Q13 19 45 15 Z M60 47 A6.4 7.4 0 1 0 60 61.8 A6.4 7.4 0 1 0 60 47 Z", "m"), E(24, 41, 6.8, 6, "a"), E(22.6, 58, 6.4, 6, "t"), E(33, 73, 7, 6, "v"), E(50, 77, 6.6, 5.6, "l"), E(38, 27.4, 7, 5.8, "b"),
    P("M88 8 Q93 10 91 15 L58 47 L52 41.4 Z", "o"), P("M58 47 L52 41.4 L47.4 46 L53.4 52 Z", "p"), P("M47.4 46 L53.4 52 Q50 60 36 60 Q43 55 47.4 46 Z", "r")]
_quadro = [R(10, 21, 80, 60, "o", 3), R(19, 30, 62, 42, "t"), C(63, 43, 7.4, "l"), P("M19 60 Q30 40 43 47 Q55 53 66 57 Q74 54 81 51 V72 H19 Z", "a"), P("M19 63 Q34 53 52 61 Q68 67 81 60 V72 H19 Z", "v"), P("M46 72 Q56 68 49 64.6 Q45 62.4 50 60.2 L54 61.6 Q52 63.6 58 66 Q64 69 60 72 Z", "l"), P("M28 61 Q23 50 28 38 Q33 50 28 61 Z", "v"),
    P("M40 21.4 Q42 12 50 12 Q58 12 60 21.4 Z", "o"), C(50, 18.6, 3.4, "r")] + [C(x, y, 2.8, "r") for x in (14.5, 85.5) for y in (25.5, 76.5)]
def _tessere():
    """fiore di tessere quadrate tagliate a mano su un letto di malta; un petalo è fuori posto"""
    disegno = [".ata.", "ablba", "tlr-t", "ablba", ".ata"]; out = [P("M27 12 H73 V27 H88 V73 H73 V88 H27 V73 H12 V27 H27 Z", "p"), R(57.6, 42.6, 14.8, 14.8, "n")]
    for r, riga in enumerate(disegno):
        for c, k in enumerate(riga):
            if k in ".-": continue
            x, y = 50 + (c - 2) * 15, 50 + (r - 2) * 15; g = lambda i: ((r * 7 + c * 13 + i * 5) % 7 - 3) * .22
            out.append(_poli([(x - 6.4 + g(0), y - 6.4 + g(1)), (x + 6.4 + g(2), y - 6.4 + g(3)), (x + 6.4 + g(4), y + 6.4 + g(5)), (x - 6.4 + g(6), y + 6.4 + g(7))], k))
    return out + [gira(R(75.4, 76.6, 13.4, 13.4, "l"), 24, 82, 83)]
_mosaico = _tessere()
_vetrata = [P("M18 82 V46 Q20 20 50 6 Q80 20 82 46 V82 Z", "p"), P("M25 78 V47 Q27 26 50 14.4 Q73 26 75 47 V78 Z", "a")] + [x for k in (0, 1) for x in [
    (lambda q: specchia(q) if k else q)(P("M25 78 V56 Q27 48 36.5 43 Q46 48 48.4 56 V78 Z", "l") + R(25, 57, 23.4, 10.5, "r") + R(25, 67.5, 23.4, 11, "t") + S("M48.6 78 V56 Q46 48 36.5 43 Q27 48 25 56", "o", 2.8, False))]] + [
    S("M50 79 V52", "o", 4.4), C(50, 33.4, 12, "o"), C(50, 33.4, 9, "r"), C(50, 33.4, 3.6, "l")] + [C(*[round(v, 2) for v in _pt(50, 33.4, 5.4, a)], 2.7, "l") for a in (0, 90, 180, 270)] + [R(13, 79, 74, 8, "b", 1.5)]
def _quadretto(y, h):
    return R(39, y, 22, 22, "t") + C(50, y + h, 5.4, "l") + P(f"M39 {y + 22} V{y + 15} Q46 {y + 10.4} 52 {y + 14.6} T61 {y + 14} V{y + 22} Z", "v")
_pellicola = [gira(R(27, 7, 46, 86, "n", 3) + "".join(R(x, 10.4 + i * 10.3, 4.6, 5.8, "b", 1) for x in (30.6, 64.8) for i in range(8)) + _quadretto(11, 13) + _quadretto(39, 8.4) + _quadretto(67, 6), 20)]
_note = [S("".join(f"M{x} {y} Q{(x + 50) / 2} {y - 7} 50 {y} T{100 - x} {y}" for x, y in ((14, 30), (9, 40), (7, 50), (9, 60), (14, 70))), "o", 2.6), E(31, 71, 10.4, 8, "b", -22), E(65, 62, 10.4, 8, "b", -22), P("M36.4 27 L75.4 17 V63 H70 V32 L41.8 39.2 V71 H36.4 Z", "b")]
_regalo = [R(21, 48, 58, 36, "t", 2), R(16, 36, 68, 14, "b", 2.5), R(43.4, 36, 13.2, 48, "r"), P("M50 36 Q40 8 24 14 Q12 21 22 31 Q32 38 50 36 Z", "r"), P("M50 36 Q60 8 76 14 Q88 21 78 31 Q68 38 50 36 Z", "r"), P("M43 32 Q36 18 27.4 20.4 Q22 24 28 28.6 Q34 32.6 43 32 Z", "l"), P("M57 32 Q64 18 72.6 20.4 Q78 24 72 28.6 Q66 32.6 57 32 Z", "l"), E(50, 34, 7, 6, "o"), S("M21 50 H79", "o", 2.6)]
_rr, _dd = 23, 16
_anelli = [S(arco(50 - _dd, 54, _rr, 0, 359.9), "o", 11), S(arco(50 + _dd, 54, _rr, 0, 359.9), "b", 11), S(arco(50 - _dd, 54, _rr, 20, 72), "o", 11, False), P("M57 22.6 L61.6 14.6 H70.4 L75 22.6 L66 34 Z", "t"), S("M57.4 22.4 H74.6", "o", 2.4)]

# ---------- la scuola, la casa, i mestieri ----------
_banco = [S("M20 62 V86 M80 62 V86", "o", 5.6), P("M23 44 H77 L90 60 H10 Z", "m"), R(10, 60, 80, 7, "g", 1.5), P("M18 57 L25.4 46 Q31 43.4 36 46.4 L33 58 Q26 54.6 18 57 Z", "b"), P("M50 57.4 L49 46 Q42 43.4 36 46.4 L33 58 Q41 54.8 50 57.4 Z", "b"), S("M36 46.4 L33 58", "o", 2.2),
    S("M62 17 Q62 9 68 9 Q74 9 74 17", "o", 4), P("M54 56 V32 Q54 15 68 15 Q82 15 82 32 V56 Q68 59 54 56 Z", "t"), P("M54 34 Q68 40 82 34 V28 Q82 15 68 15 Q54 15 54 28 Z", "r"), R(58.6, 42, 18.8, 12, "l", 3), S("M68 31 V44", "o", 3.6)]
_compito = [gira(R(24, 12, 50, 75, "b", 2) + S("M31 24 H44 M31 34 H42 M31 52 H67 M31 62 H67 M31 72 H54", "p", 4), -5), C(64, 32, 16.5, "r"), C(64, 32, 12.6, "b"), S("M64.6 23 L57 35 H71 M67 29 V41.4", "r", 4)]
_tavola = [S("M22 76 V87 M78 76 V87", "m", 6.4), P("M18 45 H82 L93 62 H7 Z", "b"), P("M7 62 H93 L90 77 Q83 82 76 77 Q69 82 62.6 77 Q56 82 50 77 Q44 82 37.4 77 Q31 82 24 77 Q17 82 10 77 Z", "b"), S("M8.6 69.6 H91.4", "r", 4), S("M7 62 H93", "o", 3),
    P("M23 18 H36 L35 24 Q43 29 43 38.6 Q43 47.6 37 51 H22 Q16 47.6 16 38.6 Q16 29 24 24 Z", "a"), S("M41 28 Q51.6 28 49 37.4 Q47 43 42 44", "o", 4), R(20.6, 14, 17.8, 5.2, "o", 2.2), S("M16.6 36 H42.4", "l", 4),
    P("M46 52 Q44 37.6 57.4 37.6 Q71 37.6 69 52 Q57.4 55 46 52 Z", "g"), S("M52 42 L54.6 47.4 M58.4 41.4 L61 46.8", "b", 2.6), P("M73 27 H88 Q88 40 80.5 40 Q73 40 73 27 Z", "r"), S("M80.5 40 V51 M75.6 52 H85.4", "o", 3.8), S("M73 27.4 H88", "o", 3),
    E(33, 56.6, 12.6, 4.4, "o"), E(33, 56.2, 8.4, 2.4, "t"), E(68, 57, 12.6, 4.4, "o"), E(68, 56.6, 8.4, 2.4, "t")]
_ciotola = [S("M36 36 Q30 30 36 24 T36 11 M50 34 Q44 28 50 21 T50 8 M64 36 Q58 30 64 24 T64 11", "b", 4.6), S("M60 50 L87 23", "o", 5.4), P("M12 49 H88 Q86 74 64 82 H36 Q14 74 12 49 Z", "t"), P("M15.6 62 Q50 71 84.4 62 L81.6 68 Q50 77 18.4 68 Z", "l"), R(34, 81, 32, 6.6, "o", 2), E(50, 49, 38.5, 9, "o"), E(50, 49, 32, 5.6, "g"), C(40, 48.6, 2.7, "v"), C(51, 50.4, 2.7, "r"), C(61, 48.2, 2.7, "v")]
def _veste():
    alto = lambda x: 15.5 + 9 * max(0, 1 - ((x - 50) / 11) ** 2) if 39 <= x <= 61 else 15.5 + (abs(x - 50) - 11) * .42; giu = lambda x: 50 + (x - 50) * 1.24; out = []
    lim = [29, 36, 43, 50, 57, 64, 71]
    for i in range(6):
        a, b = lim[i], lim[i + 1]; su = [(a + (b - a) * k / 6, alto(a + (b - a) * k / 6)) for k in range(7)]; out.append(_poli(su + [(giu(b), 82), (giu(a), 82)], "rlvatg"[i]))
    A, B, D, E_ = (29, 19), (29, 44), (4.5, 54), (15.5, 64)      # spalla, ascella, polso fuori, polso dentro
    for i, k in enumerate("tbu"):
        u, v = i / 3, (i + 1) / 3; m = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); z = _poli([m(A, D, u), m(A, D, v), m(B, E_, v), m(B, E_, u)], k); out += [z, specchia(z)]
    c = _poli([D, E_, (12, 68), (1, 58)], "o"); collo = _liscia([(x, alto(x)) for x in (37.6, 39.5, 43, 46.5, 50, 53.5, 57, 60.5, 62.4)])
    return out + [c, specchia(c), S(collo, "o", 4.4), P(f"M{_t(giu(29) - .8)} 80 H{_t(giu(71) + .8)} V86 H{_t(giu(29) - .8)} Z", "o")]
_tunica = _veste()
_telaio = [S("".join(f"M{x} 20 V56" for x in (30.6, 38.4, 46.1, 53.9, 61.6, 69.4)), "b", 4.2, False), R(25.4, 53, 49.2, 5.6, "r"), R(25.4, 58.6, 49.2, 13.6, "t"), R(25.4, 72.2, 49.2, 7, "r")] + [_poli([(x, 59.6), (x + 6.8, 65.4), (x, 71.2), (x - 6.8, 65.4)], "l") for x in (34, 50, 66)] + [
    R(16, 14, 8.4, 72, "m", 2), R(75.6, 14, 8.4, 72, "m", 2), R(10.6, 14.6, 78.8, 9, "m", 3), R(10.6, 77.4, 78.8, 9, "m", 3), C(20.2, 19.1, 2.8, "o"), C(79.8, 19.1, 2.8, "o"), C(20.2, 81.9, 2.8, "o"), C(79.8, 81.9, 2.8, "o"),
    P("M30 47 Q38 42 46 42 T62 47 Q54 52 46 52 T30 47 Z", "o"), S("M62 47 Q70 46 73.4 53", "r", 3)]
_ago = [S("".join(f"M{x} {y} V{y + 6.4}" for x, y in ((20, 80.6), (28, 82), (36, 82.6), (44, 82.8), (52, 82.8), (60, 82.6), (68, 82), (76, 80.6))), "o", 3), P("M10 32 Q26 22 44 28 L39 39 L46 48 L42 59 L48.6 72 L55 59 L52 48 L61 39 L58 28 Q75 22 90 32 Q92 56 84 80 Q50 87 16 80 Q8 56 10 32 Z", "t"), P("M14.6 73.6 Q50 81 85.6 73.6 L84 80 Q50 87 16 80 Z", "r"),
    S("M38 72 L61 67.4 L34 61.6 L64 55.4 L31 50", "l", 3.8), S("M31 50 Q14 48 18.6 39.6 Q21 35.6 27 37.4", "l", 3.2), gira(P("M18 34 Q17 29.6 22 29.6 H64 L89 33 L64 36.4 H22 Q18.6 36.4 18 34 Z", "b") + S("M24 33 H29", "n", 2.6), -14, 50, 32), C(38, 72, 3, "o")]
def _pesce(x, y, f, g):
    """un pesce ritto, testa in alto, lungo 48"""
    return P(f"M{x} {y - 26} Q{x + 9.6} {y - 14} {x + 7} {y + 2} Q{x + 5} {y + 11} {x + 2} {y + 15} L{x + 8.6} {y + 24} Q{x} {y + 20.6} {x - 8.6} {y + 24} L{x - 2} {y + 15} Q{x - 5} {y + 11} {x - 7} {y + 2} Q{x - 9.6} {y - 14} {x} {y - 26} Z", f) + P(f"M{x - 8.1} {y - 9} Q{x} {y - 4.6} {x + 8.1} {y - 9} L{x + 7} {y + 2} Q{x} {y + 6.4} {x - 7} {y + 2} Z", g) + C(x, y - 16, 2.5, "n")
def _pane(x, y, r=9.4): return C(x, y, r + 1.2, "o") + C(x, y, r, "s") + S(f"M{x - 4.4} {y} H{x + 4.4} M{x} {y - 4.4} V{y + 4.4}", "m", 2.6)
_cesto = [gira(sposta(_pesce(0, 0, "b", "a"), 14, 58, 1.08), -8, 14, 58), gira(sposta(_pesce(0, 0, "b", "a"), 86, 58, 1.08), 8, 86, 58)] + [_pane(x, y) for x, y in ((40, 21.6), (60, 21.6), (31.4, 38), (68.6, 38), (50, 37))] + [
    P("M29 49 H71 L66 85 Q50 89 34 85 Z", "m")] + [R(_t(x), y, 8.4, 6.2, "l", 2.6) for y, xs in ((55, (33.2, 45.8, 58.4)), (64.6, (39.2, 52.4)), (74.2, (35.2, 45.8, 56.4))) for x in xs] + [R(25.4, 45.6, 49.2, 7.4, "o", 3.6)]
_olio = [P("M30 25 H44 V29 Q58 37 58 53 Q58 74 37 74 Q16 74 16 53 Q16 37 30 29 Z", "v"), P("M17 45.6 Q27 41.2 37 45.6 T57 45.6 Q58 49 58 53 Q58 74 37 74 Q16 74 16 53 Q16 49 17 45.6 Z", "l"), R(28, 23.6, 18, 5.6, "o", 2), P("M31.6 8.4 H42.4 L41.4 24 H32.6 Z", "m"), S("M45 33 Q59 22 61.4 36 Q62 41.6 58.6 45", "o", 4),
    P("M58 62 V82 Q75 93.6 92 82 V62 Z", "b"), P("M60 64 Q53 70.6 45 68 V86.6 Q53 89.6 60 83 Z", "b"), P("M45 68 Q34 60.6 25 67.6 V86 Q34 79 45 86.6 Z", "p"), P("M25 67.6 Q18 74 10 72.4 L13 76.6 L9.6 81 L13 85.4 L10.4 90 Q19 92 25 86 Z", "b"), S("M59.4 63 V83.4", "o", 2.4),
    E(75, 62, 17, 8.6, "b"), S(_liscia([(75 + (1.6 + 11.6 * t / 22) * cos(t * .43 + 3.4), 62 + (.8 + 5.6 * t / 22) * sin(t * .43 + 3.4)) for t in range(23)]), "o", 1.6)]
_carrozzina = [S("M71 41 L82 69 H92", "o", 5), S("M65 44 L70 74", "o", 4.4), S("M27 12.6 H13", "o", 5.8), P("M23.4 11 H34 L40.4 40 H29.4 Z", "t"), R(29, 35.6, 46, 9, "t", 4.2), S("M38.4 25 H61 V36", "o", 4.8), S(arco(41, 64, 20.4, 0, 359.9), "o", 5.8),
    S("".join(f"M41 64 L{_xy(_pt(41, 64, 18.4, a))}" for a in range(0, 360, 45)), "b", 3), C(41, 64, 5.6, "r"), S(arco(71, 80.2, 5.8, 0, 359.9), "o", 4.4)]
_incudine = [P("M28 78 H72 L75 89 H25 Z", "m"), P("M6 44 H80 V55 Q80 58 76 58 H64 Q60 66 70 72 V79 H30 V72 Q40 66 37 58 Q16 58 6 44 Z", "p"), S("M35 48.6 H76", "b", 3.2), gira(R(57, 25, 32, 5.6, "m", 2.4) + P("M43 13 H57 V40 L55 43 H45 L43 40 Z", "o"), -24, 50, 28), stella(27, 33, 7, "l"), stella(33, 15.6, 5, "l", 6, .45), stella(78, 36, 5.4, "l", 6, .45), C(17.4, 23, 2.8, "l")]
def _solchi(y0, y1, xs, vx=52, vy=-10):
    """campo arato in prospettiva: strisce che si allargano verso chi guarda"""
    q = (y1 - vy) / (y0 - vy); g = lambda x: vx + (x - vx) * q
    return [_poli([(a, y0), (b, y0), (g(b), y1), (g(a), y1)], "mg"[i % 2]) for i, (a, b) in enumerate(zip(xs, xs[1:]))]
_aratro = [P("M17 72 Q21 63 27 69 Q32 60 39 71 Z", "m")] + _solchi(70, 87, (17, 27, 36.4, 45, 53.6, 62, 71, 80, 89)) + [
    S("M37 65 Q34 42 13 21", "m", 7.6), S("M7.4 27.4 L18.6 16", "o", 6.4), S("M34 47 Q54 29 80 39 V57", "m", 7.6), S("M58 36.6 L55 62", "o", 5.4), C(80, 56, 14.4, "o"), C(80, 56, 10.4, "b")] + [S("".join(f"M80 56 L{_xy(_pt(80, 56, 11, a))}" for a in range(0, 360, 45)), "o", 2.4), C(80, 56, 4, "o"),
    P("M31 60 Q44 54.6 57 59 Q65 67 75 82 Q54 83 41 75 Z", "b"), P("M31 60 Q44 54.6 57 59 L53.6 66.4 Q44 63 35.4 66.8 Z", "o")]
def _penna(p, q, w, f):
    """penna dalla radice p alla punta q, con il suo filo d'oro"""
    dx, dy = q[0] - p[0], q[1] - p[1]; l = hypot(dx, dy); a = atan2(dy, dx) * 180 / pi; r = w / 2
    d = f"M0 {_t(-r * .5)} Q{_t(l * .45)} {_t(-r * 1.05)} {_t(l - r * 1.7)} {_t(-r)} Q{_t(l - r * .5)} {_t(-r * .8)} {_t(l)} {_t(r * .1)} Q{_t(l - r * .7)} {_t(r)} {_t(l - r * 2)} {_t(r)} Q{_t(l * .4)} {_t(r * 1.02)} 0 {_t(r * .5)} Z"
    return f'<g transform="translate({_t(p[0])} {_t(p[1])}) rotate({_t(a)})">{S(d, "o", 2.4)}{P(d, f)}</g>'
def _ala():
    """ala destra aperta: remiganti lunghe, copritrici, braccio d'oro"""
    rem = [((54.6, 60), (56.4, 82)), ((56, 55), (64.4, 82.6)), ((57.6, 50), (72.4, 79.4)), ((59.6, 45.4), (79.6, 73.4)), ((62, 41), (86.4, 65)), ((65, 37), (92, 54)), ((68, 33.6), (96, 41.6)), ((71, 31), (98, 28.6)), ((73.6, 29), (96.4, 15.4))]
    m = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); out = "".join(_penna(a, b, 10.8, "b") for a, b in rem)
    out += "".join(_penna(rem[i][0], m(*rem[i], (.58, .57, .55, .53, .51, .5, .5, .5)[i]), 8.8, "t") for i in range(8))
    return out + S("M52.6 66 Q53 48 66 34.4 Q71.6 29 79 25.4", "o", 6.6) + C(78.6, 25.4, 4, "o")
_ali = [_ala(), specchia(_ala()), C(50, 68, 5.6, "o"), C(50, 68, 2.8, "r")]
_barca = [S("M50 12 V64", "o", 5), P("M23 21 Q50 15 77 21 Q86 38 79 55 Q50 48 21 55 Q14 38 23 21 Z", "b"), P("M38 18.2 Q50 16.8 62 18.2 Q65 35 62 51 Q50 49.6 38 51 Q35 35 38 18.2 Z", "r"), S("M20 20.4 Q50 14 80 20.4", "o", 4.6), P("M8 61 Q50 68 92 61 Q86 82 66 84 H34 Q14 82 8 61 Z", "m"), S("M7.6 61 Q50 68.4 92.4 61", "o", 5), S("M14 72 Q50 78 86 72", "l", 3.4), S("M13 82 Q22.5 75 32 82 T51 82 T70 82 T88 81", "t", 6)]
def _fune(via, f, tratto=None, sopra=(), w=11.8, passo=8.6):
    """una corda ritorta (o un suo tratto): colore pieno e trefoli in oro; niente trefoli dove passa sotto l'altra corda (sopra)"""
    dentro = [i for i, p in enumerate(via) if not tratto or tratto(*p)]; out = S("M" + "L".join(_xy(via[i]) for i in dentro), f, w, False); k, n = 0, 0
    for i in range(1, len(via) - 1):
        (x, y), p, q = via[i], via[i - 1], via[i + 1]; k += hypot(x - p[0], y - p[1])
        if k < (n + .5) * passo: continue
        n += 1; l = hypot(q[0] - p[0], q[1] - p[1]); dx, dy = (q[0] - p[0]) / l, (q[1] - p[1]) / l; h = w / 2 - .4
        c, e = (x - dy * h - dx * 2.6, y + dx * h - dy * 2.6), (x + dy * h + dx * 2.6, y - dx * h + dy * 2.6)
        if i in dentro and 11 < x < 89 and not any(hypot(u[0] - v[0], u[1] - v[1]) < w / 2 + 1.2 for u in (c, e, (x, y)) for v in sopra): out += S(f"M{_xy(c)} L{_xy(e)}", "o", 1, False)
    return out
_va = _via([(7, 40.8), (17, 42.8), (29, 43.6), (40, 41.4), (50, 36.4), (60, 31), (69, 31), (76, 38.4), (78.6, 50), (76, 61.6), (69, 69), (60, 69), (50, 63.6), (40, 58.6), (29, 56.4), (17, 57.2), (7, 59.2)])
_vb = [(100 - x, y) for x, y in _va]; _su, _giu = (lambda x, y: 35.4 < x < 64.6 and y < 50), (lambda x, y: 35.4 < x < 64.6 and y > 50)      # i due punti dove la prima corda torna sopra
_nodo = [_fune(_va, "t", sopra=_vb), _fune(_vb, "l", sopra=[p for p in _va if _su(*p) or _giu(*p)]), _fune(_va, "t", _su), _fune(_va, "t", _giu), S("M7 34.8 V46.4 M7 53.6 V65.2 M93 34.8 V46.4 M93 53.6 V65.2", "o", 4.8)]

FIGURE = {
 "osservatorio": ("Osservatorio", _osservatorio),
 "giove-lune": ("Giove e le sue lune", _giove),
 "venere-fasi": ("Le fasi di Venere", _venere),
 "sistema-solare": ("Sistema solare", _sistema),
 "eclissi": ("Eclissi di sole", _eclissi),
 "galassia": ("Galassia", _galassia),
 "origine": ("L'origine", _origine),
 "microscopio": ("Microscopio", _microscopio),
 "dna": ("Doppia elica", _elica()),
 "ammonite": ("Ammonite", _roccia + _ammonite()),
 "fringuello": ("Fringuello", _fringuello),
 "barometro": ("Il tubo di mercurio", _barometro),
 "schermo": ("Schermo", _schermo),
 "telefono": ("Telefono", _telefono),
 "ingranaggi": ("Ingranaggi", _ingranaggi),
 "rete": ("Rete", _rete),
 "lampadina": ("Lampadina", _lampadina),
 "puzzle": ("Quattro tessere", _puzzle),
 "mappa": ("Mappa", _mappa),
 "globo": ("Globo", _globo),
 "calendario": ("Calendario", _calendario),
 "clessidra": ("Clessidra", _clessidra),
 "orologio": ("Orologio", _orologio),
 "tavolozza": ("Tavolozza", _tavolozza),
 "quadro": ("Quadro", _quadro),
 "mosaico": ("Mosaico", _mosaico),
 "vetrata": ("Vetrata", _vetrata),
 "pellicola": ("Pellicola", _pellicola),
 "note": ("Note musicali", _note),
 "regalo": ("Regalo", _regalo),
 "anelli": ("Due anelli", _anelli),
 "banco-scuola": ("Banco di scuola", _banco),
 "compito": ("Compito con il voto", _compito),
 "tavola-imbandita": ("Tavola imbandita", _tavola),
 "ciotola-cucchiaio": ("Ciotola e cucchiaio", _ciotola),
 "tunica": ("Tunica a righe", _tunica),
 "telaio": ("Telaio", _telaio),
 "ago-filo": ("Ago e filo", _ago),
 "cesto-pani": ("Cesto di pani e due pesci", _cesto),
 "olio-bende": ("Olio e bende", _olio),
 "carrozzina": ("Sedia a rotelle", _carrozzina),
 "incudine": ("Incudine", _incudine),
 "aratro": ("Aratro", _aratro),
 "ali": ("Due ali", _ali),
 "barca": ("Barca a vela", _barca),
 "corda-nodo": ("Due corde e un nodo", _nodo),
}

# ---------- la posa: ogni figura al centro del tondo e a misura (centro della figura, scala) ----------
_POSA = {
 "osservatorio": (47.6, 45.4, 1), "origine": (50, 48.4, 1.02), "microscopio": (53.4, 47.6, 1.04), "fringuello": (50.4, 52.4, .94), "barometro": (50, 49.4, .93), "ingranaggi": (51.1, 49.6, 1.1), "rete": (49.4, 50, 1), "lampadina": (50, 47.6, 1.02), "puzzle": (48.6, 51.6, 1),
 "mappa": (50, 47.4, 1.02), "globo": (53.6, 48, 1.06), "calendario": (50, 46.6, 1.04), "tavolozza": (50.6, 48, .94), "quadro": (50, 47, 1), "mosaico": (50.8, 51.4, .95), "vetrata": (50, 47, .99), "note": (50, 48.4, 1.02),
 "regalo": (50, 48.6, 1.04), "anelli": (50, 49, 1.02), "banco-scuola": (50, 48, 1), "tavola-imbandita": (50, 51.6, 1), "ciotola-cucchiaio": (50.6, 47, 1), "tunica": (50, 50, .94), "telaio": (50, 50, .97), "ago-filo": (50, 56, 1.03),
 "cesto-pani": (50, 49, .95), "olio-bende": (50.8, 49.6, .92), "carrozzina": (51.6, 49.2, .93), "incudine": (46.8, 49.6, .97), "aratro": (50.4, 50.4, .88), "ali": (50, 49.2, .9), "barca": (50, 49, 1), "compito": (50.6, 49.6, 1.03),
}
for _i, (_a, _b, _k) in _POSA.items(): FIGURE[_i] = (FIGURE[_i][0], [sposta("".join(FIGURE[_i][1]), round(50 - _k * _a, 2), round(50 - _k * _b, 2), _k)])
