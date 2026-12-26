"""Gli arredi: oggetti fatti a mano che tornano in più scene (brocche, penne, telefoni, corone, fiori, case, tende…).
Tutti poggiano a z=0 e guardano verso chi osserva (-y); le misure sono in unità di scena (5 = 1 metro)."""
from banco import *
import banco as B
G.MAT.update(smaltorosso=('#b3202a', 0, .12, 0, .05), cartapacco=('#c99e62', 0, .8, 0, .2), venafico=('#93a865', 0, .5, 0, .2), alloro=('#3f6b3a', 0, .45, 0, .2), alloro2=('#5d8a4a', 0, .45, 0, .2), fogliascura=('#2f6a34', 0, .5, 0, .3), scorza=('#6a4a32', 0, .85, 0, .8), fiorebianco=('#f6eef0', 0, .5, 0, .06), fiorerosa=('#f3b9c8', 0, .5, 0, .1), polline=('#e3b23a', 0, .7, 0, .3), serpe=('#3f5a34', 0, .4, 0, .6), pelle_=('#5a3a22', 0, .6, 0, .4), uovo=('#8fc0bd', 0, .45, 0, .35), acciaio=('#c4c8ce', 1, .22, 0, .04), nerolucido=('#0c0c10', 0, .08, 0, 0), bianco=('#e9e6df', 0, .5, 0, .06), smaltoblu=('#1f4f9e', 0, .12, 0, .1), smaltoverde=('#2c6b57', 0, .12, 0, .2), smaltobianco=('#ece4d2', 0, .16, 0, .15), celeste=('#7fb2c8', 0, .5, 0, .1), arancio=('#d9691f', 0, .5, 0, .1), giallo=('#e6b030', 0, .5, 0, .1), viola=('#5e3596', 0, .5, 0, .1), intonacochiaro=('#e6d3b0', 0, .9, 0, .35), acqua=('#2f6f86', .0, .06, 0, .1))
def curva(P, n=8, chiuso=False):
    """passa morbida per i punti (Catmull-Rom)"""
    P = [Vector(p) for p in P]; k = len(P); r = []
    for i in range(k if chiuso else k - 1):
        a, b, c, d = (P[(i + q) % k] if chiuso else P[min(max(i + q, 0), k - 1)] for q in (-1, 0, 1, 2))
        for j in range(n): t = j / n; r.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return r if chiuso else r + [P[-1]]
def filo(P, r, m, n=8, chiuso=False, rr=None): return tubo(curva(P, 8, chiuso), r, m, chiuso, n, rr)
def liscio(o, liv=1): s = o.modifiers.new('ss', 'SUBSURF'); s.levels = s.render_levels = liv; return o
def spesso(o, sp=.012, off=0): s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = sp; s.offset = off; return o
def vetrofine(nome='vetrofine', tinta=(1, 1, 1), riflesso=1.0, bordo=0, ruv=.02):
    """vetro sottile (campane, bicchieri, vetrine): si vede attraverso senza deformare; bordo = quanto si accende il profilo"""
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    m, N, L, o = nodi(nome); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*tinta, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = ruv; w = N.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .12; k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.inputs[1].default_value = .75 * riflesso; k.inputs[2].default_value = .035 * riflesso; L.new(w.outputs['Facing'], k.inputs[0]); x = N.new('ShaderNodeMixShader'); L.new(k.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); u = x.outputs[0]
    if bordo: e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, .93, .84, 1); e.inputs[1].default_value = 1; w2 = N.new('ShaderNodeLayerWeight'); w2.inputs[0].default_value = .28; q = N.new('ShaderNodeMath'); q.operation = 'POWER'; q.inputs[1].default_value = 3.2; L.new(w2.outputs['Facing'], q.inputs[0]); r = N.new('ShaderNodeMath'); r.operation = 'MULTIPLY'; r.inputs[1].default_value = bordo; L.new(q.outputs[0], r.inputs[0]); y = N.new('ShaderNodeMixShader'); L.new(r.outputs[0], y.inputs[0]); L.new(u, y.inputs[1]); L.new(e.outputs[0], y.inputs[2]); u = y.outputs[0]
    L.new(u, o.inputs[0]); return m
def lima(v, f, giri=6):
    """arrotonda il bordo di un pezzo fatto di quadretti: niente scalini lungo la rottura"""
    c = {}
    for q in f:
        for a, b in zip(q, q[1:] + q[:1]): c[(min(a, b), max(a, b))] = c.get((min(a, b), max(a, b)), 0) + 1
    vic = {}; [(vic.setdefault(a, []).append(b), vic.setdefault(b, []).append(a)) for (a, b), n in c.items() if n == 1]; P = [Vector(p) for p in v]
    for _ in range(giri):
        Q = {a: P[a] * .4 + (P[k[0]] + P[k[1]]) * .3 for a, k in vic.items() if len(k) == 2}
        for a, p in Q.items(): P[a] = p
    return [tuple(p) for p in P]

# ---------- vasi ----------
def brocca(h=.9, m='argilla', manico=True, larga=1.0, fascia=None):
    r = h * .34 * larga; pr = [(.55 * r, 0), (.62 * r, .02 * h), (.60 * r, .04 * h), (.88 * r, .20 * h), (1.0 * r, .40 * h), (.90 * r, .58 * h), (.55 * r, .74 * h), (.42 * r, .82 * h), (.46 * r, .92 * h), (.58 * r, .985 * h), (.56 * r, 1.0 * h), (.49 * r, .985 * h), (.38 * r, .90 * h), (.36 * r, .82 * h), (.40 * r, .70 * h), (.001, .66 * h)]
    g = [lathe(pr, m, n=64, chiuso=False)]; q = g[0]
    for v in q.data.vertices:   # il becco
        t = max(0, v.co.z / h - .86) / .14; a = atan2(v.co.y, v.co.x); k = math.exp(-((a - pi * (1 if a > 0 else -1)) / .45) ** 2) * t; v.co.x -= .30 * r * k; v.co.z += .03 * h * k
    if manico: g.append(filo([(.40 * r, 0, .90 * h), (.80 * r, 0, .95 * h), (1.16 * r, 0, .80 * h), (1.15 * r, 0, .60 * h), (.93 * r, 0, .46 * h)], .042 * h, m, 12))
    if fascia: g += [T(anello(r * k, .008 * h, fascia, 64, 6), (0, 0, z * h)) for k, z in ((1.002, .36), (1.002, .42), (.985, .48))]
    return g
def ciotola(r=.4, m='argilla', orlo=None, alta=.42):
    h = r * alta; g = [lathe([(.35 * r, 0), (.38 * r, .10 * h), (.72 * r, .42 * h), (.95 * r, .88 * h), (1.0 * r, h), (.97 * r, 1.01 * h), (.90 * r, .86 * h), (.66 * r, .46 * h), (.30 * r, .22 * h), (.001, .20 * h)], m, n=64, chiuso=False)]
    if orlo: g.append(T(anello(.985 * r, .012, orlo, 64, 6), (0, 0, h)))
    return g
def calamaio(m='nero', r=.13):
    return [lathe([(r, 0), (r * 1.05, .02), (r * 1.05, r * .9), (r * .8, r * 1.25), (r * .45, r * 1.38), (r * .45, r * 1.62), (r * .56, r * 1.68), (r * .56, r * 1.78), (r * .36, r * 1.78), (r * .34, r * 1.45), (.001, r * 1.4)], m, n=48, chiuso=False), T(anello(r * .56, .010, 'ottone', 36, 8), (0, 0, r * 1.74)), T(anello(r * 1.05, .008, 'ottone', 36, 8), (0, 0, r * .45))]
def penna(L=1.15, col='#efe9dc', punta='#c9b48a'):
    """penna d'oca, distesa lungo x: la punta a x=0"""
    n, k = 34, 7; v, f = [], []; asse = lambda u: Vector((L * u, .10 * L * sin(u * 1.9) * u, .02 * sin(u * 3)))
    for i in range(n + 1):
        u = .24 + .76 * i / n; c = asse(u); w = .085 * L * (sin(pi * min(1, ((u - .24) / .76) ** .62 * .96 + .02)) ** .7)
        for j in range(-k, k + 1): t = j / k; b = w * (1.15 if t > 0 else .62); tag = (.10 * b * ((i * 7 + 3) % 5 == 0) * abs(t)); v.append(c + Vector((.55 * abs(t) * b, t * (b - tag), .045 * L * t * t * .5 + .004 * (i % 2) * abs(t))))
    q = 2 * k + 1
    for i in range(n):
        for j in range(2 * k): a = i * q + j; f.append((a, a + 1, a + q + 1, a + q))
    o = spesso(mesh(v, f, col, True), .003); g = [o, tubo([asse(u / 20) + Vector((0, 0, .004)) for u in range(20)], .013 * L, punta, n=8, rr=lambda u: (.5 + 3 * u if u < .12 else .9) * (1 - .75 * u))]; g.append(T(cil(0, 0, 0, .05 * L, .006 * L, 'inchiostro', .001), (.03 * L, 0, 0), (0, -90, 0))); return g
def scatolone(): pass

# ---------- telefono, busta, quadri ----------
def telefono(nome, w=.40, h=.84, lum=1.1, cornice_='nerolucido'):
    """uno smartphone disteso, con lo schermo acceso"""
    n = 8; R = .055; P = []
    for cx, cy, a0 in ((w / 2 - R, h / 2 - R, 0), (-w / 2 + R, h / 2 - R, 90), (-w / 2 + R, -h / 2 + R, 180), (w / 2 - R, -h / 2 + R, 270)): P += [(cx + R * cos(rad(a0 + 90 * i / n)), cy + R * sin(rad(a0 + 90 * i / n))) for i in range(n + 1)]
    o = T(estrudi(P, 0, .042, cornice_, .008), (0, 0, .042), (-90, 0, 0)); o2 = T(foglio(nome, w - .035, h - .035, 0, n=2, ruv=.10, lum=lum), (0, 0, .0435)); return [o, o2, T(box(0, 0, 0, .006, .10, .014, 'alluminio', .002), (w / 2, .12, .014)), T(box(0, 0, 0, .006, .16, .014, 'alluminio', .002), (-w / 2, .14, .014))]
def busta(w=.95, h=.62, m='carta', chiusa=True, segno='croce', nome=None):
    """una busta di carta con il sigillo, distesa"""
    g = [box(0, 0, 0, w, h, .012, m, .003)]
    if nome: g.append(T(foglio(nome, w * .98, h * .98, .0), (0, 0, .0135))); return g
    a, b = w / 2, h / 2; y = -.10 * h; g += [mesh([(-a, b, .0135), (a, b, .0135), (.02, y - .02, .020), (-.02, y - .02, .020)], [(0, 3, 2, 1)], m), mesh([(-a, -b, .013), (a, -b, .013), (0, .06 * h, .016)], [(0, 1, 2)], m), tubo([(-a, b, .0145), (0, y - .02, .022), (a, b, .0145)], .003, 'cuoio', n=5)]
    if chiusa: g += T(sigillo(.10, segno=segno), (0, y, .016))
    return g
