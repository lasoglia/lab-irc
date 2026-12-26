"""Il forno: dallo stesso oggetto di unita.py nasce il modello leggero che si gira sul sito. La luce della scena è già «cotta» nel colore
(una sola immagine, l'atlante): il sito non calcola né ombre né lampade, e quando parte il modello è uguale all'immagine ferma.
Uso: LAB_LAVORO=cartella python forno.py <cartella> <lato> <campioni> <id> [<id> …]     (nella cartella ci deve essere già <id>-cam.json, lo scrive unita.py)
     LAB_LAVORO=cartella python forno.py riflessi <cartella> [anni]                       (che cosa si specchia nei metalli: un'immagine per anno)"""
import sys, os, io, json, math, struct, time, colorsys
import numpy as np, bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageEnhance
from scipy import ndimage as ND, sparse as SP
from scipy.sparse.csgraph import connected_components
import oggetti as G, banco as B, unita as U
B.FOGLI = False      # le pagine dei libri chiusi: un taglio liscio, le righe dei fogli sono più sottili di un punto
rad = math.radians

# ---------- 1. i pezzi: vertici nello spazio della scena, facce, disegno, materiale ----------
def leggi(me):
    n, l, p = len(me.vertices), len(me.loops), len(me.polygons); co = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); vi = np.empty(l, 'i'); me.loops.foreach_get('vertex_index', vi); ls = np.empty(p, 'i'); me.polygons.foreach_get('loop_start', ls); lt = np.empty(p, 'i'); me.polygons.foreach_get('loop_total', lt); sm = np.empty(p, bool); me.polygons.foreach_get('use_smooth', sm)
    nl = np.empty(l * 3, 'f'); me.corner_normals.foreach_get('vector', nl); uv = np.zeros(l * 2, 'f'); u = next((x for x in me.uv_layers if x.active_render), None)
    if u: u.uv.foreach_get('vector', uv)
    return co.reshape(-1, 3), vi, ls, lt, sm, nl.reshape(-1, 3), uv.reshape(-1, 2)
def scrivi(nome, co, vi, lt, sm, nl=None, uv=None, pz=None, porta=None):
    me = bpy.data.meshes.new(nome); me.vertices.add(len(co)); me.vertices.foreach_set('co', co.astype('f').ravel()); me.loops.add(len(vi)); me.loops.foreach_set('vertex_index', vi.astype('i')); me.polygons.add(len(lt)); me.polygons.foreach_set('loop_start', (np.cumsum(lt) - lt).astype('i')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', sm)
    if uv is not None: me.uv_layers.new(name='UVMap').uv.foreach_set('vector', uv.astype('f').ravel())
    if pz is not None: me.uv_layers.new(name='pz').uv.foreach_set('vector', np.c_[pz[vi], pz[vi] * 0].astype('f').ravel())      # il numero del pezzo viaggia come un disegno: l'alleggerimento conserva solo quelli
    if porta is not None: [me.uv_layers.new(name=n).uv.foreach_set('vector', a.astype('f').ravel()) for n, a in (('n1', porta[:, :2]), ('n2', porta[:, 1:]))]      # anche le normali: così un filo tondo resta tondo
    if nl is not None: me.normals_split_custom_set(nl.tolist())
    return me
def fetta(ls, lt, chi):
    """gli indici dei vertici-angolo delle facce scelte, in fila"""
    a, n = ls[chi], lt[chi]; r = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n); return np.repeat(a, n) + r
def quanti(d, n=1): return n * (6 + 5200 * (d / math.sqrt(n) / 2.4) ** 1.35)      # triangoli concessi a un pezzo, dalla sua misura: quanto se ne vede sullo schermo. n: di quante parti staccate è fatto (i chicchi in una ciotola)
def ritaglia(m): return bool(m and m.node_tree and any(x.type == 'BSDF_PRINCIPLED' and x.inputs['Alpha'].is_linked for x in m.node_tree.nodes))      # erba e foglie di Poly Haven
def parti(vi, ls, lt, nv):
    b = np.arange(len(vi)) + 1; b[ls + lt - 1] = ls; return connected_components(SP.coo_matrix((np.ones(len(vi)), (vi, vi[b])), (nv, nv)), False)[0]
def dividi(bm):
    """spezza le facce grandi: la parte coperta da un altro pezzo si può lasciare fuori dall'atlante"""
    for _ in range(5):
        e = {x for f in bm.faces if f.calc_area() > .05 and len(f.verts) <= 4 for x in f.edges if x.calc_length() > .30}
        if not e: break
        bmesh.ops.subdivide_edges(bm, edges=list(e), cuts=1, use_grid_fill=True)
def area(co, vi, ls, lt):
    a = co[vi]; r = np.arange(len(vi)) + 1; r[ls + lt - 1] = ls; n = np.zeros((len(lt), 3)); np.add.at(n, np.repeat(np.arange(len(lt)), lt), np.cross(a, a[r])); return float(np.linalg.norm(n, axis=1).sum() / 2)
