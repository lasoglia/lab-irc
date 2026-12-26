"""Il banco: gli attrezzi con cui si compongono le scene delle lezioni (scene.py) e gli oggetti delle unità (oggetti.py).
Forme fatte a mano + modelli e superfici di Poly Haven (CC0, li scarica scarica.py) + fogli scritti (carte.py), sempre nella stessa luce:
il sole che attraversa la vetrata dell'anno. LAB_LAVORO è la cartella di lavoro, con dentro vetri/ (vetrate in PNG), ph/ e caratteri/."""
import bpy, bmesh, sys, os, math, random, json, time
from mathutils import Vector, Matrix, Euler
from math import pi, sin, cos, sqrt, atan2, radians as rad
import oggetti as G
from oggetti import lin, mat, metti, mesh, smussa, T, box, lathe, cil, sfera, tubo, anello, estrudi, acuto, tondo, cornice, foglia, COL_ANNO
QUI = os.path.dirname(os.path.abspath(__file__)); LAV = os.environ.get('LAB_LAVORO', QUI).rstrip('/') + '/'; PH = LAV + 'ph/'

# ---------- superfici vere: (immagine, lato della piastrella, tinta, saturazione, luce, metallo, ruvidità, rilievo) ----------
SUP = dict(
 pietra=('rock_boulder_dry', 1.9, '#e9dcc4', .30, .95, 0, 1, .35), pietrascura=('rock_face', 2.2, '#b9b2aa', .25, 1.0, 0, 1, .4), roccia=('rock_boulder_dry', 1.5, '#cdbfa8', .5, .8, 0, 1, .8), sabbia=('sand_01', 1.6, '#f0d9ae', .7, 1.3, 0, 1, .4),
 travertino=('sand_01', 1.3, '#efe4cf', .25, 1.65, 0, .8, .25), arenaria=('old_sandstone_02', 1.6, '#f2dcb4', .6, 1.25, 0, 1, .6), scavo=('dry_ground_01', 1.2, '#d8b48a', .8, 1.0, 0, 1, .8), fango=('brown_mud_dry', 1.6, None, 1, .95, 0, 1, .7), prato=('forrest_ground_01', 1.8, '#b9c98a', 1.1, .75, 0, 1, .8), ghiaia=('grass_path_2', 1.8, None, .9, .9, 0, 1, .8),
 coccio=('clay_plaster', .9, '#a8663f', 0, .88, 0, 1, .75),
 cenerevera=('rock_boulder_dry', 1.1, '#a39d98', 0, .80, 0, 1, .5),
 marmovero=('marble_01', 1.5, '#f2e6d0', .35, 1.05, 0, .7, .12),
 legno=('walnut_veneer', 1.1, '#c98a55', 1.15, .72, 0, .75, .12), legnochiaro=('oak_veneer_02', .8, '#d9a566', 1.0, .72, 0, .8, .1), legnoscuro=('fine_grained_wood', .9, None, 1.1, .85, 0, .9, .3), mogano=('wood_table_001', 1.0, None, .95, 1.1, 0, .75, .2), asse=('rough_wood', 1.2, '#d8b691', .9, .9, 0, 1, .6),
 tavolo=('wood_table', 3.0, None, 1.0, .85, 0, .85, .25), tavolo2=('weathered_planks', 3.0, '#e0c8ac', 1.1, 1.0, 0, 1, .4), tavolo3=('dark_wood', 2.6, None, .85, .75, 0, .8, .2), quercia=('medieval_wood', 1.5, '#d9a877', 1.0, .9, 0, 1, .6),
 cuoio=('brown_leather', .9, None, 1, 1.2, 0, .9, .4), cuoio2=('fabric_leather_02', 1.4, '#c98a5a', 1, .6, 0, .9, .4), cuoiorosso=('brown_leather', .9, '#a8281c', 1.0, 2.2, 0, .85, .4), cuoioblu=('brown_leather', .9, '#1f4f9e', 0, 3.6, 0, .85, .4), cuoioverde=('brown_leather', .9, '#2f6b3e', 0, 3.4, 0, .85, .4), cuoionero=('brown_leather', .9, '#3a332f', .2, 2.0, 0, .8, .4),
 lino=('rough_linen', .55, '#f2e6cf', 0, 1.5, 0, 1, .3), iuta=('hessian_230', .55, None, .9, 1.1, 0, 1, .6), velluto=('velour_velvet', .5, '#8c1424', 1, .85, 0, 1, .2), porpora=('velour_velvet', .5, '#6a1a7a', 0, 1.5, 0, 1, .2), vellutoblu=('velour_velvet', .5, '#1c3a8c', 0, 1.6, 0, 1, .2), vellutoverde=('velour_velvet', .5, '#14583a', 0, 1.6, 0, 1, .2), damasco=('floral_jacquard', .8, '#b9963e', 0, 3.2, 0, 1, .25), damascorosso=('floral_jacquard', .8, '#b0222c', 0, 3.0, 0, 1, .25), scozzese=('wool_boucle', .8, None, 1, .9, 0, 1, .5),
 ruggine=('rust_coarse_01', .9, None, 1, .8, .5, .8, .5), ferrovecchio=('rust_coarse_01', .8, '#8a8f99', .22, .62, .85, .55, .35), tegole=('clay_roof_tiles_02', 1.0, None, .9, .8, 0, 1, .6), argilla=('clay_plaster', .8, '#d9875a', .9, 1.5, 0, 1, .35), argillafine=('clay_plaster', .36, '#d9875a', .85, 1.45, 0, 1, .6), argillabruciata=('clay_plaster', .36, '#6b4431', .6, 1.1, 0, 1, .6), intonaco=('patterned_clay_plaster', 1.4, '#efe3cf', .4, 1.1, 0, 1, .4), corteccia=('bark_brown_02', 1.0, None, .8, .8, 0, 1, 1), corteccia2=('bark_willow', .8, '#cdb79c', .8, 1.3, 0, 1, 1), cemento=('concrete', 1.6, None, .8, 1, 0, 1, .4),
)
MURO = {1: ('sandstone_blocks_05', 3.6, '#d8c3a6', .9, .60), 2: ('large_sandstone_blocks_01', 3.4, '#b9c0cc', .7, .62), 3: ('castle_wall_slates', 3.6, '#c2bdd0', .7, .62), 4: ('church_bricks_03', 3.0, '#e0c0b4', .8, .62), 5: ('white_sandstone_blocks_02', 3.2, '#dcc9a4', .9, .50)}
COLORI = dict(ambra=('#d98a1c', 0, .12, 0, 0), avorio=('#efe6d2', 0, .35, 0, .05), argento=('#d5d3cf', 1, .26, 0, .1), stagno=('#8f9095', 1, .38, 0, .25), ottonevecchio=('#a87c34', 1, .33, 0, .35), ceralacca=('#a3121b', 0, .22, 0, .08), smeraldo=('#0d7a4c', 0, .08, 0, 0), rubino=('#b80f2a', 0, .08, 0, 0), zaffiro=('#1440b0', 0, .08, 0, 0), perla=('#f3ece0', 0, .18, 0, 0),
 coccioterra=('#dcb993', 0, .85, 0, .30), plastica=('#1a1b20', 0, .3, 0, 0), alluminio=('#b9bcc2', 1, .34, 0, .05), gomma=('#22221f', 0, .85, 0, .1), rosa=('#d5304f', 0, .5, 0, .1), brace=('#ff5a14', 0, .6, 7, .9), carbone=('#1b1817', 0, .95, 0, .8), cenere=('#8b8580', 0, 1, 0, .5), pesce=('#8fa3ad', .55, .32, 0, .5), osso=('#e8dcc2', 0, .6, 0, .2), neve=('#f4f6fa', 0, .8, 0, 0))