def quadro(nome, w, h, m='oro', sp=.10):
    """un quadro in piedi: cornice lavorata e immagine di carte.py"""
    g = [pannello(nome, w, h, 0, -.012, 0)]; pr = [(0, 0), (.02, .02), (.045, .012), (.07, .04), (.10, .035), (.12, .012), (.12, -.03), (0, -.03)]; v, f = [], []; k = len(pr)
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v += [(sx * (w / 2 + d * sp / .10), -a * sp / .10 - .012, h / 2 + sz * (h / 2 + d * sp / .10)) for d, a in pr]
    for c in range(4):
        for i in range(k - 1): a, b = c * k + i, ((c + 1) % 4) * k + i; f.append((a, b, b + 1, a + 1))
    g.append(mesh(v, f, m)); d = .07 * sp / .10
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)): g += [T([foglia(sp * 1.5, sp * .5, m, .4, 6) for _ in (0,)], (sx * (w / 2 + d * .5), -.05 * sp / .10, h / 2 + sz * (h / 2 + d * .5)), (90, 0, q)) for q in (0, 90, 180, 270, 45, 135, 225, 315)]
    n = max(6, int(w / .11)); g += [sfera(-w / 2 + w * i / n, -.035 * sp / .10 - .012, z, .012, m, n=8) for i in range(n + 1) for z in (-d, h + d)]; n = max(6, int(h / .11)); g += [sfera(x, -.035 * sp / .10 - .012, h * i / n, .012, m, n=8) for i in range(n + 1) for x in (-w / 2 - d, w / 2 + d)]; g.append(box(0, .04, -d, w + d, .02, h + 2 * d, 'legnoscuro', 0)); return T(g, (0, 0, sp * 1.2))
def cavalletto(nome, w=.95, h=.72, alto=1.75):
    """un cavalletto da pittore con la tela"""
    g = [T(box(x, 0, 0, .05, .045, alto, 'legno', .008), rot=(-8, -5 * (1 if x > 0 else -1), 0)) for x in (-.36, .36)] + [T(box(0, .55, 0, .05, .045, alto * .96, 'legno', .008), rot=(14, 0, 0)), T(box(0, -.09, .50, 1.05, .11, .05, 'legno', .01), (0, .0, 0)), T(box(0, .06, alto * .80, .62, .05, .06, 'legno', .01))]
    t = [box(0, .02, 0, w, .045, h, 'lino', .006), pannello(nome, w * .995, h * .995, 0, -.0045, .002)]; T(t, rot=(-9, 0, 0)); T(t, (0, -.055, .55)); return g + t
def tavolozza(r=.42):
    P = [(r * (1 + .10 * cos(2 * a) + .06 * cos(3 * a + 1)) * cos(a), .74 * r * (1 + .08 * cos(3 * a)) * sin(a)) for a in [2 * pi * i / 48 for i in range(48)]]; g = [T(estrudi(P, 0, .022, 'legnochiaro', .005), (0, 0, .022), (-90, 0, 0))]; R = random.Random(4)
    for i, c in enumerate(('rosso', 'giallo', 'celeste', 'smaltoblu', 'fogliascura', 'bianco', 'arancio', 'viola')): a = 2.9 - i * .42; g += [sfera(.70 * r * cos(a) + R.uniform(-.01, .01), .50 * r * sin(a), .026, .040, c, (1.25, .9, .45), 14), sfera(.70 * r * cos(a) + .02, .50 * r * sin(a) + .012, .036, .022, c, (1, 1, .7), 10)]
    return g
def pennello(L=.85, m='legno', c='rosso'):
    """disteso lungo x, setole a x=0"""
    return [T(lathe([(.001, 0), (.012, .02), (.020, .07), (.017, .12)], 'scorza', n=14, chiuso=False), rot=(0, 90, 0)), T(lathe([(.001, -.004), (.013, .02), (.018, .05)], c, n=14, chiuso=False), rot=(0, 90, 0)), T(cil(0, 0, .12, .10, .018, 'acciaio', .015, 16), rot=(0, 90, 0)), T(lathe([(.015, .22), (.021, .32), (.012, .7 * L), (.007, L), (.001, L)], m, n=14, chiuso=False), rot=(0, 90, 0))]

# ---------- fiori, rami, frutti ----------
def petalo(L, w, m, apre=.6, n=9, k=7, coppa=.55, bordo=.10):
    """un petalo: coppa in basso, bordo che si arriccia in fuori. Sta in piedi lungo z, attaccato a (0,0,0)"""
    v, f = [], []
    for i in range(n + 1):
        u = i / n; W = w * (sin(pi * min(1, u * .80 + .06)) ** .7); y = -apre * L * u ** 1.6 - bordo * max(0, u - .72) ** 1.3 * 5 * L
        for j in range(k + 1): t = 2 * j / k - 1; v.append((W * t, y + coppa * W * t * t * (1 - .45 * u), L * (u - .06 * t * t * u - .10 * max(0, u - .75) * 2)))
    for i in range(n):
        for j in range(k): a = i * (k + 1) + j; f.append((a, a + 1, a + k + 2, a + k + 1))
    return spesso(liscio(mesh(v, f, m, True)), .0035)
def boccio(testa, m, gambo, seme=3, n=24):
    r = random.Random(seme); c = []
    for i in range(n):
        t = i / (n - 1); L = testa * (.62 + .42 * t); o = petalo(L, testa * (.20 + .34 * t), m, .04 + .62 * t ** 1.7, coppa=1.15 - .75 * t, bordo=.02 + .16 * t); T(o, (0, -.012 - .075 * t * testa / .3, .02 * (1 - t) - .03 * t), (r.uniform(-4, 4), 0, 0)); T(o, (0, 0, 0), (0, 0, 137.5 * i + r.uniform(-8, 8))); c.append(o)
    k = testa / .30; return c + [T(T(petalo(.15 * k, .026 * k, gambo, .35, coppa=.25), (0, -.012 * k, -.035 * k), (88 + 9 * (q % 2), 0, 0)), (0, 0, 0), (0, 0, 72 * q + 11)) for q in range(5)] + [sfera(0, 0, -.035 * k, .036 * k, gambo, (1, 1, 1.35), 16)]      # sotto, il calice: cinque foglioline che scendono in fuori
def fogliadirosa(L, m):
    """una fogliolina di rosa: orlo a dentini, piega al centro, nervatura"""
    n = 18; v, f = [], []
    for i in range(n + 1):
        u = i / n; h = .33 * L * sin(pi * u ** .82) ** .85 * (1 + (.10 if i % 2 else -.04)); z = .16 * L * sin(u * 2.6) - .10 * L * u * u
        v += [(L * u - (.03 * L if i % 2 else 0), -h, z + .30 * h), (L * u, -.45 * h, z + .10 * h), (L * u, 0, z), (L * u, .45 * h, z + .10 * h), (L * u - (.03 * L if i % 2 else 0), h, z + .30 * h)]
    f = [(5 * i + j, 5 * i + 5 + j, 5 * i + 6 + j, 5 * i + 1 + j) for i in range(n) for j in range(4)]; return [spesso(mesh(v, f, m, True), .003), tubo([(L * u, 0, .16 * L * sin(u * 2.6) - .10 * L * u * u + .003) for u in [k / 10 for k in range(11)]], .0035, 'ficoverde', n=5, rr=lambda u: 1.3 - u)]
def rosa(x, y, z, h, m='rosa', gambo='fogliascura', testa=.30, seme=3, piega=.10, foglie=True, petali=24):
    """una rosa vera: petali a spirale che si aprono, spine, foglie"""
    P = [(x + piega * sin(pi * i / 16) * .5, y, z + h * .80 * i / 16) for i in range(17)]; g = [tubo(P, .016, gambo, n=8, rr=lambda u: 1.2 - .3 * u)]
    for k in range(5): g.append(T(lathe([(.010, 0), (.001, .035)], gambo, n=6, chiuso=False), P[3 + 2 * k], (90, 0, 137 * k)))
    g += T(boccio(testa, m, gambo, seme, petali), P[-1], (8, 6, 0))
    for s, k, L in ((1, 6, .30), (-1, 9, .27), (1, 12, .2)) if foglie else ():
        f = [tubo([(-.01, 0, 0), (L * .45, 0, .02), (L * .95, 0, .0)], .0055, gambo, n=6)] + [T(fogliadirosa(L * a, gambo), (L * x, 0, .015), (0, 0, d)) for x, d, a in ((.42, 62, .52), (.42, -62, .52), (.74, 52, .60), (.74, -52, .60), (.94, 0, .78))]; g += T(f, P[k], (0, -24, 0 if s > 0 else 180))
    return g
def spighe(x, y, z, n, L, rx=-80, rz=0, seme=2, apri=16, legate=True, grosse=1.0):
    """un mazzetto di grano o d'orzo: steli, chicchi a due a due, reste sottili"""
    r = random.Random(seme); g = []; q0 = grosse
    for i in range(n):
        s = []; h = L * r.uniform(.86, 1.08); c = r.uniform(.03, .12); P = [(c * (u / 12) ** 2 * h, 0, h * .74 * u / 12) for u in range(13)]; s.append(tubo(P, .0075 * q0, 'paglia', n=6)); bx, _, bz = P[-1]
        for k in range(10):
            for d in (-1, 1): zz = bz + .015 + k * .030 * L * q0; q = (1 - .45 * (k / 9) ** 2) * q0; s.append(T(sfera(0, 0, 0, .019, 'spiga', (.8 * q, .8 * q, 1.8 * q), 8), (bx + d * .017 * q, .008 * (1 if k % 2 else -1), zz), (0, d * 24, 0))); s.append(tubo([(bx + d * .022 * q, 0, zz + .02), (bx + d * (.040 + .010 * k), .012 * d, zz + .20 * L)], .0011, 'resta', n=3))
        T(s, (0, 0, 0), (r.uniform(-apri, apri) * .5, r.uniform(-apri, apri), r.uniform(-25, 25))); g += s
    if legate: g.append(T(anello(.045 + n * .0026, .013, 'nastro', 24, 8), (0, 0, L * .30)))
    return posa(g, x, y, z, rx, 0, rz)
