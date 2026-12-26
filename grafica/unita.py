"""Gli oggetti delle unità, rifatti con superfici e modelli veri (banco.py, arredi.py, carte.py): uno per unità, sul basamento
di pietra davanti alla vetrata dell'anno. Dalla stessa forma nascono l'immagine e la nicchia vuota (qui) e il modello leggero che si gira sul sito (forno.py).
Uso: python unita.py <render|nicchia|tutto> <cartella> <campioni> <scala%> <id> [<id> …]   (1-1 … 5-5; 0-1 … 0-5 = Accoglienza)"""
import sys, os, time, json, math, random
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
from math import pi, sin, cos, sqrt, atan2, radians as rad
import oggetti as G, banco as B
from banco import *
from banco import _piatto
from arredi import *
import scene as SC
O, VISTA = {}, {}
B.SUP.update(ferrochiaro=('rust_coarse_01', .8, '#c3c8d2', .20, 1.25, .8, .50, .35), quercia=('medieval_wood', 1.5, '#e6b98a', 1.0, 1.25, 0, 1, .6), trave=('medieval_wood', 1.5, '#e6b98a', 1.0, 1.25, 0, 1, .6, (0, 90, 0)), traversa=('medieval_wood', 1.5, '#e6b98a', 1.0, 1.25, 0, 1, .6, (90, 0, 0)), persiana=('weathered_planks', 2.2, '#2f6f46', 0, 2.1, 0, .8, .5), assi=('weathered_planks', 1.7, '#c98d58', 1.0, 1.15, 0, .9, .5), bronzoantico=('rust_coarse_01', 1.2, '#cf8a4a', .15, 1.55, .92, .50, .22), scoria=('rock_face', 1.3, '#b7a894', .35, 1.05, 0, 1, .8), pietrachiara=('old_sandstone_02', 1.4, '#f3ead9', .25, 1.75, 0, 1, .5))
G.MAT.update(smaltonotte=('#0e3f86', 0, .10, 0, .35), raso=('#a3121b', 0, .30, 0, .06), rosarossa=('#b3142c', 0, .42, 0, .28), rosascuro=('#7d0a1c', 0, .45, 0, .25), rasooro=('#c8952e', .55, .30, 0, .06), cartavelina=('#f6efe0', 0, .8, 0, .05), pianeta=('#d3a777', 0, .7, 0, .1), pcb=('#0f4a35', 0, .42, 0, .22), oroliscio=('#f0c05a', 1, .18, 0, 0))
def unita(*ids, **v):
    def d(f):
        for i in ids: O[i] = f; VISTA[i] = v
        return f
    return d
def con(**al):
    """in questo oggetto un materiale ne sostituisce un altro (si azzera al prossimo)"""
    for k, v in al.items():
        if v in B.SUP: B.SUP[k] = B.SUP[v]
        else: B.SUP.pop(k, None); G.MAT[k] = G.MAT[v]
def sfondo(poly, y, nome, forza=1.0, file=None, taglio=(0, 0, 1, 1)):
    """un'immagine accesa ritagliata sul profilo di un'apertura (porta, finestra). taglio: da dove parte e quanto prende dell'immagine"""
    x0, x1, z0, z1 = min(p[0] for p in poly), max(p[0] for p in poly), min(p[1] for p in poly), max(p[1] for p in poly); k = f'sfondo {nome} {forza}'; m = bpy.data.materials.get(k)
    if not file: stampa(nome)
    o = mesh([(x, y, z) for x, z in poly], [tuple(range(len(poly)))], 'carta'); B._uv(o.data, [(taglio[0] + taglio[2] * (x - x0) / (x1 - x0), taglio[1] + taglio[3] * (z - z0) / (z1 - z0)) for x, z in poly])
    if not m: m, N, L, q = nodi(k); e = N.new('ShaderNodeEmission'); t = N.new('ShaderNodeTexImage'); t.image = immagine(LAV + (file or f'carte/{nome}.png')); L.new(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = forza; L.new(e.outputs[0], q.inputs[0])
    o.data.materials.clear(); o.data.materials.append(m); o['mat'] = 'luce'; o.visible_shadow = False; return o
# oltre le porte e la finestra c'è un paesaggio vero, ogni volta diverso: un pezzo di panorama di Poly Haven (CC0). Dove guarda (0–1 del giro), quanti gradi sopra l'orizzonte, quanti di campo, in che punto della larghezza cade il centro, quanta luce
PANORAMI = {'0-1': ('champagne_castle_1', .44, 4, 46, .74, 1.15), '0-2': ('flower_road', .65, 6, 46, .68, 1.2), '0-3': ('ehingen_hillside', .29, 2, 46, .6, 1.4), '0-4': ('sunset_meadow_path', .505, 5, 46, .72, 1.2), '0-5': ('citrus_orchard_road', .49, 10, 46, .70, 1.35), '5-2': ('lilienstein', .92, 5, 56, .72, 1.25)}
def paesaggio(poly, y, w=800):
    """la vista oltre la soglia dell'oggetto che si sta costruendo"""
    import numpy as np; from PIL import Image
    n, giro, su, largo, px, forza = PANORAMI[G.ORA]; f = f'ph/h/vista-{G.ORA}.jpg'; q = [max(p[i] for p in poly) - min(p[i] for p in poly) for i in (0, 1)]; h = round(w * q[1] / q[0])
    if not os.path.exists(LAV + f) or os.path.getmtime(LAV + f) < os.path.getmtime(__file__):
        Image.MAX_IMAGE_PIXELS = None; A = np.asarray(Image.open(LAV + f'ph/h/{n}.jpg').convert('RGB').resize((4096, 2048), Image.LANCZOS), np.float32); W, H = 4096, 2048; k = w / 2 / math.tan(rad(largo) / 2); s = rad(su)
        X, Y = np.meshgrid(np.arange(w) + .5 - w * px, h / 2 - .5 - np.arange(h)); D = np.stack([X, k * cos(s) - Y * sin(s), k * sin(s) + Y * cos(s)], -1); D /= np.linalg.norm(D, axis=-1, keepdims=True)
        u = (np.arctan2(D[..., 0], D[..., 1]) / (2 * pi) + giro) % 1 * W - .5; v = np.clip((.5 - np.arcsin(D[..., 2]) / pi) * H - .5, 0, H - 1.001); i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = (u - i)[..., None], (v - j)[..., None]; P = lambda i, j: A[j, i % W]
        Image.fromarray(((P(i, j) * (1 - a) + P(i + 1, j) * a) * (1 - b) + (P(i, j + 1) * (1 - a) + P(i + 1, j + 1) * a) * b).clip(0, 255).astype(np.uint8)).save(LAV + f, quality=94)
    return sfondo(poly, y, 'paesaggio ' + G.ORA, forza, f)
def lettere(t, alto, m, sp=.02, font='Cinzel', b=.004):
    """una scritta in rilievo, in piedi, centrata in basso all'origine"""
    c = bpy.data.curves.new('t', 'FONT'); c.body = t; c.font = bpy.data.fonts.load(LAV + f'caratteri/{font}.ttf', check_existing=True); c.extrude = sp / 2; c.bevel_depth = b; c.bevel_resolution = 1; c.align_x = 'CENTER'; o = bpy.data.objects.new('t', c); G.COLL.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); G.COLL.objects.unlink(o)
    v = [q.co for q in me.vertices]; y0, y1 = min(q.y for q in v), max(q.y for q in v); x0, x1 = min(q.x for q in v), max(q.x for q in v); k = alto / (y1 - y0)
    for q in me.vertices: q.co = Vector(((q.co.x - (x0 + x1) / 2) * k, -q.co.z, (q.co.y - y0) * k))
    o = bpy.data.objects.new('lettera', me); G.COLL.objects.link(o); return metti(o, m)
def disco(nome, r, z, ruv=.5, n=72, lum=0):
    """un disegno tondo, disteso"""
    v = [(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z) for i in range(n)]; me = bpy.data.meshes.new('d'); me.from_pydata(v, [], [tuple(range(n))]); B._uv(me, [(.5 + .5 * x / r, .5 + .5 * y / r) for x, y, _ in v]); me.materials.append(stampa(nome, ruv, lum)); o = bpy.data.objects.new('d', me); G.COLL.objects.link(o); o['mat'] = 'carta'; return o
def palla(nome, r, nu=64, nv=32, ruv=.7, lum=0):
    """una sfera con il disegno avvolto attorno"""
    v, uv, f = [], [], []
    for j in range(nv + 1):
        for i in range(nu + 1): a, b = 2 * pi * i / nu, pi * j / nv - pi / 2; v.append((r * cos(b) * cos(a), r * cos(b) * sin(a), r * sin(b))); uv.append((i / nu, j / nv))
    f = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]; me = bpy.data.meshes.new('p'); me.from_pydata(v, [], f); B._uv(me, uv); me.materials.append(stampa(nome, ruv, lum)); o = bpy.data.objects.new('palla', me); G.COLL.objects.link(o); o['mat'] = 'carta'
    for p in me.polygons: p.use_smooth = True
    return o
def cespo(cose, x, y, z=0, r=.12, n=6, seme=1, k=1.0, **a):
    """un ciuffo d'erba o di fiori attorno a un punto"""
    R = random.Random(seme); return semina(cose, n, lambda _: (x + r * R.gauss(0, .5), y + r * R.gauss(0, .5)), seme, k, 14, lambda *_: z, **a)
ERBA = [('grass_medium_01', q) for q in ('small_a', 'small_b', 'mid_b', 'mid_c')]
def punti(P, r0, r1, seme=1, colori=(('#fff2d0', 14), ('#ffd79a', 9), ('#bcd6ff', 9))):
    """stelle: puntini accesi, qualcuno più grande"""
    R = random.Random(seme); M = [luminoso(c, f) for c, f in colori]; return [sfera(*p, r0 + (r1 - r0) * R.random() ** 4, R.choice(M), n=8) for p in P]

def lanterna(x, y, z, h=.5, rz=0, m='legnoscuro', k=1.0):
    """una lanterna di legno e vetro, con la candela accesa"""
    w = h * .42; g = [box(0, 0, 0, w * 1.16, w * 1.16, h * .055, m, .006), box(0, 0, h * .055, w * 1.0, w * 1.0, h * .03, m, .004), box(0, 0, h * .66, w * 1.14, w * 1.14, h * .045, m, .006)] + [box(a * w * .45, b * w * .45, h * .06, w * .10, w * .10, h * .62, m, .003) for a in (-1, 1) for b in (-1, 1)] + [T(box(0, 0, 0, w * .84, .004, h * .58, vetrofine('vetrolanterna', riflesso=.7), 0), (0, -w * .44, h * .08), (0, 0, 0)), T(box(0, 0, 0, .004, w * .84, h * .58, vetrofine('vetrolanterna', riflesso=.7), 0), (w * .44, 0, h * .08)), T(box(0, 0, 0, .004, w * .84, h * .58, vetrofine('vetrolanterna', riflesso=.7), 0), (-w * .44, 0, h * .08))]
    g += [lathe([(w * .60, h * .70), (w * .42, h * .76), (w * .20, h * .80), (w * .16, h * .86), (.001, h * .87)], 'ferrovecchio', n=4, liscio=False, chiuso=False)]; T(g[-1], rot=(0, 0, 45)); g.append(T(anello(h * .10, h * .010, 'ferrovecchio', 28, 6), (0, 0, h * .94), (90, 0, 20))); g += candela(0, 0, h * .085, h * .26, h * .062, True, seme=3, luce=1.1 * k, s=h * .85); return T(g, (x, y, z), (0, 0, rz)) or g
# ================= accoglienza =================
@unita('0-1', '0-2', '0-3', '0-4', '0-5')
def porta():
    """la porta aperta: un arco di pietra, le assi, la lanterna; oltre la soglia, un sentiero"""
    A = lambda d: acuto(0, .12, 1.04, .78, 16, d)
    for d0, d1, y0, y1, m in ((.36, .235, -.04, .26, 'arenaria'), (.245, .12, -.13, .20, 'pietrachiara'), (.13, 0, -.05, .22, 'arenaria')): cornice(A(d0), A(d1), y0, y1, m, .014)
    cornice(A(.262), A(.226), -.165, -.12, 'pietrachiara', .010); cornice(A(.40), A(.355), -.075, -.02, 'pietrachiara', .012)
    for s in (-1, 1): lathe([(.082, .12), (.082, .165), (.062, .195), (.070, .225), (.046, .255), (.045, .80), (.058, .82), (.050, .85), (.078, .93), (.090, .96), (.090, 1.0), (.001, 1.0)], 'pietrachiara', s * .70, -.17, 28, chiuso=False)
    box(0, -.20, 0, 2.35, 1.10, .06, 'pietra', .018); box(0, -.12, .06, 1.96, .84, .06, 'arenaria', .018); paesaggio(A(0), .19); lampada(.02, .10, .75, 9, '#ffe0a8', .2); lampada(.05, -.30, .55, 3.5, '#ffd9a0', .2)
    p = [estrudi(acuto(0, .0, 1.01, .77, 16, 0), -.03, .03, 'assi', .006)]; sag = lambda x: .77 + sqrt(max(0, 1.01 ** 2 - (.505 + abs(x)) ** 2)) - .03
    for k in range(-2, 3): p.append(box(k * .182 + (.0 if k else 0), -.031, .02, .010, .006, sag(k * .182) - .04, 'nero', 0))
    for z in (.26, .82):
        p += [box(-.09, -.042, z, .78, .016, .062, 'ferrovecchio', .005)] + [T(lathe([(.001, 0), (.036, .012), (.001, .055)], 'ferrovecchio', n=4, liscio=False, chiuso=False), (.32, -.042, z + .031), (0, 90, 0))]; p += [sfera(x, -.052, z + .031, .014, 'ferrovecchio', n=10) for x in (-.42, -.24, -.06, .12, .26)]
    p += [T(anello(.062, .012, 'ottonevecchio', 28, 8), (.39, -.070, .60), (82, 0, 0)), T(lathe([(.05, 0), (.045, .012), (.02, .03), (.001, .034)], 'ottonevecchio', n=24, chiuso=False), (.39, -.032, .665), (90, 0, 0))]
    T(p, (.505, 0, .125)); T(p, rot=(0, 0, -64)); T(p, (-.505, .02, 0))
    vaso(1.00, -.38, .06, .20, 4); lanterna(-.98, -.46, .06, .56, 22)

