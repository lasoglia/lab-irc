"""Le scene delle lezioni: una natura morta diversa per ogni lezione che non ha un'opera d'arte come copertina.
Uso: LAB_LAVORO=cartella python scene.py <uscita> <campioni> <scala%> <sigla> [<sigla> …]      (prova: 14 40, definitiva: 64 100)
La sigla è il nome del file in assets/copertine (0-1b, 1-1c …). Si guarda da davanti (-y); 5 unità di scena = 1 metro, se la scena non dice altro."""
from arredi import *
import arredi as A, banco as B
S = {}
def scena(sigla, anno, base='tavolo', palco={}, **cam):
    def d(f): S[sigla] = (f, anno, base, palco, cam); return f
    return d
G.MAT.update(porporascura=('#4a1030', 0, .78, 0, .10), rosabianca=('#f7ecdc', 0, .5, 0, .06), avorioseta=('#efe4cc', 0, .42, 0, .1), celestechiaro=('#a9cbe0', 0, .2, .5, 0), oroscuro=('#b9852a', 0, .5, 0, .2), azzurroliquido=('#2f8fc0', 0, .08, 0, 0), ficoverde=('#4d7a3c', 0, .5, 0, .3), ficochiaro=('#78994a', 0, .5, 0, .3), ferrorovente=('#ff5a1a', 0, .6, 6, .3), ardesia=('#4a5568', 0, .6, 0, .3), viola_=('#6b3fb0', 0, .55, 0, .3), pelle_chiara=('#c08a58', 0, .6, 0, .3), olivascura=('#2c2130', 0, .25, 0, .1), olivaverde=('#7c8a3a', 0, .3, 0, .1), vino=('#4a0a1c', 0, .06, 0, 0), nerolucido=('#101117', 0, .12, 0, 0))
def matite(x, y, z=0, k=5.4):
    ph('stationery_supplies', x, y, z, 10, pezzo='pencilcup', k=k); [ph('stationery_supplies', x - .03 + .05 * i, y - .03 * i, z + .06 * k, 40 * i, 0, -78 + 9 * i, pezzo=p, k=k) for i, p in enumerate(('pencil_new_a', 'pencil_new_b', 'pen_fancy'))]

# ================= accoglienza =================
@scena('0-1b', 1, 'tavolo', az=3, el=9, zoom=1.16, fuoco=(0, .2, 1), sfoca=.006)
def _():
    """Il nome e la domanda — i cartellini della catena dei nomi, appesi in fila"""
    f = lambda x: 1.98 - .30 * (1 - ((x) / 1.75) ** 2); corda([(x, .55, f(x)) for x in [-1.75 + .25 * i for i in range(15)]], .020)
    for s in (-1, 1): T(lathe([(.10, 0), (.10, .05), (.035, .09), (.030, 2.05), (.05, 2.08), (.05, 2.13), (.001, 2.16)], 'legno', n=24, chiuso=False), (s * 1.75, .55, 0))
    for i, (n, a) in enumerate((('nome1', -3), ('nome3', 4), ('nome2', -2), ('nome4', 3), ('nome5', -4))):
        x = -1.24 + .62 * i; g = [T(foglio(n, .54, onda=.010, seme=i), (0, 0, -.335), (90, 0, 0)), box(-.012, -.024, -.05, .05, .018, .17, 'legnochiaro', .004), box(-.012, .010, -.05, .05, .018, .17, 'legnochiaro', .004), T(anello(.022, .005, 'acciaio', 16, 6), (-.012, -.005, .035), (0, 90, 0))]; T(g, (x, .53, f(x)), (0, a, 0))
    T(foglio('quaderno', .92, 1.24, .008, (.05, .03)), (-.55, -.50, .055), (0, 0, 8)); T(box(0, 0, 0, .98, 1.30, .045, 'cuoiorosso', .012), (-.55, -.50, 0), (0, 0, 8)); ph('stationery_supplies', .12, -.62, 0, 70, pezzo='pen_blue', k=5.4); matite(1.15, -.15); ph('food_apple_01', .78, -.60, 0, 30, k=4.6)

@scena('0-2b', 2, 'tavolo2', az=-5, el=22)
def _():
    """Di chi mi posso fidare? — una pietra, un messaggio, un post"""
    g = [box(0, 0, 0, 1.34, .26, 1.0, 'pietra', .06), B.pannello('pietra_pilato', 1.24, .90, 0, -.133, .05)]; T(g, (-.55, .62, 0), (-7, 0, 7))
    for i, (x, y, a, q) in enumerate(((-1.05, -.36, 15, '02'), (-.70, -.50, 3, '09'), (-.34, -.46, -10, '14'), (.0, -.60, -23, '06'))): ph('postcard_set_01', x, y, .006 + .010 * i, a, -90, 0, l=.68, pezzo='postcard_' + q)
    g = telefono('tel_fidati', .52, 1.06, 1.3); posa(g, .86, .16, 0, 68, 0, -14); T(T(box(0, 0, 0, .34, .16, .10, 'legno', .02)), (.88, .22, 0), (0, 0, -14)); ph('lambis_shell', .52, -.52, 0, 30, k=3.4)
@scena('0-3b', 3, 'tavolo2', az=-4, el=34, zoom=1.12)
def _():
    """Il mazzo dell'estate — quattro semi: Estate, Attese, Domande, Sfide"""
    for i, k in enumerate((1, 2, 3, 4)):
        a = 27 - 18 * i; T([spesso(foglio(f'gioco{k}', .60, onda=.004, seme=i, ruv=.4), .008)], (.05 - 1.02 * sin(rad(a)), -.92 + 1.02 * cos(rad(a)), .014 + .012 * i), (0, 0, a))
    for i in range(12): T([spesso(foglio('gioco_retro', .60, onda=.003, seme=i, ruv=.4), .008)], (-1.16 + .006 * (i % 3), -.36 + .005 * (i % 4), .012 + .014 * i), (0, 0, 12 + 2.2 * sin(i * 2.1)))
    ph('fishermans_hat', -.72, .92, 0, 20, k=3.6); ph('lambis_shell', 1.12, .42, 0, 200, k=4.6); ph('round_spectacles', 1.10, -.48, 0, 200, k=5.0); R = random.Random(2); [sfera(R.uniform(.55, 1.5), R.uniform(.05, .75), .005, R.uniform(.006, .014), 'sabbia', n=8) for _ in range(120)]
@scena('0-4b', 4, 'tavolo3', az=-5, el=46, zoom=1.06)
def _():
    """Vero, possibile, giusto — la bussola sopra la rosa delle domande"""
    T([spesso(foglio('rosa_venti', 2.0, onda=.012, arriccia=(.05, .10), seme=4), .010)], (0, 0, .02), (0, 0, 6)); ph('seadogs_compass', 1.24, .66, .0, -24, k=8.2, val=2.1); T(penna(1.1), (.72, -.94, .02), (0, 0, 24)); T(calamaio('nerolucido', .12), (-1.26, .40, 0)); candela(-1.10, .92, 0, .50, .11, seme=4)
@scena('0-5b', 5, 'tavolo', az=-6, el=24)
def _():
    """Il cuore inquieto — la pagina di Agostino, e tutto pronto per partire"""
    T(libro_aperto('agostino1', 'agostino2', .82, 1.14, .13, 'cuoiorosso'), (-.10, -.18, 0), (0, 0, 5)); ph('vintage_suitcase', -.42, 1.12, 0, 5, k=3.1, pezzo='suitcase_02')
    T(cuore(.24, 'rubino', .40), (1.06, -.42, .075), (-66, 0, -16)); catenella(curva([(1.02, .0, .11), (1.14, .12, .02), (1.40, .06, .016), (1.52, -.22, .016), (1.40, -.52, .016), (1.18, -.74, .016), (.86, -.80, .016), (.70, -.98, .016)], 14), .012, 'oro'); T(anello(.040, .009, 'oro', 24, 8), (1.01, -.01, .10), (20, 40, 0)); candela(-1.22, .55, 0, .70, .11, seme=3)

# ================= primo anno =================
def colata(ob, x, z0, z1, r, m, seme=1):
    """un rivolo che scende sulla faccia davanti di un oggetto"""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); me = e.to_mesh(); M = ob.matrix_world; b = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); R = random.Random(seme); P = []; n = 34
    for i in range(n + 1):
        z = z0 + (z1 - z0) * i / n; x += R.uniform(-.012, .012); h = b.ray_cast(Vector((x, -6, z)), Vector((0, 1, 0)))
        if h[0]: P.append(h[0] + Vector((0, -.25 * r, 0)))
    return tubo(P, r, m, n=10, rr=lambda u: .7 + .25 * sin(u * 9 + seme) + (.75 * max(0, u - .88) / .12 if u > .88 else 0)) if len(P) > 5 else None
def olio():
    m, N, L, o = nodi('olio'); b = N.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (1, .66, .16, 1); b.inputs['Roughness'].default_value = .02; b.inputs['Transmission Weight'].default_value = .92; b.inputs['IOR'].default_value = 1.4; L.new(b.outputs[0], o.inputs[0]); return m
@scena('1-1c', 1, None, dict(sole=0, muro='cielo_notte'), az=-7, el=8, zoom=1.08, sfoca=.0022)
def _():
    """Segni e simboli — la pietra di Giacobbe, messa in piedi e unta con l'olio (Gen 28,18)"""
    f = onde(.09, .9, 2); terreno(lambda x, y: f(x, y) - .02 * y, 'scavo'); g = roccia_(0, .25, -.12, .62, .42, 1.95, 7); ol = olio()
    for i, (x, a, b, r) in enumerate(((-.24, 1.60, 1.05, .017), (-.14, 1.73, .62, .026), (-.05, 1.79, 1.12, .020), (.05, 1.80, .30, .032), (.13, 1.77, .92, .022), (.22, 1.70, .55, .024), (.30, 1.58, 1.20, .015))): colata(g, x, a, b, r, ol, i + 2)
    T(brocca(.62, 'argilla', fascia='cuoio'), (.98, -.35, .02), (0, 0, 150)); s = cuscinetto(-1.05, -.15, .0); T(tubo([(0, 0, .02 * sin(i)) for i in range(1)] + [(1.9 * u / 12, .02 * sin(u), 0) for u in range(1, 13)], .035, 'corteccia2', n=10), (-1.45, -.62, .06), (0, 0, 8))
    semina([('namaqualand_stones_01', p) for p in ('_a', '_b', '_c', '_d')], 26, lambda r: (r.uniform(-2.6, 2.6), r.uniform(-1.2, 1.6)), 4, 2.2, z=f); lampada(-2.4, -2.6, 2.6, 90, '#ffb066', .5); fascio((1.6, 1.9, 3.6), (0, .2, 1.0), 420, '#9db8ff', .3, 50)
def roccia_(x, y, z, sx, sy, sz, seme=1, m='roccia'):
    """un masso grezzo, più alto che largo"""
    from mathutils import noise
    o = sfera(0, 0, 0, 1, m, (1, 1, 1), 96); R = random.Random(seme); d = [Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.7, 1))).normalized() for _ in range(20)]; lim = [R.uniform(.62, .92) for _ in d]
    for v in o.data.vertices:
        for q, l in zip(d, lim):
            k = v.co.dot(q)
            if k > l: v.co -= q * (k - l) * .92
        v.co *= 1 + .06 * noise.fractal(v.co * 2.3 + Vector((seme, 0, 0)), .9, 2, 5); v.co = Vector((v.co.x * sx, v.co.y * sy, (v.co.z + .8) * sz / 1.7))
    T(o, (x, y, z)); bpy.context.view_layer.update(); return o
