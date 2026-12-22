"""Le cinque vetrate degli anni e il rosone: disegno a regioni (SVG) → pezzi di vetro, piombi, luce."""
import sys, subprocess, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from math import cos, sin, pi
from simboli import SIMBOLI
W, H = 440, 2024
ARCO = W * .866
COD = {k: i + 1 for i, k in enumerate(['bg', 'filo', 'bordoA', 'bordoB', 'med', 'anello', 'perla', 'quad', 'o', 'b', 'r', 'v', 'a', 'p', 'l', 'c'])}
hexc = lambda k: '#%02x%02x%02x' % ((COD[k] * 15) % 256, (COD[k] * 40) % 256, 200)
def hx(s): s = s.lstrip('#'); return np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], float) / 255
COMUNI = dict(filo=['#f3e6bd', '#fff2cf'], perla=['#ffe9b0', '#fff6da'], o=['#f2a71b', '#ffc23d', '#e08f12'], b=['#f7ecd0', '#fff7e2', '#e9dcbb', '#dfe6e6'],
              r=['#c4160f', '#e02a17', '#a30d14'], v=['#1f8a45', '#38ab58', '#12703f'], a=['#1546b8', '#2467dc', '#0d3390'], p=['#8d8577', '#a89d8c', '#75706d'], l=['#ffdf6b', '#ffeb9a', '#ffd24a'])
ANNI = {
 1: dict(bg=['#b3240f', '#d8441a', '#8e1310', '#e8622a'], bordoA=['#0f3fa3', '#1b57c9'], bordoB=['#f2a71b', '#ffc23d'], med=['#12327f', '#1b479f', '#0c2561'], anello=['#ffcf5c', '#f2a71b'], quad=['#1f8a45', '#2ea050'], c=['#ff8a4c', '#ff9f63', '#f56f35']),
 2: dict(bg=['#0c3fa8', '#1761d6', '#0a2c7c', '#3a8bec'], bordoA=['#c4160f', '#e02a17'], bordoB=['#bfe4ff', '#e4f5ff'], med=['#6a0f1c', '#8d1420', '#7d0e2c'], anello=['#ffe08a', '#ffcf5c'], quad=['#f2a71b', '#ffc23d'], c=['#63b4ff', '#8fcdff', '#47a0f5']),
 3: dict(bg=['#4a22a8', '#6b3ed6', '#35167e', '#8a62ea'], bordoA=['#1f8a45', '#2ea050'], bordoB=['#f2a71b', '#ffc23d'], med=['#0c2561', '#14347f', '#0a1d52'], anello=['#f3e6bd', '#ffe08a'], quad=['#c4160f', '#e02a17'], c=['#b79bff', '#cbb6ff', '#a282f5']),
 4: dict(bg=['#a3124f', '#cf2a72', '#7d0c3e', '#e8528f'], bordoA=['#1546b8', '#2467dc'], bordoB=['#f7ecd0', '#fff7e2'], med=['#0a4a4f', '#0e5f63', '#083a42'], anello=['#ffcf5c', '#f2a71b'], quad=['#f2a71b', '#ffc23d'], c=['#ff8fbe', '#ffabd0', '#f56fa8']),
 5: dict(bg=['#b86a06', '#e39a12', '#935005', '#f5b92e'], bordoA=['#7d0c1e', '#a01226'], bordoB=['#12703f', '#1f8a45'], med=['#1a2f7d', '#22409f', '#132360'], anello=['#fff2cf', '#ffe08a'], quad=['#1546b8', '#2467dc'], c=['#ffc84a', '#ffd873', '#ffb52a']),
}
rng = np.random.default_rng(1208)

