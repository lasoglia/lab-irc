"""Gli smalti delle lezioni: figure disegnate a regioni (SVG) → filo d'oro in rilievo e smalto lucido (cloisonné).
Uso: python smalti.py figure <uscita> [id …]     una figura trasparente per ogni voce di figure/*.py (480×480, WEBP)
     python smalti.py fondi <uscita>             i cinque tondi e i cinque quadri di fondo, uno per anno
     python smalti.py lettere <uscita> ABC…      le iniziali miniate (serve il carattere in LAB_CARATTERE)
     python smalti.py fregi <uscita>             tralcio, cornice e angoli
     python smalti.py foglio <file.png> [id …]   un foglio di prova con le figure sul fondo dell'anno
Le figure stanno in un quadrato 100×100. Colori: o oro in rilievo; b bianco, r rosso, v verde, a azzurro, t turchese, u viola,
g ambra, l giallo luce, m legno, s pelle, p pietra, n notte."""
import sys, os, json, subprocess, glob, importlib.util, tempfile
import numpy as np
from math import cos, sin, pi
from PIL import Image
from scipy import ndimage as ndi
QUI = os.path.dirname(os.path.abspath(__file__))
NODE = os.environ.get('LAB_PLAYWRIGHT', '/opt/node-tools/node_modules/playwright')
SMALTI = dict(b='#f1e7cf', r='#b0121c', v='#0c7a48', a='#0f45b5', t='#0f9fae', u='#6a35b8', g='#e8891a', l='#ffd25a', m='#7b431f', s='#d99b74', p='#a39b92', n='#17152f', o='#d9a437')
CHIAVI = list(SMALTI)
CODICE = {k: (40 + 16 * i, 255 - 18 * i, 30 + (i * 67) % 200) for i, k in enumerate(CHIAVI)}
FONDI = {1: ('#8e1c10', '#d2451d'), 2: ('#0a2f86', '#1f63cf'), 3: ('#3b1c8c', '#6b43cf'), 4: ('#7d0f3f', '#c42b70'), 5: ('#8a4e05', '#d58e12')}
hx = lambda s: np.array([int(s.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], float) / 255
L = 960   # lato di lavoro; si salva a metà
def colora(s):
    for k in CHIAVI: c = '#%02x%02x%02x' % CODICE[k]; s = s.replace(f'fill="{k}"', f'fill="{c}"').replace(f'stroke="{k}"', f'stroke="{c}"')
    return s
def rasterizza(lista, vb='0 0 100 100', w=L, h=L):
    """[(nome, svg)] → {nome: mappa delle regioni}. Un browser solo per tutte."""
    d = tempfile.mkdtemp(); json.dump([[n, f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}" shape-rendering="crispEdges" style="display:block">{colora(s)}</svg>'] for n, s in lista], open(d + '/l.json', 'w'))
    open(d + '/f.cjs', 'w').write("const{chromium}=require(process.argv[4]);const fs=require('fs');(async()=>{const d=process.argv[2],b=await chromium.launch(),[w,h]=process.argv[3].split('x').map(Number),p=await b.newPage({viewport:{width:w,height:h}});for(const[i,[n,s]]of JSON.parse(fs.readFileSync(d+'/l.json')).entries()){await p.setContent('<body style=\"margin:0;background:#000\">'+s+'</body>');await p.screenshot({path:d+'/'+i+'.png'});}await b.close()})()")
    subprocess.run(['node', d + '/f.cjs', d, f'{w}x{h}', NODE], check=True); out = {}
    pal = np.array([(0, 0, 0)] + [CODICE[k] for k in CHIAVI], int)
    for i, (n, _) in enumerate(lista):
        im = np.asarray(Image.open(f'{d}/{i}.png').convert('RGB')).astype(int); u, inv = np.unique(im.reshape(-1, 3), axis=0, return_inverse=True)
        out[n] = ((u[:, None] - pal[None]) ** 2).sum(-1).argmin(1)[inv.ravel()].reshape(im.shape[:2])
    return out
_r = {}
def rumore(h, w, s, seme):
    k = (h, w, s, seme)
    if k not in _r: x = ndi.gaussian_filter(np.random.default_rng(seme).normal(size=(h, w)), s); _r[k] = x / x.std()
    return _r[k]
ORO = [(0, '#2b1503'), (.18, '#6b3d0a'), (.36, '#b97a1c'), (.54, '#e2ad43'), (.70, '#f7d987'), (.84, '#fff7d6'), (1, '#fffdf4')]
def rampa(t, g): x = np.array([a for a, _ in g]); c = np.array([hx(b) for _, b in g]); return np.stack([np.interp(t, x, c[:, i]) for i in range(3)], -1)
def luce(h, forza):
    gy, gx = np.gradient(h); nx, ny = -gx * forza, -gy * forza; q = 1 / np.sqrt(nx * nx + ny * ny + 1); return nx * q, ny * q, q
def smalto(reg, filo=5.2, ombra=True, fondo=None, bordo=True):
    """regioni → RGBA. fondo: (regione 0) colore o None = trasparente."""
    h, w = reg.shape; e = np.zeros((h, w), bool)
    e[:, 1:] |= reg[:, 1:] != reg[:, :-1]; e[1:] |= reg[1:] != reg[:-1]
    d = ndi.distance_transform_edt(~e); iO = CHIAVI.index('o') + 1; oro = reg == iO; pieno = reg > 0
    filo_ = d < filo; metallo = oro | filo_
    # rilievo: il filo è tondo, l'oro pieno è bombato, lo smalto è appena concavo contro il filo
    H = np.where(filo_ & ~oro, np.sqrt(np.clip(1 - (d / filo) ** 2, 0, 1)) * filo * .95, 0.)
    dO = ndi.distance_transform_edt(oro | (filo_ & ndi.binary_dilation(oro, iterations=int(filo) + 1))); R = 15.
    HO = np.sqrt(np.clip(1 - (1 - np.clip(dO / R, 0, 1)) ** 2, 0, 1)) * R * .62; H = np.where(dO > 0, np.maximum(HO, 0), H)
    H = H + .16 * rumore(h, w, 5, 3) * metallo; Hs = ndi.gaussian_filter(H, 1.0)
    nx, ny, nz = luce(Hs, .92); lum = -.46 * nx - .66 * ny + .60 * nz; rim = .5 * nx + .55 * ny + .4 * nz
    t = np.clip(.50 + .62 * (lum - .60) + .10 * np.clip(rim, 0, 1) ** 3, 0, 1); t = t + .55 * np.clip(lum - .90, 0, 1) * 4
    cm = rampa(np.clip(t, 0, 1), ORO); cm *= (1 + .045 * rumore(h, w, 2.2, 5))[..., None]
    # smalto: colore profondo contro il filo, chiaro nel mezzo, granelli e una riga di luce
    base = np.zeros((h, w, 3)); tav = np.array([[0, 0, 0]] + [hx(SMALTI[k]) for k in CHIAVI]); base = tav[reg]
    if fondo is not None: base = np.where((reg == 0)[..., None], fondo, base)
    q = np.clip((d - filo) / 30, 0, 1); q = q * q * (3 - 2 * q)
    base = base * (.66 + .40 * q)[..., None] * (1 + .075 * rumore(h, w, 26, 11) + .05 * rumore(h, w, 1.6, 12))[..., None]
    M = 7 * np.exp(-np.clip(d - filo, 0, None) / 9.); mx, my, mz = luce(ndi.gaussian_filter(M, 1.2), 1.0); sp = np.clip(-.52 * mx - .62 * my + .58 * mz, 0, 1)
    base = base + (np.clip(sp - .80, 0, 1) * 5)[..., None] ** 2 * .42 * np.array([1, .98, .92])
    yy, xx = np.mgrid[0:h, 0:w]; fasc = np.exp(-(((xx / w - .30) * .8 + (yy / h - .22)) / .20) ** 2) * .10; base = base + (fasc * (~metallo))[..., None]
    a_m = np.clip((filo + .8 - d) / 1.6, 0, 1); a_m = np.where(oro, 1, a_m)[..., None]
    rgb = base * (1 - a_m) + cm * a_m
    # ombra del filo sullo smalto
    om = ndi.shift(metallo.astype(float), (4, 3), order=1); om = ndi.gaussian_filter(om, 3.2) * (~metallo); rgb = rgb * (1 - .42 * om)[..., None]
    if fondo is not None: a = np.ones((h, w))
    else:
        a = np.where(pieno, 1., np.clip((filo + .8 - d) / 1.6, 0, 1))
        if ombra:
            s = ndi.gaussian_filter(ndi.shift(a, (9, 5), order=1), 8) * .62; fuori = a < 1; s = np.where(fuori, np.maximum(s, 0), 0); tot = a + s * (1 - a); rgb = np.where(tot[..., None] > 0, rgb * (a / np.maximum(tot, 1e-6))[..., None], 0); a = tot
    return np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)])