def ramo(P, r=.022, m='scorza', gemme=None, foglie=None, seme=1, n=14, rametti=5):
    """un ramo che passa per i punti, con rametti, fiori (gemme) o foglie"""
    R = random.Random(seme); C = curva(P, 10); g = [tubo(C, r, m, n=9, rr=lambda u: 1.15 - .75 * u)]; L = sum((b - a).length for a, b in zip(C, C[1:])); punti = [(c, (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized()) for i, c in enumerate(C)]
    for k in range(rametti):
        c, t = punti[int(len(punti) * (.25 + .65 * k / max(1, rametti)))]; d = (t + Vector((R.uniform(-1, 1), R.uniform(-1, .3), R.uniform(-.1, 1))) * .9).normalized(); l = L * R.uniform(.14, .26); Q = [c + d * l * u / 5 + Vector((0, 0, .06 * l * u / 5)) for u in range(6)]; g.append(tubo(Q, r * .45, m, n=7, rr=lambda u: 1 - .6 * u)); punti += [(q, d) for q in Q[1:]]
    for _ in range(n):
        c, t = R.choice(punti[len(C) // 6:]); a = [R.uniform(0, 360) for _ in range(3)]
        if gemme: g += T(fiorellino(.085 * R.uniform(.85, 1.2), gemme), c + Vector((R.uniform(-.02, .02), -.02, R.uniform(-.01, .03))), (R.uniform(15, 80), R.uniform(-25, 25), R.uniform(-45, 45)))
        if foglie: l = .20 * R.uniform(.8, 1.3); g.append(T(foglia(l, l * .20, foglie, .15, 7), c, (R.uniform(-30, 30), R.uniform(-60, 10), a[2])))
    return g
def fiorellino(r, m='fiorebianco', cuore='polline', n=5):
    """un fiore a cinque petali (mandorlo, ciliegio), aperto verso l'alto"""
    g = [T(petalo(r, r * .56, m, .55, 6, 4, .28, .04), rot=(-60, 0, 72 * k)) for k in range(n)]; g += [sfera(0, 0, .10 * r, .11 * r, 'fiorerosa', n=10)]
    for k in range(9): a = 2 * pi * k / 9; p = (.26 * r * cos(a), .26 * r * sin(a), .36 * r); g += [tubo([(0, 0, .05 * r), p], .010 * r, 'fiorebianco', n=4), sfera(*p, .035 * r, cuore, n=6)]
    return g
def corda(P, r=.02, m='iuta', giri=None):
    """una corda ritorta: tre capi"""
    C = curva(P, 14); L = sum((b - a).length for a, b in zip(C, C[1:])); giri = giri or L / (r * 7); g = []; n = max(len(C), int(giri * 9)); Q = [C[min(len(C) - 1, int(i * (len(C) - 1) / n))].lerp(C[min(len(C) - 1, int(i * (len(C) - 1) / n) + 1)], (i * (len(C) - 1) / n) % 1) for i in range(n + 1)]
    for k in range(3):
        V = []
        for i, p in enumerate(Q): t = (Q[min(i + 1, n)] - Q[max(i - 1, 0)]).normalized(); a = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized(); b = t.cross(a); q = 2 * pi * (giri * i / n + k / 3); V.append(p + a * r * .52 * cos(q) + b * r * .52 * sin(q))
        g.append(tubo(V, r * .56, m, n=6))
    return g
def pane(r=.36, m='pane', taglio=True, seme=1, alto=.55):
    """una pagnotta rustica: crosta mossa, tagli chiari, farina"""
    from mathutils import noise
    g = sfera(0, 0, 0, r, m, (1, .94, alto), 56); me = g.data; R = random.Random(seme); o = Vector((R.uniform(0, 9),) * 3)
    for v in me.vertices: p = v.co / r; k = noise.fractal(p * 2.2 + o, .8, 2, 4); v.co *= 1 + .035 * k; v.co.z = max(v.co.z, -r * alto * .62)
    mm, N, L, out = nodi('crosta'); b = N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0], out.inputs[0]); b.inputs['Roughness'].default_value = .72; tc = N.new('ShaderNodeTexCoord'); n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 5; n1.inputs['Detail'].default_value = 9; L.new(tc.outputs['Object'], n1.inputs['Vector']); rp = N.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position = .30; e[0].color = (*lin('#6f3a14'), 1); e[1].position = .72; e[1].color = (*lin('#e9c992'), 1); q = e.new(.50); q.color = (*lin('#b8722f'), 1); L.new(n1.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], b.inputs['Base Color']); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 34; n2.inputs['Detail'].default_value = 7; L.new(tc.outputs['Object'], n2.inputs['Vector']); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .02; L.new(n2.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal']); me.materials.clear(); me.materials.append(mm); g = [g]
    if taglio:
        for s in (-.42, 0, .42): P = [(r * s + .10 * r * sin(u * 1.4), r * .62 * (u / 6 - 1), 0) for u in range(13)]; P = [(x, y, r * alto * sqrt(max(.02, 1 - (x / r) ** 2 - (y / (.94 * r)) ** 2)) * 1.005) for x, y, _ in P]; g.append(tubo(P, .036 * r / .36, 'mollica', n=8, rr=lambda u: .15 + .95 * sin(pi * u)))
    return posa(g, 0, 0, 0)
def pane_spezzato(r=.36, seme=3):
    """mezza pagnotta spezzata: si vede la mollica"""
    from mathutils import noise
    m, N, L, u_ = B.nodi('mollica viva'); b_ = N.new('ShaderNodeBsdfPrincipled'); L.new(b_.outputs[0], u_.inputs[0]); b_.inputs['Roughness'].default_value = .9; b_.inputs['Subsurface Weight'].default_value = .15; b_.inputs['Subsurface Radius'].default_value = (.03, .02, .01); tc = N.new('ShaderNodeTexCoord'); q1 = N.new('ShaderNodeTexNoise'); q1.inputs['Scale'].default_value = 6; L.new(tc.outputs['Object'], q1.inputs['Vector']); ad = N.new('ShaderNodeVectorMath'); ad.inputs[1].default_value = (.06, .06, .06); L.new(tc.outputs['Object'], ad.inputs[0]); vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 24 * .36 / r; vo.inputs['Randomness'].default_value = 1; L.new(tc.outputs['Object'], vo.inputs['Vector']); rp = N.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position = .06; e[0].color = (*lin('#a9793c'), 1); e[1].position = .34; e[1].color = (*lin('#f0dca8'), 1); L.new(vo.outputs['Distance'], rp.inputs[0]); L.new(rp.outputs[0], b_.inputs['Base Color']); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 1; bu.inputs['Distance'].default_value = .035; L.new(rp.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], b_.inputs['Normal'])
    g = pane(r, taglio=False, seme=seme); o = g[0]; bm = bmesh.new(); bm.from_mesh(o.data); M = o.matrix_world.copy(); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, .02, 0), plane_no=(0, -1, 0), clear_outer=True); bm.to_mesh(o.data); bm.free(); n = 60; v, f = [], []
    for i in range(n + 1):
        for j in range(n + 1): u, t = 2 * i / n - 1, j / n; x = r * .97 * u; zt = r * .55 * sqrt(max(.0, 1 - u * u)) * .97; zb = -r * .55 * .62 if zt > .0 else 0; zb = -min(zt, r * .34); z = zb + (zt - zb) * t; v.append((x, .02 - .040 * r / .36 * (1 + 1.3 * noise.fractal(Vector((x * 26, z * 26, seme)), .6, 2, 4)) * (1 - u * u) * (1 - (2 * t - 1) ** 4), z))
    for i in range(n):
        for j in range(n): a = i * (n + 1) + j; f.append((a, a + n + 1, a + n + 2, a + 1))
    q = mesh(v, f, m, True); q.matrix_world = M @ q.matrix_world; return g + [q]
def nido(r=.42, seme=2, uova=3):
    """un nido di rametti intrecciati, con le uova"""
    R = random.Random(seme); g = []
    for i in range(150):
        t = R.random(); a0 = R.uniform(0, 2 * pi); l = R.uniform(.7, 1.9); q = r * (.55 + .5 * t ** .7); z0 = r * (.02 + .62 * t); P = [(q * (1 + R.uniform(-.06, .06)) * cos(a0 + l * u / 6), q * (1 + R.uniform(-.06, .06)) * sin(a0 + l * u / 6), z0 + R.uniform(-.035, .045)) for u in range(7)]; g.append(filo(P, R.uniform(.005, .011), R.choice(['scorza', 'paglia', 'scorza', 'cuoio', 'pelle_']), 5))
    g.append(T(lathe([(r * .62, .30 * r), (r * .5, .14 * r), (r * .25, .06 * r), (.001, .05 * r)], 'paglia', n=30, chiuso=False)))
    for i in range(uova): a = 2 * pi * i / uova + .5; g.append(T(sfera(0, 0, 0, .115, 'uovo', (.80, .80, 1.05), 24), (.15 * r / .42 * cos(a), .13 * r / .42 * sin(a), .16 * r + .09), (62, 0, 90 + math.degrees(a) + 180)))
    return g

