"""I fogli scritti che si vedono nelle scene (quaderni, lettere, libri, schermi, monete): ogni voce di C disegna un'immagine.
Le parole sono vere: testi antichi nella loro lingua o frasi prese dalla lezione. Mai nomi di studenti.
I caratteri (Caveat, EB Garamond, Cinzel, Inter, UnifrakturCook: licenza OFL) stanno in LAB_LAVORO/caratteri.
I rilievi delle monete nascono dalle figure degli smalti: LAB_LAVORO=… python carte.py rilievi"""
import os, sys, math, random
from math import sin, cos, pi, atan2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
QUI = os.path.dirname(os.path.abspath(__file__)); LAV = os.environ.get('LAB_LAVORO', QUI).rstrip('/') + '/'
_f = {}
def F(n, s, peso=None):
    k = (n, s, peso)
    if k not in _f:
        f = ImageFont.truetype(LAV + f'caratteri/{n}.ttf', s)
        if peso:
            a = f.get_variation_axes(); f.set_variation_by_axes([peso if (x.get('name') in (b'Weight', 'Weight') or len(a) == 1) else x['default'] for x in a])
        _f[k] = f
    return _f[k]
rad_ = lambda g: g * pi / 180
def rum(w, h, s, seme=1, forza=18):
    """rumore morbido in grigi attorno a 128"""
    r = random.Random(seme); k = max(2, int(s)); im = Image.new('L', (max(2, w // k + 2), max(2, h // k + 2))); im.putdata([int(128 + r.uniform(-forza, forza)) for _ in range(im.size[0] * im.size[1])]); return im.resize((w, h), Image.BICUBIC)
def carta(w, h, col='#efe3c6', eta=.5, seme=1, strappi=0, margine=0):
    """un foglio: fibre, macchie, bordi scuriti; strappi: quanto è mangiato il bordo"""
    im = Image.new('RGB', (w, h), col)
    for s, f in ((3, 10), (24, 16), (120, 26)): im = ImageChops.multiply(im, Image.merge('RGB', [rum(w, h, s, seme + s, f * eta + 3).point(lambda x: min(255, x + 118))] * 3))
    if eta:
        b = Image.new('L', (w, h), 0); d = ImageDraw.Draw(b); m = int(min(w, h) * .05); d.rectangle((m, m, w - m, h - m), fill=255); b = b.filter(ImageFilter.GaussianBlur(m * 1.1)); sc = Image.new('RGB', (w, h), '#9a7440'); im = Image.composite(im, Image.blend(im, ImageChops.multiply(im, sc), min(1, .75 * eta)), b)
    im = im.convert('RGBA')
    if strappi:
        r = random.Random(seme); a = Image.new('L', (w, h), 0); P = []; q = strappi * min(w, h); n = 46
        lati = [((0, 0), (w, 0)), ((w, 0), (w, h)), ((w, h), (0, h)), ((0, h), (0, 0))]; e = q
        for (x0, y0), (x1, y1) in lati:
            for i in range(n): t = i / n; e = max(q * .15, min(q * 1.8, e + r.uniform(-.5, .5) * q)); nx, ny = (0, 1) if y0 == y1 == 0 else (-1, 0) if x0 == x1 == w else (0, -1) if y0 == y1 == h else (1, 0); P.append((x0 + (x1 - x0) * t + nx * e, y0 + (y1 - y0) * t + ny * e))
        ImageDraw.Draw(a).polygon(P, fill=255); im.putalpha(a.filter(ImageFilter.GaussianBlur(1)))
    return im
def righe(t, f, w):
    r, q = [], ''
    for p in t.split():
        if f.getlength((q + ' ' + p).strip()) > w and q: r.append(q); q = p
        else: q = (q + ' ' + p).strip()
    return r + [q]
def testo(im, t, f, x, y, w, col='#2a1c12', passo=1.25, giust=True, fino=None, capo=0):
    """un paragrafo giustificato; restituisce la y finale"""
    d = ImageDraw.Draw(im); R = righe(t, f, w); s = f.size * passo
    for i, q in enumerate(R):
        if fino and y > fino: break
        p = q.split(); X = x + (capo if i == 0 else 0)
        if giust and i < len(R) - 1 and len(p) > 1:
            sp = (w - sum(f.getlength(k) for k in p)) / (len(p) - 1)
            for k in p: d.text((X, y), k, font=f, fill=col); X += f.getlength(k) + sp
        else: d.text((X, y), q, font=f, fill=col)
        y += s
    return y
def a_mano(im, t, x, y, s=40, col='#1d2f7a', seme=1, storto=1.2, f=None):
    """scritto a penna: ogni parola un po' storta"""
    r = random.Random(seme); f = f or F('Caveat', s, 500)
    for p in t.split(' '):
        L = int(f.getlength(p)) + 16; q = Image.new('RGBA', (L, int(s * 1.7)), (0, 0, 0, 0)); ImageDraw.Draw(q).text((6, s * .2), p, font=f, fill=col); q = q.rotate(r.uniform(-storto, storto), Image.BICUBIC); im.alpha_composite(q, (max(0, int(x)), max(0, int(y + r.uniform(-1.5, 1.5) - s * .2)))); x += L - 16 + s * .24
    return x
def cerchio(im, x, y, rx, ry, col, sp=7, seme=1, giri=1.12):
    r = random.Random(seme); d = ImageDraw.Draw(im); a0 = r.uniform(0, 6); P = [(x + rx * (1 + .05 * sin(3 * t + a0) + .03 * i / 70) * cos(t), y + ry * (1 + .05 * cos(2 * t + a0) + .03 * i / 70) * sin(t)) for i, t in enumerate([a0 + 2 * pi * giri * k / 70 for k in range(71)])]; d.line(P, fill=col, width=sp, joint='curve')
def pagina(t, cap=None, titolo=None, w=700, h=980, f=None, col='#2a1c12', rub='#a11d16', carta_='#efe4c9', seme=1, colonne=1, eta=.4, s=30, capcol=None, num=None):
    """una pagina di libro stampato o manoscritto"""
    im = carta(w, h, carta_, eta, seme); d = ImageDraw.Draw(im); f = f or F('EBGaramond', s, 500); m = int(w * .12); y = int(h * .09)
    if titolo: q = F('Cinzel', int(s * 1.25), 600); d.text((w / 2, y), titolo, font=q, fill=rub, anchor='ma'); y += int(s * 2.6)
    W = (w - 2 * m - (colonne - 1) * int(s * 1.2)) / colonne; P = t.split(); X = m
    for c in range(colonne):
        y0 = y
        if c == 0 and cap:
            q = F('Cinzel', int(s * 3.6), 700); b = int(s * 3.75); d.rectangle((X, y0 + 4, X + b, y0 + 4 + b), fill=capcol or rub); d.rectangle((X + 5, y0 + 9, X + b - 5, y0 + b - 1), outline='#e2b04a', width=3); d.text((X + b / 2, y0 + 4 + b / 2), cap, font=q, fill='#f3d690', anchor='mm'); n = 0; k = 3
            while P and n < k:
                r = righe(' '.join(P[:40]), f, W - b - s * .4)[0]; L = len(r.split()); testo(im, r + ' ', f, X + b + s * .4, y0 + n * s * 1.25 + 4, W - b - s * .4, col, giust=False); P = P[L:]; n += 1
            y0 += int(k * s * 1.25) + 8
        while P and y0 < h * .90:
            r = righe(' '.join(P[:60]), f, W); q = r[0]; L = len(q.split()); ult = len(r) == 1; testo(im, q if ult else q + ' ' + r[1], f, X, y0, W, col, fino=y0 + 1) if not ult else testo(im, q, f, X, y0, W, col); P = P[L:]; y0 += s * 1.25
        X += W + s * 1.2
    if num: d.text((w / 2, h * .94), num, font=F('EBGaramond', int(s * .8), 500), fill=col, anchor='mm')
    return im
GENESI = "n principio creavit Deus caelum et terram. Terra autem erat inanis et vacua, et tenebrae erant super faciem abyssi, et spiritus Dei ferebatur super aquas. Dixitque Deus: Fiat lux. Et facta est lux. Et vidit Deus lucem quod esset bona et divisit lucem ac tenebras. Appellavitque lucem diem et tenebras noctem. Factumque est vespere et mane, dies unus. Dixit quoque Deus: Fiat firmamentum in medio aquarum et dividat aquas ab aquis."
CONFESSIONI = "agnus es, Domine, et laudabilis valde: magna virtus tua, et sapientiae tuae non est numerus. Et laudare te vult homo, aliqua portio creaturae tuae. Tu excitas, ut laudare te delectet, quia fecisti nos ad te et inquietum est cor nostrum, donec requiescat in te."
C = {}
def voce(f): C[f.__name__] = f; return f

@voce
def espansione():
    """un foglio a quadretti: le galassie si allontanano, e l'idea di riavvolgere il film (Lemaître)"""
    w, h = 1000, 1240; im = carta(w, h, '#f5f2e8', .10, 31); d = ImageDraw.Draw(im); b, R = '#1f3180', '#a11d16'
    for i in range(0, w, 34): d.line((i, 0, i, h), fill='#bfd0de', width=2)
    for i in range(0, h, 34): d.line((0, i, w, i), fill='#bfd0de', width=2)
    a_mano(im, 'L’universo si espande', 90, 80, 92, '#1c2b6e', 1); x0, y0 = 170, 1010; d.line((x0, y0 + 30, x0, 260), fill=b, width=8); d.line((x0 - 30, y0, 900, y0), fill=b, width=8); d.line((x0 - 22, 292, x0, 256, x0 + 22, 292), fill=b, width=8, joint='curve'); d.line((868, y0 - 22, 904, y0, 868, y0 + 22), fill=b, width=8, joint='curve')
    C_ = [(x0 + 690 * u, y0 - 640 * u ** .62) for u in [k / 40 for k in range(41)]]; d.line(C_, fill=R, width=10, joint='curve')
    for k in (4, 10, 17, 25, 34, 40): x, y = C_[k]; d.ellipse((x - 16, y - 16, x + 16, y + 16), fill='#c9871c', outline=b, width=5)
    a_mano(im, 'distanza', 200, 240, 66, b, 3); a_mano(im, 'tempo', 740, 1040, 66, b, 4); a_mano(im, 'e se torniamo', 480, 740, 74, R, 5); a_mano(im, 'indietro?', 520, 822, 74, R, 6); d.line((560, 940, 270, 962), fill=R, width=7); d.line((302, 938, 266, 962, 306, 984), fill=R, width=7, joint='curve'); return im
@voce
def voto4():
    w, h = 1000, 1400; im = carta(w, h, '#f6f4ec', .08, 3); d = ImageDraw.Draw(im)
    for i in range(0, w, 34): d.line((i, 0, i, h), fill='#b9cfe0', width=2)
    for i in range(0, h, 34): d.line((0, i, w, i), fill='#b9cfe0', width=2)
    d.line((118, 0, 118, h), fill='#d98a8a', width=3); a_mano(im, 'Verifica', 300, 100, 92, '#1c2b6e', 1); b = '#1f3180'; R = '#c3121c'
    for i, t in enumerate(['1)  3x + 7 = 22', '3x = 22 + 7', '3x = 29', '2)  (a + b)² = a² + b²', '3)  2/3 + 1/4 = 3/7', '4)  5 · (2 + 1) = 11', '5)  x² = 49    x = 7', '6)  −3 · (−4) = −12']): a_mano(im, t, 160 + (90 if t.startswith('3x') else 0), 290 + i * 118, 74, b, i + 3)
    for x, y, s in ((600, 425, 1), (820, 650, 1.1), (730, 770, 1), (650, 890, 1), (700, 1125, 1)): d.line((x, y, x + 60 * s, y + 66 * s), fill=R, width=8); d.line((x + 60 * s, y + 4, x, y + 62 * s), fill=R, width=8)
    d.line((250, 498, 560, 490), fill=R, width=6); d.line((180, 730, 640, 722), fill=R, width=6); d.line((180, 1200, 620, 1192), fill=R, width=6); d.text((835, 175), '4', font=F('Caveat', 230, 700), fill=R, anchor='mm'); cerchio(im, 832, 185, 118, 112, R, 10, 2); return im
@voce
def genesi1(): return pagina(GENESI, 'I', 'LIBER GENESIS', seme=2)
@voce
def genesi2(): return pagina(GENESI[1:] + ' ' + GENESI[260:], seme=5, num='II')

# ---------- cieli ----------
def cielo_(w, h, tappe, seme=1, nuvole=.5, stelle=0, tono='#ffffff', orizzonte=None):
    """tappe: [(quota 0 alto … 1 basso, colore)]"""
    hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)); im = Image.new('RGB', (1, h))
    for y in range(h):
        t = y / h; k = max(i for i, (a, _) in enumerate(tappe) if a <= t); a, c = tappe[k]; b, d = tappe[min(k + 1, len(tappe) - 1)]; q = 0 if b == a else (t - a) / (b - a); im.putpixel((0, y), tuple(int(u + (v - u) * q) for u, v in zip(hx(c), hx(d))))
    im = im.resize((w, h))
    if nuvole:
        n = Image.new('L', (w, h), 0)
        for s, f in ((260, 90), (120, 60), (52, 34), (22, 18)): n = ImageChops.add(n, rum(w // 3, h, s // 2, seme + s, f).resize((w, h), Image.BICUBIC).point(lambda x: max(0, x - 128)))
        n = n.point(lambda x: int(min(255, max(0, x - 46) * 2.6) * nuvole)).filter(ImageFilter.GaussianBlur(5)); im = Image.composite(Image.new('RGB', (w, h), tono), im, n)
    if stelle:
        r = random.Random(seme); st = Image.new('RGB', (w, h)); d = ImageDraw.Draw(st)
        for _ in range(stelle): x, y = r.uniform(0, w), h * .72 * r.random() ** 1.2; q = r.choice((.8, .8, 1, 1.3, 1.9, 2.8)); c = r.choice(('#ffffff', '#ffe9c4', '#cfe0ff')); d.ellipse((x - q, y - q, x + q, y + q), fill=c)
        im = ImageChops.screen(ImageChops.screen(im, st.filter(ImageFilter.GaussianBlur(3)).point(lambda x: min(255, x * 3))), st)
    return im.convert('RGBA')
@voce
def cielo_notte(): return cielo_(1900, 1040, [(0, '#050818'), (.35, '#0d1740'), (.62, '#2a2f66'), (.80, '#6a4a70'), (.92, '#a0644e'), (1, '#c98a50')], 3, .10, 900, '#3a4278')
@voce
def cielo_sera(): return cielo_(1900, 1040, [(0, '#1b2a5c'), (.30, '#4a4a86'), (.52, '#b0657a'), (.70, '#e8935a'), (.86, '#ffc777'), (1, '#ffe2a6')], 8, .55, 0, '#ffb98a')
@voce
def cielo_alba(): return cielo_(1900, 1040, [(0, '#3f6da8'), (.35, '#86abcf'), (.60, '#d8cfc4'), (.78, '#f6d3a0'), (1, '#ffe9c2')], 12, .55, 0, '#fff0dc')
@voce
def cielo_tempesta(): return cielo_(1900, 1040, [(0, '#14161f'), (.40, '#2b2c38'), (.68, '#5a4a4c'), (.86, '#a06a48'), (1, '#e09a55')], 21, .75, 0, '#4b4a58')

# ---------- primo anno ----------
def cartellino(t, col, seme=1, w=520, h=640, dis=None):
    im = carta(w, h, col, .15, seme); d = ImageDraw.Draw(im); ink = '#3a2417'; y = 150 if len(t) > 1 else 40
    if len(t) == 1: d.text((w / 2, h * .54), t, font=F('Cinzel', 440, 800), fill='#8e1c10', anchor='mm'); return im
    for i, q in enumerate(t.split('|')): a_mano(im, q, 56, y + i * 112, 108, ink, seme + i)
    for k in range(2): d.line((60, h - 190 + k * 90, w - 60, h - 186 + k * 90), fill='#b59a78', width=4)
    return im
@voce
def nome1(): return cartellino('Mi chiamo…', '#f6e7c8', 1)
@voce
def nome2(): return cartellino('?', '#f3d9a8', 2)
@voce
def nome3(): return cartellino('Vengo|da…', '#f2cdb4', 3)
@voce
def nome4(): return cartellino('So fare…', '#dfe6c4', 4)
@voce
def nome5(): return cartellino('Mi|chiedo…', '#cfe0e6', 5)
@voce
def quaderno():
    im = carta(900, 1200, '#f4eddc', .15, 7); d = ImageDraw.Draw(im)
    for y in range(170, 1150, 62): d.line((60, y, 840, y), fill='#b9c7d6', width=2)
    a_mano(im, 'La domanda dell’anno', 90, 90, 84, '#8e1c10', 2)
    for i, t in enumerate(('Da dove vengo?', 'Che cosa cerco?', 'Chi sono io?')): a_mano(im, t, 110, 262 + i * 186, 92, '#26345f', 4 + i)
    return im
def sagoma(c0, c1, cs, forma, seme):
    """un ritratto senza volto: solo la sagoma"""
    w, h = 800, 1000; im = cielo_(w, h, [(0, c0), (1, c1)], seme, .35, 0, '#fff3dc'); s = Image.new('L', (w, h), 0); d = ImageDraw.Draw(s); d.ellipse((270, 235, 530, 580), fill=255); d.rounded_rectangle((340, 540, 460, 720), 40, fill=255); d.pieslice((90, 660, 710, 1360), 180, 360, fill=255)
    if forma == 'lunghi': d.ellipse((235, 205, 565, 560), fill=255); d.rounded_rectangle((235, 380, 565, 800), 60, fill=255)
    if forma == 'ricci': [d.ellipse((400 + 150 * cos(a) - 62, 330 + 135 * sin(a) - 62, 400 + 150 * cos(a) + 62, 330 + 135 * sin(a) + 62), fill=255) for a in [pi + pi * i / 7 for i in range(8)]]
    if forma == 'cappuccio': d.pieslice((215, 150, 585, 860), 180, 360, fill=255); d.polygon([(215, 500), (585, 500), (650, 800), (150, 800)], fill=255)
    s = s.filter(ImageFilter.GaussianBlur(3)); im.paste(Image.new('RGB', (w, h), cs), (0, 0), s); lu = Image.new('L', (w, h), 0); ImageDraw.Draw(lu).ellipse((-200, -100, 380, 700), fill=70); im.paste(Image.new('RGB', (w, h), '#ffdca0'), (0, 0), ImageChops.multiply(lu.filter(ImageFilter.GaussianBlur(110)), Image.new('L', (w, h), 190))); return im
@voce
def sagoma1(): return sagoma('#6d8f8a', '#c9b98a', '#2b2320', 'lunghi', 4)
@voce
def sagoma2(): return sagoma('#9a5a3c', '#dcb070', '#1f1c2a', 'ricci', 6)
@voce
def sagoma3(): return sagoma('#46567e', '#b0a0a6', '#2a1a16', 'cappuccio', 9)

# ---------- secondo anno ----------
TACITO = "rgo abolendo rumori Nero subdidit reos et quaesitissimis poenis adfecit, quos per flagitia invisos vulgus Chrestianos appellabat. Auctor nominis eius Christus Tiberio imperitante per procuratorem Pontium Pilatum supplicio adfectus erat; repressaque in praesens exitiabilis superstitio rursum erumpebat, non modo per Iudaeam, originem eius mali, sed per urbem etiam, quo cuncta undique atrocia aut pudenda confluunt celebranturque. Igitur primum correpti qui fatebantur, deinde indicio eorum multitudo ingens."
GIOVANNI = "ΕΝ ΑΡΧΗ ΗΝ Ο ΛΟΓΟΣ ΚΑΙ Ο ΛΟΓΟΣ ΗΝ ΠΡΟΣ ΤΟΝ ΘΕΟΝ ΚΑΙ ΘΕΟΣ ΗΝ Ο ΛΟΓΟΣ ΟΥΤΟΣ ΗΝ ΕΝ ΑΡΧΗ ΠΡΟΣ ΤΟΝ ΘΕΟΝ ΠΑΝΤΑ ΔΙ ΑΥΤΟΥ ΕΓΕΝΕΤΟ ΚΑΙ ΧΩΡΙΣ ΑΥΤΟΥ ΕΓΕΝΕΤΟ ΟΥΔΕ ΕΝ Ο ΓΕΓΟΝΕΝ ΕΝ ΑΥΤΩ ΖΩΗ ΗΝ ΚΑΙ Η ΖΩΗ ΗΝ ΤΟ ΦΩΣ ΤΩΝ ΑΝΘΡΩΠΩΝ ΚΑΙ ΤΟ ΦΩΣ ΕΝ ΤΗ ΣΚΟΤΙΑ ΦΑΙΝΕΙ ΚΑΙ Η ΣΚΟΤΙΑ ΑΥΤΟ ΟΥ ΚΑΤΕΛΑΒΕΝ"
PAOLO = "ΠΑΡΕΔΩΚΑ ΓΑΡ ΥΜΙΝ ΕΝ ΠΡΩΤΟΙΣ Ο ΚΑΙ ΠΑΡΕΛΑΒΟΝ ΟΤΙ ΧΡΙΣΤΟΣ ΑΠΕΘΑΝΕΝ ΥΠΕΡ ΤΩΝ ΑΜΑΡΤΙΩΝ ΗΜΩΝ ΚΑΤΑ ΤΑΣ ΓΡΑΦΑΣ ΚΑΙ ΟΤΙ ΕΤΑΦΗ ΚΑΙ ΟΤΙ ΕΓΗΓΕΡΤΑΙ ΤΗ ΗΜΕΡΑ ΤΗ ΤΡΙΤΗ ΚΑΤΑ ΤΑΣ ΓΡΑΦΑΣ"
ANTIOCHIA = "ΟΙ ΑΠΟΣΤΟΛΟΙ ΚΑΙ ΟΙ ΠΡΕΣΒΥΤΕΡΟΙ ΑΔΕΛΦΟΙ ΤΟΙΣ ΚΑΤΑ ΤΗΝ ΑΝΤΙΟΧΕΙΑΝ ΚΑΙ ΣΥΡΙΑΝ ΚΑΙ ΚΙΛΙΚΙΑΝ ΑΔΕΛΦΟΙΣ ΤΟΙΣ ΕΞ ΕΘΝΩΝ ΧΑΙΡΕΙΝ"
LIBELLO = "ΤΟΙΣ ΕΠΙ ΤΩΝ ΘΥΣΙΩΝ ΗΡΗΜΕΝΟΙΣ ΑΕΙ ΘΥΩΝ ΤΟΙΣ ΘΕΟΙΣ ΔΙΕΤΕΛΕΣΑ ΚΑΙ ΝΥΝ ΕΠΙ ΠΑΡΟΝΤΩΝ ΥΜΩΝ ΚΑΤΑ ΤΑ ΠΡΟΣΤΑΧΘΕΝΤΑ ΕΘΥΣΑ ΚΑΙ ΕΣΠΕΙΣΑ ΚΑΙ ΤΩΝ ΙΕΡΕΙΩΝ ΕΓΕΥΣΑΜΗΝ ΚΑΙ ΑΞΙΩ ΥΜΑΣ ΥΠΟΣΗΜΙΩΣΑΣΘΑΙ ΔΙΕΥΤΥΧΕΙΤΕ"
def papiro(t, w=900, h=1100, s=44, seme=1, strappi=.035, col='#d9bd84', colonne=1, continuo=True, ink='#33241a', m=.11, passo=1.42):
    """scrittura greca maiuscola su papiro: lettere tutte attaccate, come nei manoscritti antichi"""
    im = carta(w, h, col, .7, seme, 0); d = ImageDraw.Draw(im); r = random.Random(seme)
    for y in range(0, h, 7): d.line((0, y, w, y + r.uniform(-3, 3)), fill=(120, 88, 44, r.randint(8, 30)), width=1)
    for x in range(0, w, 11): d.line((x, 0, x + r.uniform(-3, 3), h), fill=(150, 116, 64, r.randint(6, 22)), width=1)
    v = Image.new('RGBA', (w, h), (0, 0, 0, 0)); D = ImageDraw.Draw(v)
    for y in range(0, h, 7): D.line((0, y, w, y + r.uniform(-3, 3)), fill=(110, 78, 36, r.randint(10, 44)), width=2)
    for x in range(0, w, 13): D.line((x, 0, x + r.uniform(-4, 4), h), fill=(160, 124, 70, r.randint(8, 30)), width=2)
    im = Image.alpha_composite(im, v); f = F('EBGaramond', s, 600); T_ = (t.replace(' ', '') if continuo else t).replace('Σ', 'C'); X0, W = w * m, (w * (1 - 2 * m) - (colonne - 1) * s * 1.6) / colonne; i = 0; d = ImageDraw.Draw(im)
    for c in range(colonne):
        y = h * m
        while i < len(T_) and y < h * (1 - m) - s:
            x = X0 + c * (W + s * 1.6); x1 = x + W - r.uniform(0, s * .5)
            while i < len(T_) and x < x1: k = T_[i]; d.text((x, y + r.uniform(-1.6, 1.6)), k, font=f, fill=ink); x += f.getlength(k) + s * .07; i += 1
            y += s * passo
    if strappi: a = carta(w, h, col, 0, seme, strappi).split()[3]; im.putalpha(a)
    return im
@voce
def papiro_gv(): return papiro(GIOVANNI, 1200, 820, 46, 3, .03, colonne=2)
@voce
def paolo(): return papiro(PAOLO, 1000, 720, 46, 5, .02)
@voce
def antiochia(): return papiro(ANTIOCHIA, 900, 900, 50, 8, .02)
@voce
def libello(): return papiro(LIBELLO, 620, 1300, 42, 11, .03, m=.09)
@voce
def codice_gv1(): return papiro(GIOVANNI, 700, 980, 34, 13, 0, '#e4cfa0', 2, m=.10)
@voce
def codice_gv2(): return papiro(PAOLO + ' ' + PAOLO, 700, 980, 34, 14, 0, '#e4cfa0', 2, m=.10)
@voce
def tacito1(): return pagina(TACITO, 'E', 'CORNELII TACITI', seme=21, f=F('EBGaramond', 31, 500), num='XV')
@voce
def tacito2(): return pagina('A' + TACITO[TACITO.index('uctor'):] + ' ' + TACITO[60:], seme=22, num='XVI')
def schermo(w=540, h=1130, c='#10131c'):
    im = Image.new('RGBA', (w, h), c); d = ImageDraw.Draw(im); f = F('Inter', 24, 600); d.text((44, 26), '10:24', font=f, fill='#ffffff'); d.rounded_rectangle((w - 88, 30, w - 48, 50), 5, outline='#ffffff', width=3); d.rectangle((w - 84, 34, w - 60, 46), fill='#ffffff'); d.rounded_rectangle((w / 2 - 60, 18, w / 2 + 60, 48), 15, fill='#000000'); return im, d
@voce
def tel_tacito():
    im, d = schermo(); d.text((44, 92), 'Foto', font=F('Inter', 40, 700), fill='#ffffff'); q = pagina(TACITO, 'E', None, 900, 700, seme=31, s=46, f=F('EBGaramond', 46, 600)); q = q.rotate(-3, Image.BICUBIC, expand=False).crop((210, 150, 210 + 540, 150 + 540)); im.paste(q, (0, 230)); d.rectangle((0, 226, 540, 230), fill='#ffffff'); d.rectangle((0, 770, 540, 774), fill='#ffffff')
    d.rounded_rectangle((36, 822, 420, 930), 26, fill='#26324c'); d.text((62, 842), 'Guardate qui!', font=F('Inter', 30, 600), fill='#ffffff'); d.text((62, 884), 'inoltrato molte volte', font=F('Inter', 22, 400), fill='#9fb2d8'); d.rounded_rectangle((200, 962, 504, 1036), 26, fill='#2f6be0'); d.text((226, 982), 'Chi l’ha scritto?', font=F('Inter', 28, 600), fill='#ffffff'); return im
@voce
def tel_fidati():
    im, d = schermo(c='#0e1622'); d.ellipse((40, 86, 104, 150), fill='#c9973f'); d.text((72, 118), '?', font=F('Inter', 40, 800), fill='#1a1408', anchor='mm'); d.text((124, 98), 'Un compagno', font=F('Inter', 32, 700), fill='#ffffff'); y = 220
    for t, mio in (('Domani niente scuola!', 0), ('Me l’hanno detto', 0), ('Fidati ;)', 0), ('Chi te l’ha detto?', 1), ('Dove l’hai letto?', 1)):
        f = F('Inter', 34, 500); L = f.getlength(t) + 56; x = 540 - 34 - L if mio else 34; d.rounded_rectangle((x, y, x + L, y + 86), 30, fill='#2f6be0' if mio else '#273449'); d.text((x + 28, y + 20), t, font=f, fill='#ffffff'); y += 112
    d.rounded_rectangle((34, 1030, 506, 1096), 33, outline='#4a5a78', width=3); return im
def faccia(t, col='#8e1c10'):
    im = carta(400, 400, '#efe0be', .25, 3); d = ImageDraw.Draw(im); d.rounded_rectangle((22, 22, 378, 378), 26, outline='#b98a3c', width=7); d.text((200, 206), t, font=F('Cinzel', 250 if len(t) == 1 else 140, 800), fill=col, anchor='mm'); return im
@voce
def dado2(): return faccia('2')
@voce
def dado5(): return faccia('5')
@voce
def dado_dic(): return faccia('DIC', '#1c3b7a')
@voce
def dado_anno(): 
    im = carta(1000, 400, '#efe0be', .25, 6); d = ImageDraw.Draw(im); d.rounded_rectangle((22, 22, 978, 378), 26, outline='#b98a3c', width=7); d.text((500, 206), 'ANNO ?', font=F('Cinzel', 190, 800), fill='#1c3b7a', anchor='mm'); return im
@voce
def editto313(): return pagina("um feliciter tam ego Constantinus Augustus quam etiam ego Licinius Augustus apud Mediolanum convenissemus, ut daremus et christianis et omnibus liberam potestatem sequendi religionem quam quisque voluisset.", 'C', 'CCCXIII', 700, 900, seme=41, s=38, f=F('EBGaramond', 38, 600), carta_='#e6cf9f', eta=.7)
@voce
def editto380(): return pagina("unctos populos, quos clementiae nostrae regit temperamentum, in tali volumus religione versari, quam divinum Petrum apostolum tradidisse Romanis religio declarat.", 'C', 'CCCLXXX', 700, 900, seme=43, s=38, f=F('EBGaramond', 38, 600), carta_='#e6cf9f', eta=.7, capcol='#4a1a66', rub='#4a1a66')

# ---------- terzo anno ----------
SIC = "rima quidem haec sapientiae clavis definitur, assidua scilicet seu frequens interrogatio. Dubitando enim ad inquisitionem venimus; inquirendo veritatem percipimus. Iuxta quod et Veritas ipsa: Quaerite, inquit, et invenietis; pulsate, et aperietur vobis."
@voce
def sic1(): return pagina(SIC, 'P', 'SIC ET NON', seme=51, s=34, f=F('EBGaramond', 34, 600), carta_='#ead6aa', eta=.6)
def grande(t, sotto, seme, col):
    im = carta(700, 980, '#ead6aa', .6, seme); d = ImageDraw.Draw(im); d.text((350, 300), t, font=F('Cinzel', 210, 800), fill=col, anchor='mm'); testo(im, sotto, F('EBGaramond', 36, 500), 96, 480, 508, passo=1.35); return im
@voce
def pag_sic(): return grande('SIC', SIC[SIC.index('Dubitando'):], 53, '#1c3b7a')
@voce
def pag_non(): return grande('NON', SIC[SIC.index('Iuxta') + 10:], 54, '#a11d16')
@voce
def isola():
    w, h = 1200, 900; im = cielo_(w, h, [(0, '#4d86c4'), (.35, '#a5c9e2'), (.56, '#f4dcae'), (.57, '#2f7f95'), (1, '#0f4a66')], 5, .7, 0, '#fff6e6'); d = ImageDraw.Draw(im); r = random.Random(3)
    for _ in range(900): y = r.uniform(520, h); k = (y - 510) / 390; x = r.uniform(0, w); d.line((x, y, x + 14 + 90 * k, y), fill=r.choice(('#6fb3bd', '#2b7488', '#d9efe6', '#1b5d78', '#f2d79d')), width=1 + int(3 * k))
    def monte(P, c, n, seme):
        q = random.Random(seme); d.polygon(P, fill=c); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon(P, fill=255); s = Image.new('RGBA', (w, h), (0, 0, 0, 0)); D = ImageDraw.Draw(s)
        for _ in range(n): x, y = q.uniform(250, 950), q.uniform(220, 600); D.line((x, y, x + q.uniform(-26, 26), y + q.uniform(8, 30)), fill=q.choice(('#5f8f4a', '#3b6b3a', '#8fb35a', '#c9b26a', '#2f5638')), width=q.randint(4, 11))
        im.paste(s, (0, 0), ImageChops.multiply(m, s.split()[3]))
    monte([(320, 560), (400, 430), (470, 330), (540, 250), (600, 300), (660, 280), (740, 390), (830, 470), (920, 560)], '#4c7a48', 2600, 1); d.polygon([(260, 575), (420, 540), (640, 552), (840, 538), (980, 575), (840, 606), (560, 616), (360, 604)], fill='#ecd49a')
    for x, y, L, k in ((430, 560, 150, -20), (760, 556, 170, 26), (820, 560, 130, 14)):
        d.line([(x + k * (t / 10) ** 2, y - L * t / 10) for t in range(11)], fill='#6a4526', width=11); X, Y = x + k, y - L
        for a in range(-10, 191, 25): e = [(X + 74 * u * cos(math.radians(a)), Y - 60 * u * sin(math.radians(a)) + 46 * u * u) for u in [i / 6 for i in range(7)]]; d.line(e, fill=r.choice(('#2f6a34', '#4c8a3c', '#275a2c')), width=11, joint='curve')
    return im.filter(ImageFilter.ModeFilter(7)).convert('RGBA')
@voce
def mappa1200():
    w, h = 1700, 1150; im = carta(w, h, '#e3c78f', .8, 61, .02); al = im.split()[3]; d = ImageDraw.Draw(im); r = random.Random(4); ink = '#5a3416'
    costa = [(0, 800), (180, 770), (330, 700), (420, 610), (560, 640), (640, 740), (720, 700), (752, 606), (846, 624), (872, 700), (884, 800), (985, 905), (1100, 1000), (1180, 1075), (1262, 1030), (1226, 920), (1186, 820), (1160, 720), (1134, 640), (1206, 566), (1290, 556), (1330, 660), (1420, 760), (1560, 800), (1700, 780)]
    mare = Image.new('RGBA', (w, h), (0, 0, 0, 0)); D = ImageDraw.Draw(mare); D.polygon(costa + [(w, h), (0, h)], fill=(74, 128, 140, 120))
    for y in range(600, h, 26): D.line([(x, y + 6 * sin(x / 26)) for x in range(0, w, 8)], fill=(40, 84, 100, 70), width=3)
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon(costa + [(w, h), (0, h)], fill=255); im.paste(Image.alpha_composite(im, mare), (0, 0), m); d = ImageDraw.Draw(im); d.line(costa, fill=ink, width=7, joint='curve')
    citta = {'PARISIUS': (420, 300, 1), 'COLONIA': (760, 220, 1), 'LUGDUNUM': (540, 500, 0), 'MEDIOLANUM': (800, 440, 1), 'BONONIA': (975, 572, 0), 'ASSISIUM': (1094, 716, 0), 'ROMA': (956, 830, 1), 'VENETIA': (1130, 446, 0), 'CONSTANTINOPOLIS': (1480, 640, 1), 'TOLETUM': (130, 640, 0)}
    P = {k: v[:2] for k, v in citta.items()}
    for a, b in (('TOLETUM', 'LUGDUNUM'), ('PARISIUS', 'LUGDUNUM'), ('PARISIUS', 'COLONIA'), ('LUGDUNUM', 'MEDIOLANUM'), ('COLONIA', 'MEDIOLANUM'), ('MEDIOLANUM', 'BONONIA'), ('BONONIA', 'ASSISIUM'), ('ASSISIUM', 'ROMA'), ('BONONIA', 'VENETIA'), ('VENETIA', 'CONSTANTINOPOLIS')):
        (x0, y0), (x1, y1) = P[a], P[b]; n = 26; Q = [(x0 + (x1 - x0) * i / n + 12 * sin(i * .9), y0 + (y1 - y0) * i / n + 12 * sin(i * .6 + 1)) for i in range(n + 1)]
        for i in range(0, n, 2): d.line((*Q[i], *Q[i + 1]), fill='#a11d16', width=6)
    for _ in range(34):
        x, y = r.uniform(120, 1560), r.uniform(120, 540)
        if min((x - a) ** 2 + (y - b) ** 2 for a, b in P.values()) < 9000: continue
        s = r.uniform(26, 44); d.pieslice((x - s, y - s * .8, x + s, y + s), 180, 360, fill='#c3a463', outline=ink, width=4); d.arc((x - s * .55, y - s * .5, x + s * .75, y + s), 200, 300, fill=ink, width=3)
    for k, (x, y, cat) in citta.items():
        c = '#c9502e'; d.rectangle((x - 40, y - 26, x + 40, y + 14), fill='#f0dcae', outline=ink, width=4); d.polygon([(x - 46, y - 26), (x, y - 56), (x + 46, y - 26)], fill=c, outline=ink)
        for s in ((-34, 34) if cat else (-34,)): d.rectangle((x + s - 13, y - 66, x + s + 13, y + 14), fill='#f0dcae', outline=ink, width=4); d.polygon([(x + s - 17, y - 66), (x + s, y - 104), (x + s + 17, y - 66)], fill='#3f6b9a', outline=ink)
        d.rectangle((x - 7, y - 10, x + 7, y + 14), fill=ink); d.line((x, y - 56, x, y - 82), fill=ink, width=4); d.line((x - 9, y - 72, x + 9, y - 72), fill=ink, width=4); d.text((x, y + 20), k, font=F('Cinzel', 25, 700), fill='#4a1f10', anchor='ma')
    d.rectangle((26, 26, w - 26, h - 26), outline='#8e1c10', width=6); d.rectangle((40, 40, w - 40, h - 40), outline='#c99a3c', width=5); im.putalpha(al); return im
@voce
def tel_profilo():
    im, d = schermo(c='#131019'); d.ellipse((150, 130, 390, 370), fill='#6a4db0'); q = Image.new('L', (540, 1130), 0); D = ImageDraw.Draw(q); D.ellipse((215, 185, 325, 305), fill=255); D.pieslice((175, 300, 365, 520), 180, 360, fill=255); m = Image.new('L', (540, 1130), 0); ImageDraw.Draw(m).ellipse((150, 130, 390, 370), fill=255); im.paste(Image.new('RGBA', (540, 1130), '#e9e2f6'), (0, 0), ImageChops.multiply(q, m)); d.ellipse((150, 130, 390, 370), outline='#e2b04a', width=8)
    d.text((270, 420), 'Il mio profilo', font=F('Inter', 40, 700), fill='#ffffff', anchor='mm')
    for i, (n, t) in enumerate((('128', 'foto'), ('342', 'amici'), ('?', 'chi sono'))): x = 100 + 170 * i; d.text((x, 512), n, font=F('Inter', 40, 800), fill='#ffffff' if n != '?' else '#ffc85a', anchor='mm'); d.text((x, 556), t, font=F('Inter', 24, 500), fill='#a79cc4', anchor='mm')
    r = random.Random(5); K = ('#3f6b9a', '#b0563c', '#5a8a56', '#c99a3c', '#7a5a9a', '#2f7f8a', '#9a4a6a', '#6a7a8a', '#c9805a')
    for i in range(9): x, y = 14 + (i % 3) * 172, 610 + (i // 3) * 172; d.rounded_rectangle((x, y, x + 164, y + 164), 12, fill=K[i]); d.ellipse((x + 96, y + 22, x + 130, y + 56), fill='#fff1cf'); d.polygon([(x + 4, y + 160), (x + 60, y + 78 + r.uniform(-12, 12)), (x + 104, y + 124), (x + 128, y + 96), (x + 160, y + 160)], fill='#1c1a26')
    return im
@voce
def geremia():
    """Ger 1,6-7: «non so parlare, perché sono giovane … Non dire: Sono giovane»"""
    w, h = 1300, 620; im = carta(w, h, '#e6cc98', .7, 71, 0); d = ImageDraw.Draw(im); f = F('FrankRuhlLibre', 62, 600); y = 80
    for i, t in enumerate(('לא ידעתי דבר כי נער אנכי', 'אל תאמר נער אנכי', 'כי על כל אשר אשלחך תלך', 'אל תירא מפניהם כי אתך אני')): d.text((w - 130, y), t, font=f, fill='#33241a', anchor='ra'); y += 116
    for x in (70, w - 70): d.line((x, 40, x, h - 40), fill='#b98a50', width=3)
    return im

@voce
def pietra_pilato():
    """l'iscrizione di Pilato a Cesarea: solo le lettere che si leggono davvero"""
    w, h = 1000, 720; im = carta(w, h, '#cdbd9f', .9, 81, 0); im = ImageChops.multiply(im.convert('RGB'), Image.merge('RGB', [rum(w, h, 6, 5, 60).point(lambda x: min(255, x + 90))] * 3)).convert('RGBA')
    for dx, dy, c in ((3, 4, (246, 234, 208, 150)), (0, 0, (58, 44, 32, 235))):
        v = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(v)
        for t, y, s in (('S  TIBERIEVM', 170, 104), ('TIVS PILATVS', 336, 116), ('ECTVS IVDA', 506, 116)): d.text((w - 90 - (110 if y > 400 else 0) + dx, y + dy), t, font=F('Cinzel', s, 700), fill=c, anchor='rm')
        im = Image.alpha_composite(im, v)
    b = rum(w, h, 90, 4, 60).point(lambda x: 255 if x > 96 else 0); return im
@voce
def cera_omo():
    w, h = 900, 620; im = carta(w, h, '#3a2a1c', .3, 91, 0); d = ImageDraw.Draw(im); f = F('EBGaramond', 104, 600)
    for dx, c in ((3, '#1c120a'), (0, '#e8c88a')): d.text((w / 2 + dx, 210 + dx), 'ΟΜΟΟΥCΙΟΝ', font=f, fill=c, anchor='mm'); d.text((w / 2 + dx, 400 + dx), 'ΤΩ ΠΑΤΡΙ', font=f, fill=c, anchor='mm')
    r = random.Random(3)
    for _ in range(60): x, y = r.uniform(0, w), r.uniform(0, h); d.line((x, y, x + r.uniform(-60, 60), y + r.uniform(-14, 14)), fill=(120, 90, 60, 70), width=2)
    return im
def carta_gioco(seme, col, i):
    w, h = 420, 640; im = carta(w, h, '#f5ead0', .12, seme * 10 + i); d = ImageDraw.Draw(im); d.rounded_rectangle((16, 16, w - 16, h - 16), 30, outline='#b98a3c', width=7); d.rounded_rectangle((34, 34, w - 34, h - 34), 22, outline=col, width=4); cx, cy = w / 2, h / 2; d.ellipse((cx - 128, cy - 128, cx + 128, cy + 128), fill=col)
    o = '#f6d98c'
    if seme == 1:   # estate: il sole
        for k in range(12): a = 2 * pi * k / 12; d.polygon([(cx + 62 * cos(a - .16), cy + 62 * sin(a - .16)), (cx + 108 * cos(a), cy + 108 * sin(a)), (cx + 62 * cos(a + .16), cy + 62 * sin(a + .16))], fill=o)
        d.ellipse((cx - 50, cy - 50, cx + 50, cy + 50), fill=o)
    if seme == 2:   # attese: la clessidra
        d.polygon([(cx - 60, cy - 84), (cx + 60, cy - 84), (cx + 8, cy), (cx + 60, cy + 84), (cx - 60, cy + 84), (cx - 8, cy)], fill=o); [d.rounded_rectangle((cx - 74, y, cx + 74, y + 18), 6, fill=o) for y in (cy - 98, cy + 80)]; d.polygon([(cx - 34, cy - 50), (cx + 34, cy - 50), (cx, cy - 8)], fill=col); d.polygon([(cx - 40, cy + 70), (cx + 40, cy + 70), (cx, cy + 32)], fill=col)
    if seme == 3: d.text((cx, cy - 4), '?', font=F('Cinzel', 210, 800), fill=o, anchor='mm')
    if seme == 4: d.rounded_rectangle((cx - 62, cy - 98, cx - 46, cy + 98), 8, fill=o); d.polygon([(cx - 46, cy - 88), (cx + 84, cy - 48), (cx - 46, cy - 2)], fill=o); d.ellipse((cx - 66, cy - 112, cx - 42, cy - 88), fill=o); d.rounded_rectangle((cx - 92, cy + 88, cx - 14, cy + 104), 6, fill=o)     # sfide: la bandierina da raggiungere
    for x, y in ((66, 78), (w - 66, h - 78)): d.ellipse((x - 20, y - 20, x + 20, y + 20), fill=col)
    return im
for k_, c_ in ((1, '#c9871c'), (2, '#1f7f96'), (3, '#5b34a0'), (4, '#a8281c')): C[f'gioco{k_}'] = (lambda k_=k_, c_=c_: carta_gioco(k_, c_, 1))
@voce
def gioco_retro():
    w, h = 420, 640; im = Image.new('RGBA', (w, h), '#2a1a5c'); d = ImageDraw.Draw(im)
    for y in range(-20, h + 40, 52):
        for x in range(-20, w + 40, 52): q = 26 * ((y // 52) % 2); d.polygon([(x + q, y - 20), (x + q + 16, y), (x + q, y + 20), (x + q - 16, y)], outline='#c9a04a', width=3)
    d.rounded_rectangle((14, 14, w - 14, h - 14), 30, outline='#e2b850', width=9); return im
@voce
def ricamo():
    """lino ricamato: un volto senza tratti, fatto di fili, e un tralcio intorno"""
    N = 900; im = carta(N, N, '#efe6d2', .15, 95); d = ImageDraw.Draw(im); r = random.Random(6)
    for i in range(0, N, 6): d.line((i, 0, i, N), fill=(200, 186, 156, 60), width=1); d.line((0, i, N, i), fill=(200, 186, 156, 60), width=1)
    m = Image.new('L', (N, N), 0); D = ImageDraw.Draw(m); D.ellipse((350, 250, 550, 510), fill=255); D.rectangle((410, 480, 490, 600), fill=255); D.pieslice((230, 560, 670, 1040), 180, 360, fill=255); D.rectangle((0, 740, N, N), fill=0)
    P = m.load()
    for _ in range(7600):
        x, y = r.uniform(200, 700), r.uniform(230, 745)
        if P[int(x), int(y)]: a = -.5 + .35 * sin(y / 60); L = r.uniform(12, 26); c = r.choice(('#6b3fb0', '#8d5fd0', '#4f2a8c', '#a98be0', '#c99a3c')) if y > 560 else r.choice(('#c98a5a', '#b06f42', '#dba878', '#94552f', '#e3bc94')); d.line((x, y, x + L * cos(a), y + L * sin(a)), fill=c, width=4)
    for k in range(40):
        a = 2 * pi * k / 40; x, y = N / 2 + 360 * cos(a), N / 2 + 360 * sin(a); b = a + pi / 2 + (.8 if k % 2 else -.8)
        for j in range(9): u = j / 9; d.line((x + 52 * u * cos(b) - 9 * sin(pi * u) * sin(b), y + 52 * u * sin(b) + 9 * sin(pi * u) * cos(b), x + 52 * u * cos(b) + 9 * sin(pi * u) * sin(b), y + 52 * u * sin(b) - 9 * sin(pi * u) * cos(b)), fill='#2f7a4a' if k % 4 else '#a8281c', width=5)
        d.line((x, y, N / 2 + 360 * cos(a + .16), N / 2 + 360 * sin(a + .16)), fill='#c99a3c', width=5)
    a = Image.new('L', (N, N), 0); ImageDraw.Draw(a).ellipse((N * .046, N * .046, N * .954, N * .954), fill=255); im.putalpha(a)
    return im

# ---------- le scene che mancavano ----------
@voce
def quaranta():
    w, h = 520, 330; im = carta(w, h, '#fbf4df', .12, 141); a_mano(im, '40 €', 120, 70, 170, '#1d2f7a', 3); return im
@voce
def titulus():
    w, h = 700, 260; im = carta(w, h, '#d9c08c', .6, 142); ImageDraw.Draw(im).text((w / 2, h / 2), 'I · N · R · I', font=F('Cinzel', 130, 800), fill='#3a2010', anchor='mm'); return im
@voce
def tela_maschera():
    """una maschera appena abbozzata sulla tela: carboncino e prime macchie di colore"""
    w, h = 900, 680; im = carta(w, h, '#efe5cf', .15, 131); r = random.Random(5); d = ImageDraw.Draw(im)
    for c, x, y, a, b in (('#c9871c', 330, 300, 190, 240), ('#a8281c', 560, 250, 200, 170), ('#1c5a5a', 250, 480, 230, 120), ('#5b2a4a', 640, 440, 190, 170)):
        for _ in range(60): X, Y = r.gauss(x, a / 2.2), r.gauss(y, b / 2.2); L = r.uniform(40, 120); d.line((X - L / 2, Y + L * .3, X + L / 2, Y - L * .3), fill=c, width=r.randint(10, 24))
    im = im.filter(ImageFilter.ModeFilter(9)).convert('RGBA'); d = ImageDraw.Draw(im); k = '#1d1a18'; cx, cy = 455, 330
    for g in range(3): d.line([(cx + (150 - 28 * max(0, sin(t)) ** 3 + r.uniform(-4, 4)) * cos(t), cy + (205 + r.uniform(-4, 4)) * sin(t)) for t in [2 * pi * i / 70 for i in range(74)]], fill=k, width=11, joint='curve')
    for s in (-1, 1): d.line([(cx + s * 64 + 40 * cos(t), cy - 52 + 17 * sin(t) - 8 * s * cos(t)) for t in [2 * pi * i / 30 for i in range(32)]], fill=k, width=12, joint='curve'); d.line([(cx + s * (26 + 11 * i), cy - 100 - 22 * sin(i * .42)) for i in range(8)], fill=k, width=16, joint='curve')
    d.line([(cx - 6, cy - 40), (cx - 16, cy + 30), (cx - 26, cy + 52), (cx + 12, cy + 56)], fill=k, width=12, joint='curve'); d.line([(cx - 84 + 12 * i, cy + 104 + 34 * sin(pi * i / 14)) for i in range(15)], fill=k, width=14, joint='curve'); d.line([(cx - 84 + 12 * i, cy + 104 + 62 * sin(pi * i / 14)) for i in range(15)], fill=k, width=12, joint='curve'); return im
@voce
def cielo_lago():
    """alba sul lago, con i monti dell'altra riva"""
    w, h = 1900, 1040; im = cielo_(w, h, [(0, '#4a7cb8'), (.34, '#93b6d6'), (.55, '#ecd3b4'), (.655, '#ffdf9e'), (.68, '#ffe9bd'), (1, '#ffe9c2')], 12, .55, 0, '#fff3e2').convert('RGB'); d = ImageDraw.Draw(im); r = random.Random(8)
    for k, (c, y0, a) in enumerate((('#9a9bb4', 690, 52), ('#7f8a9c', 706, 34), ('#6d8088', 722, 20))): d.polygon([(0, 760)] + [(x, y0 - a * (.5 + .5 * sin(x / 210 + k * 2)) - a * .5 * sin(x / 83 + k)) for x in range(0, w + 20, 20)] + [(w, 760)], fill=c)
    for y in range(744, h):
        t = (y - 744) / (h - 744); d.line((0, y, w, y), fill=tuple(int(a + (b - a) * min(1, t * 2.2)) for a, b in zip((186, 178, 168), (54, 98, 128))))
    for _ in range(2600): y = 746 + (r.random() ** 1.6) * 200; k = (y - 744) / 200; x = r.gauss(w * .56, 90 + 260 * k) if r.random() < .6 else r.uniform(0, w); L = 6 + 40 * k; d.line((x - L, y, x + L, y), fill=r.choice(('#ffe7b0', '#f3d2a0', '#8fb0c2', '#cfd8d6', '#4f7f98')), width=1 + int(2 * k))
    return im.filter(ImageFilter.GaussianBlur(1.2)).convert('RGBA')
@voce
def ara():
    """le lettere incise sull'ara"""
    w, h = 900, 420; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for t, y, s in (('PRO SALVTE', 120, 118), ('IMPERATORIS', 290, 108)):
        for dx, c in ((3, (255, 250, 236, 150)), (0, (104, 44, 26, 235))): d.text((w / 2 + dx, y + dx), t, font=F('Cinzel', s, 700), fill=c, anchor='mm')
    return im
def centrato(im, righe_, f, y, col='#2a1c12', passo=1.3, x=None):
    d = ImageDraw.Draw(im); x = x or im.size[0] / 2
    for t in righe_: d.text((x, y), t, font=f, fill=col, anchor='ma'); y += f.size * passo
    return y
@voce
def agostino1(): return pagina(CONFESSIONI, 'M', 'CONFESSIONES', seme=101, s=36, f=F('EBGaramond', 38, 600), num='I')
@voce
def agostino2():
    im = carta(700, 980, '#efe4c9', .4, 102); d = ImageDraw.Draw(im); y = centrato(im, ('Inquietum', 'est cor nostrum,'), F('EBGaramond', 72, 600), 250, '#a11d16'); centrato(im, ('donec requiescat', 'in te.'), F('EBGaramond', 72, 600), y + 26); d.line((250, 210, 450, 210), fill='#c99a3c', width=4); d.line((250, 700, 450, 700), fill='#c99a3c', width=4); d.text((350, 920), 'I, 1', font=F('EBGaramond', 26, 500), fill='#2a1c12', anchor='mm'); return im
@voce
def rosa_venti():
    N = 1300; im = carta(N, N, '#e6cc96', .7, 103, .015); al = im.split()[3]; d = ImageDraw.Draw(im); c = N / 2; ink = '#4a2a14'
    for k in range(8):
        a = pi / 4 * k - pi / 2; g = k % 2 == 0; L = 400 if g else 235; w = .36 if g else .30; r = 104
        P = (c + L * cos(a), c + L * sin(a)); d.polygon([P, (c + r * cos(a - w), c + r * sin(a - w)), (c, c)], fill='#8e1c10' if g else '#1c4f78', outline=ink); d.polygon([P, (c + r * cos(a + w), c + r * sin(a + w)), (c, c)], fill='#f0dfb4', outline=ink)
    f = F('Cinzel', 74, 800)
    for t, x, y, an in (('È VERO?', c, 116, 'ma'), ('È GIUSTO?', c, N - 116, 'md')): d.text((x, y), t, font=f, fill='#4a1f10', anchor=an)
    d.text((150, c), '?', font=F('Cinzel', 170, 800), fill='#4a1f10', anchor='mm')
    for t, x, g in (('È POSSIBILE?', N - 160, -90),):
        L = int(f.getlength(t)) + 20; q = Image.new('RGBA', (L, 110), (0, 0, 0, 0)); ImageDraw.Draw(q).text((L / 2, 55), t, font=f, fill='#4a1f10', anchor='mm'); q = q.rotate(g, expand=True); im.alpha_composite(q, (int(x - q.size[0] / 2), int(c - q.size[1] / 2)))
    d.rectangle((40, 40, N - 40, N - 40), outline='#8e1c10', width=6); d.rectangle((56, 56, N - 56, N - 56), outline='#c99a3c', width=4); im.putalpha(al); return im
@voce
def indulgenza():
    """le lettere d'indulgenza erano moduli stampati, con il posto vuoto per il nome"""
    w, h = 1100, 820; im = carta(w, h, '#ecdcb4', .5, 104, .01); d = ImageDraw.Draw(im); g = F('UnifrakturCook', 92); d.text((90, 60), 'Universis', font=g, fill='#8e1c10'); t = 'Christi fidelibus praesentes litteras inspecturis salutem in Domino sempiternam. Notum facimus quod devot…  ……………………………… iuxta summi Pontificis intentionem de bonis suis contulit. Idcirco indulgentiis et suffragiis gaudere debet. In quorum fidem sigillum nostrum est appensum. Datum ………………… Anno Domini M D X V'
    y = testo(im, t, F('UnifrakturCook', 42), 90, 185, w - 180, passo=1.32); a_mano(im, 'in capsa', 150, y + 26, 54, '#3a2a1c', 2); return im
@voce
def newman():
    w, h = 820, 1040; im = carta(w, h, '#f1e8d2', .35, 105); d = ImageDraw.Draw(im); f = F('PinyonScript', 62); y = 110
    for t in ('I shall drink,', '– to the Pope, if you please, –', 'still, to Conscience first,', 'and to the Pope afterwards.'): d.text((96, y), t, font=f, fill='#22253f'); y += 104
    d.text((w - 110, y + 60), '1875', font=F('PinyonScript', 60), fill='#22253f', anchor='ra')
    for k in range(3): Y = y + 190 + 64 * k; P = [(100 + i * 7, Y + 9 * sin(i * (.9 + .1 * k)) * (1 if (i // 7) % 6 else 0) + 3 * sin(i * .3)) for i in range(80 - 14 * k)]; d.line(P, fill='#3a3d58', width=3, joint='curve')
    return im
@voce
def consenso():
    w, h = 760, 1040; im = carta(w, h, '#f6f3ea', .10, 106); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 130), fill='#2f7f8a'); d.text((60, 66), 'Consenso informato', font=F('Inter', 46, 700), fill='#ffffff', anchor='lm'); y = 190; f = F('Inter', 34, 600)
    for t, v in (('Ho capito di che cosa si tratta', 1), ('Posso fare domande', 1), ('Posso dire di no', 1), ('Posso ripensarci', 0)):
        d.rounded_rectangle((60, y, 104, y + 44), 6, outline='#24424a', width=4); d.text((130, y + 22), t, font=f, fill='#1c2f36', anchor='lm')
        if v: d.line((68, y + 22, 82, y + 38, 112, y - 8), fill='#1d2f9a', width=8, joint='curve')
        y += 92
    for k in range(5): d.rounded_rectangle((60, y + 20 + 46 * k, 60 + (640, 610, 640, 560, 380)[k], y + 34 + 46 * k), 6, fill='#c3ccd0')
    d.line((400, 940, 700, 940), fill='#24424a', width=3); d.text((400, 956), 'firma', font=F('Inter', 24, 500), fill='#5a6f76'); d.line([(420 + i * 5, 915 - 22 * abs(sin(i * .42)) * (1 - i / 90)) for i in range(46)], fill='#1d2f9a', width=5, joint='curve'); return im
@voce
def citazione():
    w, h = 1400, 1000; im = Image.new('RGBA', (w, h), '#e9edf5'); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 92), fill='#23304d')
    for k, c in enumerate(('#e2574c', '#e8b13c', '#4fae5e')): d.ellipse((36 + 46 * k, 32, 64 + 46 * k, 60), fill=c)
    d.rounded_rectangle((210, 22, 1180, 70), 24, fill='#3a4a70'); d.rounded_rectangle((170, 150, 1230, 930), 30, fill='#ffffff'); d.ellipse((220, 196, 300, 276), fill='#c99a3c'); d.text((326, 236), 'Frasi celebri', font=F('Inter', 40, 700), fill='#1a2236', anchor='lm')
    d.text((216, 270), '“', font=F('EBGaramond', 300, 800), fill='#c9d3ea'); centrato(im, ('Una frase bellissima,', 'di qualcuno di famoso.'), F('EBGaramond', 82, 600), 400, '#1a2236', 1.35)
    d.rounded_rectangle((220, 690, 1180, 790), 20, fill='#ffe9bd', outline='#d9962a', width=5); d.text((260, 740), 'Fonte:  ?', font=F('Inter', 52, 800), fill='#8a4a0a', anchor='lm')
    d.text((240, 864), '12.480 condivisioni', font=F('Inter', 36, 500), fill='#6a7690', anchor='lm'); return im
@voce
def scheda():
    w, h = 900, 560; im = carta(w, h, '#f3e8cc', .25, 107); d = ImageDraw.Draw(im); d.line((0, 116, w, 116), fill='#c0392b', width=4); d.text((50, 62), 'LA FONTE', font=F('Cinzel', 54, 800), fill='#8e1c10', anchor='lm'); y = 170
    for t in ('Chi l’ha detto?', 'Dove è scritto?', 'Quando?', 'A quale pagina?'): d.line((40, y + 66, w - 40, y + 66), fill='#9db7cf', width=3); a_mano(im, t, 60, y, 58, '#1d2f7a', y); y += 92
    d.ellipse((w / 2 - 14, h - 40, w / 2 + 14, h - 12), fill='#2a2118'); return im
@voce
def conto():
    w, h = 760, 1060; im = carta(w, h, '#f7f3e8', .10, 108); d = ImageDraw.Draw(im); d.text((70, 78), 'PUNTEGGIO', font=F('Inter', 46, 800), fill='#23304d'); f = F('Inter', 62, 600); y = 190
    for a, b, c in (('prova', '70', '#1a2236'), ('correzione automatica', '– 20', '#a11d16')): d.text((70, y + 34), a, font=F('Inter', 34, 500), fill='#4a5670', anchor='lm'); d.text((w - 80, y + 34), b, font=f, fill=c, anchor='rm'); y += 108
    d.line((70, y, w - 70, y), fill='#23304d', width=5); d.text((w - 80, y + 70), '50', font=F('Inter', 92, 800), fill='#1a2236', anchor='rm'); cerchio(im, w - 138, y + 72, 110, 74, '#a11d16', 8, 3); y += 180; d.rounded_rectangle((70, y, w - 70, y + 86), 16, fill='#e4e9f3'); d.text((100, y + 43), 'soglia: 60', font=F('Inter', 42, 700), fill='#23304d', anchor='lm')
    a_mano(im, 'Chi ha deciso', 90, y + 150, 92, '#1d2f7a', 4); a_mano(im, 'i 20 punti?', 130, y + 250, 92, '#1d2f7a', 5); return im
DANTE = ('Ne la profonda e chiara sussistenza', 'de l’alto lume parvermi tre giri', 'di tre colori e d’una contenenza;', '', 'e l’un da l’altro come iri da iri', 'parea reflesso, e ’l terzo parea foco', 'che quinci e quindi igualmente si spiri.')
@voce
def dante1():
    im = carta(700, 980, '#ecdcb2', .5, 109); d = ImageDraw.Draw(im); d.text((350, 100), 'PARADISO', font=F('Cinzel', 58, 700), fill='#1c3b7a', anchor='ma'); d.text((350, 178), 'CANTO XXXIII', font=F('Cinzel', 30, 600), fill='#a11d16', anchor='ma'); y = 290; f = F('EBGaramond', 35, 500)
    for i, t in enumerate(DANTE):
        if t: d.text((84 if i % 4 == 0 else 104, y), t, font=f, fill='#2a1c12')
        y += 54 if t else 26
    d.line((270, 780, 430, 780), fill='#c99a3c', width=4); return im
@voce
def dante2():
    im = carta(700, 980, '#ecdcb2', .5, 110); d = ImageDraw.Draw(im); centrato(im, ('l’amor che move', 'il sole', 'e l’altre stelle.'), F('EBGaramond', 66, 600), 330, '#2a1c12', 1.45); d.line((250, 270, 450, 270), fill='#c99a3c', width=4); d.line((250, 660, 450, 660), fill='#c99a3c', width=4); return im
@voce
def cedolino():
    w, h = 760, 1000; im = carta(w, h, '#f5f1e4', .10, 111); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 116), fill='#7a4a22'); d.text((56, 58), 'BUSTA PAGA', font=F('Inter', 48, 800), fill='#ffffff', anchor='lm'); y = 170; f = F('Inter', 36, 500)
    for a, b in (('ore di lavoro', '160'), ('riposo e festa', '8'), ('paga', '…'), ('contributi', '…')): d.text((56, y + 26), a, font=f, fill='#3a2a1c', anchor='lm'); d.text((w - 60, y + 26), b, font=F('Inter', 38, 700), fill='#3a2a1c', anchor='rm'); d.line((56, y + 62, w - 56, y + 62), fill='#c9b48a', width=3); y += 92
    a_mano(im, 'e quello che', 90, y + 60, 86, '#1d2f7a', 4); a_mano(im, 'non si paga?', 120, y + 160, 86, '#1d2f7a', 7); return im
@voce
def posti():
    w, h = 900, 620; im = carta(w, h, '#f7efd8', .15, 112); d = ImageDraw.Draw(im); d.rounded_rectangle((20, 20, w - 20, h - 20), 24, outline='#2f6b5a', width=10); d.text((w / 2, 70), 'AULA STUDIO', font=F('Inter', 58, 800), fill='#2f6b5a', anchor='ma')
    for x, n, t in ((250, '20', 'posti'), (650, '25', 'richieste')): d.text((x, 330), n, font=F('Inter', 210, 800), fill='#1a2236' if n == '20' else '#a11d16', anchor='mm'); d.text((x, 490), t, font=F('Inter', 52, 600), fill='#3a4658', anchor='mm')
    return im
@voce
def tappeto():
    w, h = 1500, 900; im = Image.new('RGBA', (w, h), '#7d1620'); d = ImageDraw.Draw(im); O, B, C_ = '#d9a441', '#1c3566', '#ecd9b0'
    for k, (c, s) in enumerate((('#1c2f5a', 0), (O, 58), ('#8e1c22', 70), (O, 150), (B, 160), (C_, 214), ('#7d1620', 224))): d.rectangle((s, s, w - s, h - s), fill=c)
    for lato, n in ((w, 26), (h, 15)):
        for i in range(n):
            t = 110 + (lato - 220) * (i + .5) / n
            for e in (110, (h if lato == w else w) - 110): x, y = (t, e) if lato == w else (e, t); d.polygon([(x - 22, y), (x, y - 26), (x + 22, y), (x, y + 26)], fill=O if i % 2 else C_); d.polygon([(x - 9, y), (x, y - 12), (x + 9, y), (x, y + 12)], fill='#7d1620')
    for i in range(9):
        for j in range(4):
            x, y = 330 + 105 * i, 292 + 105 * j
            for a in range(4): b = pi / 2 * a; d.polygon([(x, y), (x + 34 * cos(b - .5), y + 34 * sin(b - .5)), (x + 48 * cos(b), y + 48 * sin(b)), (x + 34 * cos(b + .5), y + 34 * sin(b + .5))], fill=(O, C_, '#3f7a6a')[(i + j) % 3])
            d.rectangle((x - 9, y - 9, x + 9, y + 9), fill=B)
    g = Image.effect_noise((w, h), 38).convert('L'); im = ImageChops.multiply(im.convert('RGB'), Image.merge('RGB', [g.point(lambda x: min(255, 150 + x // 2))] * 3))
    q = ImageDraw.Draw(im); [q.line((0, y, w, y), fill=(60, 10, 16), width=1) for y in range(0, h, 7)]; return im.convert('RGBA')
def etichetta(t, col, seme):
    w, h = 520, 216; im = carta(w, h, '#f1dfb6', .25, seme); d = ImageDraw.Draw(im); d.rounded_rectangle((14, 14, w - 14, h - 14), 20, outline=col, width=7); d.ellipse((36, h / 2 - 16, 68, h / 2 + 16), fill='#4a2a14'); f = F('Caveat', min(150, int(150 * 392 / F('Caveat', 150, 700).getlength(t))), 700); d.text((w / 2 + 30, h / 2 - 4), t, font=f, fill=col, anchor='mm'); return im
for k_, t_, c_ in (('tag_cosa', 'che cosa?', '#1c3b7a'), ('tag_perche', 'perché?', '#a11d16'), ('tag_quando', 'e chi paga?', '#2f6b3e')): C[k_] = (lambda t_=t_, c_=c_: etichetta(t_, c_, len(t_)))
def titolino(t):
    """lettere d'oro impresse sul cuoio, senza fondo"""
    w, h = 700, 240; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = F('EBGaramond', 92, 700)
    d.text((w / 2, 66), 'ΚΑΤΑ', font=F('EBGaramond', 58, 700), fill='#e6bd5e', anchor='mm'); d.text((w / 2, 152), t, font=f, fill='#e6bd5e', anchor='mm'); return im
for k_, t_ in (('tit_mt', 'ΜΑΘΘΑΙΟΝ'), ('tit_mc', 'ΜΑΡΚΟΝ'), ('tit_lc', 'ΛΟΥΚΑΝ'), ('tit_gv', 'ΙΩΑΝΝΗΝ')): C[k_] = (lambda t_=t_: titolino(t_))

# ---------- i rilievi (con le figure degli smalti) ----------
RIL = {'ril-aquila': ('aquila', 'ΤΥΡΟΥ · ΙΕΡΑΣ · ΚΑΙ · ΑΣΥΛΟΥ', .66), 'ril-chirho': ('chi-rho', '', .9)}
# ---------- i fogli degli oggetti delle unità (unita.py) ----------
@voce
def giardino():
    """quel che si vede oltre la soglia: un sentiero, le colline, il sole basso"""
    w, h = 900, 1300; im = cielo_(w, h, [(0, '#7fb2dc'), (.26, '#bcd6e6'), (.44, '#fbe6bd'), (.52, '#ffe39a'), (1, '#ffe39a')], 21, .5, 0, '#fff6e6').convert('RGB'); r = random.Random(5)
    lu = Image.new('L', (w, h), 0); ImageDraw.Draw(lu).ellipse((w * .5 - 250, 400, w * .5 + 250, 900), fill=235); lu = lu.filter(ImageFilter.GaussianBlur(110)); im = Image.composite(Image.new('RGB', (w, h), '#fff3cf'), im, lu); d = ImageDraw.Draw(im)
    def colle(y0, a, b, c, f): d.polygon([(0, h)] + [(x, y0 - a * sin(x / b + f) - a * .35 * sin(x / (b * .37) + f * 2)) for x in range(0, w + 10, 10)] + [(w, h)], fill=c)
    colle(700, 40, 210, '#a9bd9a', .4); colle(760, 46, 180, '#86a86e', 2.1); colle(840, 40, 230, '#6a9650', 4.0)
    for x, y, q in ((120, 790, 40), (200, 812, 30), (724, 772, 44), (820, 800, 34), (640, 800, 24)): d.rectangle((x - 3, y - 6, x + 3, y + q * .7), fill='#5b4128'); [d.ellipse((a - b, c - b, a + b, c + b), fill=r.choice(('#4f7f3c', '#5f8f46', '#3f6d34', '#76a354'))) for a, b, c in [(x + r.uniform(-.7, .7) * q, q * r.uniform(.4, .6), y - q * r.uniform(.3, 1.4)) for _ in range(12)]]
    colle(930, 26, 260, '#5d8c42', 1.1); n = 60; P, Q = [], []
    for i in range(n + 1): t = i / n; y = 868 + (h - 868) * t ** 1.5; c = w * .5 + 120 * (1 - t) ** 1.4 * sin(3.6 * t + .4) + 20 * t; q = 8 + 230 * t ** 1.7; P.append((c - q, y)); Q.append((c + q, y))
    d.polygon(P + Q[::-1], fill='#e6cf9c'); d.line(P, fill='#b99f66', width=5); d.line(Q, fill='#b99f66', width=5)
    for _ in range(900): t = r.random() ** .6; y = 900 + (h - 900) * t; x = r.uniform(0, w); i = min(n, int(((y - 868) / (h - 868)) ** (1 / 1.5) * n)); (d.line((x, y, x + r.uniform(-4, 4), y - 6 - 20 * t), fill=r.choice(('#7fae58', '#4c7a35', '#94bf66')), width=1 + int(2 * t)) if x < P[i][0] - 4 or x > Q[i][0] + 4 else None)
    for _ in range(130): t = r.random() ** .7; y = 930 + (h - 930) * t; x = r.uniform(0, w); i = min(n, int(((y - 868) / (h - 868)) ** (1 / 1.5) * n)); q = 2 + 5 * t; (d.ellipse((x - q, y - q, x + q, y + q), fill=r.choice(('#f7f2e0', '#f2c13c', '#d9474f', '#c98fd6'))) if x < P[i][0] - 8 or x > Q[i][0] + 8 else None)
    return im.filter(ImageFilter.GaussianBlur(1.6)).convert('RGBA')
@voce
def tesi():
    """il foglio a stampa del 1517: titolo e prime tesi, come le scrisse Lutero"""
    w, h = 820, 1120; im = carta(w, h, '#efe2c2', .35, 121); y = centrato(im, ('DISPVTATIO PRO DECLARATIONE', 'VIRTVTIS INDVLGENTIARVM.'), F('EBGaramond', 40, 700), 62, passo=1.2) + 14; f = F('EBGaramond', 29, 500)
    y = testo(im, 'Amore et studio elucidande veritatis hec subscripta disputabuntur Wittenberge.', f, 70, y, w - 140) + 12
    for i, t in enumerate(('Dominus et magister noster Iesus Christus dicendo: Penitentiam agite etc. omnem vitam fidelium penitentiam esse voluit.', 'Quod verbum de penitentia sacramentali, id est confessionis et satisfactionis, que sacerdotum ministerio celebratur, non potest intelligi.', 'Non tamen solam intendit interiorem, immo interior nulla est, nisi foris operetur varias carnis mortificationes.')):
        ImageDraw.Draw(im).text((60, y), str(i + 1), font=F('EBGaramond', 29, 700), fill='#8e1c10', anchor='ra'); y = testo(im, t, f, 78, y, w - 148) + 6
    ImageDraw.Draw(im).text((w / 2, h - 62), 'M · D · XVII', font=F('EBGaramond', 32, 600), fill='#2a1c12', anchor='mm'); return im
@voce
def giove_note():
    """gli appunti di Galileo: Giove e le sue stelle, sera dopo sera (gennaio 1610)"""
    w, h = 900, 680; im = carta(w, h, '#efe4c6', .4, 122); d = ImageDraw.Draw(im); f = F('EBGaramond', 40, 500); ink = '#2c1d12'
    for i, (g, p) in enumerate((('7', (-2.15, -1.2, 1.5)), ('8', (1.0, 1.8, 2.7)), ('10', (-2.2, -1.1)), ('12', (-2.0, -.8, 1.4)), ('13', (-1.1, .9, 1.6, 2.3)))):
        y = 90 + 122 * i; d.text((64, y), g, font=f, fill='#8e1c10', anchor='lm'); d.text((176, y), 'Ori.', font=f, fill=ink, anchor='mm'); d.text((w - 90, y), 'Occ.', font=f, fill=ink, anchor='mm'); c = w * .52; d.ellipse((c - 22, y - 22, c + 22, y + 22), outline=ink, width=5)
        for q in p: X = c + q * 92; [d.line((X - 14 * cos(a), y - 14 * sin(a), X + 14 * cos(a), y + 14 * sin(a)), fill=ink, width=4) for a in (0, pi / 3, 2 * pi / 3)]
    return im
@voce
def campana_scritta():
    """la scritta fusa sulla campana: «ti ho chiamato per nome, tu sei mio» (Is 43,1)"""
    w, h = 3400, 190; im = Image.new('RGB', (w, h), '#6d4526'); d = ImageDraw.Draw(im); f = F('Cinzel', 118, 700); t = 'VOCAVI TE NOMINE TVO  ·  MEVS ES TV  ·  '; q = w / f.getlength(t); x = 0
    for y in (10, h - 11): d.line((0, y, w, y), fill='#e8b878', width=9)
    n = max(1, round(q)); v = Image.new('RGBA', (int(f.getlength(t)), h), (0, 0, 0, 0)); e = ImageDraw.Draw(v); e.text((3, h / 2 + 3), t, font=f, fill='#3a2212', anchor='lm'); e.text((0, h / 2), t, font=f, fill='#f0c48a', anchor='lm'); v = v.resize((w // n, h), Image.LANCZOS)
    for i in range(n): im.paste(v, (i * (w // n), 0), v)
    return im.convert('RGBA')
def tavola_legge(lettere):
    """le dieci parole, indicate con le prime dieci lettere ebraiche come nelle sinagoghe"""
    w, h = 420, 640; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = F('FrankRuhlLibre', 104, 700)
    for i, t in enumerate(lettere):
        for dx, c in ((3, (255, 248, 228, 150)), (0, (46, 32, 22, 235))): d.text((w / 2 + dx, 96 + 112 * i + dx), t, font=f, fill=c, anchor='mm')
    return im
@voce
def tavola_dx(): return tavola_legge('אבגדה')
@voce
def tavola_sx(): return tavola_legge('וזחטי')
@voce
def anelli_legno():
    """il ceppo tagliato: gli anelli degli anni e qualche spacco"""
    N = 1000; im = Image.new('RGB', (N, N), '#d9b27c'); d = ImageDraw.Draw(im); r = random.Random(3); c = (N * .47, N * .53); R = 0; fa = [r.uniform(0, 6) for _ in range(4)]
    f = lambda a, R: R * (1 + .035 * sin(2 * a + fa[0]) + .025 * sin(3 * a + fa[1]) + .012 * sin(7 * a + fa[2]))
    for k in range(64):
        R += r.uniform(7, 15); P = [(c[0] + f(a, R) * cos(a), c[1] + f(a, R) * sin(a)) for a in [2 * pi * i / 160 for i in range(161)]]; d.line(P, fill=r.choice(('#b5854c', '#a8773f', '#c4965c', '#93622f')), width=r.choice((2, 3, 3, 5)), joint='curve')
    for a, L0, L in ((.4, 20, 380), (2.3, 60, 420), (3.6, 10, 300), (5.1, 120, 440), (1.4, 200, 430)): P = [(c[0] + (L0 + (L - L0) * i / 14) * cos(a + r.uniform(-.02, .02)), c[1] + (L0 + (L - L0) * i / 14) * sin(a + r.uniform(-.02, .02))) for i in range(15)]; d.line(P, fill='#5a3a1e', width=5, joint='curve')
    im = im.filter(ImageFilter.GaussianBlur(1.4)); im = ImageChops.multiply(im, Image.merge('RGB', [rum(N, N, 5, 8, 34).point(lambda x: min(255, x + 112))] * 3)); return ImageChops.multiply(im, Image.merge('RGB', [rum(N, N, 130, 9, 40).point(lambda x: min(255, x + 120))] * 3)).convert('RGBA')
@voce
def pianeta():
    """Giove: le fasce di nubi, avvolte attorno alla sfera"""
    w, h = 1024, 512; r = random.Random(5); fasce = [(0, '#8d7f78'), (.12, '#a08c7e'), (.22, '#c9b196'), (.30, '#a86f4a'), (.38, '#e6d3b4'), (.46, '#efe2c8'), (.53, '#d8b48c'), (.58, '#9c5c3a'), (.66, '#b98058'), (.72, '#e2cfae'), (.80, '#b59a80'), (.90, '#93827a'), (1, '#80766f')]; im = Image.new('RGB', (w, h)); px = im.load(); hx = lambda c: [int(c[k:k + 2], 16) for k in (1, 3, 5)]; a = [r.uniform(0, 6.28) for _ in range(9)]; T = [(2, .0030), (3, .0026), (5, .0022), (8, .0020), (13, .0018), (21, .0015), (34, .0012)]
    for x in range(w):
        q = 2 * pi * x / w
        for y in range(h):
            v = y / h; v += sum(k * sin(n * q + a[i] + v * (24 + 9 * i)) for i, (n, k) in enumerate(T)) * (.35 + 1.3 * sin(pi * v)); v = min(.999, max(0, v)); j = max(i for i, (p, _) in enumerate(fasce[:-1]) if p <= v); (p0, c0), (p1, c1) = fasce[j], fasce[j + 1]; u = (v - p0) / (p1 - p0); u = u * u * (3 - 2 * u); s = 1 + .05 * sin(v * 210 + 1.2 * sin(3 * q + a[7])); px[x, y] = tuple(int(min(255, (A + (B - A) * u) * s)) for A, B in zip(hx(c0), hx(c1)))
    return im.convert('RGBA')
@voce
def quadrante():
    """il quadrante della bussola: gradi, punti cardinali, la stella dei venti"""
    N = 1200; im = carta(N, N, '#f1e6cb', .25, 131); d = ImageDraw.Draw(im); c = N / 2; ink = '#33231a'; P = lambda r, g: (c + r * sin(rad_(g)), c - r * cos(rad_(g)))
    for r, s in ((575, 7), (505, 4)): d.ellipse((c - r, c - r, c + r, c + r), outline=ink, width=s)
    for g in range(0, 360, 2): L = 60 if g % 30 == 0 else 40 if g % 10 == 0 else 22; d.line((*P(570, g), *P(570 - L, g)), fill=ink, width=6 if g % 10 == 0 else 3)
    def scritta(t, g, r, f, col):
        q = Image.new('RGBA', (260, 200), (0, 0, 0, 0)); ImageDraw.Draw(q).text((130, 100), t, font=f, fill=col, anchor='mm'); q = q.rotate(-g, expand=True, resample=Image.BICUBIC); x, y = P(r, g); im.alpha_composite(q, (int(x - q.size[0] / 2), int(y - q.size[1] / 2)))
    for g in range(30, 360, 30):
        if g % 90: scritta(str(g), g, 470, F('EBGaramond', 46, 600), ink)
    for k in range(16):
        g = 22.5 * k; L, w, r = ((372, 15, 92) if k % 4 == 0 else (290, 15, 74) if k % 2 == 0 else (190, 11, 74)); A, B = ('#9c1f12', '#f4e6c4') if k % 4 == 0 else ('#1c4f78', '#f4e6c4') if k % 2 == 0 else ('#a8763a', '#f4e6c4')
        if k % 2 == 0 or True: d.polygon([P(L, g), P(r, g - w), (c, c)], fill=A, outline=ink); d.polygon([P(L, g), P(r, g + w), (c, c)], fill=B, outline=ink)
    for k in (2, 6, 10, 14, 0, 4, 8, 12): g = 22.5 * k; L, w, r = (372, 15, 92) if k % 4 == 0 else (290, 15, 74); A = '#9c1f12' if k % 4 == 0 else '#1c4f78'; d.polygon([P(L, g), P(r, g - w), (c, c)], fill=A, outline=ink); d.polygon([P(L, g), P(r, g + w), (c, c)], fill='#f4e6c4', outline=ink)
    for t, g in (('N', 0), ('E', 90), ('S', 180), ('O', 270)): scritta(t, g, 440, F('Cinzel', 112, 800), '#9c1f12' if t == 'N' else ink)
    return im
@voce
def coperchio():
    """l'interno del coperchio, inciso: «Cercate il bene» (Amos 5,14) dentro una corona d'alloro"""
    N = 1000; im = Image.new('RGB', (N, N), '#c4933f'); d = ImageDraw.Draw(im); c = N / 2; scuro, chiaro = '#6b4715', '#f3d48a'; r = random.Random(4)
    for k in range(400): y = r.uniform(0, N); d.line((0, y, N, y + r.uniform(-14, 14)), fill=r.choice(('#ba8936', '#cc9c49', '#c08f3c')), width=2)
    def inc(P, w=5): d.line([(x + 3, y + 3) for x, y in P], fill=chiaro, width=w, joint='curve'); d.line(P, fill=scuro, width=w, joint='curve')
    for s in (-1, 1):
        A = [(c + s * 350 * sin(u), c + 350 * cos(u)) for u in [.10 + 2.55 * i / 40 for i in range(41)]]; inc(A, 6)
        for i in range(2, 40, 2):
            x, y = A[i]; u = .10 + 2.55 * i / 40; t = atan2(-sin(u), s * cos(u))
            for q in (-1, 1): a = t + q * .62; L = 74 - .5 * i; n = 10; F1 = [(x + L * j / n * cos(a) + 15 * sin(pi * j / n) * cos(a + pi / 2), y + L * j / n * sin(a) + 15 * sin(pi * j / n) * sin(a + pi / 2)) for j in range(n + 1)]; F2 = [(x + L * j / n * cos(a) - 15 * sin(pi * j / n) * cos(a + pi / 2), y + L * j / n * sin(a) - 15 * sin(pi * j / n) * sin(a + pi / 2)) for j in range(n, -1, -1)]; d.polygon(F1 + F2, fill='#a9782a'); inc(F1 + F2, 3)
    for t, y, z in (('CERCATE', 400, 104), ('IL BENE', 520, 104), ('AM 5,14', 640, 48)): f = F('Cinzel', z, 700); d.text((c + 4, y + 4), t, font=f, fill=chiaro, anchor='mm'); d.text((c, y), t, font=f, fill='#5a3a10', anchor='mm')
    return im.convert('RGBA')
@voce
def pista():
    """la scheda elettronica: piste, fori, piazzole, sigle bianche"""
    k = 700; w, h = int(2.1 * k), int(1.7 * k); im = Image.new('RGB', (w, h), '#0c4a33'); d = ImageDraw.Draw(im); r = random.Random(8); g = 14; X = lambda i: i * g; occ = set(); chiaro, oro = '#1c7450', '#e0b45a'
    for _ in range(420):
        i, j = r.randrange(4, w // g - 4), r.randrange(4, h // g - 4); a = r.randrange(8); P = [(i, j)]
        for s in range(r.randrange(2, 5)):
            L = r.randrange(3, 16); dx, dy = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))[a % 8]; q = [(P[-1][0] + dx * u, P[-1][1] + dy * u) for u in range(1, L + 1)]
            if any(z in occ or not (3 < z[0] < w // g - 3 and 3 < z[1] < h // g - 3) for z in q): break
            P += q; a += r.choice((-1, 1))
        if len(P) < 4 or P[0] in occ: continue
        occ.update(P); occ.update((x + 1, y) for x, y in P); L = [(X(x), X(y)) for x, y in P]; d.line(L, fill=chiaro, width=6, joint='curve')
        for x, y in (L[0], L[-1]): d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=oro); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill='#0a1512')
    f = F('Inter', 24, 600); b = '#e9efe6'; d.rectangle((16, 16, w - 16, h - 16), outline='#125a3e', width=6)
    for t, x, y in (('U1', w / 2 - 340, h / 2 - 360), ('C12', 84, 250), ('C13', 84, 420), ('R7', w - 190, 300), ('R8', w - 190, 480), ('L2', w / 2 + 120, 70), ('J3', 90, h - 90), ('LAB IRC · REV 5', w - 330, h - 74)): d.text((x, y), t, font=f, fill=b)
    return ImageChops.multiply(im, Image.merge('RGB', [rum(w, h, 60, 3, 26).point(lambda x: min(255, x + 118))] * 3)).convert('RGBA')
def galassia_(seme, calda, fredda, bracci=2, giri=1.5):
    N = 420; r = random.Random(seme); import numpy as np
    A = np.zeros((N, N, 3), 'f'); c = N / 2; col = lambda h: np.array([int(h[k:k + 2], 16) / 255 for k in (1, 3, 5)]); C, F_ = col(calda), col(fredda)
    for _ in range(26000):
        u = r.random() ** .75; b = r.randrange(bracci); a = 2 * pi * b / bracci + giri * 2 * pi * u ** .6 + r.gauss(0, .38) * (1.15 - .4 * u); q = u * c * .90 + r.gauss(0, 9); x, y = int(c + q * cos(a)), int(c + q * sin(a))
        if 1 <= x < N - 1 and 1 <= y < N - 1: A[y, x] += (C * (1 - u) + F_ * u) * r.uniform(.12, .5)
    Y, X = np.mgrid[0:N, 0:N]; R = np.hypot(X - c, Y - c) / c; A += np.exp(-(R / .085) ** 2)[..., None] * np.array([1, .93, .78]) * 1.5 + np.exp(-(R / .36) ** 2)[..., None] * C * .42; im = Image.fromarray((np.clip(A, 0, 1) * 255).astype('uint8')); im = ImageChops.add(im, im.filter(ImageFilter.GaussianBlur(3)).point(lambda x: min(255, int(x * 1.5)))); al = np.asarray(im).max(2).astype('f') / 255; B = np.asarray(im).astype('f') / np.maximum(.04, al)[..., None]; al = np.clip(al * 1.5, 0, 1) * np.clip((1 - R) * 5, 0, 1); return Image.fromarray(np.dstack([np.clip(B, 0, 255), al * 255]).astype('uint8'), 'RGBA')
@voce
def galassia1(): return galassia_(3, '#ffe0b0', '#8fbcff', 2, .62)
@voce
def galassia2(): return galassia_(7, '#ffcf9a', '#d0b0ff', 2, .50)
@voce
def galassia3(): return galassia_(11, '#fff0d0', '#ffb08a', 3, .55)
def rilievi():
    import numpy as np, smalti
    from scipy import ndimage as ndi
    N = 640; FIG = smalti.figure(); os.makedirs(LAV + 'carte', exist_ok=True); reg = smalti.rasterizza([(k, smalti.unisci(FIG[v[0]])) for k, v in RIL.items()], w=N, h=N)
    yy, xx = np.mgrid[0:N, 0:N]; r = np.hypot(xx - N / 2, yy - N / 2) / (N / 2); th = np.arctan2(yy - N / 2, xx - N / 2)
    def salva(k, H): H = ndi.gaussian_filter(H, 1.6); Image.fromarray((np.clip(H, 0, 1) * 255).astype('uint8')).save(LAV + f'carte/{k}.png')
    def base(): n = 64; ph_ = (th / (2 * pi) * n) % 1 - .5; dd = np.hypot(ph_ * 2 * pi * .93 / n, r - .93); return np.where(dd < .034, .55 * np.sqrt(np.clip(1 - (dd / .034) ** 2, 0, 1)), 0) + .10 * (r < .985)
    def scritta(t, R0=.80, s=58):
        im = Image.new('L', (N, N), 0); f = F('EBGaramond', s, 700); L = [f.getlength(c) for c in t]; tot = sum(L); a = -pi / 2 - pi * .99 + pi * .02; pas = 2 * pi * .96 / tot
        for c, l in zip(t, L): b = a + l * pas / 2; q = Image.new('L', (110, 110), 0); ImageDraw.Draw(q).text((55, 55), c, font=f, fill=255, anchor='mm'); q = q.rotate(-math.degrees(b + pi / 2), Image.BICUBIC); im.paste(255, (int(N / 2 + R0 * N / 2 * cos(b) - 55), int(N / 2 + R0 * N / 2 * sin(b) - 55)), q); a += l * pas
        return np.asarray(im) / 255
    for k, (fig, leg, sc) in RIL.items():
        m = reg[k]; bordi = np.zeros((N, N), bool); bordi[:, 1:] |= m[:, 1:] != m[:, :-1]; bordi[1:] |= m[1:] != m[:-1]; d = ndi.distance_transform_edt(~bordi); H = np.where(m > 0, .30 + .60 * np.sqrt(np.clip(1 - (1 - np.clip(d / 20, 0, 1)) ** 2, 0, 1)), 0); q = Image.fromarray((np.clip(H, 0, 1) * 255).astype('uint8')).resize((int(N * sc), int(N * sc)), Image.LANCZOS); F_ = Image.new('L', (N, N), 0); F_.paste(q, ((N - q.size[0]) // 2, (N - q.size[1]) // 2)); H = np.asarray(F_) / 255 * (r < (.72 if leg else .9)); H = np.maximum(H * .85, base())
        if leg: H = np.maximum(H, .6 * scritta(leg))
        salva(k, H)
    # la corona civica di Augusto: OB CIVIS SERVATOS
    im = Image.new('L', (N, N), 0); D = ImageDraw.Draw(im)
    for lato in (1, -1):
        for i in range(17):
            a = pi / 2 + lato * (.10 + i / 16 * 2.75); R0 = N * .335; x, y = N / 2 + R0 * cos(a), N / 2 + R0 * sin(a)
            for da, l in ((.55, 62), (-.55, 62), (0, 50)):
                b = a + lato * (pi / 2) + lato * da; P = [(x + l * u * cos(b) + s_ * l * .24 * sin(pi * u) * -sin(b), y + l * u * sin(b) + s_ * l * .24 * sin(pi * u) * cos(b)) for s_, us in ((1, range(9)), (-1, range(8, -1, -1))) for u in [k_ / 8 for k_ in us]]; D.polygon(P, fill=150 + 40 * (i % 2), outline=70)
    for t, y, s in (('OB', 232, 66), ('CIVIS', 312, 84), ('SERVATOS', 392, 60)): D.text((N / 2, y), t, font=F('Cinzel', s, 700), fill=235, anchor='mm')
    salva('ril-corona', np.maximum(np.asarray(im) / 255, base()))
    print('rilievi pronti')
if __name__ == '__main__':
    if sys.argv[1:] == ['rilievi']: rilievi()
    else:
        os.makedirs(LAV + 'carte', exist_ok=True)
        for k in sys.argv[1:] or C: C[k]().save(LAV + f'carte/{k}.png'); print(k)
