#!/usr/bin/env python3
"""Immagini e schede del sito, senza IA (lo chiama la sincronizzazione).

Per ogni lezione:
- prende dalla lezione interattiva le immagini con i crediti (blocco «var IMMAGINI = {…}»)
  con licenza libera e ne fa copie leggere: assets/opere/ (grande) e assets/opere/m/ (piccola);
- sceglie una copertina (assets/copertine/): la scelta già fatta non si tocca mai. Senza immagini
  adatte si usa l'oggetto 3D dell'unità, che lascia il posto alla prima immagine vera che arriva;
- legge il fascicolo e scrive sottotitolo, attacco, capitoli e minuti di lettura.
Scrive data/immagini.json e data/schede.json. Le lezioni si riconoscono dal NOME DEL FILE:
se cambia un titolo o una lezione si sposta, copertina e scheda la seguono.

Se un file è rotto si salta quello, con un avviso, e restano i dati di prima. Se invece non si
legge il catalogo, o ne sparisce metà, lo script si ferma senza scrivere niente (--forza per
andare avanti lo stesso). Prima si calcola tutto, poi si scrive.

Uso: python seo/immagini.py [--controlla] [--forza]     (serve: pip install pillow pdfminer.six)
"""
import base64, hashlib, io, json, os, re, sys, unicodedata

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(RADICE, *a)
LIBERE = re.compile(r"^(public domain|pd\b|cc0|cc[ -]by|no restrictions)", re.I)
CHIUSE = re.compile(r"(?<![a-z])(nc|nd)(?![a-z])", re.I)      # NonCommercial e NoDerivatives non sono licenze libere
MINIMO = 600          # una copertina più piccola di così si vedrebbe sfocata
VISTE = re.compile(r"^copertine/\d-\d[a-z]\.webp$")           # viste degli oggetti 3D fatte a mano (grafica/): non si toccano
COMMONS = "https://commons.wikimedia.org/wiki/File:"