# ================= primo anno =================
@unita('1-1', el=43)
def labirinto():
    """l'uomo che cerca oltre: il labirinto, il filo d'oro, la lanterna accesa nel mezzo"""
    lathe([(1.24, 0), (1.25, .05), (1.20, .09), (1.17, .10), (.0001, .10)], 'pietrascura', n=120, chiuso=False); o = lathe([(1.13, .102), (.0001, .102)], 'ghiaia', n=90, chiuso=False)
    for i, (R, g, ap) in enumerate([(1.06, 270, 16), (.86, 70, 20), (.67, 215, 24), (.48, 20, 32)]):
        n = 90; pts = [rad(g + ap / 2 + (360 - ap) * k / n) for k in range(n + 1)]; t = .046
        v = [((R + s * t) * cos(a), (R + s * t) * sin(a), z) for a in pts for s in (-1, 1) for z in (.1, .245)]; f = []
        for k in range(n): b = 4 * k; f += [(b, b + 1, b + 5, b + 4), (b + 2, b + 6, b + 7, b + 3), (b + 1, b + 3, b + 7, b + 5)]
        f += [(0, 2, 3, 1), (4 * n, 4 * n + 1, 4 * n + 3, 4 * n + 2)]; smussa(mesh(v, f, 'pietrachiara'), .012)
        v = [((R + s * .062) * cos(a), (R + s * .062) * sin(a), z) for a in pts for s in (-1, 1) for z in (.240, .272)]; smussa(mesh(v, f, 'arenaria'), .010)
    for a, r0, r1 in [(110, .86, 1.06), (300, .67, .86), (60, .48, .67)]: T(box((r0 + r1) / 2, 0, .1, r1 - r0 - .05, .09, .145, 'pietrachiara', .01), rot=(0, 0, a))
    p = [(1.32, 268), (.96, 268), (.96, 180), (.96, 90), (.96, 72), (.765, 70), (.765, 10), (.765, -70), (.765, -144), (.575, -146), (.575, -220), (.575, -300), (.575, -338), (.33, -341), (.30, -372)]; q = []
    for (r0, a0), (r1, a1) in zip(p, p[1:]):
        s = max(2, int(abs(a1 - a0) / 5)); q += [((r0 + (r1 - r0) * i / s) * cos(rad(a0 + (a1 - a0) * i / s)), (r0 + (r1 - r0) * i / s) * sin(rad(a0 + (a1 - a0) * i / s)), .122) for i in range(s)]
    q[0:3] = [(q[0][0], q[0][1], .03), (q[1][0], q[1][1] - .04, .11), (q[2][0], q[2][1], .122)]; tubo(q, .012, 'oroliscio', n=7); T(rocchetto('oro', .22, .085), (.10, -1.40, .05), (82, 0, 30))
    lanterna(0, .02, .10, .62, 18, k=1.5)
    for i, a in enumerate((205, 238, 316, 338, 18, 62, 118, 158)): cespo(ERBA, 1.17 * cos(rad(a)), 1.17 * sin(rad(a)), .09, .10, 5, 3 + i, .75, tinta='#d8e29a', val=1.7)
    for i, (a, R) in enumerate(((222, 1.06), (330, 1.06), (40, 1.06), (140, 1.06), (170, .86))): fronda([Vector(((R + s_) * cos(rad(a + d)), (R + s_) * sin(rad(a + d)), z_)) for d in range(-11, 12, 2) for s_, z_ in ((.055, .14), (.06, .22), (0, .275), (.055, .27))], 260, .050, .020, ('fogliascura', 'foglia', 'ficoverde'), (.014, .014, .022), i, 0)
@unita('1-2')
def tenda_abramo():
    """Israele: una tenda nel deserto, e un cielo di stelle da contare (Gen 15,5)"""
    f = onde(.03, 1.6, 9); T(lathe([(1.42, 0), (1.36, .035), (1.10, .05), (.0001, .055)], 'scavo', n=80, chiuso=False)); W, D, n = 1.10, .74, 44; pali = [(-.78, -.50, .74), (0, -.54, 1.02), (.78, -.50, .74), (-.80, .50, .60), (0, .56, .78), (.80, .50, .60), (0, 0, 1.16)]
    def z(x, y):
        s = t = 0
        for a, b, h in pali: d = (x - a) ** 2 + (y - b) ** 2 + .004; w = 1 / d ** 1.15; s += w * h; t += w
        d = min(sqrt((x - a) ** 2 + (y - b) ** 2) for a, b, _ in pali); return s / t - .10 * (1 - math.exp(-d * 3.2)) - .22 * max(0, abs(x) - .80) - .16 * max(0, abs(y) - .52)
    v = [(x, y, z(x, y)) for j in range(n + 1) for i in range(n + 1) for x, y in [((i / n * 2 - 1) * W, (j / n * 2 - 1) * D)]]; F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    strisce = lambda q: (q[0] % (n + 1)) // 4 % 3 == 1; spesso(mesh(v, [q for q in F if not strisce(q)], 'telanera', True), .012); spesso(mesh(v, [q for q in F if strisce(q)], 'telachiara', True), .012)
    def telo(P, m, pieghe=7, amp=.022, h0=.055):
        v = []; k = 60
        for i in range(k + 1):
            u = i / k * (len(P) - 1); a = min(len(P) - 2, int(u)); x, y = [P[a][q] + (P[a + 1][q] - P[a][q]) * (u - a) for q in (0, 1)]; dx, dy = P[a + 1][0] - P[a][0], P[a + 1][1] - P[a][1]; L = sqrt(dx * dx + dy * dy); o = amp * sin(i / k * 2 * pi * pieghe)
            for j in range(7): t = j / 6; v.append((x - dy / L * o * (1 - .6 * t), y + dx / L * o * (1 - .6 * t), h0 + (z(x, y) - .012 - h0) * t))
        spesso(mesh(v, [(7 * i + j, 7 * i + 7 + j, 7 * i + 8 + j, 7 * i + 1 + j) for i in range(k) for j in range(6)], m, True), .010)
    telo([(-.98, -.56), (-1.0, .58), (1.0, .58), (.98, -.56)], 'telachiara', 16); telo([(.98, -.58), (.44, -.60)], 'telachiara', 5); telo([(-.98, -.58), (-.60, -.60)], 'telachiara', 4)
    for a, b, h in pali: cil(a, b, .04, h + (.05 if b < .1 else -.03), .016, 'legno', .012, n=10)
    for x, y in ((-1.10, -.74), (-.40, -.74), (.40, -.74), (1.10, -.74), (-1.10, .74), (1.10, .74)): X, Y = x * 1.16 + (.0 if abs(x) > 1 else 0), y * 1.42; corda([(x, y, z(x, y)), (X, Y, .05)], .006, 'iuta'); T(cil(0, 0, 0, .10, .013, 'legno', n=8), (X, Y, .02), (0, 0, 0))
    T(stuoia('tappeto', .98, .62), (-.05, -.12, .062), (0, 0, 3)); cuscino(-.52, .10, .07, .36, .32, .12, 'damascorosso', rz=16); cuscino(.40, .20, .07, .34, .30, .12, 'damasco', rz=-20); T(brocca(.30, 'argilla'), (.60, -.22, .07), (0, 0, 40)); T(lucerna(.085, 'argilla', True, .9), (-.04, -.10, .08), (0, 0, 30)); lampada(-.02, .0, .45, 3.0, '#ffb060', .08)
    T(ciotola(.10, 'argilla'), (.22, -.22, .075)); T(pane(.085, seme=2), (.10, .10, .075)); [ph('namaqualand_stones_01', x, y, .02, 40 * i, k=2.2, pezzo=p) for i, (x, y, p) in enumerate(((-1.18, -.50, '_a'), (1.16, -.40, '_b'), (-.30, -.98, '_c'), (.86, -.92, '_c'), (1.28, .1, '_d')))]
    R = random.Random(11); P = []
    while len(P) < 170: a = R.uniform(.06 * pi, .94 * pi); q = R.uniform(1.28, 1.95); P.append((1.12 * q * cos(a) * .78, R.uniform(-.25, .45), .42 + q * sin(a) * .95))
    punti(P, .0028, .0125, 4, (('#ffe3a8', 5.5), ('#ffcf7a', 4), ('#c9dcff', 4.5)))
B.SUP.update(telanera=('hessian_230', .40, '#5a4334', .5, .95, 0, 1, .7), telachiara=('hessian_230', .40, '#e6d3ac', .5, 1.5, 0, 1, .7))
@unita('1-3', el=24)
def bibbia():
    """la Bibbia si impara a leggere: non un libro solo ma una biblioteca"""
    T(libro(1.16, 1.62, .20, 'cuoioblu'), (-.80, .62, 0), (0, 0, -86)); g = libro(1.10, 1.52, .17, 'cuoioverde'); T(g, (-.74, .54, .20), (0, 0, -93)); T(libro(1.02, 1.42, .15, 'cuoio'), (-.70, .52, .37), (0, 0, -84)); T(libro_aperto('genesi1', 'genesi2', .66, .92, .13, 'cuoiorosso'), (.0, .0, .525), (0, 0, 3))
    nastro([(.01, .30, .685), (.02, .0, .668), (.0, -.30, .664), (.02, -.485, .60), (.04, -.60, .42), (.0, -.72, .20), (.06, -.84, .03), (.16, -.96, .014)], .045, 'nastro', su=(0, .3, 1))
    T(occhiali(), (.62, -.86, 0), (0, 0, -16)); T(rotolo(.78, .070, 'papiro', 0, 'legnoscuro'), (-.88, -.72, 0), (0, 0, 24)); T(sigillo(.055, segno='croce'), (-.88, -.795, .075), (68, 0, 24)); SC.candelabro(1.06, .28, .74); T(penna(.80), (-.36, -.92, .02), (0, 0, 8))
@unita('1-4')
def giustizia():
    """regole, potere, giustizia: le dieci parole pesano più della corona"""
    g, a, b = bilancia(1.62, 1.86, 6.5, 'ottone', 1.42, .60); a, b = Vector(a), Vector(b); corona(a.x, a.y, a.z + .014, .185, 'oro', .19)
    for s, n in ((-1, 'tavola_sx'), (1, 'tavola_dx')): q = [smussa(estrudi(tondo(0, 0, .142, .330, 22), -.034, .034, 'pietrachiara'), .012), B.pannello(n, .245, .385, 0, -.0355, .018)]; T(q, (b.x + s * .147, b.y - .01, b.z + .014), (-7, 0, -s * 5))
    T(libro(.62, .86, .13, 'cuoiorosso'), (-1.10, -.10, 0), (0, 0, -28)); T(rotolo(.66, .062, 'papiro', 0), (-.72, -.40, .13), (0, 0, 66)); T(sigillo(.05, segno='giglio'), (-.665, -.39, .205), (52, 0, 66)); mucchio(12, .62, -.62, 0, .065, .22, 'argento', 'ril-corona', 5, 3); mucchio(6, .98, -.42, 0, .058, .13, 'oro', 'ril-corona', 6, 2); T(penna(.74), (.05, -.86, .02), (0, 0, 12))
@unita('1-5', el=27)
def tavola():
    """dignità, appartenenza e cura: una tavola rotonda e sedie tutte diverse; c'è posto anche per chi arriva su ruote"""
    k = .92; t = ph('round_wooden_table_01', 0, .02, 0, 20, k=k); z = quota(t); S = [('painted_wooden_chair_02', None, None), ('wooden_stool_01', None, None), ('SchoolChair_01', None, None), ('wheelchair_01', None, None), ('painted_wooden_chair_01', None, None), ('folding_wooden_stool', None, None)]
    for i, (n, a, b) in enumerate(S): g = -90 + 60 * i + 30; r = 1.02 if n == 'wheelchair_01' else .98 if 'stool' not in n else .90; ph(n, r * cos(rad(g)), .02 + r * sin(rad(g)), 0, g - 90 + GIRO.get(n, 0), k=k)
    T(pane(.17, seme=4, alto=.6), (-.02, .06, z), (0, 0, 20)); R = random.Random(3)
    for i in range(6): a = rad(-60 + 60 * i); x, y = .39 * cos(a), .02 + .39 * sin(a); T(lathe([(.001, .004), (.055, .004), (.088, .016), (.092, .013), (.058, 0), (.001, 0)], ('ceramica', 'smaltobianco', 'argilla')[i % 3], n=36, chiuso=False), (x, y, z)); b = a + .42; T(lathe([(.020, 0), (.026, .065), (.0235, .065), (.018, .006), (.001, .006)], ('ambra', 'azzurroliquido', 'smeraldo')[i % 3], n=20, chiuso=False), (.40 * cos(b), .02 + .40 * sin(b), z))
    T(brocca(.22, 'argilla'), (.17, .19, z), (0, 0, 40)); T(ciotola(.085, 'smaltonotte'), (-.20, -.13, z)); [ph('food_apple_01', -.20 + x, -.13 + y, z + .035 + q, 30 * i, k=.72) for i, (x, y, q) in enumerate(((-.035, .01, 0), (.035, .015, 0), (0, -.035, .005), (.0, .005, .05)))]
GIRO = {}

# ================= secondo anno =================
@unita('2-1')
def papiro_lente():
    """Gesù, quali tracce: un papiro greco sul leggio e la lente di chi controlla le fonti"""
    base = [box(0, .0, -.05, 1.86, 1.30, .05, 'legno', .014)]; v = foglio('papiro_gv', 1.66, None, .012, (.05, .03), seme=4); base += [T([spesso(v, .010)], (0, .02, .018))]
    for x, y in ((-.78, .50), (.78, .50), (-.78, -.46), (.78, -.46)): base.append(T(lathe([(.030, 0), (.032, .012), (.012, .022), (.001, .024)], 'ottone', n=20, chiuso=False), (x, y, .012)))
    R = .37; len_ = [T(anello(R, .030, 'ottone', 72, 14), (0, 0, 0)), T(anello(R - .018, .014, 'oro', 72, 8), (0, 0, .018)), lathe([(.001, -.045), (R * .55, -.034), (R * .94, 0), (R * .55, .034), (.001, .045)], vetro(ior=1.42), n=64, chiuso=False), T(lathe([(.022, 0), (.034, .02), (.026, .07), (.040, .14), (.047, .34), (.040, .52), (.046, .56), (.030, .60), (.001, .61)], 'legnoscuro', n=28, chiuso=False), (R + .10, 0, 0), (0, 90, 0)), T(lathe([(.020, -.06), (.022, .06), (.036, .10), (.037, .14)], 'ottone', n=24), (R + .02, 0, 0), (0, 90, 0))]
    T(len_, (.20, -.10, .20), (0, 0, -40)); T(base + len_, (0, .06, .60), (50, 0, 0)); box(0, -.40, 0, 1.92, .12, .11, 'legnoscuro', .014); [T(box(0, 0, 0, .09, .07, 1.02, 'legnoscuro', .01), (s * .66, .70, 0), (24, 0, 0)) for s in (-1, 1)]
    [posa(moneta(.085, m, r, seme=i), x, y, 0, rz=50 * i) for i, (x, y, m, r) in enumerate(((-.78, -.78, 'argento', 'ril-corona'), (-.56, -.90, 'ottonevecchio', 'ril-aquila'), (-.92, -.62, 'argento', 'ril-aquila')))]; T(pennello(.62, 'legno', 'scorza'), (.40, -.94, .036), (0, 0, 14), sc=1.8); T(brocca(.40, 'argilla'), (-1.24, -.18, 0), (0, 0, 160))