def cuscinetto(x, y, z, m='scozzese'):
    """un mantello piegato"""
    g = []
    for k in range(4): g += [T(liscio(box(0, 0, 0, .86 - .03 * k, .58 - .02 * k, .075, m, .034)), (.015 * k, .01 * k, z + .070 * k), (0, 0, 3 * k - 4))]
    return T(g, (x, y, 0), (0, 0, 14))
@scena('1-2b', 1, None, dict(sole=0, muro='cielo_sera'), az=5, el=16, zoom=1.62, su=.16, sfoca=.004)
def _():
    """Gerusalemme, casa di tre fedi — il muro, la cupola con la croce, la cupola d'oro"""
    f = onde(.05, .8, 4); colle = lambda x, y: .62 * (1 / (1 + math.exp(-(y + .42) * 9))) + .20 * max(0, y + .2) + f(x, y) * .5; terreno(colle, 'scavo'); R = random.Random(5)
    # il muro di grandi blocchi, in primo piano
    for j in range(5):
        x = -2.9 - (j % 2) * .2
        while x < 2.9: w = R.uniform(.34, .52); box(x + w / 2, -.78 + .012 * j + R.uniform(-.008, .008), .02 + .125 * j, w - .012, .22, .118, 'travertino' if R.random() < .7 else 'arenaria', .014); x += w
    for x in (-1.6, -.7, .15, .9, 1.75): z = .02 + .125 * R.choice((1, 2, 3)); g = [T(foglia(R.uniform(.05, .09), .022, 'fogliascura', .6), (0, 0, 0), (R.uniform(-60, 60), R.uniform(-60, 60), R.uniform(0, 360))) for _ in range(16)]; T(g, (x, -.90, z))
    # le case
    for _ in range(46):
        x, y = R.uniform(-2.3, 2.3), R.uniform(-.35, 1.5)
        if (abs(x - .72) < .55 and y < .75) or (abs(x + .85) < .52 and y < .8): continue
        w = R.uniform(.20, .34); T(casetta(w, w * .9, R.uniform(.16, .40), R.choice(['intonacochiaro', 'arenaria', 'travertino']), tetto='piatto', luce=R.random() < .35), (x, y, colle(x, y) - .03), (0, 0, R.uniform(-14, 14)))
    # la cupola d'oro sull'ottagono
    g = [box(0, 0, 0, 1.0, 1.0, .06, 'travertino', .01), lathe([(.40, .05), (.40, .30), (.42, .31), (.42, .35), (.36, .355), (.001, .355)], 'celeste', n=8, liscio=False, chiuso=False), lathe([(.405, .055), (.405, .13), (.40, .135)], 'marmo', n=8, liscio=False, chiuso=False), lathe([(.225, .355), (.225, .48), (.235, .49), (.235, .505)], 'celeste', n=48, chiuso=False)]
    g += [lathe([(.232, .505)] + [(.245 * cos(a) * (1 + .05 * sin(2 * a)), .505 + .30 * sin(a)) for a in [pi / 2 * i / 14 for i in range(14)]] + [(.001, .81)], 'oro', n=64, chiuso=False), cil(0, 0, .80, .10, .010, 'oro', n=8), T(anello(.035, .008, 'oro', 24, 6), (0, 0, .92), (90, 0, 0))]
    for k in range(8): a = 45 * k + 22.5; [g.append(T(box(q, 0, .15, .05, .014, .11, 'nero', .004), (0, -.372, 0), (0, 0, 0))) for q in ()]; g += [T(T([estrudi(tondo(q, .15, .026, .06, 8), -.006, .006, 'smaltoblu')], (0, -.372, 0)), rot=(0, 0, a)) for q in (-.09, 0, .09)]
    T(g, (.72, .30, .66), (0, 0, 14), 1.25)
    # la cupola grigia con la croce
    g = [box(0, 0, 0, .80, .85, .34, 'arenaria', .012), box(-.42, -.05, 0, .30, .55, .26, 'arenaria', .012), lathe([(.25, .34), (.25, .46), (.265, .47), (.265, .49)], 'arenaria', n=48, chiuso=False), lathe([(.255, .49)] + [(.255 * cos(a), .49 + .24 * sin(a)) for a in [pi / 2 * i / 14 for i in range(14)]] + [(.001, .73)], 'stagno', n=48, chiuso=False), box(0, 0, .73, .016, .016, .16, 'oro', .002), box(0, 0, .82, .085, .016, .016, 'oro', .002), box(.32, -.28, .30, .20, .20, .36, 'arenaria', .01), lathe([(.001, .84), (.10, .78), (.12, .66)], 'stagno', .32, -.28, 24, chiuso=False)]
    for k in range(10): a = 36 * k; g.append(T(estrudi(tondo(0, .37, .022, .05, 8), -.255, -.245, 'nero'), rot=(0, 0, a)))
    for q in (-.18, .10): g += [T(estrudi(acuto(q, 0, .13, .12, 8), -.435, -.42, 'legnoscuro'), (0, 0, 0)), T(cornice(tondo(q, 0, .095, .13, 12), tondo(q, 0, .070, .13, 12), -.445, -.41, 'travertino', .004), (0, 0, 0))]
    T(g, (-.85, .25, .66), (0, 0, -12), 1.25)
    for x, y, h in ((-1.55, -.2, .62), (-1.42, -.05, .5), (.05, -.25, .55), (1.55, -.15, .66), (1.68, .05, .52), (.18, -.05, .42)): sfera(x, y, .62 + h / 2, .085, 'fogliascura', (1, 1, h / .17), 20)
    fascio((-4, -3.2, 2.4), (.1, .1, .4), 1500, '#ffb066', .25, 55); lampada(2.6, -2.4, 2.4, 60, '#8fa8ff', .6)
@scena('1-2c', 1, 'pietra', az=-7, el=11)
def _():
    """Molti dèi o un Dio che chiama? — gli idoli restano indietro, chi parte prende bastone e lanterna"""
    box(.45, 1.05, 0, 2.5, .55, .42, 'arenaria', .03); ph('bull_head', -.35, 1.0, .42, 14, h=1.05, m='bronzo'); ph('concrete_cat_statue', .45, .95, .42, -160, h=.92, tinta='#d9c7a0'); ph('lion_head', 1.18, 1.0, .42, -14, h=1.02, m='pietra')
    tubo(curva([(-1.35, -.86, .045), (-.55, -.80, .040), (.25, -.86, .046), (.98, -.98, .040)], 8), .040, 'corteccia2', n=12, rr=lambda u: 1.1 - .22 * u + .05 * sin(u * 30)); T(borsa(0, 0, 0, .36, 'cuoio2'), (-.86, -.22, 0), (0, 0, 40)); T(lucerna(.25), (.02, -.36, 0), (0, 0, -22))
    T(ciotola(.20, 'argilla'), (.62, -.46, 0)); [sfera(.62 + dx, -.46 + dy, .10 + dz, .055, 'scorza', (1, 1, 1.35), 12) for dx, dy, dz in ((-.05, 0, 0), (.06, .02, 0), (0, -.06, .01), (.01, .05, .03), (0, 0, .06))]; [T(sandalo(), (1.10 + .25 * i, -.42 - .03 * i, 0), (0, 0, 160 + 8 * i)) for i in (0, 1)]
def sandalo(m='cuoio2', k=1.0):
    """un sandalo: suola sagomata, laccio fra le dita, cinghia attorno alla caviglia"""
    P = [(.098 * k * (1 - .26 * math.exp(-((t - .42) / .20) ** 2)) * s * (1 if t < .82 else sqrt(max(.10, 1 - ((t - .82) / .19) ** 2))) * (1 if t > .14 else sqrt(max(.10, 1 - ((.14 - t) / .15) ** 2))) * (.88 if t < .4 else 1), (-.27 + .54 * t) * k) for s, ts in ((1, [i / 22 for i in range(23)]), (-1, [1 - i / 22 for i in range(23)])) for t in ts]
    g = [T(estrudi(P, 0, .022, 'cuoionero', .004), (0, 0, .022), (-90, 0, 0)), T(estrudi([(x * .97, y * .985) for x, y in P], 0, .014, 'pelle_chiara', .004), (0, 0, .036), (-90, 0, 0))]
    N_ = lambda Q, w=.030: nastro(Q, w, m)
    for s in (-1, 1): g += N_([(.004 * s, .175 * k, .040), (.012 * s, .15 * k, .085), (.055 * s, .07 * k, .100), (.090 * s, .0, .070), (.094 * s, -.035 * k, .036)]); g += N_([(.085 * s, -.05 * k, .036), (.088 * s, -.11 * k, .10), (.072 * s, -.18 * k, .165), (.035 * s, -.235 * k, .185), (0, -.250 * k, .188)], .028)
    g += N_([(-.075 * k, -.155 * k, .150), (-.05, -.09 * k, .195), (0, -.065 * k, .210), (.05, -.09 * k, .195), (.075 * k, -.155 * k, .150)], .026); g.append(T(sfera(0, 0, 0, .020, 'ottone', (1, 1, .5), 12), (.050, -.088 * k, .205))); return g
@scena('1-4b', 1, 'pietra', az=-8, el=17)
def _():
    """Un divieto può custodire un bene? — le due tavole e il germoglio dentro il suo recinto"""
    for x, a in ((-.86, 9), (-.10, 2)):
        P = tondo(0, 0, .37, .82, 24); g = [T(estrudi(P, -.07, .07, 'pietra', .018))]; g += [T(box(0, 0, 0, w, .02, .020, 'pietrascura', .004), (-.27 + w / 2, -.072, .98 - .135 * k)) for k, w in enumerate((.42, .54, .50, .36, .52, .46))]; T(g, (x, .55, 0), (-9, 0, a))
    B.lathe([(.60, 0), (.62, .05), (.55, .12), (.35, .17), (.001, .19)], 'fango', .72, -.05, 48, chiuso=False); semina([('namaqualand_stones_01', p) for p in ('_a', '_c', '_e')], 14, lambda r: (lambda a: (.72 + .60 * cos(a), -.05 + .60 * sin(a)))(r.uniform(0, 6.3)), 3, 1.2)
    n = 13
    for i in range(n): a = 2 * pi * i / n + .24; x, y = .72 + .52 * cos(a), -.05 + .52 * sin(a); P = [(-.040, 0), (.040, 0), (.040, .36), (0, .43), (-.040, .36)]; T(estrudi(P, -.012, .012, 'asse', .005), (x, y, .02), (0, 0, math.degrees(a) + 90))
    for z in (.13, .29): T(anello(.505, .013, 'asse', 60, 6), (.72, -.05, z))
    g = [filo([(0, 0, 0), (.01, 0, .2), (-.02, 0, .42), (.01, 0, .60)], .016, 'fogliachiara', 9)] + [T(foglia(l, l * .32, 'foglia', .35), (0, 0, z), (0, -e, r)) for l, z, e, r in ((.26, .30, 28, 10), (.25, .34, 30, 185), (.22, .46, 36, 100), (.20, .50, 38, 280), (.14, .60, 62, 30), (.13, .60, 60, 200))]; T(g, (.72, -.05, .17)); ph('trowel_01', -.45, -.55, 0, 62, 0, 0, k=2.9)
@scena('1-4c', 1, None, dict(sole=0, muro='cielo_sera'), az=0, el=11, zoom=1.12, su=.02)
def _():
    """Una terra, due popoli — due case uguali e lo stesso ulivo"""
    f = onde(.05, .9, 6); terreno(f, 'scavo')
    for s in (-1, 1): T(casetta(.92, .80, .66, 'intonacochiaro', 'celeste' if s < 0 else 'fogliascura', luce=True), (s * 1.18, .35, -.03), (0, 0, s * 16)); [T(brocca(.24, 'argilla'), (s * (.86 - .22 * i), -.25 - .05 * i, 0), (0, 0, 40 * i)) for i in (0, 1)]
    ulivo(0, .15, -.03, 1.75); semina([('namaqualand_stones_01', p) for p in ('_a', '_b', '_c', '_d', '_e')], 46, lambda r: (r.uniform(-2.6, 2.6), r.uniform(-1.3, 1.6)), 4, 1.3, z=f); semina([('grass_medium_01', p) for p in ('small_a', 'small_b', 'mid_c')], 26, lambda r: (r.uniform(-2.4, 2.4), r.uniform(-1.1, 1.4)), 8, 1.3, z=f, tinta='#e8d08a')
    fascio((-4, -3.4, 2.6), (0, .1, .6), 1400, '#ffb46a', .25, 55); lampada(2.8, -2.2, 2.2, 55, '#94a8ff', .6)