# Crediti e descrizioni corretti a mano: valgono sempre, anche se nella lezione restano quelli vecchi.
# La chiave è l'impronta dell'opera (il nome del file in assets/opere).
# t titolo, a autore, u fonte, alt descrizione; solo=1: si vede nella sua lezione ma non nel museo.
CORREZIONI = {
    "0a1f1a63c0": dict(t="Santa Caterina e san Biagio, miniatura dal Giudizio di Michelangelo prima delle coperture, 1570 circa, Firenze, Casa Buonarroti", a="ambiente di Giulio Clovio, foto di Sailko", u=COMMONS + "Giulio_clovio_(ambiente),_giudizio_universale_(da_michelangelo,_prima_delle_censure),_1570_ca.,_pergamena_03.JPG", alt="Miniatura: santa Caterina, nuda e piegata sulla ruota del martirio, si volta verso san Biagio, che sta dietro di lei con i pettini di ferro", solo=1),
    "168584046c": dict(u=COMMONS + "Shofar-16-Zachi-Evenor.jpg", alt="Uno shofar: un corno di montone ricurvo e lavorato"),
    "37b9e6ee57": dict(u=COMMONS + "Michelangelo,_giudizio_universale,_dettagli_24_san_biagio_e_santa_caterina.jpg"),
    "55b20b9635": dict(u=COMMONS + "Last_Judgement_(Michelangelo).jpg"),
    "c5925bc9bf": dict(a="Heinrich Hoffmann, Bundesarchiv, Bild 183-R24391"),
    "0f0dbede52": dict(a="Bundesarchiv, Bild 146-1987-074-16"),
    "b93aeb3d4f": dict(a="History of Modern Biomedicine Research Group"),
    "0b29bcaae3": dict(a="Luca Signorelli"),
    "d25ffbccfa": dict(a="Morgan Library & Museum, MS M.638"),
    "2fcebf0fd2": dict(a="copia anonima di un ritratto di François II Quesnel"),
    "03467f83b1": dict(a="Vincent van Gogh, da Eugène Delacroix"),
    "2fd609f4dd": dict(a="Blaise Pascal; foto di Luc"),
    "6effefa348": dict(a="Max e Gabriel Shamir; disegno digitale di Tonyjeff"),
    "6d8bc00657": dict(a="Paolo IV"),
    "70feef4c7e": dict(a="foto della Casa Bianca"),
    "7de4c51dfc": dict(a="miniatore inglese sconosciuto, attivo a Cirencester verso il 1170"),
    "bf561c7b20": dict(a="miniatore sconosciuto"),
    "f86ede69ba": dict(a="artista sconosciuto, Roma, fine del II secolo"),
    "7cd19ad470": dict(a="artista sconosciuto, Roma, III secolo"),
    "89c108538d": dict(a="Maestro del Registrum Gregorii"),
    "62a0e27cc8": dict(a="Maestri di Zweder van Culemborg"),
    "57f6f0238c": dict(a="attribuito a Domenico Ghirlandaio, Biagio d'Antonio o Cosimo Rosselli"),
    "0ba53cb81e": dict(a="Sailko"),
    "be186e26c7": dict(a="Abbazia di San Gallo"),
    "289f201998": dict(a="American Colony, Gerusalemme, reparto fotografico"),
    "b8c8fd333a": dict(a="Heinrich Hofmann", alt="Dipinto: Gesù, in tunica rossa e manto scuro, indica con le mani due poveri sullo sfondo; accanto a lui un giovane con il turbante e un ricco mantello chiaro abbassa lo sguardo"),
    "1abec812de": dict(a="autore sconosciuto; immagine rielaborata da Marsyas", alt="Affresco antico: Samuele, più alto degli altri, versa l'olio da un corno sul capo di Davide, vestito di viola; intorno, in fila, i fratelli in vesti rosse, gialle e arancioni"),
    "b28df4ca1c": dict(alt="Ritratto dipinto di David Hume, con la parrucca grigia e un abito rosso ricamato d'oro"),
    "ebb216371c": dict(alt="Affresco: quattro donne attorno a un sarcofago di marmo; una si china a guardarci dentro e lo trova vuoto. Un angelo vestito di bianco, seduto sul bordo, indica in alto, dove appare il Risorto in una luce. A sinistra prega un santo domenicano"),
    "94476256e3": dict(alt="Una pergamena medievale scritta a mano: il documento del concordato di Worms. In basso c'è il timbro dell'archivio"),
    "a0c1598c8a": dict(alt="Incisione: il profeta Amos, solo su un'altura, avvolto nel mantello, a capo chino e con le braccia conserte"),
    "a6e1433754": dict(alt="Dipinto di van Hemessen: a sinistra il re con la corona e due contabili, al centro il libro dei conti aperto e le monete, a destra il servo con le mani intrecciate; sullo sfondo piccole figure fra antiche rovine"),
    "c3cc38506c": dict(alt="Pagina di un registro medievale scritta a mano: il Dictatus papae, un elenco di frasi brevi, ognuna con il suo numero romano"),
    "870f65e900": dict(alt="Particolare di un affresco: a sinistra Platone, anziano, con la barba bianca e il mantello rosso, indica il cielo; a destra Aristotele, con il mantello azzurro e un libro in mano, tende la mano aperta verso terra"),
}
# Opere che non si pubblicano, anche se sono in una lezione: impronta, file su Commons, motivo.
ESCLUSE = [("701fe25ea0", "File:Alfred_Adler.jpg", "ritratto di Adler: disegno di autore ignoto, dichiarato libero da chi l'ha caricato, che non risulta averlo fatto")]
# Lo stesso scatto preso da due file diversi di Commons: nel museo si tiene il più grande.
DOPPIE = {"9316a62765": "286c9a3e38", "1783a97100": "77fb08db7e"}

def avviso(testo, tipo="warning"):
    """Una riga che GitHub mostra in cima alla pagina dell'Action."""
    print(f"::{tipo}::" + str(testo).replace("%", "%25").replace("\n", " "))

def fermati(perche):
    avviso(perche + ". Non ho scritto niente.", "error"); sys.exit(1)

def leggi(p, vuoto=None):
    """Il file JSON; se c'è ma non si legge ci si ferma (vuoto: che cosa usare se il file non c'è)."""
    try:
        with open(P(p), encoding="utf-8") as f: d = json.load(f)
        if isinstance(d, dict): return d
    except FileNotFoundError:
        if vuoto is not None: return vuoto
    except (OSError, ValueError): pass
    fermati(f"{p} non si legge")