# ---------- cose d'oro, di ferro e di cera ----------
def corona(x, y, z, r, m='oro', h=None, gira=10):
    """corona regale: cerchio lavorato, gigli, pietre e perle"""
    h = h or r * .95; n = 8; g = [T(anello(r, .022, m, 72, 10), (0, 0, .02)), T(anello(r, .018, m, 72, 10), (0, 0, .15)), lathe([(r - .006, .01), (r + .006, .01), (r + .012, .16), (r + .000, .16)], m, n=96, chiuso=False)]
    for i in range(n):
        a = 360 * i / n; L = h * (1.0 if i % 2 == 0 else .60); w = L * .13
        giglio = [(0, .16), (.35, .20), (.30, .40), (.55, .50), (1.55, .52), (1.90, .66), (1.75, .84), (1.30, .86), (1.42, .72), (1.10, .64), (.72, .70), (.62, .84), (0, 1.12)]; P = [(w * a_, L * b_) for a_, b_ in giglio] + [(-w * a_, L * b_) for a_, b_ in giglio[-2:0:-1]]; p = [T(estrudi(P, -.012, .012, m, .005), (0, 0, .10))]; p += [box(0, -.004, .10 + L * .42, w * 1.7, .036, .032, m, .005)]
        p += [sfera(0, -.02, .085, .040 if i % 2 == 0 else .030, ('rubino', 'zaffiro', 'smeraldo', 'zaffiro')[i // 2 % 4] if i % 2 == 0 else 'perla', (1, .6, 1.15), 20), T(anello(.046 if i % 2 == 0 else .036, .007, m, 24, 6), (0, -.016, .085), (90, 0, 0)), sfera(0, 0, .10 + L * 1.12 + .012, .024, 'perla', n=12)]
        T(p, (0, -r - .006, 0)); T(p, (0, 0, 0), (0, 0, a)); g += p
    return T(g, (x, y, z), (0, 0, gira))
def cuscino(x, y, z, w=1.0, d=.85, h=.24, m='velluto', bordo='oro', rz=0):
    """un cuscino con il cordoncino e le nappe: quota del piano = z + h*0,8 circa"""
    n = 26; v, f = [], []
    for s in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1): u, t = 2 * i / n - 1, 2 * j / n - 1; k = ((1 - u ** 4) * (1 - t ** 4)) ** .45; g_ = 1 - .07 * (1 - abs(u * t)) * (abs(u) ** 6 + abs(t) ** 6); v.append((u * w / 2 * g_, t * d / 2 * g_, h / 2 + s * h / 2 * k * (.97 + .03 * sin(u * 7 + t * 5))))
    q = (n + 1) ** 2
    for s in (0, 1):
        for i in range(n):
            for j in range(n): a = s * q + i * (n + 1) + j; f.append((a, a + n + 1, a + n + 2, a + 1) if s == 0 else (a, a + 1, a + n + 2, a + n + 1))
    g = [mesh(v, f, m, True)]; B_ = [(u, t) for u, t in [(-1 + 2 * i / n, -1) for i in range(n)] + [(1, -1 + 2 * i / n) for i in range(n)] + [(1 - 2 * i / n, 1) for i in range(n)] + [(-1, 1 - 2 * i / n) for i in range(n)]]; g += [tubo([(u * w / 2 * (1 - .07 * (1 - abs(u * t))), t * d / 2 * (1 - .07 * (1 - abs(u * t))), h / 2) for u, t in B_], .017, bordo, True, 8)]
    for sx in (-1, 1):
        for sy in (-1, 1): g += T([sfera(0, 0, 0, .032, bordo, n=12), lathe([(.012, -.02), (.034, -.05), (.040, -.15), (.036, -.155), (.001, -.15)], bordo, n=14, chiuso=False)], (sx * w / 2 * 1.02, sy * d / 2 * 1.02, h / 2), (0, 68 if sx > 0 else -68, 0))
    return T(g, (x, y, z), (0, 0, rz))
def chiave(L=.95, m='ferrovecchio'):
    """una chiave antica, distesa lungo x"""
    g = [T(anello(.115 * L / .95, .024, m, 40, 10), (.115 * L / .95, 0, .026)), T(anello(.05, .012, m, 24, 8), (.115 * L / .95, .0, .026), (0, 0, 0)), T(lathe([(.030, 0), (.036, .02), (.024, .05), (.024, .10), (.034, .13), (.022, .16), (.022, L * .72), (.028, L * .74), (.024, L * .77), (.001, L * .775)], m, n=18, chiuso=False), (.225 * L / .95, 0, .030), (0, 90, 0))]
    for x, l in ((.80, .15), (.90, .18)): g.append(box(x * L, -l / 2 - .01, .012, .055, l, .030, m, .004)); g.append(box(x * L + .02, -l + .01, .012, .085, .035, .030, m, .004))
    return g
def catenella(P, r=.02, m='oro', passo=None):
    """maglie che seguono i punti"""
    C = curva(P, 24); passo = passo or r * 2.7; g = []; d = 0; i = 0; p0 = C[0]; k = 0
    while i < len(C) - 1:
        if (C[i + 1] - p0).length < passo: i += 1; continue
        p1 = C[i + 1]; t = (p1 - p0); q = t.to_track_quat('X', 'Z'); o = tubo([(r * 1.25 * cos(a) + (r * .5 if cos(a) > 0 else -r * .5), r * .72 * sin(a), 0) for a in [2 * pi * j / 14 for j in range(14)]], r * .26, m, True, 6); o.matrix_world = Matrix.Translation(p0.lerp(p1, .5)) @ q.to_matrix().to_4x4() @ Euler((rad(90 * (k % 2) + 12), 0, 0)).to_matrix().to_4x4(); g.append(o); p0 = p1; k += 1
    return g

def fronda(punti, n, L, w, mats, sparsi=(.12, .12, .10), seme=1, su=.04):
    """n foglioline attorno ai punti di un ramo, in un'unica forma per materiale"""
    R = random.Random(seme); g = []
    for q, m in enumerate(mats):
        v, f = [], []
        for _ in range(n // len(mats)):
            p = R.choice(punti) + Vector((R.gauss(0, sparsi[0]), R.gauss(0, sparsi[1]), R.gauss(su, sparsi[2]))); M = Euler((R.uniform(-1.1, 1.1), R.uniform(-1.1, .8), R.uniform(0, 6.3))).to_matrix() * R.uniform(.75, 1.3); b = len(v)
            v += [p + M @ Vector(c) for c in ((0, 0, 0), (.35 * L, -w, .10 * L), (.35 * L, w, .10 * L), (.72 * L, -.7 * w, .12 * L), (.72 * L, .7 * w, .12 * L), (L, 0, .06 * L), (.36 * L, 0, .05 * L), (.72 * L, 0, .07 * L))]; f += [(b, b + 1, b + 6), (b, b + 6, b + 2), (b + 1, b + 3, b + 7, b + 6), (b + 6, b + 7, b + 4, b + 2), (b + 3, b + 5, b + 7), (b + 7, b + 5, b + 4)]
        me = bpy.data.meshes.new('fronda'); me.from_pydata([tuple(x) for x in v], [], f); o = bpy.data.objects.new('fronda', me); G.COLL.objects.link(o); metti(o, m); g.append(o)
    return g
def lucerna(r=.24, m='argilla', accesa=True, luce=1.6):
    """una lucerna di terracotta accesa, becco a destra"""
    g = [lathe([(.45 * r, 0), (.50 * r, .06 * r), (.88 * r, .22 * r), (1.0 * r, .44 * r), (.90 * r, .62 * r), (.62 * r, .70 * r), (.52 * r, .64 * r), (.20 * r, .60 * r), (.16 * r, .50 * r), (.001, .50 * r)], m, n=48, chiuso=False), T(anello(.70 * r, .025 * r, m, 48, 6), (0, 0, .68 * r)), T(anello(.55 * r, .02 * r, m, 48, 6), (0, 0, .655 * r))]
    g += [tubo(curva([(.55 * r, 0, .40 * r), (1.05 * r, 0, .42 * r), (1.45 * r, 0, .50 * r), (1.62 * r, 0, .58 * r)], 6), .30 * r, m, n=18, rr=lambda u: 1.1 - .28 * u), T(cil(0, 0, 0, .02 * r, .15 * r, 'nero', n=18), (1.56 * r, 0, .80 * r)), filo([(-.85 * r, 0, .30 * r), (-1.35 * r, 0, .40 * r), (-1.42 * r, 0, .72 * r), (-1.10 * r, 0, .84 * r), (-.80 * r, 0, .60 * r)], .075 * r, m, 10)]
    if accesa: g += fiamma(1.58 * r, 0, .80 * r, r / .24 * .85, luce)
    return g

def tavoletta(nome, w=1.0, h=.70):
    """una tavoletta cerata: cornice di legno e cera scura incisa"""
    g = [box(0, 0, 0, w, h, .035, 'legno', .008), T(foglio(nome, w - .14, h - .14, .002), (0, 0, .040))]; g += [box(x, y, .03, a, b, .030, 'legno', .008) for x, y, a, b in ((0, h / 2 - .035, w, .07), (0, -h / 2 + .035, w, .07), (w / 2 - .035, 0, .07, h), (-w / 2 + .035, 0, .07, h))]; return g
def stilo(L=.70, m='bronzo'): return [T(lathe([(.001, 0), (.008, .04), (.014, .12), (.016, .5 * L), (.012, .80 * L), (.020, .86 * L), (.012, .88 * L), (.010, .90 * L), (.001, .90 * L)], m, n=16, chiuso=False), rot=(0, 90, 0)), box(.95 * L, 0, -.008, .10 * L, .05, .016, m, .004)]
def fogliafico(L=.42, m='foglia'):
    """una foglia di fico: cinque lobi, con la nervatura"""
    P = [(0, -.015), (.02, -.10), (-.02, -.22), (.05, -.36), (.18, -.43), (.29, -.38), (.36, -.27), (.42, -.24), (.50, -.33), (.64, -.37), (.74, -.29), (.74, -.17), (.76, -.13), (.88, -.15), (.99, -.09), (1.04, 0)]; P = P + [(x, -y) for x, y in P[-2:0:-1]]; C = curva([(x, y, 0) for x, y in P], 4, True); c = Vector((.45, 0, 0)); v = [c] + [p for p in C]; n = len(C); v2 = [c.lerp(p, .5) for p in C]; V = [c] + v2 + C; z = lambda p: .05 * sin(p.x * 3) - .10 * p.y * p.y + .02 * sin(p.x * 14 + p.y * 9); V = [Vector((p.x, p.y, z(p))) * L for p in V]
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]; g = [spesso(liscio(mesh(V, f, m, True)), .006)]
    for q in ((1.0, 0), (.20, -.38), (.20, .38), (.64, -.31), (.64, .31)): e = Vector((q[0], q[1], 0)); g.append(tubo([(lambda p: Vector((p.x, p.y, z(p) + .007)) * L)(Vector((.02, 0, 0)).lerp(e, u / 8)) for u in range(9)], .0062 * L / .42, 'venafico', n=5, rr=lambda u: 1.2 - .95 * u))
    g.append(tubo([(-.35 * L, 0, .02), (-.15 * L, 0, .0), (.02 * L, 0, .01)], .011 * L / .42, 'venafico', n=6)); return g
def serpente(P, r=.055, m=None):
    """un serpente disteso lungo i punti, con le squame"""
    if not m:
        m, N, L, o = nodi('squame'); b = N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0], o.inputs[0]); b.inputs['Roughness'].default_value = .32; tc = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 26; L.new(tc.outputs['Object'], v.inputs['Vector']); n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 3.2; L.new(tc.outputs['Object'], n1.inputs['Vector']); rp = N.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position = .42; e[0].color = (*lin('#2f4a26'), 1); e[1].position = .60; e[1].color = (*lin('#a89a4a'), 1); L.new(n1.outputs[0], rp.inputs[0]); L.new(rp.outputs[0], b.inputs['Base Color']); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .7; bu.inputs['Distance'].default_value = .02; L.new(v.outputs['Distance'], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    C = curva(P, 12); n = len(C) - 1; o = tubo(C, r, m, n=18, rr=lambda u: (.25 + 5 * u if u < .12 else 1.0 if u < .86 else 1.0 - .35 * (u - .86) / .08 if u < .94 else .65 + .55 * sin(pi * (u - .94) / .06))); return [o]
def fumo(x, y, z, h=1.2, w=.16, seme=1, forza=.5):
    """un filo di fumo che sale e si sfalda"""
    m, N, L, o = nodi('fumo'); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 3; n1.inputs['Detail'].default_value = 5; L.new(tc.outputs['Object'], n1.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (0, 0, 0, 1); e[1].position = 1; e[1].color = (0, 0, 0, 1); q = e.new(.12); q.color = (.8, .8, .8, 1); q = e.new(.6); q.color = (.35, .35, .35, 1); L.new(sp.outputs[2], r.inputs[0]); w_ = N.new('ShaderNodeLayerWeight'); w_.inputs[0].default_value = .5; i = N.new('ShaderNodeMath'); i.operation = 'SUBTRACT'; i.inputs[0].default_value = 1; L.new(w_.outputs['Facing'], i.inputs[1]); a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; L.new(r.outputs[0], a.inputs[0]); L.new(i.outputs[0], a.inputs[1]); b = N.new('ShaderNodeMath'); b.operation = 'MULTIPLY'; L.new(a.outputs[0], b.inputs[0]); L.new(n1.outputs[0], b.inputs[1]); c = N.new('ShaderNodeMath'); c.operation = 'MULTIPLY'; c.inputs[1].default_value = forza; L.new(b.outputs[0], c.inputs[0]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (.72, .74, .80, 1); em.inputs[1].default_value = .55; t = N.new('ShaderNodeBsdfTransparent'); x_ = N.new('ShaderNodeMixShader'); L.new(c.outputs[0], x_.inputs[0]); L.new(t.outputs[0], x_.inputs[1]); L.new(em.outputs[0], x_.inputs[2]); L.new(x_.outputs[0], o.inputs[0]); R = random.Random(seme); g = []
    for k in range(5): a0 = R.uniform(0, 6.3); P = [(x + w * (.1 + 1.1 * u / 14) * sin(u * .55 + a0) * .9, y + .4 * w * cos(u * .5 + a0) * u / 14, z + h * u / 14) for u in range(15)]; g.append(tubo(curva(P, 4), w * R.uniform(.22, .42), m, n=16, rr=lambda u: .15 + 1.6 * u))
    for o_ in g: o_.visible_shadow = False; o_['fuori'] = 1
    return g
def maschera(m='smaltobianco', bocca=.0, orlo='oro', h=.62, w=.46, naso=1.0):
    """una maschera da teatro, in piedi, rivolta in avanti. bocca > 0 ride, < 0 piange"""
    nu, nv = 60, 72; v, f = [], []; buchi = lambda x, y: ((abs(x) - .40) / .205) ** 2 + ((y - .22 - .10 * abs(x)) / .078) ** 2 < 1 or (abs(x) < .40 and abs(y + .52 - bocca * (x * x * 1.5 - .12)) < .070 * sqrt(max(0, 1 - (x / .40) ** 2)))
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, t = 2 * i / nu - 1, 2 * j / nv - 1; k = sqrt(max(0, 1 - t * t)); X = u * k * (1 - .20 * max(0, -t) ** 2); q = sqrt(max(0, 1 - .86 * (X * X + .82 * t * t))); p = .30 * q
            p += naso * .13 * math.exp(-(X / .105) ** 2) * (math.exp(-((t + .10) / .15) ** 2) + .5 * math.exp(-((t - .10) / .20) ** 2)); p += .030 * math.exp(-((abs(X) - .42) / .20) ** 2 - ((t - .40) / .07) ** 2) + .035 * math.exp(-((abs(X) - .50) / .17) ** 2 - ((t + .16) / .17) ** 2) + .028 * math.exp(-(X / .34) ** 2 - ((t + .52 - bocca * (X * X * 1.5 - .12)) / .15) ** 2); v.append((X * w / 2, -p * w, t * h / 2))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i; c = (Vector(v[a]) + Vector(v[a + nu + 2])) / 2
            if not buchi(c.x / (w / 2), c.z / (h / 2)): f.append((a, a + 1, a + nu + 2, a + nu + 1))
    o = mesh(v, f, m, True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); sm = [e for e in bm.edges if e.is_boundary]
    for _ in range(3): bmesh.ops.smooth_vert(bm, verts=list({x for e in sm for x in e.verts}), factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(o.data); bm.free(); g = [spesso(o, .016)]; g.append(tubo([(w / 2 * k * (1 - .20 * max(0, -t) ** 2) * s, -.30 * w * sqrt(max(0, 1 - .86 * (k * k * (1 - .2 * max(0, -t) ** 2) ** 2 + .82 * t * t))), t * h / 2) for s, t in [(1, sin(-pi / 2 + pi * i / 30)) for i in range(31)] + [(-1, sin(pi / 2 - pi * i / 30)) for i in range(1, 30)] for k in (sqrt(max(0, 1 - t * t)),)], .010, orlo, True, 8)); return T(g, (0, 0, h / 2))

# ---------- quadri, gioielli, strumenti ----------
def ritratto(nome, h=.95):
    """un quadro in piedi, con la cornice dorata scolpita e dentro la nostra immagine"""
    g = B.ph('fancy_picture_frame_02', 0, 0, 0, h=h); t = next(o for o in g if 'canvas' in o.name); v = B._verts([t]); a, b = v.min(0), v.max(0); t.hide_render = True; t['fuori'] = 1; return [o for o in g if o is not t] + [B.pannello(nome, float(b[0] - a[0]) + .01, float(b[2] - a[2]) + .01, float(a[0] + b[0]) / 2, float(min(a[1], b[1])) - .004, float(a[2]) - .005)]
def cuore(r=.3, m='rubino', sp=.38):
    """un cuore bombato, in piedi, con la punta in basso a z=0"""
    n, q = 72, 14; C = [(16 * sin(t) ** 3 / 17, (13 * cos(t) - 5 * cos(2 * t) - 2 * cos(3 * t) - cos(4 * t) + 17) / 17) for t in [2 * pi * i / n for i in range(n)]]; v, f = [], []
    for s in (1, -1):
        for k in range(q + 1): a = pi / 2 * k / q; v += [(r * x * cos(a), s * r * sp * sin(a) * (1 - .25 * (1 - min(1, y))), r * (1.08 + (y - 1.08) * cos(a))) for x, y in C]
    for s in (0, 1):
        for k in range(q):
            for i in range(n): b = (s * (q + 1) + k) * n; f.append((b + i, b + (i + 1) % n, b + n + (i + 1) % n, b + n + i))
    o = mesh(v, f, m, True); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return [o]
def fede(r=.2, m='oro', h=.07, sp=.022):
    """un anello liscio, in piedi sul bordo"""
    P = [(r + sp * cos(a), h / 2 * sin(a)) for a in [2 * pi * i / 24 for i in range(24)]]; return [T(lathe(P + P[:1], m, n=96, chiuso=False), (0, 0, r + sp), (90, 0, 0))]
def cembalo(R=.5, m='ottonevecchio'):
    """un piatto di bronzo martellato, disteso, con la cinghia di cuoio"""
    P = [(.022, .15), (.05, .152), (.10, .140), (.15, .100), (.175, .062), (.20, .050)]; n = 40; P += [(.20 + (R - .20) * i / n, .050 * (1 - i / n) ** .8 + .0022 * (i % 2)) for i in range(1, n + 1)]; Q = [(a, b - .012) for a, b in P[::-1]]; return [lathe(P + Q, m, n=120, chiuso=False), filo([(-.03, 0, .14), (-.06, .02, .25), (0, .03, .34), (.06, .02, .25), (.03, 0, .14)], .016, 'cuoio2', 10)]
def arto(a, b, r1, r2, m='legnochiaro', n=20):
    """un pezzo affusolato fra due punti"""
    a, b = Vector(a), Vector(b); L = (b - a).length; P = [(.001, 0)] + [((r1 + (r2 - r1) * t + .22 * max(r1, r2) * sin(pi * t)) * min(1, sqrt(max(.02, 1 - (2 * t - 1) ** 8))), L * t) for t in [i / 14 for i in range(15)]] + [(.001, L)]; o = lathe(P, m, n=n, chiuso=False); o.matrix_world = Matrix.Translation(a) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); return o
def manichino(h=1.5, braccia=((-.20, -.20, .86), (.20, -.20, .86))):
    """il modellino di legno dei pittori, in piedi, con le mani tese in avanti"""
    L, G_ = 'legnochiaro', 'legno'; g = [lathe([(.20, 0), (.205, .02), (.19, .05), (.001, .055)], G_, n=48, chiuso=False), sfera(0, 0, .80, .115, L, (1.05, .80, .85)), sfera(0, 0, .925, .070, G_, (1.1, .9, 1)), sfera(0, 0, 1.09, .135, L, (1.12, .80, 1.12), 32), cil(0, 0, 1.21, .10, .038, G_, n=20), sfera(0, -.005, 1.385, .095, L, (.86, .98, 1.22), 32)]
    for s in (-1, 1):
        a, k, c = (s * .065, 0, .74), (s * .075, -.02, .42), (s * .075, .0, .11); g += [arto(a, k, .058, .045, L), arto(k, c, .046, .032, L), sfera(*k, .046, G_), sfera(*a, .055, G_), T(sfera(0, 0, 0, .045, L, (.8, 1.5, .6)), (s * .075, -.03, .082))]
        q = Vector(braccia[0 if s < 0 else 1]); sp = Vector((s * .175, 0, 1.17)); go = (sp + q) / 2 + Vector((s * .07, .03, -.10)); g += [sfera(*sp, .046, G_), arto(sp, go, .042, .034, L), sfera(*go, .036, G_), arto(go, q, .034, .025, L), T(sfera(0, 0, 0, .040, L, (.75, 1.2, .45)), q + Vector((0, -.04, 0)))]
    return T(g, sc=h / 1.5)
def stetoscopio(m='gomma'):
    """disteso sul tavolo, circa 1,2 x 0,9"""
    g = [filo(P, .017, m, 10) for P in ([(-.16, .42, .10), (-.13, .22, .05), (0, .05, .022), (.10, -.12, .02), (.32, -.22, .02), (.52, -.10, .02), (.55, .12, .02), (.44, .26, .035)], [(.16, .42, .10), (.13, .22, .05), (0, .05, .030), (.04, 0, .025)])]
    for s in (-1, 1): g += [filo([(s * .16, .42, .10), (s * .20, .60, .12), (s * .15, .78, .10), (s * .07, .86, .09)], .012, 'acciaio', 10), sfera(s * .06, .87, .088, .026, m)]
    g += [T([lathe([(.13, 0), (.135, .015), (.13, .035), (.06, .050), (.045, .075), (.001, .08)], 'acciaio', n=60, chiuso=False), lathe([(.118, -.002), (.001, -.002)], 'avorio', n=48, chiuso=False)], (.36, .34, .02), (6, -8, 0))]; return g
def dna(h=1.5, r=.17, giri=1.6):
    """un modello della doppia elica, in piedi su una base"""
    g = [lathe([(.24, 0), (.245, .03), (.22, .055), (.001, .06)], 'legnoscuro', n=48, chiuso=False), cil(0, 0, .03, h + .06, .010, 'acciaio', n=12)]; n = 60; K = ('smaltorosso', 'smaltoblu', 'smaltoverde', 'oro'); R = random.Random(4)
    for s in (0, pi): g.append(tubo([(r * cos(2 * pi * giri * i / n + s), r * sin(2 * pi * giri * i / n + s), .12 + h * i / n) for i in range(n + 1)], .022, 'smaltobianco' if s else 'celeste', n=12))
    for i in range(1, 20):
        t = i / 20; a = 2 * pi * giri * t; c = R.choice(((0, 1), (1, 0), (2, 3), (3, 2))); p = Vector((r * cos(a), r * sin(a), .12 + h * t)); q = Vector((-p.x, -p.y, p.z)); m_ = (p + q) / 2; g += [tubo([p, m_], .017, K[c[0]], n=10), tubo([m_, q], .017, K[c[1]], n=10)]
    return g
def altare(w=1.0, h=1.25, m='marmovero'):
    """un'ara romana: base e cornice sagomate, i due pulvini, il fuoco in mezzo"""
    pr = [(.60, 0), (.60, .10), (.56, .13), (.57, .17), (.52, .21), (.46, .24), (.45, .30), (.45, .82), (.47, .85), (.53, .89), (.52, .92), (.59, .96), (.60, 1.0), (.60, 1.06), (.001, 1.06)]; g = [T(lathe([(a * w * sqrt(2) / 1.2 * 1.0, b * h / 1.25) for a, b in pr], m, n=4, liscio=False, chiuso=False), rot=(0, 0, 45), sc=1)]; z = 1.06 * h / 1.25; b = .60 * w / 1.2 * 2 ** .5 / 2 ** .5
    for s in (-1, 1): g += [T(lathe([(.001, -.36 * w), (.075 * w, -.36 * w), (.082 * w, -.33 * w), (.060 * w, -.12 * w), (.074 * w, 0), (.060 * w, .12 * w), (.082 * w, .33 * w), (.075 * w, .36 * w), (.001, .36 * w)], m, n=30, chiuso=False), (s * .385 * w, 0, z + .070 * w), (90, 0, 0))]
    y = -.375 * w; g += [T(cornice([(-.29 * w, .30 * h), (.29 * w, .30 * h), (.29 * w, .60 * h), (-.29 * w, .60 * h)], [(-.26 * w, .325 * h), (.26 * w, .325 * h), (.26 * w, .575 * h), (-.26 * w, .575 * h)], y - .012, y + .02, m, .004)), B.pannello('ara', .50 * w, .235 * h, 0, y - .003, .345 * h, ruv=.7)]; F_ = curva([(-.36 * w, y - .02, .70 * h), (-.18 * w, y - .035, .635 * h), (0, y - .04, .615 * h), (.18 * w, y - .035, .635 * h), (.36 * w, y - .02, .70 * h)], 10); g += [tubo(F_, .022 * w, 'alloro', n=10, rr=lambda u: .6 + .7 * sin(pi * u))] + fronda(F_, 620, .085 * w, .026 * w, ('alloro', 'alloro2', 'alloro'), (.030 * w, .012 * w, .030 * w), 4); return g
def braci(n, x, y, z, r, h=.10, seme=1, fuoco=.6, s=.055):
    """carboni accesi, con qualche fiammella"""
    from mathutils import noise
    R = random.Random(seme); g = []; m, N, L, o = B.nodi('brace viva'); b = N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0], o.inputs[0]); b.inputs['Roughness'].default_value = .95; tc = N.new('ShaderNodeTexCoord'); q = N.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 9; q.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], q.inputs['Vector']); e = N.new('ShaderNodeValToRGB'); c = e.color_ramp.elements; c[0].position = .50; c[0].color = (0, 0, 0, 1); c[1].position = .66; c[1].color = (1, 1, 1, 1); L.new(q.outputs[0], e.inputs[0]); k = N.new('ShaderNodeValToRGB'); c = k.color_ramp.elements; c[0].position = .35; c[0].color = (.012, .010, .010, 1); c[1].position = .66; c[1].color = (.10, .085, .08, 1); L.new(q.outputs[0], k.inputs[0]); L.new(k.outputs[0], b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (1, .11, .008, 1); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 6; L.new(e.outputs[0], mu.inputs[0]); L.new(mu.outputs[0], b.inputs['Emission Strength'])
    for i in range(n):
        a, d = R.uniform(0, 6.3), r * sqrt(R.random()); u = R.uniform(.7, 1.3) * s; o_ = sfera(0, 0, 0, u, m, (R.uniform(.8, 1.3), R.uniform(.7, 1.1), R.uniform(.6, .9)), 14); w = R.uniform(0, 90)
        for v in o_.data.vertices: v.co += v.co.normalized() * u * .55 * noise.noise(v.co / u * 1.4 + Vector((w, 0, 0)))
        T(o_, (x + d * cos(a), y + d * sin(a), z + h * (1 - (d / r) ** 2) * R.uniform(.5, 1) + u * .5), (R.uniform(0, 90), R.uniform(0, 90), 0)); g.append(o_)
    if fuoco:
        for i in range(5): a, d = R.uniform(0, 6.3), r * .55 * R.random(); g += fiamma(x + d * cos(a), y + d * sin(a), z + h * .8, fuoco * R.uniform(.6, 1.15), .35, R.uniform(-.05, .05))
    lampada(x, y, z + .34, 13 * r / .3, '#ff7a2a', .12); return g
def pesce(L=.62, m=None):
    """un pesce arrostito, disteso sul fianco lungo x"""
    if not m:
        m, N, K_, o = B.nodi('pesce arrosto'); b = N.new('ShaderNodeBsdfPrincipled'); K_.new(b.outputs[0], o.inputs[0]); b.inputs['Roughness'].default_value = .34; b.inputs['Metallic'].default_value = .35; tc = N.new('ShaderNodeTexCoord'); v = N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 42; K_.new(tc.outputs['Object'], v.inputs['Vector']); n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 7; K_.new(tc.outputs['Object'], n1.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .36; e[0].color = (*lin('#4a2c18'), 1); e[1].position = .62; e[1].color = (*lin('#c9a878'), 1); K_.new(n1.outputs[0], r.inputs[0]); K_.new(r.outputs[0], b.inputs['Base Color']); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .55; bu.inputs['Distance'].default_value = .012; K_.new(v.outputs['Distance'], bu.inputs['Height']); K_.new(bu.outputs[0], b.inputs['Normal'])
    pr = [(0, .004), (.03, .045), (.10, .095), (.20, .135), (.34, .158), (.50, .145), (.66, .105), (.80, .062), (.90, .036), (.95, .030)]; n = 28; v, f = [], []
    for u, w in pr:
        for i in range(n): a = 2 * pi * i / n; v.append((L * u, L * w * cos(a), L * (.085 + min(.085, w * .56) * sin(a))))
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(pr) - 1) for i in range(n)] + [tuple(range(n))[::-1]]; g = [liscio(mesh(v, f, m, True))]; z = L * .085
    P = [(.93, .028), (1.02, .11), (1.12, .165), (1.09, .06), (1.06, 0), (1.09, -.06), (1.12, -.165), (1.02, -.11), (.93, -.028)]; g.append(T(estrudi([(L * a, L * b) for a, b in P], -.004, .004, m, .002), (0, 0, z), (-90, 0, 0)))
    for Q in ([(.34, .15), (.42, .215), (.58, .19), (.60, .12)], [(.58, -.12), (.64, -.175), (.70, -.10)]): g.append(T(estrudi([(L * a, L * b) for a, b in Q], -.003, .003, m, .001), (0, 0, z), (-90, 0, 0)))
    g += [T(sfera(0, 0, 0, L * .017, 'nero', (1, 1, .5), 12), (L * .085, L * .035, z + L * .055)), T(anello(L * .020, L * .005, 'avorio', 20, 6), (L * .085, L * .035, z + L * .052))]; g.append(filo([(L * .175, L * .11, z + L * .045), (L * .205, L * .02, z + L * .080), (L * .175, -L * .09, z + L * .045)], L * .006, 'legnoscuro', 6))
    for k in range(3): x = .34 + .12 * k; g.append(filo([(L * (x + .03), L * .10, z + L * .070), (L * x, 0, z + L * .090), (L * (x - .03), -L * .10, z + L * .060)], L * .007, 'carbone', 6))
    return g
