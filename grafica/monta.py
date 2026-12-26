"""Porta nel sito gli oggetti finiti: immagini, nicchie vuote, modelli, riflessi, sagome per il telefono e camere (data/immagini.json).
Uso: python grafica/monta.py <cartella di unita.py e forno.py> [sigle…]   (senza sigle: tutte quelle pronte nella cartella)"""
import json, os, re, shutil, sys
from PIL import Image
import sagome
OGG = sagome.OGG; DATI = sagome.SITO + '/data/immagini.json'
def monta(da, s):
    for f, a, lato, q in (('-f', '', (1200, 800), 80), ('-f', '-m', (720, 480), 76), ('-n-f', '-n', (1200, 800), 78)): Image.open(f'{da}/{s}{f}.png').convert('RGB').resize(lato, Image.LANCZOS).save(f'{OGG}{s}{a}.webp', quality=q, method=6)
    if os.path.exists(f'{da}/{s}.glb'): shutil.copyfile(f'{da}/{s}.glb', f'{OGG}{s}.glb')
    sagome.ritaglia(da, s); c = json.load(open(f'{da}/{s}-cam.json')); riga = json.dumps(s) + ':' + json.dumps({k: c[k] for k in ('p', 'd', 'fov')}, separators=(',', ':')); t = open(DATI, encoding='utf-8').read(); i = t.index('"camere":{'); testa, coda = t[:i], t[i:]
    coda, n = re.subn(r'(?m)^' + re.escape(json.dumps(s)) + r':\{.*?\}', lambda m: riga, coda); coda = coda if n else coda.replace('"camere":{\n', '"camere":{\n' + riga + ',\n', 1); json.loads(testa + coda); open(DATI, 'w', encoding='utf-8').write(testa + coda)
    return {a or 'grande': os.path.getsize(f'{OGG}{s}{a}') // 1024 for a in ('.webp', '-m.webp', '-n.webp', '-s.webp', '.glb') if os.path.exists(f'{OGG}{s}{a}')}
if __name__ == '__main__':
    da = sys.argv[1]; pronte = sorted(re.fullmatch(r'(\d-\d)-cam\.json', x)[1] for x in os.listdir(da) if re.fullmatch(r'\d-\d-cam\.json', x))
    for s in sys.argv[2:] or pronte: print(s, monta(da, s), flush=True)
    for x in os.listdir(da):
        if re.fullmatch(r'riflessi-\d\.webp', x): shutil.copyfile(f'{da}/{x}', OGG + x)
