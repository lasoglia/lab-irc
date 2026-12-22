"""EXR della cappella → immagini leggere per il sito (una per luce) + le due immagini ferme.
Uso: python passaggi.py <cartella degli EXR> <inquadratura=larghezza> [altre…]     per esempio: larga=1680 sola=1500
Dove scrive: assets/cappella/ e data/cappella.json di questo sito, o della cartella in LAB_USCITA."""
import sys, json, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from somma import leggi, tono
from PIL import Image
RADICE = os.environ.get('LAB_USCITA', os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'
O = RADICE + 'assets/cappella/'; os.makedirs(O, exist_ok=True); os.makedirs(RADICE + 'data', exist_ok=True)
F = RADICE + 'data/cappella.json'; J = json.load(open(F)) if os.path.exists(F) else {}
D = sys.argv[1]
for voce in sys.argv[2:]:
    inq, w = voce.split('='); w = int(w); sc, P = {}, {}
    for n in ['ambiente', 'giorno', 'v1', 'v2', 'v3', 'v4', 'v5', 'rosa']:
        f = f'{D}/{inq}-{n}.exr'
        if not os.path.exists(f): print('non c\'è', inq, n); continue        # «sola» ha soltanto il rosone
        x = np.maximum(leggi(f), 0); s = float(np.percentile(x.max(-1), 99.93)); s = min(max(s, .02), 6.0)
        im = Image.fromarray((np.clip(x / s, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)); h = round(w * im.size[1] / im.size[0]); im = im.resize((w, h), Image.LANCZOS)
        im.save(O + f'{inq}-{n}.webp', 'WEBP', quality=78 if n[0] == 'v' else 80, method=6); sc[n] = round(s, 4); P[n] = np.asarray(im, np.float32) / 255
    f = f'{D}/{inq}-prof.exr'; x = np.clip(leggi(f)[..., 0], 0, 1); Image.fromarray((x * 255).astype(np.uint8)).resize((480, round(480 * x.shape[0] / x.shape[1])), Image.LANCZOS).convert('RGB').save(O + f'{inq}-prof.webp', 'WEBP', quality=80)
    lin = lambda n: (P[n] ** 2.2) * sc[n]
    v = sum(lin(n) for n in P if n not in ('ambiente', 'giorno'))
    for nome, t in (('notte', lin('ambiente') * .66 + v * .92), ('di-giorno', lin('giorno') + v * .85)): Image.fromarray((tono(t) * 255).astype(np.uint8)).save(O + f'{inq}-{nome}.webp', 'WEBP', quality=82, method=6)
    J[inq] = dict(img=[w, h], scale=sc, aree=json.load(open(f'{D}/aree-{inq}.json')))
    print(inq, [w, h], sum(os.path.getsize(O + x) for x in os.listdir(O) if x.startswith(inq + '-')) // 1024, 'KB', sc)
json.dump(J, open(F, 'w'), separators=(',', ':'))