def incudine(L=1.0, m='ferrovecchio'):
    """un'incudine da fabbro, lunga L lungo x"""
    P = [(-.30, 0), (.30, 0), (.31, .06), (.24, .11), (.17, .17), (.155, .24), (.18, .32), (.27, .37), (.30, .38), (.30, .52), (-.42, .52), (-.42, .43), (-.30, .37), (-.18, .32), (-.155, .24), (-.17, .17), (-.24, .11), (-.31, .06)]; g = [estrudi([(L * a, L * b) for a, b in P], -.13 * L, .13 * L, m, .014)]
    c = lathe([(.001, 0), (.018 * L, .02 * L), (.055 * L, .14 * L), (.085 * L, .28 * L), (.095 * L, .36 * L), (.001, .36 * L)], m, n=32, chiuso=False); T(c, rot=(0, -90, 0)); T(c, (.655 * L, 0, .455 * L)); g += [c, box(-.36 * L, .02 * L, .5205 * L, .045 * L, .045 * L, .002, 'nero', 0)]; return g
def pedina(h=.5, m='legnochiaro'):
    k = h / .5; return [lathe([(a * k, b * k) for a, b in ((.135, 0), (.14, .03), (.12, .06), (.095, .08), (.085, .10), (.05, .20), (.042, .27), (.075, .29), (.075, .31), (.045, .325))], m, n=40, chiuso=False), sfera(0, 0, .405 * k, .092 * k, m, (1, 1, 1), 28)]