def raccogli():
    """i pezzi dell'oggetto, uniti per materiale e alleggeriti dove le facce sono più di quelle che si vedono"""
    dg = bpy.context.evaluated_depsgraph_get(); P, gr, luci, vetri = [], {}, [], []
    for o in list(G.COLL.objects):
        if o.type != 'MESH' or o.hide_render: continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); M = np.array(o.matrix_world); co, vi, ls, lt, sm, nl, uv = leggi(me)
        if not len(lt): bpy.data.meshes.remove(me); continue
        mi = np.zeros(len(lt), 'i'); me.polygons.foreach_get('material_index', mi); m = [s.material for s in o.material_slots] or [None]; b = np.array(o.data.vertices[0].co if len(o.data.vertices) == 1 else o.bound_box).reshape(-1, 3); w = co @ M[:3, :3].T + M[:3, 3]; d = float(np.linalg.norm(w.max(0) - w.min(0))); nm = m[0].name if m[0] else ''
        if nm.startswith('acceso'): luci.append((nm, w, vi, ls, lt, uv)); bpy.data.meshes.remove(me); continue
        if nm.startswith('lume') and d < .05: c_ = w.mean(0); k_ = max(1.45, .016 / d); w = c_ + (w - c_) * k_; d *= k_      # le stelle: più chiare del bianco dello schermo, nell'immagine ferma sembrano più grandi
        if d < .009 or (d < .06 and area(co, vi, ls, lt) * abs(np.linalg.det(M[:3, :3])) ** (2 / 3) < d * .0065): bpy.data.meshes.remove(me); continue      # più piccolo o più sottile di un punto dello schermo (gli stami dei fiori)
        N = np.linalg.inv(M[:3, :3]).T; nw = nl @ N.T; nw /= np.maximum(np.linalg.norm(nw, axis=1, keepdims=True), 1e-9)
        if np.linalg.det(M[:3, :3]) < 0: r = fetta(ls, lt, np.arange(len(lt))); q = np.repeat(ls + lt - 1, lt) - (np.arange(len(vi)) - np.repeat(ls, lt)); vi, nw, uv = vi[q], nw[q], uv[q]      # specchiato: si rigira il verso delle facce
        if m[0] and m[0].node_tree and any(x.type == 'BSDF_TRANSPARENT' for x in m[0].node_tree.nodes) and any(x.type == 'BSDF_GLOSSY' for x in m[0].node_tree.nodes): vetri.append((w, vi, ls, lt, nw)); bpy.data.meshes.remove(me); continue      # vetro sottile: sul sito è solo un riflesso
        k = len(P); P.append(dict(inv=np.linalg.inv(M), lo=b.min(0), hi=b.max(0), d=d, n=parti(vi, ls, lt, len(co)) if (lt - 2).sum() > quanti(d) and not ritaglia(m[0]) else 1, ombra=o.visible_shadow))
        for j in np.unique(mi):
            mat = m[min(j, len(m) - 1)]; f = np.where(mi == j)[0]; i = fetta(ls, lt, f); u, r = np.unique(vi[i], return_inverse=True); gr.setdefault((mat.name, bool(o.visible_shadow)), []).append((w[u], r.ravel(), lt[f], sm[f], nw[i], uv[i], np.full(len(u), k)))
        bpy.data.meshes.remove(me)
    out = []
    quota = min(1, 36000 / max(1, sum(min(quanti(P[x[6][0]]['d'], P[x[6][0]]['n']), (x[2] - 2).sum()) for q in gr.values() for x in q)))      # un modello non passa i 36.000 triangoli: si scarica in fretta anche a scuola
    for (mat, om), q in gr.items():
        s = np.cumsum([0] + [len(x[0]) for x in q]); co = np.concatenate([x[0] for x in q]); vi = np.concatenate([x[1] + a for x, a in zip(q, s)]); lt, sm, nl, uv, pz = [np.concatenate([x[i] for x in q]) for i in (2, 3, 4, 5, 6)]; tri = int((lt - 2).sum()); ok = sum(min(quanti(P[x[6][0]]['d'], P[x[6][0]]['n']), (x[2] - 2).sum()) for x in q) * (1 if ritaglia(bpy.data.materials.get(mat)) else quota)
        troppi = bool(tri > ok * 1.1 and tri > 300); a = co[vi]; r = np.arange(len(vi)) + 1; ls = np.cumsum(lt) - lt; r[ls + lt - 1] = ls; grandi = (np.linalg.norm(a[r] - a, axis=1) > .45).sum() > 3
        sotto = co[:, 2].min() < -.008
        if troppi or grandi or sotto:
            me = scrivi('g', co, vi, lt, sm, None, uv, pz, nl); bm = bmesh.new(); bm.from_mesh(me)
            if sotto: bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-5, plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)      # quello che entra nella pietra sul sito si vedrebbe attraverso
            if not len(bm.faces): bm.free(); bpy.data.meshes.remove(me); continue
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
            if troppi:
                bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('g', me); bpy.context.scene.collection.objects.link(o); x = o.modifiers.new('d', 'DECIMATE'); x.ratio = ok / tri; x.use_collapse_triangulate = True; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); bpy.data.objects.remove(o); bm = bmesh.new(); bm.from_mesh(me)
            dividi(bm); bm.to_mesh(me); bm.free(); co, vi, ls, lt, sm, _, uv = leggi(me); L = {}
            for n in ('pz', 'n1', 'n2'): q_ = np.empty(len(vi) * 2, 'f'); me.uv_layers[n].uv.foreach_get('vector', q_); L[n] = q_.reshape(-1, 2)
            pz = np.zeros(len(co), 'i'); pz[vi] = np.round(L['pz'][:, 0]); nl = np.c_[L['n1'], L['n2'][:, 1]]; nl /= np.maximum(np.linalg.norm(nl, axis=1, keepdims=True), 1e-6); bpy.data.meshes.remove(me)
        out.append((mat, om, co, vi, lt, sm, nl, uv, pz))
    s = np.cumsum([0] + [len(x[2]) for x in out]); D = dict(co=np.concatenate([x[2] for x in out]), vi=np.concatenate([x[3] + a for x, a in zip(out, s)]).astype('i'), lt=np.concatenate([x[4] for x in out]).astype('i'), sm=np.concatenate([x[5] for x in out]), nl=np.concatenate([x[6] for x in out]), uv=np.concatenate([x[7] for x in out]), pz=np.concatenate([x[8] for x in out]), fm=np.concatenate([np.full(len(x[4]), i) for i, x in enumerate(out)]), mat=[x[0] for x in out], om=[x[1] for x in out], P=P, luci=luci, vetri=vetri)
    D['ls'] = (np.cumsum(D['lt']) - D['lt']).astype('i'); return D

# ---------- 2. che cosa si vede girando l'oggetto, e da che parte ----------
def geometria(D):
    """centro, normale e area di ogni faccia (metodo di Newell)"""
    a = D['co'][D['vi']]; k = np.arange(len(D['vi'])); f = np.repeat(np.arange(len(D['lt'])), D['lt']); suc = k + 1; ult = D['ls'] + D['lt'] - 1; suc[ult] = D['ls']; b = a[suc]; c = np.cross(a, b); n = np.zeros((len(D['lt']), 3)); m = n.copy(); np.add.at(n, f, c); np.add.at(m, f, a); m /= D['lt'][:, None]; ar = np.linalg.norm(n, axis=1) / 2; return m, n / np.maximum(2 * ar, 1e-12)[:, None], ar, f