@unita('2-2')
def sepolcro():
    """quattro Vangeli, una Pasqua: la pietra rotolata via, i teli piegati, i primi fiori"""
    f = onde(.05, 1.3, 7); g = lathe([(1.44, 0), (1.38, .04), (1.15, .06), (.0001, .065)], 'scavo', n=90, chiuso=False)
    e, i = tondo(-.24, .05, .50, .60, 24), tondo(-.24, .05, .345, .60, 24); cornice(e, i, -.20, .10, 'arenaria', .022); cornice(tondo(-.24, .05, .70, .62, 24), tondo(-.24, .05, .47, .60, 24), -.10, .60, 'roccia', .03)
    for x, y, z, a, b, c, s in ((-1.00, .22, -.05, .46, .48, .62, 2), (-.96, .22, .42, .40, .44, .50, 5), (-.74, .24, .92, .42, .44, .42, 6), (-.28, .26, 1.14, .52, .46, .36, 7), (.24, .26, 1.02, .44, .44, .40, 8), (.52, .28, .56, .40, .42, .52, 9), (.60, .28, -.05, .46, .42, .62, 11), (-.2, .78, .2, .90, .34, .90, 14)): SC.roccia_(x, y, z, a, b, c, 30 + s, 'roccia')
    box(-.24, .52, .05, .98, .04, 1.06, 'pietrascura', 0); box(-.24, .36, .05, .66, .30, .20, 'arenaria', .02); T(box(0, 0, 0, .34, .20, .045, 'lino', .018), (-.34, .34, .25), (0, 0, 8)); T(box(0, 0, 0, .30, .18, .04, 'lino', .016), (-.34, .34, .295), (0, 0, -4)); T(box(0, 0, 0, .15, .13, .05, 'lino', .02), (-.02, .33, .25), (0, 0, 20)); lampada(-.24, .22, .62, 9, '#ffd28a', .10); lampada(-.2, -.10, .45, 2.5, '#ffd9a0', .10)
    M = [smussa(lathe([(.001, -.12), (.50, -.12), (.545, -.09), (.555, 0), (.545, .09), (.50, .12), (.001, .12)], 'arenaria', n=60, chiuso=False), .012)]; R = random.Random(4)
    for q in M[0].data.vertices: k = 1 + .018 * sin(3 * atan2(q.co.y, q.co.x) + 1) + .012 * sin(8 * atan2(q.co.y, q.co.x)); q.co.x *= k; q.co.y *= k; q.co.z += .010 * sin(q.co.x * 9) * cos(q.co.y * 11)
    T(M, (.70, -.34, .60), (86, 0, 12)); box(.34, -.36, .04, 1.9, .34, .035, 'arenaria', .012)
    [ph('namaqualand_stones_01', x, y, .04, 50 * k, k=q, pezzo=p) for k, (x, y, q, p) in enumerate(((-1.10, -.42, 3.4, '_a'), (-.86, -.66, 2.4, '_b'), (1.26, -.10, 3.0, '_e'), (.10, -.92, 2.2, '_c'), (-1.26, -.06, 2.6, '_d')))]
    fi = [('flower_gazania', q) for q in ('_a_', '_b_', '_c_')] + [('celandine_01', '_a_')]; cespo(fi, -.98, -.62, .05, .26, 9, 3, 1.7, val=2.0); cespo(fi, .60, -.86, .05, .34, 9, 5, 1.6, val=2.0); cespo(ERBA, -.98, -.60, .05, .34, 16, 6, 1.1, tinta='#d8e29a', val=1.6); cespo(ERBA, .62, -.84, .05, .40, 18, 7, 1.1, tinta='#d8e29a', val=1.6)
@unita('2-3')
def scodella():
    """una comunità che sa riparare: le crepe della scodella saldate con l'oro"""
    pr = [(.001, .12), (.2, .12), (.23, 0), (.27, 0), (.25, .13), (.52, .26), (.76, .48), (.88, .76), (.90, .80), (.86, .80), (.72, .50), (.48, .30), (.2, .19), (.001, .18)]; P = [(.25, .13), (.52, .26), (.76, .48), (.88, .76), (.905, .802)]; c = curva([(r, 0, z) for r, z in pr], 4); g = [lathe([(p.x, p.z) for p in c], 'smaltonotte', n=96, chiuso=False)]; R = random.Random(6)
    def sup(a, t): k = min(3.999, max(0, t) * 4); i = int(k); u = k - i; r = P[i][0] + (P[i + 1][0] - P[i][0]) * u; z = P[i][1] + (P[i + 1][1] - P[i][1]) * u; return (r * 1.002 * cos(rad(a)), r * 1.002 * sin(rad(a)), z)
    def crepa(p, r=.012):
        q = []
        for (a0, t0), (a1, t1) in zip(p, p[1:]): q += [sup(a0 + (a1 - a0) * i / 7 + R.uniform(-.9, .9), t0 + (t1 - t0) * i / 7 + R.uniform(-.008, .008)) for i in range(7)]
        fa = R.uniform(0, 6); g.append(tubo(q + [sup(*p[-1])], r, 'oroliscio', n=8, rr=lambda u: 1 + .35 * sin(u * 23 + fa)))
    crepa([(-120, 1), (-112, .78), (-118, .6), (-100, .42), (-104, .2), (-96, 0)], .014); crepa([(-118, .6), (-140, .5), (-152, .3), (-168, .2), (-190, .24)]); crepa([(-100, .42), (-78, .5), (-66, .7), (-52, .78), (-46, 1)]); crepa([(-66, .7), (-58, .45), (-36, .36), (-30, .1)]); crepa([(-78, .5), (-84, .78), (-80, 1)], .009); crepa([(-36, .36), (-14, .5), (-6, 1)], .010); crepa([(-168, .2), (-186, .5), (-196, 1)], .011); crepa([(-104, .2), (-126, .14), (-138, 0)], .009); crepa([(-14, .5), (8, .42), (24, .2), (20, 0)], .010); crepa([(-140, .5), (-146, .72), (-158, 1)], .009); crepa([(-52, .78), (-34, .84), (-26, 1)], .008)
    g += ramo(0, 360, 46, sup)
    for t_, w_ in ((.975, .0065), (.70, .0065), (.665, .0040), (.26, .0050)): x_, _, z_ = sup(0, t_); g.append(T(anello(abs(x_) + .001, w_, 'smaltobianco', 120, 6), (0, 0, z_)))
    for a, l in [(-120, -70), (-46, 10), (-80, 120), (-6, 60), (-158, -30)]: g.append(tubo([((.86 - .7 * u / 6) * cos(rad(a + l * .1 * u / 6)), (.86 - .7 * u / 6) * sin(rad(a + l * .1 * u / 6)), [.80, .665, .53, .43, .345, .27, .20][u] + .004) for u in range(7)], .010, 'oroliscio', n=6))
    g.append(T(anello(.885, .010, 'oroliscio', 96, 8), (0, 0, .802))); T(g, (0, .12, .035), (0, 0, 6))
    T(box(0, 0, 0, .86, .86, .035, 'legnoscuro', .012), (0, .12, 0), (0, 0, 24)); T(ciotola(.17, 'smaltobianco'), (.98, -.42, 0)); T(lathe([(.001, 0), (.135, .004), (.001, .012)], 'oroliscio', n=36, chiuso=False), (.98, -.42, .085)); T(pennello(.78, 'legnoscuro', 'nero'), (.52, -.86, .02), (0, 0, 16))
    T(coccio(36, .46, 1.0, 3, True, False), (-.86, -.74, 0), (0, 0, 72)); T(coccio(26, .30, .74, 5, False), (-1.20, -.20, 0), (0, 0, 205)); T(coccio(15, .62, .90, 8, False), (-.36, -1.06, 0), (0, 0, 20))
    semina_oro(.86, -.70, .22, 50, 4)
def ramo(a0, a1, n, sup, t=.745):
    """il ramo dipinto in bianco sotto l'orlo: un gambo sottile e le foglie a coppie, tutte in avanti"""
    p_ = (a1 - a0) / n; g = [tubo([Vector(sup(a0 + (a1 - a0) * i / (n * 4), t + .012 * sin(i * pi / 2))) * 1.0015 for i in range(n * 4 + (abs(a1 - a0) < 360))], .0042, 'smaltobianco', abs(a1 - a0) >= 360, 5)]
    for k in range(n):
        a = a0 + p_ * (k + .15); p, q, s_ = Vector(sup(a, t)), Vector(sup(a + 1, t)), Vector(sup(a, t + .02)); u_ = (q - p).normalized(); w_ = (s_ - p).normalized(); n_ = u_.cross(w_).normalized(); v_ = n_.cross(u_)
        for s in (-1, 1): c_, d_ = cos(rad(30 * s)), sin(rad(30 * s)); f_ = foglia(.070, .019, 'smaltobianco', .06, 7); f_.data.transform((Matrix((u_ * c_ + v_ * d_, -u_ * d_ + v_ * c_, n_)).transposed()).to_4x4()); f_.data.transform(Matrix.Translation(p + n_ * .004)); g.append(f_)
    return g
def coccio(a=34, t0=.5, t1=1.0, seme=1, orlo=True, dritto=True):
    """un pezzo della stessa scodella: smalto dentro e fuori, i bordi rotti di terra chiara, il ramo dipinto se arriva all'orlo"""
    R = random.Random(seme); P = [(.25, .13), (.52, .26), (.76, .48), (.88, .76), (.905, .802)]; c = curva([(r, 0, z) for r, z in P], 10); N = len(c) - 1
    def sup(g_, t, k=1.0): x = min(N - 1e-6, max(0, t) * N); i = int(x); p = c[i].lerp(c[i + 1], x - i); d = (c[i + 1] - c[i]).normalized(); return ((p.x - d.z * (k - 1)) * cos(rad(g_)), (p.x - d.z * (k - 1)) * sin(rad(g_)), p.z + d.x * (k - 1))
    def spezzata(p, q, n, am):
        """una rottura: pochi angoli grandi e qualche dentino"""
        d = (q[0] - p[0], q[1] - p[1]); l = [0] + [R.uniform(-am, am) for _ in range(n - 1)] + [0]; f = [R.uniform(-.10, .10) * am for _ in range(40)]
        def e(u): x = u * n; i = min(n - 1, int(x)); h = l[i] + (l[i + 1] - l[i]) * (x - i) + (f[int(u * 38)] if 0 < u < 1 else 0); return (p[0] + d[0] * u - d[1] * h * 46, p[1] + d[1] * u + d[0] * h / 46)
        return e
    k = a / 2; A, B, C, D = (-k * R.uniform(.55, .8), t0 + R.uniform(-.03, .05)), (k * R.uniform(.5, .8), t0 + R.uniform(-.05, .06)), (k, t1), (-k, t1 if orlo else t1 - R.uniform(.02, .10)); sotto, destra, sopra, sinistra = spezzata(A, B, 3, .16), spezzata(B, C, 4, .10), spezzata(D, C, 3, 0 if orlo else .13), spezzata(A, D, 4, .10); nu, nv = 40, 34; G = []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv; b_, t_, l_, r_ = sotto(u), sopra(u), sinistra(v), destra(v); G.append(tuple((1 - v) * b_[h] + v * t_[h] + (1 - u) * l_[h] + u * r_[h] - ((1 - u) * (1 - v) * A[h] + u * (1 - v) * B[h] + u * v * C[h] + (1 - u) * v * D[h]) for h in (0, 1)))
    Q = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]; giro = [i for i in range(nu)] + [j * (nu + 1) + nu for j in range(nv)] + [nv * (nu + 1) + i for i in range(nu, 0, -1)] + [j * (nu + 1) for j in range(nv, 0, -1)]
    fuori, dentro = [sup(g_, t, 1) for g_, t in G], [sup(g_, t, 1.036) for g_, t in G]; o = [mesh(fuori, Q, 'smaltonotte', True), mesh(dentro, [q[::-1] for q in Q], 'smaltonotte', True)]; n = len(giro); m_ = [tuple((x + y) / 2 + R.uniform(-.0022, .0022) for x, y in zip(fuori[h], dentro[h])) for h in giro]
    V = [fuori[h] for h in giro] + m_ + [dentro[h] for h in giro]; o.append(mesh(V, [(i + h * n, i + (h + 1) * n, (i + 1) % n + (h + 1) * n, (i + 1) % n + h * n) for i in range(n) for h in (0, 1)], 'coccioterra', False))
    dentro_a = lambda t: [g_ for g_, y in G if abs(y - t) < .02]
    for t_, w_ in ((.975, .0065), (.70, .0065), (.665, .0040)):
        l_ = dentro_a(t_)
        if len(l_) > 3 and max(l_) - min(l_) > 4: x0, x1 = min(l_) + .8, max(l_) - .8; o.append(tubo([sup(x0 + (x1 - x0) * i / 12, t_, .9985) for i in range(13)], w_, 'smaltobianco', n=6))
    l_ = dentro_a(.745)
    if orlo and l_: o += ramo(min(l_) + 1.5, max(l_) - 6, max(1, int((max(l_) - min(l_) - 7) / 7.8)), lambda g_, t: sup(g_, t, .999)); su = [(Vector(sup(D[0] + (C[0] - D[0]) * i / 14, 1.0, 1.018)), Vector(sup(D[0] + (C[0] - D[0]) * i / 14, .95, 1.018))) for i in range(15)]; o.append(tubo([p + (p - q).normalized() * .004 for p, q in su], .0145, 'oroliscio', n=8))
    if dritto: return posa(o, 0, 0, 0, 0, 49, 0)
    orli = [[W[j] for W in (fuori, dentro) for j in q] for q in (range(nv * (nu + 1), (nv + 1) * (nu + 1)), range(nu + 1))]; g0, g1 = -170, -80       # capovolto: l'angolo in cui tocca sia con l'orlo sia con la rottura
    for _ in range(30): gm = (g0 + g1) / 2; h = [min(-x * sin(rad(gm)) + z * cos(rad(gm)) for x, _, z in q) for q in orli]; g0, g1 = (gm, g1) if h[0] < h[1] else (g0, gm)
    return posa(o, 0, 0, 0, 0, gm, 0)
def semina_oro(x, y, r, n, seme=1): R = random.Random(seme); return [sfera(x + r * R.gauss(0, .5), y + r * R.gauss(0, .5), .006, R.uniform(.004, .010), 'oroliscio', n=6) for _ in range(n)]
@unita('2-4')
def lucerna_martiri():
    """quando credere costa: la lucerna dei cristiani di Roma, il pesce sul disco, la palma"""
    pr = curva([(.26, 0, 0), (.29, 0, .03), (.50, 0, .11), (.60, 0, .23), (.565, 0, .345), (.46, 0, .415), (.425, 0, .440), (.40, 0, .425), (.375, 0, .395), (.20, 0, .385), (.001, 0, .385)], 4); g = [lathe([(p.x, p.z) for p in pr], 'argillafine', n=88, chiuso=False), T(anello(.435, .016, 'argillafine', 88, 8), (0, 0, .432))]
    P_ = [(.455 + .445 * i / 16, .232 + .035 * (i / 16) ** 2, .205 - .050 * sin(pi * .5 * i / 16)) for i in range(17)] + [(.90 + .155 * sin(rad(t)), .267 + .012 * sin(rad(t)), max(.004, .155 * cos(rad(t)))) for t in range(6, 91, 6)]; g.append(tubo([(x, 0, z) for x, z, _ in P_], 1, 'argillafine', n=36, rr=lambda u: P_[min(len(P_) - 1, int(round(u * (len(P_) - 1))))][2]))
    g += [T(anello(.070, .020, 'argillabruciata', 40, 10), (.915, 0, .418)), T(sfera(0, 0, 0, .070, 'nero', (1, 1, .16), 24), (.915, 0, .420)), tubo([(.915, 0, .41), (.918, 0, .455), (.928, 0, .492)], .013, 'nero', n=8)]
    for s in (-1, 1): g.append(tubo([(.560 + (.016 + .052 * t) * cos(2 * pi * 1.55 * (1 - t) + pi * .5), s * (.150 + (.016 + .052 * t) * sin(2 * pi * 1.55 * (1 - t) + pi * .5)), .418 - .05 * abs(.150 + (.016 + .052 * t) * sin(2 * pi * 1.55 * (1 - t) + pi * .5) - .10)) for t in [k / 34 for k in range(35)]] + curva([(.575, s * .206, .392), (.70, s * .165, .392), (.82, s * .125, .396)], 5), .0125, 'argillafine', n=8, rr=lambda u: .8 + .4 * u if u < .8 else 1.2 - 2.4 * (u - .8)))
    g += [T(anello(.034, .009, 'argillafine', 24, 8), (.02, -.255, .389)), T(sfera(0, 0, 0, .032, 'nero', (1, 1, .12), 16), (.02, -.255, .388))]
    g.append(tubo(curva([(-.55, 0, .17), (-.74, 0, .20), (-.85, 0, .31), (-.76, 0, .43), (-.60, 0, .445), (-.44, 0, .375)], 6), .044, 'argillafine', n=16, rr=lambda u: 1.2 - .35 * sin(pi * u)))
    for k in range(30): a = 2 * pi * (k + .5) / 30; (g.append(sfera(.515 * cos(a), .515 * sin(a), .385, .018, 'argillafine', n=8)) if abs(((math.degrees(a) + 180) % 360) - 180) > 20 else None)
    for s in (1, -1): g.append(tubo([(-.27 + .54 * i / 36, s * (.13 * sin(pi * i / 27) if i <= 27 else -(i - 27) * .0125), .392) for i in range(37)], .015, 'argillafine', n=8))
    T(g, (-.10, .08, 0), (0, 0, -8)); fiamma(-.10 + .93 * cos(rad(-8)), .08 + .93 * sin(rad(-8)), .468, 1.65, 1.0)
    st = curva([(-1.18, -.52, .035), (-.60, -.76, .06), (.02, -.86, .05), (.62, -.84, .03)], 10); tubo(st, .014, 'paglia', n=8, rr=lambda u: 1.2 - .7 * u); R = random.Random(2)
    for i, p in enumerate(st[4:]):
        u = i / (len(st) - 5); t = (st[min(len(st) - 1, i + 5)] - st[i + 3]).normalized(); a = math.degrees(atan2(t.y, t.x))
        for s in (-1, 1): L = .40 * sin(pi * min(1, .18 + .80 * u)) + .04; T(foglia(L, .020, R.choice(('foglia', 'fogliascura', 'ficoverde')), .10, 8), p, (0, R.uniform(-9, -2), a + s * (44 - 20 * u) + R.uniform(-3, 3)))
    T(brocca(.52, 'argillafine'), (-1.06, .46, 0), (0, 0, 150)); mucchio(6, .92, -.56, 0, .062, .16, 'argento', 'ril-corona', 7, 2)