G.MAT.update(COLORI)
def _piatto(o): return [y for x in o for y in _piatto(x)] if isinstance(o, (list, tuple)) else [o] if o else []
_T = G.T
def T(o, loc=(0, 0, 0), rot=(0, 0, 0), sc=1): return _T(_piatto(o), loc, rot, sc) if isinstance(o, (list, tuple)) else _T(o, loc, rot, sc)
_im, _ph = {}, {}
def immagine(f, dati=False):
    if f not in _im: i = bpy.data.images.load(f, check_existing=True); i.colorspace_settings.name = 'Non-Color' if dati else 'sRGB'; _im[f] = i
    return _im[f]
def _superficie(n, tex, lato, tinta=None, sat=1, val=1, met=0, ruv=1, ril=.4, gira=(0, 0, 0)):
    d = PH + 't/' + tex + '/'; m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes, nt.links; o = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0], o.inputs[0])
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / lato,) * 3; mp.inputs['Rotation'].default_value = [rad(a) for a in gira]; L.new(tc.outputs['Object'], mp.inputs[0])
    def tx(f, dati):
        t = N.new('ShaderNodeTexImage'); t.image = immagine(d + f, dati); t.projection = 'BOX'; t.projection_blend = .22; L.new(mp.outputs[0], t.inputs[0]); return t
    c = tx('diff.jpg', False); h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; L.new(c.outputs[0], h.inputs['Color']); esce = h.outputs[0]
    if tinta: x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(esce, x.inputs[6]); x.inputs[7].default_value = (*lin(tinta), 1); esce = x.outputs[2]
    L.new(esce, b.inputs['Base Color']); b.inputs['Metallic'].default_value = met
    if os.path.exists(d + 'rough.jpg'): r = tx('rough.jpg', True); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = ruv; L.new(r.outputs[0], k.inputs[0]); L.new(k.outputs[0], b.inputs['Roughness'])
    if ril: bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = min(1, ril); bu.inputs['Distance'].default_value = .03 * lato; L.new(c.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    return m
_vecchio = G.mat
def _mat(n, semplice=False):
    """prima le superfici vere, poi i colori lisci di oggetti.py"""
    if isinstance(n, bpy.types.Material): return n
    k = (n, semplice)
    if k not in G._m and n in SUP and not semplice and os.path.exists(PH + 't/' + SUP[n][0]): G._m[k] = _superficie(n, *SUP[n])
    return _vecchio(n, semplice)
G.mat = mat = _mat
def metti(ob, m):
    ob.data.materials.clear(); ob.data.materials.append(mat(m)); ob['mat'] = m if isinstance(m, str) else m.name
    if ob.name not in G.COLL.objects: G.COLL.objects.link(ob)
    for c in list(ob.users_collection):
        if c is not G.COLL: c.objects.unlink(ob)
    return ob
G.metti = metti
def nodi(nome):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return m, nt.nodes, nt.links, nt.nodes.new('ShaderNodeOutputMaterial')
def vetro(tinta=(1, 1, 1), ior=1.45, nome='vetro'):
    """vetro limpido che lascia passare la luce (senza ombra nera)"""
    if nome in bpy.data.materials: return bpy.data.materials[nome]
    m, N, L, o = nodi(nome); g = N.new('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value = ior; g.inputs['Roughness'].default_value = 0; g.inputs['Color'].default_value = (*tinta, 1); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*[.25 + .75 * x for x in tinta], 1); p = N.new('ShaderNodeLightPath'); x = N.new('ShaderNodeMixShader'); L.new(p.outputs['Is Shadow Ray'], x.inputs[0]); L.new(g.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m
def luminoso(col, forza, nome=None):
    m, N, L, o = nodi(nome or 'lume'); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*(lin(col) if isinstance(col, str) else col), 1); e.inputs[1].default_value = forza; L.new(e.outputs[0], o.inputs[0]); return m

# ---------- modelli scansionati ----------
K = 5.0     # unità di scena per metro: con 5 un libro è alto 1,2 e una mela 0,4
def scala(k): global K; K = k
def _verts(obs):
    import numpy as np
    r = []
    for o in obs:
        if o.type != 'MESH': continue
        v = np.empty(len(o.data.vertices) * 3, 'f'); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); r.append(v @ M[:3, :3].T + M[:3, 3])
    return np.concatenate(r)
