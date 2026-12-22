"""Le forme con cui si disegnano le figure (quadrato 100×100). Ogni funzione restituisce un pezzo di SVG; f è la lettera del colore."""
from math import cos, sin, pi
def P(d, f): return f'<path d="{d}" fill="{f}"/>'
def S(d, f, w, tondo=True): return f'<path d="{d}" fill="none" stroke="{f}" stroke-width="{w}"' + (' stroke-linecap="round" stroke-linejoin="round"' if tondo else '') + '/>'
def C(x, y, r, f): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}"/>'
def E(x, y, rx, ry, f, rot=0): return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}"' + (f' transform="rotate({rot} {x} {y})"' if rot else '') + '/>'
def R(x, y, w, h, f, rx=0): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}"' + (f' rx="{rx}"' if rx else '') + '/>'
def stella(x, y, r, f, n=8, k=.42):
    pts = [(x + (r if i % 2 == 0 else r * k) * sin(i * pi / n), y - (r if i % 2 == 0 else r * k) * cos(i * pi / n)) for i in range(2 * n)]
    return P("M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + "Z", f)
def arco(cx, cy, r, a0, a1):
    """solo il tracciato (da usare in S): gradi, 0 = destra, senso orario"""
    a0, a1 = a0 * pi / 180, a1 * pi / 180
    return f"M{cx + r * cos(a0):.2f} {cy + r * sin(a0):.2f} A{r} {r} 0 {1 if a1 - a0 > pi else 0} 1 {cx + r * cos(a1):.2f} {cy + r * sin(a1):.2f}"
def gira(s, a, x=50, y=50): return f'<g transform="rotate({a} {x} {y})">{s}</g>'
def sposta(s, dx, dy, k=1): return f'<g transform="translate({dx} {dy}) scale({k})">{s}</g>'
def specchia(s, x=50): return f'<g transform="translate({2 * x} 0) scale(-1 1)">{s}</g>'
