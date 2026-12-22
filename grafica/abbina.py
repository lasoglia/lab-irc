"""Quale smalto va a quale capitolo: grafica/abbinamenti.json → data/smalti.json.
Uso: python grafica/abbina.py            scrive data/smalti.json e dice che cosa manca
In abbinamenti.json ogni lezione («anno|unità|titolo») ha «emblema» (la figura della lezione) e «capitoli» (una figura per capitolo, in ordine).
La «firma» è un conto fatto sui titoli dei capitoli: se il fascicolo cambia capitoli il sito se ne accorge e sceglie le figure dalle parole
dei titoli (PAROLE, in app/src/immagini.js), finché qui non si aggiorna la riga. Lo stesso vale per le lezioni nuove: niente resta vuoto."""
import json, os
R = os.environ.get('SITO') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = R.rstrip('/') + '/'; QUI = os.path.dirname(os.path.abspath(__file__)) + '/'; S = R + 'assets/smalti/'
UNITA = {"1-1": "labirinto", "1-2": "accampamento", "1-3": "libro-stella", "1-4": "bilancia", "1-5": "tavola-rotonda", "2-1": "lente", "2-2": "sepolcro-vuoto", "2-3": "ciotola-oro", "2-4": "lucerna", "2-5": "pesce", "3-1": "catena", "3-2": "chiostro", "3-3": "candela-penna", "3-4": "cattedrale", "3-5": "campana", "4-1": "torchio", "4-2": "regalo", "4-3": "cannocchiale", "4-4": "bussola", "4-5": "fiore-pietra", "5-1": "atomo", "5-2": "finestra", "5-3": "chip", "5-4": "germoglio", "5-5": "covone"}
def firma(capitoli):
    h = 5381; t = '|'.join(capitoli).encode('utf-16-le')
    for i in range(0, len(t), 2): h = ((h * 33) ^ (t[i] | t[i + 1] << 8)) & 0xFFFFFFFF
    s = ''
    while True:
        h, r = divmod(h, 36); s = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + s
        if not h: return s
if __name__ == '__main__':
    schede = json.load(open(R + 'data/schede.json', encoding='utf-8')); unita = json.load(open(R + 'data/immagini.json', encoding='utf-8'))['unita']; A = json.load(open(QUI + 'abbinamenti.json', encoding='utf-8'))
    ALTRO = ('tondo-', 'quadro-', 'iniziale-', 'tralcio', 'cornice'); file = sorted(f[:-5] for f in os.listdir(S) if f.endswith('.webp')); fig = [f for f in file if not f.startswith(ALTRO)]
    D = dict(figure=fig, lettere=[f[9:] for f in file if f.startswith('iniziale-')], unita={k: UNITA.get(v, 'porta-aperta') for k, v in unita.items()}, lezioni={}, capitoli={}); da_fare, manca = [], set()
    for k, s in schede.items():
        a = A.get(k)
        if not a or len(a['capitoli']) != len(s['c']): da_fare.append(k); continue
        D['lezioni'][k] = a['emblema']; D['capitoli'][k] = dict(f=firma(s['c']), z=a['capitoli']); manca |= {x for x in a['capitoli'] + [a['emblema']] if x not in fig}
    manca |= {x for x in D['unita'].values() if x not in fig}
    json.dump(D, open(R + 'data/smalti.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(fig), 'figure,', len(D['capitoli']), 'lezioni abbinate'); print('da abbinare:', da_fare or 'nessuna'); print('figure senza disegno:', sorted(manca) or 'nessuna')