def scrivi(p, testo):
    """Scrive solo se cambia, e in un colpo solo: mai un file a metà."""
    b = testo.encode("utf-8") if isinstance(testo, str) else testo
    try:
        with open(P(p), "rb") as f:
            if f.read() == b: return False
    except OSError: pass
    os.makedirs(os.path.dirname(P(p)), exist_ok=True)
    with open(P(p) + ".tmp", "wb") as f: f.write(b)
    os.replace(P(p) + ".tmp", P(p)); return True

# una voce per riga: un cambiamento tocca poche righe e git unisce da solo le modifiche lontane
J = lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":"))
a_righe = lambda d: "{\n" + ",\n".join(f"{J(k)}:{J(v)}" for k, v in d.items()) + "\n}"
ordina = lambda d, chiavi: {k: d[k] for k in chiavi.split() if d.get(k) is not None}

def slug(s):
    s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:48].strip("-")

def file_di(lez, est, anche_mancante=False):
    mat = lez.get("materiali")
    for m in mat if isinstance(mat, list) else []:
        f = str(m.get("file") or "") if isinstance(m, dict) else ""
        if re.search(est + r"$", f, re.I) and not re.match(r"https?:", f) and (anche_mancante or os.path.exists(P(f.lstrip("/")))): return f.lstrip("/")
    return ""

def segno_di(p):
    """Impronta del contenuto: cambia anche se il file resta della stessa grandezza."""
    with open(P(p), "rb") as f: return hashlib.sha1(f.read()).hexdigest()[:12]

SCONOSCIUTO = r"(?:autore |author )?(?:unknown|anonymous|anonim[oaie]|sconosciut[oaie]|ignot[oaie])(?: author| artist| photographer)?"
INGLESE = [(r"^(?:photo(?:graph)?|picture|image)(?: taken)? by (?:the )?", ""), (r",\s*photographer$", ""), (r"^(?:a )?copy (?:of|after) ", "copia da "), (r"^after ", "da "), (r"^attributed to ", "attribuito a "),
           (r"^reworked by ", "rielaborazione di "), (r"\bworkshop of\b", "bottega di"), (r"^pope ", "papa "), (r"\bunknown author\b", "autore sconosciuto"), (r"\bunknown (?:artist|painter)\b", "artista sconosciuto"), (r"\bunknown photographer\b", "fotografo sconosciuto"),
           (r"\bbenedictine abbey of\b", "abbazia benedettina di"), (r"\bLysippos\b", "Lisippo")]
def pulisci(a):
    """Il campo autore copiato da Wikimedia Commons, come si legge in una didascalia italiana."""
    a = re.sub(r"\s+", " ", str(a or ""))
    a = re.sub(r"\s*(?:: Immagine )?Info about artwork.*|\s*\bQS:P\d+.*|\[[^\]]*(?:nécessaire|needed|senza fonte)[^\]]*\]", "", a)
    a = re.sub(r"\(\s*(?:https?://|www\.)[^)]*\)|(?:https?://|www\.)\S+", "", a)
    a = re.sub(r"\s+([,;.)])", r"\1", a).strip(" ,;:·-–—/").rstrip(". ")
    if not a or re.fullmatch(rf"{SCONOSCIUTO}(?:[ ,;/()]+{SCONOSCIUTO})*\)?", a, re.I): return "autore sconosciuto"
    for da, in_ in INGLESE: a = re.sub(da, in_, a, flags=re.I)
    return re.sub(r"^(.{4,}?)[ ,;/]+\1$", r"\1", a).rstrip(". ")      # nome ripetuto due volte

def immagini_di(percorso):
    """[(impronta, dati, crediti, misure)] dal blocco IMMAGINI. None se il blocco manca o non si legge, [] se c'è ma non dà immagini valide."""
    from PIL import Image
    with open(P(percorso), encoding="utf-8", errors="replace") as f: s = f.read()
    i = re.search(r"\b(?:var|let|const)\s+IMMAGINI\s*=\s*(?=\{)", s)
    if not i: return None
    try: o, _ = json.JSONDecoder().raw_decode(s[i.end():])
    except ValueError: avviso(f"{percorso}: il blocco IMMAGINI non è JSON valido, restano le immagini di prima"); return None
    out = []
    for nome, v in o.items():
        no = lambda m: avviso(f"{percorso}, immagine «{nome}»: {m}")
        if not isinstance(v, dict): no("senza crediti, non la uso"); continue
        lic, m = str(v.get("licenza") or "").strip(), re.match(r"data:image/[\w.+-]+;base64,(.*)", str(v.get("src") or ""), re.S)
        if not LIBERE.match(lic) or CHIUSE.search(lic): no(f"licenza «{lic}» non libera, non la uso"); continue
        if re.match(r"cc[ -]by", lic, re.I) and not str(v.get("autore") or "").strip(): no(f"{lic} senza autore, non la uso"); continue
        try:
            raw = base64.b64decode(m.group(1)); h = hashlib.sha1(raw).hexdigest()[:10]
            if esclusa(h, v.get("url")): no("è fra le ESCLUSE, non la uso"); continue
            mis = Image.open(io.BytesIO(raw)).convert("RGB").size
        except Exception as e: no(f"file rovinato ({type(e).__name__}), resta quella di prima se c'era"); out.append((None, None, v, None)); continue
        out.append((h, raw, v, mis))
    return out

