/* =====================================================================
   L'approfondimento dentro il sito: il testo del fascicolo, identico,
   ma da leggere bene su ogni schermo. Capitoli, note al tocco, parole
   chiave, immagini della lezione, domande per ripassare, lettura facile
   e ascolto (solo con le voci del dispositivo: niente va in rete).
   ===================================================================== */
import React, { useState, useEffect, useLayoutEffect, useRef, useMemo } from "react";
import { resolvePath, hrefLezione, titoloPulito, annoMeta } from "./dati.js";
import { approfondimento, scheda, copertinaLezione, opera, urlOpera, licenza, inquadra, smaltiCapitoli, iniziale } from "./immagini.js";
import { Smalto, Iniziale } from "./miniata.jsx";
import { guarda, scena3d } from "./opere.jsx";
import { Button } from "../../design-system/components/core/Button.jsx";
import { LUNE_NOTTI, LUOGHI } from "./testi-prova.js";

const pulito = (t) => titoloPulito(t).titolo;
const fermo = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
export const hrefLeggi = (n, u, l) => hrefLezione(n, u, l) + "/leggi";
/* sulla LIM la pagina è ingrandita con «zoom»: z dice di quanto. I browser nuovi danno le misure già ingrandite,
   quelli di prima no: k è ciò per cui dividere getBoundingClientRect() per tornare ai px della pagina */
const scala = (app) => { const z = parseFloat(getComputedStyle(app).zoom) || 1; return { z, k: Math.abs(app.getBoundingClientRect().width / app.offsetWidth - 1) < .02 ? 1 : z }; };
/* il segno: quando il testo cambia misura (caratteri, lettura facile, LIM, telefono girato) in alto resta la riga che si stava leggendo.
   Si prende mentre si scorre, perché quando arriva l'avviso le misure sono già quelle nuove */
function useSegno(bar, corpo) {
  const s = useRef(null);
  return useMemo(() => {
    let largo = 0;
    const prendi = () => {
      const c = corpo.current, b = bar.current; s.current = null; largo = innerWidth; if (!c || !b) return;
      const su = b.getBoundingClientRect().bottom; if (c.getBoundingClientRect().top > su) return;   /* ancora sulla copertina: niente da tenere */
      for (const e of c.querySelectorAll(".l-testo > [data-b]")) { const r = e.getBoundingClientRect(); if (r.bottom > su) { s.current = { e, parte: Math.max(0, su - r.top) / (r.height || 1), sotto: Math.max(0, r.top - su) }; return; } }
    };
    const rimetti = () => {
      const x = s.current, b = bar.current; if (!x || !b || !x.e.isConnected) return;
      const { z, k } = scala(b.closest(".lab-app")), r = x.e.getBoundingClientRect(), manca = r.top + x.parte * r.height - x.sotto - b.getBoundingClientRect().bottom;
      if (Math.abs(manca) > 1) window.scrollTo({ top: scrollY + manca / k * z, behavior: "instant" });
    };
    return { prendi, rimetti, girato: () => largo && largo !== innerWidth };
  }, []);
}
/* note e menu: si chiudono con Esc e toccando fuori */
function useChiudi(aperto, dentro, chiudi) {
  useEffect(() => { if (!aperto) return; const f = (e) => { const esc = e.type === "keydown"; if (esc ? e.key === "Escape" : !e.target.closest(dentro)) chiudi(esc); }; addEventListener("pointerdown", f); addEventListener("keydown", f); return () => { removeEventListener("pointerdown", f); removeEventListener("keydown", f); }; }, [aperto]);
}