def guarda(D, cam):
    c, n, ar, fl = geometria(D); pf = D['pz'][D['vi'][D['ls']]]; np_ = len(D['P'])
    q = np.unique(np.c_[np.round(D['co'] * 2e4), D['pz']], axis=0, return_inverse=True)[1].ravel()[D['vi']]; suc = np.arange(len(q)) + 1; suc[D['ls'] + D['lt'] - 1] = D['ls']; e = np.sort(np.c_[q, q[suc]], axis=1); _, inv, cnt = np.unique(e, axis=0, return_inverse=True, return_counts=True); aperto = np.bincount(pf[fl], weights=(cnt[inv.ravel()] == 1), minlength=np_) > 0      # ha un bordo libero: può vedersi da tutte e due le parti
    A = np.bincount(pf, ar, np_); cp = np.stack([np.bincount(pf, ar * c[:, i], np_) for i in range(3)], 1) / np.maximum(A, 1e-12)[:, None]; r = c - cp[pf]; vol = np.bincount(pf, ar * (n * r).sum(1), np_) / np.maximum(np.bincount(pf, ar * np.linalg.norm(r, axis=1), np_), 1e-12)
    T = BVHTree.FromPolygons(D['co'].tolist(), [x.tolist() for x in np.split(D['vi'], D['ls'][1:])]); p0 = np.array(cam['p']); giri = [0] + [s * a for a in range(10, 180, 10) for s in (1, -1)] + [180]; C = [np.array([p0[0] * math.cos(rad(g)) - p0[1] * math.sin(rad(g)), p0[0] * math.sin(rad(g)) + p0[1] * math.cos(rad(g)), p0[2]]) for g in giri]
    visto, lato = np.full(len(c), -1, 'i'), np.zeros(len(c)); v3 = D['co'][D['vi']]; tira = T.ray_cast; chiuso_ok = ~aperto & (abs(vol) > .02)
    for f in range(len(c)):
        a, k = D['ls'][f], D['lt'][f]; Q = [c[f]] + [c[f] * .3 + v3[a + j] * .7 for j in (0, k // 3, 2 * k // 3)]; nf = n[f]; segno = (1 if vol[pf[f]] > 0 else -1) if chiuso_ok[pf[f]] else 0
        for g, o in zip(giri, C):
            s = 1 if (o - Q[0]) @ nf > 0 else -1
            if segno and s != segno: continue
            for x in Q:
                d = o - x; L = math.sqrt(d @ d)
                if tira(Vector(x + nf * s * 6e-4), Vector(d / L), L)[0] is None: visto[f] = abs(g); lato[f] = s; break
            if visto[f] >= 0: break
    voto = np.bincount(pf, ar * lato * np.where(visto >= 0, 1 / (1 + np.maximum(visto, 0) / 20), 0), np_); gira = np.where(chiuso_ok | (abs(vol) > .25), vol < 0, voto < 0)[pf]      # verso: fuori, oppure dove si vede di più
    if gira.any(): i = np.arange(len(D['vi'])); g = np.repeat(gira, D['lt']); r = np.repeat(2 * D['ls'] + D['lt'] - 1, D['lt']) - i; i = np.where(g, r, i); D['vi'], D['uv'] = D['vi'][i], D['uv'][i]; D['nl'] = D['nl'][i] * np.where(g, -1, 1)[:, None]
    vv = np.full(len(D['co']), 999, 'i'); np.minimum.at(vv, D['vi'], np.where(visto >= 0, visto, 999)[fl]); vic = np.full(len(c), 999, 'i'); np.minimum.at(vic, fl, vv[D['vi']]); D['visto'] = np.where(visto >= 0, visto, np.where(vic < 999, vic + 200, -1)); D['ar'], D['fl'], D['pf'] = ar, fl, pf; return D      # chi tocca una faccia che si vede resta: niente fessure

# ---------- 3. i materiali, con le coordinate del pezzo scritte nei vertici ----------
def converti(m):
    m = m.copy(); nt = m.node_tree; N, L = nt.nodes, nt.links; at = {}
    for l in [l for x in N if x.type in ('ATTRIBUTE', 'VERTEX_COLOR') for u in x.outputs for l in u.links]: q = l.to_socket; L.remove(l); q.default_value = (1, 1, 1, 1) if q.type == 'RGBA' else (1, 1, 1) if q.type == 'VECTOR' else 1      # il colore scritto nei vertici si perde unendo i pezzi: nei modelli scaricati è bianco
    if m.name.startswith('carta '):      # una scritta su fondo trasparente: si ritaglia come le foglie, se no il fondo diventa nero
        t, p, o = [next(x for x in N if x.type == k) for k in ('TEX_IMAGE', 'BSDF_PRINCIPLED', 'OUTPUT_MATERIAL')]
        if (pixel(t.image)[..., 3] < .5).mean() > .02: L.new(t.outputs[1], p.inputs['Alpha']); L.new(p.outputs[0], o.inputs[0])
    def attr(n):
        if n not in at: at[n] = N.new('ShaderNodeAttribute'); at[n].attribute_name = n
        return at[n].outputs['Vector']
    for t in [x for x in N if x.type == 'TEX_COORD']:
        for nome, a in (('Object', 'oc'), ('Generated', 'og')):
            for l in list(t.outputs[nome].links): L.new(attr(a), l.to_socket)
    def V(op, a, b=None, s=None):
        x = N.new('ShaderNodeVectorMath'); x.operation = op; L.new(a, x.inputs[0])
        if b is not None: (L.new(b, x.inputs[1]) if hasattr(b, 'links') else setattr(x.inputs[1], 'default_value', b))
        if s is not None: L.new(s, x.inputs['Scale'])
        return x.outputs['Value' if op == 'DOT_PRODUCT' else 'Vector']
    def F(op, a, b=0.0, c=0.0):
        x = N.new('ShaderNodeMath'); x.operation = op
        for i, y in enumerate((a, b, c)): (L.new(y, x.inputs[i]) if hasattr(y, 'links') else setattr(x.inputs[i], 'default_value', y))
        return x.outputs[0]
    pesi = None
    for t in [x for x in N if x.type == 'TEX_IMAGE' and x.projection == 'BOX']:      # la proiezione a scatola segue gli assi del pezzo: tre letture pesate sulla sua normale
        co = t.inputs[0].links[0].from_socket
        if not pesi:
            n = attr('on'); v = V('ABSOLUTE', n); v = V('MULTIPLY', v, v); v = V('MULTIPLY', v, v); k = F('DIVIDE', 1.0, V('DOT_PRODUCT', v, (1, 1, 1))); w = N.new('ShaderNodeSeparateXYZ'); L.new(V('SCALE', v, s=k), w.inputs[0]); sn = N.new('ShaderNodeSeparateXYZ'); L.new(n, sn.inputs[0]); sc = N.new('ShaderNodeSeparateXYZ'); L.new(co, sc.inputs[0]); pesi = []
            for i, (seg, u, v_) in enumerate(((F('SIGN', sn.outputs[0]), 1, 2), (F('SIGN', F('MULTIPLY', sn.outputs[1], -1.0)), 0, 2), (F('SIGN', F('MULTIPLY', sn.outputs[2], -1.0)), 1, 0))):
                c = N.new('ShaderNodeCombineXYZ'); L.new(F('MULTIPLY_ADD', sc.outputs[u], seg, F('MULTIPLY_ADD', seg, -.5, .5)), c.inputs[0]); L.new(sc.outputs[v_], c.inputs[1]); pesi.append((c.outputs[0], w.outputs[i]))
        s = None
        for c, w in pesi: q = N.new('ShaderNodeTexImage'); q.image = t.image; L.new(c, q.inputs[0]); y = V('SCALE', q.outputs[0], s=w); s = y if s is None else V('ADD', s, y)
        for l in list(t.outputs[0].links): L.new(s, l.to_socket)
        N.remove(t)
    if m.name.startswith('fiamma vera'): o = next(x for x in N if x.type == 'OUTPUT_MATERIAL'); L.new(next(x for x in N if x.type == 'EMISSION').outputs[0], o.inputs[0])
    return m
def brilla(nome):
    """chi fa luce da sé (fiamme, finestre accese, paesaggi) resta uguale mentre gira: il sito non gli sposta la luce"""
    m = bpy.data.materials.get(nome); return bool(m and m.node_tree and any(x.type == 'EMISSION' or (x.type == 'BSDF_PRINCIPLED' and not x.inputs['Emission Strength'].is_linked and x.inputs['Emission Strength'].default_value > .3) for x in m.node_tree.nodes))
def metallo(s):
    """il colore e la ruvidità medi di un metallo con la superficie vera (ferro, ruggine, bronzo antico): se no, girando, sembra cromato"""
    d = B.PH + 't/' + s[0] + '/'; leggi = lambda f, q: np.asarray(Image.open(d + f).convert(q).resize((96, 96)), float) / 255; a = leggi('diff.jpg', 'RGB').reshape(-1, 3)[::7]; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    c = np.mean([colorsys.hsv_to_rgb(h, min(1, x * s[3]), v * s[4]) for h, x, v in (colorsys.rgb_to_hsv(*p) for p in a)], 0) * (G.lin(s[2])[:3] if s[2] else 1); return [*c, leggi('rough.jpg', 'L').mean() * s[6]]
def lucido(nome):
    """che cosa resta vivo sul sito: il colore del riflesso e la ruvidità (di metalli, smalti e vetri)"""
    n = nome.split('.')[0]; n = n[4:].split('ril-')[0].replace('None', '') if n.startswith('mon ') else n; s = B.SUP.get(n)
    if s and s[5] >= .45: return metallo(s)
    if s: c, me, ru = G.lin(s[2]) if s[2] else (.5, .5, .5), s[5], .55 * s[6]; c = [min(1, x * s[4] * .55) for x in c]
    elif n in G.MAT: c, me, ru = G.lin(G.MAT[n][0]), G.MAT[n][1], G.MAT[n][2]
    elif n.startswith(('vetr', 'cristallo', 'olio', 'acqua')): c, me, ru = (0, 0, 0), 0, .04
    else: c, me, ru = (0, 0, 0), 0, .8
    if me >= .45: return [*c, max(.55 if G.ORA == '2-5' else .06, ru)]      # le tessere d'oro del mosaico sono piatte: se specchiano diventano nere tutte insieme
    return [.045] * 3 + [ru] if ru <= .30 else [0, 0, 0, .996]

# ---------- 4. l'atlante: dove finisce ogni faccia ----------
def distendi(D, lato):
    vis = D['visto'] >= 0; me = scrivi('uv', D['co'], D['vi'], D['lt'], D['sm']); u = me.uv_layers.new(name='atlante'); o = bpy.data.objects.new('uv', me); bpy.context.scene.collection.objects.link(o); vl = bpy.context.view_layer; [x.select_set(False) for x in vl.objects if x.select_get()]; vl.objects.active = o; o.select_set(True); ts = bpy.context.scene.tool_settings; ts.mesh_select_mode = (False, False, True); ts.use_uv_select_sync = True
    def scegli(): me.polygons.foreach_set('select', vis); bpy.ops.object.mode_set(mode='EDIT')
    scegli(); bpy.ops.uv.smart_project(angle_limit=rad(62), margin_method='FRACTION', island_margin=.0005, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); uv = np.empty(len(D['vi']) * 2, 'f'); me.uv_layers['atlante'].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 2).astype(float)
    # le isole: angoli con lo stesso vertice e lo stesso posto nel disegno
    vl_ = np.repeat(vis, D['lt']); k = np.unique(np.c_[D['vi'], np.round(uv * 1e5).astype(int)], axis=0, return_inverse=True)[1].ravel(); suc = np.arange(len(k)) + 1; suc[D['ls'] + D['lt'] - 1] = D['ls']; n = k.max() + 1; isola = connected_components(SP.coo_matrix((np.ones(len(k)), (k, k[suc])), (n, n)), False)[1][k]; ni = isola.max() + 1
    isola, uv = taglia(D, uv, isola, vis); ni = isola.max() + 1
    ang = D['visto'] % 200; peso = np.where(D['visto'] >= 200, .30, 1) * np.interp(ang, [0, 25, 60, 110, 180], [1, 1, .85, .6, .45]) * np.array([1.5 if m.startswith(('carta ', 'sfondo')) else 1 for m in D['mat']])[D['fm']]; a = D['ar'][D['fl']] / D['lt'][D['fl']] + 1e-9; w = np.bincount(isola, a * peso[D['fl']], ni) / np.bincount(isola, a, ni); c = np.stack([np.bincount(isola, uv[:, i], ni) for i in (0, 1)], 1) / np.bincount(isola, minlength=ni)[:, None]; uv = c[isola] + (uv - c[isola]) * w[isola][:, None]
    me.uv_layers['atlante'].uv.foreach_set('vector', uv.astype('f').ravel()); scegli(); bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', scale=True, margin_method='FRACTION', margin=1.6 / lato, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); uv = np.empty(len(D['vi']) * 2, 'f'); me.uv_layers['atlante'].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 2); uv[~vl_] = -3; D['at'] = uv; bpy.data.objects.remove(o)
    a = uv[vl_]; t = (D['lt'][vis] - 2).sum(); print('   ', 'facce', len(vis), '→', int(vis.sum()), '| triangoli', int(t), '| isole', len(np.unique(isola[vl_])), '| occupato', round(occupato(D, vis), 2), flush=True)
def taglia(D, uv, isola, vis):
    """gli anelli e i fili si tagliano in tratti quasi dritti: stesi interi riempiono il foglio di vuoto e restano sottilissimi"""
    ls, lt, fl = D['ls'], D['lt'], D['fl']; suc = np.arange(len(uv)) + 1; suc[ls + lt - 1] = ls; b = uv[suc]; ar = abs(np.bincount(fl, uv[:, 0] * b[:, 1] - uv[:, 1] * b[:, 0])) / 2; cen = np.stack([np.bincount(fl, uv[:, i]) for i in (0, 1)], 1) / lt[:, None]
    isf = isola[ls].copy(); primo = nuovo = isf.max() + 1; f = np.where(vis)[0]; f = f[np.argsort(isf[f], kind='stable')]; pila = [(x, 0) for x in np.split(f, np.where(np.diff(isf[f]))[0] + 1)]
    while pila:
        f, giro = pila.pop()
        if len(f) < 6 or giro > 5: continue
        p = uv[fetta(ls, lt, f)]; m = p.mean(0); asse = np.linalg.svd(p - m, full_matrices=False)[2]; e = np.ptp((p - m) @ asse.T, axis=0)
        if ar[f].sum() > .3 * e[0] * e[1]: continue
        x = (cen[f] - m) @ asse[0]; k = x > np.median(x)
        if k.any(): isf[f[k]] = nuovo; nuovo += 1; pila += [(f[k], giro + 1), (f[~k], giro + 1)]
    isola = np.repeat(isf, lt); k = np.maximum(isola - primo + 1, 0); return isola, uv + 1.1 * np.stack([(k + 39) // 40, k % 40], 1)
def occupato(D, vis):
    a = D['at']; k = np.arange(len(a)); suc = k + 1; suc[D['ls'] + D['lt'] - 1] = D['ls']; b = a[suc]; return float(abs(np.bincount(D['fl'], a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]))[vis].sum() / 2)

# ---------- 5. la cottura ----------
def monta(D):
    """due oggetti, perché le luci accese non fanno ombra: ognuno con il disegno originale e il posto nell'atlante"""
    mt = {n: converti(bpy.data.materials[n]) for n in dict.fromkeys(D['mat'])}; out = []; L = D['P']; pv = D['pz']; loc = np.empty_like(D['co']); og = loc.copy()
    inv = np.array([p['inv'] for p in L]); lo = np.array([p['lo'] for p in L]); hi = np.array([p['hi'] for p in L]); loc = np.einsum('nij,nj->ni', inv[pv][:, :3, :3], D['co']) + inv[pv][:, :3, 3]; og = (loc - lo[pv]) / np.maximum(hi - lo, 1e-6)[pv]; MT = np.linalg.inv(inv)[:, :3, :3]; on = np.einsum('nji,nj->ni', MT[pv[D['vi']]], D['nl']); on /= np.maximum(np.linalg.norm(on, axis=1, keepdims=True), 1e-9)
    for om in (True, False):
        f = np.where(np.array(D['om'])[D['fm']] == om)[0]
        if not len(f): continue
        i = fetta(D['ls'], D['lt'], f); u, r = np.unique(D['vi'][i], return_inverse=True); me = scrivi('cotto', D['co'][u], r.ravel(), D['lt'][f], D['sm'][f], D['nl'][i], D['uv'][i]); q = me.uv_layers.new(name='atlante'); q.uv.foreach_set('vector', D['at'][i].astype('f').ravel()); me.uv_layers['UVMap'].active_render = True; me.uv_layers.active = me.uv_layers['atlante']
        for n, v in (('oc', loc[u]), ('og', og[u])): me.attributes.new(n, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', v.astype('f').ravel())
        me.attributes.new('on', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', on[i].astype('f').ravel()); usa = np.unique(D['fm'][f]); [me.materials.append(mt[D['mat'][k]]) for k in usa]; me.polygons.foreach_set('material_index', np.searchsorted(usa, D['fm'][f]).astype('i')); o = bpy.data.objects.new('cotto', me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = om; out.append(o)
    return out, mt
def cuoci(obs, img, tipo, campioni, margine=4, **k):
    sc = bpy.context.scene; sc.cycles.samples = campioni; sc.cycles.use_adaptive_sampling = False; vl = bpy.context.view_layer; [x.select_set(False) for x in vl.objects if x.select_get()]
    for o in obs:
        o.select_set(True); vl.objects.active = o
        for m in {s.material for s in o.material_slots}:
            t = m.node_tree.nodes.get('forno') or m.node_tree.nodes.new('ShaderNodeTexImage'); t.name = 'forno'; t.image = img; [setattr(x, 'select', False) for x in m.node_tree.nodes]; t.select = True; m.node_tree.nodes.active = t
    b = sc.render.bake; b.view_from = 'ACTIVE_CAMERA'; bpy.ops.object.bake(type=tipo, margin=margine, margin_type='ADJACENT_FACES', use_clear=True, **k)
def nuova(nome, lato): return bpy.data.images.new(nome, lato, lato, alpha=True, float_buffer=True)
def pixel(img): a = np.empty(img.size[0] * img.size[1] * 4, 'f'); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)
def quieta(img, alb):
    """toglie il rumore dall'atlante con lo stesso filtro delle immagini"""
    s0 = bpy.context.window.scene if bpy.context.window else bpy.context.scene; sc = bpy.data.scenes.new('filtro'); g = bpy.data.node_groups.new('filtro', 'CompositorNodeTree'); sc.compositing_node_group = g; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); i, a, d, o = [g.nodes.new(t) for t in ('CompositorNodeImage', 'CompositorNodeImage', 'CompositorNodeDenoise', 'NodeGroupOutput')]; i.image, a.image = img, alb; g.links.new(i.outputs[0], d.inputs['Image']); g.links.new(a.outputs[0], d.inputs['Albedo']); g.links.new(d.outputs[0], o.inputs[0])
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = img.size; sc.render.use_compositing = True; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; f = bpy.app.tempdir + 'filtro.exr'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '32'; sc.render.filepath = f; bpy.ops.render.render(write_still=True, scene=sc.name); q = bpy.data.images.load(f, check_existing=False); r = pixel(q).copy(); bpy.data.images.remove(q); bpy.data.scenes.remove(sc); return r
def schermo(a, perno=None):
    """dai valori di luce ai colori dello schermo: la stessa curva, lo stesso contrasto e lo stesso colore dell'immagine ferma"""
    h, w = a.shape[:2]; q = bpy.data.images.new('s', w, h, alpha=False, float_buffer=True); b = np.ones((h, w, 4), 'f'); b[..., :3] = a[..., :3]; q.pixels.foreach_set(b.ravel()); f = bpy.app.tempdir + 'schermo.png'; r = bpy.context.scene.render.image_settings; r.file_format = 'PNG'; r.color_mode = 'RGB'; r.color_depth = '8'; q.save_render(f, scene=bpy.context.scene); bpy.data.images.remove(q); im = Image.open(f).convert('RGB')
    return im if perno is None else ImageEnhance.Color(Image.blend(Image.new('RGB', im.size, (perno,) * 3), im, 1.10)).enhance(1.12)
def riempi(im, pieno):
    """i colori delle isole si allargano nei vuoti (niente bordi scuri quando l'immagine si rimpicciolisce), più lontano sfumano: pesa meno"""
    a = np.asarray(im).astype('f4'); d, i = ND.distance_transform_edt(~pieno, return_indices=True); q = [(a * pieno[..., None], pieno.astype('f4')[..., None])]
    while min(q[-1][0].shape[:2]) > 1: c, w = [x[:x.shape[0] // 2 * 2, :x.shape[1] // 2 * 2] for x in q[-1]]; q.append(tuple(sum(x[k::2, l::2] for k in (0, 1) for l in (0, 1)) for x in (c, w)))
    f = q[-1][0] / np.maximum(q[-1][1], 1e-6)
    for c, w in q[-2::-1]: g = np.repeat(np.repeat(f, 2, 0), 2, 1); g = np.pad(g, ((0, c.shape[0] - g.shape[0]), (0, c.shape[1] - g.shape[1]), (0, 0)), 'edge'); f = np.where(w > 0, c / np.maximum(w, 1e-6), g)
    return Image.fromarray((np.where((d < 7)[..., None], a[i[0], i[1]], f)).clip(0, 255).astype('uint8'))
def ritagli(D, mt):
    """le piante hanno il contorno nella trasparenza del disegno: serve anche quello?"""
    return [m for m in mt.values() if any(x.type == 'BSDF_PRINCIPLED' and x.inputs['Alpha'].links for x in m.node_tree.nodes)]
def basamento(obs, lato, camp):
    """quanto l'oggetto scurisce la pietra su cui poggia. Rosso: tutto; verde: solo il contatto, che gira con lui"""
    n = 96; v = [(1.62 * math.cos(2 * math.pi * i / n), 1.62 * math.sin(2 * math.pi * i / n), .0015) for i in range(n)]; me = bpy.data.meshes.new('b'); me.from_pydata(v, [], [tuple(range(n))]); B._uv(me, [(.5 + x / 3.4, .5 + y / 3.4) for x, y, _ in v]); me.attributes.new('oc', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.array(v, 'f').ravel()); me.attributes.new('on', 'FLOAT_VECTOR', 'CORNER').data.foreach_set('vector', np.tile((0, 0, 1), n).astype('f')); me.materials.append(converti(B.mat('pietra'))); o = bpy.data.objects.new('b', me); bpy.context.scene.collection.objects.link(o); im = nuova('b', lato)
    cuoci([o], im, 'COMBINED', camp); a = pixel(im).copy(); bpy.context.scene.world.light_settings.distance = .7; cuoci([o], im, 'AO', camp); c = pixel(im)[..., 0].copy(); [setattr(x, 'hide_render', True) for x in obs]; cuoci([o], im, 'COMBINED', camp); b = pixel(im).copy(); [setattr(x, 'hide_render', False) for x in obs]; bpy.data.objects.remove(o)
    s, t = [ND.gaussian_filter(np.asarray(schermo(x).convert('L'), float) / 255, .8) for x in (a, b)]; r = np.clip((s + .01) / (t + .01), 0, 1); c = ND.gaussian_filter(np.flipud(np.clip(c, 0, 1)) ** .8, .8); y, x = np.mgrid[0:lato, 0:lato]; q = np.hypot((x + .5) / lato - .5, (y + .5) / lato - .5) * 3.4; f = np.clip((1.60 - q) / .10, 0, 1); return Image.fromarray((np.dstack([1 + (r - 1) * f, 1 + (c - 1) * f, np.ones_like(f)]) * 255 + .5).astype('uint8'))

# ---------- 6. il file .glb: una forma sola, i numeri stretti, le immagini in WebP ----------
def glb(file, D, atl, ombra, luci, extra):
    vis = D['visto'] >= 0; f = np.where(vis)[0]; i = fetta(D['ls'], D['lt'], f); lt = D['lt'][f]; co = D['co'][D['vi'][i]][:, [0, 2, 1]] * (1, 1, -1); nl = D['nl'][i][:, [0, 2, 1]] * (1, 1, -1); uv = np.c_[D['at'][i][:, 0], 1 - D['at'][i][:, 1]]; tin = np.array([[0, 0, 0, 1] if m in D.get('pianta', ()) else [0, 0, 0, .992] if brilla(m) else lucido(m) for m in D['mat']])[np.repeat(D['fm'][f], lt)]      # ruvidità 1: solo le piante, che sul sito si ritagliano
    lo, hi = co.min(0), co.max(0); k = float((hi - lo).max()); qp = np.round((co - lo) / k * 65535).astype('<u2'); qn = np.round(nl / np.maximum(np.linalg.norm(nl, axis=1, keepdims=True), 1e-9) * 127).astype('i1'); qu = np.round(np.clip(uv, 0, 1) * 65535).astype('<u2'); qt = np.round(np.clip(tin, 0, 1) ** ([.4545] * 3 + [1]) * 255).astype('u1')
    v = np.zeros(len(qp), np.dtype([('p', '<u2', 3), ('_', '<u2'), ('n', 'i1', 3), ('__', 'i1'), ('u', '<u2', 2), ('t', 'u1', 4)])); v['p'], v['n'], v['u'], v['t'] = qp, qn, qu, qt; un, pr, r = np.unique(v, return_index=True, return_inverse=True); r = r.ravel(); s = np.cumsum(lt) - lt; tri = np.concatenate([np.stack([r[s[lt > k_ + 2]], r[s[lt > k_ + 2] + k_ + 1], r[s[lt > k_ + 2] + k_ + 2]], 1) for k_ in range(int(lt.max()) - 2)]); tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]; tri = tri[np.argsort(tri.min(1), kind='stable')]; _, pr = np.unique(tri.ravel(), return_index=True); ordine = tri.ravel()[np.sort(pr)]; nn = np.empty(len(un), int); nn[ordine] = np.arange(len(ordine)); tri = nn[tri]; un = un[ordine]
    J = dict(asset=dict(version='2.0', generator='forno.py'), extensionsUsed=['KHR_mesh_quantization', 'EXT_texture_webp'], extensionsRequired=['KHR_mesh_quantization', 'EXT_texture_webp'], scene=0, scenes=[dict(nodes=[0])], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], accessors=[], bufferViews=[], buffers=[], extras=extra); buf = bytearray()
    def vista(b, **a):
        while len(buf) % 4: buf.append(0)
        J['bufferViews'].append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b), **a)); buf.extend(b); return len(J['bufferViews']) - 1
    def acc(bv, ct, tipo, n, **a): J['accessors'].append(dict(bufferView=bv, componentType=ct, type=tipo, count=n, **a)); return len(J['accessors']) - 1
    def figura(im, nome, q, **a):
        x = io.BytesIO(); im.save(x, 'WEBP', quality=q, method=6, **a); J['images'].append(dict(bufferView=vista(x.getvalue()), mimeType='image/webp')); J['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); J['materials'].append(dict(name=nome, doubleSided=True, alphaMode='BLEND' if nome.startswith('acceso') else 'OPAQUE', pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(J['textures']) - 1)), extensions=dict(KHR_materials_unlit={}))); return len(J['materials']) - 1, len(x.getvalue())
    J['extensionsUsed'].append('KHR_materials_unlit'); m0, kb = figura(atl, 'cotto', 82, **({'alpha_quality': 60} if atl.mode == 'RGBA' else {})); n = len(un); idx = tri.ravel().astype('<u2' if n < 65536 else '<u4'); w = [vista(np.ascontiguousarray(a).tobytes(), target=34962, byteStride=st) for a, st in ((np.c_[un['p'], np.zeros(n, '<u2')].astype('<u2'), 8), (np.c_[un['n'], np.zeros(n, 'i1')].astype('i1'), 4), (un['u'], 4), (un['t'], 4))]
    pr = dict(attributes=dict(POSITION=acc(w[0], 5123, 'VEC3', n, normalized=True, min=[int(x) for x in un['p'].min(0)], max=[int(x) for x in un['p'].max(0)]), NORMAL=acc(w[1], 5120, 'VEC3', n, normalized=True), TEXCOORD_0=acc(w[2], 5123, 'VEC2', n, normalized=True), COLOR_0=acc(w[3], 5121, 'VEC4', n, normalized=True)), indices=acc(vista(idx.tobytes(), target=34963), 5123 if idx.dtype.itemsize == 2 else 5125, 'SCALAR', len(idx)), material=m0); J['meshes'].append(dict(primitives=[pr])); J['nodes'].append(dict(name='cotto', mesh=0, translation=[float(x) for x in lo], scale=[k] * 3)); nodi = [0]
    def piano(nome, P, U_, im, q, **a):      # quadrati con un'immagine: l'ombra sul basamento, le galassie
        m, x = figura(im, nome, q, **a); P, U_ = np.array(P, '<f4'), np.array(U_, '<f4'); t = np.array([[4 * i, 4 * i + 1, 4 * i + 2, 4 * i, 4 * i + 2, 4 * i + 3] for i in range(len(P) // 4)], '<u2').ravel(); J['meshes'].append(dict(primitives=[dict(attributes=dict(POSITION=acc(vista(P.tobytes(), target=34962), 5126, 'VEC3', len(P), min=P.min(0).tolist(), max=P.max(0).tolist()), TEXCOORD_0=acc(vista(U_.tobytes(), target=34962), 5126, 'VEC2', len(P))), indices=acc(vista(t.tobytes(), target=34963), 5123, 'SCALAR', len(t)), material=m)])); J['nodes'].append(dict(name=nome, mesh=len(J['meshes']) - 1)); nodi.append(len(J['nodes']) - 1)
    piano('ombra', [(-1.7, 0, 1.7), (1.7, 0, 1.7), (1.7, 0, -1.7), (-1.7, 0, -1.7)], [(0, 1), (1, 1), (1, 0), (0, 0)], ombra, 88); g = {}
    for nm, p, vi, ls, lt_, u in luci: g.setdefault(nm.split('.')[0], []).append((p[vi][:, [0, 2, 1]] * (1, 1, -1), np.c_[u[:, 0], 1 - u[:, 1]]))
    for nm, q in g.items(): piano(nm, np.concatenate([x[0] for x in q]), np.concatenate([x[1] for x in q]), acceso(nm), 80, alpha_quality=80)
    if D['vetri']:
        q = np.concatenate([np.c_[w[vi], nw] for w, vi, ls, lt_, nw in D['vetri']])[:, [0, 2, 1, 3, 5, 4]] * (1, 1, -1, 1, 1, -1); s = np.cumsum([0] + [len(x[1]) for x in D['vetri']]); t = np.array([(a + b, a + b + j + 1, a + b + j + 2) for a, x in zip(s, D['vetri']) for b, k_ in zip(x[2], x[3]) for j in range(k_ - 2)]); q, r = np.unique(np.round(q, 4), axis=0, return_inverse=True); t = r.ravel()[t].astype('<u2'); q = q.astype('<f4'); J['materials'].append(dict(name='vetro', doubleSided=True, alphaMode='BLEND', extensions=dict(KHR_materials_unlit={})))
        J['meshes'].append(dict(primitives=[dict(attributes=dict(POSITION=acc(vista(q[:, :3].tobytes(), target=34962), 5126, 'VEC3', len(q), min=q[:, :3].min(0).tolist(), max=q[:, :3].max(0).tolist()), NORMAL=acc(vista(q[:, 3:].tobytes(), target=34962), 5126, 'VEC3', len(q))), indices=acc(vista(t.ravel().tobytes(), target=34963), 5123, 'SCALAR', t.size), material=len(J['materials']) - 1)])); J['nodes'].append(dict(name='vetro', mesh=len(J['meshes']) - 1)); nodi.append(len(J['nodes']) - 1)
    J['scenes'][0]['nodes'] = nodi; J['buffers'] = [dict(byteLength=len(buf))]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); buf += b'\0' * (-len(buf) % 4); open(file, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(buf)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(buf), b'BIN\0') + buf); return n, len(tri), kb
def acceso(nm, lato=320, muro=.14):
    """le galassie: l'immagine come si vede accesa. Sono più chiare del bianco dello schermo: la trasparenza si ricalcola perché sul muro coprano quanto nell'immagine ferma"""
    m = bpy.data.materials[nm]; e = next(x for x in m.node_tree.nodes if x.type == 'EMISSION'); a = pixel(next(x for x in m.node_tree.nodes if x.type == 'TEX_IMAGE').image).copy(); al = a[..., 3:].clip(0, 1); l = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)[..., :3] * e.inputs[1].default_value
    solo, con, dietro = [np.asarray(schermo(x), 'f4') for x in (l * al, l * al + muro * (1 - al), np.full_like(l, muro))]; k = (1 - ((con - solo) / np.maximum(dietro, 1)).mean(-1)).clip(0, 1); im = Image.fromarray((solo / np.maximum(k, .02)[..., None]).clip(0, 255).astype('uint8')); im.putalpha(Image.fromarray((k * 255).astype('uint8'))); return im.resize((lato, lato), Image.LANCZOS)

# ---------- 7. un oggetto dall'inizio alla fine ----------
def inforna(idd, dest, lato, camp):
    t = [time.time()]; P = lambda n: (t.append(time.time()), print('   ', n, round(t[-1] - t[-2], 1), 's', flush=True)); cam = json.load(open(f'{dest}/{idd}-cam.json')); U.nuovo(idd); D = raccogli(); P('pezzi'); guarda(D, cam); P('visto'); distendi(D, lato); P('atlante')
    al = [[round(l.matrix_world.translation.x, 3), round(l.matrix_world.translation.z, 3), round(-l.matrix_world.translation.y, 3), round(l.data.shadow_soft_size / .05, 2)] for l in G.COLL.objects if l.type == 'LIGHT' and l.data.name.startswith('fl')]; U.inquadra(idd); U.nicchia(idd); sc = bpy.context.scene; sc.camera.location = cam['p']; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.max_bounces = 7; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 5; cy.caustics_reflective = cy.caustics_refractive = False; cy.use_denoising = False; vs = sc.view_settings; vs.view_transform = 'AgX'; vs.look = 'AgX - Punchy'; vs.exposure = U.ESP
    obs, mt = monta(D)
    for o in G.COLL.objects:
        if o.type == 'MESH': o.hide_render = True
    im, ab = nuova('atlante', lato), nuova('colore', lato); cuoci(obs, im, 'COMBINED', camp); P('luce'); cuoci(obs, ab, 'DIFFUSE', 4, pass_filter={'COLOR'}); I, C = pixel(im).copy(), pixel(ab).copy(); pieno = I[..., 3] > .5; rit = ritagli(D, mt); v = np.zeros_like(pieno)
    if rit:      # le piante: rosso = quanto è pieno il disegno, verde = qui c'è una pianta, blu = quale. Il forno dà il colore già mescolato al vuoto: si divide
        for m in mt.values():
            N, L = m.node_tree.nodes, m.node_tree.links; e = N.new('ShaderNodeEmission'); u = N.new('ShaderNodeCombineColor'); u.inputs[0].default_value, u.inputs[1].default_value, u.inputs[2].default_value = 1, float(m in rit), (rit.index(m) + 1) / 255 if m in rit else 0; L.new(u.outputs[0], e.inputs[0]); L.new(e.outputs[0], next(x for x in N if x.type == 'OUTPUT_MATERIAL').inputs[0])
            if m in rit: L.new(next(x for x in N if x.type == 'BSDF_PRINCIPLED').inputs['Alpha'].links[0].from_socket, u.inputs[0])
        cuoci(obs, ab, 'EMIT', 16, pass_filter={'EMIT'}); E = pixel(ab).copy(); a, v = E[..., 0], E[..., 1] > .3; pieno = E[..., 3] > .5; chi = np.where(v, np.round(E[..., 2] / np.maximum(E[..., 1], .01) * 255), 0); alfa = np.flipud(np.where(v, a, 1)[tuple(ND.distance_transform_edt(~pieno, return_distances=False, return_indices=True))]); k = np.where(v, np.maximum(a, .15), 1)[..., None]; I[..., :3] /= k; C[..., :3] /= k; pieno &= ~(v & (a < .15)); l = I[..., :3].max(-1) / np.maximum(C[..., :3].max(-1), .004)
        for q in range(1, len(rit) + 1):      # le foglioline più piccole di un punto prendono nero a caso: nessuna scende sotto la metà della luce che ha di solito quella pianta
            z = chi == q; y = l[z & (a > .3) & (l > 1e-3)]
            if len(y): I[z, :3] = np.maximum(I[z, :3], .5 * np.median(y) * C[z, :3])
        for o in obs: bpy.data.objects.remove(o)
        D['pianta'] = {n for n, m in mt.items() if m in rit}; obs, mt = monta(D)
    bpy.context.scene.world.light_settings.distance = .6; cuoci(obs, ab, 'AO', 8); a = ND.gaussian_filter(pixel(ab)[..., 0], 1.6); lu, co_ = I[..., :3].max(-1), C[..., :3].max(-1); pieno &= v | ((lu > .02) & (lu > .5 * co_)) | ((a > .07) & (lu > .002 * np.maximum(co_, .03))); i = ND.distance_transform_edt(~pieno, return_distances=False, return_indices=True); P('nascosto')      # dentro un altro pezzo non arriva luce: prima di pulire il rumore lì si allarga il colore vicino, se no il nero sborda
    for g, x in ((im, I), (ab, C)): g.pixels.foreach_set(x[i[0], i[1]].ravel())
    q = quieta(im, ab); P('filtro'); atl = riempi(schermo(q, cam['perno']), np.flipud(pieno))
    if rit: atl.putalpha(Image.fromarray((alfa.clip(0, 1) * 255).astype('uint8')))
    om = basamento(obs, 320, max(48, camp)); P('basamento'); n, tr, kb = glb(f'{dest}/{idd}.glb', D, atl, om, D['luci'], dict(aloni=al, ritaglio=bool(rit))); atl.convert('RGB').save(f'{dest}/{idd}-atlante.jpg', quality=88); om.save(f'{dest}/{idd}-ombra.png'); print('COTTO', idd, n, 'vertici', tr, 'triangoli', '| atlante', kb // 1024, 'KB | file', os.path.getsize(f'{dest}/{idd}.glb') // 1024, 'KB |', round(time.time() - t[0]), 's', flush=True)
def riflessi(dest, anni=range(1, 6), w=256, h=128):
    """la stanza vista dal centro del basamento, in luce vera: tre strisce, dal riflesso netto a quello sfumato. Valori: radice cubica di luce/40"""
    v = (np.arange(h) + .5) / h; u = (np.arange(w) + .5) / w; la, lo = np.meshgrid((.5 - v) * np.pi, (.5 - u) * 2 * np.pi, indexing='ij'); d = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
    for anno in anni:
        U.azzera(); B.pulito(); U.nicchia(f'0-{anno}'); sc = bpy.context.scene; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'PANO'; c.data.panorama_type = 'EQUIRECTANGULAR'; c.location = (0, -.1, .6); c.rotation_euler = (rad(90), 0, rad(-90)); [setattr(o, 'visible_camera', True) for o in sc.objects if o.type == 'LIGHT']; B.scatta(f'{dest}/r{anno}.png', 4, 10); r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; sc.cycles.samples = 256; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = f'{dest}/r{anno}.exr'; bpy.ops.render.render(write_still=True); q = bpy.data.images.load(f'{dest}/r{anno}.exr'); a = np.flipud(pixel(q)[..., :3]).astype('f8').clip(0, 60); S = [a]
        p = d.reshape(-1, 3).astype('f4'); b = a.reshape(-1, 3) * np.cos(la).reshape(-1, 1)
        for e in (180, 24): o = [];  [o.append((K @ b) / np.maximum(K @ np.cos(la).reshape(-1, 1), 1e-9)) for K in (np.maximum(p[i:i + 2048] @ p.T, 0) ** e for i in range(0, len(p), 2048))]; S.append(np.concatenate(o).reshape(a.shape))
        Image.fromarray((np.clip(np.concatenate(S) / 40, 0, 1) ** (1 / 3) * 255 + .5).astype('uint8')).save(f'{dest}/riflessi-{anno}.webp', quality=88, method=6); print('RIFLESSI', anno, os.path.getsize(f'{dest}/riflessi-{anno}.webp') // 1024, 'KB', flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'riflessi': os.makedirs(sys.argv[2], exist_ok=True); riflessi(sys.argv[2], *([[int(x) for x in sys.argv[3:]]] if sys.argv[3:] else [])); sys.exit()
    dest, lato, camp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for idd in sys.argv[4:]:
        try: inforna(idd, dest, lato, camp)
        except Exception as e: import traceback; print('Error', idd, repr(e)); traceback.print_exc()