esclusa = lambda h, u: any(h == x or f in str(u or "") for x, f, _ in ESCLUSE)
def stessa(a, b, ritagli=True):
    """La stessa opera in due file diversi: stessa fonte (senza ritagli: anche stesse proporzioni) o, per ritrovarla, stesso titolo."""
    if a.get("u") and a["u"] == b.get("u"): return ritagli or abs(a["w"] * b["h"] / (a["h"] * b["w"]) - 1) < .01
    return ritagli and bool(a.get("t")) and a["t"] == b.get("t")

def riquadro(W, H, w, h, fx, fy):
    r = w / h
    if W / H > r: nw = H * r; x = min(max(0, W * fx / 100 - nw / 2), W - nw); return x, 0, x + nw, H
    nh = W / r; y = min(max(0, H * fy / 100 - nh * .38), H - nh); return 0, y, W, y + nh

def ritaglia(im, w, h, fx, fy):
    from PIL import Image
    im = im.crop(tuple(int(v) for v in riquadro(*im.size, w, h, fx, fy))); k = 1 if im.size[0] >= w * .6 else .75
    return im.resize((int(w * k), int(h * k)), Image.LANCZOS)

def nel_ritaglio(o, p):
    """Dove finisce il punto p dell'opera dentro la copertina 3:2, in percento."""
    x, y, x2, y2 = riquadro(o["w"], o["h"], 3, 2, *p)
    return [round(min(100, max(0, v))) for v in ((o["w"] * p[0] / 100 - x) / (x2 - x) * 100, (o["h"] * p[1] / 100 - y) / (y2 - y) * 100)]

def oggetti_delle_unita(uda, lezioni, prima, per_file):
    """L'oggetto segue la sua unità anche se il titolo cambia; mai lo stesso oggetto a due unità."""
    chiavi = [f"{u['anno']}|{u['titolo']}" for u in uda]; unita = {k: prima[k] for k in chiavi if k in prima}; voti = []
    for k in [k for k in chiavi if k not in unita]:
        v = [per_file[f]["g"] for l in lezioni if f"{l.get('anno')}|{l.get('uda')}" == k for f in [file_di(l, r"\.html?")] if per_file.get(f, {}).get("g")]
        voti += [(v.count(g), k, g) for g in set(v)]
    for _, k, g in sorted(voti, reverse=True):
        if k not in unita and g not in unita.values(): unita[k] = g
    for a in sorted({k.split("|")[0] for k in chiavi}):       # un'unità sparita e una nuova, nello stesso anno: ha solo cambiato nome
        perse = [g for k, g in prima.items() if k.split("|")[0] == a and k not in chiavi and g not in unita.values()]; nuove = [k for k in chiavi if k.split("|")[0] == a and k not in unita]
        if len(perse) == len(nuove) == 1: unita[nuove[0]] = perse[0]
        elif nuove: avviso(f"unità senza oggetto 3D, si vede la vetrata dell'anno: {', '.join(nuove)} (vedi grafica/README.md)", "notice")
    return {k: unita[k] for k in chiavi if k in unita}

