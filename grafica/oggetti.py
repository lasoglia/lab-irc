"""Un oggetto per ogni unità, modellato in Blender: render per le copertine e modello leggero (GLB) da girare sul sito.
Uso: python oggetti.py <render|glb|tutto> <cartella> <campioni> <scala%> <id> [<id> …]     (id: 1-1 … 5-5, 0-1 … 0-5 = Accoglienza)"""
import bpy, bmesh, sys, os, math, random, json, time
from mathutils import Vector, Matrix, Euler
from math import pi, sin, cos, sqrt, atan2, radians as rad
QUI = os.environ.get('LAB_LAVORO', os.path.dirname(os.path.abspath(__file__))) + '/'
COL_ANNO = {1: (1.0, .195, .10), 2: (.08, .43, 1.0), 3: (.39, .26, .96), 4: (.96, .20, .46), 5: (.96, .52, .02)}
def lin(h): h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
# nome: (colore, metallo, ruvidità, emissione, grana)
MAT = dict(
 ottone=('#c9973f', 1, .24, 0, .12), oro=('#f0c05a', 1, .20, 0, .06), bronzo=('#8a5a34', 1, .36, 0, .3), ferro=('#4a4a52', 1, .42, 0, .35), rame=('#b8683c', 1, .3, 0, .2),
 pietra=('#a39a8c', 0, .88, 0, .5), pietrascura=('#6d675f', 0, .9, 0, .5), marmo=('#e6dfd2', 0, .35, 0, .18), roccia=('#7d7468', 0, .95, 0, .9),
 legno=('#7a4a28', 0, .55, 0, .55), legnochiaro=('#b98a55', 0, .6, 0, .45), legnoscuro=('#3f2617', 0, .5, 0, .5), cuoio=('#6b2c1c', 0, .55, 0, .3), nero=('#17161c', 0, .4, 0, .1),
 carta=('#efe3c6', 0, .85, 0, .15), papiro=('#d8bd84', 0, .9, 0, .45), tela=('#e2d2ae', 0, .95, 0, .25), inchiostro=('#2a211c', 0, .7, 0, 0), rosso=('#b3271c', 0, .5, 0, .15), blu=('#2557a8', 0, .5, 0, .15),
 ceramica=('#2f6f8f', 0, .14, 0, .12), terracotta=('#b5633a', 0, .75, 0, .3), pane=('#c98a45', 0, .85, 0, .6), foglia=('#4f9a4a', 0, .5, 0, .2), fogliachiara=('#9ccf5a', 0, .45, 0, .15), erba=('#4c7a3a', 0, .95, 0, .5), petalo=('#e0486f', 0, .45, 0, .15), petalo2=('#ff8fae', 0, .45, 0, .1), cera=('#f3ead2', 0, .4, 0, .05),
 grano=('#d9a441', 0, .6, 0, .2), paglia=('#cfa85c', 0, .7, 0, .25), spiga=('#e8b13c', 0, .55, 0, .15), resta=('#f0cd7a', 0, .6, 0, 0), nastro=('#b01f24', 0, .42, 0, .08), mollica=('#f3dfb2', 0, .9, 0, .2),
 fiamma=('#ff9a2c', 0, .5, 5.5, 0), luce=('#ffcf78', 0, .5, 2.6, 0), lucefioca=('#ffc163', 0, .5, 1.7, 0), stella=('#ffd98a', 0, .5, 5, 0), azzurra=('#58c4ff', 0, .5, 2.4, 0), giove=('#d9a878', 0, .6, .25, .35), scheda=('#123b34', 0, .45, 0, .1), vetrochiaro=('#dff1f5', 0, .05, 0, 0),
)
_m = {}
def mat(n, semplice=False):
    k = (n, semplice)
    if k in _m: return _m[k]
    c, me, ru, em, gr = MAT[n] if n in MAT else (n, 0, .5, 0, .1); c = lin(c)
    m = bpy.data.materials.new(n + ('_s' if semplice else '')); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    o = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0], o.inputs[0])
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = me; b.inputs['Roughness'].default_value = ru
    if em: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = em if not semplice else min(em, 3)
    if n == 'vetrochiaro':
        if semplice: b.inputs['Alpha'].default_value = .18
        else: b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.3
    if n in ('foglia', 'fogliachiara', 'petalo', 'petalo2', 'tela', 'cera', 'papiro', 'carta') and not semplice: b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (.06, .04, .02)
    if gr and not semplice:
        tc = N.new('ShaderNodeTexCoord'); n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Detail'].default_value = 8
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14, 14, 1.6) if 'legno' in n else (5, 5, 5); L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], n1.inputs['Vector']); n1.inputs['Scale'].default_value = 1.4
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .28; r.color_ramp.elements[1].position = .74
        r.color_ramp.elements[0].color = (*[x * (1 - .62 * gr) for x in c], 1); r.color_ramp.elements[1].color = (*[min(1, x * (1 + .35 * gr)) for x in c], 1); L.new(n1.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 26; n2.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], n2.inputs['Vector'])
        bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = min(.6, .5 * gr); bu.inputs['Distance'].default_value = .012; L.new(n2.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    _m[k] = m; return m

COLL = None
def metti(ob, m):
    ob.data.materials.clear(); ob.data.materials.append(mat(m)); ob['mat'] = m
    if ob.name not in COLL.objects: COLL.objects.link(ob)
    for c in list(ob.users_collection):
        if c is not COLL: c.objects.unlink(ob)
    return ob
def mesh(v, f, m, liscio=False, nome='o'):
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(x) for x in v], [], f); me.validate()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if liscio:
        for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(nome, me); COLL.objects.link(ob); return metti(ob, m)
def smussa(o, w, s=2): b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = s; b.limit_method = 'ANGLE'; return o
def T(o, loc=(0, 0, 0), rot=(0, 0, 0), sc=1):
    s = (sc,) * 3 if isinstance(sc, (int, float)) else sc
    M = Matrix.Translation(loc) @ Euler([rad(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*s, 1))
    for x in (o if isinstance(o, (list, tuple)) else [o]): x.matrix_world = M @ x.matrix_world
    return o
def box(x, y, z, sx, sy, sz, m, b=.012):
    a, c, d = sx / 2, sy / 2, sz
    v = [(x + i * a, y + j * c, z + k * d) for i in (-1, 1) for j in (-1, 1) for k in (0, 1)]
    o = mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m); return smussa(o, b) if b else o
def lathe(pr, m, x=0, y=0, n=40, liscio=True, chiuso=True):
    v = [(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z) for r, z in pr for i in range(n)]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(pr) - 1) for i in range(n)]
    if chiuso: f += [tuple(range(n))[::-1], tuple(range((len(pr) - 1) * n, len(pr) * n))]
    o = mesh(v, f, m, liscio)
    if liscio: e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = rad(38)
    return o
def cil(x, y, z, h, r, m, r2=None, n=32): return lathe([(r, z), (r2 if r2 is not None else r, z + h)], m, x, y, n)
def sfera(x, y, z, r, m, sc=(1, 1, 1), n=24):
    v = [(x, y, z - r * sc[2])]; f = []; k = n // 2
    for i in range(1, k):
        a = -pi / 2 + pi * i / k
        v += [(x + r * sc[0] * cos(a) * cos(2 * pi * j / n), y + r * sc[1] * cos(a) * sin(2 * pi * j / n), z + r * sc[2] * sin(a)) for j in range(n)]
    v.append((x, y, z + r * sc[2])); u = len(v) - 1
    f += [(0, 1 + (j + 1) % n, 1 + j) for j in range(n)]
    for i in range(k - 2): f += [(1 + i * n + j, 1 + i * n + (j + 1) % n, 1 + (i + 1) * n + (j + 1) % n, 1 + (i + 1) * n + j) for j in range(n)]
    f += [(u, u - n + j, u - n + (j + 1) % n) for j in range(n)]
    return mesh(v, f, m, True)
def tubo(pts, r, m, chiuso=False, n=10, rr=None):
    """tubo lungo i punti; rr: raggio variabile (funzione 0..1)"""
    P = [Vector(p) for p in pts]; k = len(P); v, f = [], []; su = Vector((0, 0, 1)); prec = None
    for i, p in enumerate(P):
        t = (P[(i + 1) % k] - P[i - 1]) if chiuso else (P[min(i + 1, k - 1)] - P[max(i - 1, 0)]); t.normalize()
        a = (prec - t * prec.dot(t)) if prec else (su.cross(t) if abs(su.dot(t)) < .95 else Vector((1, 0, 0)).cross(t)); a.normalize(); prec = a; b = t.cross(a); R = rr(i / (k - 1)) * r if rr else r
        v += [p + a * R * cos(2 * pi * j / n) + b * R * sin(2 * pi * j / n) for j in range(n)]
    for i in range(k if chiuso else k - 1): q = (i + 1) % k; f += [(i * n + j, i * n + (j + 1) % n, q * n + (j + 1) % n, q * n + j) for j in range(n)]
    if not chiuso: f += [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))]
    return mesh(v, f, m, True)