/* *corsivo*, **grassetto**, [[n]] = nota */
function Testo({ s, nota }) {
  const pezzi = useMemo(() => String(s).split(/(\[\[[^\]]+\]\][.,;:)»”]*|\*\*\*[^*]+\*\*\*|\*\*[^*]+\*\*|\*[^*]+\*)/).filter(Boolean), [s]);
  return pezzi.map((p, i) => {
    let m;
    if ((m = /^\[\[([^\]]+)\]\]([.,;:)»”]*)$/.exec(p))) return <span key={i} className="nota-su">{"\u2060"}<button type="button" className="nota" aria-label={`Nota ${m[1]}: mostra la fonte`} aria-expanded={false} aria-controls="l-nota" onClick={(e) => nota(m[1], e.currentTarget)}>{m[1]}</button>{m[2]}</span>;
    if ((m = /^\*\*\*([^*]+)\*\*\*$/.exec(p))) return <b key={i}><i>{m[1]}</i></b>;
    if ((m = /^\*\*([^*]+)\*\*$/.exec(p))) return <b key={i}>{m[1]}</b>;
    if ((m = /^\*([^*]+)\*$/.exec(p))) return <i key={i}>{m[1]}</i>;
    return <React.Fragment key={i}>{p}</React.Fragment>;
  });
}
const piano = (s) => (Array.isArray(s) ? s.join(" ") : String(s)).replace(/\[\[[^\]]*\]\]|\*+/g, "");

function Figura({ id }) {
  const o = opera(id); if (!o) return null;
  return (
    <figure className={"l-fig" + (o.w / o.h < .85 ? " l-fig--alta" : "")}>
      <button type="button" className="tela" onClick={() => guarda(id)} aria-label={`Guarda da vicino: ${o.t}`}><img src={urlOpera(id)} alt={o.alt || o.t} loading="lazy" decoding="async" style={{ aspectRatio: `${o.w}/${o.h}` }} /></button>
      <figcaption><b>{o.t}</b> {o.a} · {o.u ? <a href={o.u} target="_blank" rel="noopener">{licenza(o.lic)}</a> : licenza(o.lic)}</figcaption>
    </figure>
  );
}

/* ---------- le tre scene di prova ---------- */
function useScena(nome, opz) {
  const el = useRef(null), s = useRef(null); const [stato, setStato] = useState("attesa"); const o = useRef(opz); o.current = opz;
  useEffect(() => {
    let vivo = true;
    const dopo = (x) => vivo && setStato(x), pronto = (e) => { if (e && s.current) { s.current.spegni(); s.current = null; } dopo(e ? "rete" : "ok"); };
    const io = new IntersectionObserver((es) => { if (!es.some((e) => e.isIntersecting)) return; io.disconnect(); setStato("carico");
      scena3d().then((S) => { if (!vivo || !el.current) return; const f = {}; Object.keys(o.current).forEach((k) => { f[k] = typeof o.current[k] === "function" ? (...a) => o.current[k](...a) : o.current[k]; }); s.current = S[nome](el.current, { ...f, onPronto: (e) => vivo && pronto(e) }); if (!s.current) setStato("no"); }, () => dopo("rete")).catch(() => dopo("no"));
    }, { rootMargin: "300px" });
    /* il telefono può riprendersi la memoria grafica, e di solito la ridà: i due avvisi arrivano alla tela, qui si sentono scendendo */
    const q = el.current, persa = () => dopo("persa"), torna = () => dopo("ok"); q.addEventListener("webglcontextlost", persa, true); q.addEventListener("webglcontextrestored", torna, true);
    io.observe(q);
    return () => { vivo = false; io.disconnect(); q.removeEventListener("webglcontextlost", persa, true); q.removeEventListener("webglcontextrestored", torna, true); s.current && s.current.spegni(); };
  }, []);
  return [el, s, stato];
}
const GUASTI = { no: "Questo dispositivo non riesce a mostrare la scena in 3D.", rete: "La scena in 3D non è arrivata: controlla la connessione e riapri la pagina.", persa: "La scena in 3D si è interrotta: se non torna da sola, riapri la pagina." };
const Attesa = ({ stato }) => (stato === "ok" ? null : <p className="esp-attesa">{GUASTI[stato] ? GUASTI[stato] + " Il testo qui sotto dice tutto lo stesso." : "Preparo la scena…"}</p>);
/* il riquadro della scena per chi usa la tastiera o la voce: un gruppo con un nome; ci si ferma solo se c'è qualcosa da girare */
const riquadro = (stato, nome, gira = true, tocca = "") => { const va = gira && !GUASTI[stato]; return { role: "group", tabIndex: va ? 0 : undefined, "aria-label": nome + (va ? ": trascina, o usa le frecce destra e sinistra, per girare" + tocca : "") }; };