def croce(h=1.6, w=1.05, sp=.12, m='asse'):
    """una croce di travi grezze, legata con la corda"""
    g = [box(0, 0, 0, sp, sp * .8, h, m, .014), box(0, -sp * .62, h * .66, w, sp * .62, sp * 1.02, m, .014)]; z = h * .66 + sp * .5
    for s in (-1, 1): g += corda([(s * sp * .72, -sp * 1.02, z + sp * .62), (0, -sp * 1.06, z), (-s * sp * .72, -sp * 1.02, z - sp * .62), (-s * sp * .66, sp * .30, z - sp * .66), (0, sp * .48, z), (s * sp * .66, sp * .30, z + sp * .66), (s * sp * .72, -sp * 1.02, z + sp * .62)], .014)
    return g
def spine(r=.3, m='corteccia2', seme=2):
    """la corona di spine, distesa"""
    R = random.Random(seme); g = []
    for k in range(6):
        a0 = R.uniform(0, 6.3); P = [Vector((r * (1 + .10 * sin(5 * t + a0)) * cos(t), r * (1 + .10 * sin(5 * t + a0)) * sin(t), .07 + .045 * sin(4 * t + a0 * 2))) for t in [2 * pi * i / 40 for i in range(40)]]; g.append(tubo(P, .017, m, True, 8)); 
        for i in range(0, 40, 3):
            d = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.3, 1))).normalized() * R.uniform(.07, .12); g.append(tubo([P[i], P[i] + d * .5, P[i] + d], .010, m, n=5, rr=lambda u: 1.1 - 1.05 * u))
    return g
