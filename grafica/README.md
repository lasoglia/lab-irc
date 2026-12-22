# Grafica 3D del sito

Da qui nascono la cappella della home, le vetrate e gli oggetti delle unità. Al sito non serve niente di questa cartella: usa solo i file già pronti in `assets/`.

| File | Che cosa fa | Dove finisce |
|---|---|---|
| `simboli.py`, `vetrate.py` | disegnano le cinque vetrate e il rosone | `assets/vetrate/` |
| `cappella.py`, `passaggi.py` | la cappella: una foto per ogni luce, che il sito poi somma dal vivo. Due inquadrature: `larga` (computer e LIM) e `sola` (telefono: il rosone e basta) | `assets/cappella/`, `data/cappella.json` |
| `oggetti.py` | un oggetto per ogni unità: immagine, nicchia vuota e modello da girare | `assets/oggetti/` |
| `sagome.py` | gli stessi oggetti senza sfondo, per gli elenchi del telefono (`…-s.webp`) | `assets/oggetti/` |
| `smalti.py`, `figure/`, `abbina.py`, `abbinamenti.json` | gli smalti dorati delle lezioni: iniziali, capitoli, tralcio, cornice | `assets/smalti/`, `data/smalti.json` |
| `monastero.py` | il monastero in 3D della lezione di prova | `assets/oggetti/monastero.glb` |
| `glb.mjs` | alleggerisce i modelli 3D | |
| `approfondimenti.py` | trasforma un fascicolo PDF in una pagina da leggere nel sito | `data/approfondimenti/` |

Le copertine, il museo e le schede dei fascicoli invece si aggiornano da soli con `seo/immagini.py` (vedi in fondo).

Il museo è in pausa dal 22 dicembre 2026: le opere si vedono solo nelle lezioni. Per riaccenderlo: `MUSEO = true` in `app/src/immagini.js`, poi `npm run build` in `app/`.

## Aggiungere l'oggetto di un'unità nuova

Finché non c'è, il sito mostra la vetrata dell'anno: niente si rompe. Se invece un'unità cambia solo nome, l'oggetto la segue da sé.

1. In `oggetti.py` si aggiunge una funzione con la sigla dell'unità (per esempio `5-6`).
2. `LAB_LAVORO=cartella python oggetti.py render uscita 22 100 5-6` calcola l'immagine (circa 30 secondi); con `nicchia` lo sfondo e la posizione della camera; con `glb` il modello.
3. `node glb.mjs uscita assets/oggetti` alleggerisce il modello.
4. In `data/immagini.json` si scrive la sigla in `unita` e la camera in `camere` (una voce per riga).
5. `python sagome.py 5-6` ricava l'oggetto senza sfondo per il telefono. Finché manca, il telefono mostra un tondo dell'immagine normale.

Il rosone del telefono è l'immagine `sola` con sopra `assets/vetrate/rosone.webp`, più nitido: il punto esatto è in `VETRO`, in `app/src/telefono.jsx`. Se si cambia l'inquadratura di `sola` va rimisurato.

Servono Blender come modulo (`pip install bpy`, versione 5.3) e `@gltf-transform/functions`. Nella cartella di lavoro ci vuole `vetri/` con le vetrate in PNG, prodotte da `vetrate.py`.

## Gli smalti delle lezioni

Ogni livello del sito ha il suo materiale: la cappella (home), la vetrata (anno), l'oggetto (unità), l'oro e lo smalto (lezione). In una lezione la prima lettera è una miniatura e ogni capitolo del fascicolo ha un tondo di smalto. Sono solo figure: i testi restano quelli del docente.

- **Una lezione nuova non resta vuota**: finché non è abbinata, il sito sceglie le figure dalle parole dei titoli dei capitoli (`PAROLE`, in `app/src/immagini.js`). Lo stesso se un fascicolo cambia capitoli.
- **Scegliere le figure a mano**: una riga in `abbinamenti.json` («anno|unità|titolo»: una figura per capitolo, in ordine, più l'emblema), poi `python abbina.py`.
- **Una figura nuova**: si disegna a regioni piatte in un file di `figure/` (forme pronte in `_forme.py`); `python smalti.py foglio prova.png nome` la mostra, `python smalti.py figure ../assets/smalti nome` la scrive, con la copia piccola in `p/`.
- **Mai simboli che si prestino a equivoci**: niente compasso, squadra, mazzuolo, chiave di volta, pietre squadrate, colonne spezzate, occhi (nemmeno un cerchio dentro un cerchio), piramidi, triangoli raggiati. Mai volti, mai Dio, Gesù, Maria, santi o papi.
- Le iniziali nascono dal carattere Cinzel Decorative (licenza OFL): `LAB_CARATTERE=file.woff2 python smalti.py lettere cartella A B C`.

## Copertine, opere e crediti (`seo/immagini.py`)

Lo lancia la sincronizzazione. Un file rotto si salta con un avviso e restano i dati di prima; se il catalogo non si legge, o ne sparisce metà, si ferma senza scrivere niente. `python seo/immagini.py --controlla` dice che cosa farebbe, senza farlo.

- **Una copertina taglia male.** In `data/immagini.json`, alla riga della lezione, si cambia `p` e si toglie `q`. `p` è il punto dell'opera da tenere in vista, in percento da sinistra e dall'alto. Lo script rifà il ritaglio e calcola `q`, lo stesso punto dentro la copertina.
- **Una lezione con immagini deve avere come copertina un oggetto.** `f` con il file dell'oggetto, `"fissa":1`, e via `o`, `p` e `q`: quella copertina non cambia più da sola. Senza `fissa` l'oggetto lascia il posto alla prima immagine larga almeno 600 pixel.
- **Un credito o una descrizione sbagliata.** Meglio correggere la lezione. Se non si può, si aggiunge una riga a `CORREZIONI` nello script: vale sempre, anche quando la lezione cambia. Lì si mette anche `solo=1`, che toglie l'opera dal museo e la lascia nella sua lezione.
- **Un'opera da non pubblicare** (diritti dubbi): si aggiunge a `ESCLUSE`, con il motivo.
- **Cambia il PDF di una lezione che si legge nel sito.** Lo script toglie il testo vecchio e avvisa. Si rifà con `approfondimenti.py` e si rimette la riga in `data/approfondimenti.json`.