def ulivo(x, y, z, h, seme=3):
    """un ulivo: tronco contorto e chioma argentata"""
    R = random.Random(seme); g = [tubo(curva([(0, 0, -.1), (.05, .01, .12), (-.05, 0, .28), (.02, .02, .45)], 8), .115 * h / 1.7, 'corteccia2', n=14, rr=lambda u: 1.05 - .42 * u + .12 * sin(u * 14))]; rami = []
    for k in range(26):
        a = 2.4 * k + R.uniform(-.2, .2); u = 1 - 1.72 * (k + .5) / 26; q = sqrt(1 - u * u); e = Vector((.60 * q * cos(a), .56 * q * sin(a), 1.02 + .40 * u)) * R.uniform(.90, 1.0); P = curva([(.02, .02, .40), (.10 * cos(a) * q, .10 * sin(a) * q, .58), (e.x * .62, e.y * .62, .60 + (e.z - .60) * .58), tuple(e)], 6); g.append(tubo(P, .036, 'corteccia2', n=8, rr=lambda u: 1.1 - .8 * u)); rami += P[9:]
    G.MAT['olivo'] = ('#74845a', 0, .55, 0, .35); G.MAT['olivo2'] = ('#a4ad8c', 0, .6, 0, .2); g += fronda(rami, 21000, .056, .0085, ('olivo', 'olivo2', 'olivo'), (.082, .078, .066), seme)
    return T(g, (x, y, z), (0, 0, 0), h / 1.46)
@scena('1-5b', 1, 'tavolo', az=-7, el=31, zoom=1.12, su=-.02)
def _():
    """Sono il voto che prendo? — il compito con il 4, e intorno tutto il resto di una persona"""
    T(foglio('voto4', 1.12, arriccia=(.02, .05), onda=.006), (-.05, -.18, .012), (0, 0, 7)); ph('stationery_supplies', .70, -.62, .012, 62, pezzo='pen_red', k=5.4)
    b = T(libro(.86, 1.2, .19, 'cuoioblu'), (-1.02, .55, 0), (0, 0, 12)); b += T(libro(.80, 1.12, .15, 'cuoiorosso'), (-1.0, .53, .19), (0, 0, -6)); ph('food_apple_01', -1.02, .45, quota(b), 20, k=5.6); T(occhiali(), (.80, .34, 0), (0, 0, 205)); matite(1.02, .92)
@scena('1-5c', 1, 'tavolo3', az=-6, el=10)
def _():
    """Perché giudichiamo in fretta? — «l'uomo vede l'apparenza»: tre ritratti senza volto, uno coperto; davanti, il corno dell'olio"""
    T(ritratto('sagoma1', 1.18), (-1.04, .62, 0), (-8, 0, 9)); T(ritratto('sagoma2', 1.18), (.0, .74, 0), (-8, 0, 0)); T(ritratto('sagoma3', 1.18), (1.04, .60, 0), (-8, 0, -9)); drappo(1.15, 1.30, 1.10, .54, 1.52, 'velluto', [ingombro(1.02, .17, 1.18, (1.04, .60, 0), (-8, 0, -9)), ingombro(6, 6, .02, (0, 0, -.02))], -24, seme=4)
    g = [tubo(curva([(0, 0, .10), (.35, -.02, .11), (.66, .02, .17), (.90, .10, .34), (1.0, .14, .55)], 10), .125, 'osso', n=22, rr=lambda u: 1.0 - .78 * u)]; g += [T(anello(.128, .016, 'ottone', 36, 8), (.02, 0, .10), (0, 90, 0)), T(anello(.092, .012, 'ottone', 36, 8), (.42, -.015, .118), (0, 84, 0))]; T(g, (-.72, -.42, .03), (0, 0, -14)); T(sfera(0, 0, 0, .118, olio(), (.25, 1, 1), 24), (-.71, -.42, .13), (0, 0, -14))
@scena('1-5d', 1, 'tavolo2', az=-7, el=20)
def _():
    """Straniero per chi? — Rut: le spighe raccolte dietro i mietitori"""
    ph('wicker_basket_01', -.30, .22, 0, 14, k=5.2); [spighe(-.62 + .16 * i, .20 + .05 * (i % 3), .12 + .03 * (i % 2), 5, 1.25, -58 - 5 * (i % 3), 30 - 14 * i, 10 + i, 14, False, 1.15) for i in range(5)]; spighe(.55, -.52, 0, 9, 1.35, -84, 66, 5, 9, True, 1.15)
    T(brocca(1.0, 'argilla', fascia='cuoio'), (1.12, .42, 0), (0, 0, 160)); T(ciotola(.24, 'argilla'), (.80, -.10, 0)); R = random.Random(3); [sfera(.80 + .14 * sqrt(R.random()) * cos(a), -.10 + .14 * sqrt(R.random()) * sin(a), .10 + .02 * R.random(), .017, 'spiga', (1, .8, 1.5), 8) for a in [R.uniform(0, 6.3) for _ in range(70)]]; [T(sfera(0, 0, 0, .017, 'spiga', (.8, .8, 1.6), 8), (R.uniform(-1.2, 1.2), R.uniform(-.85, -.45), .016), (85, 0, R.uniform(0, 360))) for _ in range(46)]
@scena('1-5e', 1, 'tavolo2', az=-6, el=15)
def _():
    """Chi custodisce…? — il giardino da curare"""
    ph('potted_plant_02', -.92, .62, 0, 30, h=1.55); ph('watering_can_metal_01', .28, .50, 0, -118, k=4.6); ph('potted_plant_01', 1.12, .80, 0, 70, h=1.85); ph('garden_gloves_01', -.28, -.42, 0, 40, k=3.3); ph('trowel_01', .48, -.40, 0, 118, k=3.7); v = ph('planter_pot_clay', 1.02, -.28, 0, 0, h=.52)
    lathe([(.26, .40), (.001, .44)], 'fango', 1.02, -.28, 30, chiuso=False); g = [filo([(0, 0, 0), (.01, 0, .12), (0, 0, .26)], .012, 'fogliachiara', 8)] + [T(foglia(.17, .055, 'foglia', .35), (0, 0, z), (0, -30, r)) for z, r in ((.16, 20), (.18, 200), (.25, 110), (.25, 290))]; T(g, (1.02, -.28, .43)); R = random.Random(2); [sfera(-.95 + R.uniform(-.35, .35), -.62 + R.uniform(-.14, .14), .012, .022, 'scorza', (1, .75, .6), 8) for _ in range(26)]

# ================= secondo anno =================
@scena('2-1b', 2, 'tavolo3', az=-8, el=28)
def _():
    """Gesù sotto il segno dell'aquila — le monete di Roma e di Tiro"""
    T(borsa(0, 0, 0, .62, 'cuoio'), (.55, .55, 0), (0, 0, 20)); mucchio(12, -.25, .0, 0, .20, .52, 'argento', 'ril-aquila', 3, 3); mucchio(7, .66, -.34, 0, .19, .34, 'argento', 'ril-corona', 5, 2)
    o = moneta(.36, 'argento', 'ril-aquila', .055, seme=7); T(o, rot=(0, 0, 8)); posa(o, -.38, -.30, .07, 58, 0, -14); o = moneta(.30, 'oro', 'ril-corona', .045, seme=9); posa(o, .98, -.66, 0, 12, 4, 10)
def borsa(x, y, z, r, m='cuoio', piena=1):
    """una borsa di pelle legata, un po' afflosciata"""
    pr = [(.02, 0), (.55, .01), (.88, .12), (1.0, .34), (.92, .60), (.66, .82), (.36, .96), (.27, 1.04), (.30, 1.12), (.44, 1.24), (.50, 1.30)]; n = 72; v = []
    for k, (q, t) in enumerate(pr):
        for i in range(n): a = 2 * pi * i / n; w = 1 + (.10 * sin(11 * a) + .06 * sin(17 * a + 1)) * max(0, min(1, (t - .45) * 1.7)) + .05 * sin(3 * a + 1) + .03 * sin(5 * a); v.append((r * q * w * cos(a), r * q * w * .9 * sin(a), r * t * (1 + .04 * sin(2 * a) * (k > 1)) * .92))
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(pr) - 1) for i in range(n)] + [tuple(range(n))[::-1]]; o = spesso(liscio(mesh(v, f, m, True)), .02)
    return T([o] + corda([(r * .30 * cos(a), r * .27 * sin(a), r * .95) for a in [2 * pi * i / 12 for i in range(13)]], .020) + corda([(r * .28, -r * .10, r * .95), (r * .55, -r * .5, r * .75), (r * .78, -r * .85, r * .30), (r * .78, -r * 1.05, .02), (r * 1.0, -r * 1.2, .016)], .016) + corda([(r * .22, -r * .2, r * .95), (r * .30, -r * .72, r * .70), (r * .36, -r * .98, r * .25), (r * .20, -r * 1.12, .016), (r * .02, -r * 1.2, .016)], .016), (x, y, z))

@scena('2-1c', 2, 'tavolo', az=-7, el=26)
def _():
    """Lo screenshot non basta — la frase di Tacito sul telefono e il libro da cui viene"""
    T(libro_aperto('tacito1', 'tacito2', .84, 1.16, .15, 'cuoioverde'), (-.36, .18, 0), (0, 0, 7)); posa(telefono('tel_tacito', .46, .95, 1.3), .92, -.30, .06, 24, 0, -13); T(libro(.62, .86, .10, 'cuoiorosso'), (.98, .16, 0), (0, 0, -13)); ph('magnifying_glass_01', -.48, -.30, .20, 32, -84, 0, k=3.6); matite(1.28, .88)
@scena('2-1d', 2, 'tavolo2', az=-6, el=20)
def _():
    """Anche i testi hanno una storia — dal papiro al codice, copiando a mano"""
    T(rotolo(1.55, .085, 'papiro', .92, None, 'papiro_gv'), (-.42, .02, .0), (0, 0, 6)); T(libro_aperto('codice_gv1', 'codice_gv2', .50, .72, .11, 'cuoio2'), (.98, .12, 0), (0, 0, -12))
    v = T([o for o in (brocca(1.0, 'argilla', False, 1.25))], (-.95, .98, 0)); [T(rotolo(.80 + .10 * (i % 3), .050, 'papiro'), (-.95 + .085 * cos(i * 1.6), .98 + .085 * sin(i * 1.6), 1.12 + .03 * (i % 3)), (0, -90 + 6 * cos(i * 1.6), 0)) for i in range(4)]
    T(calamaio('argilla', .12), (.62, -.62, 0)); T(penna(1.05), (.40, -.70, .16), (0, -9, 28)); T(lucerna(.24), (.18, .92, 0), (0, 0, 20))