def posa(obs, x=0, y=0, z=0, rx=0, ry=0, rz=0, k=1, giu=True):
    """gira, scala e appoggia: il punto più basso finisce a z, il centro in x, y"""
    obs = _piatto(obs); bpy.context.view_layer.update(); v = _verts(obs); c = (v.min(0) + v.max(0)) / 2
    M = Euler((rad(rx), rad(ry), 0)).to_matrix().to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation(-Vector(c)); M = Euler((0, 0, rad(rz))).to_matrix().to_4x4() @ M
    for o in obs: o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update(); v = _verts(obs); d = Matrix.Translation((x, y, z - (v[:, 2].min() if giu else 0)))
    for o in obs: o.matrix_world = d @ o.matrix_world
    bpy.context.view_layer.update(); return list(obs)
def ph(n, x=0, y=0, z=0, rz=0, rx=0, ry=0, k=None, h=None, l=None, pezzo=None, via=(), m=None, tinta=None, sat=None, val=None, met=None, giu=True):
    """un modello scansionato, appoggiato a z. k: unità di scena per metro (di norma K); h, l: altezza o lato più lungo voluti; pezzo: solo i pezzi col nome che contiene…"""
    if n not in _ph:
        prima = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}m/{n}/{n}.gltf'); bpy.context.view_layer.update(); nuovi = [o for o in bpy.data.objects if o not in prima]; ms = [o for o in nuovi if o.type == 'MESH']
        for o in ms: M = o.matrix_world.copy(); o.parent = None; o.matrix_world = M
        for o in nuovi:
            for c in list(o.users_collection): c.objects.unlink(o)
        _ph[n] = ms
    pz = [pezzo] if isinstance(pezzo, str) else pezzo; src = [o for o in _ph[n] if (pz is None or any(p in o.name for p in pz)) and not any(v in o.name for v in via)]; assert src, (n, pezzo, [o.name for o in _ph[n]]); obs = []
    for o in src: c = o.copy(); G.COLL.objects.link(c); obs.append(c)
    v = _verts(obs); d = v.max(0) - v.min(0); kk = h / d[2] if h else l / max(d[0], d[1], d[2] if not h else 0) if l else (k or K)
    if m or tinta or sat is not None or val is not None or met is not None:
        for o in obs:
            o.data = o.data.copy()
            for i, s in enumerate(list(o.data.materials)):
                if m: o.data.materials[i] = mat(m); continue
                s = s.copy(); o.data.materials[i] = s; nt = s.node_tree; b = next((q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'), None)
                if not b: continue
                if met is not None: 
                    for q in list(b.inputs['Metallic'].links): nt.links.remove(q)
                    b.inputs['Metallic'].default_value = met
                i_ = b.inputs['Base Color']; esce = i_.links[0].from_socket if i_.links else None
                if not esce: continue
                hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1 if sat is None else sat; hs.inputs['Value'].default_value = 1 if val is None else val; nt.links.new(esce, hs.inputs['Color']); esce = hs.outputs[0]
                if tinta: x_ = nt.nodes.new('ShaderNodeMix'); x_.data_type = 'RGBA'; x_.blend_type = 'MULTIPLY'; x_.inputs[0].default_value = 1; nt.links.new(esce, x_.inputs[6]); x_.inputs[7].default_value = (*lin(tinta), 1); esce = x_.outputs[2]
                nt.links.new(esce, i_)
    return posa(obs, x, y, z, rx, ry, rz, kk, giu)
def quota(obs):
    """la quota più alta di un gruppo: per appoggiarci sopra il resto"""
    bpy.context.view_layer.update(); return float(_verts(_piatto(obs))[:, 2].max())
def semina(quali, quanti, dove, seme=1, k=None, piega=8, z=lambda x, y: 0, var=(.8, 1.2), **a):
    """sparge pezzi a caso (erba, fiori, sassi). quali: [(modello, pezzo)…]; dove(r) → (x, y) oppure None"""
    r = random.Random(seme); out = []
    for _ in range(quanti):
        p = dove(r)
        if not p: continue
        n, pz = r.choice(quali); out += ph(n, p[0], p[1], z(*p) - .01, r.uniform(0, 360), r.uniform(-piega, piega), r.uniform(-piega, piega), (k or K) * r.uniform(*var), pezzo=pz, **a)
    for o in out: o['fuori'] = 1      # lo sparso non conta nell'inquadratura
    return out

# ---------- carta, libri, sigilli ----------
def _uv(me, uv):
    l = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for i in p.loop_indices: l.data[i].uv = uv[me.loops[i].vertex_index]
_carte = {}
def stampa(nome, ruv=.85, lum=0, retro='#e9dcc0'):
    """il materiale di un foglio disegnato in carte.py (lum: schermo acceso)"""
    import carte
    k = (nome, ruv, lum)
    if k in _carte: return _carte[k]
    f = LAV + 'carte/' + nome + '.png'
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(carte.__file__): os.makedirs(LAV + 'carte', exist_ok=True); carte.C[nome]().save(f)
    m, N, L, o = nodi('carta ' + nome); b = N.new('ShaderNodeBsdfPrincipled'); t = N.new('ShaderNodeTexImage'); t.image = immagine(f); L.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = ruv; a = N.new('ShaderNodeBsdfTransparent'); x = N.new('ShaderNodeMixShader'); L.new(t.outputs[1], x.inputs[0]); L.new(a.outputs[0], x.inputs[1]); L.new(b.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])
    if lum: L.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = lum
    _carte[k] = m; return m
def foglio(nome, w, h=None, onda=.012, arriccia=(0, 0), n=24, seme=1, ruv=.85, lum=0):
    """un foglio disteso (x: larghezza, y: altezza). arriccia: quanto si alzano il bordo sinistro e il destro; se h manca, segue l'immagine"""
    m = stampa(nome, ruv, lum); i = next(q.image for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'); h = h or w * i.size[1] / i.size[0]; r = random.Random(seme); a, b_, c = [r.uniform(0, 6) for _ in range(3)]; v, uv, f = [], [], []
    for j in range(n + 1):
        for i_ in range(n + 1):
            u, t = i_ / n, j / n; z = onda * (sin(u * 5 + a) * cos(t * 4 + b_) + .6 * sin(t * 7 + u * 3 + c)) + arriccia[0] * max(0, .45 - u) ** 2 * 5 + arriccia[1] * max(0, u - .55) ** 2 * 5; v.append(((u - .5) * w, (t - .5) * h, z)); uv.append((u, t))
    for j in range(n):
        for i_ in range(n): q = j * (n + 1) + i_; f.append((q, q + 1, q + n + 2, q + n + 1))
    me = bpy.data.meshes.new('f'); me.from_pydata(v, [], f); _uv(me, uv); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('foglio', me); G.COLL.objects.link(o); o['mat'] = 'carta'; return o
def pannello(nome, w, h, x=0, y=0, z=0, rx=0, rz=0, lum=0, ruv=.6):
    """un'immagine in piedi (un quadro, uno schermo): il centro in basso a x, y, z"""
    me = bpy.data.meshes.new('p'); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [], [(0, 1, 2, 3)]); _uv(me, [(0, 0), (1, 0), (1, 1), (0, 1)]); me.materials.append(stampa(nome, ruv, lum)); o = bpy.data.objects.new('p', me); G.COLL.objects.link(o); o['mat'] = 'carta'; return T(o, (x, y, z), (rx, 0, rz))
FOGLI = True      # il taglio dei libri con le righe dei fogli (il modello per il sito lo fa liscio: forno.py)
def libro(w=.80, h=1.18, s=.20, m='cuoio', oro='oro', nervi=4, titolo=True):
    """libro chiuso disteso, dorso a sinistra: larghezza w, altezza h, spessore s"""
    t = .022; n = 12; g = [box(w * .5, 0, 0, w, h, t, m, .008), box(w * .5, 0, s - t, w, h, t, m, .008)]
    R = s / 2; v, f = [], []; pr = [(-.42 * R * cos(a), R + R * sin(a)) for a in [-pi / 2 + pi * i / n for i in range(n + 1)]]; pr2 = [(x + t * .9, .94 * (z - R) + R) for x, z in pr]
    for y in (-h / 2, h / 2): v += [(x, y, z) for x, z in pr] + [(x, y, z) for x, z in pr2]
    q = n + 1
    for i in range(n): f += [(i, i + 1, 2 * q + i + 1, 2 * q + i), (q + i, 3 * q + i, 3 * q + i + 1, q + i + 1), (i, q + i, q + i + 1, i + 1), (2 * q + i, 2 * q + i + 1, 3 * q + i + 1, 3 * q + i)]
    g.append(mesh(v, f, m, True)); g[-1].modifiers.new('e', 'EDGE_SPLIT').split_angle = rad(40)
    # le pagine, con il taglio concavo e le righe dei fogli
    P = 26 if FOGLI else 6; v, f = [], []
    for i in range(P + 1):
        z = t + (s - 2 * t) * i / P; d = (.004 if i % 2 and FOGLI else 0) + .016 * sin(pi * i / P); x1 = w - .035 - d; y1 = h / 2 - .028 - (.003 if i % 2 and FOGLI else 0); v += [(.0, -y1, z), (x1, -y1, z), (x1, y1, z), (.0, y1, z)]
    for i in range(P): b = 4 * i; f += [(b + k, b + (k + 1) % 4, b + 4 + (k + 1) % 4, b + 4 + k) for k in range(4)]
    g.append(mesh(v, f, 'carta'))
    for k in range(nervi): y = h * (-.36 + .72 * k / max(1, nervi - 1)); g.append(tubo([(x * 1.06 - .004, y, z) for x, z in pr], .011, m, n=8)); [g.append(tubo([(x * 1.03 - .003, y + d, z) for x, z in pr], .0035, oro, n=5)) for d in (-.024, .024)]
    if titolo:   # la cornice d'oro sul piatto
        for a in (.07, .10): p = [(a, -h / 2 + a), (w - a, -h / 2 + a), (w - a, h / 2 - a), (a, h / 2 - a)]; g.append(tubo([(x, y, s + .001) for x, y in p + p[:1]], .0035 if a > .08 else .006, oro, n=5))
    for o in g: o.data.transform(Matrix.Translation((-w / 2, 0, 0)))
    return g
def libro_aperto(sin_, des, w=.80, h=1.12, sp=.14, m='cuoio', piatto=True):
    """libro aperto disteso, con due pagine disegnate (nomi in carte.py)"""
    n = 28; g = []; zz = lambda u: sp * (sin(pi * min(1, .10 + u * .60)) ** 1.15) * (1 - .22 * u) + .012 * sin(u * 9) * u
    if piatto: g.append(box(0, 0, 0, 2 * w + .09, h + .07, .03, m, .01))
    for s, nome in ((-1, sin_), (1, des)):
        # il blocco dei fogli
        v, f = [], []; F = 9 if FOGLI else 3
        for i in range(n + 1):
            u = i / n; zt = .03 + zz(u) + (0 if FOGLI else .0018)
            for y in (-h / 2, h / 2):
                for k in range(F + 1): d = .004 * (k % 2) * FOGLI; v.append((s * (w * u - (d if i == n else 0) - (.03 * (1 - k / F) if i == n else 0) * 0), y * (1 - d / h * 2), .03 + (zt - .03) * k / F))
        a = 2 * (F + 1)
        for i in range(n):
            for k in range(F): b = i * a + k; f += [(b, b + a, b + a + 1, b + 1), (b + F + 1, b + F + 2, b + a + F + 2, b + a + F + 1)]
        for k in range(F): b = n * a + k; f.append((b, b + F + 1, b + F + 2, b + 1))
        g.append(mesh(v, f, 'carta'))
        # la pagina scritta, posata sopra
        v, uv, f = [], [], []
        for i in range(n + 1):
            u = i / n
            for y in (-h / 2, h / 2): v.append((s * w * u * .998, y * .998, .0315 + zz(u))); uv.append((u if s > 0 else 1 - u, 0 if y < 0 else 1))
        for i in range(n): b = 2 * i; f.append((b, b + 2, b + 3, b + 1) if s > 0 else (b, b + 1, b + 3, b + 2))
        me = bpy.data.meshes.new('pag'); me.from_pydata(v, [], f); _uv(me, uv); me.materials.append(stampa(nome)); o = bpy.data.objects.new('pag', me); G.COLL.objects.link(o); o['mat'] = 'carta'; g.append(o)
        for p in me.polygons: p.use_smooth = True
    return g
def rotolo(L=1.0, r=.09, m='papiro', aperto=0, bastoni=None, nome=None):
    """un rotolo lungo x; aperto: quanto foglio è srotolato verso chi guarda; nome: la scrittura del foglio"""
    pts = []; giri = 5; N_ = giri * 22; P = []
    for i in range(N_ + 1): a = 2 * pi * giri * i / N_; q = r * (.25 + .75 * i / N_); P.append((q * sin(a), r - q * cos(a)))
    v, f = [], []; sp = .006
    for x in (-L / 2, L / 2):
        for y, z in P: v.append((x, y, z))
    q = len(P); f = [(i, i + 1, q + i + 1, q + i) for i in range(q - 1)]; o = mesh(v, f, m, True); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = sp; g = [o]
    if bastoni: g += [T(lathe([(.001, -L / 2 - .16), (.03, -L / 2 - .155), (.045, -L / 2 - .12), (.022, -L / 2 - .07), (.022, L / 2 + .07), (.045, L / 2 + .12), (.03, L / 2 + .155), (.001, L / 2 + .16)], bastoni, n=18, chiuso=False), (0, 0, r), (0, 90, 0))]
    if aperto:
        o = foglio(nome, L * .995, aperto, .006, seme=3) if nome else None
        if o: T(o, (0, -aperto / 2, .010)); g.append(o)
    return g
def sigillo(r=.09, m='ceralacca', segno='croce', seme=2):
    """ceralacca colata, con l'impronta"""
    R = random.Random(seme); fa = [R.uniform(0, 6) for _ in range(4)]; n = 48; v, f = [(0, 0, .012)], []; anelli = [(.55, .012), (.62, .020), (.70, .030), (.80, .031), (.93, .022), (1.0, .006), (1.0, 0)]
    for k, z in anelli:
        for i in range(n): a = 2 * pi * i / n; q = r * k * (1 + (.09 * sin(3 * a + fa[0]) + .05 * sin(5 * a + fa[1]) + .03 * sin(9 * a + fa[2])) * max(0, k - .6) * 2.4); v.append((q * cos(a), q * sin(a), z * r / .09))
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n, 1 + k * n + (i + 1) % n) for k in range(len(anelli) - 1) for i in range(n)]; g = [mesh(v, f, m, True)]
    if segno == 'croce': g += [box(0, 0, .011 * r / .09, .5 * r, .11 * r, .10 * r, m, .003), box(0, .06 * r, .011 * r / .09, .11 * r, .72 * r, .10 * r, m, .003)]
    if segno == 'giglio': g += [T(foglia(.34 * r, .09 * r, m, 0, 5), (0, 0, .15 * r), (0, 0, a)) for a in (50, 90, 130)] + [box(0, -.12 * r, .012 * r / .09, .3 * r, .06 * r, .08 * r, m, .002)]
    return g
