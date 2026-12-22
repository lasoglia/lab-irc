"""La cappella del Lab: cinque vetrate e il rosone, in Blender (Cycles).
Uso: python cappella.py <inquadratura: larga|sola> <passaggi separati da virgola> <campioni> <scala%> <cartella>
  larga  computer e LIM: tutta la parete, il pavimento e il leggio
  sola   telefono: solo il rosone sulla pietra, senza vetrate e senza pavimento
Passaggi: v1..v5 (la luce di una sola vetrata), rosa, ambiente, giorno, prof (profondità).
La luce che cade sulle superfici arriva da un sole largo (28 gradi): sul pavimento resta un chiarore di colori, non una seconda fila di vetrate."""
import bpy, sys, math, os, json
from mathutils import Vector
from math import pi, sin, cos, sqrt
A = sys.argv[1:]
INQ, PASS, CAMP, SCALA, DEST = A[0], A[1].split(','), int(A[2]), int(A[3]), A[4]
QUI = os.environ.get('LAB_LAVORO', os.path.dirname(os.path.abspath(__file__))) + '/'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
os.makedirs(DEST, exist_ok=True)

# ---------- materiali ----------
def nodi(m): m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); return nt
def pietra(nome, chiaro=(.52, .47, .41), scuro=(.36, .32, .29), ruv=.85, scala=1.0, lastre=None, lucido=0):
    m = bpy.data.materials.new(nome); nt = nodi(m); N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial'); b = N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0], out.inputs[0])
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scala,) * 3; L.new(tc.outputs['Object'], mp.inputs[0])
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 3.2; n1.inputs['Detail'].default_value = 9; L.new(mp.outputs[0], n1.inputs['Vector'])
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 38; n2.inputs['Detail'].default_value = 5; L.new(mp.outputs[0], n2.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72
    r.color_ramp.elements[0].color = (*scuro, 1); r.color_ramp.elements[1].color = (*chiaro, 1); L.new(n1.outputs[0], r.inputs[0])
    col = r.outputs[0]; alt = n2.outputs[0]
    if lastre:
        br = N.new('ShaderNodeTexBrick'); br.offset = .5; br.inputs['Scale'].default_value = 1; br.inputs['Mortar Size'].default_value = lastre[2]; br.inputs['Mortar Smooth'].default_value = .4
        br.inputs['Brick Width'].default_value = lastre[0]; br.inputs['Row Height'].default_value = lastre[1]; br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (.74, .74, .76, 1); br.inputs['Mortar'].default_value = (.40, .38, .37, 1); br.squash = 1.35; br.squash_frequency = 3
        mp2 = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp2.inputs[0]); mp2.inputs['Rotation'].default_value = lastre[3]; L.new(mp2.outputs[0], br.inputs['Vector'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .7
        L.new(col, mx.inputs[6]); L.new(br.outputs[0], mx.inputs[7]); col = mx.outputs[2]
        ma = N.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = -2.2; L.new(br.outputs[1], ma.inputs[0]); L.new(n2.outputs[0], ma.inputs[2]); alt = ma.outputs[0]
    L.new(col, b.inputs['Base Color'])
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .35; bu.inputs['Distance'].default_value = .02; L.new(alt, bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    if lucido:
        rr = N.new('ShaderNodeMapRange'); rr.inputs[3].default_value = ruv - lucido; rr.inputs[4].default_value = ruv + .12; L.new(n1.outputs[0], rr.inputs[0]); L.new(rr.outputs[0], b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = ruv
    return m
MURO = pietra('muro', (.56, .50, .43), (.33, .295, .27), .88, .7, lastre=(1.32, .62, .008, (pi / 2, 0, 0)))
LISCIA = pietra('liscia', (.62, .57, .5), (.45, .41, .36), .78, 1.4)
PAV = pietra('pavimento', (.42, .39, .37), (.2, .19, .2), .42, .8, lastre=(1.5, 1.0, .010, (0, 0, .5)), lucido=.22)

def vetro(nome, file, acceso, forza_vista, forza_luce):
    """Vetro: chi guarda vede il disegno acceso; i raggi del sole lo attraversano e portano i colori sul pavimento."""
    m = bpy.data.materials.new(nome); nt = nodi(m); N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial'); im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(QUI + 'vetri/' + file, check_existing=True); im.extension = 'CLIP'
    uv = N.new('ShaderNodeUVMap'); L.new(uv.outputs[0], im.inputs[0])
    lp = N.new('ShaderNodeLightPath'); em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = forza_vista if acceso else 0
    L.new(im.outputs[0], em.inputs[0])
    tr = N.new('ShaderNodeBsdfTransparent')
    if acceso:
        g = N.new('ShaderNodeGamma'); g.inputs[1].default_value = 1.35; L.new(im.outputs[0], g.inputs[0]); L.new(g.outputs[0], tr.inputs[0])
    else: tr.inputs[0].default_value = (0, 0, 0, 1)
    mx = N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); L.new(em.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m
NERO = bpy.data.materials.new('nero'); _n = nodi(NERO); _o = _n.nodes.new('ShaderNodeOutputMaterial'); _d = _n.nodes.new('ShaderNodeBsdfDiffuse'); _d.inputs[0].default_value = (0, 0, 0, 1); _n.links.new(_d.outputs[0], _o.inputs[0])

# ---------- geometria ----------
def ogg(nome, verts, facce, mat, uv=None, liscio=False):
    me = bpy.data.meshes.new(nome); me.from_pydata([Vector(v) for v in verts], [], facce); me.validate(); me.update()
    if uv:
        u = me.uv_layers.new(name='UVMap')
        for lp in me.loops: u.data[lp.index].uv = uv[lp.vertex_index]
    ob = bpy.data.objects.new(nome, me); sc.collection.objects.link(ob); me.materials.append(mat)
    if liscio:
        for p in me.polygons: p.use_smooth = True
    return ob
def arco_punti(cx, z0, w, h_body, n=22, m=0.0):
    """contorno di una lancetta (dal basso a sinistra, su, giù): arco acuto equilatero"""
    r = w; pts = [(cx - w / 2 - m, z0 - m)]
    zs = z0 + h_body
    R = r + m
    a_top = math.acos((w / 2) / R)
    for i in range(n + 1):
        a = pi - (a_top) * i / n if False else pi - i / n * (pi - (pi - a_top))
        pts.append((cx + w / 2 + R * cos(a), zs + R * sin(a)))
    sx = [(2 * cx - x, z) for x, z in reversed(pts[1:-1])]
    return pts + sx + [(cx + w / 2 + m, z0 - m)]

LW, LB = 1.06, 1.06 * (2024 - 440 * .866) / 440     # larghezza e parte dritta delle vetrate (stesse proporzioni del disegno)
LH = 1.06 * 2024 / 440
PASSO, Z0 = 1.56, .98
CX = [(i - 2) * PASSO for i in range(5)]
RR, RZ = 1.86, Z0 + LH + 2.36                       # rosone
SP = .62                                            # spessore del muro (sguancio)
SOLA = INQ == 'sola'                                # solo il rosone: la parete sotto è piena
BASSO = -2.2 if SOLA else 0                         # e il pavimento resta fuori dall'inquadratura

import bmesh
def muro():
    """parete piena con i fori (booleana su un parallelepipedo)"""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, SP / 2 + .001, 6 + BASSO / 2)); w = bpy.context.object; w.scale = (26, SP, 12.6 - BASSO); bpy.ops.object.transform_apply(scale=True); w.data.materials.append(MURO)
    tagli = []
    for cx in [] if SOLA else CX:
        a = arco_punti(cx, Z0, LW, LB, m=.20); b = arco_punti(cx, Z0, LW, LB, m=.0); n = len(a)
        v = [(x, -.05, z) for x, z in a] + [(x, SP * .72, z) for x, z in b] + [(x, SP + .3, z) for x, z in b]
        f = [tuple(range(n))[::-1], tuple(range(2 * n, 3 * n))]
        for k in range(2):
            for i in range(n): j = (i + 1) % n; f.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
        tagli.append(ogg('t', v, f, LISCIA))
    n = 96
    v = [(( RR + .30) * cos(2 * pi * i / n), -.05, RZ + (RR + .30) * sin(2 * pi * i / n)) for i in range(n)] + [(RR * cos(2 * pi * i / n), SP * .72, RZ + RR * sin(2 * pi * i / n)) for i in range(n)] + [(RR * cos(2 * pi * i / n), SP + .3, RZ + RR * sin(2 * pi * i / n)) for i in range(n)]
    f = [tuple(range(n)), tuple(range(2 * n, 3 * n))[::-1]]
    for k in range(2):
        for i in range(n): j = (i + 1) % n; f.append((k * n + j, k * n + i, (k + 1) * n + i, (k + 1) * n + j))
    tagli.append(ogg('t', v, f, LISCIA))
    for t in tagli:
        bm = bmesh.new(); bm.from_mesh(t.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(t.data); bm.free()
        md = w.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = t; md.solver = 'EXACT'
        bpy.context.view_layer.objects.active = w; bpy.ops.object.modifier_apply(modifier=md.name); bpy.data.objects.remove(t, do_unlink=True)
    return w
muro()

def cornice(pts, raggio, mat, y=-.02, chiuso=False, nome='cornice'):
    cu = bpy.data.curves.new(nome, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = raggio; cu.bevel_resolution = 5
    s = cu.splines.new('POLY'); s.points.add(len(pts) - 1)
    for i, (x, z) in enumerate(pts): s.points[i].co = (x, y, z, 1)
    s.use_cyclic_u = chiuso; ob = bpy.data.objects.new(nome, cu); sc.collection.objects.link(ob); cu.materials.append(mat); return ob
def lathe(profilo, x, y, mat, n=28, nome='tornito'):
    v = [(x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z) for r, z in profilo for i in range(n)]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(profilo) - 1) for i in range(n)]
    return ogg(nome, v, f + [tuple(range(n))[::-1], tuple(range((len(profilo) - 1) * n, len(profilo) * n))], mat, liscio=True)

for cx in [] if SOLA else CX:
    p = arco_punti(cx, Z0, LW, LB, m=.27); cornice(p[1:-1], .045, LISCIA)
    p = arco_punti(cx, Z0, LW, LB, m=.36); cornice(p[1:-1], .028, LISCIA, y=-.005)
def cerchio(r, n=128): return [(r * cos(2 * pi * i / n), RZ + r * sin(2 * pi * i / n)) for i in range(n)]
cornice(cerchio(RR + .38), .07, LISCIA, chiuso=True); cornice(cerchio(RR + .53), .035, LISCIA, y=-.005, chiuso=True)
# colonnine tra le finestre, con base e capitello
for i in range(0 if SOLA else 6):
    x = (i - 2.5) * PASSO; zc = Z0 + LB
    lathe([(.13, Z0 - .34), (.13, Z0 - .24), (.10, Z0 - .20), (.115, Z0 - .15), (.072, Z0 - .10), (.066, zc - .18), (.082, zc - .16), (.074, zc - .12), (.13, zc + .06), (.15, zc + .08), (.15, zc + .15)], x, -.13, LISCIA)
# davanzale e cornice marcapiano
def scatola(x0, x1, y0, y1, z0, z1, mat, sm=.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); o = bpy.context.object; o.scale = (x1 - x0, y1 - y0, z1 - z0); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mat)
    if sm: b = o.modifiers.new('b', 'BEVEL'); b.width = sm; b.segments = 3
    return o
if not SOLA:
    scatola(-13, 13, -.34, 0, Z0 - .50, Z0 - .34, LISCIA); scatola(-13, 13, -.22, 0, Z0 - .60, Z0 - .50, LISCIA)
    scatola(-13, 13, -.14, 0, Z0 + LH + .20, Z0 + LH + .30, LISCIA)
scatola(-13, 13, -.10, 0, BASSO, BASSO + .28, LISCIA)
# pilastro a fascio a sinistra e a destra, costoloni della volta
for sx in (-1, 1):
    X = sx * 5.15
    for dx, dy, r in [(0, -.35, .20), (-.26, -.18, .13), (.26, -.18, .13), (-.40, -.02, .08), (.40, -.02, .08), (0, -.02, .3)]:
        lathe([(r * 1.7, BASSO), (r * 1.7, BASSO + .16), (r * 1.25, BASSO + .24), (r * 1.4, BASSO + .32), (r, BASSO + .42), (r, 7.0), (r * 1.2, 7.05), (r * 1.1, 7.12), (r * 1.7, 7.42), (r * 1.7, 7.55)], X + dx, dy, LISCIA)
    # costoloni
    for (ex, ey) in [(0, -7.5), (-sx * 5.15, -4.4), (-sx * 5.15, -.2)]:
        pts = []
        for k in range(25):
            t = k / 24; a = t * pi / 2
            pts.append((X + (ex if ex else 0) * (1 - cos(a)) if ex else X, -.3 + (ey + .3) * (1 - cos(a)), 7.5 + 4.6 * sin(a)))
        cu = bpy.data.curves.new('costa', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .12; cu.bevel_resolution = 4; s = cu.splines.new('POLY'); s.points.add(24)
        for k, q in enumerate(pts): s.points[k].co = (*q, 1)
        ob = bpy.data.objects.new('costa', cu); sc.collection.objects.link(ob); cu.materials.append(LISCIA)
# pavimento, pareti e volta (servono a far rimbalzare la luce)
ogg('pavimento', [(-13, SP, BASSO), (13, SP, BASSO), (13, -22, BASSO), (-13, -22, BASSO)], [(0, 1, 2, 3)][::1], PAV)
scatola(-13.4, -13, -22, .6, BASSO, 13, MURO, 0); scatola(13, 13.4, -22, .6, BASSO, 13, MURO, 0)
scatola(-13.4, 13.4, -22, .6, 12.4, 12.8, MURO, 0); scatola(-13.4, 13.4, -22.4, -22, BASSO, 13, MURO, 0)
# un gradino e un leggio con il libro aperto: il laboratorio
if not SOLA: scatola(-4.2, 4.2, -1.9, -.1, 0, .16, LISCIA, .03)
LEGNO = pietra('legno', (.22, .115, .055), (.11, .052, .026), .5, 1.0)
PAG = pietra('pagina', (.86, .80, .68), (.80, .73, .60), .8, 2)
def leggio(x, y, rot):
    pre = set(bpy.data.objects)
    lathe([(.26, 0), (.26, .05), (.20, .09), (.055, .16), (.045, .5), (.07, .55), (.045, .6), (.045, 1.0), (.09, 1.06)], 0, 0, LEGNO)
    t = scatola(-.40, .40, -.28, .28, -.022, .022, LEGNO, .012); t.location = (0, 0, 1.15); t.rotation_euler = (math.radians(24), 0, 0)
    b = scatola(-.40, .40, -.30, -.262, -.02, .055, LEGNO, .01); b.location = (0, 0, 1.15); b.rotation_euler = (math.radians(24), 0, 0); b.location = Vector((0, 0, 1.15))
    n = 14; v, f = [], []
    for s in (-1, 1):
        o = len(v)
        for i in range(n + 1):
            u = i / n; z = .03 + .055 * sin(pi * min(1, u * 1.25) ** .8) * (1 - u * .55)
            v += [(s * .345 * u, -.225, z), (s * .345 * u, .225, z)]
        for i in range(n): q = (o + 2 * i, o + 2 * i + 2, o + 2 * i + 3, o + 2 * i + 1); f.append(q if s > 0 else q[::-1])
    L_ = ogg('libro', v, f, PAG, liscio=True); L_.location = (0, 0, 1.15); L_.rotation_euler = (math.radians(24), 0, 0)
    so = L_.modifiers.new('s', 'SOLIDIFY'); so.thickness = -.028
    e = bpy.data.objects.new('leggio', None); sc.collection.objects.link(e)
    for ob in set(bpy.data.objects) - pre - {e}: ob.parent = e
    e.location = (x, y, .0); e.rotation_euler = (0, 0, rot); return e
if not SOLA: leggio(2.55, -4.6, math.radians(200))

# ---------- vetri ----------
VETRI = {}
for i, cx in enumerate([] if SOLA else CX):
    p = arco_punti(cx, Z0, LW, LB, n=40); y = SP * .74
    uv = [((x - cx) / LW + .5, (z - Z0) / LH) for x, z in p]
    VETRI[f'v{i+1}'] = ogg(f'vetro{i+1}', [(x, y, z) for x, z in p], [tuple(range(len(p)))], NERO, uv)
n = 96; p = [(RR * cos(2 * pi * i / n), RZ + RR * sin(2 * pi * i / n)) for i in range(n)]
VETRI['rosa'] = ogg('vetrorosa', [(x, SP * .74, z) for x, z in p], [tuple(range(n))], NERO, [(x / RR / 2 + .5, (z - RZ) / RR / 2 + .5) for x, z in p])

# ---------- luci ----------
def sole(nome, dir_, forza, ang, col=(1, 1, 1)):
    l = bpy.data.lights.new(nome, 'SUN'); l.energy = forza; l.angle = math.radians(ang); l.color = col; o = bpy.data.objects.new(nome, l); sc.collection.objects.link(o)
    o.rotation_euler = Vector(dir_).to_track_quat('-Z', 'Y').to_euler(); return o
VERSO = (0.0, -1, -1.05) if SOLA else (-.30, -1, -1.30)
E = lambda n, v: float(os.environ.get(n, v))
SOLE = sole('sole', VERSO, 24 * E('FORZA', 1.3), E('ANG', 28)); SOLE.visible_volume_scatter = False                          # tocca la pietra: largo, quindi niente disegni sul pavimento
RAGGI = sole('raggi', VERSO, 24 * E('RAGGI', 1), .7); RAGGI.visible_diffuse = RAGGI.visible_glossy = RAGGI.visible_transmission = False   # si vede solo nell'aria: raggi netti
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; BG = w.node_tree.nodes['Background'] if 'Background' in w.node_tree.nodes else w.node_tree.nodes.new('ShaderNodeBackground'); BG.inputs[0].default_value = (0, 0, 0, 1)
def area(nome, loc, verso, sx, sy, forza, col):
    l = bpy.data.lights.new(nome, 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = forza; l.color = col; o = bpy.data.objects.new(nome, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(verso) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; return o
FREDDA = area('fredda', (-3, -15, 9), (0, 0, 3.5), 9, 6, 520, (.62, .72, 1)); CALDA = area('calda', (7.5, -9, 2.2), (0, -1, 1.8), 2, 2, 110, (1, .74, .45))
GIORNO = area('giorno', (0, -15, 11), (0, -1, 4), 16, 9, 3000, (1, .965, .90)); GIORNO2 = area('giorno2', (0, -4, 12), (0, -4, 0), 16, 9, 700, (1, .965, .90))

# ---------- camera ----------
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
if not SOLA:
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1200; cam.lens = 24.5; cam.sensor_width = 36
    co.location = (-3.9, -12.6, 2.15); tgt = Vector((-2.35, 0, 2.15)); cam.shift_y = .113
    co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler()
else:
    larg, z0, z1, occhio, dist = 9.6, -.6, 12.0, 4.6, 15   # larghezza inquadrata, dal basso all'alto, altezza dell'occhio, distanza
    sc.render.resolution_x = 1200; sc.render.resolution_y = round(1200 * (z1 - z0) / larg); cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = 36 * dist / larg
    co.location = (0, -dist, occhio); co.rotation_euler = (pi / 2, 0, 0); cam.shift_y = ((z0 + z1) / 2 - occhio) / larg
sc.render.resolution_percentage = SCALA

# ---------- render ----------
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = CAMP; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 7; cy.diffuse_bounces = 5; cy.transparent_max_bounces = 8; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6
sc.render.threads_mode = 'AUTO'; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'
FILE = {f'v{i}': f'anno-{i}.png' for i in range(1, 6)}; FILE['rosa'] = 'rosone.png'
import time
if os.environ.get('ARIA', '1') == '1':
    vm = bpy.data.materials.new('aria'); nt = nodi(vm); vo = nt.nodes.new('ShaderNodeOutputMaterial'); vs = nt.nodes.new('ShaderNodeVolumeScatter'); vs.inputs['Density'].default_value = float(os.environ.get('DENS', '.026')); vs.inputs['Anisotropy'].default_value = .55; nt.links.new(vs.outputs[0], vo.inputs['Volume'])
    a_ = scatola(-12.9, 12.9, -21.9, -.02, BASSO + .002, 12.3, vm, 0); cy.volume_bounces = 0; cy.volume_step_rate = 1
def imposta(quale):
    for k, ob in VETRI.items():
        acc = quale == k
        ob.data.materials[0] = vetro('vetro_' + k, FILE[k], acc, .95 if k != 'rosa' else .8, 1) if acc else NERO
    if 'a_' in globals(): a_.hide_render = quale not in VETRI   # il pulviscolo serve solo ai raggi
    SOLE.hide_render = RAGGI.hide_render = quale not in VETRI
    FREDDA.hide_render = CALDA.hide_render = quale != 'ambiente'; GIORNO.hide_render = GIORNO2.hide_render = quale != 'giorno'
if 'aree' in PASS:
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update(); out = {}
    for i, cx in enumerate([] if SOLA else CX): out[f'v{i+1}'] = [[round(q.x, 4), round(1 - q.y, 4)] for q in (wc(sc, co, Vector((x, -.02, z))) for x, z in arco_punti(cx, Z0, LW, LB, n=6, m=.12))]
    out['rosa'] = [[round(q.x, 4), round(1 - q.y, 4)] for q in (wc(sc, co, Vector((RR * cos(2 * pi * i / 24), -.02, RZ + RR * sin(2 * pi * i / 24)))) for i in range(24))]
    out['centro'] = [round(v, 4) for v in (lambda q: (q.x, 1 - q.y))(wc(sc, co, Vector((0, 0, RZ))))]
    json.dump(out, open(f'{DEST}/aree-{INQ}.json', 'w')); PASS.remove('aree')
for q in PASS:
    t = time.time()
    if q == 'prof':
        imposta('nulla'); vl = bpy.context.view_layer; vl.use_pass_z = True
        m = bpy.data.materials.new('prof'); nt = nodi(m); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); c = nt.nodes.new('ShaderNodeCameraData'); mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs[1].default_value = 3; mr.inputs[2].default_value = 16; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; nt.links.new(c.outputs['View Z Depth'], mr.inputs[0]); nt.links.new(mr.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])
        vl.material_override = m; cy.samples = 8; cy.use_denoising = False
    else: imposta(q)
    sc.render.filepath = f'{DEST}/{INQ}-{q}.exr'; bpy.ops.render.render(write_still=True)
    if q == 'prof': bpy.context.view_layer.material_override = None; cy.samples = CAMP; cy.use_denoising = True
    print('FATTO', INQ, q, round(time.time() - t, 1), 's', flush=True)