def rasterizza(svg, w, h, scala, nome):
    f = f'arte/_{nome}.html'
    open(f, 'w').write(f'<html><body style="margin:0;background:#000">{svg}</body></html>')
    subprocess.run(['node', 'lab/foto.cjs', os.path.abspath(f), os.path.abspath(f'arte/_{nome}.png'), str(w), str(h), str(scala)], check=True)
    im = np.asarray(Image.open(f'arte/_{nome}.png').convert('RGB')).astype(int)
    chiavi = list(COD); pal = np.array([[int(hexc(k)[i:i+2], 16) for i in (1, 3, 5)] for k in chiavi] + [[0, 0, 0]])
    d = ((im[:, :, None, :] - pal[None, None]) ** 2).sum(-1) if im.shape[0] * im.shape[1] < 3e5 else None
    if d is None:
        out = np.zeros(im.shape[:2], int)
        for y in range(0, im.shape[0], 256):
            b = im[y:y+256]; dd = ((b[:, :, None, :] - pal[None, None]) ** 2).sum(-1); q = dd.argmin(-1); out[y:y+256] = np.where(q == len(chiavi), 0, q + 1)
        return out
    q = d.argmin(-1); return np.where(q == len(chiavi), 0, q + 1)

def colora(svg):
    for k in 'obrvaplc': svg = svg.replace(f'fill="{k}"', f'fill="{hexc(k)}"').replace(f'stroke="{k}"', f'stroke="{hexc(k)}"')
    return svg

def lancetta(anno):
    c = lambda k: hexc(k)
    def sagoma(m):
        w = W - 2 * m; a = ARCO - m * 1.0; r = w
        y0 = ARCO
        return f'M{m} {H-m} V{y0} A{W-m*1.0} {W-m*1.0} 0 0 1 {W/2} {m*1.75} A{W-m*1.0} {W-m*1.0} 0 0 1 {W-m} {y0} V{H-m} Z'
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" shape-rendering="crispEdges">'
    s += f'<path d="{sagoma(0)}" fill="{c("filo")}"/><path d="{sagoma(12)}" fill="{c("bordoA")}"/><path d="{sagoma(44)}" fill="{c("filo")}"/><path d="{sagoma(54)}" fill="{c("bg")}"/>'
    ys = [H - 54 - 176 - i * 331 for i in range(5)]
    for i in range(6):
        y = (ys[i] + ys[i-1]) / 2 if 0 < i < 5 else (ys[0] + 176 if i == 0 else ys[4] - 176)
        if i in (0,): continue
        s += f'<g transform="translate({W/2} {y})"><path d="M-104 0 Q-104 -22 -82 -22 Q-60 -22 -60 0 Q-60 22 -82 22 Q-104 22 -104 0Z M104 0 Q104 -22 82 -22 Q60 -22 60 0 Q60 22 82 22 Q104 22 104 0Z" fill="{c("quad")}"/></g>' if i < 5 else ''
    for i, y in enumerate(ys):
        s += f'<circle cx="{W/2}" cy="{y}" r="160" fill="{c("anello")}"/><circle cx="{W/2}" cy="{y}" r="144" fill="{c("med")}"/>'
        s += f'<svg x="{W/2-122}" y="{y-122}" width="244" height="244" viewBox="0 0 100 100" overflow="visible">{colora("".join(x for _, x in SIMBOLI[f"{anno}-{i+1}"][1]))}</svg>'
    # in cima: una stella nel vertice dell'arco
    s += f'<g transform="translate({W/2} 218)"><circle r="56" fill="{c("anello")}"/><circle r="45" fill="{c("med")}"/><path d="M0 -38 L9 -9 L38 0 L9 9 L0 38 L-9 9 L-38 0 L-9 -9 Z" fill="{c("l")}"/></g>'
    return s + '</svg>'