def moneta(r=.12, m='argento', rilievo=None, sp=None, usura=1, seme=1):
    """una moneta coniata: il rilievo è un'immagine in grigi di carte.py"""
    s = sp or r * .16; R = random.Random(seme); n = 64; w = [R.uniform(0, 6) for _ in range(3)]; bordo = lambda a: r * (1 + usura * (.018 * sin(3 * a + w[0]) + .012 * sin(7 * a + w[1]))); v, uv, f = [], [], []; an = [(0, s), (.86, s), (.90, s * 1.10), (.97, s * 1.06), (1, s * .86), (1, s * .14), (.97, 0)]
    for k, z in an:
        for i in range(n): a = 2 * pi * i / n; q = bordo(a) * k; v.append((q * cos(a), q * sin(a), z)); uv.append((.5 + .5 * k * cos(a), .5 + .5 * k * sin(a)))
    f = [(k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n) for k in range(len(an) - 1) for i in range(n)] + [tuple((len(an) - 1) * n + i for i in range(n))[::-1]]; me = bpy.data.meshes.new('mon'); me.from_pydata(v, [], f); _uv(me, uv)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('moneta', me); G.COLL.objects.link(o); o['mat'] = m; o.modifiers.new('e', 'EDGE_SPLIT').split_angle = rad(50); k = 'mon ' + str(m) + str(rilievo)
    if k in bpy.data.materials: q = bpy.data.materials[k]
    else:
        q = mat(m).copy(); q.name = k; nt = q.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
        if rilievo:
            f_ = LAV + 'carte/' + rilievo + '.png'
            assert os.path.exists(f_), 'prima: python carte.py rilievi'
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = immagine(f_, True); u = nt.nodes.new('ShaderNodeUVMap'); nt.links.new(u.outputs[0], t.inputs[0]); bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 1; bu.inputs['Distance'].default_value = r * .16; nt.links.new(t.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], b.inputs['Normal'])
            x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = .75; rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (.12, .11, .10, 1); rp.color_ramp.elements[1].position = .35; nt.links.new(t.outputs[0], rp.inputs[0]); i_ = b.inputs['Base Color']
            if i_.links: nt.links.new(i_.links[0].from_socket, x.inputs[6])
            else: x.inputs[6].default_value = i_.default_value
            nt.links.new(rp.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], i_)
    me.materials.append(q); return o