function EspGiove() {
  const [el, s, st] = useScena("giove", {}); const [i, setI] = useState(0); const [alto, setAlto] = useState(false); const N = LUNE_NOTTI[i];
  useEffect(() => { s.current && s.current.notte(N.t); }, [i, st]); useEffect(() => { s.current && s.current.dallAlto(alto); }, [alto, st]);
  return (
    <div className="esp esp--notte">
      <div className="esp-testa"><p className="nave-eb">Prova tu</p><h3>Quattro notti intorno a Giove</h3><p>Scorri le notti come fece Galileo. Poi cambia punto di vista: che cosa succedeva davvero?</p></div>
      <div ref={el} className={"esp-scena esp-giove" + (alto ? "" : " esp-giove--tubo")} {...riquadro(st, `Giove ${alto ? "visto dall'alto" : "dal cannocchiale"}, ${N.g}`, alto)}><Attesa stato={st} />{N.nuvole && !alto && <div className="esp-nuvole"><span>Nuvole</span></div>}{!alto && <><i className="esp-lato">Oriente</i><i className="esp-lato esp-lato--d">Occidente</i></>}</div>
      <div className="esp-comandi">
        <div className="scelta" role="group" aria-label="Notte">{LUNE_NOTTI.map((n, k) => <button type="button" key={n.g} aria-pressed={k === i} onClick={() => setI(k)}>{n.b}</button>)}</div>
        <div className="scelta" role="group" aria-label="Punto di vista"><button type="button" aria-pressed={!alto} onClick={() => setAlto(false)}>Dal cannocchiale</button><button type="button" aria-pressed={alto} onClick={() => setAlto(true)}>Dall'alto</button></div>
      </div>
      <p className="esp-dice" aria-live="polite"><b>{N.g}.</b> {alto ? "Non sono stelle fisse: sono quattro lune che girano intorno a Giove, ognuna con il suo passo." + (GUASTI[st] ? "" : " Trascina per girare.") : N.x}</p>
      <p className="esp-nota">Schema: i giri delle lune e il punto da cui partono sono quelli veri del gennaio 1610; la loro grandezza non è in scala. Le lune troppo vicine a Giove, o fuori dal campo del cannocchiale, non si vedono, e due vicinissime sembrano una stella sola, come capitò a Galileo.</p>
    </div>
  );
}
function EspEspansione() {
  const [n, setN] = useState(0); const [el, s, st] = useScena("espansione", { onCasa: () => setN((x) => x + 1) }); const [v, setV] = useState(100);
  useEffect(() => { s.current && s.current.scala(v / 100); }, [v, st]);
  return (
    <div className="esp esp--notte">
      <div className="esp-testa"><p className="nave-eb">Prova tu</p><h3>Chi è al centro dell'universo?</h3>{!GUASTI[st] && <p>Muovi il tempo e guarda lo spazio dilatarsi. Poi tocca un'altra galassia e mettiti lì.</p>}</div>
      <div ref={el} className="esp-scena" {...riquadro(st, "Un universo di galassie che si allarga", true, "; tocca una galassia per guardare da lì")}><Attesa stato={st} /></div>
      {!GUASTI[st] && <div className="esp-comandi">
        <label className="esp-cursore"><span>Ieri</span><input type="range" min="22" max="150" value={v} onChange={(e) => setV(+e.target.value)} aria-label="Tempo: da ieri a domani" /><span>Domani</span></label>
        <button type="button" className="esp-tasto" onClick={() => s.current && s.current.altra()}>Spostati in un'altra galassia</button>
      </div>}
      <p className="esp-dice" aria-live="polite">{GUASTI[st] ? "Da qualunque galassia si guardi, tutte le altre si allontanano, e le più lontane più in fretta. Nessuna è al centro, come nessun punto disegnato su un palloncino che si gonfia è al centro della sua superficie." : n === 0 ? "Dal cerchio d'oro tutte le altre galassie si allontanano, e le più lontane più in fretta (le scie più lunghe)." : n < 3 ? "Anche da qui: tutte si allontanano, le più lontane più in fretta." : "Vale per ognuna. Nessuna galassia è al centro, come nessun punto disegnato su un palloncino che si gonfia è al centro della sua superficie."}</p>
      <p className="esp-nota">Schema: le galassie sono inventate, la regola è quella vera (velocità proporzionale alla distanza). Qui ne vedi solo un pezzo: il bordo è del disegno, non dell'universo.</p>
    </div>
  );
}
function EspMonastero() {
  const [k, setK] = useState(null); const L = LUOGHI.find((x) => x.id === k);
  const [el, s, st] = useScena("monastero", { url: resolvePath("assets/oggetti/monastero.glb"), onLuogo: (x) => LUOGHI.some((l) => l.id === x) && setK(x) });
  useEffect(() => { s.current && s.current.vai(k); }, [k, st]);
  return (
    <div className="esp">
      <div className="esp-testa"><p className="nave-eb">Prova tu</p><h3>Entra nel monastero</h3><p>Tocca un luogo, sul modello o qui sotto: per ognuno trovi perché c'è. Se lo dice la Regola, trovi anche la frase.</p></div>
      <div ref={el} className="esp-scena esp-monastero" {...riquadro(st, "Modello di un monastero", true, "; tocca un edificio")}><Attesa stato={st} /></div>
      <div className="esp-comandi"><div className="scelta scelta--va" role="group" aria-label="Luoghi">{LUOGHI.map((l) => <button type="button" key={l.id} aria-pressed={k === l.id} onClick={() => setK(k === l.id ? null : l.id)}>{l.n}</button>)}</div></div>
      <div className="esp-dice" aria-live="polite">{L ? <><p><b>{L.n}.</b> {L.x}</p>{L.c && <p className="esp-cit">«{L.c}» <i>{L.f}</i></p>}</> : <p>{GUASTI[st] ? "Scegli un luogo qui sopra." : "Il monastero visto dall'alto: trascina per girargli intorno."}</p>}</div>
      <p className="esp-nota">Modello semplificato, ispirato alla pianta di San Gallo: non è una ricostruzione.</p>
    </div>
  );
}
const ESP = { giove: EspGiove, espansione: EspEspansione, monastero: EspMonastero };