def esegui(controlla=False, forza=False):
    from PIL import Image
    lezioni = leggi("data/lezioni.json").get("lezioni"); uda = leggi("data/uda.json").get("uda")
    for n, d in (("lezioni", lezioni), ("uda", uda)):
        if not isinstance(d, list) or not d: fermati(f"data/{n}.json è vuoto")
    lezioni = [l for l in lezioni if isinstance(l, dict)]; uda = [u for u in uda if isinstance(u, dict) and u.get("anno") and u.get("titolo")]
    I = leggi("data/immagini.json", {}); S0 = leggi("data/schede.json", {}); A = leggi("data/approfondimenti.json", {})
    cop0 = I.get("copertine", {}); opere = {h: {**o, "l": []} for h, o in I.get("opere", {}).items() if not esclusa(h, o.get("u"))}; prima = {h: dict(o) for h, o in opere.items()}
    per_file = {c["da"]: c for c in cop0.values() if c.get("da")}; sch_file = {v["da"]: v for v in S0.values() if v.get("da")}
    in_catalogo = {file_di(l, r"\.html?") for l in lezioni} | {file_di(l, r"\.pdf") for l in lezioni}
    cop, sch, raws, viste, toccate, tagli, segni, fatti = {}, {}, {}, set(), set(), set(), {}, []
    webp = lambda h: [P("assets/opere", h + ".webp"), P("assets/opere/m", h + ".webp")]
    unita = oggetti_delle_unita(uda, lezioni, I.get("unita", {}), per_file)

    def di_prima(d0, per, f, k):
        """La voce già nota: per nome del file, o per titolo se il suo file non è di un'altra lezione."""
        v = per.get(f) or (d0[k] if k in d0 and (d0[k].get("da") or "") not in in_catalogo - {f, ""} else None)
        return dict(v) if v else None

    def immagini(f, vecchia):
        """Le opere della lezione, rilette solo se il file è cambiato. Restituisce (impronte, segno)."""
        segno = segno_di(f); note = [h for h in vecchia.get("im", []) if h in opere]
        if vecchia.get("segno") == segno and all(os.path.exists(x) for h in note for x in webp(h)): return note, segno
        lette = immagini_di(f)
        if lette is None: return note, segno      # senza blocco dei crediti restano quelle già note
        ims = []
        for h, raw, v, mis in lette:
            nuova = dict(t=str(v.get("titolo") or v.get("alt") or "").strip(), a=str(v.get("autore") or ""), lic=str(v.get("licenza") or "").strip(), u=str(v.get("url") or "").strip(), alt=str(v.get("alt") or "").strip())
            if not h: h = next((x for x in note if stessa(prima[x], nuova)), None); mis = None      # rovinata: resta quella di prima
            if not h: continue
            if mis:
                nuova.update(w=mis[0], h=mis[1])
                sua = h if h in opere else next((x for x in opere if x == DOPPIE.get(h) or (opere[x]["w"] >= mis[0] and stessa(opere[x], nuova, False))), h)
                if sua != h:      # un'altra copia, non più grande, di un'opera che c'è già: si usa quella
                    if sua in note and len(I["opere"][sua]["l"]) == 1 and sua not in toccate: opere[sua].update({x: y for x, y in nuova.items() if y and x not in "wh"})
                    toccate.add(sua); ims += [sua] * (sua not in ims); continue
                raws[h] = raw; o = opere.get(h)
                if not o:
                    opere[h] = o = {**nuova, "l": []}; avo = next((x for x in note if stessa(prima[x], nuova, False)), None)
                    if avo and prima[avo].get("come", avo) in CORREZIONI: o["come"] = prima[avo].get("come", avo)      # stessa opera, file rifatto: le correzioni la seguono
                elif h not in toccate:      # titolo e descrizione li dà la prima lezione che la usa; autore, licenza e fonte l'ultima corretta
                    o.update({x: y for x, y in nuova.items() if (y or x == "a") and (h not in viste or x in ("a", "lic", "u"))})
                toccate.add(h)
            if h not in ims: ims.append(h)
        return ims, segno

    def copertina(c, ims, g, l):
        if c.get("o") and c["o"] not in ims:      # l'immagine di copertina è stata tolta o rifatta
            h = next((h for h in ims if c["o"] in prima and stessa(prima[c["o"]], opere[h])), None)
            if h: c["o"] = h; tagli.add(c["f"])
            else: c = {}
        if c.get("o") or c.get("fissa"): return c
        h = next((h for h in ims if opere[h]["w"] >= MINIMO), None)
        if h:
            nome = base = f"copertine/{l['anno']}-{slug(l['titolo'])}-{h[:6]}"; n = 1; presi = {x["f"] for x in (*cop0.values(), *cop.values())}
            while nome + ".webp" in presi: n += 1; nome = f"{base}-{n}"
            c = dict(f=nome + ".webp", o=h, p=[50, 24 if opere[h]["h"] > opere[h]["w"] else 45]); tagli.add(c["f"])
        elif not c.get("f", "").startswith("copertine/") or (g and VISTE.match(c["f"]) and c["f"][10:13] != g):      # l'oggetto dell'unità non è una scelta: si ricalcola
            v = f"vetrate/anno-{l['anno']}.webp"; c = dict(f=f"oggetti/{g}-m.webp" if g else v if os.path.exists(P("assets", v)) else "vetrate/rosone.webp")
        return c

    for l in lezioni:
        if not all(isinstance(l.get(x), (str, int)) and l[x] for x in ("anno", "uda", "titolo")):
            avviso(f"lezione «{l.get('titolo') or '?'}» senza anno, unità o titolo: restano i dati di prima")
            for est, d0, d in ((r"\.html?", cop0, cop), (r"\.pdf", S0, sch)): d.update({x: dict(v) for x, v in d0.items() if v.get("da") == file_di(l, est, True)})
            continue
        k = "|".join((str(l["anno"]), l["uda"], l["titolo"])); g = unita.get(f"{l['anno']}|{l['uda']}")
        for tipo, est, d0, per, d in (("la lezione interattiva", r"\.html?", cop0, per_file, cop), ("il fascicolo", r"\.pdf", S0, sch_file, sch)):
            detto = file_di(l, est, True); f = file_di(l, est); vecchia = None
            try:
                vecchia = di_prima(d0, per, f or detto, k)
                if detto and not f: raise FileNotFoundError("il file non c'è")
                if d is cop:
                    if not f:      # il file è stato tolto (magari per rimetterlo): resta la copertina di prima
                        if vecchia: cop[k] = {**copertina(vecchia, [h for h in vecchia.get("im", []) if h in opere], g, l), **{x: vecchia[x] for x in ("da", "segno", "im") if x in vecchia}, "g": g or vecchia.get("g")}
                        continue
                    ims, segno = immagini(f, vecchia or {}); viste.update(ims)
                    cop[k] = {**copertina(vecchia or {}, ims, g, l), "da": f, "segno": segno, "im": ims, "g": g or (vecchia or {}).get("g")}
                elif f:
                    segni[k] = segno = segno_di(f)
                    if not vecchia or vecchia.get("segno") != segno:
                        nuova = scheda(f); fatti.append("scheda " + f)
                        if not nuova: avviso(f"{f}: impaginazione diversa dal solito, la scheda del fascicolo non si mostra"); fatti.pop(); continue
                        vecchia = {**nuova, "segno": segno, "letto": (vecchia or {}).get("letto")}
                    sch[k] = {**vecchia, "da": f}
            except Exception as e:
                avviso(f"{detto or l['titolo']}: {tipo} non si legge ({e or type(e).__name__}), restano i dati di prima")
                if vecchia: d[k] = vecchia
                if d is sch: segni.pop(k, None)
    # le lezioni di ogni opera
    for k, c in cop.items():
        c["im"] = [h for h in c.get("im", []) if h in opere]
        for h in c["im"]:
            if k.split("|", 2) not in opere[h]["l"]: opere[h]["l"].append(k.split("|", 2))
    # la stessa opera in due file: ne resta una, la più grande, con le lezioni di tutte e due
    alias, vive = {}, [h for h in opere if opere[h]["l"]]
    for i, a in enumerate(vive):
        for b in vive[i + 1:]:
            if a in alias or b in alias or not (DOPPIE.get(a) == b or DOPPIE.get(b) == a or stessa(opere[a], opere[b], False)): continue
            si, no = (b, a) if (opere[b]["w"], DOPPIE.get(a) == b) > (opere[a]["w"], False) else (a, b)
            alias[no] = si; opere[si]["l"] += [x for x in opere[no]["l"] if x not in opere[si]["l"]]; opere[no]["l"] = []
            if opere[no].get("come", no) in CORREZIONI and si not in CORREZIONI: opere[si].setdefault("come", opere[no].get("come", no))
    for c in cop.values():
        c["im"] = list(dict.fromkeys(alias.get(h, h) for h in c["im"]))
        if c.get("o") in alias: c["o"] = alias[c["o"]]
    pos = {k: i for i, k in enumerate(cop)}
    for h, o in list(opere.items()):
        if not o["l"]: del opere[h]; continue      # non è più in nessuna lezione
        o["a"] = pulisci(o["a"]); o.update(CORREZIONI.get(o.get("come", h), {})); o["l"].sort(key=lambda x: pos.get("|".join(x), 0))
        opere[h] = ordina(o, "t a lic u alt w h solo come l")
    for c in cop.values():
        if c.get("o"):
            q = nel_ritaglio(opere[c["o"]], c["p"])
            if q != c.get("q") or not os.path.exists(P("assets", c["f"])): c["q"] = q; tagli.add(c["f"])      # nuova, o punto p cambiato a mano
    # gli approfondimenti da leggere nel sito seguono il fascicolo; se il fascicolo cambia, il testo convertito è vecchio
    A2 = {}
    for ka, v in A.items():
        nome = os.path.splitext(os.path.basename(v.get("f", "")))[0]; k = next((k for k, x in sch.items() if os.path.splitext(os.path.basename(x["da"]))[0] == nome), ka)
        s = sch.get(k); visto = (s or S0.get(k) or {}).get("letto")
        if k not in sch: avviso(f"{k}: c'è un testo da leggere nel sito, ma nel catalogo non trovo né questo titolo né il suo fascicolo. Va corretto a mano data/approfondimenti.json")
        if k not in segni: A2[k] = v; continue      # fascicolo non trovato o illeggibile: si tiene
        testo = segno_di(v["f"]) if os.path.exists(P(v["f"])) else ""
        if visto and visto.split("/")[0] != segni[k] and visto.split("/")[1] == testo:
            avviso(f"{k}: il fascicolo è cambiato, tolgo il testo da leggere nel sito. Va rifatto con grafica/approfondimenti.py e rimesso in data/approfondimenti.json"); continue
        A2[k] = {**v, "figure": [{**x, "id": alias.get(x.get("id"), x.get("id"))} for x in v["figure"]]} if v.get("figure") else v
        if s: s["letto"] = f"{segni[k]}/{testo}"
    for k in sch:
        if k not in A2: sch[k].pop("letto", None)
        sch[k] = ordina(sch[k], "s i m c d n da segno letto")
    cop = {k: ordina(c, "f o p q fissa g im da segno") for k, c in cop.items()}
    if not forza:
        for n, a, b in (("le opere", I.get("opere", {}), opere), ("le copertine", cop0, cop), ("le schede", S0, sch)):
            if len(a) > 5 and len(b) * 2 <= len(a): fermati(f"{n} passerebbero da {len(a)} a {len(b)}: controlla data/lezioni.json e la cartella uploads (se è giusto così: --forza)")

    # da qui in poi si scrive
    mancano = [h for h in opere if not all(os.path.exists(x) for x in webp(h))]
    for h in mancano:
        if h not in raws: avviso(f"manca assets/opere/{h}.webp e nella lezione non lo ritrovo ({opere[h]['t']})")
    mancano = [h for h in mancano if h in raws]; usate = {c["f"] for c in cop.values()}
    via = [x for h in I.get("opere", {}) if h not in opere for x in webp(h)] + [P("assets", c["f"]) for c in cop0.values() if c.get("o") and c["f"].startswith("copertine/") and not VISTE.match(c["f"]) and c["f"] not in usate]
    via = [x for x in dict.fromkeys(via) if os.path.exists(x)]; tagli = {c["f"]: c for c in cop.values() if c["f"] in tagli and (c["o"] in raws or os.path.exists(webp(c["o"])[0]))}
    fatti += ["opera " + h for h in mancano] + ["copertina " + f for f in tagli] + ["tolto " + os.path.relpath(x, RADICE) for x in via]
    testi = {"data/immagini.json": "{\n" + ",\n".join(f"{J(n)}:{a_righe(d)}" for n, d in (("opere", opere), ("copertine", cop), ("unita", unita), ("camere", I.get("camere", {})))) + "\n}\n", "data/schede.json": a_righe(sch) + "\n"}
    if A2 != A: testi["data/approfondimenti.json"] = a_righe(A2) + "\n"
    conto = f"{len(opere)} opere, {len(cop)} copertine, {len(sch)} schede"
    if controlla:
        fatti += ["dati " + p for p, t in testi.items() if not os.path.exists(P(p)) or open(P(p), encoding="utf-8").read() != t]
        print(f"{conto}; da fare: {len(fatti)}", *fatti, sep="\n  "); return fatti
    def salva(im, p, q): b = io.BytesIO(); im.save(b, "WEBP", quality=q, method=6); scrivi(p, b.getvalue())
    intera = lambda h: Image.open(io.BytesIO(raws[h]) if h in raws else P("assets/opere", h + ".webp")).convert("RGB")
    for h in mancano:
        im = intera(h)
        for d, lato, q in (("assets/opere", 1400, 78), ("assets/opere/m", 640, 74)): c = im.copy(); c.thumbnail((lato, lato), Image.LANCZOS); salva(c, f"{d}/{h}.webp", q)
    for f, c in tagli.items(): salva(ritaglia(intera(c["o"]), 720, 480, *c["p"]), "assets/" + f, 74)
    fatti += ["dati " + p for p, t in testi.items() if scrivi(p, t)]
    for x in via: os.remove(x)
    print(f"Immagini: nessuna novità ({conto})." if not fatti else f"Immagini: {conto}. Novità: {len(fatti)}.\n  " + "\n  ".join(fatti))
    return fatti