def mucchio(n, x, y, z=0, r=.12, area=.35, m='argento', rilievo=None, seme=1, alto=3):
    """monete sparse e a mucchietto, senza che si compenetrino: ognuna si appoggia su quelle sotto"""
    R = random.Random(seme); posate = []; g = []
    for i in range(n):
        for _ in range(60):
            a, d = R.uniform(0, 2 * pi), area * sqrt(R.random()) * (1 if i < n * .6 else .55); X, Y = x + d * cos(a), y + d * sin(a); sotto = [p for p in posate if (p[0] - X) ** 2 + (p[1] - Y) ** 2 < (1.9 * r) ** 2]; q = max([p[2] for p in sotto], default=-1) + 1
            if q < alto: break
        s = r * .18; o = moneta(r * R.uniform(.96, 1.04), m, rilievo, usura=1, seme=i + seme * 50); T(o, (0, 0, 0), (0, 0, R.uniform(-50, 50))); T(o, (X, Y, z + q * s + (.35 * r * .16 if q else 0)), (R.uniform(-5, 5) if q else 0, R.uniform(-5, 5) if q else 0, 0)); posate.append((X, Y, q)); g.append(o)
    return g

# ---------- fuoco e candele ----------
def fiamma(x, y, z, s=1, luce=1, piega=0):
    """una fiamma vera: cuore chiaro, bordi arancio, base azzurra, più la luce che fa intorno (s=1: alta circa 0,3)"""
    m = bpy.data.materials.get('fiamma vera')
    if not m:
        m, N, L, o = nodi('fiamma vera'); tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); r = N.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.05, .12, .9, 1); e[1].position = 1; e[1].color = (1, .30, .03, 1)
        for p, c in ((.10, (.35, .16, .10, 1)), (.24, (1, .42, .08, 1)), (.45, (1, .66, .24, 1)), (.72, (1, .50, .12, 1))): q = e.new(p); q.color = c
        L.new(sp.outputs[2], r.inputs[0]); f = N.new('ShaderNodeValToRGB'); q = f.color_ramp.elements; q[0].position = 0; q[0].color = (.5, .5, .5, 1); q[1].position = 1; q[1].color = (.8, .8, .8, 1); a = q.new(.12); a.color = (2.2 / 4, 2.2 / 4, 2.2 / 4, 1); a = q.new(.36); a.color = (1, 1, 1, 1); L.new(sp.outputs[2], f.inputs[0]); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 11; L.new(f.outputs[0], k.inputs[0]); em = N.new('ShaderNodeEmission'); L.new(r.outputs[0], em.inputs[0]); L.new(k.outputs[0], em.inputs[1])
        w = N.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .35; t = N.new('ShaderNodeBsdfTransparent'); x_ = N.new('ShaderNodeMixShader'); p_ = N.new('ShaderNodeMath'); p_.operation = 'POWER'; p_.inputs[1].default_value = 1.6; L.new(w.outputs['Facing'], p_.inputs[0]); L.new(p_.outputs[0], x_.inputs[0]); L.new(em.outputs[0], x_.inputs[1]); L.new(t.outputs[0], x_.inputs[2]); L.new(x_.outputs[0], o.inputs[0])
    n = 40; P = []
    for i in range(n + 1): u = i / n; r_ = .052 * s * (sin(pi * min(1, u * .98 + .02)) ** .8) * (1.25 - .95 * u) * (1 + .15 * max(0, 1 - (u / .5) ** 2)); P.append((max(.0008, r_), z + .31 * s * u))
    o = lathe(P, m, 0, 0, 28, chiuso=False); o.visible_shadow = False
    for v in o.data.vertices: u = (v.co.z - z) / (.31 * s); v.co.x += x + (.022 * sin(u * 3.2) + piega * u * u) * s; v.co.y += y
    if luce:
        l = bpy.data.lights.new('fl', 'POINT'); l.energy = 7.5 * luce * s * s; l.color = (1, .58, .24); l.shadow_soft_size = .05 * s; b = bpy.data.objects.new('fl', l); G.COLL.objects.link(b); b.location = (x, y, z + .17 * s); b['mat'] = 'luce'; b.parent = o      # la luce segue la sua fiamma anche quando il pezzo si sposta
    return [o]