@unita('2-5')
def mosaico():
    """parole e immagini che hanno cambiato la cultura: il pesce a mosaico, con le tessere ancora sul banco"""
    r = random.Random(8); nx, nz = 46, 31; L = .045
    def pesce(x, z):
        u = (x + .82) / 1.35
        if 0 < u < 1 and abs(z) < .30 * sin(pi * u ** .78) ** .8: return 'occhio' if (x + .60) ** 2 + (z - .05) ** 2 < .0028 else ('banda' if abs(x + .43 - .12 * z * z * 10) < .035 else ('sq2' if int((x * 9 + abs(z) * 7)) % 2 else 'sq1'))
        if x > .44 and x < .88 and abs(z) < .06 + (x - .44) * .62 and abs(z) > (x - .72) * .8: return 'coda'
    CM = dict(occhio='nero', banda='oro', sq1=('#e8dcc0', '#f2ead6', '#d8c8a2'), sq2=('#7fb5c9', '#5f9ab4', '#a6cfd8'), coda=('oro', '#c98a2e')); FONDO = ['#1c4f86', '#2a69a6', '#173f6e', '#3b82bd', '#12355e', '#2f7f9e']; gruppi = {}
    for i in range(nx):
        for j in range(nz):
            x = (i - (nx - 1) / 2) * L; z = (j - (nz - 1) / 2) * L; k = pesce(x, z)
            if k: m = CM[k]; m = m if isinstance(m, str) else r.choice(m)
            elif j in (0, 1, nz - 1, nz - 2) or i in (0, 1, nx - 1, nx - 2): m = ['oro', '#8e2a1e'][(i // 2 + j // 2) % 2]
            elif abs(z + .50 + .05 * sin(x * 7)) < .035: m = '#e8dcc0'
            else: m = r.choice(FONDO)
            gruppi.setdefault(m, []).append((x + r.uniform(-.003, .003), z + r.uniform(-.003, .003), r.uniform(0, .014), r.uniform(-.11, .11)))
    for m, l in gruppi.items():
        v, f = [], []; G.MAT.setdefault(m, (m, 0, .22, 0, .25))
        for x, z, h, a in l:
            s = L * .455; b = len(v); d = .03 + h; q0 = [r.uniform(.90, 1.04) for _ in range(4)]
            for q, y in ((s, 0), (s * .9, -d)): v += [(x + (px * cos(a) - pz * sin(a)) * q * q0[k], y, z + (px * sin(a) + pz * cos(a)) * q * q0[k]) for k, (px, pz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))]
            f += [(b + 4, b + 5, b + 6, b + 7)] + [(b + k, b + (k + 1) % 4, b + 4 + (k + 1) % 4, b + 4 + k) for k in range(4)]
        T(mesh(v, f, m), (0, 0, .88), (-9, 0, 0))
    W, H = nx * L, nz * L; T([box(0, .055, -H / 2 - .05, W + .10, .10, H + .10, 'cemento', .012), box(0, .035, -H / 2 - .115, W + .22, .17, .075, 'arenaria', .015), box(0, .035, H / 2 + .040, W + .22, .17, .075, 'arenaria', .015)] + [box(s * (W / 2 + .072), .035, -H / 2 - .045, .075, .17, H + .09, 'arenaria', .015) for s in (-1, 1)], (0, 0, .88), (-9, 0, 0))
    box(0, .05, 0, 1.6, .46, .10, 'legnoscuro', .015); [T(box(0, 0, 0, .09, .07, 1.06, 'legnoscuro', .01), (s * .62, .62, 0), (22, 0, 0)) for s in (-1, 1)]
    T(ciotola(.22, 'argilla'), (-.88, -.72, 0)); C = ['#c9a13c', '#2a69a6', '#e8dcc0', '#8e2a1e', '#5f9ab4']; [G.MAT.setdefault(c, (c, 0, .22, 0, .25)) for c in C]
    for k in range(34): a, q = r.uniform(0, 6.3), .15 * sqrt(r.random()); T(box(0, 0, 0, .046, .046, .034, r.choice(C), .006), (-.88 + q * cos(a), -.72 + q * sin(a), .115 + .035 * r.random() * (1 - q / .2)), (r.uniform(-30, 30), r.uniform(-30, 30), r.uniform(0, 90)))
    for k in range(16): T(box(0, 0, 0, .046, .046, .034, r.choice(C), .006), (r.uniform(-.45, 1.0), r.uniform(-1.0, -.52), 0), (0, 0, r.uniform(0, 90)))
    T(pennello(.60, 'legno', 'scorza'), (.42, -.86, .036), (0, 0, 20), sc=1.7)

# ================= terzo anno =================
def lucchetto(k=1.0, m='ottonevecchio', placca='ferrochiaro', aperto=22, arco='ferrochiaro'):
    """un lucchetto antico, in piedi; aperto: quanti gradi ha girato l'archetto"""
    P = [(-.25, .10), (-.23, .03), (-.17, 0), (.17, 0), (.23, .03), (.25, .10), (.26, .30), (.22, .37), (.15, .40), (-.15, .40), (-.22, .37), (-.26, .30)]; g = [smussa(estrudi(P, -.085, .085, m), .020, 3)]
    g += [smussa(estrudi([(.115 * cos(a) * (1 + .10 * cos(4 * a)), .20 + .125 * sin(a) * (1 + .10 * cos(4 * a))) for a in [2 * pi * i / 40 for i in range(40)]], -.098, -.080, placca), .004)] + [sfera(x, -.086, z, .014, placca, (1, .6, 1), 10) for x, z in ((-.20, .07), (.20, .07), (-.21, .32), (.21, .32))]
    g += [T(cil(0, 0, 0, .02, .024, 'nero', n=18), (0, -.0985, .222), (90, 0, 0)), estrudi([(-.010, .215), (.010, .215), (.018, .140), (-.018, .140)], -.1010, -.0965, 'nero')]
    a = [(-.145, 0, .10)] + [(-.145, 0, .38)] + [(-.145 * cos(pi * i / 14), 0, .47 + .145 * sin(pi * i / 14)) for i in range(15)] + [(.145, 0, .40)]; T([tubo(curva(a[1:], 3), .036, arco, n=14)], (.145, 0, .06)); A = [G.COLL.objects[-1]]; T(A, rot=(0, 0, aperto)); T(A, (-.145, 0, 0)); return T(g + A, sc=k) or g + A
@unita('3-1', el=31)
def catena():
    """l'abitudine: un filo d'oro leggero che, anello dopo anello, diventa una catena di ferro. Il lucchetto però si apre"""
    m = ['oro'] * 6 + ['ottone', 'ottone', 'ottonevecchio', 'ottonevecchio', 'bronzoantico', 'bronzoantico', 'ferrochiaro', 'ferrochiaro', 'ruggine', 'ferrochiaro', 'ferrochiaro', 'ruggine']; n = len(m); a = 205.0; Rr = lambda a: 1.06 + .07 * cos(rad(a * 2))
    for i in range(n):
        s = .24 + 1.02 * (i / (n - 1)) ** 1.5; passo = .345 * s; R = Rr(a); da = math.degrees(passo / R) / 2; a -= da if i else 0; q = rad(a); p_ = i % 2 == 0; o = G.maglia(.20 * s, .125 * s, .045 * s, m[i]); T(o, rot=((8 if p_ else 74), 0, 0)); T(o, (1.10 * R * cos(q), .94 * R * sin(q) - .06, .05 * s if p_ else .125 * s), (0, 0, math.degrees(q) + 90)); a -= da
    q = rad(a - 13); s = 1.26; o = G.maglia(.20 * s, .125 * s, .045 * s, 'ferrochiaro', 7); T(o, rot=(0, 0, 100)); T(o, (1.10 * Rr(a) * cos(q) - .02, .94 * Rr(a) * sin(q) - .10, .060), (0, 0, 20))
    T(lucchetto(1.62), (-.10, .10, 0), (0, 0, 12)); c = chiave(.82, 'oro'); T(c, rot=(90, 0, 90)); T(c, (-.03, -.62, .335), (0, 0, 12))
    T(cofanetto(), (-.86, -.90, 0), (0, 0, 24)); catenella([(-.84, -.90, .165), (-.90, -.80, .19), (-.945, -.72, .16), (-.98, -.66, .05), (-1.03, -.59, .02), (-1.08, -.52, .02)], .020, 'oro')
def cofanetto():
    """un astuccio da gioielli aperto: tutto comincia come un regalo"""
    g = [box(0, 0, 0, .46, .36, .13, 'cuoioblu', .02), box(0, 0, .10, .40, .30, .045, 'velluto', .016), T(anello(.012, .006, 'oro', 16, 6), (0, -.185, .09), (90, 0, 0))]; c = [box(0, .18, 0, .46, .36, .09, 'cuoioblu', .02), box(0, .18, -.012, .40, .30, .03, 'avorioseta', .010)]; T(c, rot=(72, 0, 0)); T(c, (0, .18, .15)); return g + c
B.SUP.setdefault('avorioseta', ('floral_jacquard', .8, '#efe2c4', 0, 4.2, 0, .8, .2)); B.SUP.update(ardesia=('clay_roof_tiles_02', .62, '#8d9db8', .12, 1.35, 0, .8, .7), tegolefitte=('clay_roof_tiles_02', .46, None, .95, 1.0, 0, 1, .7), intonacogiallo=('patterned_clay_plaster', 1.4, '#e9c98a', .5, 1.2, 0, 1, .4), intonacorosa=('patterned_clay_plaster', 1.4, '#dfa98c', .5, 1.15, 0, 1, .4), selciato=('castle_wall_slates', 1.0, '#cfc3ae', .4, 1.2, 0, 1, .7))
def alberello(x, y, z, h=.5, largo=.15, forma='tondo', seme=1, n=1000, m=('foglia', 'fogliascura', 'ficoverde'), k=1.0):
    """un alberello o un cipresso, con le foglie vere"""
    R = random.Random(seme); P = []
    for i in range(70):
        if forma == 'cipresso': u = R.random(); q = largo * .62 * sin(pi * min(1, .16 + .84 * u)) ** .75; a = R.uniform(0, 6.3); P.append(Vector((q * cos(a), q * sin(a), h * (.12 + .86 * u))))
        else: d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized() * R.uniform(.45, 1); P.append(Vector((d.x * largo, d.y * largo, h * .68 + d.z * h * .30)))
    return T([tubo([(0, 0, -.01), (.012 * h, 0, h * .3), (-.008 * h, 0, h * .66)], .030 * h + .004, 'corteccia2', n=8, rr=lambda u: 1.25 - .6 * u)] + fronda(P, n, .050 * k, .014 * k, m, (largo * .10,) * 3, seme, 0), (x, y, z))
@unita('3-2', el=25)
def chiostro():
    """una regola per ricostruire: il chiostro, l'orto, il pozzo, la campana che divide la giornata"""
    con(marmo='pietrachiara'); box(0, 0, 0, 2.24, 2.24, .06, 'arenaria', .015); box(0, 0, .05, 1.20, 1.20, .025, 'prato', .01); [box(0, 0, .066, a, b, .016, 'ghiaia', 0) for a, b in ((1.22, .15), (.15, 1.22))]; T(anello(.24, .055, 'ghiaia', 40, 4), (0, 0, .040)); box(0, 0, .055, 1.36, 1.36, .012, 'selciato', 0)
    for q in (1, 2, 3):
        g = []; n = 5; W = 1.32; p = W / n
        for i in range(n):
            cx = -W / 2 + p * (i + .5); g.append(cornice([(cx - p / 2, .5)] + [(cx - p / 2 + p * k / 14, .74) for k in range(15)] + [(cx + p / 2, .5)], tondo(cx, .5, p / 2 - .022, .02, 14), -.05, .05, 'marmo', .003)); g += [cornice(tondo(cx, .5, p / 2 - .010, .02, 14), tondo(cx, .5, p / 2 - .024, .02, 14), y, y + .012, 'arenaria', .002) for y in (-.062, .050)]
        for i in range(n + 1):
            cx = -W / 2 + p * i
            for y in (-.026, .026): g.append(lathe([(.030, .06), (.030, .080), (.021, .10), (.016, .12), (.0145, .42), (.022, .43), (.019, .445), (.033, .485), (.036, .49), (.036, .505), (.001, .505)], 'marmo', cx, y, 12, chiuso=False))
            g.append(box(cx, 0, .49, .085, .115, .022, 'marmo', .003))
        g += [box(0, 0, .74 + .0015 * (q == 2), W + .1, .12, .05, 'marmo', .008), box(0, 0, .775 + .0015 * (q == 2), W + .14, .15, .016, 'arenaria', .003)]; T(g, (0, -.66, 0)); w = 1.12
        t = mesh([(-.72, -.72, .79), (.72, -.72, .79), (w, -w, .60), (-w, -w, .60), (-.72, -.72, .815), (.72, -.72, .815), (w + .03, -w - .03, .625), (-w - .03, -w - .03, .625)], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)], 'tegolefitte'); g += [t, box(0, -1.06, .06, 2.12, .05, .56, 'intonacogiallo', .006), box(0, -1.03, .06, 2.06, .012, .10, 'arenaria', .003)]
        for k in range(23): u = -1 + 2 * k / 22; g.append(tubo([(u * .72, -.715, .822), (u * (w + .01), -w - .025, .640)], .016, 'tegolefitte', n=7))
        g += [tubo([(s * .72, -.72, .826), (s * (w + .02), -w - .02, .640)], .024, 'tegolefitte', n=8) for s in (-1, 1)] + [box(x, -1.03, .06, .13, .02, .30, 'legnoscuro', .004) for x in ((-.52, .52) if q != 2 else (-.66, .66))] + [box(x, -1.03, .40, .10, .02, .10, luminoso('#ffbf6a', 3.4, 'finestrella'), .002) for x in ((-.18, .18) if q != 2 else (-.36, .36))]; T(g, rot=(0, 0, 90 * q))
    c = [cornice([(-.20, .60), (-.20, .86), (-.20, .98), (0, 1.13), (.20, .98), (.20, .86), (.20, .60)], [(-.085, .60), (-.085, .82), (-.06, .895), (0, .925), (.06, .895), (.085, .82), (.085, .60)], -.05, .05, 'marmo', .006), box(0, 0, .60, .46, .15, .07, 'marmo', .006)] + [T(box(0, 0, 0, .27, .15, .022, 'tegolefitte', .004), (s * .112, 0, 1.055), (0, s * 37, 0)) for s in (-1, 1)] + [lathe([(.001, .87), (.018, .868), (.026, .84), (.032, .80), (.048, .765), (.050, .757), (.038, .765), (.001, .80)], 'bronzoantico', n=28, chiuso=False), sfera(0, 0, .757, .011, 'ferrovecchio', n=8), tubo([(-.07, 0, .885), (.07, 0, .885)], .010, 'legnoscuro', n=6)] + [box(0, 0, 1.10, .016, .016, .13, 'ferrovecchio', .001), box(0, 0, 1.175, .075, .016, .016, 'ferrovecchio', .001)]; T(c, (0, .90, .10))
    lathe([(.17, .06), (.17, .085), (.145, .09), (.13, .11), (.125, .25), (.15, .27), (.152, .30), (.105, .305), (.10, .2), (.001, .2)], 'marmo', n=8, liscio=False, chiuso=False); [cil(x, 0, .30, .26, .013, 'ferrovecchio', n=8) for x in (-.125, .125)]; tubo([(-.125 * cos(pi * i / 12), 0, .56 + .06 * sin(pi * i / 12)) for i in range(13)], .012, 'ferrovecchio', n=8); T(lathe([(.030, -.012), (.022, -.006), (.022, .006), (.030, .012)], 'legnoscuro', n=20), (0, 0, .575), (0, 90, 0)); tubo([(0, .022, .575), (0, .022, .38)], .004, 'iuta', n=5); T(lathe([(.030, 0), (.040, .065), (.036, .065), (.028, .006), (.001, .006)], 'legno', n=20, chiuso=False), (0, .022, .30)); cil(0, 0, .2, .025, .098, 'azzurroliquido', n=24); lampada(0, -.4, 1.3, 2.2, '#ffdca6', .3)
    for x, y in ((.36, .36), (-.36, .36), (.36, -.36), (-.36, -.36)): alberello(x, y, .07, .40, .085, 'tondo', int(9 + x * 10 + y * 3), 700, k=.62)
    R = random.Random(4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            for i in range(9): u = .13 + .43 * i / 8; [T(fronda([Vector((0, 0, .012))], 9, .034, .009, (m,), (.008, .008, .006), i, .004), (sx * a, sy * b, .072)) for a, b, m in ((u, .125, 'ficoverde'), (.125, u, 'foglia'))]
@unita('3-3')
def leggio():
    """credere e ragionare: le domande di Abelardo aperte sul leggio, la candela, la penna pronta"""
    g = [box(0, 0, 0, 1.46, 1.02, .05, 'trave', .014), box(0, -.51, .02, 1.50, .075, .125, 'trave', .014)] + [sfera(x, -.553, .085, .018, 'ottonevecchio', n=12) for x in (-.62, 0, .62)]; T(g, (-.28, .10, .34), (37, 0, 0))
    for s in (-1, 1): f = [smussa(estrudi([(-.44, .02), (.46, .02), (.46, .10), (.40, .16), (.42, .66), (-.42, .09)], -.032, .032, 'quercia'), .008)]; T(f, (-.28 + s * .56, .10, 0), (0, 0, 90))
    T(libro_aperto('sic1', 'pag_sic', .62, .86, .13, 'cuoiorosso'), (-.28, .115, .385), (37, 0, 0)); nastro([(-.27, .42, .80), (-.275, .10, .56), (-.28, -.20, .325), (-.285, -.345, .19), (-.27, -.47, .10), (-.30, -.60, .016), (-.24, -.76, .012)], .040, 'nastro', su=(0, -.5, 1))
    SC.candelabro(.98, .22, .78, 5); lampada(.78, .02, 1.20, 2.2, '#ffb46a', .12); T(libro(.60, .84, .13, 'cuoioverde'), (1.02, -.62, 0), (0, 0, -64)); T(calamaio('blu', .12), (.98, -.60, .13)); p = penna(.92); T(p, (0, 0, 0), (0, -60, 0)); T(p, (.98, -.60, .28), (0, 0, -22)); T(rotolo(.52, .052, 'papiro', 0), (-1.12, -.70, 0), (0, 0, 28)); T(sigillo(.045, segno='croce'), (-1.105, -.755, .058), (64, 0, 28))
def finestrone(poly, y, forza=1.7, taglio=(.30, .34, .16, .30), file='vetri/rosone.png', nome='vetrata'):
    """una finestra con i vetri colorati, accesa da dentro. taglio: angolo e misura del pezzo d'immagine"""
    return sfondo(poly, y, nome, forza, file, taglio)
@unita('3-4', el=17)
def cattedrale():
    """la cattedrale e la sua città: guglie, vetrate accese, case con i tetti di coppi, alberi"""
    lathe([(1.40, 0), (1.40, .045), (1.36, .06), (.0001, .06)], 'selciato', n=96, chiuso=False); box(0, .02, .05, 1.34, 2.02, .03, 'arenaria', .010); box(0, .02, .07, 1.22, 1.90, .04, 'arenaria', .010); con(marmo='pietrachiara', pietrascura='ardesia'); z0 = .11; m = 'marmo'; g = []; estr = lambda *a, **k: g.append(estrudi(*a, **k))
    estr([(-.26, z0), (-.26, 1.0), (0, 1.30), (.26, 1.0), (.26, z0)], -.62, .80, m, .006); estr([(-.28, 1.0), (0, 1.325), (.28, 1.0), (.30, 1.0), (0, 1.36), (-.30, 1.0)], -.58, .83, 'ardesia'); g.append(tubo([(0, -.58, 1.362), (0, .83, 1.362)], .014, 'ardesia', n=6)); g += [T(lathe([(.012, 0), (.018, .02), (.001, .07)], m, n=6, chiuso=False), (0, -.45 + .16 * k, 1.365)) for k in range(8)]
    g += [lathe([(.26, z0), (.26, .66), (.001, .66)], m, 0, .80, 10, False, False), lathe([(.285, .655), (.001, .90)], 'ardesia', 0, .80, 10, False, False)]
    for s in (-1, 1):
        estr([(s * .26, z0), (s * .26, .66), (s * .52, .52), (s * .52, z0)], -.55, .76, m, .005); estr([(s * .25, .69), (s * .55, .53), (s * .55, .51), (s * .25, .66)], -.55, .78, 'ardesia')
        for k in range(5):
            y = -.42 + k * .27; g += [box(s * .58, y, z0, .09, .06, .60, m, .006), T(lathe([(.046, 0), (.046, .02), (.034, .03), (.001, .17)], m, n=4, liscio=False, chiuso=False), (s * .58, y, z0 + .6), (0, 0, 45)), tubo([(s * .575, y, .62), (s * .50, y, .74), (s * .39, y, .84), (s * .26, y, .90)], .017, m, n=6), T(lathe([(.030, 0), (.001, .12)], m, n=4, liscio=False, chiuso=False), (s * .27, y, .985), (0, 0, 45))]
            if k < 4: g += [T(finestrone(acuto(0, 0, .10, .20), -.003, taglio=(.18, .62, .10, .28)), (s * .2645, y + .135, .70), (0, 0, 90 * s)), T(finestrone(acuto(0, 0, .11, .17), -.003, taglio=(.62, .22, .12, .28)), (s * .5235, y + .135, .19), (0, 0, 90 * s))] + [T(cornice(acuto(0, 0, .11, h, 10, .022), acuto(0, 0, .11, h, 10, .002), -.012, .004, m, .002), (s * X, y + .135, z), (0, 0, 90 * s)) for X, z, h in ((.265, .70, .20), (.524, .19, .17))]
        X = s * .40; g.append(box(X, -.70, z0, .32, .34, 1.32, m, .008)); g += [box(X, -.70, z, .36, .38, .032, m, .005) for z in (.55, .97, 1.42)]; g += [box(X + dx, -.70 + dy, z0, .055, .055, 1.30, m, .006) for dx in (-.155, .155) for dy in (-.165, .165)]
        for z, h in ((.62, .18), (1.05, .20)):
            for dx in (-.055, .055): P = [(x + X + dx, q) for x, q in acuto(0, z, .075, h)]; g += [finestrone(P, -.8715, 1.7, (.40, .30, .10, .30)), cornice([(x + X + dx, q) for x, q in acuto(0, z, .075, h, 10, .018)], [(x + X + dx, q) for x, q in acuto(0, z, .075, h, 10, .001)], -.888, -.866, m, .002)]
        g += [T(lathe([(.036, 0), (.036, .1), (.046, .105), (.030, .13), (.001, .29)], m, n=6, liscio=False, chiuso=False), (X + dx, -.70 + dy, 1.45)) for dx in (-.13, .13) for dy in (-.14, .14)] + [lathe([(.155, 1.45), (.14, 1.50), (.001, 2.20)], 'ardesia', X, -.70, 8, False, False)] + [tubo([(X + .150 * cos(a) * (1 - u), -.70 + .150 * sin(a) * (1 - u), 1.46 + .74 * u) for u in (0, 1)], .008, m, n=5) for a in [pi / 4 * k for k in range(8)]] + [sfera(X, -.70, 2.205, .020, 'oro', n=10), box(X, -.70, 2.21, .010, .010, .10, 'oro', 0), box(X, -.70, 2.265, .055, .010, .010, 'oro', 0)]
    estr([(-.25, z0), (-.25, 1.18), (0, 1.46), (.25, 1.18), (.25, z0)], -.80, -.60, m, .006); g += [tubo([(-.25, -.80, 1.18), (0, -.80, 1.465), (.25, -.80, 1.18)], .016, m, n=6), box(0, -.80, 1.46, .020, .020, .12, m, .002), box(0, -.80, 1.525, .075, .020, .020, m, .002), box(0, -.81, .55, .48, .03, .025, m, .004)] + [T(lathe([(.012, 0), (.010, .10), (.016, .11), (.001, .12)], m, n=8, chiuso=False), (-.18 + .06 * k, -.812, .575)) for k in range(7)]
    for x, w, h in [(0, .22, .24), (-.40, .15, .2), (.40, .15, .2)]:
        for k in range(4): g.append(cornice([(a + x, b) for a, b in acuto(0, z0, w, h, 12, .062 - k * .016)], [(a + x, b) for a, b in acuto(0, z0, w, h, 12, .046 - k * .016)], (-.915 if x else -.850) + k * .012, (-.86 if x else -.79) + k * .012, m, .002))
        y = -.876 if x else -.806; g += [estrudi([(a + x, b) for a, b in acuto(0, z0, w, h, 12)], y, y + .004, 'quercia')] + [box(x + s * w * .22, y - .003, z0 + .05 + .09 * j, w * .34, .004, .010, 'ferrovecchio', 0) for s in (-1, 1) for j in range(2)] + [box(x, y - .002, z0, .006, .004, h + w * .7, 'nero', 0)]
    g += [T(anello(.172, .020, m, 48, 8), (0, -.806, .93), (90, 0, 0)), T(anello(.192, .008, m, 48, 6), (0, -.812, .93), (90, 0, 0)), finestrone([(.160 * cos(a), .93 + .160 * sin(a)) for a in [2 * pi * i / 40 for i in range(40)]], -.8035, 1.15, (0, 0, 1, 1))]; lampada(0, -1.25, .55, 1.2, '#ffdca6', .2)
    CASE = [(-.98, -.55, 30, .30, .26, .26, 'intonacogiallo'), (-1.10, -.12, 80, .30, .26, .34, 'intonacorosa'), (-1.02, .36, 110, .34, .26, .24, 'intonacogiallo'), (-.72, .84, 140, .30, .26, .30, 'intonacorosa'), (1.00, -.50, -32, .30, .26, .32, 'intonacorosa'), (1.10, -.04, -84, .32, .26, .24, 'intonacogiallo'), (1.00, .44, -112, .30, .26, .34, 'intonacorosa'), (.70, .90, -140, .30, .26, .26, 'intonacogiallo')]
    for i, (x, y, r, w, d, h, m_) in enumerate(CASE): T(casetta(w, d, h, m_, 'legnoscuro', 'tegolefitte', True), (x, y, .058), (0, 0, r)); T(box(0, 0, 0, .05, .05, .10, m_, .004), (x, y, .058 + h + .02))
    for i, (x, y, h, f) in enumerate(((-.80, -.98, .34, 'tondo'), (.86, -.96, .30, 'tondo'), (-1.26, -.34, .30, 'cipresso'), (1.27, -.30, .34, 'cipresso'), (-1.24, .14, .36, 'tondo'), (1.24, .22, .32, 'tondo'), (-.40, 1.20, .40, 'tondo'), (.30, 1.24, .36, 'tondo'))): alberello(x, y, .055, h, .085 if f == 'tondo' else .07, f, i + 3, 600, k=.55)
def scritta_attorno(nome, r0, z0, r1, z1, n=96, giri=1, gira=0, ruv=.4):
    """una fascia con una scritta che gira attorno a una forma tornita"""
    v, uv, f = [], [], []
    for i in range(n + 1): a = 2 * pi * i / n + rad(gira); v += [(r0 * cos(a), r0 * sin(a), z0), (r1 * cos(a), r1 * sin(a), z1)]; uv += [(i / n * giri, 0), (i / n * giri, 1)]
    for i in range(n): f.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    m = bpy.data.materials.get('fuso ' + nome)
    if not m: m = stampa(nome, ruv).copy(); m.name = 'fuso ' + nome; q = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); q.inputs['Metallic'].default_value = .9
    me = bpy.data.meshes.new('fascia'); me.from_pydata(v, [], f); B._uv(me, uv); me.materials.append(m); o = bpy.data.objects.new('fascia', me); G.COLL.objects.link(o); o['mat'] = 'bronzoantico'
    for p in me.polygons: p.use_smooth = True
    return o