def salva(im, f, lato=None, q=84):
    p = Image.fromarray((im * 255 + .5).astype(np.uint8), 'RGBA'); W, H = p.size; p = p.resize((W // 2, H // 2) if not lato else (lato, round(lato * H / W)), Image.LANCZOS)
    if im[..., 3].min() >= 1: p = p.convert('RGB')
    p.save(f, 'WEBP', quality=q, method=6, alpha_quality=90) if f.endswith('.webp') else p.save(f); return os.path.getsize(f)
def figure():
    F = {}
    for f in sorted(glob.glob(QUI + '/figure/*.py')):
        if os.path.basename(f).startswith('_'): continue
        s = importlib.util.spec_from_file_location('fig_' + os.path.basename(f)[:-3], f); m = importlib.util.module_from_spec(s); sys.path.insert(0, QUI + '/figure'); 
        try: s.loader.exec_module(m); F.update(m.FIGURE)
        except Exception as e: print('salto', os.path.basename(f), e, file=sys.stderr)
    return F
unisci = lambda v: ''.join(x if isinstance(x, str) else x[1] for x in v[1])

# ---------- i fondi: smalto trasparente su metallo inciso a mano (basse-taille) ----------
def fondo(anno, tondo=True, lato=L):
    y, x = np.mgrid[0:lato, 0:lato]; u, v = (x + .5) / lato * 2 - 1, (y + .5) / lato * 2 - 1; r = np.hypot(u, v); th = np.arctan2(v, u); c0, c1 = map(hx, FONDI[anno])
    if tondo: R = r; dentro = .855
    else: R = np.maximum(np.abs(u), np.abs(v)); dentro = .885
    inc = np.sin(48 * th + 9 * np.sin(r * 17)) * np.clip(r * 2.2, 0, 1); inc = ndi.gaussian_filter(inc, 1.0)
    k = np.clip(1.08 - r * .95, 0, 1)[..., None]; col = c0 * (1 - k) + c1 * k; col = col * (1 + .13 * inc + .05 * rumore(lato, lato, 26, 21) + .035 * rumore(lato, lato, 1.6, 22))[..., None]
    col = col * (.52 + .48 * np.clip((dentro - R) / .12, 0, 1))[..., None]; fas = np.exp(-(((u + .42) * .8 + (v + .58)) / .34) ** 2) * .13; col = col + fas[..., None]
    # cornice: due cordoni d'oro con le perline in mezzo
    H = np.zeros((lato, lato)); px = lato / 2
    for a, b in ((.955, 1.0), (.855, .885)): m = (R > a) & (R < b); c = (a + b) / 2; H = np.where(m, np.sqrt(np.clip(1 - ((R - c) / ((b - a) / 2)) ** 2, 0, 1)) * (b - a) / 2 * px, H)
    if tondo:
        n = 60; ph = (th / (2 * pi) * n) % 1 - .5; dx = ph * 2 * pi * .920 / n; dd = np.hypot(dx, r - .920); rr = .030
    else:
        n = 34; s = np.where(np.abs(u) > np.abs(v), v, u); ph = ((s + 1) / 2 * n) % 1 - .5; dx = ph * 2 / n; dd = np.hypot(dx, R - .920); rr = .026
    H = np.where((dd < rr) & (H == 0), np.sqrt(np.clip(1 - (dd / rr) ** 2, 0, 1)) * rr * px * .9, H); solco = (R > .885) & (R < .955) & (H == 0)
    nx, ny, nz = luce(ndi.gaussian_filter(H, 1.0), .92); lum = -.46 * nx - .66 * ny + .60 * nz; t = np.clip(.50 + .62 * (lum - .60), 0, 1) + .55 * np.clip(lum - .90, 0, 1) * 4; oro = rampa(np.clip(t, 0, 1), ORO)
    rgb = np.where((H > 0)[..., None], oro, col); rgb = np.where(solco[..., None], hx('#3a2006') * (1 + .1 * inc[..., None]), rgb)
    a = np.clip((1.0 - R) * px, 0, 1) if tondo else np.ones((lato, lato)); return np.dstack([np.clip(rgb, 0, 1), a])
def sopra(b, f): a = f[..., 3:]; return np.dstack([f[..., :3] * a + b[..., :3] * (1 - a), np.maximum(b[..., 3], f[..., 3])])

# ---------- le iniziali miniate e i fregi ----------
def fregio():
    """tralcio orizzontale con una gemma al centro (640×60)"""
    m = S("M318 30 H298", 'o', 4)
    for k in range(4):
        x = 292 - k * 62; g = 1 if k % 2 else -1
        m += S(f"M{x} 30 Q{x-16} {30-g*20} {x-31} 30 T{x-62} 30", 'v', 4.2) + S(spirale(x - 22, 30 + g * 9, 8.5, 90 if g > 0 else 270, 1.1, g), 'v', 3.4)
        m += fogliolina(x - 14, 30 - g * 13, -118 if g > 0 else 118, 13, 'b' if k % 2 else 't') + fogliolina(x - 40, 30 + g * 11, 128 if g > 0 else -128, 13, 't' if k % 2 else 'b') + C(x - 31, 30, 3.4, 'r')
    m += fogliolina(44, 30, 180, 20, 'o') + C(18, 30, 2.6, 'o')
    return m + specchia(m, 320) + P("M320 10 L340 30 L320 50 L300 30 Z", 'o') + P("M320 16.5 L333.500 30 L320 43.5 L306.500 30 Z", 'a') + P("M320 23 L327 30 L320 37 L313 30 Z", 'b')
sys.path.insert(0, QUI + '/figure')
from _forme import *
def pulisci(reg, minimo=900):
    """via le briciole di tralcio tagliate dalla lettera"""
    iO = CHIAVI.index('o') + 1; l, n = ndi.label((reg > 0) & (reg != iO)); cnt = np.bincount(l.ravel()); piccoli = cnt < minimo; piccoli[0] = False; reg = reg.copy(); reg[piccoli[l]] = 0; return reg
def glifo(font, ch, x0, y0, w, h):
    from fontTools.pens.svgPathPen import SVGPathPen; from fontTools.pens.boundsPen import BoundsPen; from fontTools.pens.transformPen import TransformPen
    gs=font.getGlyphSet(); cm=font.getBestCmap(); nn=[cm[ord(c)] for c in ch]; av=[0]
    for n in nn[:-1]: av.append(av[-1]+gs[n].width*.86)
    b=BoundsPen(gs)
    for n,a in zip(nn,av): gs[n].draw(TransformPen(b,(1,0,0,1,a,0)))
    X0,Y0,X1,Y1=b.bounds; k=min(w/(X1-X0),h/(Y1-Y0)); dx=x0+(w-(X1-X0)*k)/2-X0*k; dy=y0+(h+(Y1-Y0)*k)/2+Y0*k
    p=SVGPathPen(gs)
    for n,a in zip(nn,av): gs[n].draw(TransformPen(p,(k,0,0,-k,dx+a*k,dy)))
    return p.getCommands()
def spirale(x,y,r,a0,giri,verso=1,n=40,r1=.12):
    pts=[]
    for i in range(n+1):
        t=i/n; a=(a0+verso*360*giri*t)*pi/180; q=r*(1-(1-r1)*t); pts.append((x+q*cos(a),y+q*sin(a)))
    return "M"+"L".join(f"{a:.1f} {b:.1f}" for a,b in pts)
def fogliolina(x,y,a,L,f,w=.42): return gira(P(f"M{x} {y} Q{x+L*.35:.1f} {y-L*w:.1f} {x+L} {y} Q{x+L*.35:.1f} {y+L*w:.1f} {x} {y} Z",f),a,x,y)
def trifoglio(x,y,a,L,f): return ''.join(fogliolina(x,y,a+d,L*(1 if d==0 else .8),f) for d in (-48,0,48))
def tralcio():
    s=''
    for sx,sy,c1,c2 in ((0,0,'b','t'),(1,0,'t','b'),(0,1,'t','b'),(1,1,'b','t')):
        q=S(spirale(24,24,15,100,1.35),'v',3.4)+S("M21 39 Q14 50 21 61",'v',3.4)+S("M39 21 Q50 14 61 21",'v',3.4)
        q=S(spirale(23,23,14,95,1.4),'v',3.2)+trifoglio(23,23,-45,8.5,c1)+fogliolina(11,37,115,10,c2)+fogliolina(37,11,-25,10,c2)+C(12,12,2.6,'r')
        if sx: q=specchia(q)
        if sy: q=f'<g transform="translate(0 100) scale(1 -1)">{q}</g>'
        s+=q
    s+=S("M22 37 Q12 50 22 63",'v',3.2)+S("M78 37 Q88 50 78 63",'v',3.2)+S("M37 22 Q50 12 63 22",'v',3.2)+S("M37 78 Q50 88 63 78",'v',3.2)
    s+=''.join(C(x,y,2.8,'r') for x,y in ((17,50),(83,50),(50,17),(50,83)))
    return s
def lettera(font,ch,lato=62):
    m=(100-lato)/2; g=glifo(font,ch,m,m,lato,lato); return tralcio()+f'<path d="{g}" fill="#000" stroke="#000" stroke-width="7" stroke-linejoin="round"/>'+P(g,'o')
def composta(f, anno, lato=300):
    B = fondo(anno, False); k=790; z=np.zeros((960,960,4)); m=(960-k)//2; z[m:m+k,m:m+k]=np.asarray(Image.fromarray((f*255).astype(np.uint8),'RGBA').resize((k,k),Image.LANCZOS))/255
    return Image.fromarray((sopra(B,z)*255).astype(np.uint8),'RGBA').resize((lato,lato),Image.LANCZOS)

if __name__ == '__main__':
    modo, dest = sys.argv[1], sys.argv[2]
    if modo == 'figure':
        F = figure(); ids = sys.argv[3:] or list(F); os.makedirs(dest, exist_ok=True); R = rasterizza([(i, unisci(F[i])) for i in ids]); tot = 0
        os.makedirs(dest + '/p', exist_ok=True)
        for i in ids:
            tot += salva(smalto(R[i]), f'{dest}/{i}.webp', q=82); Image.open(f'{dest}/{i}.webp').convert('RGBA').resize((112, 112), Image.LANCZOS).save(f'{dest}/p/{i}.webp', 'WEBP', quality=80, method=6, alpha_quality=85)   # la copia piccola, per gli elenchi
        print(len(ids), 'figure ·', tot // 1024, 'KB')
    if modo == 'fondi':
        os.makedirs(dest, exist_ok=True)
        for a in FONDI: print(a, salva(fondo(a), f'{dest}/tondo-{a}.webp') // 1024, salva(fondo(a, False), f'{dest}/quadro-{a}.webp') // 1024, 'KB')
    if modo == 'foglio':
        F = figure(); ids = sys.argv[3:] or list(F); R = rasterizza([(i, unisci(F[i])) for i in ids], w=480, h=480); n = min(8, max(4, int(len(ids) ** .5 + .99))); c = 236; from PIL import ImageDraw
        o = Image.new('RGB', (n * c, -(-len(ids) // n) * (c + 22)), (21, 19, 32)); g = ImageDraw.Draw(o); B = {a: fondo(a, lato=480) for a in FONDI}
        for j, i in enumerate(ids):
            f = smalto(R[i], filo=2.7); z = np.zeros((480, 480, 4)); k = 340; f_ = np.asarray(Image.fromarray((f * 255).astype(np.uint8), 'RGBA').resize((k, k), Image.LANCZOS)) / 255; m = (480 - k) // 2; z[m:m + k, m:m + k] = f_
            p = Image.fromarray((sopra(B[j % 5 + 1], z) * 255).astype(np.uint8), 'RGBA').resize((c - 12, c - 12), Image.LANCZOS); x, y = (j % n) * c + 6, (j // n) * (c + 22) + 4; o.paste(p, (x, y), p); g.text((x + 8, y + c - 12), i[:34], fill=(230, 220, 200))
        o.save(dest); print(o.size)
    if modo == 'lettere':
        from fontTools.ttLib import TTFont
        os.makedirs(dest, exist_ok=True); f = TTFont(os.environ['LAB_CARATTERE']); L_ = sys.argv[3:]; nome = lambda x: x.replace('«', '_'); R = rasterizza([(x, lettera(f, x, 66 if len(x) == 1 else 74)) for x in L_])
        print({x: salva(smalto(pulisci(R[x]), filo=4.6), f'{dest}/iniziale-{nome(x)}.webp', 400) // 1024 for x in L_}, 'KB')
    if modo == 'fregi':
        os.makedirs(dest, exist_ok=True); R = rasterizza([('t', fregio())], '0 0 640 60', 1920, 180); print('tralcio', salva(smalto(R['t'], filo=3.4), f'{dest}/tralcio.webp', 1280) // 1024, 'KB')
        q = fondo(3, False); y, x = np.mgrid[0:L, 0:L]; r = np.maximum(np.abs((x + .5) / L * 2 - 1), np.abs((y + .5) / L * 2 - 1)); q[..., 3] = np.clip((r - .856) * L / 2, 0, 1); print('cornice', salva(q, f'{dest}/cornice.webp', 480) // 1024, 'KB')