def anello(R, r, m, n=48, k=12): return tubo([(R * cos(2 * pi * i / n), R * sin(2 * pi * i / n), 0) for i in range(n)], r, m, True, k)
def estrudi(poly, y0, y1, m, b=.0, liscio=False):
    """profilo (x,z) in piedi, spesso da y0 a y1"""
    n = len(poly); v = [(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly]
    o = mesh(v, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, liscio)
    if liscio: e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = rad(30)
    return smussa(o, b) if b else o
def acuto(cx, z0, w, h, n=10, m=0.0):
    r = w + m; at = math.acos((w / 2) / r); p = [(cx + w / 2 + r * cos(pi - i / n * at), z0 + h + r * sin(pi - i / n * at)) for i in range(n + 1)]
    return [(cx - w / 2 - m, z0)] + p + [(2 * cx - x, z) for x, z in reversed(p[:-1])] + [(cx + w / 2 + m, z0)]
def tondo(cx, z0, r, h, n=20): return [(cx - r, z0)] + [(cx - r * cos(pi * i / n), z0 + h + r * sin(pi * i / n)) for i in range(n + 1)] + [(cx + r, z0)]
def cornice(est, inn, y0, y1, m, b=.008):
    """anello tra due profili aperti in basso (stesso numero di punti)"""
    n = len(est); v = [(x, y, z) for y in (y0, y1) for pr in (est, inn) for x, z in pr]; f = []
    for i in range(n - 1): f += [(i, i + 1, n + i + 1, n + i), (2 * n + i, 3 * n + i, 3 * n + i + 1, 2 * n + i + 1), (i, 2 * n + i, 2 * n + i + 1, i + 1), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
    f += [(0, n, 3 * n, 2 * n), (n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1)]
    return smussa(mesh(v, f, m), b)
def fiamma(x, y, z, s=1): return [lathe([(.001, z), (.045 * s, z + .05 * s), (.06 * s, z + .11 * s), (.042 * s, z + .2 * s), (.016 * s, z + .29 * s), (.001, z + .35 * s)], 'fiamma', x, y, 20, chiuso=False)]
def stellina(x, y, z, r, m='stella'):
    v = [(0, 0, r), (0, 0, -r), (r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0)]; k = .28 * r; v += [(i * k, j * k, l * k) for i in (-1, 1) for j in (-1, 1) for l in (-1, 1)]
    F = []
    for a, (ax, sg) in {0: (2, 1), 1: (2, -1), 2: (0, 1), 3: (0, -1), 4: (1, 1), 5: (1, -1)}.items():
        q = [i for i in range(6, 14) if v[i][ax] * sg > 0]; o = [d for d in range(3) if d != ax]; q.sort(key=lambda i: atan2(v[i][o[0]], v[i][o[1]])); F += [(a, q[i], q[(i + 1) % 4]) for i in range(4)]
    return T(mesh(v, F, m), (x, y, z))
def foglia(L, w, m, curva=.35, n=9):
    v, f = [], []
    for i in range(n + 1):
        u = i / n; h = w * sin(pi * u ** .8) * (1 - .15 * u); z = curva * L * sin(u * pi * .55)
        v += [(L * u, -h, z + .10 * h), (L * u, 0, z - .05 * L * sin(pi * u)), (L * u, h, z + .10 * h)]
    for i in range(n): f += [(3 * i, 3 * i + 3, 3 * i + 4, 3 * i + 1), (3 * i + 1, 3 * i + 4, 3 * i + 5, 3 * i + 2)]
    o = mesh(v, f, m, True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = min(.012, .2 * w); return o      # più spessa che larga, in punta si rovescerebbe e nel modello la punta verrebbe nera
def roccia(x, y, z, sx, sy, sz, m='roccia', seme=1, n=3):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=n, radius=1); r = random.Random(seme); d = [Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized() for _ in range(26)]; lim = [r.uniform(.66, .95) for _ in d]
    for v in bm.verts:
        for q, l in zip(d, lim):
            k = v.co.dot(q)
            if k > l: v.co -= q * (k - l)
        v.co = Vector((v.co.x * sx, v.co.y * sy, max(v.co.z * sz, -sz * .35)))
    me = bpy.data.meshes.new('r'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('r', me); COLL.objects.link(o); metti(o, m); return T(o, (x, y, z + sz * .35))

# ================= gli oggetti (base a z=0, circa 2×2×2) =================
def o_porta():
    e, i = acuto(0, 0, 1.06, 1.15, 14, .2), acuto(0, 0, 1.06, 1.15, 14, 0); cornice(e, i, -.16, .16, 'pietra', .02)
    e2 = acuto(0, 0, 1.06, 1.15, 14, .27); cornice(e2, acuto(0, 0, 1.06, 1.15, 14, .19), -.21, -.12, 'marmo', .01)
    a = acuto(0, .012, 1.03, 1.14, 14, 0); p = [estrudi(a, -.035, .035, 'legno', .006)]
    for k in range(-2, 3): p.append(box(k * .2, -.04, .03, .012, .012, 1.5 + .3 * (1 - abs(k) / 2.4), 'legnoscuro', 0))
    for z in (.35, 1.05): p.append(box(-.12, -.05, z, .74, .02, .07, 'ferro', .006))
    p.append(T(anello(.06, .012, 'ottone', 24, 8), (.36, -.065, .82), (90, 0, 0)))
    T(p, (.515, 0, 0)); T(p, (0, 0, 0), (0, 0, -62)); T(p, (-.515, .05, 0))
    estrudi(acuto(0, .01, 1.04, 1.14, 14, 0), .15, .155, 'luce'); box(0, -.35, -.001, 1.5, .5, .06, 'marmo', .015); box(0, -.62, -.001, 1.8, .5, .03, 'pietra', .01)
def o_labirinto():
    lathe([(1.12, 0), (1.12, .08), (1.08, .10), (.0001, .10)], 'pietrascura', n=96, chiuso=False)
    G = [(1.02, 270, 16), (.84, 70, 20), (.66, 215, 24), (.48, 20, 32), (.30, 150, 48)]
    for R, g, ap in G:
        n = 72; pts = [rad(g + ap / 2 + (360 - ap) * i / n) for i in range(n + 1)]; t = .045
        v = [((R + s * t) * cos(a), (R + s * t) * sin(a), z) for a in pts for s in (-1, 1) for z in (.1, .30)]
        f = []
        for i in range(n): b = 4 * i; f += [(b, b + 1, b + 5, b + 4), (b + 2, b + 6, b + 7, b + 3), (b + 1, b + 3, b + 7, b + 5)]
        f += [(0, 2, 3, 1), (4 * n, 4 * n + 1, 4 * n + 3, 4 * n + 2)]; smussa(mesh(v, f, 'marmo'), .01)
    for a, r0, r1 in [(110, .84, 1.02), (300, .66, .84), (60, .48, .66), (190, .30, .48)]:
        o = box((r0 + r1) / 2, 0, .1, r1 - r0 - .06, .09, .197, 'marmo', .01); T(o, rot=(0, 0, a))      # appena più bassi: due facce alla stessa quota farebbero macchie nere
    lathe([(.2, .1), (.2, .125), (.0001, .13)], 'luce', n=40, chiuso=False); stellina(0, 0, .42, .17)
    p = [(1.2, 268), (.93, 268), (.93, 180), (.93, 90), (.93, 72), (.75, 70), (.75, 10), (.75, -70), (.75, -144), (.57, -146), (.57, -220), (.57, -300), (.57, -340), (.39, -341), (.39, -280), (.39, -211), (.2, -210)]
    q = []
    for (r0, a0), (r1, a1) in zip(p, p[1:]):
        s = max(2, int(abs(a1 - a0) / 6))
        q += [((r0 + (r1 - r0) * i / s) * cos(rad(a0 + (a1 - a0) * i / s)), (r0 + (r1 - r0) * i / s) * sin(rad(a0 + (a1 - a0) * i / s)), .118) for i in range(s)]
    tubo(q, .016, 'oro', n=6); sfera(.02, -1.0, .165, .06, 'oro')
def o_tenda():
    A = [(-1.0, -.62), (1.0, -.62), (1.0, .62), (-1.0, .62)]; n = 12
    def telo(p0, p1, cima0, cima1, m='tela', piega=.035):
        v, f = [], []
        for i in range(n + 1):
            for j in range(n + 1):
                u, w = i / n, j / n; b = Vector(p0).lerp(Vector(p1), u); c = Vector(cima0).lerp(Vector(cima1), u); p = b.lerp(c, w); p.z -= .13 * sin(pi * w) * (1 - .3 * sin(pi * u)); p.y += piega * sin(u * pi * 5) * (1 - w); v.append(p)
        for i in range(n):
            for j in range(n): a = i * (n + 1) + j; f.append((a, a + 1, a + n + 2, a + n + 1))
        o = mesh(v, f, m, True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .02; return o
    c0, c1 = (-.55, 0, 1.36), (.55, 0, 1.36)
    telo((-1.0, -.72, 0), (-.18, -.72, 0), c0, (-.12, 0, 1.40)); telo((.18, -.72, 0), (1.0, -.72, 0), (.12, 0, 1.40), c1); telo((-1.0, .72, 0), (1.0, .72, 0), c0, c1)
    telo((-1.0, .72, 0), (-1.0, -.72, 0), c0, c0); telo((1.0, -.72, 0), (1.0, .72, 0), c1, c1)
    for x in (-.55, 0, .55): cil(x, 0, 0, 1.52, .022, 'legno', n=12)
    for x, y in [(-1.0, -.72), (1.0, -.72), (-.18, -.72), (.18, -.72)]: tubo([(x * .55 if abs(x) > .5 else x, 0, 1.36) if False else (x, y, .03), (x * 1.22, y * 1.35, .0)], .007, 'cuoio', n=6)
    for k in range(3): T(anello(.5, .001, 'tela'), (0, 0, -9))
    lathe([(.07, .02), (.09, .06), (.05, .13), (.055, .15)], 'terracotta', 0, .05); sfera(0, .05, .22, .07, 'luce'); box(0, -.1, .004, 1.5, 1.0, .012, 'rosso', .004); box(0, -.1, .012, 1.3, .8, .01, 'cuoio', .004)
    r = random.Random(4)
    for i in range(17): stellina(r.uniform(-1.35, 1.35), r.uniform(-.2, .6), r.uniform(1.62, 2.25), r.choice([.03, .035, .045, .075]))
def libro_aperto(z=0, w=.62, h=.86, sp=.12):
    n = 18
    box(0, 0, z, 2 * w + .1, h + .08, .035, 'cuoio', .012); r = []
    for s in (-1, 1):
        v = []; 
        for i in range(n + 1):
            u = i / n; zt = z + .035 + sp * (sin(pi * min(1, .16 + u * .62)) ** 1.3) * (1 - .25 * u)
            v += [(s * w * u, -h / 2, zt), (s * w * u, h / 2, zt), (s * w * u, -h / 2, z + .035), (s * w * u, h / 2, z + .035)]
        f = []
        for i in range(n): b = 4 * i; f += [(b, b + 4, b + 5, b + 1), (b, b + 2, b + 6, b + 4), (b + 1, b + 5, b + 7, b + 3)]
        f += [(4 * n, 4 * n + 2, 4 * n + 3, 4 * n + 1)]; o = mesh(v, f, 'carta', True); e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = rad(40); r.append(o)
        for k in range(9):
            y = h / 2 - .1 - k * .078; a0, a1 = .16, .86 if k % 4 != 3 else .55; q = []
            for i in range(9):
                u = a0 + (a1 - a0) * i / 8; q.append((s * w * u, y, z + .038 + sp * (sin(pi * min(1, .16 + u * .62)) ** 1.3) * (1 - .25 * u)))
            tubo(q, .0065 if k else .016, 'inchiostro' if k else 'rosso', n=5)
    return r
def o_libro():
    for i, (w, d, h, m, a) in enumerate([(1.5, 1.05, .17, 'blu', 6), (1.38, 1.0, .13, 'cuoio', -7), (1.3, .95, .15, 'foglia', 3)]):
        z = [0, .17, .30][i]; g = [box(0, 0, z, w, d, .02, m, .006), box(0, 0, z + h - .02, w, d, .02, m, .006), box(-w / 2 + .012, 0, z, .024, d, h, m, .008), box(.02, 0, z + .02, w - .07, d - .05, h - .04, 'carta', 0)]
        for k in (-.3, -.1, .1, .3): g.append(box(-w / 2 - .004, k * d, z + .01, .02, .025, h - .02, 'oro', .003))
        T(g, rot=(0, 0, a))
    libro_aperto(.45); tubo([(0, .42, .60), (.01, 0, .585), (0, -.43, .57), (.015, -.52, .48), (-.01, -.55, .3), (.02, -.56, .14)], .016, 'rosso', n=6)
    for x, y, z, r in [(0, 0, 1.12, .13), (-.24, .1, 1.32, .05), (.2, -.06, 1.38, .06), (.08, .1, 1.58, .035)]: stellina(x, y, z, r)
def corona(z=0, r=.2, h=.2):
    n = 60; v, f = [], []
    for i in range(n): a = 2 * pi * i / n; u = (i % 12) / 12; top = h * (.55 + .45 * abs(cos(pi * u)) ** 2.2); v += [(r * cos(a), r * sin(a), z), (r * 1.12 * cos(a), r * 1.12 * sin(a), z + top)]
    f = [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n)]; o = mesh(v, f, 'oro', True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .014; g = [o, T(anello(r * 1.01, .018, 'oro'), (0, 0, z + .02))]
    for k in range(5): a = 2 * pi * k * 12 / n; g += [sfera(r * 1.13 * cos(a), r * 1.13 * sin(a), z + h * 1.03, .022, 'carta', n=12), sfera(r * 1.05 * cos(a + .63), r * 1.05 * sin(a + .63), z + .06, .018, 'rosso', n=12)]
    return g
def o_bilancia():
    lathe([(.42, 0), (.42, .05), (.36, .09), (.12, .13), (.05, .22), (.035, .6), (.06, .66), (.035, .72), (.03, 1.42), (.06, 1.48), (.02, 1.56), (.035, 1.60), (.001, 1.66)], 'ottone', chiuso=False)
    inc = .10; p = [(x, 0, 1.46 + .05 * cos(x * pi / 1.8) - inc * x) for x in [i / 10 * .9 for i in range(-10, 11)]]; tubo(p, .028, 'ottone', n=10, rr=lambda u: .55 + .8 * sin(pi * u))
    for s in (-1, 1):
        X = s * .9; zt = 1.46 - .05 * 0 - inc * X; zp = zt - .82; sfera(X, 0, zt, .035, 'oro')
        for k in range(3): a = 2 * pi * k / 3 + .5; tubo([(X, 0, zt), (X + .33 * cos(a), .33 * sin(a), zp + .02)], .006, 'oro', n=6)
        lathe([(.001, zp - .10), (.16, zp - .085), (.28, zp - .035), (.345, zp + .02), (.335, zp + .025), (.27, zp - .022), (.15, zp - .07), (.001, zp - .083)], 'ottone', X, 0, chiuso=False)
        if s < 0: T(corona(0, .15, .17), (X, 0, zp - .055))
        else:
            for q, a in ((-.085, 4), (.085, -4)): T(estrudi(tondo(0, 0, .078, .16), -.03, .03, 'pietra', .008), (X + q, 0, zp - .06), (0, a, 8))
def sedia(m, tipo):
    g = []
    if tipo == 0: g = [box(x, y, 0, .035, .035, .3, m, .004) for x in (-.11, .11) for y in (-.11, .11)] + [box(0, 0, .3, .28, .28, .03, m, .008), box(-.11, .115, .3, .035, .03, .34, m, .004), box(.11, .115, .3, .035, .03, .34, m, .004), box(0, .118, .5, .25, .022, .12, m, .006)]
    if tipo == 1: g = [tubo([(.13 * cos(a), .13 * sin(a), 0), (.08 * cos(a), .08 * sin(a), .3)], .014, m, n=8) for a in (.5, 2.6, 4.7)] + [cil(0, 0, .3, .035, .15, m)]
    if tipo == 2: g = [box(0, 0, 0, .27, .27, .3, m, .01), box(0, .12, .3, .27, .03, .36, m, .008)]
    if tipo == 3: g = [cil(0, 0, 0, .28, .15, m, .16), lathe([(.15, .28), (.165, .31), (.14, .35), (.001, .36)], 'rosso', chiuso=False)]
    if tipo == 4: g = [T(anello(.14, .014, 'ferro', 32, 8), (x, 0, .16), (0, 90, 0)) for x in (-.16, .16)] + [box(0, 0, .26, .26, .26, .03, m, .008), box(0, .13, .28, .26, .025, .3, m, .008), tubo([(-.16, 0, .16), (.16, 0, .16)], .01, 'ferro', n=6), box(0, -.2, .05, .2, .08, .015, 'ferro', .003)]
    if tipo == 5: g = [box(x, 0, 0, .03, .26, .3, m, .005) for x in (-.12, .12)] + [box(0, 0, .29, .34, .27, .03, m, .006)]
    return g
def o_tavola():
    lathe([(.30, 0), (.28, .03), (.07, .08), (.06, .42), (.2, .47), (.62, .48), (.64, .50), (.62, .53), (.001, .53)], 'legnochiaro', n=56, chiuso=False)
    for i, m in enumerate(['rosso', 'blu', 'legno', 'foglia', 'ottone', 'petalo']):
        a = -90 + i * 60 + 30; T(sedia(m, i), (.94 * cos(rad(a)), .94 * sin(rad(a)), 0), (0, 0, a - 90), 1.12)
    for x, y, r in [(.0, .02, .17)]: sfera(x, y, .565, r, 'pane', (1.15, .95, .52)); [tubo([(x - .1 + k * .07, y - .1, .635), (x - .04 + k * .07, y + .1, .645)], .008, 'carta', n=6) for k in range(3)]
    for k in range(6): a = rad(-60 + k * 60); lathe([(.045, .53), (.05, .56), (.075, .565), (.08, .575)], 'ceramica' if k % 2 else 'carta', .44 * cos(a), .44 * sin(a), 20)
    lathe([(.03, .53), (.055, .56), (.06, .62), (.035, .68), (.045, .73)], 'terracotta', -.22, .2, 24)
def o_lente():
    n = 26; r = random.Random(3); v, f = [], []; bordo = [r.uniform(-.05, .02) for _ in range(4 * (n + 1))]
    zc = lambda x, y: .05 + .05 * sin(x * 2.1 + .6) * cos(y * 1.7) + .16 * max(0, abs(x) - .75) ** 1.4
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = -.95 + 1.9 * i / n, -.68 + 1.36 * j / n
            if i in (0, n): x += bordo[j] * (1 if i == 0 else -1) * -1
            if j in (0, n): y += bordo[n + 1 + i] * (1 if j == 0 else -1) * -1
            v.append((x, y, zc(x, y)))
    for i in range(n):
        for j in range(n):
            if (i > n - 5 and j > n - 4 and i + j > 2 * n - 5): continue
            a = i * (n + 1) + j; f.append((a, a + n + 1, a + n + 2, a + 1))
    o = mesh(v, f, 'papiro', True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .014
    for k in range(9):
        y = .52 - k * .125; x = -.78; fine = .72 if k > 1 else .5
        while x < fine:
            L = r.uniform(.05, .17); tubo([(x + L * u / 4, y + .012 * sin(u * 2.2 + k), zc(x + L * u / 4, y) + .011) for u in range(5)], .0085, 'inchiostro', n=5); x += L + .035
    g = [anello(.42, .035, 'ottone', 64, 14), anello(.42, .02, 'oro', 64, 8), lathe([(.001, -.028), (.25, -.02), (.40, .0), (.25, .02), (.001, .028)], 'vetrochiaro', n=48, chiuso=False), T(lathe([(.03, 0), (.045, .03), (.035, .08), (.05, .14), (.06, .4), (.05, .66), (.055, .70), (.001, .74)], 'legnoscuro', chiuso=False, n=20), (.44, 0, 0), (0, 90, 0)), T(lathe([(.042, 0), (.046, .05), (.04, .1)], 'ottone', n=20), (.43, 0, 0), (0, 90, 0))]
    T(g, (.16, -.10, .30), (0, 0, -38)); T(list(COLL.objects), (0, .05, .52), (48, 0, 0))
    T(box(0, 0, -.05, 2.05, 1.5, .05, 'legno', .015), (0, .05, .52), (48, 0, 0)); box(0, -.42, 0, 2.0, .10, .09, 'legnoscuro', .012); [T(box(0, 0, 0, .09, .07, .95, 'legnoscuro', .01), (k * .7, .72, 0), (24, 0, 0)) for k in (-1, 1)]
def o_pietra():
    e, i = acuto(0, 0, 0, 0) if False else tondo(-.28, 0, .92, .62, 22), tondo(-.28, 0, .40, .62, 22); cornice(e, i, -.10, .55, 'roccia', .02); estrudi(i, .30, .32, 'luce')
    for x, z, s, k in [(-1.08, 0, .34, 2), (-1.0, .42, .26, 5), (-.86, .95, .30, 6), (-.45, 1.28, .32, 7), (.05, 1.28, .33, 8), (.40, 1.02, .30, 9), (.58, .5, .28, 11), (.62, 0, .3, 12)]: roccia(x, .16, z, s, .42, s * .95, seme=k)
    g = [lathe([(.60, -.13), (.62, -.10), (.62, .10), (.60, .13)], 'pietra', n=52), lathe([(.18, .125), (.2, .15), (.1, .16), (.001, .16)], 'pietrascura', n=30, chiuso=False)]; T(g, (.70, -.26, .625), (90, 0, 8))
    box(.25, -.27, 0, 2.1, .42, .02, 'pietrascura', .008); lathe([(.05, 0), (.08, .06), (.05, .13), (.06, .15)], 'terracotta', -1.05, -.42, 20)
def o_ciotola():
    pr = [(.001, .12), (.2, .12), (.23, 0), (.27, 0), (.25, .13), (.52, .26), (.76, .48), (.88, .76), (.90, .80), (.86, .80), (.72, .50), (.48, .30), (.2, .19), (.001, .18)]
    lathe(pr, 'ceramica', n=72, chiuso=False)
    def sup(a, t):   # punto sulla parete esterna, t 0 (piede) → 1 (orlo)
        P = [(.25, .13), (.52, .26), (.76, .48), (.88, .76), (.905, .802)]; k = min(3.999, t * 4); i = int(k); u = k - i; r = P[i][0] + (P[i+1][0] - P[i][0]) * u; z = P[i][1] + (P[i+1][1] - P[i][1]) * u; return (r * 1.004 * cos(rad(a)), r * 1.004 * sin(rad(a)), z)
    def crepa(p, r=.013):
        q = []
        for (a0, t0), (a1, t1) in zip(p, p[1:]): q += [sup(a0 + (a1 - a0) * i / 5, t0 + (t1 - t0) * i / 5) for i in range(5)]
        tubo(q + [sup(*p[-1])], r, 'oro', n=8)
    crepa([(-120, 1), (-112, .78), (-118, .6), (-100, .42), (-104, .2), (-96, 0)]); crepa([(-118, .6), (-140, .5), (-152, .3), (-168, .2)]); crepa([(-100, .42), (-78, .5), (-66, .7), (-52, .78), (-46, 1)]); crepa([(-66, .7), (-58, .45), (-36, .36), (-30, .1)]); crepa([(-78, .5), (-84, .78), (-80, 1)], .009); crepa([(-36, .36), (-14, .5), (-6, 1)], .010); crepa([(-168, .2), (-186, .5), (-196, 1)], .011)
    for a, l in [(-120, -70), (-46, 10), (-80, 120)]:   # le stesse crepe continuano dentro
        q = [((.86 - .7 * u / 6) * cos(rad(a + l * .1 * u / 6)), (.86 - .7 * u / 6) * sin(rad(a + l * .1 * u / 6)), [.80, .665, .53, .43, .345, .27, .20][u] + .004) for u in range(7)]; tubo(q, .011, 'oro', n=6)
    anello_ = T(anello(.885, .012, 'oro', 72, 8), (0, 0, .802)); stellina(0, 0, 1.22, .12)
def o_lucerna():
    g = [lathe([(.28, 0), (.3, .03), (.52, .12), (.60, .24), (.56, .36), (.40, .44), (.36, .43), (.30, .40), (.001, .40)], 'terracotta', n=56, chiuso=False)]
    g.append(T(anello(.40, .018, 'terracotta'), (0, 0, .43)))
    p = [(.42, 0, .25), (.7, 0, .27), (.92, 0, .32), (1.06, 0, .38)]; tubo([Vector(p[0]).lerp(Vector(p[1]), k / 4) for k in range(4)] + [Vector(p[1]).lerp(Vector(p[2]), k / 4) for k in range(4)] + [Vector(p[2]).lerp(Vector(p[3]), k / 3) for k in range(4)], .17, 'terracotta', n=24, rr=lambda u: 1.12 - .30 * u)
    sfera(1.03, 0, .47, .06, 'nero', (1, 1, .4)); fiamma(1.03, 0, .47, 1.7)
    tubo([(-.55 - .24 * sin(pi * i / 14), 0, .20 + .30 * i / 14 + .06 * sin(pi * i / 14)) for i in range(15)], .045, 'terracotta', n=14)
    for k in range(18): a = 2 * pi * k / 18; sfera(.485 * cos(a), .485 * sin(a), .405, .022, 'terracotta', n=8)
    # il pesce inciso, da solo sul disco: senza foro in mezzo, che lo faceva sembrare un occhio
    for s in (1, -1): tubo([(-.255 + .51 * i / 24, s * (.125 * sin(pi * i / 18) if i <= 18 else -(i - 18) * .0175), .414) for i in range(25)], .0135, 'carta', n=8)
    roccia(-.35, .5, 0, .5, .3, .3, seme=21); roccia(.45, .55, 0, .38, .28, .2, seme=22)
def o_mosaico():
    r = random.Random(8); nx, nz = 46, 31; L = .045
    def pesce(x, z):
        u = (x + .82) / 1.35
        if 0 < u < 1 and abs(z) < .30 * sin(pi * u ** .78) ** .8: return 'occhio' if (x + .60) ** 2 + (z - .05) ** 2 < .0028 else ('banda' if abs(x + .43 - .12 * z * z * 10) < .035 else ('sq2' if int((x * 9 + abs(z) * 7)) % 2 else 'sq1'))
        if x > .44 and x < .88 and abs(z) < .06 + (x - .44) * .62 and abs(z) > (x - .72) * .8: return 'coda'
    CM = dict(occhio='nero', banda='oro', sq1='#e8dcc0', sq2='#7fb5c9', coda='oro'); FONDO = ['#1c4f86', '#2a69a6', '#173f6e', '#3b82bd']; gruppi = {}
    for i in range(nx):
        for j in range(nz):
            x = (i - (nx - 1) / 2) * L; z = (j - (nz - 1) / 2) * L; k = pesce(x, z)
            if k: m = CM[k]
            elif j in (0, 1, nz - 1, nz - 2) or i in (0, 1, nx - 1, nx - 2): m = ['oro', '#8e2a1e'][(i // 2 + j // 2) % 2]
            elif abs(z + .50 + .05 * sin(x * 7)) < .035: m = '#e8dcc0'
            else: m = r.choice(FONDO)
            gruppi.setdefault(m, []).append((x + r.uniform(-.003, .003), z + r.uniform(-.003, .003), r.uniform(0, .012), r.uniform(-.09, .09)))
    for m, l in gruppi.items():
        v, f = [], []
        for x, z, h, a in l:
            s = L * .455; b = len(v); d = .03 + h
            for q, y in ((s, 0), (s * .9, -d)): v += [(x + (px * cos(a) - pz * sin(a)) * q, y, z + (px * sin(a) + pz * cos(a)) * q) for px, pz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            f += [(b + 4, b + 5, b + 6, b + 7)] + [(b + k, b + (k + 1) % 4, b + 4 + (k + 1) % 4, b + 4 + k) for k in range(4)]
        T(mesh(v, f, m), (0, 0, .85), (-9, 0, 0))
    T(box(0, .055, .85 - nz * L / 2 - .05, nx * L + .1, .1, nz * L + .1, 'pietra', .015), (0, 0, 0)); o = COLL.objects[-1]; o.matrix_world = Matrix.Translation((0, 0, .85)) @ Euler((rad(-9), 0, 0)).to_matrix().to_4x4() @ Matrix.Translation((0, 0, -.85)) @ o.matrix_world
    box(0, .02, 0, 1.5, .42, .13, 'legnoscuro', .015)
    for k in range(9): T(box(0, 0, 0, .05, .05, .035, r.choice(['oro', '#2a69a6', '#e8dcc0', '#8e2a1e']), .006), (r.uniform(-1.05, 1.05), r.uniform(-.62, -.35), 0), (0, 0, r.uniform(0, 90)))
def maglia(L, R, r, m, apertura=0):
    pts = []; n = 14; a0 = apertura
    for i in range(n + 1): a = -pi / 2 + pi * i / n; pts.append((L / 2 + R * cos(a), R * sin(a), 0))
    for i in range(n + 1): a = pi / 2 + pi * i / n; pts.append((-L / 2 + R * cos(a), R * sin(a), 0))
    if apertura: k = int(apertura); pts = pts[k:] + pts[:1 if k == 0 else 0]; return tubo(pts, r, m, False, 12)
    return tubo(pts, r, m, True, 12)
def o_catena():
    """l'abitudine: un filo d'oro leggero che, anello dopo anello, diventa una catena di ferro. L'ultimo anello è aperto."""
    m = ['oro', 'oro', 'oro', 'oro', 'ottone', 'ottone', 'rame', 'rame', 'bronzo', 'bronzo', 'ferro', 'ferro', 'ferro', 'ferro']; n = len(m)
    a = 172.0; Rr = lambda a: 1.02 + .10 * cos(rad(a * 2))
    for i in range(n):
        s = .34 + .86 * (i / (n - 1)) ** 1.35; passo = .345 * s; R = Rr(a); da = math.degrees(passo / R) / 2; a -= da if i else 0; q = rad(a)
        o = maglia(.20 * s, .125 * s, .043 * s, m[i]); piatto_ = i % 2 == 0
        T(o, rot=((8 if piatto_ else 72), 0, 0)); T(o, (1.12 * R * cos(q), .78 * R * sin(q), .05 * s if piatto_ else .125 * s), (0, 0, math.degrees(q) + 90)); a -= da
    q = rad(a - 15); s = 1.2; o = maglia(.20 * s, .125 * s, .043 * s, 'ferro', 8); T(o, rot=(0, 0, 70)); T(o, (1.12 * Rr(a) * cos(q), .78 * Rr(a) * sin(q) + .06, .055), (0, 0, 30))
    stellina(0, .05, .62, .24); lathe([(.30, 0), (.30, .015), (.26, .02), (.001, .02)], 'oro', 0, .05, 40, chiuso=False); T(anello(.36, .008, 'oro'), (0, .05, .008))
def o_chiostro():
    box(0, 0, 0, 2.2, 2.2, .06, 'pietra', .015); box(0, 0, .05, 1.16, 1.16, .025, 'erba', .01); box(0, 0, .066, 1.18, .14, .016, 'pietrascura', 0); box(0, 0, .066, .14, 1.18, .016, 'pietrascura', 0)
    for q in (1, 2, 3):
        g = []; n = 5; W = 1.32; p = W / n
        for i in range(n):
            cx = -W / 2 + p * (i + .5); g.append(cornice([(cx - p / 2, .5)] + [(cx - p / 2 + p * k / 12, .74) for k in range(13)] + [(cx + p / 2, .5)], tondo(cx, .5, p / 2 - .022, .02, 12), -.05, .05, 'marmo', .003))
        for i in range(n + 1): cx = -W / 2 + p * i; g.append(lathe([(.045, .06), (.045, .09), (.026, .12), (.022, .42), (.03, .43), (.05, .5), (.05, .52)], 'marmo', cx, 0, 14))
        g.append(box(0, 0, .74, W + .1, .12, .05, 'marmo', .008)); T(g, (0, -.66, 0))
        w = 1.1; t = mesh([(-.72, -.72, .79), (.72, -.72, .79), (w, -w, .60), (-w, -w, .60), (-.72, -.72, .83), (.72, -.72, .83), (w + .03, -w - .03, .64), (-w - .03, -w - .03, .64)], [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)], 'terracotta')
        g += [t, box(0, -1.06, .06, 2.12, .05, .56, 'pietra', .006)]
        for k in range(15): u = -1 + 2 * k / 14; g.append(tubo([(u * .72, -.72, .84), (u * w, -w - .02, .65)], .013, 'terracotta', n=6))
        T(g, rot=(0, 0, 90 * q))
    lathe([(.14, .07), (.15, .1), (.13, .12), (.13, .25), (.155, .27), (.15, .30), (.10, .30), (.10, .2), (.001, .2)], 'marmo', n=8, liscio=False, chiuso=False); [cil(x, 0, .28, .26, .012, 'ferro', n=8) for x in (-.12, .12)]; tubo([(-.12, 0, .53), (0, 0, .62), (.12, 0, .53)], .012, 'ferro', n=8); sfera(0, 0, .235, .085, 'azzurra', (1, 1, .1))
    for x, y, s in [(.36, .36, 1), (-.36, .36, .9), (.36, -.36, .85), (-.36, -.36, .95)]: cil(x, y, .07, .14 * s, .014, 'legno', n=8); sfera(x, y, .27 * s + .02, .11 * s, 'foglia', (1, 1, 1.25), 14)
def o_lume():
    """Credere e ragionare: un libro aperto sul leggio, la candela accesa accanto, la penna nel calamaio."""
    # il leggio da tavolo: piano inclinato, fermo in basso, due fianchi
    g = [box(0, 0, 0, 1.36, .98, .05, 'legno', .014), box(0, -.50, .02, 1.40, .07, .12, 'legnoscuro', .012)]
    T(g, (-.28, .02, .30), (34, 0, 0))
    for s in (-1, 1): estrudi([(-.42, .02), (.40, .02), (.40, .60), (-.42, .07)], -.03, .03, 'legnoscuro', .008); T(COLL.objects[-1], (-.28 + s * .52, .02, 0), (0, 0, 90))
    prima = set(COLL.objects); libro_aperto(0, .58, .80, .11); T([o for o in COLL.objects if o not in prima], (-.28, .035, .345), (34, 0, 0))
    # il segnalibro rosso che scende davanti
    tubo([(-.28, -.36, .16), (-.27, -.47, .10), (-.29, -.54, .03), (-.26, -.62, .012), (-.30, -.72, .012)], .013, 'rosso', n=6)
    # la candela accesa nel suo piattino d'ottone
    T([lathe([(.27, 0), (.29, .02), (.25, .035), (.09, .05), (.08, .10), (.125, .13)], 'ottone', n=40), T(anello(.09, .017, 'ottone', 28, 8), (-.0, -.33, .06), (0, 90, 0)), lathe([(.088, .11), (.090, .70), (.074, .725), (.03, .70)], 'cera', n=30), cil(0, 0, .69, .06, .006, 'nero', n=6)] + fiamma(0, 0, .74, 1.25), (.80, -.10, 0))
    for a, h in ((20, .13), (150, .2), (260, .09)): T(tubo([(0, 0, .70), (0, 0, .70 - h)], .013, 'cera', n=8), (.80 + .088 * cos(rad(a)), -.10 + .088 * sin(rad(a)), 0))
    # il calamaio con la penna d'oca
    lathe([(.13, 0), (.15, .02), (.15, .13), (.10, .18), (.055, .20), (.06, .235), (.045, .235), (.04, .19), (.001, .19)], 'blu', .72, -.60, n=36); lathe([(.062, .205), (.068, .22), (.062, .235)], 'oro', .72, -.60, n=30)
    pz = T(foglia(.60, .105, 'carta', .16), (.17, 0, .004), (90, 0, 0)); cal = tubo([(-.02, 0, 0), (.16, 0, 0), (.45, .02, .012), (.70, .05, .03)], .010, 'cera', n=8, rr=lambda u: 1 - .7 * u)
    T([pz, cal], (.76, -.60, .16), (0, -63, 6))
def o_cattedrale():
    box(0, .1, 0, 1.8, 2.3, .06, 'pietra', .015); box(0, .1, .06, 1.6, 2.1, .05, 'pietra', .012)
    z0 = .11; m = 'marmo'; corpo = [(-.26, z0), (-.26, 1.0), (0, 1.30), (.26, 1.0), (.26, z0)]; estrudi(corpo, -.62, 1.05, m, .006)
    estrudi([(-.28, 1.0), (0, 1.325), (.28, 1.0), (.30, 1.0), (0, 1.35), (-.30, 1.0)], -.58, 1.08, 'pietrascura')
    for s in (-1, 1):
        estrudi([(s * .26, z0), (s * .26, .66), (s * .52, .52), (s * .52, z0)], -.55, .95, m, .005); estrudi([(s * .25, .69), (s * .55, .53), (s * .55, .51), (s * .25, .66)], -.55, .97, 'pietrascura')
        for k in range(6):
            y = -.42 + k * .27; box(s * .58, y, z0, .09, .06, .60, m, .006); T(lathe([(.04, 0), (.001, .16)], m, n=4, liscio=False, chiuso=False), (s * .58, y, z0 + .6), (0, 0, 45)); tubo([(s * .56, y, .62), (s * .45, y, .78), (s * .26, y, .90)], .017, m, n=6)
            if k < 5: T(estrudi(acuto(0, 0, .09, .2), -.004, .004, 'lucefioca'), (s * .265, y + .135, .70), (0, 0, 90)); T(estrudi(acuto(0, 0, .09, .16), -.004, .004, 'lucefioca'), (s * .523, y + .135, .2), (0, 0, 90))
        X = s * .40; box(X, -.70, z0, .32, .34, 1.32, m, .008)
        for z in (.55, .95, 1.42): box(X, -.70, z, .35, .37, .03, m, .005)
        for z, h in ((.62, .18), (1.02, .22)): estrudi([(x + X, q) for x, q in acuto(0, z, .11, h)], -.876, -.868, 'lucefioca')
        for dx in (-.13, .13):
            for dy in (-.14, .14): T(lathe([(.034, 0), (.034, .1), (.001, .26)], m, n=6, liscio=False, chiuso=False), (X + dx, -.70 + dy, 1.45))
        T(lathe([(.15, 0), (.001, .72)], 'pietrascura', n=8, liscio=False, chiuso=False), (X, -.70, 1.45)); sfera(X, -.70, 2.18, .022, 'oro', n=10)
    estrudi([(-.25, z0), (-.25, 1.18), (0, 1.46), (.25, 1.18), (.25, z0)], -.80, -.60, m, .006)
    for x, w, h in [(0, .20, .28), (-.40, .14, .2), (.40, .14, .2)]:
        for k in range(3): cornice([(a + x, b) for a, b in acuto(0, z0, w, h, 10, .055 - k * .017)], [(a + x, b) for a, b in acuto(0, z0, w, h, 10, .037 - k * .017)], (-.90 if x else -.845) - .0 + k * .012, (-.86 if x else -.79) + k * .012, m, .002)
        estrudi([(a + x, b) for a, b in acuto(0, z0, w, h)], (-.876 if x else -.806), (-.872 if x else -.80), 'legnoscuro')
    T(anello(.165, .02, m, 40, 8), (0, -.806, .92), (90, 0, 0)); g = []
    for k in range(10): a = 2 * pi * k / 10; g.append(T(lathe([(.001, 0), (.026, .035), (.03, .06), (.001, .10)], ['#ff6a3d', '#4aa0ff', '#8f6bff', '#ff62a5', '#ffc02e'][k % 5], n=8, chiuso=False), (.045 * cos(a), .045 * sin(a), 0), (0, 90, math.degrees(a))))
    for o in g: MAT_EM.add(o['mat'])
    T([lathe([(.155, 0), (.155, .006)], 'lucefioca', n=40)] + g, (0, -.802, .92), (90, 0, 0)); sfera(0, -.80, .92, .035, 'oro', n=14)
MAT_EM = set()
def o_campana():
    pr = [(.001, 1.40), (.12, 1.39), (.24, 1.34), (.29, 1.24), (.31, 1.05), (.35, .82), (.43, .62), (.56, .48), (.62, .42), (.61, .38), (.55, .40), (.40, .57), (.31, .80), (.27, 1.05), (.22, 1.28), (.001, 1.33)]
    g = [lathe(pr, 'bronzo', n=64, chiuso=False)] + [T(anello(r, .012, 'oro', 64, 8), (0, 0, z)) for r, z in ((.302, 1.16), (.326, .95), (.445, .60), (.60, .455))]
    g += [tubo([(.09 * cos(a), 0, 1.40 + .12 * sin(a)) for a in [pi * i / 10 for i in range(11)]], .028, 'bronzo', n=10), tubo([(0, 0, 1.3), (.05, 0, .5)], .018, 'ferro', n=8), sfera(.055, 0, .42, .085, 'ferro', (1, 1, 1.2))]
    T(g, (0, 0, -1.5)); T(g, (0, 0, 1.62), (0, 13, 0))
    box(0, 0, 1.56, 1.9, .17, .15, 'legno', .02)
    for s in (-1, 1): box(s * .80, 0, .06, .15, .17, 1.52, 'legno', .018); T(box(0, 0, 0, .09, .10, .46, 'legno', .012), (s * .80, 0, 1.18), (0, -s * 45, 0)); box(s * .80, 0, 0, .2, .9, .09, 'legno', .015); [T(box(0, 0, 0, .08, .09, .5, 'legno', .012), (s * .80, q * .40, .07), (q * 38, 0, 0)) for q in (-1, 1)]
    tubo([(.62, -.03, 1.0 + 0 * i) if False else (.42 + .02 * sin(i * .7), -.12, 1.5 - i * .115) for i in range(13)], .014, 'tela', n=8); sfera(.43, -.12, .10, .035, 'rosso', n=10)
def o_torchio():
    for s in (-1, 1): box(s * .62, 0, 0, .16, .22, 1.9, 'legno', .02); box(s * .62, 0, 0, .22, .95, .12, 'legnoscuro', .02)
    box(0, 0, 1.74, 1.5, .26, .2, 'legno', .025); box(0, 0, 1.18, 1.1, .20, .13, 'legno', .015); box(0, 0, .52, 1.12, .24, .12, 'legno', .015)
    n = 90; tubo([(.055 * cos(i * .7), .055 * sin(i * .7), 1.05 + .72 * i / n) for i in range(n + 1)], .024, 'ferro', n=7); cil(0, 0, .98, .80, .05, 'ferro'); lathe([(.09, .94), (.1, .97), (.1, 1.04), (.06, 1.07)], 'ottone')
    tubo([(-.08, 0, 1.10), (.3, -.28, 1.11), (.72, -.55, 1.12)], .028, 'legnochiaro', n=10, rr=lambda u: .8 + .5 * u)
    box(0, 0, .86, .56, .42, .09, 'legnoscuro', .012); box(0, -.06, .64, .86, 1.15, .05, 'legnochiaro', .01); box(0, -.02, .69, .60, .46, .035, 'ferro', .005)
    r = random.Random(2); r_ = 0
    for i in range(13):
        for j in range(7): box(-.264 + i * .044, -.20 + j * .058, .722, .030, .040, .016 + r.uniform(0, .006), 'ottone' if (i + j) % 5 == 0 else 'ferro', 0)
    T([box(0, 0, 0, .56, .42, .006, 'carta', 0)] + [box((-.05 if k % 4 == 3 else 0), .15 - k * .042, .006, .44 - (.1 if k % 4 == 3 else 0), .012, .002, 'inchiostro' if k else 'rosso', 0) for k in range(8)], (0, -.52, .73), (24, 0, 0))
    for k in range(6): T(box(0, 0, 0, .5, .38, .006, 'carta', 0), (.98, -.42, .004 + k * .008), (0, 0, r.uniform(-14, 14)))
    for q in (-1, 1): lathe([(.001, 0), (.10, .02), (.13, .08), (.09, .14), (.03, .16), (.025, .28), (.04, .33), (.001, .35)], 'cuoio' if q > 0 else 'nero', -.98 + (.0 if q > 0 else .06), -.30 + q * .16, 24, chiuso=False)
def o_dono():
    box(0, .05, 0, .72, .72, .78, 'marmo', .02); box(-.74, .05, 0, .72, .72, .52, 'marmo', .02); box(.74, .05, 0, .72, .72, .34, 'marmo', .02)
    for x, z, t in [(-.74, .26, 2), (0, .42, 1), (.74, .14, 3)]:
        if t == 1: tubo([(x - .05, -.315, z + .1), (x + .01, -.315, z + .16), (x + .01, -.315, z - .08)], .016, 'oro', n=8)
        if t == 2: tubo([(x + .08 * cos(a), -.315, z + .06 + .07 * sin(a)) for a in [pi * (1 - i / 9) for i in range(10)]] + [(x - .08, -.315, z - .10), (x + .09, -.315, z - .10)], .015, 'ottone', n=8)
        if t == 3: tubo([(x + .055 * cos(a) - .01, -.315, z + .055 + .05 * sin(a)) for a in [2.4 - 4 * i / 9 for i in range(10)]] + [(x + .06 * cos(a) - .01, -.315, z - .045 + .055 * sin(a)) for a in [1.4 - 4 * i / 9 for i in range(10)]], .014, 'rame', n=8)
    z = .78; box(0, .05, z, .40, .40, .34, 'rosso', .012); box(0, .05, z + .001, .075, .41, .345, 'oro', .004); box(0, .05, z + .001, .41, .075, .345, 'oro', .004); box(0, .05, z + .345, .30, .30, .012, 'luce', 0)
    g = [box(0, 0, 0, .44, .44, .085, 'rosso', .012), box(0, 0, .001, .078, .45, .09, 'oro', .004), box(0, 0, .001, .45, .078, .09, 'oro', .004)]
    for s in (-1, 1): g.append(tubo([(s * (.16 * sin(pi * i / 12) + .02), 0, .09 + .17 * (i / 12) * (1 - .25 * i / 12) if i < 7 else .09 + .17 * ((12 - i) / 12) * 1.15) for i in range(13)], .022, 'oro', n=10))
    g.append(sfera(0, 0, .11, .035, 'oro', n=12)); T(g, (.13, .10, z + .50), (6, 24, 8))
    r = random.Random(5)
    for i in range(11): stellina(r.uniform(-.34, .34), r.uniform(-.15, .2), z + r.uniform(.46, 1.05), r.choice([.022, .03, .045]))
def o_cannocchiale():
    g = [lathe([(.085, 0), (.095, .02), (.085, .05), (.08, .62)], 'cuoio', n=32), lathe([(.072, .6), (.072, 1.05)], 'ottone', n=32), lathe([(.06, 1.0), (.06, 1.35)], 'cuoio', n=32), lathe([(.07, 1.33), (.075, 1.36), (.05, 1.42), (.055, 1.45), (.02, 1.45), (.02, 1.40)], 'ottone', n=32), lathe([(.10, -.03), (.115, -.01), (.115, .05), (.10, .07)], 'ottone', n=32), lathe([(.001, -.012), (.085, -.004), (.085, .0)], 'vetrochiaro', n=32, chiuso=False)] + [lathe([(r, z), (r + .012, z + .01), (r + .012, z + .04), (r, z + .05)], 'oro', n=32) for r, z in ((.085, .30), (.085, .57), (.072, .82), (.062, 1.02), (.062, 1.2))]
    T(g, (0, 0, -.62)); T(g, (-.18, 0, 1.02), (0, 180 + 56, -10))
    lathe([(.06, .92), (.07, .96), (.07, 1.0), (.03, 1.04)], 'ottone', -.18, 0)
    for k in range(3): a = rad(-90 + 120 * k); tubo([(-.18, 0, .97), (-.18 + .52 * cos(a), .52 * sin(a), 0)], .028, 'legno', n=10, rr=lambda u: 1.1 - .4 * u); sfera(-.18 + .52 * cos(a), .52 * sin(a), .015, .028, 'ottone', n=10)
    T(anello(.20, .010, 'ottone', 36, 8), (-.18, 0, .42))
    J = Vector((.98, .15, 1.66)); sfera(*J, .19, 'giove', n=36)
    for dz, r in ((.055, .1835), (-.06, .182), (.11, .157)): T(anello(r, .010, 'cuoio' if dz < 0 else 'rame', 48, 8), J + Vector((0, 0, dz)))
    for d, s in ((-.36, .024), (-.60, .020), (.36, .028), (.56, .022)): sfera(J.x + d * .95, J.y, J.z + d * .30, s, 'luce', n=12)
    T(libro_aperto(0, .22, .3, .05), (0, 0, 0)) if False else None
    T([box(0, 0, 0, .5, .36, .008, 'carta', 0)] + [T(sfera(-.16 + .0, .12 - k * .055, .012, .010, 'inchiostro', (1, 1, .3), 8), (.0, 0, 0)) for k in range(5)] + [sfera(-.16 + d, .12 - k * .055, .012, .005, 'inchiostro', (1, 1, .3), 6) for k, l in enumerate([(.06, .1, -.07), (.05, .09, .15), (-.05, -.09), (-.06, -.1, .08), (.07, -.05, -.1)]) for d in l], (.62, -.42, 0), (0, 0, 14))
def o_bussola():
    g = [lathe([(.001, 0), (.82, 0), (.90, .04), (.92, .14), (.90, .22), (.84, .24), (.80, .22), (.80, .10), (.001, .10)], 'ottone', n=80, chiuso=False), lathe([(.795, .105), (.001, .108)], 'carta', n=64, chiuso=False)]
    for k in range(32):
        a = 2 * pi * k / 32; L = .16 if k % 8 == 0 else .10 if k % 4 == 0 else .055; g.append(tubo([(.76 * cos(a), .76 * sin(a), .112), ((.76 - L) * cos(a), (.76 - L) * sin(a), .112)], .011 if k % 8 == 0 else .006, 'inchiostro', n=5))
    for k in range(8):
        a = 90 * (k // 2) + (45 if k % 2 else 0); L = .52 if k % 2 == 0 else .30
        for s, m in ((1, 'rosso' if k % 2 == 0 else 'ottone'), (-1, 'carta' if k % 2 == 0 else 'legnochiaro')): g.append(T(mesh([(0, 0, .110), (L, 0, .114), (.075, s * .075, .112)], [(0, 1, 2)] if s > 0 else [(0, 2, 1)], m), rot=(0, 0, a)))
    ago = []
    for s, m in ((1, 'rosso'), (-1, 'blu')): ago.append(mesh([(0, 0, .185), (0, s * .60, .165), (.07, 0, .160), (-.07, 0, .160)], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (0, 2, 3)], m))
    T(ago, rot=(0, 0, -22)); g += ago + [lathe([(.05, .15), (.05, .19), (.02, .215), (.001, .22)], 'oro', chiuso=False, n=24)]
    cop = [lathe([(.001, .05), (.84, .05), (.91, .02), (.91, -.02), (.86, -.03), (.82, .0), (.001, .01)], 'ottone', n=80, chiuso=False), T(anello(.62, .012, 'oro', 64, 8), (0, 0, .055)), T(anello(.62, .010, 'oro', 64, 8), (0, 0, .0))]
    for k in range(8): a = pi / 4 * k; cop.append(tubo([(.16 * cos(a), .16 * sin(a), .0), (.58 * cos(a), .58 * sin(a), .0)], .010, 'oro', n=6))
    T(cop, (0, .92, 0)); T(cop, (0, 0, 0), (112, 0, 0)); T(cop, (0, .88, .24)); T(cil(0, 0, -.16, .32, .03, 'oro', n=16), (0, .93, .23), (0, 90, 0))
    g.append(T(anello(.13, .022, 'ottone', 32, 10), (0, -1.04, .13), (0, 0, 0))); T(g + cop, (0, -.12, .0), (0, 0, -18))
    for o in list(COLL.objects):
        if o not in g + cop: T(o, (0, -.12, 0), (0, 0, -18))
def o_fiore():
    roccia(-.50, .02, 0, .62, .52, .62, seme=31); roccia(.52, .05, 0, .60, .55, .52, seme=33); roccia(0, .38, 0, .55, .34, .34, seme=35); roccia(-.05, -.42, 0, .30, .20, .14, seme=37); roccia(.95, -.35, 0, .16, .13, .1, seme=38); roccia(-1.0, -.3, 0, .2, .15, .12, seme=39)
    st = [(0, -.02, .05), (.015, -.03, .4), (-.02, -.05, .75), (-.01, -.08, 1.05), (.03, -.12, 1.28)]; q = []
    for a, b in zip(st, st[1:]): q += [Vector(a).lerp(Vector(b), i / 5) for i in range(5)]
    tubo(q + [Vector(st[-1])], .026, 'foglia', n=10, rr=lambda u: 1.2 - .45 * u)
    T(foglia(.42, .11, 'foglia', .45), (0, -.03, .52), (0, -8, 195)); T(foglia(.38, .10, 'fogliachiara', .5), (0, -.03, .70), (0, -12, -18)); T(foglia(.26, .07, 'fogliachiara', .5), (0, -.05, .92), (0, -10, 150))
    C_ = (.03, -.13, 1.30)
    for anello_, (n, L, w, inc, m) in enumerate([(8, .40, .115, -12, 'petalo'), (8, .33, .10, -34, 'petalo2'), (6, .22, .075, -58, 'petalo')]):
        for k in range(n): o = foglia(L, w, m, .30); T(o, (0, 0, 0), (0, inc, 360 * k / n + anello_ * 22)); T(o, C_, (38, 0, 8))
    T([sfera(0, 0, .05, .075, 'oro', (1, 1, .7), 16)] + [sfera(.085 * cos(k * .785), .085 * sin(k * .785), .11, .014, 'luce', n=8) for k in range(8)], C_, (38, 0, 8))
def o_cosmo():
    r = random.Random(12); C_ = Vector((0, 0, 1.02)); sfera(*C_, .24, 'stella', n=28)
    for i in range(300):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); R = .34 + .86 * r.random() ** .75; p = C_ + d * R; s = .010 + .035 * R * r.random() ** 2
        m = r.choices(['oro', 'luce', 'azzurra', 'ottone', '#ff7a4a'], [4, 3, 2, 3, 1])[0]
        if r.random() < .45: o = mesh([(-.5, 0, 0), (.5, -.2, -.2), (.5, .25, 0), (.5, -.1, .25)], [(0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 3, 2)], 'oro' if m in ('luce', 'azzurra') else m); o.matrix_world = Matrix.Translation(p) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4() @ Matrix.Scale(s * 3.2, 4)
        else: sfera(*p, s * .8, m, n=8)
    for R, a, b in ((.52, 20, 10), (.80, -28, 35), (1.10, 64, -20)): T(anello(R, .0085, 'oro', 96, 6), C_, (a, b, 0))
    lathe([(.36, 0), (.36, .04), (.12, .07), (.035, .12), (.03, .5), (.001, .52)], 'ottone', chiuso=False)
def o_finestra():
    e, i = tondo(0, .22, .74, 1.05, 24), tondo(0, .22, .56, 1.05, 24); cornice(e, i, -.14, .16, 'pietra', .015); box(0, -.03, .12, 1.72, .46, .11, 'marmo', .015); estrudi(i, .13, .14, 'luce')
    a = [(x, z) for x, z in i if x <= .001]; a = a + [(0, .22)]
    for s in (-1, 1):
        q = [(s * abs(x) if True else x, z) for x, z in a]; n = len(q); g = []
        est = [(abs(x), z) for x, z in a]; cx = sum(x for x, _ in est) / n; cz = sum(z for _, z in est) / n
        g.append(cornice(est + [est[0]], [(x + (.045 if x < .28 else -.05) * 1.0, z + (.05 if z < .5 else -.05)) for x, z in est] + [((est[0][0]) - .05, est[0][1] + .05)], -.02, .02, 'foglia', .004))
        for k in range(15): z = .30 + k * .068; w = .56 if z < 1.27 else sqrt(max(.001, .56 ** 2 - (z - 1.27) ** 2)); g.append(T(box(0, 0, 0, max(.05, w - .09), .012, .06, 'foglia', .003), (.02 + w / 2, 0, z), (28, 0, 0)))
        if s < 0: [setattr(o, 'matrix_world', Matrix.Diagonal((-1, 1, 1, 1)) @ o.matrix_world) for o in g]
        T(g, (-s * .56, 0, 0)); T(g, rot=(0, 0, s * 128)); T(g, (s * .60, -.15, 0))
    box(0, .05, .22, .035, .035, 1.6, 'legnochiaro', .004); box(0, .05, .95, 1.12, .035, .035, 'legnochiaro', .004)
    lathe([(.09, .23), (.13, .42), (.14, .43), (.12, .42), (.001, .40)], 'terracotta', .42, -.13, 24, chiuso=False)
    for k in range(9): a = k * 40; T(foglia(.24, .05, 'fogliachiara' if k % 2 else 'foglia', .5), (.42, -.13, .42), (0, -48 - 9 * (k % 3), a))
    for k in range(3): sfera(.42 + .09 * cos(k * 2.1), -.15 + .06 * sin(k * 2.1), .66 + .04 * k, .035, 'petalo', n=10)
    box(0, 0, 0, 1.9, .6, .12, 'pietrascura', .02)
def o_chip():
    box(0, 0, 0, 2.1, 1.7, .05, 'scheda', .015); r = random.Random(6)
    for lato in range(4):
        for k in range(11):
            u = -.40 + k * .08; g = []; c = lato % 2; dv = u * (.18 if c else .42); a = .625 if c else .66      # i fili si aprono a ventaglio: non si incrociano e non escono dalla scheda
            q = [(.50, u, .06), (.60, u, .055), (a, u, .055), (a + abs(dv), u + dv, .055), ((.735, .79)[k % 2] if c else (.87, .97)[k % 2], u + dv, .055)]
            g.append(tubo(q, .010, 'oro', n=6)); g.append(lathe([(.022, .05), (.022, .062), (.010, .064)], 'oro', q[-1][0], q[-1][1], 12)); g.append(box(.53, u, .05, .09, .035, .05, 'ottone', .004)); T(g, rot=(0, 0, 90 * lato))
    box(0, 0, .07, 1.0, 1.0, .11, 'nero', .02); lathe([(.42, .18), (.42, .20), (.36, .205), (.36, .19)], 'oro', n=56); lathe([(.36, .183), (.001, .184)], 'nero', n=40, chiuso=False)
    for k in range(10):
        a = 36 * k; c = ['#ff6a3d', '#4aa0ff', '#8f6bff', '#ff62a5', '#ffc02e'][k % 5]; MAT_EM.add(c)
        T(estrudi([(.13 + .20 * u / 8, .042 * sin(pi * u / 8)) for u in range(9)] + [(.13 + .20 * u / 8, -.042 * sin(pi * u / 8)) for u in range(7, 0, -1)], -.022, 0, c), (0, 0, 0), (90, 0, 0)); o = COLL.objects[-1]; o.matrix_world = Matrix.Translation((0, 0, .212)) @ Euler((0, 0, rad(a))).to_matrix().to_4x4() @ o.matrix_world
    sfera(0, 0, .21, .075, 'luce', (1, 1, .6)); 
    for x, y in [(-.86, .62), (.86, -.62), (-.86, -.62), (.86, .62)]: lathe([(.05, .05), (.05, .056)], 'oro', x, y)
    for x, y, s in [(-.80, .28, 1), (-.80, .05, 1), (.82, .22, 1), (.82, -.05, 1), (.25, .72, 1), (-.3, -.72, 1)]: box(x, y, .05, .14, .08, .055, 'pietrascura', .006); box(x - .075, y, .05, .022, .082, .057, 'ferro', .002); box(x + .075, y, .05, .022, .082, .057, 'ferro', .002)
    for x in (-.72, .70): cil(x, -.62 if x < 0 else .62, .05, .2, .07, 'blu'); cil(x, -.62 if x < 0 else .62, .25, .004, .062, 'ferro')
    box(0, .02, -.062, 1.24, 1.10, .045, 'legnoscuro', .012); box(0, -.885, -.062, 1.62, .06, .20, 'legnoscuro', .014); box(0, -.70, -.061, .30, .38, .043, 'legnoscuro', .008)
    for o in list(COLL.objects): T(o, (0, .10, .745), (52, 0, 0))
    for s in (-1, 1): T(box(0, 0, 0, .09, .055, 1.02, 'legnoscuro', .01), (s * .46, .86, .0), (31, 0, 0))
    box(0, .74, .16, 1.0, .05, .07, 'legnoscuro', .01)
def o_germoglio():
    n = 64; r = random.Random(9); f0 = [1 + .07 * sin(3 * a + 1) + .05 * sin(7 * a) + .03 * sin(13 * a + 2) for a in [2 * pi * i / n for i in range(n)]]
    P = [(.98, 0), (.78, .10), (.66, .28), (.62, .55), (.61, .72), (.585, .745)]; v = [(R * f0[i] * cos(2 * pi * i / n) * (1 + .03 * sin(9 * i)), R * f0[i] * sin(2 * pi * i / n), z + (.03 * sin(5 * 2 * pi * i / n) if k > 3 else 0)) for k, (R, z) in enumerate(P) for i in range(n)]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(P) - 1) for i in range(n)]; mesh(v, f, 'legnoscuro', True)
    z = [P[-1][1] + .03 * sin(5 * 2 * pi * i / n) for i in range(n)]; v = [(.585 * f0[i] * cos(2 * pi * i / n), .585 * f0[i] * sin(2 * pi * i / n), z[i]) for i in range(n)] + [(0, 0, .74)]; mesh(v, [(i, (i + 1) % n, n) for i in range(n)], 'legnochiaro')
    for q in range(1, 8): R = .07 * q; tubo([(R * (1 + (f0[i] - 1) * q / 8) * cos(2 * pi * i / n), R * (1 + (f0[i] - 1) * q / 8) * sin(2 * pi * i / n), .744 + (z[i] - .745) * R / .585 + .002) for i in range(0, n, 2)], .006, 'legno', True, 5)
    for a, L in ((20, .5), (95, .42), (170, .55), (250, .48), (320, .5)): tubo([(cos(rad(a)) * (.62 + L * i / 6), sin(rad(a)) * (.62 + L * i / 6), .14 * (1 - i / 6) ** 1.5 + .01) for i in range(7)], .10, 'legnoscuro', n=10, rr=lambda u: 1.1 - .85 * u)
    S = [(.12, -.10, .72), (.14, -.12, .95), (.10, -.13, 1.15), (.12, -.14, 1.32)]; q = []
    for a, b in zip(S, S[1:]): q += [Vector(a).lerp(Vector(b), i / 5) for i in range(5)]
    tubo(q + [Vector(S[-1])], .024, 'fogliachiara', n=10, rr=lambda u: 1.3 - .7 * u)
    for (x, y, zz), (rx, ry, rz), L, w, m in [(S[3], (0, -30, 160), .44, .13, 'foglia'), (S[3], (0, -34, -14), .48, .14, 'fogliachiara'), (S[2], (0, -18, 215), .30, .09, 'fogliachiara'), (S[2], (0, -20, 40), .28, .085, 'foglia'), (S[3], (0, -66, -100), .26, .075, 'fogliachiara')]: T(foglia(L, w, m, .42), (x, y, zz), (rx, ry, rz))
    stellina(.12, -.14, 1.78, .07); [stellina(x, y, z_, .025) for x, y, z_ in ((-.3, .1, 1.6), (.5, 0, 1.7), (-.05, .1, 1.95), (.38, -.1, 1.98))]
def o_covone():
    """Promesse, lavoro, speranza: il covone legato con un nastro, le due fedi intrecciate, il pane."""
    r = random.Random(5); Z = .56; G, A = ([], []), ([], []); q5 = 4 if sys.argv[1:2] == ['glb'] else 5   # nel modello da girare chicchi a quattro lati: pesa meno
    def fuso(c, t, w, L, D=G):                                                                   # un chicco: un fuso
        V, F = D; t = t.normalized(); a = t.orthogonal().normalized(); b = t.cross(a); k = len(V); V.append(c - t * L * .5)
        for u, q in ((-.20, 1), (.16, .92)): V.extend(c + t * L * u + (a * cos(2 * pi * h / q5) + b * sin(2 * pi * h / q5)) * w * q for h in range(q5))
        V.append(c + t * L * .5); e = k + 1 + q5; F.extend((k, k + 1 + (h + 1) % q5, k + 1 + h) for h in range(q5)); F.extend((k + 1 + h, k + 1 + (h + 1) % q5, e + (h + 1) % q5, e + h) for h in range(q5)); F.extend((e + q5, e + h, e + (h + 1) % q5) for h in range(q5))
    def resta(c, t, L):
        V, F = A; t = t.normalized(); a = t.orthogonal().normalized(); b = t.cross(a); k = len(V)
        V.extend(c + (a * cos(2 * pi * h / 3) + b * sin(2 * pi * h / 3)) * .0045 for h in range(3)); V.append(c + t * L); F.extend((k + h, k + (h + 1) % 3, k + 3) for h in range(3))
    def spiga(p, t, giu, L=.40, n=9):                                                            # la spiga si piega verso il basso di «giu» gradi
        t = t.normalized(); asse = t.cross(Vector((0, 0, -1))); asse = asse.normalized() if asse.length > .01 else Vector((1, 0, 0)); lato = t.orthogonal().normalized()
        for k in range(n):
            u = k / (n - 1); d = Matrix.Rotation(rad(giu * u), 3, asse) @ t; p = p + d * (L / n); l = Matrix.Rotation(k * pi / 2 + .4, 3, d) @ (lato - d * lato.dot(d)).normalized(); w = .036 * (1 - .42 * u ** 2)
            for s in (-1, 1): e = l * s; fuso(p + e * w * .95, d + e * .34, w, .108); (resta(p + e * w * 1.2 + d * .04, d + e * .30, r.uniform(.17, .26)) if k % 2 == (s > 0) else 0)
        fuso(p + d * .055, d, .022, .09); resta(p + d * .08, d, .20)
    n = 58
    for i in range(n):
        ro = sqrt((i + .5) / n); a = i * 2.39996; cima = 1.22 - .30 * ro ** 2 + r.uniform(-.05, .05); q = []
        for k in range(9):
            z = cima * k / 8; R = ro * (.205 + (.36 * ((Z - z) / Z) ** 1.6 if z < Z else .62 * ((z - Z) / .66) ** 1.35)); g = a + (z - Z) * .75; q.append(Vector((R * cos(g), R * sin(g), z)))
        tubo(q, .0145, 'paglia' if i % 3 else 'grano', n=5); spiga(q[-1], q[-1] - q[-2], 18 + 58 * ro + r.uniform(-8, 8))
    # una spiga e qualche chicco sul piano, accanto al pane
    tubo([(-.22, -.98, .016), (-.47, -.95, .018), (-.66, -.90, .03)], .0125, 'paglia', n=5); spiga(Vector((-.66, -.90, .035)), Vector((-1, .20, .10)), 8)
    for x, y, g in ((-.40, -.74, 20), (-.31, -.80, 95), (-.47, -.70, 150), (-.20, -.86, 60), (-.98, -.70, 10)): fuso(Vector((x, y, .024)), Vector((cos(rad(g)), sin(rad(g)), 0)), .024, .085)
    mesh(*G, 'spiga', True); mesh(*A, 'resta', True)
    # il nastro: la fascia, il nodo, due cappi e due code
    lathe([(.21, Z - .085), (.240, Z - .075), (.246, Z), (.240, Z + .075), (.21, Z + .085)], 'nastro', n=40, chiuso=False)
    def striscia(P, W, m='nastro'):
        v = [(x, y, z + k * w) for (x, y, z), w in zip(P, W) for k in (-1, 1)]; o = mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], m, True); d = o.modifiers.new('s', 'SOLIDIFY'); d.thickness = .012; d.offset = 0; return o
    for s in (-1, 1):
        t = [2 * pi * k / 22 for k in range(23)]
        T(striscia([(s * .20 * (1 - cos(x)), -.09 * sin(x), 0) for x in t], [.034 + .060 * sin(x / 2) for x in t]), (s * .02, -.280, Z + .012), (0, -s * 16, s * 10))
        T(estrudi([(-.026, 0), (.026, 0), (.060, -.42), (.0, -.370), (-.060, -.42)], -.006, .006, 'nastro'), (s * .045, -.290, Z - .02), (-24, -s * 30, 0))
    T(sfera(0, 0, 0, .062, 'nastro', (1, .8, 1.05), n=16), (0, -.282, Z + .008))
    # le due fedi, una dentro l'altra, appese al nodo
    tubo([(0, -.30, Z - .02), (-.03, -.375, Z - .08), (-.06, -.410, Z - .13)], .012, 'nastro', n=6)
    for s in (-1, 1): T(anello(.158, .025, 'oro', 48, 10), (s * .092, -.445, Z - .285), (90 - 12, 0, s * 20))
    # la pagnotta con il taglio a croce
    pan = [sfera(0, 0, .17, .33, 'pane', (1, .92, .62), n=40)]
    for a in (0, 90): pan.append(tubo([(.33 * .80 * sin(u) * cos(rad(a + 25)), .33 * .80 * sin(u) * sin(rad(a + 25)), .17 + .2046 * sqrt(max(0, 1 - (.80 * sin(u)) ** 2)) - .004) for u in [-.95 + 1.9 * k / 12 for k in range(13)]], .021, 'mollica', n=8, rr=lambda u: .25 + .75 * sin(pi * u)))
    T(pan, (-.92, -.36, .012), (0, 0, 8))
O = {'0-1': o_porta, '1-1': o_labirinto, '1-2': o_tenda, '1-3': o_libro, '1-4': o_bilancia, '1-5': o_tavola, '2-1': o_lente, '2-2': o_pietra, '2-3': o_ciotola, '2-4': o_lucerna, '2-5': o_mosaico, '3-1': o_catena, '3-2': o_chiostro, '3-3': o_lume, '3-4': o_cattedrale, '3-5': o_campana, '4-1': o_torchio, '4-2': o_dono, '4-3': o_cannocchiale, '4-4': o_bussola, '4-5': o_fiore, '5-1': o_cosmo, '5-2': o_finestra, '5-3': o_chip, '5-4': o_germoglio, '5-5': o_covone}
for k in '2345': O['0-' + k] = o_porta

tan_v_ = lambda: 18 / 62 * 2 / 3
def scena(idd, camp, scala, vista):
    """la nicchia: basamento di pietra, muro, la luce della vetrata dell'anno che cade di lato"""
    sc = bpy.context.scene; anno = int(idd[0]) or int(idd[2]); S = bpy.data.collections.new('scena'); sc.collection.children.link(S)
    global COLL; ogg = COLL; COLL = S
    lathe([(1.62, -.62), (1.62, -.30), (1.55, -.26), (1.50, -.10), (1.62, -.05), (1.64, -.02), (1.62, 0), (.001, 0)], 'pietra', n=96, chiuso=False)
    mesh([(-9, 2.5, -4), (9, 2.5, -4), (9, 2.5, 8), (-9, 2.5, 8)], [(0, 1, 2, 3)], 'pietrascura'); mesh([(-9, -9, -1.6), (9, -9, -1.6), (9, 2.5, -1.6), (-9, 2.5, -1.6)], [(0, 1, 2, 3)], 'pietrascura')
    COLL = ogg
    # la vetrata fa da filtro al sole
    im = bpy.data.images.load(QUI + f'vetri/anno-{anno}.png', check_existing=True); m = bpy.data.materials.new('filtro'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links
    o = N.new('ShaderNodeOutputMaterial'); t = N.new('ShaderNodeBsdfTransparent'); i = N.new('ShaderNodeTexImage'); i.image = im; i.extension = 'CLIP'; g = N.new('ShaderNodeGamma'); g.inputs[1].default_value = 1.15; u = N.new('ShaderNodeUVMap'); L.new(u.outputs[0], i.inputs[0]); L.new(i.outputs[0], g.inputs[0]); L.new(g.outputs[0], t.inputs[0]); L.new(t.outputs[0], o.inputs[0])
    d = Vector((.92, .78, -.62)).normalized(); c = Vector((.62, 2.5, 1.5)) - d * 9; q = d.to_track_quat('-Z', 'Y'); w, h = 1.75, 1.75 * 2024 / 440; k_ = int(idd[2]) - 1 if idd[0] != '0' else 2; c += q @ Vector((0, (.5 - (54 + 176 + k_ * 331) / 2024) * h, 0))
    me = bpy.data.meshes.new('f'); me.from_pydata([q @ Vector((x * w / 2, y * h / 2, 0)) + c for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
    for k, p in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[k].uv = p
    f = bpy.data.objects.new('f', me); S.objects.link(f); me.materials.append(m); f.visible_camera = f.visible_diffuse = f.visible_glossy = False
    ner = bpy.data.materials.new('schermo'); ner.use_nodes = True; ner.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (0, 0, 0, 1)
    B = 40; me = bpy.data.meshes.new('s'); a = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; b = [(-B, -B), (B, -B), (B, B), (-B, B)]; me.from_pydata([q @ Vector((x, y, 0)) + c for x, y in a + b], [], [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)]); s = bpy.data.objects.new('s', me); S.objects.link(s); me.materials.append(ner); s.visible_camera = s.visible_diffuse = s.visible_glossy = False
    l = bpy.data.lights.new('sole', 'SUN'); l.energy = 21; l.angle = rad(1.0); ob = bpy.data.objects.new('sole', l); S.objects.link(ob); ob.rotation_euler = q.to_euler()
    def area(loc, verso, sx, sy, en, col):
        l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx, sy, en, col; ob = bpy.data.objects.new('a', l); S.objects.link(ob); ob.location = loc; ob.rotation_euler = (Vector(verso) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return ob
    CA = COL_ANNO[anno]; MZ = lambda k: tuple(1 - k + k * x for x in CA)
    # il sole e le lampade non si devono sommare: le lampade stanno davanti allo schermo
    area((-2.6, -3.3, 3.4), (0, 0, .8), 1.5, 1.5, 260, (1, .90, .76)); area((3.4, .4, 2.6), (0, 0, .9), .7, 2.6, 240, MZ(.80)); area((0, -6, 1.0), (0, 0, .8), 5, 2.4, 34, (.70, .78, 1)); area((-2.9, 1.7, 1.8), (.0, .0, 1.0), .5, 2.2, 110, MZ(.55))
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes.get('Background') or sc.world.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.010, .010, .018, 1)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); S.objects.link(co); sc.camera = co; cam.lens = 62; cam.sensor_width = 36; tan_h = 18 / 62; tan_v = tan_h * 2 / 3
    V = {'a': ((-.55, -7.6, 5.6 if idd in ('1-1', '3-1', '4-4') else 2.75), (0, 0, .86)), 'b': ((2.7, -5.6, 1.75), (0, 0, .80)), 'c': ((-2.6, -5.2, 3.9), (0, 0, .62)), 'd': ((.6, -4.9, 1.05), (0, 0, .95)), 'e': ((-3.4, -4.5, 1.5), (.0, 0, .85))}[vista]
    bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(b) for o in ogg.objects for b in o.bound_box]; lo = [min(p[k] for p in P) for k in range(3)]; hi = [max(p[k] for p in P) for k in range(3)]
    W_, H_ = max(1.5, hi[0] - lo[0]), max(1.0, hi[2] - max(0, lo[2])); zc = max(0, lo[2]) + H_ * .47; D_ = max((H_ / 2 + .25) / tan_v / .74, (W_ / 2 + .10) / tan_h / .70); dir_ = (Vector(V[0]) - Vector((0, 0, .8))).normalized(); k_z = {'a': 1, 'b': .80, 'c': .92, 'd': .66, 'e': .74}[vista]
    V = (Vector((0, 0, zc)) + dir_ * D_ * k_z, (0, 0, zc)); co.location = V[0]; co.rotation_euler = (Vector(V[1]) - Vector(V[0])).to_track_quat('-Z', 'Y').to_euler(); cam.dof.use_dof = True; cam.dof.focus_distance = (Vector(V[1]) - Vector(V[0])).length - .25; cam.dof.aperture_fstop = 1.1 if vista != 'a' else 1.6
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1200, 800, scala; cy = sc.cycles; cy.samples = camp; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 6; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .035; cy.sample_clamp_indirect = 5
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sc.view_settings.exposure = .55; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'

if __name__ == '__main__':
    modo, dest, camp, scala = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); os.makedirs(dest, exist_ok=True)
    for idv in sys.argv[5:]:
        idd, vista = (idv.split(':') + ['a'])[:2]; t = time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); MAT_EM.clear(); COLL = bpy.data.collections.new('oggetto'); bpy.context.scene.collection.children.link(COLL)
        O[idd]()
        for c in MAT_EM: MAT[c] = (c, 0, .3, 2.2, 0); _m.pop((c, False), None)
        for o in COLL.objects:
            if o.get('mat') in MAT_EM: o.data.materials[0] = mat(o['mat'])
        if modo in ('glb', 'tutto'):
            for o in COLL.objects: o.data.materials[0] = mat(o['mat'], True)
            bpy.ops.object.select_all(action='SELECT')
            for o in COLL.objects:
                b = o.modifiers.get('b')
                if b: b.segments = 1
            bpy.ops.export_scene.gltf(filepath=f'{dest}/{idd}.glb', export_format='GLB', export_apply=True, use_selection=True, export_yup=True, export_texcoords=False, export_animations=False)
            for o in COLL.objects: o.data.materials[0] = mat(o['mat'])
            for o in COLL.objects:
                b = o.modifiers.get('b')
                if b: b.segments = 2
            print('GLB', idd, os.path.getsize(f'{dest}/{idd}.glb') // 1024, 'KB', len(COLL.objects), 'pezzi', flush=True)
        if modo in ('render', 'tutto', 'nicchia'):
            scena(idd, camp, scala, vista); bpy.context.scene.render.filepath = f'{dest}/{idd}{"" if vista == "a" else vista}{"-n" if modo == "nicchia" else ""}.png'
            if modo == 'nicchia':
                bpy.context.view_layer.update(); c = bpy.context.scene.camera; m = c.matrix_world; fw = m.to_3x3() @ Vector((0, 0, -1))
                json.dump(dict(p=[round(x, 4) for x in c.location], d=[round(x, 4) for x in fw], fov=round(math.degrees(2 * math.atan(tan_v_())), 4)), open(f'{dest}/{idd}-cam.json', 'w'))
                for o in COLL.objects: o.hide_render = True
            bpy.ops.render.render(write_still=True); print('FATTO', modo, idv, round(time.time() - t, 1), 's', flush=True)