def candela(x, y, z, h=.6, r=.075, accesa=True, m='cera', seme=1, luce=1, s=1):
    """candela con il bordo consumato, le colature e lo stoppino"""
    R = random.Random(seme); n = 40; col = [(R.uniform(0, 2 * pi), R.uniform(.25, .75), R.uniform(.10, .2)) for _ in range(5)]; v, f = [], []; q = 14
    pr = [(1.0, 0), (1.0, .04)] + [(1.0, .04 + .92 * i / q) for i in range(1, q + 1)] + [(.93, .995), (.80, .985), (.45, .955), (.001, .95)]
    for k, t in pr:
        for i in range(n):
            a = 2 * pi * i / n; g = 0
            for a0, lun, wd in col:
                d = (a - a0 + pi) % (2 * pi) - pi; g += .16 * math.exp(-(d / wd) ** 2) * (1 if t > 1 - lun else max(0, 1 - (1 - lun - t) * 9)) * (1 if k > .9 else 0) * (1 if t < .97 else .6)
            alt = h * t - (.03 * h * (1 + sin(a * 2 + seme)) if .9 < k and t > .9 else 0); v.append((x + r * (k + g) * cos(a), y + r * (k + g) * sin(a), z + alt))
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(pr) - 1) for i in range(n)]; g = [mesh(v, f, m, True)]; zs = z + h * .95; g.append(tubo([(x, y, zs - .01), (x + .003, y, zs + .035 * s), (x + .012 * s, y, zs + .07 * s)], .0065 * s, 'nero', n=6))
    if accesa: g += fiamma(x + .004, y, zs + .035 * s, .95 * s, luce)
    return g

