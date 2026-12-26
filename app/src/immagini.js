/* =====================================================================
   Immagini del sito: copertine delle lezioni, oggetti 3D delle unità,
   opere d'arte con autore e licenza, scheda di ogni fascicolo.
   I file li scrivono gli script (data/immagini.json, data/schede.json).
   Se un file manca o una lezione è nuova, si torna alla vetrata dell'anno:
   mai un riquadro vuoto e mai un errore.
   ===================================================================== */
import { resolvePath, normT, annoMeta, norm } from "./dati.js";

const VUOTE = { opere: {}, copertine: {}, unita: {}, camere: {} };
let IMM = VUOTE, SCH = {}, CAP = null, PROVE = {}, SMA = {}, SMAC = {}, SMAE = {}, SMAU = {};
const chiavi = (o) => { const r = {}; Object.keys(o || {}).forEach((k) => { r[normT(k)] = o[k]; }); return r; };
const prendi = (p) => fetch(resolvePath(p), { cache: "no-cache" }).then((r) => (r.ok ? r.json() : null)).catch(() => null);

/* ogni file vale appena arriva, da solo: uno che non risponde non ferma gli altri.
   «arrivato» avvisa la pagina, che può essere già aperta (vedi App in main.jsx) */
export const caricaImmagini = (arrivato) => Promise.all([
  ["data/immagini.json", (i) => { IMM = { opere: i.opere || {}, copertine: chiavi(i.copertine), unita: chiavi(i.unita), camere: i.camere || {} }; }],
  ["data/schede.json", (s) => { SCH = chiavi(s); }],
  ["data/cappella.json", (c) => { CAP = c; }],
  ["data/approfondimenti.json", (p) => { PROVE = chiavi(p); }],
  ["data/smalti.json", (m) => { SMA = m; SMAC = chiavi(m.capitoli); SMAE = chiavi(m.lezioni); SMAU = chiavi(m.unita); document.documentElement.style.setProperty("--cornice", `url("${urlSmalto("cornice")}")`); }],
].map(([f, metti]) => prendi(f).then((x) => { if (x) { metti(x); arrivato && arrivato(); } }).catch(() => null)));   /* un file rovinato vale come uno che manca */
export const cappella = () => CAP;
const kL = (n, uda, lez) => normT(`${n}|${uda}|${lez}`);

/* la scheda del fascicolo: s sottotitolo, i attacco, m minuti, c capitoli, d domande, n fonti */
export const scheda = (n, uda, lez) => SCH[kL(n, uda, lez)] || null;
/* l'approfondimento da leggere nel sito (per ora solo le lezioni di prova) */
export const approfondimento = (n, uda, lez) => PROVE[kL(n, uda, lez)] || null;
export const lezioniDiProva = () => PROVE;

/* ---------- gli smalti (data/smalti.json) ----------
   capitoli: per ogni lezione la fila delle figure, nell'ordine dei capitoli; vale finché i capitoli sono quelli (titoli contati in «firma»).
   Se il fascicolo cambia, o la lezione è nuova, la figura si sceglie dalle parole del titolo; in ultimo resta quella dell'unità. */
export const urlSmalto = (id, piccolo) => (SMA.dati && SMA.dati[id]) || resolvePath(`assets/smalti/${piccolo ? "p/" : ""}${id}.webp`);
export const smaltoUnita = (n, uda) => SMAU[normT(`${n}|${uda}`)] || "porta-aperta";
export const smaltoLezione = (n, uda, lez) => SMAE[kL(n, uda, lez)] || smaltoUnita(n, uda);
const firma = (c) => { let h = 5381; const t = c.join("|"); for (let i = 0; i < t.length; i++) h = ((h * 33) ^ t.charCodeAt(i)) >>> 0; return h.toString(36); };
const PAROLE = [["lettera|scrive a", "lettera-sigillata"], ["legge|comandament|regola|divieto", "tavole-legge"], ["bibbia|vangel|genesi|salmo", "libro-stella"], ["libro|testo|pagina|leggere|parole", "libro-aperto"], ["chiesa|parrocchia", "chiesa"], ["papa|concilio|vescov", "mitra-pastorale"], ["tempio|gerusalemme", "tempio"], ["croce", "croce"], ["pasqua|risurre|risort", "sepolcro-vuoto"], ["pane|messa|cena|eucarist", "pane-spezzato"], ["re |regno|corona", "corona"], ["guerra|pace", "ramo-ulivo"], ["denaro|soldi|monet|prezzo|paga", "moneta"], ["amore|cuore|affett", "cuore"], ["morte|dolore|soffr|malat", "candela"], ["libert|schiav", "catena-spezzata"], ["scien|prova|esperiment", "microscopio"], ["ciel|stell|luna|univers", "luna-stelle"], ["strada|cammin|viaggio|partire", "strada"], ["casa|famigli", "casa"], ["mani|aiut|dono|donare", "mano-aperta"], ["ponte|dialogo|incontr", "ponte"], ["memoria|ricord|storia|data|anno|oggi", "calendario"], ["voce|parla|dire|annunc", "fumetto"], ["scuol|insegn|maestr", "cattedra"], ["perché|domanda|\\?", "domanda"], ["luce|sole", "sole"]];
export function smaltiCapitoli(n, uda, lez, titoli) {
  const m = SMAC[kL(n, uda, lez)], f = SMA.figure || []; if (m && m.f === firma(titoli)) return m.z;
  const usate = new Set(); return titoli.map((t) => { const x = PAROLE.find(([p, id]) => new RegExp(p, "i").test(t) && !usate.has(id) && f.indexOf(id) >= 0), id = x ? x[1] : smaltoLezione(n, uda, lez); usate.add(id); return id; });
}
/* la prima lettera di un testo, se ne esiste la miniatura: file e resto del testo («_» sta per le virgolette) */
export function iniziale(t) {
  const m = /^\s*(«?)\s*([A-Za-zÀ-ÿ])/.exec(String(t || "")); if (!m) return null;
  const file = (m[1] ? "_" : "") + m[2].normalize("NFD")[0].toUpperCase(); return (SMA.lettere || []).indexOf(file) >= 0 ? { file, resto: String(t).slice(m[0].length) } : null;
}