def scheda(percorso):
    """Sottotitolo, attacco, capitoli e minuti: il corpo del carattere dice che cos'è ogni riga. None se l'impaginazione non è la nostra."""
    from pdfminer.high_level import extract_pages
    from pdfminer.layout import LTChar, LTTextLine
    righe, parole, tutte = [], 0, 0
    for ip, pg in enumerate(extract_pages(P(percorso))):
        pila, r = [pg], []
        while pila:
            o = pila.pop()
            if isinstance(o, LTTextLine):
                c = [x for x in o if isinstance(x, LTChar) and x.get_text().strip()]
                if c:
                    d = {}
                    for x in c: q = (round(x.size, 1), "Bold" in x.fontname); d[q] = d.get(q, 0) + 1
                    r.append((-round(o.y0), o.x0, max(d, key=d.get), re.sub(r"\s+", " ", o.get_text()).strip(), o.y0))
            elif hasattr(o, "__iter__"): pila += list(o)
        for _, _, (corpo, grassetto), t, y in sorted(r):
            if y < 60 and corpo < 9.6: continue
            n = len(re.findall(r"\w+", t)); righe.append((corpo, grassetto, t, y)); tutte += n; parole += n if corpo in (11.5, 10.8, 11.7, 12.0) else 0
    pulita = lambda t: re.sub(r"\s*\[\d+(?:\s*[,;–-]\s*\d+)*\]", "", t).strip()
    prosa = lambda corpo: pulita(" ".join(t for c, g, t, y in righe if c == corpo))
    cap = []; prec = False
    for c, g, t, y in righe:
        if c == 18.6: cap = cap[:-1] + [cap[-1] + " " + t] if prec and cap else cap + [t]
        prec = c == 18.6
    if not cap or parole * 2 < tutte: return None      # minuti e capitoli sarebbero inventati
    s, i = prosa(13.0), prosa(11.7)
    if not s and i and not re.search(r"[.!?…»]\s", i) and i[-1] not in ".!?…»": s, i = i, ""      # in alcuni fascicoli il sottotitolo è scritto come un attacco
    if not i:      # niente attacco: il primo paragrafo (dentro un paragrafo le righe stanno a circa 16 punti)
        a = next((n for n, r in enumerate(righe) if r[0] == 11.5), None); z = a
        while z is not None and z + 1 < len(righe) and righe[z + 1][0] == 11.5 and 0 < righe[z][3] - righe[z + 1][3] < 19: z += 1
        i = pulita(" ".join(r[2] for r in righe[a:z + 1])) if a is not None else ""
    studio = next((n for n, r in enumerate(righe) if r[0] == 18.6 and re.match(r"(Per lo studio|Domande|Per ripassare|Studio)", r[2])), len(righe))      # prima di qui un numero col punto è solo una riga andata a capo
    dom = sum(1 for c, g, t, y in righe[studio:] if c == 11.5 and re.match(r"^\d+\.\s", t)); fonti = len({m.group(1) for c, g, t, y in righe if c == 9.4 for m in [re.match(r"^\[(\d+)\]", t)] if m})
    return dict(s=s, i=i, m=max(1, round(parole / 190)), c=[x for x in cap if not re.match(r"(Per lo studio|Domande|Fonti|Per ripassare|Studio)", x)], d=dom, n=fonti)

if __name__ == "__main__": esegui("--controlla" in sys.argv, "--forza" in sys.argv)