@scena('2-1e', 2, 'tavolo3', az=-5, el=13, zoom=1.04)
def _():
    """Che anno è? — il calendario conosce il giorno, non l'anno"""
    T(cubetto('dado2'), (-.98, .10, 0), (0, 0, 7)); T(cubetto('dado5'), (-.50, .06, 0), (0, 0, -4)); T(cubetto('dado_dic', .42, .62), (.09, .08, 0), (0, 0, 3)); T(cubetto('dado_anno', .34, 1.10), (-.46, .10, .425), (0, 0, -2)); ph('vintage_pocket_watch', 1.02, -.18, 0, -16, -66, k=9.5); candela(1.12, .66, 0, .95, .12, seme=2); T(libro(.84, 1.2, .16, 'cuoioblu'), (-.35, .92, 0), (0, 0, 92))
def ramoscello(x, y, rz, L=.75, seme=2):
    """un rametto d'abete o di rosmarino, disteso"""
    R = random.Random(seme); P = curva([(-L / 2, 0, .03), (-.1, .03, .05), (L / 2, -.02, .06)], 10); return T([tubo(P, .012, 'scorza', n=7, rr=lambda u: 1.2 - .7 * u)] + fronda(P, 900, .085, .008, ('fogliascura', 'foglia', 'fogliascura'), (.02, .055, .03), seme), (x, y, 0), (0, 0, rz))
@scena('2-2b', 2, 'tavolo2', az=-6, el=17)
def _():
    """Prima dei Vangeli — davanti la lettera di Paolo, dietro i quattro codici che verranno"""
    for i, (t, m, h) in enumerate((('tit_mt', 'cuoio', 1.0), ('tit_mc', 'cuoiorosso', .90), ('tit_lc', 'cuoioverde', 1.04), ('tit_gv', 'cuoioblu', .96))):
        g = libro(.70, h, .16, m, titolo=True) + [T(foglio(t, .50, onda=0, n=2, ruv=.35), (0, .10, .164))]; T(g, (-1.14 + .75 * i, .86 - .03 * (i % 2), .52 * h), (76, 0, (4, -3, 5, -6)[i]))
    T(rotolo(1.30, .085, 'papiro', .78, 'legnoscuro', 'paolo'), (-.22, -.02, 0), (0, 0, 5)); T(sigillo(.10, segno='giglio'), (.62, -.66, .0)); T(penna(.95), (.70, -.50, .02), (0, 0, 38)); T(lucerna(.27), (1.12, .10, 0), (0, 0, 200))
@scena('2-3b', 2, None, dict(sole=0, muro='cielo_lago'), az=-4, el=15, zoom=1.20, su=.16, sfoca=.004)
def _():
    """Beati chi? — il colle sopra il lago, le pietre in cerchio, un posto per tutti"""
    f = onde(.05, .7, 9); colle = lambda x, y: f(x, y) + .10 * math.exp(-((x * .5) ** 2 + (y - .2) ** 2)) - (.55 * max(0, y - 1.05) ** 1.3 if y > 1.05 else 0); terreno(colle, 'prato')
    for k in range(9): a = pi * (.02 + .96 * k / 8) + .02; x, y = 1.22 * cos(a), -.18 + .80 * sin(a); roccia_(x, y, colle(x, y) - .07, .19 + .03 * (k % 3), .15, .24 + .04 * (k % 2), 20 + k)
    ph('wicker_basket_01', .0, .02, colle(0, 0), 8, k=1.7); T([pane(.13, seme=i) for i in (1,)], (-.06, .0, colle(0, 0) + .10)); T(pane(.12, seme=3), (.13, .03, colle(0, 0) + .10)); T(brocca(.34, 'argilla'), (.42, -.12, colle(.42, -.12)), (0, 0, 150))
    d = lambda r: (lambda p: p if (p[0] / 1.1) ** 2 + ((p[1] + .05) / .55) ** 2 > 1 or p[1] < -.2 else None)((r.uniform(-3, 3), r.uniform(-1.5, 1.35)))
    semina([('grass_medium_01', q) for q in ('small_a', 'small_b', 'mid_b', 'mid_c')], 330, d, 3, 1.35, z=colle, tinta='#d8e29a', val=1.7); semina([('flower_gazania', q) for q in ('_a_', '_b_', '_c_', '_d_')] + [('celandine_01', '_a_'), ('dandelion_01', '_a_'), ('dandelion_01', '_b_')], 84, d, 5, 1.7, z=colle, val=1.35); fascio((-4, -3.6, 3.0), (0, .1, .3), 2300, '#ffd9a0', .3, 60); lampada(2.8, -2.4, 2.4, 60, '#a8c4ff', .6)
@scena('2-3e', 2, 'tavolo2', az=-6, el=20)
def _():
    """Mettere in comune — il pane spezzato, la borsa aperta, la brocca e la ciotola"""
    drappo(2.2, 1.5, -.05, -.05, .30, 'lino', [ingombro(6, 6, .04, (0, 0, -.04))], 6, seme=3, piega=.09, passi=34); z = .03
    T(pane_spezzato(.36), (-.52, -.10, z), (0, 0, 20)); T(pane(.34, seme=5), (-.95, .52, z), (0, 0, 40)); T(ciotola(.32, 'argilla'), (.28, .30, z)); R = random.Random(4); [sfera(.28 + .20 * sqrt(q) * cos(a), .30 + .20 * sqrt(q) * sin(a), z + .115 + .02 * R.random(), .040, R.choice(('olivascura', 'olivascura', 'olivaverde')), (1, .85, .9), 14) for q, a in [(R.random(), R.uniform(0, 6.3)) for _ in range(30)]]
    T(brocca(.98, 'argilla', fascia='cuoio'), (1.02, .55, 0), (0, 0, 165)); T(borsa(0, 0, 0, .27, 'cuoio'), (.86, -.32, z), (0, 0, 60)); mucchio(9, .30, -.52, z, .075, .24, 'argento', 'ril-corona', 4, 2); [T(ciotola(.15, 'argilla'), (-.05 + .0 * i, .72, z + .055 * i)) for i in range(3)]
@scena('2-3d', 2, 'tavolo2', az=-7, el=23)
def _():
    """Anche per i pagani? — la lettera mandata ad Antiochia, e il necessario per portarla"""
    T([spesso(foglio('antiochia', 1.16, onda=.016, arriccia=(.05, .16), seme=5), .008)], (-.28, -.12, .03), (0, 0, 8)); T(borsa(0, 0, 0, .46, 'cuoio2'), (.96, .52, 0), (0, 0, 30)); tubo(curva([(-1.40, -.70, .05), (-.55, -.82, .045), (.35, -.86, .05), (1.25, -1.0, .045)], 8), .042, 'corteccia2', n=12, rr=lambda u: 1.1 - .25 * u + .05 * sin(u * 30)); T(lucerna(.26), (-1.10, .36, 0), (0, 0, 210)); T(sigillo(.095, segno='croce'), (.12, -.60, .035)); [T(sandalo(k=1.1), (.72 + .27 * i, -.36 - .05 * i, 0), (0, 0, 152 - 9 * i)) for i in (0, 1)]
@scena('2-4b', 2, 'pietra', az=-7, el=13, zoom=1.02)
def _():
    """Un gesto per dimostrare lealtà — l'ara con l'incenso, la coppa del vino e il certificato su papiro"""
    T(altare(1.05, 1.18), (.42, .48, 0), (0, 0, -9)); braci(16, .42, .48, .99, .20, .05, 3, .62, .05); fumo(.40, .50, 1.22, 1.0, .15, 3, .55); T([spesso(foglio('libello', .56, onda=.012, arriccia=(.05, .03), seme=4), .007)], (-.80, -.16, .03), (0, 0, 9)); T(stilo(.62), (-.42, -.62, .02), (0, 0, 32)); ph('brass_pot_02', 1.20, -.30, 0, 30, k=1.35); B.lathe([(.150, .11), (.001, .11)], 'vino', 1.20, -.30, 40, chiuso=False); T(ciotola(.17, 'ottone'), (-.16, -.42, 0)); R = random.Random(3); [sfera(-.16 + .10 * sqrt(q) * cos(a), -.42 + .10 * sqrt(q) * sin(a), .070 + .02 * R.random(), .017, 'ambra', (1, .8, .9), 8) for q, a in [(R.random(), R.uniform(0, 6.3)) for _ in range(60)]]
@scena('2-4c', 2, 'tavolo3', az=-6, el=25, zoom=1.10, su=.05)
def _():
    """Da esclusi a favoriti — 313: le porte si aprono; 380: una sola fede per legge"""
    drappo(1.7, 1.2, .55, .80, .34, 'porpora', [ingombro(6, 6, .04, (0, 0, -.04))], -14, seme=6, piega=.10, passi=34); T([spesso(foglio('editto313', .86, onda=.012, arriccia=(.10, .02), seme=2), .008)], (-.72, .02, .03), (0, 0, 11)); T([spesso(foglio('editto380', .86, onda=.012, arriccia=(.02, .10), seme=7), .008)], (.42, .10, .05), (0, 0, -7)); T(chiave(1.15, 'ottonevecchio'), (-.42, -.62, .03), (0, 0, 7)); o = moneta(.30, 'oro', 'ril-chirho', .05, seme=3); T(o, rot=(0, 0, 14)); posa(o, 1.12, -.36, .0, 52, 0, -16); mucchio(5, 1.12, -.10, 0, .13, .22, 'oro', 'ril-corona', 6, 2); T(sigillo(.11, segno='croce'), (.44, -.36, .062))
@scena('2-5b', 2, 'tavolo', az=-6, el=24)
def _():
    """Perché scegliere parole precise? — «della stessa sostanza del Padre»: una lettera cambia tutto"""
    T(tavoletta('cera_omo', 1.42, 1.0), (-.20, .02, 0), (0, 0, 6)); T(stilo(.85), (.18, -.34, .055), (0, 0, 31)); T(rotolo(.95, .07), (.98, .60, 0), (0, 0, -22)); T(rotolo(.85, .06), (1.02, .42, 0), (0, 0, -14)); T(rotolo(.86, .06), (1.0, .52, .13), (0, 0, -19)); T(lucerna(.28), (-.92, .84, 0), (0, 0, -20)); T(calamaio('argilla', .11), (1.02, -.36, 0))

# ================= terzo anno =================
@scena('3-3e', 3, 'tavolo3', az=-5, el=16, zoom=1.05)
def _():
    """Una legge ingiusta obbliga? — la corona, la spada che riposa, il decreto con il sigillo"""
    cuscino(.42, .35, 0, 1.05, .92, .30, 'velluto', rz=8); corona(.42, .33, .245, .40)
    ph('antique_estoc', -.05, -.52, .02, 97, 90, k=2.1); T(rotolo(1.0, .075), (-.78, .22, .0), (0, 0, 24)); T(sigillo(.10, segno='giglio'), (-.76, .13, .118), (34, 0, 24)); candela(-1.16, .85, 0, .98, .10, seme=2); candela(-.88, 1.05, 0, .64, .10, seme=5)

@scena('3-1b', 3, 'tavolo3', az=-6, el=13, zoom=1.08)
def _():
    """Un vizio si può dipingere? — le maschere, la tela, i colori di chi le ha portate in corteo"""
    T(cavalletto('tela_maschera', 1.02, .78, 1.72), (.72, .72, 0), (0, 0, -12)); c = [T(box(0, 0, 0, .92, .34, .30, 'legnoscuro', .02), (-.86, .52, 0), (0, 0, 8))]; drappo(1.5, 1.05, -.86, .42, .56, 'vellutoverde', [ingombro(.92, .34, .30, (-.86, .52, 0), (0, 0, 8)), ingombro(6, 6, .02, (0, 0, -.02))], 10, seme=5)
    T(maschera('oro', .9, 'ottone', .74, .56), (-1.12, .46, .34), (-14, 0, 14)); T(maschera('smaltobianco', -.8, 'oro', .74, .56), (-.52, .42, .34), (-14, 0, 2)); T(maschera('ceralacca', -1.1, 'oro', .70, .54, 1.25), (-.10, -.12, .02), (-22, 0, -8)); T(tavolozza(.36), (.86, -.42, 0), (0, 0, 20)); T(pennello(.85, 'legno', 'rosso'), (.10, -.62, .02), (0, 0, 12)); T(pennello(.75, 'legnochiaro', 'blu'), (.22, -.74, .02), (0, 0, 24))
