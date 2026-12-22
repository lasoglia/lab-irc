#!/usr/bin/env python3
"""Dai fascicoli PDF alle pagine «Approfondimento» del sito (senza IA).

Ogni fascicolo ha sempre la stessa impaginazione: il carattere e il corpo dicono
che cos'è ogni riga (titolo, paragrafo, citazione, riquadro, domanda, fonte).
Il testo non viene mai cambiato: si ricompone soltanto, tolte le righe a capo.

Scrive data/approfondimenti/<nome del pdf>.json. Il sommario data/approfondimenti.json (quali
lezioni si leggono nel sito, con scena e figure) si scrive a mano.

Uso:  python grafica/approfondimenti.py [parte del nome]
Alla fine controlla i conti: ogni nota deve avere la sua fonte e nessuna frase deve restare a metà.
Se qualcosa non torna lo scrive ed esce con errore: quel fascicolo non va messo nel sito.
"""
import glob, json, os, re, sys
from multiprocessing import Pool
from pdfminer.high_level import extract_pages
from pdfminer.layout import LTChar, LTTextLine, LTRect, LTLine, LTCurve, LTAnno, LAParams

RADICE = os.environ.get("LAB_RADICE") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USCITA = os.environ.get("LAB_USCITA") or os.path.join(RADICE, "data", "approfondimenti")

def stile(c):
    n = c.fontname.split("+")[-1]
    return ("b" if "Bold" in n else "") + ("i" if "Italic" in n.split("-")[-1] or n.endswith("BoldItalic") else "")

def righe_pagina(pg):
    righe, riquadri, filetti = [], [], []
    pila = [pg]
    while pila:
        o = pila.pop()
        if isinstance(o, LTTextLine):
            car = [c for c in o if isinstance(c, LTChar) and c.get_text().strip()]
            if not car: continue
            pezzi = []
            for c in o:
                t = c.get_text().replace("\0", "")          # segni vuoti (larghi zero) accanto alle parole ebraiche
                if not t: continue
                if isinstance(c, LTAnno) or not t.strip():
                    if pezzi and not pezzi[-1][0].endswith(" "): pezzi[-1][0] += " "
                    continue
                s = stile(c)
                if pezzi and pezzi[-1][1] == s: pezzi[-1][0] += t
                else: pezzi.append([t, s])
            dim = {}
            for c in car: dim[(stile(c), round(c.size, 1))] = dim.get((stile(c), round(c.size, 1)), 0) + 1
            (st, corpo) = max(dim, key=dim.get)
            righe.append(dict(y=o.y0, y1=o.y1, x=min(c.x0 for c in car), x1=max(c.x1 for c in car), st=st, corpo=corpo, pezzi=pezzi, primo=stile(car[0])))
        elif isinstance(o, LTRect):
            if o.height > 15 and o.width > 200: riquadri.append((o.y0, o.y1))
        elif isinstance(o, (LTLine, LTCurve)):
            if o.width < 2 and o.height > 8: filetti.append((o.y0, o.y1, o.x0))
        elif hasattr(o, "__iter__"): pila += list(o)
    righe.sort(key=lambda r: (-round(r["y"], 0), r["x"]))
    return righe, riquadri, filetti

def unisci(blocco, riga):
    """Aggiunge una riga a un blocco: spazio tra le righe, le parole spezzate si ricompongono."""
    p = blocco["p"]
    if p:
        if p[-1][0].endswith("\u00ad"): p[-1][0] = p[-1][0][:-1]
        elif not p[-1][0].endswith(" "): p[-1][0] += " "
    for t, s in riga["pezzi"]:
        if p and p[-1][1] == s: p[-1][0] += t
        else: p.append([t, s])

NOTA = re.compile(r"\s*\[(\d+(?:\s*[,;–-]\s*\d+)*)\]")
def pulisci(p):
    """[['testo','i'],…] → testo con segni leggeri: *corsivo*, **grassetto**, [[n]] nota."""
    out = ""
    for t, s in p:
        t = re.sub(r"\s+", " ", t)
        if not t.strip(): out += t if not out.endswith(" ") else ""; continue
        a, b = re.match(r"^(\s*)(.*?)(\s*)$", t, re.S).group(1), re.match(r"^(\s*)(.*?)(\s*)$", t, re.S).group(3)
        x = t.strip().replace("*", "∗")
        segno = {"i": "*", "b": "**", "bi": "***"}.get(s, "")
        if a and not out.endswith(" "): out += " "
        out += segno + x + segno + (" " if b else "")
    out = re.sub(r"\s+", " ", out).strip()
    out = NOTA.sub(lambda m: "[[" + re.sub(r"\s+", "", m.group(1)) + "]]", out)
    out = re.sub(r"\*(\[\[[^\]]+\]\])\*", r"\1", out)
    out = re.sub(r"(\[\[[^\]]+\]\])\*(?=\s|$)", r"*\1", out)
    return out