# ---------- stoffe ----------
def ingombro(sx, sy, sz, loc=(0, 0, 0), rot=(0, 0, 0)):
    """una sagoma semplice, invisibile, su cui far cadere le stoffe (gli oggetti veri hanno troppi pezzi)"""
    o = T(box(0, 0, 0, sx, sy, sz, 'nero', 0), loc, rot); o.hide_render = True; o['fuori'] = 1; return o
def drappo(w, d, x, y, z, m, sotto, rz=0, n=56, passi=44, sp=.012, rx=0, piega=.04, seme=1, rigido=5, centro=None):
    """una stoffa che cade davvero (simulazione) sugli oggetti di «sotto» e resta posata"""
    R = random.Random(seme); ny = max(8, int(n * d / w)); v = []; a, b, c = [R.uniform(0, 6) for _ in range(3)]
    for j in range(ny + 1):
        for i in range(n + 1): u, t = i / n - .5, j / ny - .5; v.append((u * w, t * d, piega * (sin(u * 9 + a) + sin(t * 8 + b) + sin((u + t) * 13 + c))))
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(ny) for i in range(n)]; o = mesh(v, f, m, True); T(o, (x, y, z), (rx, 0, rz)); bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.matrix_world = Matrix(); sc = bpy.context.scene; tolti = []
    for q in _piatto(sotto):
        if q.type != 'MESH': continue
        k = q.modifiers.new('coll', 'COLLISION'); q.collision.thickness_outer = .018; q.collision.cloth_friction = 18; tolti.append((q, k))
    k = o.modifiers.new('cl', 'CLOTH'); s = k.settings; s.quality = 5; s.mass = .25; s.air_damping = 2; s.tension_stiffness = s.compression_stiffness = 18; s.shear_stiffness = 8; s.bending_stiffness = .06 * rigido; s.bending_damping = .6; k.collision_settings.collision_quality = 3; k.collision_settings.distance_min = .010; k.collision_settings.use_self_collision = False; k.point_cache.frame_start, k.point_cache.frame_end = 1, passi + 1; sc.frame_start, sc.frame_end = 1, passi + 1
    for t in range(1, passi + 1): sc.frame_set(t)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    for q, k in tolti: q.modifiers.remove(k)
    sc.frame_set(1); s = o.modifiers.new('ss', 'SUBSURF'); s.levels = s.render_levels = 1; s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = sp; s.offset = 1
    for p in me.polygons: p.use_smooth = True
    return o

# ---------- il palco: piano, muro, vetrata, luci ----------
def piano(tipo='tavolo', davanti=-1.45):
    """dove poggiano gli oggetti: la superficie è sempre a z=0. tipo: una superficie di SUP (tavolo, tavolo2, pietra…), «tondo» o None"""
    if tipo is None: return
    if tipo == 'tondo': return [lathe([(1.62, -.62), (1.62, -.30), (1.55, -.26), (1.50, -.10), (1.62, -.05), (1.64, -.02), (1.62, 0), (.001, 0)], 'pietra', n=128, chiuso=False)]
    s = .13 if tipo in ('tavolo', 'tavolo2', 'tavolo3', 'mogano', 'quercia', 'asse') else .34; d = 2.2 - davanti; o = box(0, davanti + d / 2, -s, 9, d, s, tipo, .018 if s < .2 else .03); return [o]
