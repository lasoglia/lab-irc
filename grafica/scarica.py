"""Scarica i modelli, le superfici e i panorami di Poly Haven usati nelle scene (licenza CC0: pubblico dominio, si usano senza obblighi).
Uso: LAB_LAVORO=cartella python scarica.py [nome …]     (senza nomi: tutti quelli citati in banco.py, arredi.py, scene.py e unita.py)
I file finiscono in cartella/ph/m (modelli), cartella/ph/t (superfici) e cartella/ph/h (panorami). Non vanno nel repository: pesano molto e si riscaricano da qui."""
import concurrent.futures as cf, hashlib, json, os, re, sys, urllib.request
QUI = os.path.dirname(os.path.abspath(__file__)); LAV = os.environ.get('LAB_LAVORO', QUI).rstrip('/') + '/ph/'; AG = {'User-Agent': 'static-site-renderer/1.0'}
def prendi(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=AG), timeout=60).read()
        except Exception as e: err = e
    raise err
def elenco(tipo):
    f = LAV + tipo + '.json'
    if not os.path.exists(f): os.makedirs(LAV, exist_ok=True); open(f, 'wb').write(prendi('https://api.polyhaven.com/assets?t=' + tipo))
    return set(json.load(open(f)))
def modello(n, mis='1k'):
    d = LAV + 'm/' + n + '/'; fine = d + n + '.gltf'
    if os.path.exists(fine): return
    g = json.loads(prendi('https://api.polyhaven.com/files/' + n))['gltf'][mis]['gltf']; os.makedirs(d, exist_ok=True)
    for p, x in g['include'].items():
        assert '..' not in p and not p.startswith('/'), p; os.makedirs(os.path.dirname(d + p), exist_ok=True); b = prendi(x['url']); assert hashlib.md5(b).hexdigest() == x['md5'], p; open(d + p, 'wb').write(b)
    open(fine, 'wb').write(prendi(g['url']))
def superficie(n, mis='1k'):
    d = LAV + 't/' + n + '/'
    if os.path.exists(d + 'rough.jpg'): return
    g = json.loads(prendi('https://api.polyhaven.com/files/' + n)); os.makedirs(d, exist_ok=True)
    for k, f in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough')):
        if k in g: open(d + f + '.jpg', 'wb').write(prendi(g[k][mis]['jpg']['url']))
def panorama(n):
    f = LAV + 'h/' + n + '.jpg'
    if os.path.exists(f): return
    g = json.loads(prendi('https://api.polyhaven.com/files/' + n))['tonemapped']; os.makedirs(LAV + 'h', exist_ok=True); b = prendi(g['url']); assert hashlib.md5(b).hexdigest() == g['md5'], n; open(f, 'wb').write(b)
if __name__ == '__main__':
    M, X, H = elenco('models'), elenco('textures'), elenco('hdris'); nomi = sys.argv[1:]
    if not nomi: t = ''.join(open(QUI + '/' + f).read() for f in ('banco.py', 'arredi.py', 'scene.py', 'unita.py', 'oggetti.py') if os.path.exists(QUI + '/' + f)); nomi = [x for x in dict.fromkeys(re.findall(r"'([A-Za-z0-9_]{4,})'", t)) if x in M or x in X] + [x for x in re.findall(r"\('(\w+)', \.\d+, -?\d", t) if x in H]      # gli ultimi sono i panorami oltre le porte (unita.py)
    def uno(n):
        try: (modello if n in M else superficie if n in X else panorama)(n); return n, 'ok'
        except Exception as e: return n, 'ERRORE ' + repr(e)[:160]
    with cf.ThreadPoolExecutor(6) as ex:
        for n, e in ex.map(uno, nomi):
            if e != 'ok': print(n, e)
    print(len(nomi), 'pezzi pronti in', LAV)
