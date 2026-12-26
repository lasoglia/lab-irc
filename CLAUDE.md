# Lab IRC

Sito statico di materiali per l'ora di Religione Cattolica, online su www.labirc.it.
Il repository è pubblico: non scrivere mai qui dati personali, chiavi o nomi di studenti.

## Rami
- `main`: riceve il pannello /admin e i workflow. Le Action a orario girano solo da qui.
- `claude/lab-irc-exam-platform-v2-712y8s`: il ramo da cui si pubblica il sito. Riceve `main`
  in automatico con `sync-main-to-branch.yml`, che rigenera anche le pagine per Google e l'indice.
- Il 21/11/2026 la storia è stata ripulita (tolte `promozione/` e le versioni vecchie di `uploads/`) e i rami
  vecchi cancellati. Le copie del repository fatte prima di quel giorno vanno riscaricate e non vanno mai
  rimandate su GitHub: riporterebbero dentro la storia tolta. Matteo ha una copia di sicurezza completa.
- Giochi pesanti (più di 5 MB, i giochi 3D): non vanno in `uploads/`. La chat dei giochi li chiude a chiave
  (`admin/chiudi-gioco.mjs`, stesso lucchetto di Importa) e li pubblica su Cloudflare Pages (progetto
  `lab-irc-giochi`, https://giochi.labirc.it). Importa li collega da sola: nel catalogo scrive il link, dopo
  aver controllato che online siano chiusi a chiave e uguali. Procedura: `docs/giochi-cloudflare-pages.md`.

## Lezioni: 24 per ogni anno (dal 26/12/2026)
- `data/lezioni.json` ha 120 lezioni, 24 per anno, accoglienza compresa: il conto dei cinque anni resta uguale (decisione di Matteo).
  Lo Speciale Natale e i giochi di fine unità sono a parte e non si contano lì.
- L'accoglienza è una lezione dell'unità «Accoglienza» in tutti gli anni, con ordine 1 e un solo materiale («Lezione interattiva»):
  non torna in `data/materiali.json`.
- Cinque lezioni sono uscite dalla programmazione e dal sito, file compresi, e non vanno rimesse: «Una celebrazione basta a essere giusti?» (1),
  «Anche un buon gruppo esclude» (2), «Chi cura chi non può ricambiare?» (3), «Che cos'è l'amore per Platone?» (4), «Una vita vale meno quando
  dipende dagli altri?» (5). Gli originali li tiene Matteo.
- Se un titolo cambia parole (non solo la punteggiatura), si aggiunge a `ALIAS_LEZ` in `app/src/dati.js`: i link già dati alle classi devono aprirsi.

## Ricerca e indice del sito
- `seo/indice.py` (lo chiama `seo/genera.py` nella sincronizzazione, senza IA) scrive `data/testi.json` (testo
  dei fascicoli pagina per pagina: la casella «Cerca…» lo scarica alla prima ricerca), `data/indice-uso.json`
  e le pagine `indice/` (A–Z e una per voce; `indice/proposte/` nascosta, con i nomi da aggiungere).
- Le voci le decide Matteo in `data/indice.json` (pannello /admin → «Indice dei nomi»): nome, tipo, forme,
  esclusioni (es. «il Galileo» detto di Gesù), Wikipedia. Ogni lezione ha «Ne parlano anche…».
- `seo/indexnow.py` avvisa Bing delle pagine cambiate (codice pubblico in `indexnow.txt`). La ricerca è anche
  un indirizzo: `www.labirc.it/?q=parola`.

## Grafica del sito (dal 22/12/2026)
- Il codice sta in `app/src/` e si costruisce con `npm run build` in `app/` (scrive `assets/app.js`, `app.css`, `scena3d.js`).
- Ogni livello ha il suo materiale: cappella (home), vetrata (anno), oggetto 3D (unità), oro e smalto (lezione). Una vetrata
  si vede una volta sola per pagina: le ripetizioni non piacciono a Matteo.
- Home: `nave.jsx` per computer e LIM, `telefono.jsx` per gli schermi in verticale. La fila degli anni è una sola.
- Il museo è in pausa (`MUSEO` in `app/src/immagini.js`): le opere si vedono nelle lezioni.
- Copertine, opere e schede dei fascicoli le aggiorna la sincronizzazione con `seo/immagini.py`, senza IA. Vetrate, oggetti e
  smalti nascono in `grafica/`: istruzioni in `grafica/README.md`. Una lezione nuova riceve da sola copertina e smalti.
- Dal 26/12/2026 gli oggetti delle unità (`grafica/unita.py`) e le copertine senza opera d'arte (`grafica/scene.py`) sono scene con modelli e
  superfici vere, una diversa per ogni lezione: niente disegni semplici, niente doppioni. Il modello che si gira ha la luce già dentro
  (`grafica/forno.py`): se si rifà l'immagine di un'unità si rifà anche il suo `.glb`, se no i due non coincidono.
- Telefono: `app/src/leggero.css` toglie sfocature e movimenti continui su schermi piccoli o a tocco; la luce del rosone (`luce.js`) si ferma
  mentre la pagina scorre. Ogni effetto nuovo si prova anche lì: molti telefoni degli studenti sono lenti.
- Mascotte: smalto e filo d'oro, solo SVG (`assets/mascotte/`, istruzioni nella cartella). Forme e visi non si cambiano.
- Stampa: `app/src/stampa.css` (foglio sempre chiaro, senza comandi, con le fonti aperte). Dopo una modifica alla grafica si
  prova anche la stampa di una lezione e di un approfondimento.
- `404.html` è la pagina «non trovata» del sito: gli indirizzi vecchi `/lezioni/…` portano da soli alla lezione di oggi.
- La costruzione scrive in `index.html` un numero di versione (`?v=`) per `app.js` e `app.css`: non toglierlo, serve a non
  mescolare file vecchi e nuovi nei browser che hanno già visitato il sito.
- Nelle figure mai simboli che si prestino a equivoci (compasso, squadra, mazzuolo, cazzuola, pietra squadrata, chiave di volta, colonna spezzata, occhi,
  piramidi, triangoli raggiati) e mai volti sacri disegnati: ci sono oggetti e luoghi.

## Speciale Natale
- Cinque lezioni, una per anno, fuori dalle unità: si vedono da sole dal 6 dicembre (san Nicola) al 6 gennaio (Epifania), ora italiana, ogni anno
  (la data si guarda nel browser: `app/src/natale.jsx`). Non c'è niente da accendere o spegnere. Fuori stagione si rivedono con `www.labirc.it/?natale=1`.
- La scarpa vuota accanto al titolo è un «uovo di Pasqua»: si tocca, cadono tre palle d'oro e si legge di san Nicola. Il 6 dicembre l'invito
  dice «Oggi è san Nicola» (prova: `?natale=nicola`). È un oggetto, mai il volto del santo.
- L'elenco è `data/natale.json`, separato da lezioni e unità: così non entrano nel conto, nell'avanzamento, negli indici e nella sitemap.
  Non spostarle in `data/lezioni.json`. Le immagini sono in `assets/natale/` (`N.webp` l'opera, `N-m.webp` la scheda).
- I file si caricano da Importa, che li riconosce dal nome (`i-natale-…`, `ii-natale-…`): il nome non cambia mai.

## Social
- **Dal 21 novembre 2026 i social non passano più da questo repository** (decisione di Matteo): le Action
  social sono state tolte, la cartella `promozione/` è stata tolta dal sito e dalla storia e da qui non si
  pubblica più niente sui social. Il lavoro si riautomatizza in un progetto a parte (anche con Codex): vedi
  `docs/stato-social.md`. Non rimettere qui workflow social né file in `promozione/` (è in `.gitignore`).
- Restano qui solo come riferimento, finché non passano al progetto nuovo: gli script dei social in `seo/`
  (`social_*.py`, `promozione.py`, `rubriche.py`, `pubblica.py`, `storie.py`, reel, voce, immagini), i dati
  `data/social-*.json` e `data/rubriche.json`, gli agenti `.claude/agents/social-*` e le regole
  `.claude/social-*.md`. I workflow tolti si trovano nella storia, prima del 21/11/2026.
- L'orologio su Cloudflare (`seo/orologio-cloudflare.js`) chiama ancora le Action tolte: GitHub risponde 404
  e non succede niente; va spento dal pannello di Cloudflare.

## Regole di lavoro
- Non pubblicare mai a mano: le pubblicazioni passano sempre dalle Action.
- Non scrivere chiavi nei file: vivono nei segreti di GitHub.
- Dopo una modifica agli script social esegui `python seo/test_social.py`.