def nastro(P, w, m, su=(0, 0, 1)):
    """un nastro che segue i punti"""
    C = curva(P, 10); v, f = [], []; su = Vector(su)
    for i, p in enumerate(C): t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized(); b = t.cross(su); b = b.normalized() if b.length > .01 else Vector((0, 1, 0)); v += [p - b * w / 2, p + b * w / 2]
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(C) - 1)]; return [spesso(mesh(v, f, m, True), .006)]
def acqua(y0, y1, z=0, w=18, col='#1d5468', mossa=.5):
    """uno specchio d'acqua increspato"""
    m, N, L, o = B.nodi('acqua'); b = N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0], o.inputs[0]); b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = .07; b.inputs['Metallic'].default_value = .15; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.4, 5, 1); L.new(tc.outputs['Object'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.6; n.inputs['Detail'].default_value = 4; L.new(mp.outputs[0], n.inputs['Vector']); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = mossa; bu.inputs['Distance'].default_value = .05; L.new(n.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal']); o = mesh([(-w / 2, y0, z), (w / 2, y0, z), (w / 2, y1, z), (-w / 2, y1, z)], [(0, 1, 2, 3)], m); o['fuori'] = 1; return o
def stuoia(nome, w, h, frange='legnochiaro'):
    """un tappeto con le frange ai due capi"""
    g = [spesso(foglio(nome, w, h, .010, seme=2), .016)]; R = random.Random(3)
    for s in (-1, 1):
        for i in range(int(h / .035)): y = -h / 2 + .02 + i * .035; g.append(tubo([(s * w / 2, y, .010), (s * (w / 2 + .05), y + R.uniform(-.008, .008), .012), (s * (w / 2 + .11), y + R.uniform(-.016, .016), .006)], .007, 'lino', n=5))
    return g
def cubetto(nome, s=.42, w=None, rz=0, sopra=None):
    """un cubo di legno con la faccia stampata (calendario)"""
    w = w or s; g = [box(0, 0, 0, w, s, s, 'legnochiaro', .02), B.pannello(nome, w * .92, s * .92, 0, -s / 2 - .002, s * .04)]; return T(g, rot=(0, 0, rz))
def chiesina(h=.4, m='intonacochiaro', tetto='tegole', torri=1):
    """una chiesetta in miniatura, facciata in avanti; h è l'altezza del campanile"""
    k = h / .4; g = [box(0, .10, 0, .17, .30, .15, m, .004), T(estrudi([(-.10, 0), (.10, 0), (0, .09)], -.16, .16, tetto, .003), (0, .10, .15)), T(estrudi(acuto(0, 0, .024, .05, 10), -.055, -.048, 'legnoscuro')), T(estrudi(tondo(0, .115, .018, .0, 10), -.055, -.048, 'smaltoblu'))]
    for s in ((-1, 1) if torri == 2 else (1,)): x = s * .115; g += [box(x, .0, 0, .075, .085, .27, m, .004), lathe([(.060, .27), (.001, .40)], tetto, x, 0, 4, False, False), T(estrudi(acuto(x, .19, .014, .025, 8), -.046, -.040, 'legnoscuro')), box(x, 0, .39, .005, .005, .05, 'oro', .001), box(x, 0, .415, .026, .005, .005, 'oro', .001)]
    return T(g, sc=k)
def cardine(obs, x, y, gradi):
    """gira dei pezzi attorno a un perno verticale in (x, y)"""
    M = Matrix.Translation((x, y, 0)) @ Euler((0, 0, rad(gradi))).to_matrix().to_4x4() @ Matrix.Translation((-x, -y, 0)); obs = B._piatto(obs); bpy.context.view_layer.update()
    for o in obs: o.matrix_world = M @ o.matrix_world
    return obs
def bilancia(h=1.3, L=1.0, giu=0, m='ottone', p=1.0, lungo=.56):
    """una bilancia a due piatti; giu: gradi di pendenza verso destra. Restituisce (pezzi, centro sinistro, centro destro)"""
    g = [lathe([(.26, 0), (.27, .03), (.20, .07), (.07, .11), (.035, .16), (.030, h * .5), (.045, h * .52), (.030, h * .54), (.026, h - .06), (.05, h - .03), (.03, h), (.001, h + .05)], m, n=48, chiuso=False)]; a = rad(giu); c = Vector((0, 0, h - .04)); e = [c + Vector((s * L / 2 * cos(a), -.035, -s * L / 2 * sin(a))) for s in (-1, 1)]; g.append(tubo(curva([e[0], (c + e[0]) / 2 + Vector((0, 0, .03)), c + Vector((0, -.035, .015)), (c + e[1]) / 2 + Vector((0, 0, .03)), e[1]], 8), .020, m, n=12, rr=lambda u: .6 + .7 * sin(pi * u))); C = []
    for q in e:
        f = Vector((q.x, q.y, q.z - h * lungo)); C.append(f)
        for k in range(3): b = 2 * pi * k / 3 + .5; g.append(tubo([q, f + Vector((.225 * p * cos(b), .225 * p * sin(b), .025 * p))], .0055, m, n=5))
        g.append(T(lathe([(a_ * p, b_ * p) for a_, b_ in ((.001, 0), (.12, .003), (.20, .018), (.235, .035), (.240, .032), (.20, .010), (.001, -.008))], m, n=56, chiuso=False), f))
    return g, C[0], C[1]

def forziere(k=1.7, apri=98, quanti=46, seme=3):
    """il forziere aperto, pieno di monete e di gioie; davanti a (0,0,0)"""
    g = B.ph('treasure_chest', 0, 0, 0, k=k, via=('_lock', '_lid')); B.bpy.context.view_layer.update(); c = B.ph('treasure_chest', 0, 0, 0, k=k, pezzo='_lid', giu=True); v = B._verts(g); y1, z1 = float(v[:, 1].max()), float(v[:, 2].max()); w = B._verts(c); T(c, (0, y1 - float(w[:, 1].max()), z1 - float(w[:, 2].min()))); bpy.context.view_layer.update(); M = Matrix.Translation((0, y1, z1)) @ Euler((rad(-apri), 0, 0)).to_matrix().to_4x4() @ Matrix.Translation((0, -y1, -z1))
    for o in c: o.matrix_world = M @ o.matrix_world
    a, b = .43 * k, .22 * k; g += c + [T(liscio(box(0, 0, 0, 2 * a, 2 * b, .05 * k, 'velluto', .02)), (0, 0, z1 - .15 * k))]; R = random.Random(seme); posate = []
    for i in range(quanti):
        x, y = R.uniform(-.92, .92) * a, R.uniform(-.9, .9) * b; r = .034 * k; q = max([p[2] for p in posate if (p[0] - x) ** 2 + (p[1] - y) ** 2 < (1.8 * r) ** 2], default=-1) + 1; o = B.moneta(r, 'oro' if R.random() < .72 else 'argento', 'ril-corona', seme=i); T(o, (x, y, z1 - .098 * k + .055 * k * (1 - (x / a) ** 2) * (1 - (y / b) ** 2) + q * r * .14), (R.uniform(-22, 22), R.uniform(-22, 22), R.uniform(0, 360))); posate.append((x, y, q)); g.append(o)
    for i, m in enumerate(('rubino', 'smeraldo', 'zaffiro', 'rubino', 'zaffiro')): x, y = (-.6 + .3 * i) * a, R.uniform(-.7, .1) * b; g.append(T(B.lathe([(.001, -.03 * k), (.022 * k, 0), (.016 * k, .012 * k), (.001, .012 * k)], m, n=8, liscio=False, chiuso=False), (x, y, z1 - .02 * k), (R.uniform(-30, 30), R.uniform(-30, 30), 0)))
    P = curva([(-.7 * a, -.5 * b, z1 - .03 * k), (-.45 * a, -b * 1.02, z1 + .012 * k), (-.40 * a, -b * 1.24, z1 - .05 * k), (-.30 * a, -b * 1.26, z1 - .13 * k), (-.16 * a, -b * 1.24, z1 - .05 * k), (-.12 * a, -b * 1.02, z1 + .012 * k), (.05 * a, -.4 * b, z1 - .02 * k)], 14); g += [sfera(*P[i], .0105 * k, 'perla', n=12) for i in range(0, len(P), 2)]; return g
def disteso(nome, w, h, bastoni='legnoscuro', r=.075, m='papiro'):
    """un rotolo aperto in mezzo, avvolto ai due lati su due bastoni"""
    g = [T(foglio(nome, w, h, .006, seme=3), (0, 0, .012))]
    for s in (-1, 1): g.append(T(B.rotolo(h, r, m, 0, bastoni), (s * (w / 2 + r * .55), 0, 0), (0, 0, 90)))
    return g
def rocchetto(m='rosso', h=.24, r=.085):
    """un rocchetto di filo"""
    n = 22; return [lathe([(r, 0), (r, .022), (.03, .03), (.03, h - .03), (r, h - .022), (r, h), (.001, h)], 'legnochiaro', n=36, chiuso=False), lathe([(.032, .032)] + [(r * (.86 + .035 * (i % 2)), .034 + (h - .068) * i / n) for i in range(n + 1)] + [(.032, h - .032)], m, n=36, chiuso=False)]
def ceppo(r=.42, h=.55):
    """un ceppo d'albero segato"""
    n = 60; bordo = lambda a: r * (1 + .05 * sin(3 * a + 1) + .035 * sin(7 * a) + .02 * sin(13 * a + 2)); v = [(bordo(2 * pi * i / n) * k, 0, 0) for k in (1,) for i in range(0)]; f = []
    for z, k in ((0, 1.10), (.12 * h, 1.03), (.9 * h, .98), (h, .95)): v += [(bordo(2 * pi * i / n) * k * cos(2 * pi * i / n), bordo(2 * pi * i / n) * k * sin(2 * pi * i / n), z) for i in range(n)]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)]; g = [mesh(v, f, 'corteccia', True)]; c = [(bordo(2 * pi * i / n) * .95 * cos(2 * pi * i / n), bordo(2 * pi * i / n) * .95 * sin(2 * pi * i / n)) for i in range(n)]; g.append(mesh([(0, 0, h + .002)] + [(x, y, h + .001) for x, y in c], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], 'legnochiaro')); return g

def bustaperta(w=1.0, h=.66, m='cartapacco', dentro=None):
    """una busta aperta, con quello che ne spunta"""
    a, b = w / 2, h / 2; g = [box(0, 0, 0, w, h, .008, m, .003), mesh([(-a, b, .009), (a, b, .009), (a * .96, b + .02, .06), (.03, b + .48 * h, .15), (-.03, b + .48 * h, .15), (-a * .96, b + .02, .06)], [(0, 1, 2, 3, 4, 5)], m), mesh([(-a, -b, .030), (a, -b, .030), (a, b * .96, .034), (.04, .02, .046), (-.04, .02, .046), (-a, b * .96, .034)], [(0, 1, 2, 3, 4, 5)], m)]; g[1] = spesso(g[1], .006); g[2] = spesso(g[2], .006); g.append(tubo([(-a, b * .96, .036), (-.04, .02, .049), (.04, .02, .049), (a, b * .96, .036)], .0025, 'cuoio', n=4)); g.append(tubo([(-a, -b, .032), (0, .06, .052), (a, -b, .032)], .0025, 'cuoio', n=4))
    if dentro: g.append(T(foglio(dentro, w * .52, onda=.004, arriccia=(.02, .03)), (0, b * .92, .022), (4, 0, -5)))
    return g
def cartellino(nome, x, y, z=0, rz=0, w=.62):
    """un'etichetta con lo spago"""
    g = [spesso(foglio(nome, w, onda=.006, seme=len(nome)), .008), filo([(-.40 * w, 0, .010), (-.52 * w, .03, .05), (-.66 * w, .08, .012), (-.80 * w, .02, .010), (-.70 * w, -.06, .010), (-.40 * w, 0, .014)], .006, 'iuta', 6)]; return T(g, (x, y, z + .012), (0, 0, rz))
def anellosigillo(r=.13, m='oro'):
    """un anello con il castone inciso, in piedi e un po' inclinato"""
    P = [(r + .018 * cos(a), .042 * sin(a)) for a in [2 * pi * i / 20 for i in range(20)]]; g = [T(lathe(P + P[:1], m, n=80, chiuso=False), rot=(90, 0, 0)), T(lathe([(.001, -.03), (.055, -.03), (.082, .0), (.095, .02), (.095, .035), (.082, .044), (.078, .034), (.001, .034)], m, n=48, chiuso=False), (0, 0, r + .025))]; g += [T(box(0, 0, 0, a, b, .012, m, .002), (0, 0, r + .057)) for a, b in ((.085, .020), (.020, .115))]; return g
def calice(h=.9, vino='vino', livello=.55):
    """un calice di vetro sottile"""
    k = h / .9; V = vetrofine(); g = [lathe([(a * k, b * k) for a, b in ((.17, 0), (.172, .008), (.10, .018), (.03, .035), (.014, .07), (.013, .36), (.03, .40), (.12, .46), (.175, .56), (.185, .68), (.165, .82), (.150, .90))], V, n=64, chiuso=False)]
    if vino: q = lambda z: (.012 + .165 * sin(min(1, max(0, (z - .40) / .20)) * pi / 2)) * .96; z1 = .42 + .40 * livello; g.append(lathe([(.001, .405 * k)] + [(q(.41 + (z1 - .41) * i / 12) * k, (.41 + (z1 - .41) * i / 12) * k) for i in range(13)] + [(.001, z1 * k)], vino, n=48, chiuso=False))
    return g
def barca(L=2.2, W=.42, H=.42, m='asse', bordo='smaltoblu'):
    """una barca da pesca, prua a destra"""
    n, q = 26, 9; v, f = [], []
    for i in range(n + 1):
        t = 2 * i / n - 1; w = W * (1 - abs(t) ** 2.6) ** .8 + .01; z1 = H * (1 + .42 * abs(t) ** 2.5); z0 = .03 + .10 * abs(t) ** 4
        for j in range(q + 1): a = pi * j / q; c = cos(a); v.append((L / 2 * t * (1 + .06 * (z1 * abs(sin(a)) * 0)), -w * (abs(c) ** .75) * (1 if c > 0 else -1), z1 - (z1 - z0) * sin(a) ** .8))
    f = [(i * (q + 1) + j, i * (q + 1) + j + 1, (i + 1) * (q + 1) + j + 1, (i + 1) * (q + 1) + j) for i in range(n) for j in range(q)]; g = [spesso(mesh(v, f, m, True), .030)]
    for s in (0, q): P = [Vector(v[i * (q + 1) + s]) + Vector((0, 0, .012)) for i in range(n + 1)]; g.append(tubo(P, .024, bordo, n=8))
    for s in (1, 2): g += [tubo([Vector(v[i * (q + 1) + e]) * 1.0 + Vector((0, (-1 if e < q / 2 else 1) * .016, 0)) for i in range(n + 1)], .008, 'legnoscuro', n=5) for e in (s, q - s)]
    g += [box(x, 0, H * .70, .13, 1.7 * W, .03, 'legno', .006) for x in (-.45, .05, .55)]; g += [T(tubo([(-.9, 0, 0), (.62, 0, 0)], .018, 'legnochiaro', n=8), (0, s * W * .55, H * 1.02), (0, -5, s * 9)) for s in (-1, 1)]; return g
