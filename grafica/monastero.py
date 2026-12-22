"""Un monastero semplificato, ispirato alla pianta di San Gallo: un oggetto per ogni luogo (si accendono uno alla volta nella lezione)."""
import os
import sys, bpy, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = ['x', 'glb', '/tmp', '1', '1']
import oggetti
from oggetti import *
O = oggetti
O.MAT.update(muro=('#e4d6bb', 0, .9, 0, .2), muro2=('#d2bf9c', 0, .9, 0, .2), tetto=('#b4583a', 0, .85, 0, .3), tetto2=('#9c4a33', 0, .85, 0, .3), prato=('#7d9a55', 0, .95, 0, .3), terra=('#b59a6c', 0, .95, 0, .3), grano=('#dcb552', 0, .9, 0, .3), orto=('#5f8a45', 0, .95, 0, .3), acqua=('#4c93b8', 0, .2, 0, 0), buio=('#3a2c24', 0, .9, 0, 0))
bpy.ops.wm.read_factory_settings(use_empty=True); O._m.clear(); O.COLL = bpy.data.collections.new('m'); bpy.context.scene.collection.children.link(O.COLL)
fatti = []
def luogo(nome, f):
    pre = set(O.COLL.objects); f(); nuovi = [o for o in O.COLL.objects if o not in pre]
    for o in nuovi:
        o.data.materials[0] = mat(o['mat'], True)
        b = o.modifiers.get('b')
        if b: b.segments = 1
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F, MI, ms, SM = [], [], [], [], []
    for o in nuovi:
        me = o.evaluated_get(dg).to_mesh(); k = len(V); V += [o.matrix_world @ v.co for v in me.vertices]; m = o.data.materials[0]
        if m not in ms: ms.append(m)
        for p in me.polygons: F.append([k + i for i in p.vertices]); MI.append(ms.index(m)); SM.append(p.use_smooth)
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(v) for v in V], [], F)
    for m in ms: me.materials.append(m)
    for p, i, s in zip(me.polygons, MI, SM): p.material_index = i; p.use_smooth = s
    for o in nuovi: bpy.data.objects.remove(o, do_unlink=True)
    ob = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(ob); fatti.append(ob)
def casa(x, y, w, d, h, t=.22, asse='x', m='muro', tm='tetto', z=0, fin=0, porta=True):
    box(x, y, z, w, d, h, m, 0); L, W = (w, d) if asse == 'x' else (d, w); g = mesh([(-L / 2 - .04, -W / 2 - .05, 0), (L / 2 + .04, -W / 2 - .05, 0), (L / 2 + .04, W / 2 + .05, 0), (-L / 2 - .04, W / 2 + .05, 0), (-L / 2 - .04, 0, t), (L / 2 + .04, 0, t)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)], tm); T(g, (x, y, z + h - .01), (0, 0, 0 if asse == 'x' else 90))
    for i in range(fin):
        u = -.5 + (i + .5) / fin
        for s in (-1, 1): (box(x + u * w, y + s * d / 2, z + h * .45, .05, .012, h * .3, 'buio', 0) if asse == 'x' else box(x + s * w / 2, y + u * d, z + h * .45, .012, .05, h * .3, 'buio', 0))
def albero(x, y, s=1, m='foglia'): cil(x, y, 0, .10 * s, .012, 'legno', n=6); sfera(x, y, .19 * s, .10 * s, m, (1, 1, 1.1), 10)
r = random.Random(3)
luogo('terra', lambda: (box(0, 0, -.12, 7.4, 6.0, .12, 'prato', .05), box(-2.95, -.1, .001, 1.3, .30, .008, 'terra', 0)))
def mura():
    for x, y, w, d in [(0, 2.85, 7.0, .08), (0, -2.85, 7.0, .08), (3.5, 0, .08, 5.75), (-3.5, 1.5, .08, 2.75), (-3.5, -1.7, .08, 2.35)]: box(x, y, 0, w, d, .30, 'muro2', 0)
    for x, y in ((-3.5, 2.85), (3.5, 2.85), (3.5, -2.85), (-3.5, -2.85)): cil(x, y, 0, .44, .15, 'muro2', n=16); lathe([(.19, .44), (.001, .66)], 'tetto2', x, y, 16)
luogo('mura', mura)
def porta():
    casa(-3.5, -.1, .34, .62, .52, .2, 'y', 'muro2'); T(estrudi(tondo(0, 0, .13, .20, 10), -.19, .19, 'buio'), (-3.5, -.1, .0), (0, 0, 90))
luogo('porta', porta)
def chiesa():
    casa(.1, .75, 3.0, .50, 1.02, .34, 'x', fin=9); casa(.1, .75, 2.9, 1.06, .56, .16, 'x', fin=9); casa(1.15, .75, .48, 1.5, 1.02, .32, 'y'); lathe([(.34, 0), (.34, .84), (.36, .86), (.001, 1.12)], 'muro', 1.78, .75, 24); lathe([(.36, .84), (.001, 1.12)], 'tetto', 1.78, .75, 24)
    lathe([(.30, 0), (.30, .62)], 'muro', -1.42, .75, 24); lathe([(.33, .60), (.001, .82)], 'tetto', -1.42, .75, 24)
    for y in (.18, 1.32): lathe([(.17, 0), (.165, 1.35)], 'muro2', -1.72, y, 20); lathe([(.20, 1.33), (.001, 1.75)], 'tetto2', -1.72, y, 20); [box(-1.72 + .165 * cos(a), y + .165 * sin(a), 1.12, .05, .05, .13, 'buio', 0) for a in (0, 1.57, 3.14, 4.71)]
    box(1.15, .75, 1.3, .20, .20, .26, 'muro2', 0); lathe([(.17, 1.55), (.001, 1.95)], 'tetto2', 1.15, .75, 4, False); box(1.15, .75, 1.94, .02, .02, .18, 'oro', 0); box(1.15, .75, 2.03, .09, .02, .02, 'oro', 0)
