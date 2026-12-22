"""Gli oggetti delle unità senza la nicchia, per l'elenco del telefono: assets/oggetti/<sigla>-s.webp (320x288, fondo trasparente).
Niente di nuovo da calcolare in 3D: il colore viene dall'immagine che c'è già (<sigla>.webp), il contorno esatto dal modello (<sigla>.glb)
visto dalla stessa camera (data/immagini.json, «camere»), e dal bordo si toglie lo sfondo con la nicchia vuota (<sigla>-n.webp).
Uso: python grafica/sagome.py [sigle…]   (senza sigle: tutte)   SITO=cartella del sito   USCITA=dove scrivere"""
import json, os, struct, sys, numpy as np
from PIL import Image, ImageDraw
SITO = os.environ.get('SITO') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OGG = SITO + '/assets/oggetti/'; USCITA = (os.environ.get('USCITA') or OGG).rstrip('/') + '/'
W, H, FITTO = 320, 288, 4   # riquadro finale; quante volte più fitto si disegna il contorno

def triangoli(f):
    """i triangoli del modello, nello spazio di three.js (y in su)"""
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[20 + n + 8:]
    TIPI = {5120: ('i1', 127), 5121: ('u1', 255), 5122: ('<i2', 32767), 5123: ('<u2', 65535), 5125: ('<u4', 1), 5126: ('<f4', 1)}
    def leggi(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t, m = TIPI[a['componentType']]; k = {'SCALAR': 1, 'VEC3': 3}[a['type']]; d = np.dtype(t); passo = v.get('byteStride') or d.itemsize * k
        x = np.ndarray((a['count'], k), d, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (passo, d.itemsize)); return np.maximum(x / m, -1.) if a.get('normalized') else x.astype(float) if k == 3 else x.astype(int)
    def matrice(q):
        if 'matrix' in q: return np.array(q['matrix'], float).reshape(4, 4).T
        x, y, z, w = q.get('rotation', [0, 0, 0, 1]); M = np.eye(4)
        M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(q.get('scale', [1, 1, 1])); M[:3, 3] = q.get('translation', [0, 0, 0]); return M
    fuori = []
    def giu(i, M):
        q = J['nodes'][i]; M = M @ matrice(q)
        for p in J['meshes'][q['mesh']]['primitives'] if 'mesh' in q else []:
            v = leggi(p['attributes']['POSITION']); v = v @ M[:3, :3].T + M[:3, 3]; ix = leggi(p['indices'])[:, 0] if 'indices' in p else np.arange(len(v)); fuori.append(v[ix].reshape(-1, 3, 3))
        for c in q.get('children', []): giu(c, M)
    for r in J['scenes'][J.get('scene', 0)]['nodes']: giu(r, np.eye(4))
    T = np.concatenate(fuori); T[..., 1] = np.maximum(T[..., 1], 0)   # quello che sta sotto il piano d'appoggio non si vede: non deve entrare nel contorno
    return T

def contorno(sigla, cam, w, h):
    """quanto di ogni pixel è coperto dall'oggetto (da 0 a 1)"""
    da = lambda v: np.array([v[0], v[2], -v[1]], float); p, z = da(cam['p']), -da(cam['d']); z /= np.linalg.norm(z); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x)
    T = (triangoli(OGG + ('0-1' if sigla[0] == '0' else sigla) + '.glb') - p) @ np.stack([x, y, z]).T; k = h * FITTO / 2 / np.tan(np.radians(cam['fov']) / 2)
    X, Y = w * FITTO / 2 + T[..., 0] / -T[..., 2] * k, h * FITTO / 2 - T[..., 1] / -T[..., 2] * k; im = Image.new('L', (w * FITTO, h * FITTO)); d = ImageDraw.Draw(im)
    for a, b in zip(X, Y): d.polygon([(a[0], b[0]), (a[1], b[1]), (a[2], b[2])], fill=255)
    return np.asarray(im.resize((w, h), Image.BOX), float) / 255

def ritaglia(sigla, cam):
    O, N = (np.asarray(Image.open(OGG + sigla + s + '.webp').convert('RGB'), float) / 255 for s in ('', '-n')); a = contorno(sigla, cam, O.shape[1], O.shape[0]); al = a[..., None]
    F = np.clip(np.where(al > .02, (O - (1 - al) * N) / np.maximum(al, .02), O), 0, 1); ys, xs = np.where(a > .06); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; w, h = x1 - x0, y1 - y0
    # i pieni (una porta) un poco più piccoli, i sottili (una bilancia, una catena) a tutta misura: così pesano uguale
    s = min((W - 4) / w, (H - 4) / h, *([(.70 * W * H / (w * h)) ** .5] if a[y0:y1, x0:x1].mean() > .45 else [])); n = (max(1, round(w * s)), max(1, round(h * s)))
    P = np.dstack([F * al, a])[y0:y1, x0:x1]; C = [np.asarray(Image.fromarray(P[..., i].astype('f4')).resize(n, Image.LANCZOS)) for i in range(4)]; al = np.clip(C[3], 0, 1)   # si rimpicciolisce col colore già moltiplicato per la trasparenza
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.paste(Image.fromarray((np.dstack([*(np.clip(c / np.maximum(al, 1 / 255), 0, 1) for c in C[:3]), al]) * 255 + .5).astype('uint8'), 'RGBA'), ((W - n[0]) // 2, (H - n[1]) // 2))
    f = USCITA + sigla + '-s.webp'; im.save(f, quality=84, method=6, alpha_quality=90); return n, os.path.getsize(f)

if __name__ == '__main__':
    camere = json.load(open(SITO + '/data/immagini.json'))['camere']; os.makedirs(USCITA, exist_ok=True); tot = 0
    for s in sys.argv[1:] or camere:
        n, b = ritaglia(s, camere[s]); tot += b; print(s, '%dx%d' % n, round(b / 1024, 1), 'KB')
    print('totale', round(tot / 1024), 'KB')