@scena('3-1c', 3, None, dict(sole=0, muro='cielo_sera'), az=-6, el=15, zoom=1.16, su=.02, sfoca=.006)
def _():
    """«Dove sei?» — la cintura di foglie di fico, il giardino, il serpente sul tronco"""
    f = onde(.05, .8, 7); terreno(lambda x, y: f(x, y) + .05 * y, 'prato'); roccia_(-.30, .10, -.14, .98, .50, .52, 31); z = .30; P = curva([(-1.02, -.02, z + .03), (-.72, -.24, z + .05), (-.30, -.32, z + .07), (.12, -.22, z + .05), (.40, .02, z + .03)], 12); corda(P, .016)
    for i, t in enumerate((.04, .20, .36, .52, .68, .84, .97)): p = P[int(t * (len(P) - 1))]; T(fogliafico((.50, .42, .54, .46, .50, .40, .48)[i], ('ficoverde', 'ficoverde', 'ficochiaro')[i * 2 % 3]), (p.x, p.y, p.z + .02 + .010 * (i % 3)), (0, (44, 34, 50, 38, 46, 36, 42)[i], -90 + 9 * (i - 3) + (7, -8, 4, -5, 9, -6, 3)[i]))
    tr = curva([(1.10, .55, -.2), (1.06, .52, .5), (1.18, .56, 1.2), (1.10, .60, 2.0), (1.22, .62, 3.0)], 10); o = tubo(tr, .20, 'corteccia', n=22, rr=lambda u: 1.35 - .5 * u + .06 * sin(u * 40)); o['fuori'] = 1
    H = []
    for i in range(30): t = i / 29; a = -1.2 + 2 * pi * 1.75 * t; q = .27 - .02 * t; H.append((1.09 + q * cos(a) + .06 * t, .55 + q * sin(a), .22 + 1.05 * t))
    H += [(1.02, .20, 1.36), (.86, .04, 1.38), (.72, -.04, 1.33)]; s_ = serpente([(1.62, .02, .06), (1.42, .10, .09)] + H, .050); [B.sfera(.725 + dx, -.04 + dy, 1.365, .010, 'nero', n=8) for dx, dy in ((.02, -.03), (.02, .035))]
    for x, y, a, q, k in ((-1.45, .95, 20, '_b', 2.6), (.30, 1.05, 120, '_c', 2.5), (1.65, .95, 200, '_b', 2.2), (-1.75, .05, 80, '_a', 2.3), (.72, -.55, 40, '_d', 1.9), (-1.15, -.72, 10, '_d', 1.7)): [o.__setitem__('fuori', 1) for o in ph('fern_02', x, y, f(x, y) - .03, a, k=k, pezzo='fern_02' + q)]
    semina([('grass_medium_01', q) for q in ('small_a', 'small_b', 'mid_b', 'mid_c')], 170, lambda r: (r.uniform(-3, 3), r.uniform(-1.4, 1.9)), 5, 1.3, z=lambda x, y: f(x, y) + .05 * y, tinta='#cfe08e', val=1.5); fascio((-3.6, -3.2, 3.2), (0, .1, .5), 1500, '#ffc27a', .3, 55); lampada(2.6, -2.2, 2.4, 60, '#8fb0ff', .6)
@scena('3-3b', 3, 'tavolo', az=-7, el=15, zoom=1.10)
def _():
    """Si può cercare di capire ciò che si crede? — Anselmo: il pittore ha già in mente il quadro, e l'isola più bella che c'è"""
    T(cavalletto('isola', 1.34, 1.0, 2.0), (-.34, .62, 0), (0, 0, 8)); T(tavolozza(.44), (.72, -.34, 0), (0, 0, -16)); v = T(brocca(.52, 'argilla', False, 1.15), (1.20, .50, 0)); [T(pennello(.78 + .05 * i, 'legno' if i % 2 else 'legnochiaro', c), (1.20 + .05 * cos(i * 1.6), .50 + .05 * sin(i * 1.6), .92 + .04 * i), (0, 78 + 5 * (i % 3), 50 * i + 20)) for i, c in enumerate(('rosso', 'blu', 'fogliascura', 'oro'))]; T(pennello(.80, 'legno', 'blu'), (-.12, -.62, .02), (0, 0, 14)); T(libro(.62, .88, .12, 'cuoiorosso'), (-1.12, -.22, 0), (0, 0, 16))
@scena('3-3c', 3, 'tavolo', az=0, el=27)
def _():
    """Si può mettere la fede in discussione? — Abelardo: SIC da una parte, NON dall'altra, e la candela in mezzo"""
    T(libro_aperto('sic1', 'pag_sic', .60, .86, .12, 'cuoioblu'), (-.80, .05, 0), (0, 0, 9)); T(libro_aperto('pag_non', 'sic1', .60, .86, .12, 'cuoiorosso'), (.80, .05, 0), (0, 0, -9)); lathe([(.20, 0), (.21, .02), (.10, .05), (.05, .10), (.06, .16), (.13, .20), (.13, .22), (.001, .22)], 'ottone', .0, .52, 48, chiuso=False); candela(0, .52, .22, .66, .085, seme=3); T(calamaio('nero', .12), (.02, -.20, 0)); T(penna(1.0), (-.46, -.70, .02), (0, 0, 9))
@scena('3-3d', 3, 'pietra', az=-7, el=18)
def _():
    """Una causa spiega tutto? — Tommaso: il fabbro rompe un martello e ne prende un altro"""
    T(ceppo(.46, .52), (-.12, .40, 0)); T(incudine(1.0), (-.12, .40, .522), (0, 0, 14)); posa(ph('cross_pein_hammer', 0, 0, 0, k=3.6), .10, .28, 1.045, 90, 0, -62); q = tubo([(-.62, .22, 1.075), (-.30, .32, 1.070), (-.12, .37, 1.066)], .034, 'ferrorovente', n=4); lampada(-.18, .30, 1.22, 5, '#ff6a1a', .05); tubo([(-1.05, .08, 1.085), (-.62, .22, 1.075)], .034, 'ferrovecchio', n=4)
    m = ph('cross_pein_hammer', 0, 0, 0, k=3.9); r = spezza(m, .44); posa(r[1], .92, -.20, 0, 90, 0, 58); posa(r[0], 1.06, -.62, 0, 90, 0, 98); ph('wooden_bucket_01', 1.12, .62, 0, 40, h=.92); R = random.Random(4); [T(sfera(0, 0, 0, R.uniform(.012, .026), 'ferrovecchio', (1, .7, .5), 7), (R.uniform(-.9, .7), R.uniform(-.75, -.1), .01)) for _ in range(34)]
    g = [T(estrudi([(.20 * cos(a) * k_, .23 * sin(a) * k_) for k_, A in ((1, range(-60, 241, 15)), (.70, range(240, -61, -15))) for a in [rad(b) for b in A]], 0, .035, 'ferrovecchio', .006), (-.86, -.42, .036), (-90, 0, 24))]
def spezza(obs, t):
    """rompe un pezzo lungo z a una frazione t dell'altezza: restituisce (sotto, sopra)"""
    from mathutils import noise
    bpy.context.view_layer.update(); v = B._verts(obs); z = float(v[:, 2].min() + t * (v[:, 2].max() - v[:, 2].min())); out = []
    for su in (0, 1):
        g = []
        for o in obs:
            c = o.copy(); c.data = o.data.copy(); G.COLL.objects.link(c); c.data.transform(c.matrix_world); c.matrix_world = Matrix(); bm = bmesh.new(); bm.from_mesh(c.data); r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(.25, .1, 1 if su else 1), clear_inner=bool(su), clear_outer=not su); ed = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]; f = bmesh.ops.edgeloop_fill(bm, edges=ed)['faces']; bmesh.ops.triangulate(bm, faces=f)
            for w in {w for q in ed if q.is_valid for w in q.verts}: w.co.z += .11 * noise.noise(w.co * 19)
            c.data.materials.append(mat('legnochiaro')); bm.to_mesh(c.data); bm.free(); g.append(c)
        out.append(g)
    for o in obs: bpy.data.objects.remove(o)
    return out
@scena('3-4c', 3, 'tavolo3', az=-5, el=34, zoom=1.02)
def _():
    """Il Duecento in una mappa — le città, le cattedrali, le strade dei frati"""
    W, H = 2.5, 2.5 * 1150 / 1700; T([spesso(foglio('mappa1200', W, onda=.006, seme=6), .010)], (0, 0, .015), (0, 0, 3))
    for x, y, t, k in ((420, 292, 2, .52), (760, 212, 2, .50), (800, 432, 2, .46), (956, 822, 1, .44), (1480, 632, 2, .50)): u, v = (x / 1700 - .5) * W, (.5 - y / 1150) * H; a = rad(3); T(chiesina(k, 'intonacochiaro', 'tegole' if t == 1 else 'ardesia', t), (u * cos(a) - v * sin(a), u * sin(a) + v * cos(a) - .02, .03), (0, 0, 3), .92)
    T(penna(1.0), (.78, -.66, .02), (0, 0, 34)); T(calamaio('argilla', .12), (1.42, .42, 0)); candela(-1.46, .62, 0, .60, .10, seme=5)
@scena('3-4d', 3, None, dict(sole=0, muro='cielo_notte'), az=-5, el=13, zoom=1.08, sfoca=.0022)
def _():
    """Damietta, 1219 — due cuscini sullo stesso tappeto, la lampada accesa, le tende nella notte"""
    f = onde(.05, .7, 12); terreno(lambda x, y: f(x, y) - .03, 'sabbia'); T(tenda(1.35, 1.1, 1.45, 'damasco', 'rosso'), (.98, 1.15, .0), (0, 0, -8)); T(tenda(1.0, .85, 1.05, 'lino', 'iuta'), (-1.25, 1.35, .0), (0, 0, 12)); T(stuoia('tappeto', 2.1, 1.12), (0, -.12, .05), (0, 0, 2)); cuscino(.64, .0, .07, .66, .60, .22, 'damascorosso', rz=-14); cuscino(-.66, -.02, .07, .62, .56, .20, 'iuta', 'legno', 12); T(lucerna(.24, 'ottone', luce=3), (.02, .06, .07), (0, 0, 200)); [T(ciotola(.085, 'ottone', alta=.8), (x, y, .07)) for x, y in ((-.24, -.34), (.26, -.30))]; ph('brass_pot_01', -.02, -.42, .07, 10, k=.86); fascio((-2.8, -3.2, 2.6), (0, 0, .3), 420, '#ffc07a', .4, 60); lampada(.98, .95, .55, 26, '#ffae5a', .1); lampada(-1.25, 1.2, .40, 14, '#ffae5a', .1); lampada(2.6, -2, 3, 50, '#8fa8ff', .6)