piano = lambda s: re.sub(r"\[\[[^\]]*\]\]|\*+", "", s)

def converti(percorso):
    B = []            # blocchi: {t: tipo, p: pezzi}
    R = []            # tutte le righe di testo, in ordine
    cur = None
    titolo, sotto, testata = [], [], []
    in_fonti = False
    for ip, pg in enumerate(extract_pages(percorso, laparams=LAParams(boxes_flow=None, char_margin=4.0, word_margin=0.12))):
        righe, riquadri, filetti = righe_pagina(pg)
        # una sola riga visiva può arrivare a pezzi: stessa altezza e stesso corpo → si ricompone
        unite = []
        for r in righe:
            if unite and abs(unite[-1]["y"] - r["y"]) < 1.2 and unite[-1]["corpo"] == r["corpo"] and r["x"] > unite[-1]["x1"] - 1:
                q = unite[-1]
                if q["pezzi"] and not q["pezzi"][-1][0].endswith(" "): q["pezzi"][-1][0] += " "
                q["pezzi"] += r["pezzi"]; q["x1"] = r["x1"]
            else: unite.append(r)
        prec_y = None
        for r in unite:
            c = r["corpo"]
            if r["y"] < 60 and c < 9.6: continue                      # piè di pagina
            if ip == 0 and c == 10.0: testata.append(piano(pulisci(r["pezzi"]))); continue
            if c > 28: titolo.append(piano(pulisci(r["pezzi"]))); continue
            if c == 13.0: sotto.append(piano(pulisci(r["pezzi"]))); continue
            if c == 9.6: continue                                       # «materiale ad uso personale»
            r.update(pag=ip + 1, salto=None if prec_y is None else prec_y - r["y"], t0=re.sub(r"\s+", " ", "".join(a for a, _ in r["pezzi"])).strip())
            prec_y = r["y"]; R.append(r)
    # grassetto di corpo 12: titoletto (a sinistra) o frase di chiusura (centrata)? Lo dicono tutte le sue righe insieme:
    # in una chiusura una riga piena comincia a sinistra come un titoletto, ma le altre no
    neri, i = {}, 0
    nero = lambda r: r["corpo"] == 12.0 and "b" in r["st"]
    mezzo = lambda r: abs(r["x"] + r["x1"] - 595) < 4                   # a metà del foglio (A4: 595 punti)
    while i < len(R):
        j = i + 1
        if nero(R[i]):
            while j < len(R) and nero(R[j]) and (R[j]["salto"] is None or R[j]["salto"] < 20) and not R[j]["t0"].startswith("Fonti"): j += 1
            for k in range(i, j): neri[k] = "chiusa" if all(map(mezzo, R[i:j])) else "h3"
        i = j
    for i, r in enumerate(R):
        c, st, x, salto, t0 = r["corpo"], r["st"], r["x"], r["salto"], r["t0"]
        nuovo = lambda t: B.append(dict(t=t, p=[])) or B[-1]
        if c == 18.6: tipo = "h2"
        elif i in neri: tipo = neri[i]
        elif c == 11.7: tipo = "intro"
        elif c == 12.0 and st == "i": tipo = "cit"
        elif c == 9.4 and (in_fonti or re.match(r"^\[\d+\]", t0)): tipo = "fonte"     # anche se la riga è quasi tutta in corsivo
        elif c in (9.0, 9.4): tipo = "citfonte"
        elif c == 10.5: tipo = "riqtit"
        elif c == 10.8: tipo = "riq"
        elif c == 11.5: tipo = "p"
        else: tipo = "altro"
        if tipo == "h2": in_fonti = False
        if tipo == "h3" and t0.startswith("Fonti"): in_fonti = True
        if tipo == "p" and x < 82 and r["primo"].startswith("b") and re.match(r"^\d+\.\s", t0):
            cur = nuovo("dom")
        elif tipo == "p" and cur and cur["t"] == "dom" and x > 90 and (salto is None or salto < 20):
            pass
        elif tipo == "fonte":                                           # la prima riga di ogni fonte sporge a sinistra
            if x < 85 or not (cur and cur["t"] == "fonte"): cur = nuovo("fonte")
        elif cur is None or cur["t"] != tipo: cur = nuovo(tipo)
        elif tipo in ("h2", "h3", "riqtit", "chiusa", "citfonte", "cit", "intro") and (salto is None or salto < 26): pass
        elif salto is None:                                             # inizio pagina: il paragrafo continua?
            if tipo not in ("p", "riq") or not cur.get("pieno") or (re.search(r"[.!?:»…]$", piano(pulisci(cur["p"]))) and not t0[:1].islower()): cur = nuovo(tipo)
        elif salto > {"p": 19, "riq": 17.5}.get(tipo, 24): cur = nuovo(tipo)
        unisci(cur, r)
        cur["pieno"] = r["x1"] > 500
        cur["pag"] = cur.get("pag", r["pag"])
    # ricomposizione finale
    out, fonti = [], {}
    for b in B:
        s = pulisci(b["p"]); t = b["t"]
        if not s: continue
        if t == "h3" and re.match(r"^Fonti\b", piano(s)): continue
        if t == "h2" and re.match(r"^Fonti\b", piano(s)): continue
        if t == "fonte":
            m = re.match(r"^(?:—\s*)?\[\[(\d+)\]\]\s*(.*)$", s)
            if m: fonti[m.group(1)] = m.group(2)
            else: fonti["_%d" % (len(fonti) + 1)] = s                   # fonte senza numero: si tiene lo stesso
            continue
        if t in ("h2", "h3", "chiusa", "riqtit"): s = piano(s)
        if t in ("intro", "cit"): s = re.sub(r"(?<!\*)\*(?!\*)", "", s)
        if t == "citfonte":
            s = re.sub(r"\*", "", s)
            if out and out[-1]["t"] == "cit" and "f" not in out[-1]: out[-1]["f"] = s; continue
        if t == "riq" and out and out[-1]["t"] == "riqtit": out[-1] = dict(t="riq", h=out[-1]["s"], s=[s], g=b["pag"]); continue
        if t == "riq" and out and out[-1]["t"] == "riq": out[-1]["s"].append(s); continue
        if t == "riq": s = [s]
        if t == "dom":
            s = re.sub(r"^\*\*(\d+)\.\*\*\s*|^(\d+)\.\s*", "", s)
            m = re.match(r"^(.*?)\s*\**Risposta:?\**:?\s*(.*)$", s, re.S)
            d = dict(t="dom", s=(m.group(1) if m else s).strip())
            if m: d["r"] = m.group(2).strip()
            d["g"] = b["pag"]; out.append(d); continue
        out.append(dict(t=t, s=s, g=b["pag"]))
    parole = sum(len(re.findall(r"\w+", piano(" ".join(x["s"]) if isinstance(x["s"], list) else x["s"]))) for x in out)
    return dict(file="/uploads/" + os.path.basename(percorso), titolo=re.sub(r"\s+", " ", " ".join(titolo)).strip(), sottotitolo=re.sub(r"\s+", " ", " ".join(sotto)).strip(),
                testata=testata, parole=parole, blocchi=out, fonti=fonti)

