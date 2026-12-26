"""Gli oggetti delle unità senza la nicchia, per l'elenco del telefono: assets/oggetti/<sigla>-s.webp (320x288, fondo trasparente).
Il colore viene dall'immagine che c'è già (<sigla>.webp); il contorno dal disegno trasparente che fa unita.py (<cartella>/<sigla>-a.png);
dal bordo si toglie lo sfondo con la nicchia vuota (<sigla>-n.webp).
Uso: python grafica/sagome.py <cartella> [sigle…]   (senza sigle: tutte)   SITO=cartella del sito   USCITA=dove scrivere"""
import json, os, sys, numpy as np
from PIL import Image
SITO = os.environ.get('SITO') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OGG = SITO + '/assets/oggetti/'; USCITA = (os.environ.get('USCITA') or OGG).rstrip('/') + '/'
W, H = 320, 288   # riquadro finale

def ritaglia(cartella, sigla):
    O, N = (np.asarray(Image.open(OGG + sigla + s + '.webp').convert('RGB'), float) / 255 for s in ('', '-n')); a = np.asarray(Image.open(f'{cartella}/{sigla}-a.png').split()[-1].resize((O.shape[1], O.shape[0]), Image.LANCZOS), float) / 255; al = a[..., None]
    F = np.clip(np.where(al > .02, (O - (1 - al) * N) / np.maximum(al, .02), O), 0, 1); ys, xs = np.where(a > .06); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; w, h = x1 - x0, y1 - y0
    # i pieni (una porta) un poco più piccoli, i sottili (una bilancia, una catena) a tutta misura: così pesano uguale
    s = min((W - 4) / w, (H - 4) / h, *([(.70 * W * H / (w * h)) ** .5] if a[y0:y1, x0:x1].mean() > .45 else [])); n = (max(1, round(w * s)), max(1, round(h * s)))
    P = np.dstack([F * al, a])[y0:y1, x0:x1]; C = [np.asarray(Image.fromarray(P[..., i].astype('f4')).resize(n, Image.LANCZOS)) for i in range(4)]; al = np.clip(C[3], 0, 1)   # si rimpicciolisce col colore già moltiplicato per la trasparenza
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.paste(Image.fromarray((np.dstack([*(np.clip(c / np.maximum(al, 1 / 255), 0, 1) for c in C[:3]), al]) * 255 + .5).astype('uint8'), 'RGBA'), ((W - n[0]) // 2, (H - n[1]) // 2))
    f = USCITA + sigla + '-s.webp'; im.save(f, quality=84, method=6, alpha_quality=90); return n, os.path.getsize(f)

if __name__ == '__main__':
    os.makedirs(USCITA, exist_ok=True); tot = 0
    for s in sys.argv[2:] or json.load(open(SITO + '/data/immagini.json'))['camere']:
        n, b = ritaglia(sys.argv[1], s); tot += b; print(s, '%dx%d' % n, round(b / 1024, 1), 'KB')
    print('totale', round(tot / 1024), 'KB')