@unita('3-5')
def campana():
    """chiamati per nome: sulla campana è fuso il versetto di Isaia, «ti ho chiamato per nome, tu sei mio»"""
    pr = [(.001, 1.40), (.12, 1.39), (.24, 1.34), (.29, 1.24), (.31, 1.05), (.35, .82), (.43, .62), (.56, .48), (.62, .42), (.61, .38), (.55, .40), (.40, .57), (.31, .80), (.27, 1.05), (.22, 1.28), (.001, 1.33)]; c = curva([(r, 0, z) for r, z in pr[:9]], 4); g = [lathe([(p.x, p.z) for p in c] + pr[9:], 'bronzoantico', n=96, chiuso=False)] + [T(anello(r, w, 'ottonevecchio', 80, 8), (0, 0, z)) for r, z, w in ((.293, 1.245, .010), (.303, 1.225, .006), (.338, .905, .008), (.350, .83, .006), (.462, .575, .011), (.482, .555, .007), (.603, .452, .012))]
    g += [scritta_attorno('campana_scritta', .3215, .99, .3085, 1.155, giri=1, gira=-150)] + [T(foglia(.12, .022, 'ottonevecchio', .1, 7), (.348 * cos(a), .348 * sin(a), .80), (0, 60, math.degrees(a))) for a in [2 * pi * k / 24 for k in range(24)]]
    g += [tubo([(.09 * cos(a) * q, .09 * sin(a) * q * 0 + dy, 1.38 + .14 * sin(a)) for a in [pi * i / 12 for i in range(13)]], .024, 'bronzoantico', n=10) for q, dy in ((1, -.05), (1, .05))] + [tubo([(0, .09 * cos(a), 1.38 + .14 * sin(a)) for a in [pi * i / 12 for i in range(13)]], .024, 'bronzoantico', n=10), tubo([(0, 0, 1.3), (.05, 0, .5)], .020, 'ferrovecchio', n=10), sfera(.055, 0, .42, .090, 'ferrovecchio', (1, 1, 1.25), 24), tubo([(.055, 0, .34), (.058, 0, .25)], .022, 'ferrovecchio', n=8)]; T(g, (0, 0, -1.52)); T(g, (0, 0, 1.64), (0, 11, 0))
    con(legno='quercia'); box(0, 0, 1.58, 2.0, .19, .17, 'trave', .02); T([box(0, 0, 0, .50, .15, .12, 'trave', .02)], (0, 0, 1.50)); [box(x, 0, 1.485, .035, .20, .28, 'ferrovecchio', .004) for x in (-.17, .17)]; tubo([(-.32, 0, 1.56), (.32, 0, 1.56)], .024, 'ferrovecchio', n=10)
    for s in (-1, 1): box(s * .82, 0, .06, .16, .18, 1.54, 'legno', .018); T(box(0, 0, 0, .09, .10, .50, 'legno', .012), (s * .82, 0, 1.16), (0, -s * 45, 0)); box(s * .82, 0, 0, .21, .98, .10, 'traversa', .015); [T(box(0, 0, 0, .08, .09, .54, 'legno', .012), (s * .82, q * .42, .07), (q * 38, 0, 0)) for q in (-1, 1)]; [T(cil(0, 0, 0, .22, .020, 'legnoscuro', n=10), (s * .82, .11, z), (90, 0, 0)) for z in (.22, 1.42)]
    corda([(.40 + .015 * sin(i * .9), -.13, 1.50 - i * .115) for i in range(12)] + [(.42, -.16, .13), (.50, -.24, .035), (.66, -.30, .03), (.74, -.42, .03), (.62, -.50, .03), (.52, -.42, .035)], .020, 'iuta'); lathe([(.001, .20), (.026, .205), (.040, .24), (.036, .46), (.026, .50), (.001, .505)], 'velluto', .405, -.135, 18, chiuso=False)