GOCCIA = "M0 -89 C3 -79 9.5 -70 9.5 -61 A9.5 9.5 0 0 1 -9.5 -61 C-9.5 -70 -3 -79 0 -89 Z"   # dentro ogni petalo una goccia, mai un tondo: un tondo in un petalo coricato sembra un occhio
GOCCIA_ = "M0 -83.5 C2.5 -76 7 -68.5 7 -61 A7 7 0 0 1 -7 -61 C-7 -68.5 -2.5 -76 0 -83.5 Z"
PETALO = "M0 -40 C15 -52 15 -80 0 -93 C-15 -80 -15 -52 0 -40 Z"
def vetro(reg, tavole, nome, passo=1.0, sagoma=None, anno_cell=None):
    h, w = reg.shape; S = 2
    lab = np.zeros((h, w), np.int64)
    yy, xx = np.mgrid[0:h, 0:w]
    # suddivisione in pezzi: ogni regione ha la sua grana
    def voronoi(dist, seme, jit=.42):
        r = np.random.default_rng(seme); n = dist
        gx, gy = np.meshgrid(np.arange(-n, w + 2 * n, n), np.arange(-n, h + 2 * n, n * .9))
        gx = gx + (np.arange(gx.shape[0])[:, None] % 2) * n / 2
        pts = np.c_[(gx + r.uniform(-jit, jit, gx.shape) * n).ravel(), (gy + r.uniform(-jit, jit, gy.shape) * n).ravel()]
        return cKDTree(pts).query(np.c_[xx.ravel(), yy.ravel()], workers=4)[1].reshape(h, w)
    gr = {'bg': 40, 'med': 47, 'bordoA': 0, 'anello': 46, 'filo': 58, 'b': 96, 'p': 70, 'a': 96, 'o': 110, 'r': 110, 'v': 110, 'l': 130, 'c': 110, 'quad': 60, 'perla': 60, 'bordoB': 50}
    comp = np.zeros((h, w), np.int64); base = 0
    for k, cod in COD.items():
        m = reg == cod
        if not m.any(): continue
        l, n = ndi.label(m, structure=np.ones((3, 3))); comp[m] = l[m] + base; base += n
    cache = {}
    for k, cod in COD.items():
        m = reg == cod
        if not m.any(): continue
        g = gr[k] or 52; g = int(g * S * passo)
        if g not in cache: cache[g] = voronoi(g, 7 + g)
        lab[m] = comp[m] * 100000 + cache[g][m] + 1
    # pezzetti troppo piccoli: assorbiti nel pezzo più vicino della stessa regione (niente schegge)
    u, inv, cnt = np.unique(lab, return_inverse=True, return_counts=True); inv = inv.reshape(h, w)
    picc = (cnt < (260 * S * S * passo * passo * .35)) & (u > 0)
    if picc.any():
        mp = picc[inv]; val = np.where(mp | (lab == 0), 0, lab)
        for k, cod in COD.items():
            m = reg == cod
            if not (m & mp).any(): continue
            v = np.where(m, val, 0)
            if not (v > 0).any(): continue
            idx = ndi.distance_transform_edt(v == 0, return_distances=False, return_indices=True)
            lab[m & mp] = v[idx[0], idx[1]][m & mp]
    u, inv = np.unique(lab, return_inverse=True); inv = inv.reshape(h, w); n = len(u)
    # colore di ogni pezzo
    r = np.random.default_rng(99)
    primo = np.zeros(n, np.int64); primo[inv.ravel()[::-1]] = np.arange(h * w)[::-1]
    regp = reg.ravel()[primo]; col = np.zeros((n, 3)); inversa = {v: k for k, v in COD.items()}
    for i in range(n):
        if regp[i] == 0: continue
        t = tavole(inversa[regp[i]], primo[i] % w, primo[i] // w)
        c0 = hx(t[r.integers(len(t))]); col[i] = np.clip(c0 * r.uniform(.74, 1.16) + r.normal(0, .015, 3), 0, 1)
    img = col[inv]
    # il vetro soffiato: venature, bolle, luce non uniforme
    def rumore(sx, sy, s): x = ndi.gaussian_filter(np.random.default_rng(s).normal(size=(h, w)), (sy, sx)); return x / x.std()
    ven = 1 + .075 * rumore(3 * S, 26 * S, 1) + .09 * rumore(22 * S, 22 * S, 2) + .035 * rumore(1.2 * S, 1.2 * S, 3)
    img = img * ven[..., None]
    # piombi
    e = np.zeros((h, w), bool)
    e[:, 1:] |= inv[:, 1:] != inv[:, :-1]; e[1:] |= inv[1:] != inv[:-1]
    er = np.zeros((h, w), bool); er[:, 1:] |= reg[:, 1:] != reg[:, :-1]; er[1:] |= reg[1:] != reg[:-1]
    d1 = ndi.distance_transform_edt(~e); d2 = ndi.distance_transform_edt(~er)
    # dentro i simboli i piombi sono più fini e il vetro più chiaro: si devono leggere da lontano
    simb = np.isin(reg, [COD[k] for k in 'obrvaplc']) if nome != 'rosone' else np.zeros((h, w), bool)
    fs, fg = np.where(simb, .55, 1.5) * S * passo, np.where(simb, .9, 2.5) * S * passo
    sottile = np.clip((d1 - fs) / (1.0 * S), 0, 1); grosso = np.clip((d2 - fg) / (1.0 * S), 0, 1)
    patina = np.where(simb, .84 + .16 * np.clip(d1 / (6 * S), 0, 1), .62 + .38 * np.clip(d1 / (9 * S * passo), 0, 1))
    img = img * np.where(simb, 1.22, 1.0)[..., None]
    img = img * patina[..., None] * (sottile * grosso)[..., None]
    a = (reg > 0).astype(float)
    if sagoma is not None: a = sagoma
    out = np.dstack([np.clip(img, 0, 1), a])
    Image.fromarray((out * 255).astype(np.uint8), 'RGBA').save(f'vetri/{nome}.png')
    return n

def fai_anno(y):
    svg = lancetta(y); reg = rasterizza(svg, W, H, 2, f'anno{y}')
    T = {**COMUNI, **ANNI[y]}
    def tav(k, px, py):
        if k == 'bordoA': return T['bordoA'] if (py // 104) % 2 == 0 else T['bordoB']
        return T[k]
    return y, vetro(reg, tav, f'anno-{y}')

def fai_rosone():
    c = hexc; R = 700; L = 1024
    s = f'<svg xmlns="http://www.w3.org/2000/svg" width="{L}" height="{L}" viewBox="-100 -100 200 200" shape-rendering="crispEdges"><circle r="99" fill="{c("filo")}"/><circle r="96" fill="{c("bg")}"/>'
    for i in range(10):
        s += f'<g transform="rotate({i*36})"><path d="M0 -38 C19 -50 19 -82 0 -95 C-19 -82 -19 -50 0 -38 Z" fill="{c("filo")}"/><path d="{PETALO}" fill="{c("c")}"/><path d="{GOCCIA}" fill="{c("filo")}"/><path d="{GOCCIA_}" fill="{c("quad")}"/></g>'
        s += f'<g transform="rotate({i*36+18})"><circle cy="-83" r="8.6" fill="{c("filo")}"/><circle cy="-83" r="6.6" fill="{c("o")}"/><circle cy="-56" r="4.4" fill="{c("perla")}"/></g>'
    s += f'<circle r="38" fill="{c("filo")}"/><circle r="35.5" fill="{c("med")}"/>'
    for i in range(10): s += f'<g transform="rotate({i*36+18})"><circle cy="-28" r="7.6" fill="{c("anello")}"/><circle cy="-28" r="5.6" fill="{c("bordoB")}"/></g>'
    s += f'<circle r="19.5" fill="{c("filo")}"/><circle r="17" fill="{c("a")}"/><path d="M-2.4 -13 H2.4 V-5.6 H9 V-.8 H2.4 V13 H-2.4 V-.8 H-9 V-5.6 H-2.4 Z" fill="{c("l")}"/></svg>'
    reg = rasterizza(s, L, L, 2, 'rosone'); T = dict(COMUNI)
    h, w = reg.shape
    from math import atan2, hypot
    def tav(k, px, py):
        x, y = px - w / 2, py - h / 2; ang = (atan2(y, x) * 180 / pi + 90) % 360
        if k == 'c': i = int(round(ang / 36)) % 10; return ANNI[i % 5 + 1]['c'] + ANNI[i % 5 + 1]['bg'][:2]
        if k == 'bordoB': i = int(round((ang - 18) / 36)) % 10; return ANNI[(i + 2) % 5 + 1]['c']
        if k == 'quad': return ['#ffcf5c', '#f2a71b']
        if k == 'bg': return ['#0c2a78', '#123a9c', '#091f5a', '#1a4bbd']
        if k == 'med': return ['#7d0c1e', '#a01226', '#5c0a18']
        if k == 'anello': return ['#ffcf5c', '#f2a71b']
        return T[k]
    return 'rosone', vetro(reg, tav, 'rosone', passo=.82)

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor as E
    quali = sys.argv[1:] or ['1', '2', '3', '4', '5', 'r']
    with E(3) as ex:
        fs = [ex.submit(fai_rosone) if q == 'r' else ex.submit(fai_anno, int(q)) for q in quali]
        for f in fs: print(*f.result(), 'pezzi di vetro')