luogo('chiesa', chiesa)
def chiostro():
    x, y, L = .15, -.52, 1.36; box(x, y, .002, L - .3, L - .3, .012, 'orto', 0); box(x, y, .012, .08, L - .3, .006, 'terra', 0); box(x, y, .012, L - .3, .08, .006, 'terra', 0); lathe([(.07, 0), (.07, .1), (.05, .1), (.05, .06), (.001, .06)], 'marmo', x, y, 14, chiuso=False)
    for q in range(4):
        g = [box(0, -L / 2 + .06, .27, L + .12, .22, .03, 'tetto', 0)]
        for i in range(9): g.append(cil(-L / 2 + .13 + i * (L - .26) / 8, -L / 2 + .15, 0, .27, .014, 'marmo', n=8))
        g.append(box(0, -L / 2 + .15, .24, L - .2, .05, .04, 'marmo', 0)); T(g, (x, y, 0), (0, 0, 90 * q))
    casa(x + L / 2 + .30, y, .46, 1.5, .62, .24, 'y', fin=6); casa(x, y - L / 2 - .30, 1.5, .46, .52, .22, 'x', fin=6); casa(x - L / 2 - .30, y, .46, 1.5, .48, .2, 'y', fin=5)
luogo('chiostro', chiostro)
def libri():
    casa(1.62, 1.72, .78, .54, .84, .26, 'x', fin=4); casa(1.62, 1.72, .80, .56, .02, .02, 'x')
    for k in range(3): box(1.40 + k * .2, 1.38, 0, .10, .07, .07, 'legno', 0)
luogo('libri', libri)
def scuola(): casa(-.35, 2.15, 1.15, .60, .46, .24, 'x', fin=5); casa(-.35, 1.72, .5, .3, .32, .14, 'y'); [box(-.95 + k * .16, 1.62, 0, .09, .05, .05, 'legno', 0) for k in range(3)]
luogo('scuola', scuola)
def infermeria():
    casa(2.72, .55, .34, 1.1, .46, .2, 'y', fin=5); casa(2.72, 1.22, .86, .3, .42, .16, 'x', fin=4); casa(3.05, .75, .28, .72, .38, .15, 'y', fin=3); box(2.95, .75, .002, .2, .6, .01, 'orto', 0)
luogo('infermeria', infermeria)
def erbe():
    box(2.80, 2.12, .001, .95, .78, .010, 'terra', 0)
    for i in range(4):
        for j in range(3): box(2.45 + i * .235, 1.86 + j * .25, .008, .17, .17, .04, 'orto' if (i + j) % 2 else 'fogliachiara', 0); [sfera(2.45 + i * .235 + r.uniform(-.05, .05), 1.86 + j * .25 + r.uniform(-.05, .05), .06, .024, r.choice(['foglia', 'fogliachiara', 'petalo2', 'oro']), n=6) for _ in range(4)]
luogo('erbe', erbe)
def foresteria(): casa(-2.62, 1.25, .95, .60, .50, .24, 'x', fin=4); casa(-2.62, 2.05, .62, .42, .40, .18, 'x', fin=3); box(-2.62, .86, 0, .5, .10, .07, 'legno', 0)
luogo('foresteria', foresteria)
def officine():
    casa(-2.45, -1.95, .80, .52, .46, .22, 'x', fin=3); casa(-1.45, -2.15, .62, .48, .40, .2, 'x', fin=2); casa(-2.45, -1.12, .55, .42, .36, .17, 'y', fin=2); cil(-2.20, -1.12, .40, .22, .05, 'muro2', n=10)
    box(-2.98, -2.05, -.008, .17, 1.45, .016, 'acqua', 0); g = [T(anello(.23, .018, 'legno', 26, 6), (0, 0, dz)) for dz in (-.05, .05)] + [T(box(.0, 0, -.06, .46, .022, .12, 'legno', 0), rot=(0, 0, 45 * k)) for k in range(4)]; T(g, rot=(0, 90, 0)); T(g, (-2.94, -1.95, .22))
luogo('officine', officine)
def campi():
    for i in range(9): box(.15 + i * .135, -2.30, .0, .085, .82, .07, 'grano', 0)
    for i in range(6): box(1.95 + i * .19, -1.35, .0, .11, .66, .035, 'orto', 0); [sfera(1.95 + i * .19, -1.60 + k * .13, .05, .032, 'foglia' if (i + k) % 3 else 'fogliachiara', n=6) for k in range(5)]
    for i in range(4):
        for j in range(3): albero(2.0 + i * .36 + .1 * (j % 2), -2.55 + j * .33, r.uniform(.85, 1.15), 'foglia' if (i + j) % 2 else 'fogliachiara')
    for x, y in [(-.7, -2.3), (-.35, -2.55), (3.1, -.25), (-3.0, .55), (-.1, 2.6), (.6, 2.55), (3.15, 2.7)]: albero(x, y, 1.1)
luogo('campi', campi)
for o in fatti: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(os.environ.get('LAB_LAVORO', '.'), 'monastero.glb'), export_format='GLB', export_apply=True, export_yup=True, export_texcoords=False, export_animations=False)
print('LUOGHI', [o.name for o in fatti])