# ================= quarto anno =================
@unita('4-1', el=16)
def torchio():
    """riformare una Chiesa, cambiare una cultura: il torchio e i fogli delle Tesi appena stampati"""
    con(legno='quercia'); R = random.Random(2)
    for s in (-1, 1):
        x = s * .64; box(x, .10, 0, .17, .24, 1.94, 'legno', .02); box(x, .06, 0, .24, 1.06, .13, 'traversa', .02); box(x, .10, .13, .205, .28, .05, 'legnoscuro', .01); box(x, .10, 1.62, .195, .265, .04, 'ferrovecchio', .004); [T(estrudi([(0, 0), (.26, 0), (0, .30)], -.035, .035, 'legno', .006), (x, .10 + q * .12, .13), (0, 0, 90 * q)) for q in (-1, 1)]; T(lathe([(.06, 0), (.07, .02), (.045, .05), (.055, .09), (.03, .13), (.001, .14)], 'legno', n=24, chiuso=False), (x, .10, 1.94)); [sfera(x + dx, -.026, z, .013, 'ferrovecchio', (1, .6, 1), 8) for dx in (-.05, .05) for z in (1.24, .60)]
    box(0, .10, 1.74, 1.60, .30, .20, 'trave', .025); box(0, .10, 1.70, 1.66, .33, .04, 'legnoscuro', .010); box(0, .10, 1.18, 1.12, .22, .13, 'trave', .015); box(0, .10, .50, 1.14, .26, .13, 'trave', .015)
    n = 150; tubo([(.058 * cos(i * .55), .10 + .058 * sin(i * .55), 1.05 + .72 * i / n) for i in range(n + 1)], .020, 'ferrovecchio', n=7); cil(0, .10, .98, .80, .052, 'ferrovecchio'); lathe([(.09, .93), (.115, .95), (.115, 1.00), (.09, 1.02), (.09, 1.06), (.06, 1.08)], 'ottonevecchio', 0, .10, 32); tubo(curva([(-.08, .10, 1.10), (.22, -.16, 1.115), (.50, -.42, 1.12), (.78, -.60, 1.12)], 6), .026, 'legnochiaro', n=12, rr=lambda u: .8 + .6 * u)
    box(0, .10, .885, .62, .46, .05, 'ferrovecchio', .006); box(0, .10, .845, .60, .44, .045, 'legnoscuro', .008); [tubo([(a * .27, .10 + b * .19, .93), (a * .05, .10 + b * .05, 1.00)], .012, 'ferrovecchio', n=6) for a in (-1, 1) for b in (-1, 1)]
    [box(x, -.14, .625, .035, 1.42, .045, 'traversa', .006) for x in (-.30, .30)]; box(0, -.16, .665, .90, 1.30, .045, 'traversa', .010); box(0, .04, .71, .66, .62, .040, 'ferrovecchio', .005); [T(box(0, 0, 0, .07, .07, .64, 'legno', .01), (s * .38, -.72, 0), (0, 0, 0)) for s in (-1, 1)]
    v = []
    for i in range(13):
        for j in range(9): v.append(box(-.264 + i * .044, -.19 + j * .056, .748, .031, .041, .014 + R.uniform(0, .006), 'stagno', 0))
    t = [box(0, 0, 0, .66, .035, .025, 'legno', .004), box(0, 0, .62, .66, .035, .025, 'legno', .004)] + [box(s * .33, 0, 0, .030, .035, .645, 'legno', .004) for s in (-1, 1)] + [T(B.pannello('tesi', .46, .60, 0, -.018, .02), (0, 0, 0)), box(0, .004, .02, .60, .008, .60, 'lino', 0)]; T(t, (0, -.72, .725), (-34, 0, 0))
    for k in range(9): T(box(0, 0, 0, .47, .63, .006, 'cartavelina', 0), (1.04, -.52, .001 + k * .0068), (0, 0, 18 + R.uniform(-9, 9)))
    T([spesso(foglio('tesi', .47, None, .006, (.04, .02), seme=3), .004)], (1.04, -.52, .072), (0, 0, 20)); T([spesso(foglio('tesi', .47, None, .010, (.02, .10), seme=6), .004)], (-1.02, -.70, .016), (0, 0, -24))
    box(-1.12, -.08, 0, .42, .32, .03, 'legnoscuro', .008); lathe([(.12, .03), (.10, .038), (.001, .040)], 'nerolucido', -1.16, -.06, 40, chiuso=False)
    for x, y, rx, rz in ((-1.02, -.16, 0, 0), (-1.02, .20, 0, 40)): T([lathe([(.001, 0), (.085, .008), (.122, .05), (.112, .10), (.05, .135), (.032, .15)], 'cuoionero', n=36, chiuso=False), T(anello(.047, .010, 'iuta', 24, 6), (0, 0, .138)), lathe([(.030, .13), (.024, .18), (.022, .26), (.036, .32), (.034, .37), (.001, .385)], 'legnochiaro', n=24, chiuso=False)], (x, y, .032 if y < 0 else 0), (rx, 0, rz))
G.MAT.setdefault('nerolucido', ('#0b0b0d', 0, .12, 0, 0))
def fiocco(k=1.0, m='rasooro'):
    """un fiocco di raso: due cappi, il nodo, due code"""
    g = []
    for s in (-1, 1):
        q = [2 * pi * i / 26 for i in range(27)]; P = [(s * .155 * (1 - cos(x)) * .72, -.03 * sin(x), .055 + .085 * sin(x) + .05 * (1 - cos(x)) * .5) for x in q]; w = [.026 + .052 * sin(x / 2) for x in q]; v = [(x, y + e * h, z) for (x, y, z), h in zip(P, w) for e in (-1, 1)]; g.append(spesso(mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(26)], m, True), .007))
        C = curva([(0, 0, .04), (s * .09, -.06, .055), (s * .17, -.13, .020), (s * .27, -.17, .028)], 8); v = [tuple(p + Vector((e * .030 * .5, e * .036 * s, 0))) for p in C for e in (-1, 1)]; g.append(spesso(mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(C) - 1)], m, True), .006))
    return T(g + [sfera(0, 0, .058, .034, m, (1, 1.15, .9), 16)], sc=k) or g
@unita('4-2', el=17)
def podio():
    """devo meritarmi tutto? sul gradino più alto non c'è un vincitore ma un regalo"""
    B.SUP['marmovero'] = ('marble_01', 1.5, '#f2e6d0', .35, 1.05, 0, .7, .10); H = {-1: .56, 0: .84, 1: .36}
    for x, t in ((-1, '2'), (0, '1'), (1, '3')): h = H[x]; box(x * .80, .10, 0, .78, .78, h - .05, 'marmovero', .012); box(x * .80, .10, h - .055, .82, .82, .055, 'marmovero', .012); box(x * .80, .10, 0, .81, .81, .07, 'marmovero', .010); box(x * .80, .10, h - .075, .795, .795, .016, 'oroliscio', .003); a = min(.30, h - .20); T(lettere(t, a, 'oroliscio', .030), (x * .80, -.300, .07 + (h - .125 - a) / 2))
    z = .84; L = .46; g = [box(0, 0, 0, L, L, .36, 'raso', .012)] + [box(0, 0, .001, a, b, .3595, 'rasooro', .003) for a, b in ((.085, L + .008), (L + .008, .085))]; T(g, (0, .06, z), (0, 0, 14)); R = random.Random(5)
    for i in range(16): a = 2 * pi * i / 16; T(foglia(.23, .085, 'cartavelina', -.55, 8), (.12 * cos(a), .06 + .12 * sin(a), z + .30), (0, -74 + R.uniform(-9, 9) + 14 * (i % 2), math.degrees(a) + R.uniform(-9, 9)))
    c = [box(0, 0, 0, L + .035, L + .035, .10, 'raso', .012)] + [box(0, 0, .001, a, b, .1025, 'rasooro', .003) for a, b in ((.085, L + .043), (L + .043, .085))]; f = fiocco(1.12); T(f, (0, 0, .098)); T(c + f, (.21, .16, z + .52), (8, 30, 22)); lampada(0, .04, z + .44, 4.0, '#ffd48a', .08)
    M = [T(moneta(.135, 'oroliscio', 'ril-corona', sp=.022, usura=0), (0, 0, 0)), T(anello(.022, .006, 'oroliscio', 16, 6), (0, .145, .012))]; T(M, (-.80, -.10, .56), (0, 0, 24)); nastro([(-.86, .03, .574), (-.92, .16, .572), (-.98, .30, .575), (-1.10, .32, .575), (-1.19, .24, .572), (-1.225, .10, .52), (-1.225, .05, .36), (-1.235, .02, .18)], .055, 'vellutoblu', su=(.2, .3, 1)); nastro([(-.85, .03, .578), (-.84, .18, .576), (-.72, .32, .578), (-.60, .30, .576)], .055, 'vellutoblu', su=(0, 0, 1))
    for i in range(46):
        a, q = R.uniform(0, 6.3), R.random(); m = R.choice(('petalo', 'oroliscio', 'cartavelina', 'petalo2'))
        if i < 20: T(petalo(R.uniform(.045, .075), R.uniform(.022, .034), m, .5, 5, 4), (R.uniform(-.42, .42), R.uniform(-.24, .34), z + .55 + .55 * q), tuple(R.uniform(-180, 180) for _ in range(3)))
        else: x = R.uniform(-1.18, 1.18); zz = H[round(x / .80)] if abs(x - .80 * round(x / .80)) < .36 else None; T(petalo(R.uniform(.045, .075), R.uniform(.022, .034), m, .3, 5, 4), (x, R.uniform(-.24, .40) if zz else R.uniform(-.80, -.45), (zz or 0) + .006), (0, 0, R.uniform(0, 360)))
@unita('4-3', el=13)
def cannocchiale():
    """Galileo, le prove e l'autorità: il cannocchiale, Giove con le sue lune, gli appunti di quelle sere"""
    con(cuoio='cuoiorosso'); g = [lathe([(.088, 0), (.098, .02), (.088, .05), (.083, .62)], 'cuoio', n=44), lathe([(.073, .6), (.073, 1.02)], 'ottonevecchio', n=44), lathe([(.061, 1.0), (.061, 1.32)], 'cuoio', n=44), lathe([(.070, 1.30), (.078, 1.33), (.052, 1.39), (.058, 1.43), (.058, 1.45), (.020, 1.455), (.018, 1.40)], 'ottonevecchio', n=40), lathe([(.098, -.05), (.118, -.03), (.121, .03), (.106, .06)], 'ottonevecchio', n=44), lathe([(.001, -.030), (.05, -.026), (.094, -.012), (.094, .0)], vetro(ior=1.4), n=40, chiuso=False)] + [lathe([(r, z), (r + .012, z + .008), (r + .012, z + .036), (r, z + .044)], 'oroliscio', n=44) for r, z in ((.088, .10), (.086, .30), (.084, .56), (.073, .70), (.073, .95), (.061, 1.08), (.061, 1.22))]
    g += [T(anello(.030, .008, 'oroliscio', 20, 6), (.085, 0, .33), (0, 90, 0))]; g += [tubo([(.0845 * cos(a) * (1 - .06 * z / .62), .0845 * sin(a) * (1 - .06 * z / .62), z) for z in (.14, .29)], .0030, 'oroliscio', n=5) for a in [2 * pi * k / 10 for k in range(10)]]; C = Vector((-.20, .05, 1.06)); T(g, (0, 0, -.66)); T(g, C, (0, 180 + 57, -12)); T([lathe([(.060, -.20), (.066, -.17), (.045, -.15), (.045, -.10), (.070, -.08), (.070, -.05), (.03, -.02)], 'ottonevecchio', n=32), T(anello(.103, .014, 'ottonevecchio', 40, 8), (0, 0, 0), (0, 57, -12))], C)
    for k in range(3): a = rad(-84 + 120 * k); p = Vector((.62 * cos(a), .62 * sin(a), 0)); tubo([C + Vector((.03 * cos(a), .03 * sin(a), -.16)), C + Vector((p.x * .5, p.y * .5, -.16 - .44)), (C.x + p.x, C.y + p.y, .02)], .030, 'mogano', n=12, rr=lambda u: 1.15 - .4 * u + .10 * sin(u * 25) * (u < .3)); lathe([(.030, .0), (.034, .05), (.022, .08)], 'ottonevecchio', C.x + p.x * .985, C.y + p.y * .985, 16)
    T(anello(.262, .010, 'ottonevecchio', 48, 8), (C.x, C.y, .52)); [tubo([(C.x, C.y, .52), (C.x + .262 * cos(rad(-84 + 120 * k)), C.y + .262 * sin(rad(-84 + 120 * k)), .52)], .008, 'ottonevecchio', n=6) for k in range(3)]; lathe([(.016, .52), (.026, .50), (.030, .44), (.018, .36), (.001, .33)], 'ottonevecchio', C.x, C.y, 20)
    J = Vector((1.00, .22, 1.70)); q = palla('pianeta', .245, 72, 36, .8, .06); T(q, J, (6, 16, 40)); lampada(J.x - .55, J.y - .8, J.z + .35, 3.2, '#ffe6c0', .10); [sfera(J.x + d, J.y, J.z + d * .28, s, luminoso(c, 7), n=14) for d, s, c in ((-.40, .020, '#ffe2b0'), (-.62, .017, '#fff4e0'), (.40, .023, '#ffd9a0'), (.60, .019, '#e8efff'))]
    T(libro(.72, .98, .13, 'cuoioblu'), (.86, .10, 0), (0, 0, 14)); T(libro(.62, .86, .11, 'cuoio2'), (.88, .10, .13), (0, 0, 2)); T([spesso(foglio('giove_note', .80, None, .010, (.05, .08), seme=5), .005)], (.42, -.80, .016), (0, 0, -12)); T(penna(.74), (.02, -1.02, .02), (0, 0, 16)); T(calamaio('blu', .10), (1.02, -.62, 0))
def inciso(o):
    """un disegno inciso nell'ottone: la stessa immagine, ma di metallo"""
    n = 'fuso ' + o.data.materials[0].name; m = bpy.data.materials.get(n)
    if not m: m = o.data.materials[0].copy(); m.name = n; q = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); q.inputs['Metallic'].default_value = .75; q.inputs['Roughness'].default_value = .36
    o.data.materials.clear(); o.data.materials.append(m); o['mat'] = 'ottonevecchio'; return o