def palco(anno, base='tavolo', davanti=-1.45, capitolo=2, forza=1.0, freddo=1.0, sole=1.0, muro=None, zmuro=0):
    sc = bpy.context.scene; S = bpy.data.collections.new('scena'); sc.collection.children.link(S); ogg = G.COLL; G.COLL = S; P = piano(base, davanti)
    if isinstance(muro, str): import arredi, carte; stampa(muro); arredi.cielo(muro, .85); t, l, tin, sat, val = MURO[anno]; zmuro = -40
    else: t, l, tin, sat, val = muro or MURO[anno]
    M = _superficie('muro', t, l, tin, sat, val, 0, 1, .8); w = mesh([(-9, 2.5, -4), (9, 2.5, -4), (9, 2.5, 8), (-9, 2.5, 8)], [(0, 1, 2, 3)], M); T(w, (0, 0, zmuro)); mesh([(-9, -9, -1.6), (9, -9, -1.6), (9, 2.5, -1.6), (-9, 2.5, -1.6)], [(0, 1, 2, 3)], 'pietrascura'); G.COLL = ogg
    im = bpy.data.images.load(LAV + f'vetri/anno-{anno}.png', check_existing=True); m, N, L, o = nodi('filtro'); tr = N.new('ShaderNodeBsdfTransparent'); i = N.new('ShaderNodeTexImage'); i.image = im; i.extension = 'CLIP'; g = N.new('ShaderNodeGamma'); g.inputs[1].default_value = 1.15; u = N.new('ShaderNodeUVMap'); L.new(u.outputs[0], i.inputs[0]); L.new(i.outputs[0], g.inputs[0]); L.new(g.outputs[0], tr.inputs[0]); L.new(tr.outputs[0], o.inputs[0])
    d = Vector((.92, .78, -.62)).normalized(); c = Vector((.62, 2.5, 1.5)) - d * 9; q = d.to_track_quat('-Z', 'Y'); w, h = 1.75, 1.75 * 2024 / 440; c += q @ Vector((0, (.5 - (54 + 176 + capitolo * 331) / 2024) * h, 0))
    me = bpy.data.meshes.new('f'); me.from_pydata([q @ Vector((x * w / 2, y * h / 2, 0)) + c for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)]); _uv(me, [(0, 0), (1, 0), (1, 1), (0, 1)]); f = bpy.data.objects.new('f', me); S.objects.link(f); me.materials.append(m)
    ner = bpy.data.materials.new('schermo'); ner.use_nodes = True; ner.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (0, 0, 0, 1); B = 40; me = bpy.data.meshes.new('s'); a = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; b = [(-B, -B), (B, -B), (B, B), (-B, B)]; me.from_pydata([q @ Vector((x, y, 0)) + c for x, y in a + b], [], [(k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k) for k in range(4)]); s = bpy.data.objects.new('s', me); S.objects.link(s); me.materials.append(ner)
    for x in (f, s): x.visible_camera = x.visible_diffuse = x.visible_glossy = x.visible_transmission = False
    l = bpy.data.lights.new('sole', 'SUN'); l.energy = 21 * sole; l.angle = rad(1.0); ob = bpy.data.objects.new('sole', l); S.objects.link(ob); ob.rotation_euler = q.to_euler()
    def area(loc, verso, sx, sy, en, col):
        l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx, sy, en, col; ob = bpy.data.objects.new('a', l); S.objects.link(ob); ob.location = loc; ob.rotation_euler = (Vector(verso) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); ob.visible_camera = False; return ob
    CA = COL_ANNO[anno]; MZ = lambda k: tuple(1 - k + k * x for x in CA)
    area((-2.6, -3.3, 3.4), (0, 0, .8), 1.5, 1.5, 250 * forza, (1, .90, .76)); area((3.4, .4, 2.6), (0, 0, .9), .7, 2.6, 190 * forza, MZ(.72)); area((0, -6, 1.0), (0, 0, .8), 5, 2.4, 40 * freddo, (.70, .78, 1)); area((-2.9, 1.7, 1.8), (.0, .0, 1.0), .5, 2.2, 90 * forza, MZ(.5))
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes.get('Background') or sc.world.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.012, .012, .020, 1); return P
def camera(az=-4, el=17, zoom=1.0, centro=None, mm=62, f=None, fuoco=None, soggetto=None, su=0, destra=0, sfoca=.010):
    """inquadra da sola tutto quello che c'è sul banco: az gira (gradi, + verso destra), el alza; zoom > 1 stringe; su/destra spostano l'inquadratura"""
    sc = bpy.context.scene; cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.lens = mm; cam.sensor_width = 36; import numpy as np
    bpy.context.view_layer.update(); P = _verts([o for o in (soggetto or G.COLL.objects) if o.type == 'MESH' and not o.get('fuori')]); d = Vector((sin(rad(az)) * cos(rad(el)), -cos(rad(az)) * cos(rad(el)), sin(rad(el)))); q = (-d).to_track_quat('-Z', 'Y'); R = np.array(q.to_matrix()); th = 18 / mm; tv = th * 2 / 3; c = np.array(centro) if centro else (P.min(0) + P.max(0)) / 2; D = 8.0
    for _ in range(12):   # stringe finché il gruppo occupa l'84% della larghezza o l'80% dell'altezza, e lo centra
        X = (P - (c + np.array(d) * D)) @ R; u, v = X[:, 0] / -X[:, 2], X[:, 1] / -X[:, 2]; k = max((u.max() - u.min()) / 2 / (th * .84), (v.max() - v.min()) / 2 / (tv * .80))
        if not centro: c = c + R[:, 0] * (u.max() + u.min()) / 2 * D + R[:, 1] * (v.max() + v.min()) / 2 * D
        D *= k ** .9
    D /= zoom; c = c + R[:, 0] * destra + R[:, 1] * su; co.location = Vector(c) + d * D; co.rotation_euler = q.to_euler(); cam.dof.use_dof = True; F = Vector(fuoco) if fuoco else Vector(c) + Vector((0, -.25, 0)); cam.dof.focus_distance = max(.3, (co.location - F).dot(d)); cam.dof.aperture_fstop = f or mm / 1000 / (sfoca * 2 * D * th * (D + 2.2) / 2.2); cam.clip_start = .02; return co     # sfoca: quanto è sfocato il muro, in parti della larghezza
def scatta(file, campioni=48, percento=80, esp=.75, W=1200, H=800):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, percento; cy = sc.cycles; cy.samples = campioni; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 7; cy.transparent_max_bounces = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.sample_clamp_indirect = 5; cy.caustics_reflective = cy.caustics_refractive = False; r.use_persistent_data = False
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sc.view_settings.exposure = esp; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.filepath = file; bpy.ops.render.render(write_still=True)
def pulito():
    """un banco vuoto"""
    bpy.ops.wm.read_factory_settings(use_empty=True); G._m.clear(); _im.clear(); _ph.clear(); _carte.clear(); scala(5.0); G.COLL = bpy.data.collections.new('oggetto'); bpy.context.scene.collection.children.link(G.COLL)
def grigio(im): from PIL import ImageStat; return int(ImageStat.Stat(im.convert('L')).mean[0] + .5)
def rifinisci(png, file, lato=(960, 640), q=80, perno=None):
    """contrasto e colore come nelle altre copertine, più l'alone delle luci. perno: il grigio attorno a cui cresce il contrasto (di norma la media dell'immagine)"""
    from PIL import Image, ImageEnhance, ImageFilter, ImageChops
    im = Image.open(png).convert('RGB'); s = im.size[0] / 1200; lu = im.convert('L').point(lambda x: max(0, x - 226) * 8); a = Image.composite(im, Image.new('RGB', im.size), lu); al = ImageChops.add(a.filter(ImageFilter.GaussianBlur(9 * s)).point(lambda x: int(x * .38)), a.filter(ImageFilter.GaussianBlur(34 * s)).point(lambda x: int(x * .55))); im = ImageChops.screen(im, al)
    im = ImageEnhance.Color(Image.blend(Image.new('RGB', im.size, (grigio(im) if perno is None else perno,) * 3), im, 1.10)).enhance(1.12).resize(lato, Image.LANCZOS)
    im.save(file, 'WEBP', quality=q, method=6) if file.endswith('.webp') else im.save(file); return os.path.getsize(file)