def controlla(d):
    """Che cosa non torna: note senza fonte, numeri che saltano, righe rimaste fuori posto, frase finale spezzata."""
    guai, B = [], d["blocchi"]
    if not B: return ["nessun testo"]
    note = {int(k) for b in B for m in re.findall(r"\[\[([^\]]+)\]\]", json.dumps(b, ensure_ascii=False)) for k in re.findall(r"\d+", m)}
    num = [int(k) for k in d["fonti"] if k.isdigit()]
    if not d["fonti"]: guai.append("nessuna fonte")
    if num != list(range(1, len(num) + 1)): guai.append("i numeri delle fonti saltano: " + str(num))
    if note - set(num): guai.append("note senza fonte: " + str(sorted(note - set(num))))
    if any(b["t"] == "citfonte" and re.match(r"^\[\[\d+\]\]", b["s"]) for b in B): guai.append("una fonte è finita nel testo")
    ch = [i for i, b in enumerate(B) if b["t"] == "chiusa"]
    if B[-1]["t"] not in ("chiusa", "dom", "p") or (ch and ch != [len(B) - 1]): guai.append("righe fuori posto alla fine")
    if ch and (B[ch[0] - 1]["t"] == "h3" or not re.match(r"[«(]*[\dA-ZÀ-Ü]", B[ch[0]]["s"]) or not re.search(r"[.!?…»)]$", B[ch[-1]]["s"])): guai.append("la frase finale è spezzata")
    return guai

def _uno(p):
    try: return os.path.basename(p), converti(p)
    except Exception as e: return os.path.basename(p), dict(errore=repr(e))

if __name__ == "__main__":
    fs = sorted(glob.glob(os.path.join(RADICE, "uploads", "*.pdf")))
    if len(sys.argv) > 1: fs = [f for f in fs if sys.argv[1] in f]
    os.makedirs(USCITA, exist_ok=True)
    with Pool(4) as pool: R = pool.map(_uno, fs, chunksize=3)
    for n, d in R:
        json.dump(d, open(os.path.join(USCITA, n[:-4] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    guai = [(n, g) for n, d in R for g in ([d["errore"]] if "errore" in d else controlla(d))]
    for n, g in guai: print(" ·", n, "→", g)
    print(len(R), "approfondimenti,", len(guai), "da rivedere")
    sys.exit(1 if guai else 0)