function Domanda({ b, i, nota }) {
  const [ap, setAp] = useState(false);
  return <li className="l-dom"><p><Testo s={b.s} nota={nota} /></p>{b.r && (ap ? <div className="l-risp" role="status"><Testo s={b.r.charAt(0).toUpperCase() + b.r.slice(1)} nota={nota} /></div> : <button type="button" onClick={() => setAp(true)}>Pensaci, poi scopri la risposta</button>)}</li>;
}

/* ---------- ascolto: un paragrafo alla volta, con le voci del dispositivo ---------- */
function useAscolto(blocchi) {
  const [voce, setVoce] = useState(null), [ora, setOra] = useState(-1), [passo, setPasso] = useState(1); const st = useRef({ i: -1, v: null, p: 1, giro: 0 });
  /* ogni frase ha il suo giro: qualche browser (Firefox) manda «end» anche alla frase annullata, e quella non deve far partire la successiva */
  const zitto = () => { st.current.giro++; st.current.i = -1; window.speechSynthesis && window.speechSynthesis.cancel(); }, ferma = () => { zitto(); setOra(-1); };
  useEffect(() => { const S = window.speechSynthesis; if (!S) return; const f = () => { const l = S.getVoices().filter((v) => /^it/i.test(v.lang) && v.localService); setVoce(l[0] || null); }; f(); S.addEventListener && S.addEventListener("voiceschanged", f); addEventListener("pagehide", ferma); return () => { S.removeEventListener && S.removeEventListener("voiceschanged", f); removeEventListener("pagehide", ferma); zitto(); }; }, []);
  st.current.v = voce;
  const di = (i) => {
    const S = window.speechSynthesis, mio = ++st.current.giro; S.cancel(); while (i < blocchi.length && !["h2", "h3", "p", "intro", "cit", "riq"].includes(blocchi[i].t)) i++;
    if (i >= blocchi.length || (blocchi[i].t === "h2" && /^Per lo studio/.test(blocchi[i].s))) { st.current.i = -1; setOra(-1); return; }
    st.current.i = i; setOra(i); const u = new SpeechSynthesisUtterance((blocchi[i].h ? blocchi[i].h.toLowerCase() + ". " : "") + piano(blocchi[i].s)); u.lang = "it-IT"; u.voice = st.current.v; u.rate = st.current.p;
    u.onend = () => { if (st.current.giro === mio) di(i + 1); }; u.onerror = () => { if (st.current.giro === mio) ferma(); }; st.current.u = u; S.speak(u);   /* u tenuta da parte: Chrome altrimenti può buttarla prima di «end» */
    const e = document.querySelector(`[data-b="${i}"]`); if (e) e.scrollIntoView({ block: "center", behavior: fermo() ? "auto" : "smooth" });
  };
  return { ce: !!voce, ora, passo, va: ora >= 0, inizia: (i = 0) => di(i), ferma, cambiaPasso: () => { const p = passo >= 1.25 ? .8 : +(passo + .15).toFixed(2); setPasso(p); st.current.p = p; if (st.current.i >= 0) di(st.current.i); } };
}