@scena('3-5b', 3, 'tavolo', dict(sole=.35), az=-6, el=36, zoom=1.06, su=.03)
def _():
    """Un profilo basta a dire chi sei? — «mi hai tessuto»: il profilo sul telefono, la persona ricamata a mano"""
    drappo(2.0, 1.75, -.30, .02, .20, 'lino', [ingombro(6, 6, .04, (0, 0, -.04))], 5, seme=8, piega=.05, passi=30); T([foglio('ricamo', 1.55, onda=0, seme=3)], (-.30, .02, .082), (0, 0, 5)); T([anello(.70, .032, 'legnochiaro', 96, 12), T(anello(.735, .024, 'legno', 96, 10), (0, 0, -.004)), T(box(0, .78, -.02, .09, .10, .05, 'ottone', .01))], (-.30, .02, .088), (0, 0, 5)); T(posa(telefono('tel_profilo', .50, 1.02, 1.3), 0, 0, 0, 0), (1.05, -.16, .01), (0, 0, -9)); [T(rocchetto(m), (x, y, 0), (0, 0, 20)) for m, x, y in (('viola_', .82, .74), ('oro', 1.12, .80), ('rosso', 1.40, .68))]
    g = tubo([(0, 0, 0), (.36, 0, 0)], .008, 'acciaio', n=8, rr=lambda u: 1.0 - .7 * u); T(g, (.02, -.22, .100), (0, 0, 28)); filo([(.02, -.22, .100), (-.10, -.36, .098), (-.22, -.30, .098), (-.30, -.24, .096), (-.36, -.22, .080)], .006, 'viola_', 6)
@scena('3-5c', 3, 'tavolo2', az=-6, el=27)
def _():
    """Devo essere perfetto per iniziare? — «non so parlare, sono giovane»: Geremia, e il ramo di mandorlo che fiorisce per primo"""
    T(disteso('geremia', 1.42, .68), (-.18, .02, 0), (0, 0, 5)); ramo([(-1.10, -.52, .06), (-.55, -.62, .10), (.15, -.58, .12), (.85, -.40, .10)], .024, 'scorza', 'fiorerosa', None, 4, 26, 6); T(lucerna(.27), (.98, .62, 0), (0, 0, 205)); T(brocca(.66, 'argilla'), (-1.18, .72, 0), (0, 0, 20))
@scena('3-5d', 3, 'tavolo3', az=-7, el=20)
def _():
    """«Se ne andò, triste» — il forziere pieno, il calice, e i sandali che non partono"""
    T(forziere(1.75), (-.12, .42, 0), (0, 0, 9)); ph('brass_goblets', 1.10, .28, 0, 20, k=3.0, pezzo='goblet_01'); mucchio(11, .58, -.52, 0, .066, .26, 'oro', 'ril-corona', 5, 3); [T(sandalo(k=1.1), (-.96 + .27 * i, -.56 - .02 * i, 0), (0, 0, 172 + 6 * i)) for i in (0, 1)]

# ================= quarto anno =================
@scena('4-1b', 4, 'tavolo2', az=-6, el=20)
def _():
    """Riformare una Chiesa: le indulgenze — la lettera con il posto vuoto per il nome, e la cassa per le offerte"""
    c = ph('wooden_crate_01', .52, .52, 0, -10, l=1.45); z = quota(c); T([box(0, 0, 0, .40, .13, .014, 'ottonevecchio', .004), box(0, 0, .0145, .26, .030, .002, 'nero', 0)], (.50, .44, z), (0, 0, -10)); posa(moneta(.085, 'argento', 'ril-corona', seme=4), .50, .44, z - .045, 90, 0, -10)
    T([spesso(foglio('indulgenza', 1.18, onda=.012, arriccia=(.10, .03), seme=2), .008)], (-.58, -.22, .03), (0, 0, 9)); [(T(sigillo(.10, segno=q), (x, -.88, .0)), nastro([(x - .02, -.64, .035), (x + .01, -.74, .025), (x, -.84, .030)], .045, 'nastro')) for x, q in ((-.50, 'croce'), (-.22, 'giglio'))]; mucchio(12, .48, -.46, 0, .085, .28, 'argento', 'ril-corona', 5, 3); mucchio(5, .90, -.30, 0, .075, .16, 'oro', 'ril-corona', 8, 2); candela(-1.18, .62, 0, .80, .11, seme=4); T(penna(.95), (-1.05, .30, .02), (0, 0, 12))
@scena('4-2b', 4, None, dict(sole=0, muro='cielo_alba'), az=-5, el=17, zoom=.60, su=.12, sfoca=.006)
def _():
    """Essere accolti prima di riuscire — il nido, che c'era già"""
    P = curva([(-2.6, .15, -.10), (-1.3, .05, .22), (-.25, .02, .42), (.9, .10, .58), (2.6, .25, 1.10)], 12); tubo(P, .13, 'corteccia', n=18, rr=lambda u: 1.25 - .65 * u + .06 * sin(u * 60))
    Q = [curva(q, 10) for q in ([(-.35, .02, .40), (-.10, .42, .70), (.35, .80, 1.25), (.55, .95, 1.9)], [(.55, .06, .54), (.60, -.28, .72), (.95, -.50, 1.02), (1.35, -.62, 1.20)], [(-1.2, .06, .24), (-1.35, -.20, .46), (-1.70, -.30, .85)])]
    for q, r in zip(Q, (.075, .055, .045)): tubo(q, r, 'corteccia', n=12, rr=lambda u: 1.1 - .75 * u)
    R = random.Random(6); rm = [p for q in Q for p in q[8:]] + P[34:] + P[:8]; g = []
    for i in range(190): c = R.choice(rm); l = R.uniform(.13, .25); o = T(foglia(l, l * .25, R.choice(('foglia', 'ficoverde', 'fogliascura', 'ficochiaro')), R.uniform(.1, .5), 9), c + Vector((R.uniform(-.03, .03), R.uniform(-.03, .03), 0)), (R.uniform(-50, 50), R.uniform(-70, 25), R.uniform(0, 360))); o['fuori'] = 1
    T(nido(.52, 4, 3), (.02, -.02, .52), (0, 0, 20), 1.0); [T(foglia(.16, .035, 'neve', .5, 7), (x, y, z), (R.uniform(-20, 20), -30, a)) for x, y, z, a in ((-.38, -.30, .80, 140), (.42, -.18, .84, 20))]
    for o in G.COLL.objects:
        if (o.matrix_world @ Vector(o.bound_box[0])).x < -2.3 or o.get('mat') == 'corteccia': o['fuori'] = 1
    fascio((-3.6, -3.0, 3.4), (0, 0, .7), 1500, '#ffd9a0', .3, 45); lampada(2.6, -2.2, 2.0, 70, '#a8c4ff', .6); T(list(G.COLL.objects), (0, 0, 1.35))
@scena('4-4b', 4, 'tavolo', az=-6, el=30)
def _():
    """Oggetto, intenzione, circostanze — la busta di Nora, quaranta euro e tre domande da farle"""
    T(bustaperta(1.18, .78, 'cartapacco', 'quaranta'), (-.42, .12, 0), (0, 0, 8)); cartellino('tag_cosa', .80, .50, 0, -7, .86); cartellino('tag_perche', .92, .08, 0, 3, .86); cartellino('tag_quando', .80, -.38, 0, -5, .86); ph('magnifying_glass_01', -.86, -.56, .03, 52, -86, 0, k=3.4); [posa(moneta(r, m, None, seme=i), x, y, 0) for i, (x, y, r, m) in enumerate(((.10, -.62, .085, 'ottone'), (.30, -.70, .080, 'argento'), (.21, -.52, .070, 'rame')))]; T(calamaio('nerolucido', .11), (-1.22, .30, 0))
@scena('4-4c', 4, 'tavolo', az=-6, el=15)
def _():
    """Che cos'è la bioetica? — la scienza che sa fare, e il foglio che chiede il permesso"""
    ph('vintage_microscope', -.74, .50, 0, 150, h=1.62); T(dna(1.42, .20, 1.5), (.78, .56, 0), (0, 0, 20)); T([spesso(foglio('consenso', .82, onda=.008, arriccia=(.02, .05), seme=2), .007)], (.12, -.34, .02), (0, 0, -8)); ph('stationery_supplies', .72, -.58, 0, 62, pezzo='pen_blue', k=5.4)
@scena('4-4d', 4, 'tavolo3', az=-6, el=15)
def _():
    """La coscienza è un'opinione? — Newman: «alla coscienza prima, e al papa poi»"""
    ph('brass_goblets', .34, .02, 0, 10, k=3.5, pezzo='goblet_02'); ph('brass_goblets', .92, .10, 0, 60, k=3.5, pezzo='goblet_03'); T([spesso(foglio('newman', .92, onda=.010, arriccia=(.08, .02), seme=4), .007)], (-.48, -.22, .03), (0, 0, 9)); candelabro(-.98, .70); T(libro(.80, 1.12, .16, 'cuoioverde'), (.78, .92, 0), (0, 0, 84)); T(libro(.74, 1.02, .14, 'cuoiorosso'), (.75, .90, .16), (0, 0, 96)); T(calamaio('nerolucido', .12), (1.12, -.40, 0)); T(penna(1.0), (.24, -.62, .02), (0, 0, 14))
def candelabro(x, y, h=1.05, seme=3):
    g = [lathe([(a, b * h) for a, b in ((.20, 0), (.21, .02), (.15, .05), (.05, .09), (.035, .16), (.06, .22), (.035, .28), (.028, .55), (.05, .60), (.03, .64), (.035, .70), (.13, .74), (.135, .77), (.07, .775), (.06, .80), (.001, .80))], 'ottone', x, y, 48, chiuso=False)]; return g + candela(x, y, .775 * h, .55, .062, seme=seme)
@scena('4-4e', 4, 'tavolo3', az=-7, el=12, zoom=1.05)
def _():
    """Sono un corpo o possiedo un corpo? — il manichino con un cuore fra le mani"""
    T(manichino(1.72), (-.36, .22, 0), (0, 0, 14)); q = rad(14); T(cuore(.17, 'rubino', .42), (-.36 + .27 * sin(q) * 1, .22 - .27 * cos(q) * 1.0, .90), (0, 0, 14)); T(stetoscopio(), (.62, -.42, 0), (0, 0, -22), .92); ph('medical_box', .98, .72, 0, -12, k=1.75, via=()); T(libro(.72, 1.0, .14, 'cuoioblu'), (-1.12, .62, 0), (0, 0, 20)); ph('food_apple_01', -1.12, .60, .14, 20, k=3.6)
@scena('4-5b', 4, 'tavolo', az=-6, el=21)
def _():
    """L'amore si può comprare? — «mettimi come sigillo sul tuo cuore»: l'anello, la cera, la fiamma; la borsa resta chiusa"""
    T(busta(1.12, .74, 'avorio', True, 'croce'), (-.36, -.16, 0), (0, 0, 9)); T(anellosigillo(.17), (.52, -.42, .185), (0, 24, 34)); candela(.40, .52, 0, .72, .11, seme=6); candela(-.98, .66, 0, .46, .10, seme=9); T(borsa(0, 0, 0, .42, 'cuoio'), (1.12, .52, 0), (0, 0, 50)); catenella(curva([(.52, -.42, .03), (.86, -.34, .016), (1.12, -.50, .016), (.98, -.72, .016), (.62, -.76, .016)], 14), .013, 'oro')
@scena('4-5d', 4, None, dict(sole=0, muro='cielo_lago'), az=-6, el=21, zoom=1.30, su=.10, destra=.13, sfoca=.004)
def _():
    """Eros, philia, agape — la riva all'alba, il fuoco di brace, il pesce e il pane: «mi ami?»"""
    f = onde(.05, .8, 14); riva = lambda x, y: f(x, y) - (.30 * max(0, y - 1.15) ** 1.2 if y > 1.15 else 0); terreno(riva, 'sabbia'); R = random.Random(4); o_ = braci(34, -.05, -.05, .02, .34, .12, 6, .55, .060)
    for k in range(11): a = 2 * pi * k / 11; x, y = -.05 + .50 * cos(a), -.05 + .44 * sin(a); roccia_(x, y, riva(x, y) - .03, .115 + .02 * (k % 3), .10, .15 + .03 * (k % 2), 40 + k)
    for s in (-1, 1): tubo([(-.72, -.05 + s * .12, .235), (.62, -.05 + s * .12, .235)], .016, 'corteccia2', n=8)
    T(pesce(.66), (-.42, .06, .255), (0, 0, -3)); T(pesce(.60), (-.34, -.15, .255), (0, 0, 4)); drappo(.95, .70, 1.02, -.10, .22, 'lino', [ingombro(6, 6, .06, (0, 0, -.045))], 14, seme=4, piega=.05, passi=28); T(pane(.23, seme=3), (.90, -.06, .06)); T(pane(.21, seme=6), (1.24, -.14, .06), (0, 0, 50)); T(barca(2.1), (-1.05, 1.22, riva(-1.05, 1.22) - .08), (4, 3, 14)); ph('wicker_basket_02', 1.28, .72, riva(1.28, .72), 30, k=1.5)
    semina([('namaqualand_stones_01', p) for p in ('_a', '_b', '_c', '_d', '_e')], 40, lambda r: (r.uniform(-2.4, 2.4), r.uniform(-1.3, 1.3)), 7, 1.0, z=riva); fascio((-3.8, -3.4, 2.6), (0, 0, .2), 1300, '#ffd09a', .3, 55); lampada(2.8, -2.2, 2.4, 60, '#a8c4ff', .6)