/* la posizione della camera con cui è stata calcolata la nicchia dell'oggetto */
export const camera = (id) => IMM.camere[id] || null;
export const oggettoUnita = (n, uda) => IMM.unita[normT(`${n}|${uda}`)] || null;
const vetrata = (n) => ({ src: resolvePath(annoMeta(n) ? `assets/vetrate/anno-${n}.webp` : "assets/vetrate/rosone.webp"), tipo: "vetrata", y: 62 });

export function immagineUnita(n, uda, grande) {
  const o = oggettoUnita(n, uda);
  return o ? { src: resolvePath(`assets/oggetti/${o}${grande ? "" : "-m"}.webp`), sagoma: resolvePath(`assets/oggetti/${o}-s.webp`), tipo: "oggetto", id: o, y: 50 } : vetrata(n);   /* sagoma: l'oggetto da solo, senza la nicchia (telefono) */
}
export function copertinaLezione(n, uda, lez) {
  const c = IMM.copertine[kL(n, uda, lez)];
  if (!c) return { ...immagineUnita(n, uda), tipo: "oggetto" };
  return { src: resolvePath("assets/" + c.f), tipo: c.o ? "opera" : c.f.startsWith("copertine/") ? "scena" : "oggetto", opera: c.o ? { id: c.o, ...IMM.opere[c.o] } : null, p: c.p || [50, 50], q: c.q || null, y: 50 };
}
/* le opere dello Speciale Natale: si guardano da vicino come le altre, ma non entrano nella raccolta (natale.jsx) */
const STAGIONE = {};
export const operaDiStagione = (id, o) => { STAGIONE[id] = o; };
export const urlOpera = (id, piccola) => (STAGIONE[id] ? STAGIONE[id].src : resolvePath(`assets/opere/${piccola ? "m/" : ""}${id}.webp`));
const tutte = () => Object.entries(IMM.opere).map(([id, o]) => ({ id, ...o }));
/* il museo è in pausa (scelta di Matteo, 22/12/2026): niente voce in alto, niente invito in home e #museo porta alla home.
   Le opere restano nelle lezioni. Per riaccenderlo: scrivere true e rifare npm run build in app/ */
export const MUSEO = false;
/* le opere del museo: quelle con «solo» si vedono soltanto nella loro lezione */
export const opere = () => tutte().filter((o) => !o.solo);
export const opera = (id) => { const o = IMM.opere[id] || STAGIONE[id]; return o ? { id, ...o } : null; };
export const opereLezione = (n, uda, lez) => { const k = kL(n, uda, lez); return tutte().filter((o) => o.l.some((x) => kL(x[0], x[1], x[2]) === k)); };

/* licenze in italiano, come si leggono in una didascalia */
export function licenza(l) {
  if (/^public domain|^pd/i.test(l)) return "pubblico dominio";
  if (/^no restrictions/i.test(l)) return "nessuna restrizione nota";
  return l;
}
/* titolo e autore, senza ripetere il nome se è già nel titolo */
export const didascalia = (o) => (norm(o.t).includes(norm(String(o.a).split(/\s+/).pop())) ? o.t : `${o.t} · ${o.a}`);

/* tiene in vista il punto p dell'immagine, qualunque sia la forma del riquadro (object-fit:cover).
   p è un punto DELL'IMMAGINE in percento: lo stesso significato di ritaglia() in seo/immagini.py.
   Uso: <img ref={inquadra(p)} …>. Per le copertine già ritagliate il punto è c.q (o [50, 38]). */
function centra(im) {
  const p = im._punto, W = im.naturalWidth, H = im.naturalHeight, w = im.clientWidth, h = im.clientHeight; if (!p || !W || !H || !w || !h) return;
  const k = Math.max(w / W, h / H), pc = (avanzo, v) => (avanzo < 1 ? 50 : Math.max(0, Math.min(100, v / avanzo * 100)));
  im.style.objectPosition = `${pc(W * k - w, p[0] / 100 * W * k - w / 2)}% ${pc(H * k - h, p[1] / 100 * H * k - h * .38)}%`;
}
const _misura = typeof ResizeObserver === "undefined" ? null : new ResizeObserver((es) => es.forEach((e) => centra(e.target)));
export const inquadra = (p) => (im) => {
  if (!im) return; im._punto = p || [50, 45];
  if (!im._seguito) { im._seguito = true; im.addEventListener("load", () => centra(im)); _misura && _misura.observe(im); }
  centra(im);
};
