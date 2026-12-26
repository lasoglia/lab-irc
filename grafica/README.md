# Grafica 3D del sito

Da qui nascono la cappella della home, le vetrate e gli oggetti delle unità. Al sito non serve niente di questa cartella: usa solo i file già pronti in `assets/`.

| File | Che cosa fa | Dove finisce |
|---|---|---|
| `simboli.py`, `vetrate.py` | disegnano le cinque vetrate e il rosone | `assets/vetrate/` |
| `cappella.py`, `passaggi.py` | la cappella: una foto per ogni luce, che il sito poi somma dal vivo. Due inquadrature: `larga` (computer e LIM) e `sola` (telefono: il rosone e basta) | `assets/cappella/`, `data/cappella.json` |
| `scene.py` | una scena diversa per ogni lezione che non ha un'opera d'arte come copertina | `assets/copertine/` |
| `unita.py` | un oggetto per ogni unità: l'immagine, la nicchia vuota, il contorno | `assets/oggetti/` |
| `forno.py` | lo stesso oggetto in 3D da girare, con la luce già dentro (`….glb`), e i riflessi della stanza (`riflessi-1…5.webp`) | `assets/oggetti/` |
| `sagome.py`, `monta.py` | gli stessi oggetti senza sfondo, per gli elenchi del telefono (`…-s.webp`); `monta.py` porta nel sito tutto quello che è pronto | `assets/oggetti/` |
| `banco.py`, `arredi.py`, `carte.py`, `oggetti.py` | gli attrezzi delle scene: superfici e luci, arredi, fogli scritti, forme semplici | |
| `scarica.py` | scarica da Poly Haven (CC0) i modelli, le superfici e i panorami usati nelle scene | cartella di lavoro |
| `smalti.py`, `figure/`, `abbina.py`, `abbinamenti.json` | gli smalti dorati delle lezioni: iniziali, capitoli, tralcio, cornice | `assets/smalti/`, `data/smalti.json` |
| `monastero.py` | il monastero in 3D della lezione di prova | `assets/oggetti/monastero.glb` |
| `glb.mjs` | alleggerisce i modelli 3D (`monastero.glb`; vuole `@gltf-transform/functions`) | |
| `approfondimenti.py` | trasforma un fascicolo PDF in una pagina da leggere nel sito | `data/approfondimenti/` |

Le copertine, il museo e le schede dei fascicoli invece si aggiornano da soli con `seo/immagini.py` (vedi in fondo).

Il museo è in pausa dal 22 dicembre 2026: le opere si vedono solo nelle lezioni. Per riaccenderlo: `MUSEO = true` in `app/src/immagini.js`, poi `npm run build` in `app/`.

## Prima di cominciare

Serve Blender come modulo (`pip install bpy`, versione 5.3), con `pillow` e `scipy`. `LAB_LAVORO` è la cartella di lavoro, fuori dal repository. Dentro ci vanno:

- `vetri/`: le vetrate in PNG, prodotte da `vetrate.py`;
- `ph/`: modelli, superfici e panorami di Poly Haven (pubblico dominio), li scarica `python scarica.py`;
- `caratteri/`: Caveat, EB Garamond, Cinzel, Inter e UnifrakturCook (licenza OFL).

## Aggiungere l'oggetto di un'unità nuova

Finché non c'è, il sito mostra la vetrata dell'anno: niente si rompe. Se invece un'unità cambia solo nome, l'oggetto la segue da sé.

1. In `unita.py` si aggiunge una funzione con la sigla dell'unità (per esempio `@unita('5-6')`), usando i pezzi di `arredi.py`.
2. `python unita.py render prova 12 40 5-6` fa una prova veloce. `python unita.py tutto finale 40 100 5-6` fa l'immagine, la nicchia vuota, il contorno e la posizione della camera (alcuni minuti).
3. `python forno.py finale 1536 20 5-6` fa il modello da girare: la luce si «cuoce» una volta sola nel colore, così il sito non calcola né lampade né ombre e l'oggetto è leggero anche sul telefono.
4. `python monta.py finale 5-6` porta tutto in `assets/oggetti/`, scrive la camera in `data/immagini.json` e ricava l'oggetto senza sfondo per il telefono.
5. In `data/immagini.json`, in `unita`, si scrive la sigla accanto al nome dell'unità (una voce per riga).

## Una scena per una lezione

Una lezione nuova prende da sola la prima opera d'arte che contiene. Se non ne ha, mostra l'oggetto della sua unità finché non le si prepara una scena: in `scene.py` una funzione `@scena('5-6b', 5)`, poi `python scene.py uscita 64 100 5-6b`; il file va in `assets/copertine/` e in `data/immagini.json`, alla riga della lezione, `f` diventa `copertine/5-6b.webp`.

Nelle scene ci sono solo oggetti e luoghi: mai volti sacri, mai persone, mai i simboli dell'elenco qui sotto.

Il rosone del telefono è l'immagine `sola` con sopra `assets/vetrate/rosone.webp`, più nitido: il punto esatto è in `VETRO`, in `app/src/telefono.jsx`. Se si cambia l'inquadratura di `sola` va rimisurato.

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