@scena('4-5e', 4, 'tavolo3', az=-6, el=17)
def _():
    """Che cosa rimane quando passa l'entusiasmo? — il bronzo tace, restano tre fiamme, e la più grande"""
    T(cembalo(.62), (-.80, .34, .0), (0, 0, 40)); T(cembalo(.62), (-.62, -.12, .205), (0, 21, -64)); [candela(x, y, 0, h, r, seme=i, s=s) for i, (x, y, h, r, s) in enumerate(((.42, .42, .72, .10, .9), (.80, .56, 1.12, .125, 1.25), (1.18, .40, .72, .10, .9)))]
    R = random.Random(3)
    for i, (m, x, y, a) in enumerate((('rosso', .62, -.40, 20), ('oro', 1.05, -.52, 70), ('blu', .28, -.66, 130))): T(nastro([(-.34 + .055 * t, .055 * sin(t * 1.5), .035 + .030 * cos(t * 1.5)) for t in range(14)], .035, m, (0, 1, .15)), (x, y, .01), (0, 0, a))
    [T(box(0, 0, 0, .035, .035, .002, R.choice(('rosso', 'oro', 'blu', 'fogliachiara', 'petalo2')), 0), (R.uniform(-1.3, 1.5), R.uniform(-.85, .2), .002), (0, 0, R.uniform(0, 90))) for _ in range(46)]

@scena('4-5c', 4, 'tavolo2', az=-5, el=11, zoom=1.05)
def _():
    """Perché la volpe chiede di essere addomesticata? — la rosa sotto la campana, il grano, il tempo"""
    lathe([(.56, 0), (.58, .03), (.56, .08), (.50, .10), (.50, .13), (.001, .13)], 'mogano', n=72, chiuso=False)
    lathe([(.46, .13), (.462, .95), (.44, 1.20), (.36, 1.42), (.22, 1.56), (.08, 1.61), (.045, 1.62), (.04, 1.66), (.075, 1.70), (.08, 1.75), (.05, 1.80), (.001, 1.81)], vetrofine('campana', bordo=.55, ruv=.16), n=80, chiuso=False)
    rosa(0, 0, .13, 1.12, testa=.33); [T(petalo(.17, .075, 'rosa', .3), (x, y, .15), (-80, 0, a)) for x, y, a in ((.2, -.18, 30), (-.22, -.12, 160), (.05, -.30, 80))]
    spighe(-1.0, .02, 0, 15, 1.45, -76, 24, 2, 13, True, 1.2); ph('vintage_pocket_watch', .84, -.46, 0, -20, -62, k=8.5); ph('book_encyclopedia_set_01', 1.08, .50, 0, 24, 0, 90, pezzo=['book01'], k=5); ph('book_encyclopedia_set_01', 1.03, .50, .19, 8, 0, 90, pezzo=['book13'], k=5)

# ================= quinto anno =================
@scena('5-1b', 5, 'tavolo', az=-6, el=24)
def _():
    """Creazione e primo istante — la prima pagina della Genesi, e accanto il foglio di chi riavvolge il film: da un punto, l'universo"""
    T(libro_aperto('genesi1', 'genesi2', .80, 1.12, .15, 'cuoiorosso'), (-.62, -.02, 0), (0, 0, 7)); T(foglio('espansione', .98, onda=.006, arriccia=(.02, .05)), (.80, -.12, .010), (0, 0, -8)); ph('stationery_supplies', 1.40, -.36, .012, 70, pezzo='pen_blue', k=5.4); R = random.Random(7); c = Vector((.86, .30, .03)); L_ = [luminoso(k, f) for k, f in (('#fff2d0', 26), ('#ffc27a', 15), ('#9fc4ff', 14), ('#ff8a5a', 10))]
    sfera(*c, .030, L_[0], n=20); lampada(c.x, c.y, .22, 5, '#ffd9a0', .05); lampada(c.x, c.y, .80, 6, '#ffd9a0', .2)
    for i in range(900):      # un cono di stelle che si apre salendo: fitte e chiare in basso, rade e azzurre in alto
        t = R.random() ** .80; a, q = R.uniform(0, 2 * pi), sqrt(R.random()) * (.012 + .56 * t ** .80); sfera(c.x + q * cos(a), c.y + q * sin(a), c.z + .02 + 1.10 * t, R.uniform(.0018, .0036) * (1 + 1.1 * t * R.random() ** 3), L_[0 if t < .30 else R.choice((0, 1, 1, 3) if t < .6 else (0, 1, 2, 2, 2))], n=6)
    candela(-1.42, .70, 0, .62, .10, seme=3)
@scena('5-3b', 5, 'tavolo3', az=-7, el=17)
def _():
    """Se sembra vero, chi controlla? — la frase sullo schermo, e la scheda con le domande da farle"""
    T(portatile('citazione', 1.62, 1.10, 106, 1.15), (-.28, .32, 0), (0, 0, 9)); T([spesso(foglio('scheda', .80, onda=.006, arriccia=(.02, .05), seme=3), .008)], (.92, -.26, .02), (0, 0, -9)); ph('magnifying_glass_01', .12, -.62, .03, 68, -86, 0, k=3.4); T(libro(.70, .98, .16, 'cuoioverde'), (1.18, .56, 0), (0, 0, 78)); T(libro(.66, .92, .13, 'cuoiorosso'), (1.16, .56, .16), (0, 0, 94)); matite(-1.32, .62)
@scena('5-3c', 5, 'tavolo', az=-6, el=27, zoom=1.06, su=.05)
def _():
    """Chi risponde dell'esclusione di una persona? — 70 meno 20 fa 50: cinque dentro la riga, uno fuori"""
    ph('clipboard', -.72, .16, 0, 8, k=4.6); T([spesso(foglio('conto', .84, onda=.004, seme=2), .006)], (-.74, .06, .062), (0, 0, 8)); ph('stationery_supplies', -.10, -.62, 0, 58, pezzo='pen_red', k=5.4); corda([(.42, .98, .012), (.40, .4, .012), (.62, -.12, .012), (1.02, -.34, .012), (1.62, -.30, .012)], .014, 'nastro')
    for x, y, h, m in ((.74, .66, .52, 'legnochiaro'), (1.06, .82, .56, 'legnochiaro'), (.92, .30, .50, 'legnochiaro'), (1.28, .46, .54, 'legnochiaro'), (1.44, .10, .50, 'legnochiaro')): T(pedina(h, m), (x, y, 0))
    T(pedina(.54, 'rosso'), (.62, -.60, 0))
@scena('5-4b', 5, None, dict(sole=0, muro='cielo_tempesta'), az=-6, el=17, zoom=1.10, sfoca=.005)
def _():
    """Giobbe: perché soffre chi non ha colpa? — la cenere, il coccio, il ramo che non ha foglie"""
    f = onde(.05, .9, 16); suolo = lambda x, y: f(x, y) + .20 * math.exp(-((x + .1) ** 2 * 1.1 + (y - .25) ** 2 * 2.2)); terreno(suolo, 'cenerevera'); a, b = cocci(1.15, 'coccio', 4, 1.15); T(a, (-.52, .32, suolo(-.52, .32) - .04), (8, -7, 20)); R = random.Random(5); posti = [(.10, -.30), (.42, .06), (.78, -.38), (-.98, -.42), (.36, -.62), (-.40, -.62), (1.10, .10), (-1.22, .0), (.86, .52), (-.02, -.74), (.62, -.86)]
    for o, (x, y) in zip(sorted(b, key=lambda o: -len(o.data.vertices)), posti): posa([o], x, y, suolo(x, y) - .02, R.uniform(-28, 28) + 90 * R.choice((1, -1)), R.uniform(-20, 20), R.uniform(0, 360))
    for o in b: 
        if o.matrix_world == Matrix(): o.hide_render = True; o['fuori'] = 1
    ph('dry_branches_medium_01', .70, .62, suolo(.7, .6) - .06, 78, 0, 14, k=1.75, pezzo='_b'); ph('dry_branches_medium_01', -1.05, .66, suolo(-1.05, .66) - .05, 210, 8, 0, k=1.6, pezzo='_c')
    for _ in range(70): x, y = R.uniform(-1.8, 1.8), R.uniform(-1.1, 1.3); o = sfera(0, 0, 0, R.uniform(.012, .040), 'carbone', (1.3, .8, .7), 7); T(o, (x, y, suolo(x, y) + .008), (R.uniform(0, 90), 0, R.uniform(0, 360))); o['fuori'] = 1
    fumo(.15, .45, .22, 1.5, .20, 4, .35); fascio((-2.2, -2.0, 4.6), (-.1, .1, .3), 1500, '#ffd9a8', .22, 32); lampada(2.8, -2.4, 2.2, 70, '#8fa4d8', .7); lampada(-2.8, 1.6, 1.4, 40, '#ff9a5a', .5)
@scena('5-4d', 5, None, dict(sole=0, muro='cielo_tempesta'), az=-9, el=7, zoom=1.12, su=.02, sfoca=.005)
def _():
    """«Dio mio, perché mi hai abbandonato?» — la croce sulla roccia, la corona di spine, il mantello"""
    f = onde(.06, .9, 18); suolo = lambda x, y: f(x, y) + .42 * math.exp(-((x - .1) ** 2 * .9 + (y - .5) ** 2 * 1.4)); terreno(suolo, 'pietrascura'); z = suolo(.1, .5); T(croce(1.95, 1.18, .125, 'asse'), (.10, .50, z - .06), (0, 0, 4)); T(box(0, 0, 0, .36, .022, .135, 'legno', .004), (.10, .425, z + 1.62), (0, 0, 4)); T(B.pannello('titulus', .34, .125), (.10, .412, z + 1.625), (0, 0, 4))
    for i, (x, y, a, b_, h) in enumerate(((-.30, .40, .30, .26, .34), (.46, .36, .34, .28, .30), (.12, .20, .26, .20, .20), (-.75, .62, .36, .30, .30), (.95, .66, .40, .30, .32), (.0, .86, .42, .24, .36))): roccia_(x, y, suolo(x, y) - .14, a, b_, h * 1.3, 60 + i, 'pietrascura')
    T(spine(.24), (-.62, -.34, suolo(-.62, -.34) + .01), (6, -4, 0)); drappo(1.15, .80, .62, -.22, .75, 'porporascura', [ingombro(.50, .36, .30, (.62, -.12, suolo(.62, -.12) - .14), (0, 0, 10)), ingombro(6, 6, .04, (0, 0, suolo(.6, -.5) - .05))], 14, seme=7, piega=.09, passi=34); semina([('namaqualand_stones_01', p) for p in ('_a', '_b', '_c', '_d', '_e')], 60, lambda r: (r.uniform(-2.6, 2.6), r.uniform(-1.3, 1.6)), 6, 1.2, z=suolo)
    fascio((-2.6, -2.6, 3.9), (.1, .3, .8), 1700, '#ffd7a0', .2, 34); lampada(2.8, -2.0, 2.2, 60, '#8fa4d8', .7); lampada(1.6, 1.9, 1.6, 60, '#ff9a5a', .5)