const leggiPref = () => { try { return JSON.parse(localStorage.getItem("lettura_lab") || "{}"); } catch (e) { return {}; } };

const LETTI = new Map();   /* i testi già aperti: tornando dalla ricerca o da un'altra pagina si ritrovano subito, allo stesso punto */
export function Lettore({ n, uda, lezione }) {
  const A = approfondimento(n, uda, lezione); const [d, setD] = useState(() => LETTI.get(A.f) || null); const [err, setErr] = useState(false);
  useEffect(() => { if (d) return; let v = true; fetch(resolvePath(A.f)).then((r) => { if (!r.ok) throw 0; return r.json(); }).then((x) => { LETTI.set(A.f, x); v && setD(x); }).catch(() => v && setErr(true)); return () => { v = false; }; }, []);
  const [pref, setPref] = useState(() => ({ g: 0, facile: false, ...leggiPref() }));
  const cambia = (x) => setPref((p) => { const q = { ...p, ...x }; try { localStorage.setItem("lettura_lab", JSON.stringify(q)); } catch (e) { /* niente */ } return q; });
  const [menu, setMenu] = useState(false), [cap, setCap] = useState(0), [nota, setNota] = useState(null); const bar = useRef(null), corpo = useRef(null), riqNota = useRef(null);
  const B = d ? d.blocchi : []; const capitoli = useMemo(() => B.map((b, i) => ({ ...b, i })).filter((b) => b.t === "h2"), [d]);
  const ascolto = useAscolto(B), segno = useSegno(bar, corpo);
  useLayoutEffect(segno.rimetti, [pref.g, pref.facile]);
  useEffect(() => { addEventListener("lab:lim", segno.rimetti); return () => removeEventListener("lab:lim", segno.rimetti); }, []);
  useEffect(() => {
    if (!d) return; let raf = 0;
    const f = () => { raf = 0; const c = corpo.current; if (!c) return; if (segno.girato()) segno.rimetti(); segno.prendi(); const r = c.getBoundingClientRect(), p = Math.max(0, Math.min(1, (innerHeight * .4 - r.top) / Math.max(1, r.height - innerHeight * .4))); bar.current && bar.current.style.setProperty("--p", p.toFixed(4)); let k = 0; capitoli.forEach((x, j) => { const e = document.getElementById("cap-" + j); if (e && e.getBoundingClientRect().top < innerHeight * .4) k = j; }); setCap(k); };
    const g = () => { if (!raf) raf = requestAnimationFrame(f); }; f(); addEventListener("scroll", g, { passive: true }); addEventListener("resize", g); return () => { removeEventListener("scroll", g); removeEventListener("resize", g); cancelAnimationFrame(raf); };
  }, [d]);
  /* su carta le fonti servono: si aprono per la stampa e poi tornano come erano */
  useEffect(() => {
    let f = null; const apri = () => { const x = corpo.current && corpo.current.querySelector(".l-fonti"); if (x && !x.open) { f = x; x.open = true; } }, chiudi = () => { if (f) { f.open = false; f = null; } };
    addEventListener("beforeprint", apri); addEventListener("afterprint", chiudi); return () => { removeEventListener("beforeprint", apri); removeEventListener("afterprint", chiudi); };
  }, []);
  useChiudi(menu, '.l-menu, [aria-controls="l-menu"]', (esc) => { setMenu(false); if (esc) bar.current.querySelector('[aria-controls="l-menu"]').focus({ preventScroll: true }); });
  useChiudi(nota, ".l-nota, .nota", (esc) => { esc && nota.el.focus({ preventScroll: true }); setNota(null); });
  const apriNota = (k, el) => setNota((v) => (v && v.el === el ? null : { k, el, t: performance.now() }));
  /* la fonte si apre sotto il numero, o sopra se sotto non c'è posto: sempre dentro lo schermo */
  useLayoutEffect(() => {
    if (!nota) return; const q = riqNota.current, app = q.closest(".lab-app"); nota.el.setAttribute("aria-expanded", "true");
    const metti = () => {
      const { z, k } = scala(app), R = q.offsetParent.getBoundingClientRect(), r = nota.el.getBoundingClientRect(), W = document.documentElement.clientWidth / z, H = innerHeight / z - 13, su = bar.current.getBoundingClientRect().bottom / k + 8;
      if (r.bottom < 0 || r.top / k > H) return;   /* il numero è già scorso via */
      q.style.maxHeight = H - su + "px"; const h = q.offsetHeight, w = q.offsetWidth; let y = r.bottom / k + 8; if (y + h > H) { y = r.top / k - 8 - h; if (y < su) y = H - h; }
      q.style.top = y - R.top / k + "px"; q.style.left = Math.max(16, Math.min(W - w - 16, (r.left + r.right) / 2 / k - w / 2)) - R.left / k + "px";
    };
    metti(); const ro = window.ResizeObserver && new ResizeObserver(metti); ro && ro.observe(app);
    return () => { nota.el.setAttribute("aria-expanded", "false"); ro && ro.disconnect(); };
  }, [nota]);
  /* il fuoco va al titolo: chi usa la tastiera o la voce riprende a leggere da lì */
  const vaiCap = (j) => { const e = document.getElementById("cap-" + j), b = bar.current; if (!e || !b) return; e.focus({ preventScroll: true }); const { z, k } = scala(b.closest(".lab-app")); window.scrollTo({ top: scrollY + ((e.getBoundingClientRect().top - b.getBoundingClientRect().bottom) / k - 26) * z, behavior: fermo() ? "auto" : "smooth" }); };
  const c = copertinaLezione(n, uda, lezione), meta = annoMeta(n), torna = hrefLezione(n, uda, lezione), sch = scheda(n, uda, lezione), pdf = resolvePath((sch && sch.da) || (d && d.file) || "#"), titolo = pulito(lezione);
  if (err) return <div className="lab-pagina" style={{ maxWidth: 720, margin: "89px auto", padding: "0 21px" }}><h1>Il testo non è arrivato</h1><p>Controlla la connessione e riprova, oppure torna alla lezione e scarica il fascicolo.</p><Button href={torna}>← Torna alla lezione</Button></div>;
  if (!d) return <p className="l-carico" role="status">Apro l'approfondimento…</p>;
  const dom = B.map((b, i) => ({ b, i })).filter((x) => x.b.t === "dom"), primaDom = dom.length ? dom[0].i : -1, primaIntro = B.findIndex((b) => b.t === "intro"), smalti = sch ? smaltiCapitoli(n, uda, lezione, sch.c) : []; let nc = -1;
  const riga = (b, i) => {
    const P = { "data-b": i, className: ascolto.ora === i ? "l-ora" : undefined };
    if (b.t === "h2") { nc++; return <h2 key={i} id={"cap-" + nc} tabIndex={-1} {...P}>{smalti[nc] && <Smalto id={smalti[nc]} n={n} />}<span aria-hidden="true">{nc + 1}</span>{b.s}</h2>; }
    if (b.t === "h3") return <h3 key={i} {...P}>{b.s}</h3>;
    if (b.t === "intro") {
      const ini = i === primaIntro && iniziale(b.s);   /* la prima lettera è una miniatura; la lettera vera resta nel testo, per chi ascolta e per chi copia */
      return <p key={i} data-b={i} className={"l-intro" + (ini ? " l-intro--mini" : "") + (ascolto.ora === i ? " l-ora" : "")}>{ini && <Iniziale file={ini.file} lettera={String(b.s).slice(0, String(b.s).length - ini.resto.length)} n={n} />}<Testo s={ini ? ini.resto : b.s} nota={apriNota} /></p>;
    }
    if (b.t === "cit") return <blockquote key={i} {...P}><p><Testo s={b.s} nota={apriNota} /></p>{b.f && <footer><Testo s={b.f} nota={apriNota} /></footer>}</blockquote>;
    if (b.t === "riq") return <div role="note" key={i} data-b={i} className={"l-riq" + (ascolto.ora === i ? " l-ora" : "")}><h3>{b.h}</h3>{b.s.map((x, j) => <p key={j}><Testo s={x} nota={apriNota} /></p>)}</div>;
    if (b.t === "chiusa") return <p key={i} {...P} className="l-chiusa">{b.s}</p>;
    if (b.t === "dom") return i === primaDom ? <ol key={i} className="l-domande" role="list">{dom.map((x, j) => <Domanda key={j} b={x.b} i={j} nota={apriNota} />)}</ol> : null;
    if (b.t === "citfonte") return <p key={i} className="l-fonte"><Testo s={b.s} nota={apriNota} /></p>;
    return <p key={i} {...P}><Testo s={b.s} nota={apriNota} /></p>;
  };
  const Esp = A.scena && ESP[A.scena.tipo]; const minuti = sch ? sch.m : Math.max(1, Math.round(d.parole / 190));   /* gli stessi minuti della scheda */
  const sotto = d.sottotitolo || (d.titolo.startsWith(titolo) ? d.titolo.slice(titolo.length).trim() : "");   /* in qualche fascicolo il sottotitolo è la seconda riga del titolo */
  return (
    <article className={"lettore" + (pref.facile ? " lettore--facile" : "")} style={{ "--g": 1 + pref.g * .1, "--c": `var(--lab-anno-${n})` }}>
      <div className="l-barra" ref={bar}>
        <a href={torna} className="l-torna" aria-label="Torna alla lezione">←<span> Lezione</span></a>
        <span className="l-dove">{capitoli[cap] ? capitoli[cap].s : ""}</span>
        <div className="l-tasti">
          {ascolto.ce && ascolto.va && <button type="button" onClick={ascolto.cambiaPasso} aria-label={"Velocità della voce: " + String(ascolto.passo).replace(".", ",")}>{String(ascolto.passo).replace(".", ",")}×</button>}
          {ascolto.ce && <button type="button" onClick={ascolto.va ? ascolto.ferma : () => ascolto.inizia(capitoli[cap] && cap > 0 ? capitoli[cap].i : 0)} aria-label={ascolto.va ? "Ferma la lettura ad alta voce" : "Ascolta il testo"}>{ascolto.va ? "■" : <>▶<span> Ascolta</span></>}</button>}
          <button type="button" aria-expanded={menu} aria-controls="l-menu" onClick={() => setMenu(!menu)} aria-label="Come leggere">Aa</button>
        </div>
        {menu && <div id="l-menu" className="l-menu">
          <div><span>Grandezza</span><span className="l-pm"><button type="button" onClick={() => cambia({ g: Math.max(-1, pref.g - 1) })} disabled={pref.g <= -1} aria-label="Più piccolo">A−</button><button type="button" onClick={() => cambia({ g: Math.min(5, pref.g + 1) })} disabled={pref.g >= 5} aria-label="Più grande">A+</button></span></div>
          <label><span>Lettura facile<small>Più spazio tra lettere, parole e righe</small></span><input type="checkbox" role="switch" checked={pref.facile} onChange={(e) => cambia({ facile: e.target.checked })} /></label>
          <a href={pdf} target="_blank" rel="noopener">Scarica il fascicolo in PDF</a>
        </div>}
        <i aria-hidden="true" />
      </div>
      <header className="l-testa">
        <div className="l-cop"><img data-hero ref={inquadra(c.opera ? c.p : c.q || [50, 38])} src={c.opera ? urlOpera(c.opera.id) : c.src} alt="" /></div>
        <div className="l-titolo"><p className="nave-eb">Approfondimento · Anno {meta.rom}</p><h1>{titolo}</h1>{sotto && <p className="l-sotto">{sotto}</p>}<p className="l-meta">{minuti} minuti di lettura · {capitoli.length - (dom.length ? 1 : 0)} capitoli · {Object.keys(d.fonti).length} fonti</p></div>
      </header>
      <div className="l-corpo" ref={corpo}>
        <nav className="l-indice" aria-label="Capitoli"><p className="nave-eb">Capitoli</p><ol>{capitoli.map((x, j) => <li key={j} className={j === cap ? "ora" : j < cap ? "fatto" : ""}><button type="button" onClick={() => vaiCap(j)} aria-current={j === cap ? "true" : undefined}>{x.s}</button></li>)}</ol></nav>
        <div className="l-testo">
          <details className="l-indice-tel"><summary>Capitoli</summary><ol>{capitoli.map((x, j) => <li key={j}><button type="button" onClick={(e) => { e.currentTarget.closest("details").open = false; vaiCap(j); }}>{x.s}</button></li>)}</ol></details>
          {B.map((b, i) => <React.Fragment key={i}>{riga(b, i)}{(A.figure || []).filter((f) => f.dopo === i).map((f) => <Figura key={f.id} id={f.id} />)}{Esp && A.scena.dopo === i && <Esp />}</React.Fragment>)}
          <details className="l-fonti"><summary>Fonti ({Object.keys(d.fonti).length})</summary><ol>{Object.entries(d.fonti).map(([k, v]) => <li key={k} value={+k || undefined}><Testo s={v} nota={() => {}} /></li>)}</ol></details>
          <div className="l-fine"><Button href={torna}>← Torna alla lezione</Button><Button variant="ghost" href={pdf} target="_blank" rel="noopener">Scarica il PDF</Button></div>
        </div>
      </div>
      {/* sempre nella pagina, anche vuoto: così il lettore di schermo legge la fonte quando si apre */}
      <div id="l-nota" role="status">{nota && <div className="l-nota" key={nota.t} ref={riqNota}>{String(nota.k).split(/[,;]/).map((k) => <p key={k}><b><span className="lab-sr">Fonte </span>{k.trim()}</b> <Testo s={d.fonti[k.trim()] || "Fonte nel fascicolo"} nota={() => {}} /></p>)}</div>}</div>
    </article>
  );
}