@unita('4-4', el=37)
def bussola():
    """che cosa rende buona un'azione: una bussola da viaggio, e nel coperchio un'indicazione di rotta"""
    g = [lathe([(.001, 0), (.82, 0), (.90, .035), (.925, .07), (.905, .09), (.925, .11), (.925, .16), (.90, .175), (.905, .20), (.885, .235), (.84, .245), (.795, .235), (.785, .20), (.785, .10), (.001, .10)], 'ottonevecchio', n=120, chiuso=False), disco('quadrante', .785, .1045), T(anello(.79, .010, 'oroliscio', 96, 8), (0, 0, .205))]
    for k in range(60): a = 2 * pi * k / 60; g.append(box(.926 * cos(a), .926 * sin(a), .112, .014, .014, .046, 'ottonevecchio', .002))
    ago = [mesh([(0, 0, .192), (0, s * .585, .170), (.066, 0, .166), (-.066, 0, .166)], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (0, 2, 3)], m) for s, m in ((1, 'raso'), (-1, 'acciaiobrunito'))]; T(ago, rot=(0, 0, -24)); g += ago + [lathe([(.012, .10), (.012, .17), (.052, .172), (.052, .188), (.030, .206), (.001, .212)], 'oroliscio', chiuso=False, n=28), lathe([(.790, .212), (.780, .2185), (.001, .2225)], vetrofine('cristallo', riflesso=.8), n=72, chiuso=False)]
    c = [lathe([(.001, .075), (.40, .070), (.72, .055), (.86, .030), (.915, .0), (.915, -.02), (.885, -.035), (.845, -.028), (.835, .004), (.001, .010)], 'ottonevecchio', n=120, chiuso=False), inciso(T(disco('coperchio', .815, 0, .30), (0, 0, .0035), (180, 0, 0))), T(anello(.822, .012, 'oroliscio', 96, 8), (0, 0, .002))]; T(c, rot=(180, 0, 0)); T(c, (0, .93, 0)); T(c, (0, 0, 0), (110, 0, 0)); T(c, (0, .90, .25))
    T(cil(0, 0, -.17, .34, .034, 'ottonevecchio', n=20), (0, .945, .235), (0, 90, 0)); [box(x, .925, .10, .07, .06, .13, 'ottonevecchio', .008) for x in (-.21, .21)]; g += [lathe([(.040, 0), (.052, .02), (.036, .05), (.050, .075), (.050, .10), (.001, .11)], 'ottonevecchio', n=24, chiuso=False)]; T(g[-1], rot=(90, 0, 0)); T(g[-1], (0, -.90, .125)); g.append(T(anello(.125, .020, 'ottonevecchio', 40, 10), (0, -1.10, .120), (14, 0, 0)))
    T(list(G.COLL.objects), (.05, -.06, .20), (0, 0, -16)); T(libro(1.62, 1.95, .20, 'cuoioverde'), (.02, .02, 0), (0, 0, -84)); catenella([(-.26, -1.13, .29), (-.44, -1.20, .24), (-.72, -1.22, .10), (-.98, -1.12, .035), (-1.14, -.92, .03), (-1.30, -.66, .03), (-1.26, -.36, .03), (-1.34, -.10, .03)], .030, 'ottonevecchio')
G.MAT.setdefault('acciaiobrunito', ('#20406f', .85, .25, 0, .1))
@unita('4-5', el=15)
def fiore():
    """l'amore è più forte della morte: una rosa che si apre dalla roccia spaccata"""
    K_ = dict(val=1.25, sat=.8); ph('rock_moss_set_02', -.62, .10, 0, 20, h=.78, pezzo=ROCCE[0], **K_); ph('rock_moss_set_02', .60, .14, 0, 200, h=.66, pezzo=ROCCE[1], **K_); ph('rock_moss_set_02', .04, .56, 0, 90, h=.60, pezzo=ROCCE[2], **K_); ph('rock_moss_set_01', -.12, -.40, 0, 60, h=.24, pezzo=ROCCE[3], val=1.1); ph('rock_moss_set_01', 1.02, -.34, 0, 10, h=.20, pezzo=ROCCE[4], val=1.1); ph('rock_moss_set_01', -1.12, -.32, 0, 140, h=.22, pezzo=ROCCE[4], val=1.1)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for a_, b_, k_ in ((Vector((.03, 0, 1.1)), Vector((-.02, 0, .06)), 31), (Vector((.30, .02, .70)), Vector((.03, -.03, .06)), 47)):      # dove lo stelo esce dalla roccia: un ciuffo di muschio e di erba
        ok, p, *_ = bpy.context.scene.ray_cast(dg, a_, (b_ - a_).normalized(), distance=(b_ - a_).length)
        if ok: cespo(ERBA, p.x, p.y - .03, p.z - .03, .055, 9, k_, .42, tinta='#dbe6a0', val=1.9); cespo([('celandine_01', q) for q in ('_a_', '_b_', '_e_')], p.x + .01, p.y - .05, p.z - .035, .05, 3, k_, .75, val=2.0)
    rosa(-.02, .0, .06, 1.54, 'rosarossa', testa=.36, seme=5, piega=.10, petali=34); q = rosa(0, 0, 0, .98, 'rosarossa', testa=.18, seme=8, piega=.12, foglie=False, petali=16); T(q, (.03, -.03, .06), (0, 23, 10)); R = random.Random(3)
    zolla = lathe([(.001, .20), (.10, .195), (.19, .155), (.27, .08), (.34, 0)], 'scavo', n=48, chiuso=False); T(zolla, (.02, -.06, 0), (0, 0, 0), (1.15, .95, 1)); [sfera(.02 + .27 * cos(k * 2.4) * (k % 5 + 2) / 6, -.08 + .24 * sin(k * 2.4) * (k % 5 + 2) / 6, .20 - .026 * (k % 5), R.uniform(.012, .030), 'scavo', (1, 1, .7), 8) for k in range(26)]
    cespo(ERBA, .02, -.12, .15, .16, 9, 21, .55, tinta='#cfdc96', val=1.6)
    for x, y, a in ((.30, -.62, 20), (-.52, -.66, 130), (.62, -.76, 250), (.05, -.86, 80), (-.86, -.60, 300)): T(petalo(.15, .085, 'rosarossa', .35, 9, 7), (x, y, .010), (R.uniform(-8, 8), R.uniform(-14, 0), a))
    cespo([('celandine_01', q) for q in ('_a_', '_b_', '_e_')], -.42, -.52, 0, .16, 7, 2, 1.7, val=2.0); cespo([('celandine_01', q) for q in ('_a_', '_b_', '_e_')], .74, -.46, 0, .16, 7, 4, 1.7, val=2.0); cespo(ERBA, -.36, -.50, 0, .24, 12, 6, .9, tinta='#cfdc96', val=1.6); cespo(ERBA, .52, -.44, 0, .24, 12, 7, .9, tinta='#cfdc96', val=1.6); cespo(ERBA, -.02, -.10, .10, .10, 7, 8, .8, tinta='#cfdc96', val=1.6)
ROCCE = ['_rock13', '_rock11', '_rock07', '_rock03', '_rock04']

# ================= quinto anno =================
@unita('5-1', el=12)
def cosmo():
    """le due vie di Lemaître: un punto di luce e un universo che si allarga, con le galassie sempre più lontane"""
    R = random.Random(12); C = Vector((0, 0, 1.16)); sfera(*C, .055, luminoso('#fff2d8', 60, 'inizio'), n=24); lampada(*C, 9, '#ffdca0', .05); P = []
    for i in range(520): d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); P.append(C + d * (.12 + .92 * R.random() ** .62))
    punti(P, .0022, .0095, 5)
    for i in range(26):
        d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); q = .24 + .74 * (i / 25) ** .8; s = .10 + .34 * q * R.uniform(.75, 1.1); o = pannello_luce(('galassia1', 'galassia2', 'galassia3')[i % 3], s, 2.6); T(o, C + d * q, (R.uniform(20, 160), R.uniform(-50, 50), R.uniform(0, 360)))
    for r, w, a, b in ((1.20, .020, 90, 0), (1.145, .014, 90, 90), (1.09, .012, 23, 14)): T([anello(r, w * .55, 'ottonevecchio', 128, 8), *[T(anello(r + e, w * .30, 'oroliscio', 128, 6), (0, 0, f)) for e, f in ((0, w * .8), (0, -w * .8))]], C, (a, b, 0))
    for k in range(36): a = 2 * pi * k / 36; T(box(0, 0, 0, .004, .05 if k % 3 == 0 else .028, .030, 'oroliscio', 0), C + Vector((1.21 * cos(a), 0, 1.21 * sin(a))), (0, 90 - math.degrees(a) + 90, 0)) if k % 36 != 27 else None
    sfera(C.x, C.y, C.z + 1.215, .030, 'oroliscio', n=16); lathe([(.52, 0), (.54, .02), (.52, .05), (.46, .06), (.44, .09)], 'mogano', n=80); lathe([(.44, .085), (.42, .10), (.20, .115), (.10, .14), (.055, .18)], 'ottonevecchio', n=64, chiuso=False)
def pannello_luce(nome, s, forza=2.5):
    """un quadratino con un'immagine accesa e trasparente (una galassia)"""
    k = f'acceso {nome}'; m = bpy.data.materials.get(k)
    if not m: stampa(nome); m, N, L, q = nodi(k); t = N.new('ShaderNodeTexImage'); t.image = immagine(LAV + f'carte/{nome}.png'); e = N.new('ShaderNodeEmission'); L.new(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = forza; a = N.new('ShaderNodeBsdfTransparent'); x = N.new('ShaderNodeMixShader'); L.new(t.outputs[1], x.inputs[0]); L.new(a.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], q.inputs[0])
    me = bpy.data.meshes.new('g'); me.from_pydata([(-s / 2, -s / 2, 0), (s / 2, -s / 2, 0), (s / 2, s / 2, 0), (-s / 2, s / 2, 0)], [], [(0, 1, 2, 3)]); B._uv(me, [(0, 0), (1, 0), (1, 1), (0, 1)]); me.materials.append(m); o = bpy.data.objects.new('g', me); G.COLL.objects.link(o); o['mat'] = 'galassia'; o.visible_shadow = False; return o
@unita('5-2', el=11)
def finestra():
    """una Chiesa dentro la storia: aprire le finestre e lasciar entrare l'aria"""
    A = lambda d, n=26: tondo(0, .24, .57 + d, 1.05, n); cornice(A(.20), A(.06), -.13, .17, 'pietrachiara', .014); cornice(A(.085), A(0), -.07, .13, 'arenaria', .010); cornice(A(.225), A(.185), -.155, -.10, 'pietrachiara', .008); box(0, -.02, .12, 1.80, .52, .12, 'pietrachiara', .015); box(0, .02, 0, 1.96, .64, .12, 'arenaria', .02); box(0, -.02, .235, 1.70, .46, .02, 'pietrachiara', .006)
    for s in (-1, 1): box(s * .665, -.05, .25, .19, .22, .11, 'pietrachiara', .010); box(s * .665, -.05, 1.24, .19, .22, .07, 'pietrachiara', .010)
    paesaggio(A(0), .125); lampada(0, -.10, 1.0, 6, '#ffe6b8', .25)
    for s in (-1, 1):
        g = []; W = .56; est = [(0, .26)] + [(0, 1.27)] + [(W - W * cos(pi / 2 * i / 12), 1.29 + W * sin(pi / 2 * i / 12)) for i in range(1, 13)] + [(W, .26)]; inn = [(.06, .33), (.06, 1.26)] + [(W - (W - .06) * cos(pi / 2 * i / 12), 1.27 + (W - .06) * sin(pi / 2 * i / 12)) for i in range(1, 12)] + [(W - .06, 1.27 + (W - .06) * .985), (W - .06, .33)]; g.append(cornice(est + est[:1], inn + inn[:1], -.022, .022, 'persiana', .004)); g.append(box(W / 2, 0, 1.0, W - .10, .036, .06, 'persiana', .004))
        for k in range(20):
            z = .35 + k * .0635
            if .95 < z < 1.05: continue
            w = W - .11 if z < 1.27 else (W - .06) - (W - sqrt(max(0, (W - .06) ** 2 - (z - 1.27) ** 2)))
            if w > .05: x1 = W - .055; g.append(T(box(0, 0, 0, w, .010, .062, 'persiana', .002), (x1 - w / 2, .0, z), (30, 0, 0)))
        g += [box(.075, -.028, z, .15, .010, .030, 'ferrovecchio', .002) for z in (.45, 1.15)] + [T(anello(.022, .005, 'ferrovecchio', 16, 6), (W - .03, -.034, .92), (90, 0, 0))]
        if s < 0: T(g, rot=(0, 0, -138)); T(g, (-.575, -.10, 0))
        else:
            for o in g: o.matrix_world = Matrix.Diagonal((-1, 1, 1, 1)) @ o.matrix_world
            T(g, rot=(0, 0, 138)); T(g, (.575, -.10, 0))
    v = []; nx, nz = 34, 26      # la tenda bianca che l'aria porta fuori
    for j in range(nz + 1):
        for i in range(nx + 1): u, t = i / nx, j / nz; f = (1 - t) ** 1.3; v.append((-.53 + .50 * u * (1 - .10 * f) + .16 * f * f * u, .06 - .42 * f * f * (.35 + .65 * u) + .030 * sin(u * 21 + 2.5 * f) * (.4 + .6 * f) + .05 * f * sin(u * 6 + 1), 1.60 * t + .42 * (1 - t) + .10 * f * f * u))
    spesso(mesh(v, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)], 'tendabianca', True), .004); tubo([(-.60, .06, 1.61), (.60, .06, 1.61)], .012, 'ottonevecchio', n=10); [sfera(s * .56, .06, 1.61, .022, 'ottonevecchio', n=12) for s in (-1, 1)]
    vaso(.40, -.12, .255, .13); vaso(-.98, -.58, 0, .17, 5)
G.MAT['tendabianca'] = ('#f7f3ea', 0, .9, 0, .03)
def vaso(x, y, z, r=.14, seme=2):
    """un vaso di gerani"""
    R = random.Random(seme); g = [lathe([(.62 * r, 0), (.68 * r, .02), (.90 * r, 1.25 * r), (1.06 * r, 1.28 * r), (1.08 * r, 1.55 * r), (.98 * r, 1.56 * r), (.92 * r, 1.35 * r), (.001, 1.32 * r)], 'argilla', n=44, chiuso=False)]; P = [Vector((r * .75 * R.gauss(0, .55), r * .75 * R.gauss(0, .55), r * R.uniform(1.6, 2.7))) for _ in range(26)]
    for p in P: g.append(tubo([(p.x * .3, p.y * .3, 1.3 * r), (p.x * .7, p.y * .7, p.z * .8), tuple(p)], .010 * r / .14, 'fogliascura', n=5))
    g += fronda(P, 420, .42 * r, .17 * r, ('foglia', 'fogliascura', 'ficoverde'), (.32 * r, .32 * r, .16 * r), seme, 0)
    for k in range(9): a = 2.4 * k; q = r * (.25 + .10 * k); c = Vector((q * cos(a), q * sin(a), r * (3.2 - .10 * k))); g.append(tubo([(c.x * .4, c.y * .4, 1.8 * r), tuple(c)], .008 * r / .14, 'foglia', n=5)); g += [T(fiorellino(.20 * r, R.choice(('petalo', 'raso', 'petalo2'))), c + Vector((R.gauss(0, .16) * r, R.gauss(0, .16) * r, R.gauss(0, .10) * r)), (R.uniform(-50, 50), R.uniform(-50, 50), R.uniform(0, 360))) for _ in range(7)]
    return T(g, (x, y, z)) or g