def portatile(nome, w=1.75, d=1.18, apre=108, lum=1.0):
    """un computer portatile di oggi, aperto"""
    g = [box(0, 0, 0, w, d, .055, 'alluminio', .018), box(0, .12, .0545, w * .90, d * .52, .003, 'plastica', .004), box(0, -.36, .0545, w * .34, d * .27, .003, 'stagno', .006)]
    for r in range(5):
        n = 14; y = .12 + d * .52 * (.40 - .20 * r)
        if r == 4: k = [(-.40, .07), (-.33, .07), (-.26, .07), (-.02, .38), (.23, .07), (.30, .07), (.37, .07)]; g += [box(a * w, y, .057, b * w * .92, d * .085, .012, 'gomma', .004) for a, b in k]; continue
        g += [box(w * .90 * ((i + .5) / n - .5) * .98, y, .057, w * .90 / n * .84, d * .085, .012, 'gomma', .004) for i in range(n)]
    h = d * .98; s = [box(0, 0, 0, w, .035, h, 'alluminio', .012), box(0, -.018, .02, w * .975, .004, h * .965, 'nerolucido', .004), B.pannello(nome, w * .93, h * .88, 0, -.0215, h * .065, lum=lum, ruv=.25)]; g += T(s, (0, d / 2 - .02, .05), (90 - apre, 0, 0)); return g
def cocci(h=1.1, m='argilla', seme=3, larga=1.1):
    """un vaso rotto: quel che resta in piedi, e i cocci intorno"""
    from mathutils import noise
    R = random.Random(seme); r = h * .34 * larga; pr = curva([(.55 * r, 0, 0), (.62 * r, 0, .03 * h), (.90 * r, 0, .20 * h), (1.0 * r, 0, .40 * h), (.90 * r, 0, .58 * h), (.55 * r, 0, .74 * h), (.42 * r, 0, .82 * h), (.50 * r, 0, .95 * h), (.60 * r, 0, 1.0 * h)], 5); n = 72; N = len(pr); v = [(p.x * cos(2 * pi * i / n), p.x * sin(2 * pi * i / n), p.z) for p in pr for i in range(n)]
    lim = lambda a: h * (.42 + .20 * noise.noise(Vector((2.2 * cos(a), 2.2 * sin(a), seme))) * 2 - .16 * cos(a + 1.9) + .03 * noise.noise(Vector((9 * cos(a), 9 * sin(a), 5)))); pezzi = {}
    for k in range(N - 1):
        for i in range(n):
            a = 2 * pi * (i + .5) / n; z = (pr[k].z + pr[k + 1].z) / 2; q = (k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)
            if z < lim(a): pezzi.setdefault('b', []).append(q)
            elif pr[k].z > .55 * h or True: pezzi.setdefault((int((a + .5 * noise.noise(Vector((z * 5, a, 1)))) / (2 * pi) * 5), int(z / h * 2.6 + .4 * noise.noise(Vector((a * 2, z * 4, 7))))), []).append(q)
    b = pezzi.pop('b') + [tuple(range(n))[::-1]]; fondo = [spesso(mesh(lima(v, b), b, m, True), .030, -1)]; out = []
    for i, (k, fa) in enumerate(sorted(pezzi.items())):
        if len(fa) < 14: continue
        us = sorted({j for q in fa for j in q}); mp = {j: t for t, j in enumerate(us)}; g = [tuple(mp[j] for j in q) for q in fa]; o = spesso(mesh(lima([v[j] for j in us], g, 9), g, m, True), .030, -1); out.append(o)
    return fondo, out
def zaino(m='blu', h=.55):
    """uno zaino appoggiato per terra"""
    k = h / .55; g = [liscio(box(0, 0, 0, .36, .22, .50, m, .07), 1), liscio(box(0, -.13, .05, .27, .10, .22, m, .04), 1), T(anello(.035, .009, 'gomma', 20, 6), (0, .03, .515), (90, 0, 0)), box(0, -.186, .16, .22, .006, .010, 'ottone', .001), filo([(-.17, -.06, .30), (-.10, -.11, .42), (.10, -.11, .42), (.17, -.06, .30)], .006, 'ottone', 6)]; g += [filo([(s * .10, .10, .46), (s * .15, .19, .38), (s * .15, .20, .18), (s * .11, .11, .06)], .016, 'gomma', 6) for s in (-1, 1)]; return T(g, sc=k)
def trucioli(n, dove, seme=1, m='legnochiaro'):
    """riccioli di legno piallato"""
    R = random.Random(seme); g = []
    for _ in range(n):
        x, y = dove(R); r, giri, w = R.uniform(.028, .055), R.uniform(1.2, 2.6), R.uniform(.05, .11); P = [(r * (1 + .35 * t / 24) * cos(2 * pi * giri * t / 24), .03 * t / 24, r * (1 + .35 * t / 24) * sin(2 * pi * giri * t / 24)) for t in range(25)]; v = [(a, b + s * w, c) for a, b, c in P for s in (-.5, .5)]; o = spesso(mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(24)], m, True), .004); T(o, (x, y, r * 1.38), (0, 0, R.uniform(0, 360))); o['fuori'] = 1; g.append(o)
    return g

# ---------- case, monti, cieli ----------
def terreno(fz, m, w=15, d=17, n=130, y0=-3):
    """un suolo modellato: fz(x, y) → quota. Arriva fin sotto chi guarda"""
    v = [((i / n - .5) * w, y0 + (j / n - .5) * d, fz((i / n - .5) * w, y0 + (j / n - .5) * d)) for j in range(n + 1) for i in range(n + 1)]; f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]; o = mesh(v, f, m, True); o['fuori'] = 1; return o
def onde(amp=.05, s=1.3, seme=1):
    from mathutils import noise
    return lambda x, y: amp * noise.fractal(Vector((x * s, y * s, seme * 3.7)), .9, 2, 5)
def casetta(w=.6, d=.5, h=.42, m='intonacochiaro', porta='legnoscuro', tetto='piatto', luce=False):
    """una casa di terra, tetto piatto o di tegole, porta e finestre"""
    g = [box(0, 0, 0, w, d, h, m, .015)]; g += [box(-w * .22, -d / 2 - .002, 0, w * .20, .02, h * .55, porta, .004), box(-w * .22, -d / 2 - .012, h * .55, w * .27, .03, .025, 'legno', .003)]
    for x in (.08, .30): g += [box(w * x, -d / 2 - .001, h * .48, w * .11, .012, h * .24, 'nero' if not luce else luminoso('#ffb45a', 4, 'finestra'), .002), box(w * x, -d / 2 - .010, h * .44, w * .15, .025, .018, 'legno', .003)]
    g += [box(w / 2 + .001, 0, h * .48, .012, d * .16, h * .24, 'nero', .002)]
    if tetto == 'piatto': g += [box(x, y, h, a, b, .055, m, .010) for x, y, a, b in ((0, -d / 2 + .02, w, .04), (0, d / 2 - .02, w, .04), (-w / 2 + .02, 0, .04, d), (w / 2 - .02, 0, .04, d))] + [T(cil(0, 0, 0, .10, .012, 'legno', n=8), (w * q, -d / 2 + .02, h * .90), (90, 0, 0)) for q in (-.4, -.2, 0, .2, .4)]
    else:
        k = .30 * d + .06; P = [(-d / 2 - .06, h - .01), (0, h + k), (d / 2 + .06, h - .01)]; g += [T(estrudi(P, -w / 2 - .05, w / 2 + .05, 'tegole', .008), rot=(0, 0, 90))]
    return g
def tenda(w=1.0, d=.9, h=.95, m='lino', righe=None, pali='legno'):
    """una tenda da campo a padiglione: telo a spicchi, bandierina, corde"""
    n = 8; g = []
    for k in range(n):
        a0, a1 = 2 * pi * k / n, 2 * pi * (k + 1) / n; v = []; f = []; q = 8
        for i in range(q + 1):
            for t, (r_, z_) in enumerate(((.92, 0), (1.0, .52), (1.06, .55), (.62, .72), (.25, .90), (.03, 1.0))): a = a0 + (a1 - a0) * i / q; b = 1 - .05 * sin(pi * i / q) * (1 if t < 5 else 0); v.append((w / 2 * r_ * b * cos(a), d / 2 * r_ * b * sin(a), h * z_))
        for i in range(q):
            for t in range(5): c = i * 6 + t; f.append((c, c + 6, c + 7, c + 1))
        if k == 6 or k == 5: f = [x for j, x in enumerate(f) if not (j % 5 == 0 and ((k == 5 and j // 5 > 4) or (k == 6 and j // 5 < 3)))]
        g.append(spesso(mesh(v, f, (righe or m) if k % 2 else m, True), .008))
    g += [cil(0, 0, h * .98, .14, .008, pali, n=8), mesh([(0, 0, h + .11), (.16, 0, h + .075), (0, 0, h + .04)], [(0, 1, 2)], 'rosso')]
    for k in range(n): a = 2 * pi * (k + .5) / n; g += [tubo([(w / 2 * 1.02 * cos(a), d / 2 * 1.02 * sin(a), h * .54), (w / 2 * 1.45 * cos(a), d / 2 * 1.45 * sin(a), .0)], .004, 'iuta', n=5), cil(w / 2 * 1.45 * cos(a), d / 2 * 1.45 * sin(a), 0, .05, .010, 'legno', n=6)]
    return g
def cielo(nome, forza=1.0, y=2.45, w=9.5, h=5.2, z=-1.2):
    """un cielo dipinto al posto del muro (immagine di carte.py)"""
    o = pannello(nome, w, h, 0, y, z, lum=0); m = o.data.materials[0].copy(); nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; e = N.new('ShaderNodeEmission'); t = N.new('ShaderNodeTexImage'); t.image = immagine(LAV + f'carte/{nome}.png'); L.new(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = forza; q = N.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0], q.inputs[0]); o.data.materials[0] = m; o['fuori'] = 1; o.visible_shadow = False; return o
def occhiali(k=1.0, m='ottonevecchio'):
    """un paio di occhialini tondi, posati aperti"""
    g = [T(anello(.125, .0085, m, 48, 8), (s * .155, 0, .126), (90, 0, 0)) for s in (-1, 1)] + [T(lathe([(.001, -.003), (.122, -.003), (.122, .003), (.001, .003)], vetrofine('vetrolanterna', riflesso=.7), n=40, chiuso=False), (s * .155, 0, .126), (90, 0, 0)) for s in (-1, 1)] + [tubo(curva([(-.032, 0, .135), (0, -.012, .165), (.032, 0, .135)], 6), .0075, m, n=8)]
    for s in (-1, 1): g.append(tubo(curva([(s * .280, 0, .135), (s * .292, .02, .135), (s * .292, .30, .125), (s * .285, .44, .100), (s * .275, .54, .012)], 6), .0065, m, n=8))
    return T(g, sc=k) or g
def lampada(x, y, z, en, col, r=.08): l = bpy.data.lights.new('lp', 'POINT'); l.energy = en; l.color = col if not isinstance(col, str) else lin(col); l.shadow_soft_size = r; o = bpy.data.objects.new('lp', l); G.COLL.objects.link(o); o.location = (x, y, z); return o
def fascio(da, a, en, col, r=.15, apri=40, sfuma=.6):
    l = bpy.data.lights.new('fa', 'SPOT'); l.energy = en; l.color = col if not isinstance(col, str) else lin(col); l.shadow_soft_size = r; l.spot_size = rad(apri); l.spot_blend = sfuma; o = bpy.data.objects.new('fa', l); G.COLL.objects.link(o); o.location = da; o.rotation_euler = (Vector(a) - Vector(da)).to_track_quat('-Z', 'Y').to_euler(); return o
