/* =====================================================================
   Dati del sito: li scrive il pannello Decap in data/*.json.
   Stessa logica della versione precedente del sito (UDA e lezioni
   "automatiche", tipo di contenuto, percorsi relativi…).
   ===================================================================== */

/* cartella del sito (su GitHub Pages è /lab-irc/) */
const BASE = (() => {
  const p = location.pathname;
  return p.endsWith("/") ? p : p.substring(0, p.lastIndexOf("/") + 1);
})();

export function resolvePath(p) {
  if (!p || p === "#") return p;
  p = String(p);
  if (/^https?:\/\//.test(p)) return p;
  return BASE + p.replace(/^\/+/, "");
}

export const ANNI = [
  { n: "1", rom: "I", nome: "Primo anno", key: "primo" },
  { n: "2", rom: "II", nome: "Secondo anno", key: "secondo" },
  { n: "3", rom: "III", nome: "Terzo anno", key: "terzo" },
  { n: "4", rom: "IV", nome: "Quarto anno", key: "quarto" },
  { n: "5", rom: "V", nome: "Quinto anno", key: "quinto" },
];

/* il colore dell'anno significa solo "anno": chi non ha anno resta neutro */
export const colore = (n) => (annoMeta(n) ? `var(--lab-anno-${n})` : "var(--lab-muted)");

export function annoMeta(n) {
  return ANNI.find((a) => a.n === String(n));
}

const SAMPLE = {
  site: {
    titolo: "Lab IRC",
    sottotitolo: "Il laboratorio di Religione",
    intro: "Uno spazio per fare lezione in modo vivo: slide, documenti, video e strumenti interattivi, organizzati per anno di corso.",
    pensiero: "Le grandi domande meritano risposte all'altezza.",
    email: "",
    autore: "Matteo Sestili",
  },
  anni: {},
  materiali: [],
  strumenti: [],
  video: [],
};

async function load(p, fb) {
  try {
    const r = await fetch(resolvePath(p), { cache: "no-store" });
    if (!r.ok) throw 0;
    return await r.json();
  } catch (e) {
    return fb;
  }
}

/* i JSON del pannello hanno la forma {chiave:[...]}: li riduciamo ad array */
function pickArr(x, key) {
  if (Array.isArray(x)) return x;
  if (x && Array.isArray(x[key])) return x[key];
  return [];
}

export const normT = (s) => String(s == null ? "" : s).trim().toLowerCase();

export function ytId(u) {
  if (!u) return "";
  u = String(u).trim();
  if (/^[\w-]{11}$/.test(u)) return u;
  const m = u.match(/(?:youtu\.be\/|v=|embed\/|shorts\/)([\w-]{11})/);
  return m ? m[1] : "";
}

/* "/uploads/i-1-1-credo-non-so_fascicolo.pdf" → "I 1 1 credo non so fascicolo" */
function nomeDaFile(p) {
  if (/^https?:\/\//i.test(String(p || ""))) {
    try { return new URL(p).hostname.replace(/^www\./, ""); } catch (e) { /* prosegue */ }
  }
  let base = String(p || "").split(/[?#]/)[0].split("/").pop() || "";
  try { base = decodeURIComponent(base); } catch (e) { /* nome con % strani: resta com'è */ }
  base = base.replace(/\.[a-z0-9]+$/i, "");
  const t = base.replace(/[-_]+/g, " ").replace(/\s+/g, " ").trim();
  return t ? t.charAt(0).toUpperCase() + t.slice(1) : "Materiale";
}

function tipoDaFile(file, link) {
  const f = String(file || "").toLowerCase().split(/[?#]/)[0];
  if (/\.html?$/.test(f)) return "Artefatto interattivo";
  if (/\.(pptx?|odp|key)$/.test(f)) return "Slide";
  if (f) return "Documento/PDF";
  return link ? "Link" : "Documento/PDF";
}

/* titolo di default di un file DENTRO una lezione: la lezione ha già il suo
   titolo, il file dice solo che cosa è (mai il nome del file) */
function titoloDefault(file, link) {
  const f = String(file || "").toLowerCase().split(/[?#]/)[0];
  if (/\.html?$/.test(f)) return "Lezione interattiva";
  if (/\.pdf$/.test(f)) return "Fascicolo di studio";
  if (/\.(pptx?|odp|key)$/.test(f)) return "Slide";
  return nomeDaFile(file || link);
}

/* ---------- titoli puliti (SOLO per la visualizzazione) ----------
   Gli indirizzi (#anno/…) e le chiavi del percorso restano sul titolo grezzo,
   così i link condivisi e i sigilli non cambiano. */
const PREFISSO_NUMERO = /^(?:uda|unità|unita|lezione|lez\.?)\s*(\d+)\s*[-–—:.·]?\s*/i;
export function titoloPulito(t) {
  t = String(t == null ? "" : t).replace(/\s+/g, " ").trim();
  let numero = null;
  const m = PREFISSO_NUMERO.exec(t);
  if (m && t.length > m[0].length) { numero = +m[1]; t = t.slice(m[0].length).trim(); }
  if (t) t = t.charAt(0).toUpperCase() + t.slice(1);
  return { titolo: t, numero };
}
const escRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
/* «Lez. Interattiva - <titolo lezione>» → «Lezione interattiva» */
export function titoloMateriale(t, lez) {
  t = String(t == null ? "" : t).replace(/\s+/g, " ").trim();
  if (lez) {
    const L = escRe(String(lez).replace(/\s+/g, " ").trim());
    if (L) t = t.replace(new RegExp("^\\s*" + L + "\\s*[-–—:·]\\s*", "i"), "").replace(new RegExp("\\s*[-–—:·]\\s*" + L + "\\s*$", "i"), "");
  }
  t = t.replace(/^Lez\.\s*(\S)/i, (m, c) => "Lezione " + c.toLowerCase()).trim();
  return t || "Materiale";
}
/* accorcia sull'ultimo spazio, mai a metà parola */
export const breve = (s, n = 34) => {
  s = String(s || "").replace(/\s+/g, " ").trim();
  if (s.length <= n) return s;
  const c = s.slice(0, n);
  return (c.includes(" ") ? c.replace(/\s+\S*$/, "") : c) + "…";
};

/* Ordine di unità e lezioni: il campo «Ordine» del pannello; se manca, il numero
   nel nome dei file («ii-1-2-…» = anno II, unità 1, lezione 2), così da sinistra a
   destra si segue sempre il percorso del corso; altrimenti l'ordine di inserimento. */
const PREFISSO_FILE = /^(?:i|ii|iii|iv|v)-(\d+)-(\d+)-/i;
function numeroDaFile(x, pos) {
  const files = [...(Array.isArray(x.materiali) ? x.materiali : []), ...(x._items || [])].map((m) => String(m.file || "").split("/").pop());
  for (const f of files) { const m = PREFISSO_FILE.exec(f); if (m) return +m[pos]; }
  return null;
}
function ordineDi(x, pos) {
  if (x.ordine != null && x.ordine !== "" && !isNaN(+x.ordine)) return +x.ordine;
  const n = numeroDaFile(x, pos);
  return n == null ? 999 : n;
}
const byOrdineLezione = (a, b) => ordineDi(a, 2) - ordineDi(b, 2) || (a._i || 0) - (b._i || 0);
const byOrdineUda = (a, b) => ordineDi(a, 1) - ordineDi(b, 1) || (a._i || 0) - (b._i || 0);

/* quante unità si dicono: l'Accoglienza apre l'anno ma non è una delle unità numerate */
export const quanteUnita = (l) => l.filter((x) => !/^accoglienza/i.test(x.titolo || x.t)).length;

/* Ogni pagina visitata ha il suo numero nella cronologia del browser: così si sa se si sta tornando indietro,
   e la pagina ritrova l'altezza e le scelte che aveva quando la si è lasciata. */
export const passo = () => (history.state && history.state.passo) || 0;
let ultimoPasso = 0;
export const segnaPasso = () => { ultimoPasso = Math.max(Date.now(), ultimoPasso + 1); try { history.replaceState({ ...(history.state || {}), passo: ultimoPasso }, ""); } catch (e) { /* niente */ } };
const lasciate = {};
export const ricorda = (cosa, v) => { const p = passo(); if (p) (lasciate[p] = lasciate[p] || {})[cosa] = v; };
export const ricordato = (cosa) => (lasciate[passo()] || {})[cosa];

/* indirizzi delle pagine */
export const slug = (s) => encodeURIComponent(String(s || "").trim());
export const hrefUda = (n, uda) => `#anno/${n}/uda/${slug(uda)}`;
export const hrefLezione = (n, uda, lez) => `#anno/${n}/uda/${slug(uda)}/lezione/${slug(lez)}`;

/* ---------- vecchi titoli → nuovi (i link già condivisi continuano a funzionare) ----------
   chiave: anno + "|" + titolo vecchio (confrontato con normT) */
const ALIAS_UDA = {
  "1|accoglienza i": "Accoglienza",
  "2|accoglienza ii": "Accoglienza",
  "3|accoglienza iii": "Accoglienza",
  "4|uda 1 - riformare una chiesa, cambiare una cultura": "Riformare una Chiesa, cambiare una cultura",
  "5|accoglienza 5": "Accoglienza",
  "5|le due vie di lemaitre": "Le due vie di Lemaître",
  "3|i luoghi che cambiano la vita - regola di san benedetto": "Una regola per ricostruire: i monaci e l'Europa",
  "5|prendersi cura fino alla fine": "Il male ha l'ultima parola?",
};
const ALIAS_LEZ = {
  "1|credo, non credo, non sò": "Credo, non credo, non so",
  "2|di chi mi posso fidare": "Di chi mi posso fidare?",
  "4|presentazione corso": "Vero, possibile, giusto",
  "4|lezione 1  riformare una chiesa cambiare una cultura indulgenze": "Riformare una Chiesa: le indulgenze",
  "5|la visione cosmologica di lemaitre": "La visione cosmologica di Lemaître",
  "5|giobbe, dove comincia il mio limite": "Giobbe: perché soffre chi non ha colpa?",
  "1|il nome e la domanda": "Quanto sai di me da un'etichetta?",
  "3|il mazzo dell'estate": "Chi ha scelto davvero?",
  "5|il cuore inquieto": "Buone intenzioni, buone scelte?",
};
/* L'essenza di un titolo: senza accenti, spazi, punteggiatura e numero davanti («Lez 3 …», «UDA 4 …»). I titoli si
   ritoccano (un punto interrogativo in più, una virgola che diventa due punti) e le lezioni cambiano unità:
   i collegamenti già dati alle classi devono continuare ad aprire la stessa lezione. */
const essenza = (s) => normT(s).normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, " ").trim().replace(/^(?:uda|lez|lezione) \d+ /, "").replace(/ /g, "");
const nuovoTitolo = (alias, n, t) => { const k = Object.keys(alias).find((x) => x[0] === String(n) && x[1] === "|" && essenza(x.slice(2)) === essenza(t)); return k ? alias[k] : ""; };
export function risolviIndirizzo(D, n, uda, lezione) {
  const U = D.UDA.filter((x) => String(x.anno) === String(n)), L = D.LEZ.filter((x) => String(x.anno) === String(n));
  const tra = (lista, t) => (essenza(t) ? lista.find((x) => normT(x.titolo) === normT(t)) || lista.find((x) => essenza(x.titolo) === essenza(t)) : null);
  const u = tra(U, uda) || tra(U, nuovoTitolo(ALIAS_UDA, n, uda)), nomeU = u ? u.titolo : uda;   /* anche solo spazi o maiuscole diverse: si usa il titolo com'è nel pannello */
  if (!lezione) return [nomeU, ""];
  const qui = L.filter((x) => normT(x.uda) === normT(nomeU)), nuovo = nuovoTitolo(ALIAS_LEZ, n, lezione);
  let l = tra(qui, lezione) || tra(qui, nuovo);
  /* passata in un'altra unità: la si cerca nell'anno, e si va solo se ce n'è una sola */
  if (!l && !itemsInLezione(D, n, nomeU, lezione).length) { const e = [essenza(lezione), essenza(nuovo)].filter(Boolean), f = L.filter((x) => e.includes(essenza(x.titolo))); if (f.length === 1) l = f[0]; }
  return l ? [(tra(U, l.uda) || { titolo: l.uda }).titolo, l.titolo] : [nomeU, lezione];
}
const ACCOGLIENZE = { 1: "quanto sai di me da un'etichetta?", 3: "chi ha scelto davvero?", 5: "buone intenzioni, buone scelte?" };
/* le orme salvate con i vecchi titoli restano valide */
function migraChiave(k) {
  const p = String(k).split("|");
  if (p.length < 5) return k;
  const u = ALIAS_UDA[p[1] + "|" + p[2]]; if (u) p[2] = normT(u);
  const l = ALIAS_LEZ[p[1] + "|" + p[3]]; if (l) p[3] = normT(l);
  /* fino al 26/12/2026 l'accoglienza di prima, terza e quinta era un materiale sciolto: ora è una lezione dell'unità */
  if (p[0] === "materiale" && p[2] === "accoglienza" && !p[3] && ACCOGLIENZE[p[1]]) p[3] = ACCOGLIENZE[p[1]];
  return p.join("|");
}

export async function caricaDati() {
  const [site, anni, mat, str, vid, uda, lez, ver, nat] = await Promise.all([
    load("data/site.json", SAMPLE.site),
    load("data/anni.json", SAMPLE.anni),
    load("data/materiali.json", SAMPLE.materiali),
    load("data/strumenti.json", SAMPLE.strumenti),
    load("data/video.json", SAMPLE.video),
    load("data/uda.json", []),
    load("data/lezioni.json", []),
    load("data/verifiche.json", []),
    load("data/natale.json", []),
  ]);
  const MAT = pickArr(mat, "materiali");
  const STR = pickArr(str, "strumenti");
  const VID = pickArr(vid, "video");
  /* lo Speciale Natale sta per conto suo (natale.jsx): non è tra le lezioni e non conta da nessuna parte. Se una delle cinque
     finisce tra le unità (caricata da una pagina Importa rimasta aperta da prima), si riconosce dal nome del file e torna qui */
  const NAT = pickArr(nat, "lezioni");
  const diNatale = (l) => (Array.isArray(l.materiali) ? l.materiali : []).some((m) => { const x = m && NAT.find((y) => y.nome === String(m.file || "").split("/").pop()); if (x && !x.file) x.file = m.file; return !!x; });
  const LEZ = pickArr(lez, "lezioni").filter((l) => !diNatale(l));
  const UDA = pickArr(uda, "uda").filter((u) => normT(u.titolo) !== "speciale natale" || LEZ.some((l) => String(l.anno) === String(u.anno) && normT(l.uda) === normT(u.titolo)));

  /* i file caricati dentro una lezione ("File della lezione") diventano
     materiali di quella lezione: anno e UDA sono quelli della lezione */
  const DALLE_LEZIONI = [];
  LEZ.forEach((l) => {
    (Array.isArray(l.materiali) ? l.materiali : []).forEach((m) => {
      if (!m || (!m.file && !m.link)) return;
      DALLE_LEZIONI.push({
        ...m,
        anno: l.anno,
        uda: l.uda,
        lezione: l.titolo,
        titolo: String(m.titolo || "").trim() || titoloDefault(m.file, m.link),
        tipo: m.tipo || tipoDaFile(m.file, m.link),
      });
    });
  });

  const ITEMS = [
    ...MAT.map((x) => ({ kind: "materiale", ...x })),
    ...DALLE_LEZIONI.map((x) => ({ kind: "materiale", ...x })),
    ...STR.map((x) => ({ kind: "strumento", tipo: "Strumento", ...x })),
    ...VID.map((x) => ({ kind: "video", tipo: "Video", ...x })),
  ];

  /* se un contenuto indica la lezione ma non l'UDA, l'UDA si deduce dalla lezione */
  ITEMS.forEach((it) => {
    if (normT(it.lezione) && !normT(it.uda)) {
      const L = LEZ.find((l) => String(l.anno) === String(it.anno) && normT(l.titolo) === normT(it.lezione));
      if (L && L.uda) it.uda = L.uda;
    }
  });

  /* lo stesso file messo sia tra i Materiali sia dentro la lezione conta una volta sola */
  const visti = new Set();
  const UNICI = ITEMS.filter((it) => { const k = chiaveItem(it); if (visti.has(k)) return false; visti.add(k); return true; });

  /* posizione d'inserimento e materiali collegati: servono all'ordinamento quando manca «ordine» */
  UDA.forEach((u, i) => { u._i = i; u._items = UNICI.filter((it) => String(it.anno) === String(u.anno) && normT(it.uda) === normT(u.titolo)); });
  LEZ.forEach((l, i) => { l._i = i; l._items = UNICI.filter((it) => String(it.anno) === String(l.anno) && normT(it.lezione) === normT(l.titolo)); });

  /* le verifiche di fine unità (un gioco per UDA) stanno a parte: non sono
     materiali di una lezione e non entrano nel percorso dello studente */
  const vistiVer = new Set();
  const VER = pickArr(ver, "verifiche")
    .filter((v) => v && (v.titolo || v.file || v.link))
    .map((v, i) => ({ kind: "verifica", ...v, anno: String(v.anno == null ? "" : v.anno).trim(), tipo: v.tipo || "Gioco di verifica", _i: i }))
    .filter((v) => { const k = chiaveItem(v); if (vistiVer.has(k)) return false; vistiVer.add(k); return true; });   /* la stessa voce due volte conta una */
  const NOTA_VER = ver && !Array.isArray(ver) && ver.nota ? String(ver.nota).trim() : "";

  /* senza file la lezione di Natale non c'è ancora */
  const NATALE = NAT
    .filter((l) => l && annoMeta(l.anno) && l.titolo && l.file)
    .map((l) => ({ ...l, anno: String(l.anno), opera: l.opera || { t: l.titolo, a: "", lic: "" } }))
    .sort((a, b) => a.anno - b.anno);

  return { SITE: { ...SAMPLE.site, ...(site || {}) }, ANNIDESC: anni || {}, UDA, LEZ, ITEMS: UNICI, VER, NOTA_VER, NATALE };
}

export const matchAnno = (item, n) => String(item.anno) === String(n);

export function descAnno(D, n) {
  const a = annoMeta(n);
  return (a && D.ANNIDESC[a.key]) || D.ANNIDESC[n] || "";
}

export const itemsAnno = (D, n) => D.ITEMS.filter((it) => matchAnno(it, n));

/* UDA di un anno: quelle del pannello + cartelle "automatiche" citate dai contenuti */
export function udaForYear(D, n) {
  const list = D.UDA.filter((u) => String(u.anno) === String(n)).slice();
  const titles = new Set(list.map((u) => normT(u.titolo)));
  D.ITEMS.forEach((it) => {
    const t = normT(it.uda);
    if (matchAnno(it, n) && t && !titles.has(t)) {
      titles.add(t);
      list.push({ titolo: String(it.uda).trim(), anno: String(n), _i: 1000 + list.length, _items: D.ITEMS.filter((x) => matchAnno(x, n) && normT(x.uda) === t) });
    }
  });
  return list.sort(byOrdineUda);
}

export const itemsInUda = (D, n, titolo) =>
  D.ITEMS.filter((it) => matchAnno(it, n) && normT(it.uda) === normT(titolo));

export function lezioniForUda(D, n, udaTitolo) {
  const list = D.LEZ.filter((l) => String(l.anno) === String(n) && normT(l.uda) === normT(udaTitolo)).slice();
  const titles = new Set(list.map((l) => normT(l.titolo)));
  D.ITEMS.forEach((it) => {
    const t = normT(it.lezione);
    if (matchAnno(it, n) && normT(it.uda) === normT(udaTitolo) && t && !titles.has(t)) {
      titles.add(t);
      list.push({ titolo: String(it.lezione).trim(), anno: String(n), uda: udaTitolo, _i: 1000 + list.length, _items: D.ITEMS.filter((x) => matchAnno(x, n) && normT(x.uda) === normT(udaTitolo) && normT(x.lezione) === t) });
    }
  });
  return list.sort(byOrdineLezione);
}

export const itemsInLezione = (D, n, udaT, lezT) =>
  D.ITEMS.filter((it) => matchAnno(it, n) && normT(it.uda) === normT(udaT) && normT(it.lezione) === normT(lezT));

export function trovaUda(D, n, titolo) {
  return D.UDA.find((x) => String(x.anno) === String(n) && normT(x.titolo) === normT(titolo)) || { titolo: String(titolo || "").trim() };
}

export function trovaLezione(D, n, udaT, lezT) {
  return (
    D.LEZ.find((x) => String(x.anno) === String(n) && normT(x.uda) === normT(udaT) && normT(x.titolo) === normT(lezT)) ||
    { titolo: String(lezT || "").trim() }
  );
}

/* ---------- verifiche di fine unità ----------
   Un gioco per ogni unità, nell'ordine del corso (poi «ordine», poi l'ordine
   di inserimento). Si apre in una NUOVA SCHEDA, mai nel visore: chiede lo
   schermo intero e il mouse "catturato" e carica le sue librerie da internet,
   cose che la sandbox del visore non permette. */
export function verificheAnno(D, n) {
  const udas = udaForYear(D, n).map((u) => normT(u.titolo));
  const posUda = (v) => { const i = udas.indexOf(normT(v.uda)); return i < 0 ? 999 : i; };
  const ord = (v) => (v.ordine === "" || v.ordine == null || isNaN(+v.ordine) ? 999 : +v.ordine);
  return D.VER.filter((v) => matchAnno(v, n)).sort((a, b) => posUda(a) - posUda(b) || ord(a) - ord(b) || a._i - b._i);
}
export const verificheUda = (D, n, uda) => verificheAnno(D, n).filter((v) => normT(v.uda) === normT(uda));
export const hrefVerificheAnno = (n) => `#verifiche/anno/${n}`;
export const giocabile = (v) => azioneVerifica(v).tipo !== "nessuna";

/* L'archivio delle verifiche di un anno: le unità in ordine di corso, ognuna con le sue verifiche
   (anche nessuna: «in preparazione»). L'Accoglienza non ha una verifica di fine unità e compare
   solo se ne ha una. Le verifiche di un'unità che non c'è più (titolo cambiato) restano in fondo:
   non spariscono mai. */
const eAccoglienza = (u) => /^accoglienza(\s+([ivx]+|\d+))?$/i.test(titoloPulito(u.titolo).titolo) || numeroDaFile(u, 1) === 0;
export function archivioVerifiche(D, n) {
  const tutte = verificheAnno(D, n);
  const usate = new Set();
  const gruppi = udaForYear(D, n)
    .map((u) => {
      const verifiche = tutte.filter((v) => normT(v.uda) === normT(u.titolo));
      verifiche.forEach((v) => usate.add(v));
      return { uda: u, verifiche };
    })
    .filter((g) => g.verifiche.length || !eAccoglienza(g.uda));
  return { gruppi, altre: tutte.filter((v) => !usate.has(v)) };
}
export function azioneVerifica(v) {
  const raw = v.file || v.link || "";
  const href = raw && raw !== "#" ? resolvePath(raw) : "";
  return href ? { tipo: "esterno", href, testo: "Gioca" } : { tipo: "nessuna", testo: "Presto disponibile" };
}

/* Cosa fa il pulsante di un contenuto. Un artefatto .html si apre DENTRO il
   sito (visore in sandbox); i link esterni in una nuova scheda (molti siti
   bloccano gli iframe); gli altri file si scaricano. */
export function azione(it) {
  const fileStr = String(it.file || "");
  const isHtml = /\.html?($|\?|#)/i.test(fileStr);
  const isArt = it.kind === "strumento" || it.tipo === "Artefatto interattivo" || it.tipo === "Lezione interattiva" || isHtml;
  const raw = it.file || it.link || "";
  const href = raw && raw !== "#" ? resolvePath(raw) : "";

  if (it.kind === "video") {
    const id = ytId(it.youtube);
    return id ? { tipo: "video", id, testo: "Guarda ▶" } : { tipo: "nessuna", testo: "Video non valido" };
  }
  if (isArt && it.file) return { tipo: "visore", href, testo: "Apri" };
  if (isArt && href) {
    if (/^https?:\/\//.test(href)) return { tipo: "esterno", href, testo: "Apri ↗" };
    return { tipo: "visore", href, testo: "Apri" };
  }
  if (it.file) return { tipo: "esterno", href, testo: "Scarica" };
  if (href) return { tipo: "esterno", href, testo: "Apri ↗" };
  return { tipo: "nessuna", testo: "Presto disponibile" };
}

/* colore dell'etichetta per tipo di contenuto (come nel modello) */
export function varianteBadge(it) {
  if (it.kind === "video") return "rosa";
  if (it.kind === "strumento") return "viola";
  const t = normT(it.tipo);
  if (t === "slide") return "ciano";
  if (t.includes("pdf") || t.includes("documento")) return "verde";
  if (t.includes("artefatto") || t.includes("interattiv")) return "viola";
  if (t === "link") return "ambra";
  return "verde";
}

/* =====================================================================
   PERCORSO — le "orme" dello studente, SOLO in questo browser.
   Niente account, niente server, niente orari o conteggi di visite:
   la lista dei materiali aperti e l'ultima lezione/unità visitata.
   Se il browser non permette di salvare, si ricorda solo finché la
   pagina resta aperta (come una prima visita). In modalità LIM (lavagna
   di classe) non si legge e non si scrive nulla.
   ===================================================================== */
const CHIAVE_PERCORSO = "percorso_lab";
const VUOTO = { v: 1, aperti: [], ultima: null };
const MAX_APERTI = 377;

function leggiPercorso() {
  try {
    const x = JSON.parse(localStorage.getItem(CHIAVE_PERCORSO) || "null");
    if (x && x.v === 1 && Array.isArray(x.aperti)) {
      const aperti = [...new Set(x.aperti.filter((k) => typeof k === "string").map(migraChiave))].slice(-MAX_APERTI);
      let ultima = x.ultima && typeof x.ultima.hash === "string" ? x.ultima : null;
      if (ultima) {
        const u = ALIAS_UDA[String(ultima.anno) + "|" + normT(ultima.uda)];
        const l = ALIAS_LEZ[String(ultima.anno) + "|" + normT(ultima.lezione)];
        if (u || l) {
          const uda = u || ultima.uda, lez = l || ultima.lezione;
          ultima = { ...ultima, uda, lezione: lez || "", titolo: l || u || ultima.titolo, hash: lez ? hrefLezione(ultima.anno, uda, lez) : hrefUda(ultima.anno, uda) };
        }
      }
      return { v: 1, aperti, ultima, anno: /^[1-5]$/.test(x.anno) ? String(x.anno) : "" };
    }
  } catch (e) { /* storage bloccato o dati rovinati: si riparte vuoti */ }
  return VUOTO;
}

let statoPercorso = leggiPercorso();
const limAttivo = () => document.documentElement.hasAttribute("data-lim");

function salvaPercorso(n) {
  statoPercorso = n;
  try { localStorage.setItem(CHIAVE_PERCORSO, JSON.stringify(n)); } catch (e) { /* resta in memoria */ }
  window.dispatchEvent(new Event("lab:percorso"));
}

export const percorso = () => statoPercorso;

export function iscriviPercorso(f) {
  const su = (e) => {
    if (e.type === "storage") {
      if (e.key !== CHIAVE_PERCORSO && e.key !== null) return;
      statoPercorso = leggiPercorso();
    }
    f();
  };
  window.addEventListener("lab:percorso", su);
  window.addEventListener("storage", su);
  return () => { window.removeEventListener("lab:percorso", su); window.removeEventListener("storage", su); };
}

/* chiave stabile di un contenuto (non dipende dall'ordine nella lista) */
export const chiaveItem = (it) =>
  [it.kind || "", it.anno || "", normT(it.uda), normT(it.lezione), normT(it.file || it.link || it.youtube || it.titolo)].join("|");

export function segnaAperto(it) {
  if (limAttivo()) return;
  const k = chiaveItem(it);
  if (statoPercorso.aperti.includes(k)) return;
  salvaPercorso({ ...statoPercorso, aperti: [...statoPercorso.aperti, k].slice(-MAX_APERTI) });
}

export function segnaUltima(u) {
  if (limAttivo() || !u || !u.hash) return;
  if (statoPercorso.ultima && statoPercorso.ultima.hash === u.hash) return;
  salvaPercorso({ ...statoPercorso, ultima: { hash: u.hash, anno: String(u.anno), uda: u.uda || "", lezione: u.lezione || "", titolo: u.titolo || "" } });
}

/* l'anno scelto nella home: chi torna lo ritrova acceso */
export function segnaAnno(n) { if (!limAttivo() && statoPercorso.anno !== String(n)) salvaPercorso({ ...statoPercorso, anno: String(n) }); }

export function dimenticaPercorso() {
  try { localStorage.removeItem(CHIAVE_PERCORSO); localStorage.removeItem("lettura_lab"); } catch (e) { /* niente */ }   /* anche la grandezza del testo scelta negli approfondimenti */
  statoPercorso = VUOTO;
  window.dispatchEvent(new Event("lab:percorso"));
}

export const contaAperti = (items, set) => items.reduce((n, it) => n + (set.has(chiaveItem(it)) ? 1 : 0), 0);

/* posizione di un elemento in una lista ordinata (lezioni di un'unità, unità di un anno) */
export function vicini(list, titolo) {
  const i = list.findIndex((x) => normT(x.titolo) === normT(titolo));
  return { pos: i + 1, tot: list.length, prec: i > 0 ? list[i - 1] : null, succ: i >= 0 && i < list.length - 1 ? list[i + 1] : null };
}


/* ordine "naturale" di una lezione: prima l'attività interattiva (aggancio),
   poi slide/video/link (scoperta), infine documenti e PDF (ripasso).
   L'ordine scelto dal docente (campo "ordine", "in evidenza") vince sempre. */
export function ruolo(it) {
  const t = normT(it.tipo);
  if (it.kind === "strumento" || azione(it).tipo === "visore" || /interattiv|artefatto/.test(t)) return 0;
  if (it.kind === "video" || t === "slide" || t === "link") return 1;
  return 2;
}

export function ordinaPercorso(items) {
  const ord = (x) => (x.ordine === "" || x.ordine == null || isNaN(+x.ordine) ? Infinity : +x.ordine);
  return items
    .map((it, i) => ({ it, i }))
    .sort((a, b) => ord(a.it) - ord(b.it) || (b.it.in_evidenza ? 1 : 0) - (a.it.in_evidenza ? 1 : 0) || ruolo(a.it) - ruolo(b.it) || a.i - b.i)
    .map((x) => x.it);
}

/* ---------- ricerca: senza accenti, anche su unità e lezioni ---------- */
export const norm = (s) => String(s == null ? "" : s).normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim();

export function cerca(D, q) {
  const k = norm(q), liscio = (s) => norm(s).replace(/[^a-z0-9]+/g, " ").trim(), k2 = liscio(q);   /* un titolo si trova anche senza scrivere virgole, virgolette e due punti */
  const ha = (...v) => v.some((x) => norm(x).includes(k) || (k2.length > 1 && liscio(x).includes(k2)));
  const items = ordinaPercorso(D.ITEMS.filter((it) => ha(it.titolo, it.descrizione, it.tipo, it.uda, it.lezione)));
  const cartelle = [];
  ANNI.forEach((a) => {
    udaForYear(D, a.n).forEach((u) => {
      if (ha(u.titolo, u.descrizione)) cartelle.push({ tipo: "uda", titolo: u.titolo, anno: a.n, href: hrefUda(a.n, u.titolo) });
      lezioniForUda(D, a.n, u.titolo).forEach((l) => {
        if (ha(l.titolo, l.descrizione)) cartelle.push({ tipo: "lezione", titolo: l.titolo, uda: u.titolo, anno: a.n, href: hrefLezione(a.n, u.titolo, l.titolo) });
      });
    });
    /* i giochi di verifica: anche cercando «verifica» o «gioco» (almeno le prime tre lettere,
       non un pezzo qualsiasi: «ca» non deve elencare tutti i giochi) */
    const parola = k.length >= 3 && ["verifica", "verifiche", "gioco", "giochi"].some((w) => w.startsWith(k));
    verificheAnno(D, a.n).forEach((v) => {
      if (parola || ha(v.titolo, v.descrizione, v.uda)) cartelle.push({ tipo: "verifica", titolo: v.titolo || "Verifica di fine unità", uda: v.uda, anno: a.n, href: hrefVerificheAnno(a.n) });
    });
  });
  return { cartelle, items };
}

/* ---------- ricerca nel testo e indice dei nomi ----------
   I due file li scrive seo/indice.py a ogni sincronizzazione. Si scaricano solo
   quando servono (la prima ricerca, la prima lezione aperta) e una volta sola. */
const _unaVolta = {};
function caricaUnaVolta(p) {
  if (!_unaVolta[p]) {
    _unaVolta[p] = fetch(resolvePath(p)).then((r) => (r.ok ? r.json() : null)).catch(() => null)
      .then((x) => { if (!x) delete _unaVolta[p]; return x; });
  }
  return _unaVolta[p];
}
export const caricaIndice = () => caricaUnaVolta("data/indice-uso.json");

/* minuscole e senza accenti, carattere per carattere: le posizioni restano quelle del testo vero */
function piatto(t) {
  let o = "";
  for (let i = 0; i < t.length; i++) {
    const c = t[i], k = c.charCodeAt(0);
    if (k < 128) { o += k >= 65 && k <= 90 ? String.fromCharCode(k + 32) : c; continue; }
    const n = c.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
    o += n ? n[0] : c;
  }
  return o;
}
let _testi = null;
export function caricaTesti() {
  if (!_testi) {
    _testi = caricaUnaVolta("data/testi.json").then((x) => {
      if (!x || !Array.isArray(x.d)) { _testi = null; return null; }
      return x.d.map((d) => ({ ...d, n: d.p.map(piatto) }));
    });
  }
  return _testi;
}

/* parole della ricerca: almeno 2 lettere; «"..."» o più parole = anche la frase intera */
export function paroleRicerca(q) {
  return norm(q).replace(/["«»“”]/g, " ").split(/[^a-z0-9'’]+/).map((w) => w.replace(/^['’]+|['’]+$/g, "")).filter((w) => w.length >= 2);
}
/* cerca nel testo dei fascicoli: ogni parola deve esserci (anche come inizio di parola:
   «galile» trova Galileo e Galilea, «galileo» solo Galileo). Una voce per lezione. */
export function cercaNeiTesti(T, q) {
  const parole = paroleRicerca(q);
  if (!T || !parole.length || parole.join("").length < 3) return [];
  const re = parole.map((w) => new RegExp("(^|[^a-z0-9])(" + escRe(w) + ")", "g"));
  const frase = parole.length > 1 ? new RegExp("(^|[^a-z0-9])(" + parole.map(escRe).join("[^a-z0-9]+") + ")", "g") : null;
  const conta = (r, s) => { r.lastIndex = 0; let n = 0, m; while ((m = r.exec(s))) { n++; if (m[0].length === 0) r.lastIndex++; } return n; };
  const primo = (r, s) => { r.lastIndex = 0; const m = r.exec(s); return m ? [m.index + m[1].length, m.index + m[0].length] : null; };
  const perLez = new Map();
  T.forEach((d) => {
    const k = d.a + "|" + d.u + "|" + (d.l || d.t || "");
    const tutto = parole.map(() => false);
    const pagine = [];
    d.n.forEach((s, i) => {
      let n = 0;
      re.forEach((r, j) => { const c = conta(r, s); if (c) { tutto[j] = true; n += c; } });
      if (!n) return;
      const nf = frase ? conta(frase, s) : 0;
      const pos = (frase && nf ? primo(frase, s) : null) || primo(re[0], s) || re.map((r) => primo(r, s)).find(Boolean);
      pagine.push({ p: i + 1, n, nf, pos });
    });
    if (!pagine.length) return;
    const g = perLez.get(k) || { a: d.a, u: d.u, l: d.l, t: d.t, ok: parole.map(() => false), pagine: [], n: 0, nf: 0, docs: [] };
    tutto.forEach((x, j) => { if (x) g.ok[j] = true; });
    pagine.forEach((p) => { g.n += p.n; g.nf += p.nf; g.pagine.push({ ...p, f: d.f, testo: d.p[p.p - 1], pdf: /\.pdf$/i.test(d.f) }); });
    perLez.set(k, g);
  });
  const out = [...perLez.values()].filter((g) => g.ok.every(Boolean));
  out.forEach((g) => {
    /* la pagina migliore: prima quelle con la frase intera, poi quelle con più parole trovate */
    g.pagine.sort((x, y) => y.nf - x.nf || y.n - x.n || x.p - y.p);
    g.migliore = g.pagine[0];
  });
  return out.sort((x, y) => y.nf - x.nf || y.n - x.n || String(x.a).localeCompare(String(y.a)));
}
/* un pezzo di testo attorno alla parola trovata, con le parti da evidenziare */
export function estratto(testo, pos, parole, larg = 220) {
  const [a, b] = pos || [0, 0];
  let ini = Math.max(0, a - 80), fin = Math.min(testo.length, Math.max(b, ini + larg));
  if (ini > 0) { const sp = testo.indexOf(" ", ini); if (sp > -1 && sp < a) ini = sp + 1; }
  if (fin < testo.length) { const sp = testo.lastIndexOf(" ", fin); if (sp > b) fin = sp; }
  const pezzo = testo.slice(ini, fin), p2 = piatto(pezzo);
  const segni = [];
  parole.forEach((w) => {
    const r = new RegExp("(^|[^a-z0-9])(" + escRe(w) + ")", "g"); let m;
    while ((m = r.exec(p2))) { const s = m.index + m[1].length; segni.push([s, s + w.length]); if (m[0].length === 0) r.lastIndex++; }
  });
  segni.sort((x, y) => x[0] - y[0]);
  const parti = []; let c = 0;
  segni.forEach(([s, e]) => { if (s < c) return; if (s > c) parti.push({ t: pezzo.slice(c, s) }); parti.push({ t: pezzo.slice(s, e), m: true }); c = e; });
  if (c < pezzo.length) parti.push({ t: pezzo.slice(c) });
  return { prima: ini > 0, dopo: fin < testo.length, parti };
}
/* voci dell'indice che corrispondono alla ricerca («galileo», «galilei», «lutero»…) */
export function cercaNellIndice(I, q) {
  const k = norm(q).replace(/["«»“”]/g, "").trim();
  if (!I || k.length < 3) return [];
  return I.voci.filter((v) => v.l.length && (v.f.some((f) => f === k || (k.length >= 4 && f.startsWith(k))) || norm(v.n) === k
    || (k.length >= 4 && norm(v.n).split(/\s+/).some((w) => w.startsWith(k)))));
}