@unita('5-3', el=20)
def scheda():
    """che cosa deleghiamo alle macchine: una scheda vera, con al centro la luce di un rosone"""
    con(pietrascura='plastica', ferro='alluminio', ottone='ottone', blu='smaltonotte'); G.MAT['scheda'] = ('#0c4a33', 0, .4, 0, .1); foglio_piano('pista', 2.06, 1.66, .0508); R = random.Random(9)
    for x, y in ((-.84, -.18), (.86, -.34), (-.60, .72), (.52, -.74)): lathe([(.060, .05), (.060, .062), (.052, .066), (.052, .225), (.046, .235), (.001, .236)], 'smaltonotte', x, y, 28, chiuso=False); lathe([(.046, .236), (.046, .239), (.001, .239)], 'alluminio', x, y, 28, chiuso=False); box(x - .035, y, .066, .012, .10, .158, 'avorio', 0)
    for i in range(34):
        x, y = R.uniform(-.98, .98), R.uniform(-.78, .78)
        if abs(x) < .70 and abs(y) < .64: continue
        a = R.choice((0, 90)); T([box(0, 0, 0, .030, .036, .022, 'plastica' if i % 2 else 'cuoio2', .002), box(-.021, 0, 0, .012, .036, .024, 'alluminio', .001), box(.021, 0, 0, .012, .036, .024, 'alluminio', .001)], (x, y, .051), (0, 0, a))
    for k in range(6): box(.90, .52 - .0 - k * .030, .05, .10, .014, .07, 'ottone', .001)
    box(.90, .445, .05, .15, .22, .055, 'plastica', .004); T([anello(.055, .020, 'rame', 28, 8), *[T(anello(.024, .0065, 'rame', 12, 5), (.055 * cos(a), .055 * sin(a), 0), (90, 0, math.degrees(a))) for a in [2 * pi * k / 18 for k in range(18)]]], (-.34, .74, .082))
    for k in range(12): box(-.94, -.60 + k * .032 - .02, .05, .10, .018, .012, 'oroliscio', .001)
    [sfera(x, y, .066, .015, luminoso(c, 9), n=10) for x, y, c in ((-.92, .74, '#7dffa0'), (-.84, .74, '#ffd070'), (.94, .74, '#7db8ff'))]
    for x, s in ((.0, 1),): [box(x + .26 * q, -.735, .05, .20, .10, .035, 'plastica', .004) for q in (-1, 0, 1)]; [box(x + .26 * q - .085 + .0189 * j, -.735 + e * .058, .05, .008, .022, .014, 'alluminio', 0) for q in (-1, 0, 1) for j in range(10) for e in (-1, 1)]
    G.o_chip()
    for c in G.MAT_EM: G.MAT[c] = (c, 0, .3, 2.6, 0); G._m.pop((c, False), None)
    for o in list(G.COLL.objects):
        if o.get('mat') in G.MAT_EM: metti(o, o['mat'])
        elif o.get('mat') == 'scheda': o.data.materials.clear(); o.data.materials.append(mat('scheda'))
def foglio_piano(nome, w, h, z, ruv=.42): me = bpy.data.meshes.new('fp'); me.from_pydata([(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)], [], [(0, 1, 2, 3)]); B._uv(me, [(0, 0), (1, 0), (1, 1), (0, 1)]); me.materials.append(stampa(nome, ruv)); o = bpy.data.objects.new('fp', me); G.COLL.objects.link(o); o['mat'] = 'carta'; return o
@unita('5-4', el=19)
def ceppo_vivo():
    """il male ha l'ultima parola? dal ceppo tagliato spunta un germoglio (Is 11,1)"""
    from mathutils import noise
    n = 120; R = random.Random(9); f0 = [1 + .075 * sin(3 * a + 1) + .055 * sin(7 * a) + .035 * sin(13 * a + 2) + .018 * sin(29 * a) for a in [2 * pi * i / n for i in range(n)]]; P = [(1.02, 0), (.86, .07), (.76, .16), (.70, .28), (.665, .42), (.65, .56), (.645, .68), (.635, .725), (.612, .748)]; v = []
    for k, (r, z) in enumerate(P):
        for i in range(n): a = 2 * pi * i / n; c = 1 + (f0[i] - 1) * (1.6 - .8 * k / 8); q = noise.fractal(Vector((cos(a) * 3, sin(a) * 3, z * 3)), .9, 2, 5) * .035; v.append(((r * c + q) * cos(a), (r * c + q) * sin(a) * .96, z + (.035 * sin(5 * a) if k > 5 else 0)))
    mesh(v, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(P) - 1) for i in range(n)], 'corteccia', True); b = v[-n:]; me = bpy.data.meshes.new('t'); w = [(0, 0, .752)] + b; me.from_pydata(w, [], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]); B._uv(me, [(.5 + x / 1.42, .5 + y / 1.42) for x, y, _ in w]); me.materials.append(stampa('anelli_legno', .8)); o = bpy.data.objects.new('t', me); G.COLL.objects.link(o); o['mat'] = 'carta'
    for a, L, r in ((18, .56, .11), (62, .34, .07), (98, .46, .10), (150, .40, .08), (176, .58, .12), (214, .44, .09), (252, .52, .11), (286, .36, .07), (322, .56, .11)): tubo(curva([(cos(rad(a + 7 * sin(i * 1.3 + a))) * (.60 + L * i / 5), sin(rad(a + 7 * sin(i * 1.3 + a))) * (.58 + L * i / 5), .20 * (1 - i / 5) ** 1.6 + .012) for i in range(6)], 4), r, 'corteccia', n=14, rr=lambda u: 1.15 - .92 * u)
    q = SC.germoglio(.98, 4); T(q, (.10, -.12, .745), (0, 3, 20), (1.05, 1.05, 1)); q = SC.germoglio(.42, 7); T(q, (-.30, .06, .742), (0, -10, 80)); lampada(-.10, -.75, 1.75, 2.6, '#fff0c0', .15)
    for x, y, s, g in ((-.92, -.42, 1, 10), (.96, -.30, 2, 140), (-.80, .62, 3, 250)): ph('fern_02', x, y, 0, g, k=.72, pezzo=FELCI[s], val=1.5)
    cespo(ERBA, -.62, -.66, 0, .26, 14, 3, .9, tinta='#cfdc96', val=1.6); cespo(ERBA, .62, -.70, 0, .26, 14, 5, .9, tinta='#cfdc96', val=1.6); cespo([('celandine_01', q) for q in ('_a_', '_b_', '_e_')], .30, -.86, 0, .22, 6, 4, 1.3, val=1.3); cespo([('periwinkle_plant', q) for q in ('_04_', '_05_', '_06_')], -.34, -.90, 0, .16, 5, 6, 1.1, val=1.4)
    for x, y, h in ((.82, -.52, .15), (.92, -.46, .10), (.76, -.62, .09)): lathe([(.020, 0), (.016, h * .6), (.018, h * .8)], 'avorio', x, y, 14); lathe([(.001, h * .78), (.050, h * .74), (.062, h * .82), (.045, h * 1.02), (.001, h * 1.12)], 'fungo', x, y, 24, chiuso=False)
FELCI = ['_a', '_b', '_c', '_d']; G.MAT['fungo'] = ('#a5552c', 0, .4, 0, .25)
@unita('5-5', el=17)
def covone():
    """promesse, lavoro, speranza: il covone legato con un nastro, le due fedi, il pane"""
    con(nastro='raso'); a = sys.argv[1:2]; sys.argv[1:2] = ['glb'] if a == ['glb'] else ['render']; G.o_covone(); sys.argv[1:2] = a
    for o in list(G.COLL.objects):
        if o.get('mat') in ('pane', 'mollica'): bpy.data.objects.remove(o)
        elif o.get('mat') == 'oro': metti(o, 'oroliscio')
    b = [ph('wooden_cutting_board', -.96, -.44, 0, 24, l=.92)] ; T(pane(.33, seme=3, alto=.62), (-.96, -.42, quota(b) - .002), (0, 0, 30)); T(ciotola(.20, 'argilla'), (.98, -.40, 0)); R = random.Random(3)
    v, f = [], []
    for i in range(260): a_, q = R.uniform(0, 6.3), .165 * sqrt(R.random()); c = Vector((.98 + q * cos(a_), -.40 + q * sin(a_), .070 + .030 * (1 - q / .165) + .008 * R.random())); d = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, .3))).normalized(); e = d.orthogonal().normalized(); h = d.cross(e); k = len(v); v += [c - d * .026, c + e * .011, c + h * .011, c - e * .011, c - h * .011, c + d * .026]; f += [(k, k + 1 + j, k + 1 + (j + 1) % 4) for j in range(4)] + [(k + 5, k + 1 + (j + 1) % 4, k + 1 + j) for j in range(4)]
    mesh(v, f, 'spiga', True)

# ================= la nicchia, l'inquadratura, i modelli =================
_SUP, _MAT = dict(B.SUP), dict(G.MAT); ESP = .78
def azzera():
    """i materiali scambiati da con() tornano al loro posto"""
    for k in [k for k in G._m if B.SUP.get(k[0]) != _SUP.get(k[0]) or G.MAT.get(k[0]) != _MAT.get(k[0])]: G._m.pop(k)
    B.SUP.clear(); B.SUP.update(_SUP); G.MAT.clear(); G.MAT.update(_MAT)
def nuovo(idd): azzera(); pulito(); G.MAT_EM.clear(); random.seed(1); G.ORA = idd; O[idd]()
def inquadra(idd):
    """la stessa inquadratura di sempre: l'oggetto al centro della nicchia, con il basamento sotto"""
    import numpy as np
    v = VISTA[idd]; sc = bpy.context.scene; cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.lens = 62; cam.sensor_width = 36; th = 18 / 62; tv = th * 2 / 3; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    P = np.array([o.matrix_world @ Vector(b) for o in G.COLL.objects if o.type == 'MESH' and not o.get('fuori') and not o.hide_render for b in o.evaluated_get(dg).bound_box]); az, el = rad(v.get('az', -4)), rad(v.get('el', 14.5)); d = Vector((sin(az) * cos(el), -cos(az) * cos(el), sin(el))); q = (-d).to_track_quat('-Z', 'Y'); R = np.array(q.to_matrix()); c = np.array([0, 0, max(0, P[:, 2].min()) + (P[:, 2].max() - max(0, P[:, 2].min())) * v.get('alto', .47)]); D = 8.0
    for _ in range(14):
        X = (P - (c + np.array(d) * D)) @ R; x, y = X[:, 0] / -X[:, 2], X[:, 1] / -X[:, 2]; k = max(abs(x).max() / (th * .76), (y.max() - y.min()) / 2 / (tv * .73)); c = c + R[:, 1] * (y.max() + y.min() - .04 * tv) / 2 * D * .9; D *= k ** .9
    D /= v.get('zoom', 1); co.location = Vector(c) + d * D; co.rotation_euler = q.to_euler(); cam.dof.use_dof = True; cam.dof.focus_distance = D - .25; cam.dof.aperture_fstop = 1.6; print('   ', idd, 'largo', round(float(P[:, 0].max() - P[:, 0].min()), 2), 'alto', round(float(P[:, 2].max()), 2), 'distanza', round(D, 2)); return co
def nicchia(idd): azzera(); anno = int(idd[0]) or int(idd[2]); palco(anno, 'tondo', capitolo=int(idd[2]) - 1 if idd[0] != '0' else 2)
def fondo(file, camp, perc, cam):
    """la nicchia senza l'oggetto. Restano il chiarore delle sue fiamme e la sua ombra sul muro: così il modello 3D ci si posa sopra senza stacchi"""
    import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as sfuma
    M = [o for o in G.COLL.objects if o.type == 'MESH' and not o.hide_render]
    for o in M: o.hide_render = True
    scatta(file, camp, perc, ESP)
    for o in M: o.hide_render = False; o.visible_camera = False
    scatta(file + '.ombra.png', 48, max(12, perc // 3), ESP); N = Image.open(file).convert('RGB'); A = np.asarray(Image.open(file + '.ombra.png').convert('RGB'), float) / 255; h, w = A.shape[:2]; n = np.asarray(N.resize((w, h), Image.BOX), float) / 255; N = np.asarray(N, float) / 255
    def muro(w, h):   # 1 dove si vede il muro, 0 dove c'è il basamento
        f = Vector(cam['d']); x = f.cross(Vector((0, 0, 1))).normalized(); y = x.cross(f); k = math.tan(rad(cam['fov']) / 2); a, b = np.meshgrid(((np.arange(w) + .5) / w * 2 - 1) * k * w / h, (1 - (np.arange(h) + .5) / h * 2) * k); d = np.array(f) + a[..., None] * np.array(x) + b[..., None] * np.array(y); o = np.array(cam['p']); q = o + d * (-o[2] / np.minimum(d[..., 2], -1e-6))[..., None]; sopra = (d[..., 2] < 0) & (np.hypot(q[..., 0], q[..., 1]) < 1.65)
        A_, B_, C_ = d[..., 0] ** 2 + d[..., 1] ** 2, d[..., 0] * o[0] + d[..., 1] * o[1], o[0] ** 2 + o[1] ** 2 - 1.65 ** 2; D_ = B_ * B_ - A_ * C_; z = o[2] + d[..., 2] * (-B_ - np.sqrt(np.maximum(D_, 0))) / A_; return 1. - (sopra | ((D_ > 0) & (z < 0) & (z > -.7)))
    m = muro(w, h); L = np.log((A + .02) / (n + .02)).clip(-1.4, .7); s = sfuma(m, 1.6) + 1e-4; R = np.dstack([sfuma(L[..., i] * m, 1.6) / s for i in range(3)]); H, W = N.shape[:2]; R = np.dstack([np.asarray(Image.fromarray(R[..., i].astype('f4')).resize((W, H), Image.BICUBIC)) for i in range(3)]); m = sfuma(muro(W, H), 1.2)[..., None]
    Image.fromarray(((N * np.exp(R * m)).clip(0, 1) * 255 + .5).astype('uint8')).save(file); os.remove(file + '.ombra.png')
    for o in M: o.visible_camera = True
def sagoma(file, perc=60):
    """solo dove c'è l'oggetto e dove no (la trasparenza dell'immagine): serve a sagome.py per gli elenchi del telefono"""
    sc = bpy.context.scene; r = sc.render; suoi = set(G.COLL.objects)
    for o in sc.objects:
        if o not in suoi: o.visible_camera = False
    r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1200, 800, perc; r.film_transparent = True; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 1; sc.cycles.transparent_max_bounces = 24; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = file; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    from PIL import Image
    modo, dest, camp, perc = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(dest, exist_ok=True)
    for idd in sys.argv[5:]:
        t = time.time(); f = f'{dest}/{idd}'
        try:
            nuovo(idd); t1 = time.time(); co = inquadra(idd); nicchia(idd); bpy.context.view_layer.update(); fw = co.matrix_world.to_3x3() @ Vector((0, 0, -1)); cam = dict(p=[round(x, 4) for x in co.location], d=[round(x, 4) for x in fw], fov=round(math.degrees(2 * math.atan(18 / 62 * 2 / 3)), 4))
            if modo in ('render', 'tutto'): scatta(f + '.png', camp, perc, ESP); cam['perno'] = B.grigio(Image.open(f + '.png')); rifinisci(f + '.png', f + '-f.png', (12 * perc, 8 * perc)); json.dump(cam, open(f + '-cam.json', 'w'))
            if modo in ('nicchia', 'tutto'): cam = json.load(open(f + '-cam.json')); fondo(f + '-n.png', camp, perc, cam); rifinisci(f + '-n.png', f + '-n-f.png', (12 * perc, 8 * perc), perno=cam['perno'])
            if modo in ('sagoma', 'tutto'): sagoma(f + '-a.png')
            print('FATTO', idd, round(t1 - t, 1), '+', round(time.time() - t1, 1), 's', flush=True)
        except Exception as e: import traceback; print('Error', idd, repr(e)); traceback.print_exc()