@scena('5-4e', 5, 'tavolo3', dict(sole=.25, muro='cielo_notte', forza=.75), az=-5, el=11, zoom=1.04, sfoca=.0025)
def _():
    """Che cosa vedremo? — il Paradiso di Dante: «tre giri di tre colori», la rosa bianca, le stelle"""
    T(libro_aperto('dante1', 'dante2', .84, 1.14, .16, 'cuoioblu'), (-.08, -.16, 0), (0, 0, 4)); c = Vector((-.06, .42, 1.22)); N_ = 90
    for k, (m, a0) in enumerate(((luminoso('#ffc65a', 3.2), 90), (luminoso('#4f9dff', 3.4), 210), (luminoso('#ff4a22', 3.6), 330))):
        q = c + Vector((.185 * cos(rad(a0)), 0, .185 * sin(rad(a0)))); o = tubo([(q.x + .36 * cos(t), q.y + .022 * sin(3 * t + k * 2.1), q.z + .36 * sin(t)) for t in [2 * pi * i / N_ for i in range(N_)]], .013, m, True, 10); o.visible_shadow = False
    lampada(*c, 20, '#ffd9a8', .3); T(rosa(0, 0, 0, .98, 'rosabianca', testa=.27, seme=5), (1.30, .34, .13), (72, 0, -22)); candela(-1.16, .56, 0, .70, .10, seme=4); R = random.Random(9); [T(petalo(.15, .065, 'rosabianca', .3), (x, y, .02), (-82, 0, a)) for x, y, a in ((.62, -.70, 30), (1.20, -.12, 200), (.96, -.80, 110))]
@scena('5-5b', 5, 'tavolo', az=-6, el=20)
def _():
    """Si può promettere per sempre? — due fedi legate dallo stesso nastro"""
    cuscino(-.18, .02, 0, 1.15, .98, .32, 'avorioseta', 'oro', 8); z = .272; T(fede(.17), (-.34, -.06, z - .010), (0, 0, 28)); T(fede(.150), (-.06, -.02, z - .010), (0, 0, -24)); nastro([(-.95, -.62, .02), (-.76, -.60, .07), (-.62, -.44, .275), (-.46, -.24, z + .050), (-.34, -.05, z + .065), (-.20, .03, z + .085), (-.06, -.03, z + .060), (.10, -.18, z + .045), (.30, -.36, .245), (.44, -.50, .13), (.52, -.60, .04), (.80, -.70, .02)], .055, 'nastro')
    for x, y, h, m, s_, a in ((.88, .42, .95, 'rosabianca', 3, .10), (1.14, .58, 1.10, 'rosa', 5, -.05), (1.32, .30, .84, 'rosabianca', 8, .18)): rosa(x * .35 + .74, y * .3 + .36, .02, h, m, testa=.23, seme=s_, piega=a + (x - 1.1) * .7)
    lathe([(.001, .02), (.17, .02), (.20, .10), (.17, .30), (.10, .46), (.12, .56), (.115, .56), (.09, .46), (.16, .30), (.185, .10), (.001, .035)], vetrofine(), 1.12, .48, 48, chiuso=False); candela(-1.18, .60, 0, .84, .105, seme=5)
@scena('5-5c', 5, None, dict(sole=0, muro=('white_sandstone_blocks_02', 1.6, '#dcc9a4', .9, .50)), az=-14, el=30, zoom=1.10, sfoca=.004)
def _():
    """Che cos'è il bene comune? — l'aula studio: venti sedie, venticinque richieste"""
    box(0, .15, -.10, 3.3, 2.5, .10, 'tavolo2', .02); box(0, 1.36, 0, 3.3, .08, .95, 'intonacochiaro', .01); box(-1.61, .15, 0, .08, 2.5, .95, 'intonacochiaro', .01); k = .78
    for x in (-.95, .05): T(box(0, 0, 0, .56, .02, .50, 'celestechiaro', .002), (x, 1.31, .28)); [box(x + dx, 1.295, .28 + dz, sx, .012, sz, 'legnochiaro', .003) for dx, dz, sx, sz in ((0, 0, .60, .03), (0, .49, .60, .03), (-.285, 0, .03, .52), (.285, 0, .03, .52), (0, 0, .02, .50), (0, .24, .56, .02))]
    for i, (x, y) in enumerate(((-.82, .72), (.62, .72), (-.82, -.38), (.62, -.38))):
        box(x, y, .555 * k * .72, .82, .44, .022, 'legnochiaro', .006); [box(x + a * .37, y + b * .18, 0, .022, .022, .555 * k * .72, 'acciaio', .003) for a in (-1, 1) for b in (-1, 1)]
        for j in range(5): a, b, g = ((-.25, -.36, 180), (.0, -.38, 176), (.25, -.36, 184), (-.14, .36, 0), (.16, .36, 5))[j]; ph('SchoolChair_01', x + a, y + b, 0, g, k=k * .60)
        T(box(0, 0, 0, .10, .14, .022, ('cuoiorosso', 'cuoioblu', 'cuoioverde', 'cuoio')[i], .003), (x - .16, y, .555 * k * .72 + .022), (0, 0, 20 * i)); T(box(0, 0, 0, .13, .17, .002, 'carta', 0), (x + .14, y + .02, .555 * k * .72 + .022), (0, 0, -14 * i))
    for i, m in enumerate(('rosso', 'blu', 'viola_', 'fogliascura', 'oroscuro')): T(zaino(m, .30), (-1.02 + .50 * i, -1.36 - .04 * (i % 2), -.10), (0, 0, 14 * (i - 2)))
    T([box(0, 0, 0, .66, .03, .46, 'legno', .006), B.pannello('posti', .60, .413, 0, -.017, .023)], (1.12, 1.20, .30), (-6, 0, -10)); mesh([(-9, -9, -.101), (9, -9, -.101), (9, 9, -.101), (-9, 9, -.101)], [(0, 1, 2, 3)], 'pietra')['fuori'] = 1; fascio((-3.2, -3.6, 4.4), (0, 0, .2), 1300, '#ffe0b0', .25, 42); lampada(2.6, -2.2, 2.8, 70, '#a8c0ff', .7)
@scena('5-5d', 5, 'quercia', az=-7, el=20, zoom=1.10, su=.06)
def _():
    """Un lavoro serve soltanto a guadagnare? — il banco del falegname, il pane, la busta paga"""
    ph('bench_vice_01', -1.12, .62, 0, 24, k=3.0, via=('Icosphere',)); box(.10, .40, 0, 1.75, .30, .10, 'legnochiaro', .008); ph('hand_plane_no4', .26, .40, .10, 172, k=3.0); trucioli(20, lambda r: (r.uniform(-.02, 1.1), r.uniform(-.16, .16)), 5); T([spesso(foglio('cedolino', .76, onda=.010, arriccia=(.03, .05), seme=4), .007)], (-.42, -.40, .02), (0, 0, 11)); mucchio(9, .20, -.52, 0, .075, .13, 'ottone', None, 3, 3); T(pane(.30, seme=4), (.92, -.40, 0), (0, 0, 30)); ph('handsaw_wood', 1.05, .92, .0, 96, 0, 82, k=2.9)
@scena('5-5e', 5, None, dict(sole=0, muro='cielo_alba'), az=-10, el=11, zoom=1.16, su=.04, sfoca=.005)
def _():
    """Ricominciare è un fatto privato? — il cancello aperto, la chiave, la terra restituita che germoglia"""
    f = onde(.035, .9, 19); terreno(f, 'scavo'); k = .66
    for s in (-1, 1):
        for j in range(8): box(s * 1.20, .55, .02 + .262 * j, .40 - .012 * (j % 2), .40 - .012 * (j % 2), .256, 'arenaria', .02)
        box(s * 1.20, .55, 2.12, .50, .50, .09, 'pietra', .02); o = box(s * 2.55, .58, -.05, 2.30, .26, 1.45, 'intonaco', .02); o['fuori'] = 1; o = box(s * 2.55, .58, 1.40, 2.36, .34, .07, 'pietra', .015); o['fuori'] = 1
    a = ph('large_iron_gate', 0, 0, 0, k=k, pezzo=('_left_door',)); b = ph('large_iron_gate', 0, 0, 0, k=k, pezzo=('_right_door',)); va, vb = B._verts(a), B._verts(b); T(a, (-1.0 - float(va[:, 0].min()), .55, .03)); T(b, (1.0 - float(vb[:, 0].max()), .55, .03)); cardine(a, -1.0, .55, -58); cardine(b, 1.0, .55, 47)
    for i, (x, y, h) in enumerate(((-.30, -.35, .46), (.12, -.10, .54), (.50, -.42, .40), (-.62, -.05, .36), (.34, .30, .44))): T(germoglio(h, i), (x, y, f(x, y)), (0, 0, 70 * i))
    for i in range(3): y = -.45 + .34 * i; o = tubo([(-.95 + .1 * t, y + .02 * sin(t), f(-.95 + .1 * t, y) + .0) for t in range(20)], .055, 'fango', n=8); 
    T(chiave(.62, 'ottonevecchio'), (.82, -.66, f(.82, -.66) + .03), (0, 0, 24)); semina([('grass_medium_01', q) for q in ('small_a', 'small_b', 'mid_b', 'mid_c')], 90, lambda r: (r.uniform(-2.6, 2.6), r.choice((r.uniform(.75, 2.1), r.uniform(-1.3, -.8)))), 6, 1.2, z=f, tinta='#d8e29a', val=1.6); semina([('flower_gazania', q) for q in ('_a_', '_b_', '_c_')] + [('dandelion_01', '_a_')], 26, lambda r: (r.uniform(-1.5, 1.5), r.uniform(.8, 2.0)), 4, 1.4, z=f, val=1.3)
    fascio((2.2, 2.3, 3.0), (-.1, -.3, .1), 1500, '#ffdc9a', .25, 46); fascio((-3.2, -3.4, 3.0), (0, .2, .7), 800, '#ffe2b8', .4, 50); lampada(2.8, -2.4, 2.0, 40, '#a8c0ff', .7)
def germoglio(h=.5, seme=1):
    """una pianticella appena nata: due foglioline in basso, le altre a scalare"""
    R = random.Random(seme); g = [filo([(0, 0, -.02), (.012, 0, h * .4), (-.012, .01, h * .75), (.0, 0, h * .96)], .010, 'ficochiaro', 8)]
    for i in range(7): z = h * (.20 + .115 * i); l = h * (.44 - .035 * i); g.append(T(foglia(l, l * .24, R.choice(('ficoverde', 'foglia', 'ficochiaro')), .55, 10), (0, 0, z), (0, -6 - 8 * i, 137.5 * i + R.uniform(-12, 12))))
    return g

if __name__ == '__main__':
    dest, camp, perc = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); os.makedirs(dest, exist_ok=True)
    for s in sys.argv[4:]:
        t = time.time(); pulito(); f, anno, base, pal, cam = S[s]; random.seed(1); palco(anno, base, **pal)
        try: f(); camera(**cam); t1 = time.time(); scatta(f'{dest}/{s}.png', camp, perc); rifinisci(f'{dest}/{s}.png', f'{dest}/{s}.webp', (960, 640) if perc >= 90 else (600, 400)); print('FATTO', s, round(t1 - t, 1), '+', round(time.time() - t1, 1), 's', flush=True)
        except Exception as e: import traceback; print('Error', s, repr(e)); traceback.print_exc()
