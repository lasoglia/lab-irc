/* =====================================================================
   Lab IRC — il sito, come da modello di Claude Design
   (design-system/ui_kits/main-site/index.html), collegato ai dati veri
   del pannello Decap (data/*.json).

   I componenti (YearCard, Card, Button, Badge, Chip, YearMascot, AmdgEgg,
   Amdg) sono quelli del design system, importati così come sono.

   PERCEZIONE (design-system/tokens/perception.css, guidelines/perception):
   - prossimità a tre livelli: 8 dentro un gruppo, 21 tra gruppi, 55 tra sezioni;
   - una sola figura e UN solo accento per vista: il pulsante pieno indica
     il prossimo passo del percorso, tutti gli altri sono "ghost";
   - continuità: il colore dell'anno accompagna dalla vetrata alla lezione;
   - chiusura: anelli e sigilli d'oro sui materiali già aperti, ogni
     pagina finisce con "Per continuare" (mai un vicolo cieco);
   - movimento calmo (durate di Fibonacci), fermo con "riduci movimento";
   - modalità LIM per la lavagna di classe (pulsante LIM, tasto L, ?lim=1).
   Le "orme" dello studente restano SOLO nel suo browser (vedi dati.js).
   ===================================================================== */
import React, { useState, useEffect, useLayoutEffect, useRef, useMemo, useSyncExternalStore } from "react";
import { createRoot } from "react-dom/client";
import { flushSync } from "react-dom";

import { YearCard } from "../../design-system/components/core/YearCard.jsx";
import { Button } from "../../design-system/components/core/Button.jsx";
import { Badge } from "../../design-system/components/core/Badge.jsx";
import { Chip } from "../../design-system/components/core/Chip.jsx";
import { Card } from "../../design-system/components/core/Card.jsx";
import { YearMascot } from "../../design-system/components/brand/YearMascot.jsx";
import { AmdgEgg } from "../../design-system/components/brand/AmdgEgg.jsx";
import { Amdg } from "../../design-system/components/brand/Amdg.jsx";

import {
  ANNI, quanteUnita, annoMeta, colore, caricaDati, descAnno, itemsAnno, udaForYear, itemsInUda,
  lezioniForUda, itemsInLezione, trovaUda, trovaLezione, normT, resolvePath, ytId,
  azione, varianteBadge, percorso, iscriviPercorso, chiaveItem, segnaAperto, segnaUltima, segnaAnno,
  dimenticaPercorso, contaAperti, vicini, slug, hrefUda, hrefLezione, ordinaPercorso, cerca,
  titoloPulito, titoloMateriale, breve, ruolo, risolviIndirizzo, passo, segnaPasso,
  verificheAnno, verificheUda, azioneVerifica, archivioVerifiche, hrefVerificheAnno, giocabile,
  caricaTesti, caricaIndice, cercaNeiTesti, cercaNellIndice, estratto, paroleRicerca,
} from "./dati.js";
import { statoLucchetto, provaPassword } from "./lucchetto.js";

import { MUSEO, caricaImmagini, urlOpera, copertinaLezione, immagineUnita, scheda, approfondimento, lezioniDiProva, inquadra, cappella, opere, smaltoUnita, smaltoLezione } from "./immagini.js";
import { Smalto, Apertura, Capitoli, Tralcio } from "./miniata.jsx";
import { Nave, Programma, DomandaDiOggi, InvitoMuseo, useMedia, useProgramma } from "./nave.jsx";
import { CasaTelefono } from "./telefono.jsx";
import { Visione, Striscia, MuseoPage } from "./opere.jsx";
import { ArteVetrata, ArteRosone, ArteOggetto, ArteLezione, UnitaCard, LezioneRiga, Accesa } from "./arte.jsx";
import { Lettore, hrefLeggi } from "./lettore.jsx";
import { useNatale, cercaNatale, hrefNatale, imgNatale, SpecialeNatale, InvitoNatale, FasciaNatale, ArteNatale, ApriNatale, DopoNatale } from "./natale.jsx";

import "./app.css";
import "./luce.css";
import "./telefono.css";
import "./miniata.css";
import "./natale.css";
import "./leggero.css";
import "./stampa.css";

const EASE = "cubic-bezier(.16,1,.3,1)";
const ROMAN = { 1: "I", 2: "II", 3: "III", 4: "IV", 5: "V" };
const conMouse = () => window.matchMedia && matchMedia("(hover: hover) and (pointer: fine)").matches;
const TUTTO = { top: 0, right: 0, bottom: 0, left: 0 };   /* «inset: 0» scritto per esteso: i browser fino al 2020 non lo conoscono e il visore finiva fuori dallo schermo */
const movimentoRidotto = () => window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
/* numero e parola non si separano mai a capo (spazio unificatore) */
const plurale = (n) => n + " " + (n === 1 ? "contenuto" : "contenuti");
const lezioni = (n) => n + " " + (n === 1 ? "lezione" : "lezioni");
const materiali = (n) => n + " " + (n === 1 ? "materiale" : "materiali");
const metaConteggio = (n) => (n ? plurale(n) : "In preparazione");
const pulito = (t) => titoloPulito(t).titolo;

/* cambio di tema o di LIM: un solo crossfade (View Transitions), dove c'è */
function conTransizione(run) {
  if (document.startViewTransition && !movimentoRidotto()) document.startViewTransition(run);
  else run();
}

/* scorrimento immediato (anche se il CSS chiede "smooth"): lo stile va riletto subito,
   se no Chrome scorre ancora piano e la pagina nuova si apre a metà */
function vaiA(y) {
  const h = document.documentElement;
  h.style.scrollBehavior = "auto";
  void getComputedStyle(h).scrollBehavior;
  window.scrollTo(0, y);
  requestAnimationFrame(() => { h.style.scrollBehavior = ""; });
}

/* ---------- modalità LIM (lavagna di classe) ----------
   Come nel modello del design system: pulsante «LIM», tasto L o ?lim=1
   nell'indirizzo; la scelta resta salvata in 'lim_lab'. */
function initLim() {
  const r = document.documentElement;
  const q = /[?&]lim=(1|0)/.exec(location.search);
  let on = false;
  try {
    if (q) localStorage.setItem("lim_lab", q[1]);
    on = localStorage.getItem("lim_lab") === "1";
  } catch (e) { /* storage bloccato: vale solo l'indirizzo */ }
  if (q) on = q[1] === "1";
  /* sul telefono la LIM non ha senso (e non avrebbe un pulsante per uscirne) */
  if (on && window.matchMedia && matchMedia("(max-width: 720px)").matches) on = false;
  r.toggleAttribute("data-lim", on);
}
function setLim(on) {
  /* come per il tema: l'avviso parte insieme al cambio, dentro la dissolvenza. Prima arrivava in anticipo e il pulsante restava indietro di un clic */
  conTransizione(() => { document.documentElement.toggleAttribute("data-lim", on); window.dispatchEvent(new CustomEvent("lab:lim", { detail: on })); });
  try { localStorage.setItem("lim_lab", on ? "1" : "0"); } catch (e) { /* niente */ }
}
const leggiLim = () => document.documentElement.hasAttribute("data-lim");
const iscriviLim = (f) => { addEventListener("lab:lim", f); return () => removeEventListener("lab:lim", f); };
const useLim = () => useSyncExternalStore(iscriviLim, leggiLim);
initLim();

/* le orme dello studente, come le vede la pagina (vuote in LIM) */
const NESSUNA_ORMA = { set: new Set(), ultima: null, anno: "", vuoto: true };
function usePercorsoVisibile() {
  const st = useSyncExternalStore(iscriviPercorso, percorso);
  const lim = useLim();
  return useMemo(() => (lim ? NESSUNA_ORMA : { set: new Set(st.aperti), ultima: st.ultima, anno: st.anno || "", vuoto: !st.aperti.length && !st.ultima && !st.anno }), [st, lim]);
}

/* ---------- aiuti di movimento (dal modello) ---------- */
/* telefoni, tablet e LIM: le comparse non sfocano (vedi leggero.css) */
const leggero = () => !!(window.matchMedia && matchMedia("(pointer: coarse), (max-width: 720px)").matches);
/* griglia: entrata insieme ("destino comune"), sfalsata di 55ms, senza sfocatura */
function Reveal({ children, delay = 0, style, className, griglia }) {
  const ref = useRef(null);
  const [on, setOn] = useState(false);
  useEffect(() => {
    if (on) return;
    const el = ref.current;
    if (el && el.getBoundingClientRect().top < innerHeight * 0.92) { setOn(true); return; }
    let io, check;
    if ("IntersectionObserver" in window && el) {
      io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) setOn(true); }, { threshold: 0.12 });
      io.observe(el);
    } else {
      check = () => { const x = ref.current; if (x && x.getBoundingClientRect().top < innerHeight * 0.92) setOn(true); };
      addEventListener("scroll", check, { passive: true });
    }
    const safety = setTimeout(() => setOn(true), 1618);
    return () => { io && io.disconnect(); check && removeEventListener("scroll", check); clearTimeout(safety); };
  }, [on]);
  const st = griglia
    ? { opacity: on ? 1 : 0, transform: on ? "none" : "translateY(13px)", transition: `opacity 610ms ${EASE} ${delay}ms, transform 610ms ${EASE} ${delay}ms` }
    : leggero()
    ? { opacity: on ? 1 : 0, transform: on ? "none" : "translateY(21px)", transition: `opacity 610ms ${EASE} ${delay}ms, transform 610ms ${EASE} ${delay}ms` }
    : { opacity: on ? 1 : 0, transform: on ? "none" : "translateY(21px)", filter: on ? "none" : "blur(6px)", transition: `opacity 987ms ${EASE} ${delay}ms, transform 987ms ${EASE} ${delay}ms, filter 987ms ${EASE} ${delay}ms` };
  return <div ref={ref} className={className} style={{ ...st, ...style }}>{children}</div>;
}
const ritardo = (i) => Math.min(i, 3) * 55;

/* la prima pagina della visita entra solenne (labRise, 987ms); le pagine
   successive con un passo breve (labSu, 610ms): la navigazione non deve pesare */
const PrimaVista = React.createContext(true);
const usePrimaVista = () => React.useContext(PrimaVista);
/* "backwards": finita l'entrata l'elemento torna ai suoi stili (niente filtro residuo da comporre) */
const entrata = (prima, ms = 0) => (prima ? `labRise 987ms ${EASE} ${ms}ms backwards` : `labSu 610ms ${EASE} ${Math.round(ms * 0.618)}ms backwards`);

/* ---------- piccoli pezzi ---------- */
function Eyebrow({ children, color = "var(--lab-oro-text)" }) {
  return (
    <div className="lab-eb" style={{ display: "flex", alignItems: "center", gap: 13, whiteSpace: "nowrap", fontFamily: "var(--lab-font-inscription)", fontSize: 13, letterSpacing: ".18em", textTransform: "uppercase", fontWeight: 600, color, marginBottom: 13, minWidth: 0 }}>
      <span style={{ width: 34, height: 1, background: "currentColor", opacity: 0.7, flexShrink: 0 }} />
      <span style={{ overflow: "hidden", textOverflow: "ellipsis" }}>{children}</span>
    </div>
  );
}

function SectionHead({ eyebrow, title, sub, small, h1 }) {
  const T = h1 ? "h1" : "h2";
  return (
    <Reveal className="lab-shead" style={{ display: "grid", gridTemplateColumns: "minmax(0,1.618fr) minmax(0,1fr)", alignItems: "end", gap: 34, margin: small ? "55px 0 21px" : "89px 0 34px" }}>
      <div style={{ minWidth: 0 }}><Eyebrow>{eyebrow}</Eyebrow><T style={{ fontSize: small ? "clamp(24px,3vw,33px)" : "clamp(26px,3.6vw,42px)", margin: 0, overflowWrap: "anywhere" }}>{title}</T></div>
      {sub && <p style={{ color: "var(--lab-ink-soft)", fontSize: 16, lineHeight: 1.5, margin: 0, maxWidth: "38ch", textWrap: "pretty" }}>{sub}</p>}
    </Reveal>
  );
}

function NavLink({ children, href, className, attivo }) {
  const [h, setH] = useState(false);
  const acceso = h || attivo;
  return (
    <a href={href} className={className} aria-current={attivo ? "page" : undefined} onMouseEnter={() => setH(true)} onMouseLeave={() => setH(false)}
      style={{ position: "relative", color: acceso ? "var(--lab-ink)" : "var(--lab-ink-soft)", textDecoration: "none", fontWeight: 600, fontSize: 14.5, padding: "8px 13px", transition: "color 233ms", whiteSpace: "nowrap" }}>
      {children}
      <span style={{ position: "absolute", left: 13, right: 13, bottom: 3, height: 1.5, background: "var(--lab-oro)", transform: `scaleX(${acceso ? 1 : 0})`, transition: `transform 377ms ${EASE}` }} />
    </a>
  );
}

function Logo({ titolo, onHome }) {
  const [h, setH] = useState(false);
  const parole = String(titolo || "Lab IRC").trim().split(/\s+/);
  const ultima = parole.length > 1 ? parole.pop() : null;
  return (
    <a href="#" data-amdg-trigger className="lab-logo" aria-label={(titolo || "Lab IRC") + " — home"} onClick={(e) => { e.preventDefault(); onHome(); }} onMouseEnter={() => setH(true)} onMouseLeave={() => setH(false)}
      style={{ display: "flex", alignItems: "center", gap: 13, marginRight: "auto", textDecoration: "none", color: "var(--lab-ink)" }}>
      <span style={{ position: "relative", width: 42, height: 42, borderRadius: 13, background: "var(--lab-grad)", display: "grid", placeItems: "center", flexShrink: 0, transform: `rotate(${h ? -6 : 0}deg) scale(${h ? 1.06 : 1})`, transition: `transform 610ms ${EASE}` }}>
        <span style={{ fontFamily: "var(--lab-font-display)", fontWeight: 600, fontSize: 24, color: "#fff" }}>{(parole[0] || "L").charAt(0).toUpperCase()}</span>
        <span style={{ position: "absolute", top: 3, right: 5, color: "var(--lab-ambra)", fontSize: 10, transform: `rotate(${h ? 90 : 0}deg)`, transition: `transform 987ms ${EASE}` }}>✦</span>
      </span>
      <b style={{ fontFamily: "var(--lab-font-display)", fontWeight: 600, fontSize: 23, whiteSpace: "nowrap", flexShrink: 0 }}>
        {parole.join(" ")}{ultima && <> <span className="lab-grad-text">{ultima}</span></>}
      </b>
    </a>
  );
}

function Search({ value, onChange }) {
  const [f, setF] = useState(false);
  return (
    <div className="lab-search" style={{ display: "flex", alignItems: "center", gap: 8, background: "var(--lab-bg-2)", border: "1px solid", borderColor: f ? "var(--lab-oro)" : "var(--lab-line)", borderRadius: 999, padding: "6px 13px", width: f ? 233 : 170, transition: `width 377ms ${EASE}, border-color 233ms` }}>
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" aria-hidden="true" style={{ color: "var(--lab-muted)", flexShrink: 0 }}><circle cx="11" cy="11" r="7" /><path d="M21 21l-4-4" /></svg>
      <input value={value} onChange={(e) => onChange(e.target.value)} onKeyDown={(e) => { if (e.key === "Escape") onChange(""); }} onFocus={() => setF(true)} onBlur={() => setF(false)} type="search" placeholder="Cerca…" aria-label="Cerca nei contenuti" autoComplete="off"
        style={{ border: "none", outline: "none", background: "none", font: "inherit", fontSize: 16, width: "100%", minWidth: 0, color: "var(--lab-ink)" }} />
    </div>
  );
}

function Header({ titolo, onHome, q, setQ, anno, rotta, conStrumenti, conVideo }) {
  /* sopra la cappella la testata è trasparente; appena si scorre torna di vetro */
  const [alta, setAlta] = useState(true);
  useEffect(() => { const f = () => setAlta(scrollY < 55); f(); addEventListener("scroll", f, { passive: true }); return () => removeEventListener("scroll", f); }, []);
  return (
    <header className={"lab-testata" + (MUSEO ? " lab-testata--museo" : "") + (rotta === "home" ? " lab-testata--nave" : "") + (alta ? " lab-testata--alta" : "")} style={{ position: "sticky", top: 0, zIndex: 40, background: "color-mix(in srgb, var(--lab-bg) 80%, transparent)", backdropFilter: "saturate(160%) blur(13px)", WebkitBackdropFilter: "saturate(160%) blur(13px)", borderBottom: "1px solid var(--lab-line-soft)" }}>
      <div className="lab-bar" style={{ maxWidth: 1140, margin: "0 auto", padding: "0 21px", display: "flex", alignItems: "center", gap: 13, height: 68 }}>
        <Logo titolo={titolo} onHome={onHome} />
        <Search value={q} onChange={setQ} />
        <nav aria-label="Sezioni" style={{ display: "flex", gap: 5 }}>
          {conStrumenti && <NavLink href="#strumenti" className="lab-nav-opt" attivo={rotta === "strumenti"}>Strumenti</NavLink>}
          {conVideo && <NavLink href="#video" className="lab-nav-opt" attivo={rotta === "video"}>Video</NavLink>}
          {MUSEO && <NavLink href="#museo" className="lab-nav-museo" attivo={rotta === "museo"}>Museo</NavLink>}
          <NavLink href="#verifiche" attivo={rotta === "verifiche"}>Verifiche</NavLink>
        </nav>
      </div>
      {/* continuità: il filo del colore dell'anno resta sotto la testata */}
      {anno && <span aria-hidden="true" style={{ position: "absolute", left: 0, right: 0, bottom: -1, height: 2, background: `var(--lab-anno-${anno})`, transition: "background 377ms ease" }} />}
    </header>
  );
}

/* ---------- il santo patrono: il laboratorio è intitolato a lui, come una parrocchia ----------
   festa: "gg-mm" dal pannello; quel giorno la home lo dice e la lapide si illumina */
function festaOggi(festa) {
  const m = /^\s*(\d{1,2})\s*[-/.]\s*(\d{1,2})\s*$/.exec(String(festa || ""));
  if (!m) return false;
  const oggi = new Date();
  return oggi.getDate() === +m[1] && oggi.getMonth() + 1 === +m[2];
}

/* il finale della home: il "pensiero guida" (picco e fine) */
function Quote({ testo }) {
  if (!testo) return null;
  return (
    <Reveal className="lab-pensiero" style={{ margin: "89px 0 0", textAlign: "center", padding: "55px 21px 21px" }}>
      <div aria-hidden="true" style={{ color: "var(--lab-oro)", fontSize: 13, marginBottom: 21, animation: "labBreath 3.2s ease-in-out 3" }}>✦</div>
      <blockquote style={{ margin: "0 auto", maxWidth: "22ch", fontFamily: "var(--lab-font-display)", fontStyle: "italic", fontWeight: 500, fontSize: "clamp(26px,3.6vw,42px)", lineHeight: 1.2, color: "var(--lab-ink)", textWrap: "balance" }}>«{testo}»</blockquote>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 13, marginTop: 34 }}>
        <span style={{ width: 55, height: 1, background: "var(--lab-oro)", opacity: 0.6 }} />
        <span className="lab-pensiero-eb" style={{ fontSize: 12.5, letterSpacing: ".2em", textTransform: "uppercase", fontWeight: 800, color: "var(--lab-oro-text)", whiteSpace: "nowrap" }}>Pensiero guida</span>
        <span style={{ width: 55, height: 1, background: "var(--lab-oro)", opacity: 0.6 }} />
      </div>
    </Reveal>
  );
}

/* Strumenti & Video: superfici neutre (il colore resta il significato dell'anno) */
function Tools({ nS, nV }) {
  const t = [
    nS > 0 && { label: "Interattivi", title: "Strumenti", desc: "Quiz, bacheche e attività digitali per la classe.", icon: "⚙", n: nS, href: "#strumenti" },
    nV > 0 && { label: "Guardare insieme", title: "Video", desc: "Clip e documentari selezionati per ogni tema.", icon: "▶", n: nV, href: "#video" },
  ].filter(Boolean);
  if (!t.length) return null;
  return (
    <div className="lab-tools" style={t.length === 2 ? { display: "grid", gridTemplateColumns: "minmax(0,1.618fr) minmax(0,1fr)", gap: 21 } : { display: "grid", gridTemplateColumns: "minmax(0,1fr)", maxWidth: 610 }}>
      {t.map((x, i) => (
        <Reveal key={x.title} delay={ritardo(i)} griglia style={{ height: "100%" }}>
          <a href={x.href} className="ds-calmo" style={{ display: "block", textDecoration: "none", color: "inherit", height: "100%" }}>
            <Card onClick={() => {}} style={{ padding: 34, minHeight: 233, height: "100%" }}>
              <div style={{ display: "flex", flexDirection: "column", gap: 13, height: "100%", minHeight: 165 }}>
                <span aria-hidden="true" style={{ width: 42, height: 42, borderRadius: "50%", background: "var(--lab-oro-soft)", color: "var(--lab-oro)", display: "grid", placeItems: "center", fontSize: 21 }}>{x.icon}</span>
                <div style={{ display: "flex", flexDirection: "column", gap: 5, marginTop: "auto" }}>
                  <span style={{ fontFamily: "var(--lab-font-inscription)", fontSize: 12.5, letterSpacing: ".18em", textTransform: "uppercase", fontWeight: 600, color: "var(--lab-oro-text)" }}>{x.label}</span>
                  <h3 style={{ fontSize: 33, margin: 0 }}>{x.title}</h3>
                  <p style={{ margin: 0, fontSize: 16, lineHeight: 1.5, color: "var(--lab-ink-soft)", maxWidth: "34ch" }}>{x.desc}</p>
                </div>
                <span style={{ fontSize: 11.5, fontWeight: 800, letterSpacing: ".13em", textTransform: "uppercase", color: "var(--lab-ink-soft)" }}>{plurale(x.n)}</span>
              </div>
            </Card>
          </a>
        </Reveal>
      ))}
    </div>
  );
}

const BIO = "Insegno Religione Cattolica nella scuola secondaria. Qui raccolgo i materiali che uso in classe, perché ogni domanda seria merita tempo, cura e bellezza.";

/* I profili social del Lab: semplici link (nessuno script esterno, nessun contatore) */
const SOCIAL = [
  { nome: "Instagram", href: "https://www.instagram.com/lab_irc/",
    icona: <><rect x="3" y="3" width="18" height="18" rx="5" /><circle cx="12" cy="12" r="4.2" /><circle cx="17.4" cy="6.6" r="1.1" fill="currentColor" stroke="none" /></> },
  { nome: "Facebook", href: "https://www.facebook.com/Labirc.religione/",
    icona: <path d="M14.5 8.5h2.2V5.2h-2.6c-2.6 0-4 1.6-4 4.1v2.1H7.6v3.2h2.5V21h3.3v-6.4h2.6l.5-3.2h-3.1V9.6c0-.7.4-1.1 1.1-1.1z" fill="currentColor" stroke="none" /> },
  { nome: "Telegram", href: "https://t.me/labirc",
    icona: <><path d="M21 4.5 3.6 11.3c-.9.4-.9 1.1.1 1.4l4.4 1.4 1.7 5.2c.2.6.5.7 1 .3l2.4-2 4.6 3.4c.8.5 1.4.2 1.6-.8l3-14.1c.3-1.3-.5-1.8-1.4-1.6z" /><path d="m8.2 14 9.1-6" /></> },
];

function About({ site }) {
  return (
    <Reveal className="lab-about" style={{ margin: "89px 0 0", padding: "55px 34px", borderRadius: 34, display: "grid", gridTemplateColumns: "minmax(0,1fr) minmax(0,1.618fr)", gap: 55, alignItems: "center" }}>
      <div id="chisono" style={{ minWidth: 0 }}>
        <Eyebrow>Il Lab</Eyebrow>
        <h2 style={{ fontSize: "clamp(26px,3.2vw,40px)", margin: 0, lineHeight: 1.12 }}>Un laboratorio per chi insegna <em style={{ fontStyle: "italic", color: "var(--lab-oro-text)" }}>e per chi impara</em></h2>
        {site.autore && <p style={{ margin: "13px 0 0", fontSize: 14.5, color: "var(--lab-muted)", letterSpacing: ".02em" }}>a cura di {site.autore}</p>}
      </div>
      <div style={{ minWidth: 0 }}>
        <p style={{ fontSize: 17, lineHeight: 1.5, color: "var(--lab-ink-soft)", margin: "0 0 21px" }}>{site.bio || BIO}</p>
        <div className="lab-social">
          <span className="lab-social__titolo">Il Lab anche qui</span>
          {SOCIAL.map((s) => (
            <a key={s.nome} className="lab-social__btn" href={s.href} target="_blank" rel="noopener" aria-label={`Lab IRC su ${s.nome}`}>
              <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{s.icona}</svg>
              <span>{s.nome}</span>
            </a>
          ))}
          {site.email && <a className="lab-social__btn lab-social__btn--mail" href={"mailto:" + site.email}>
            <svg viewBox="0 0 24 24" width="19" height="19" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="3" /><path d="m4 7 8 6 8-6" /></svg>
            <span>Scrivimi</span>
          </a>}
        </div>
      </div>
    </Reveal>
  );
}

/* "Riprendi": l'ultima lezione/unità aperta, solo se esiste ancora nei dati */
function calcolaRiprendi(D, ultima, set) {
  if (!ultima) return null;
  const n = ultima.anno, meta = annoMeta(n);
  if (!meta) return null;
  const u = udaForYear(D, n).find((x) => normT(x.titolo) === normT(ultima.uda));
  if (!u) return null;
  if (ultima.lezione) {
    const lez = lezioniForUda(D, n, u.titolo);
    const L = lez.find((x) => normT(x.titolo) === normT(ultima.lezione));
    if (!L) return null;
    const items = itemsInLezione(D, n, u.titolo, L.titolo);
    if (items.length && contaAperti(items, set) === items.length) {
      /* lezione finita: la strada continua (lezione → unità → anno), mai un pulsante che sparisce */
      const v = vicini(lez, L.titolo);
      if (v.succ) return { href: hrefLezione(n, u.titolo, v.succ.titolo), etichetta: "Vai alla lezione successiva →", didascalia: `Dopo «${breve(pulito(L.titolo), 34)}»\u0020·\u00a0Anno\u00a0${meta.rom}` };
      return dopoUnita(D, n, u, meta, `Dopo «${breve(pulito(L.titolo), 34)}»\u0020·\u00a0Anno\u00a0${meta.rom}`);
    }
    return { href: hrefLezione(n, u.titolo, L.titolo), etichetta: "Riprendi la lezione →", didascalia: `Eri a «${breve(pulito(L.titolo), 34)}»\u0020·\u00a0Anno\u00a0${meta.rom}` };
  }
  const items = itemsInUda(D, n, u.titolo);
  if (items.length && contaAperti(items, set) === items.length) return dopoUnita(D, n, u, meta, `Hai aperto tutto in «${breve(pulito(u.titolo), 34)}»`);
  return { href: hrefUda(n, u.titolo), etichetta: "Riprendi l'unità →", didascalia: `Eri a «${breve(pulito(u.titolo), 34)}»\u0020·\u00a0Anno\u00a0${meta.rom}` };
}
function dopoUnita(D, n, u, meta, didascalia) {
  const vu = vicini(udaForYear(D, n), u.titolo);
  if (vu.succ) return { href: hrefUda(n, vu.succ.titolo), etichetta: "Vai all'unità successiva →", didascalia };
  return { href: "#anno/" + n, etichetta: `Torna al ${meta.nome.toLowerCase()} →`, didascalia: `Hai aperto tutto in «${breve(pulito(u.titolo), 34)}»` };
}

function HomePage({ D, onYear }) {
  const orme = usePercorsoVisibile();
  const anni = ANNI.map((a) => ({ year: +a.n, nome: a.nome, desc: descAnno(D, a.n) }));
  const nS = D.ITEMS.filter((it) => it.kind === "strumento").length;
  const nV = D.ITEMS.filter((it) => it.kind === "video").length;
  const riprendi = useMemo(() => calcolaRiprendi(D, orme.ultima, orme.set), [D, orme]);
  /* una fila sola di anni, quella sotto le vetrate: si sceglie e la pagina scende finché la fila sta in alto e le unità si vedono tutte */
  const P = useProgramma({ D, orme, aperto0: +((orme.ultima && orme.ultima.anno) || orme.anno || 1) });
  const vaiAgliAnni = (k) => {
    if (k) { P.anno(k); segnaAnno(k); }
    /* la testata si misura: in LIM è più alta */
    const fila = document.querySelector(".nave-anni"), hdr = document.querySelector(".lab-app header"), alto = hdr ? hdr.getBoundingClientRect().height : 68; if (!fila) return;
    const t = fila.querySelector(k ? `[data-n="${k}"]` : '[aria-selected="true"]'); if (t) t.focus({ preventScroll: true });
    window.scrollTo({ top: fila.getBoundingClientRect().top + scrollY - alto - 5, behavior: movimentoRidotto() ? "auto" : "smooth" });
  };
  /* più alto che largo: telefono e tablet in verticale. Sotto i 480 px è sempre un telefono, anche quando la tastiera aperta gli toglie metà schermo */
  const verticale = useMedia("(max-aspect-ratio: 1/1), (max-width: 480px)"), festa = !!String(D.SITE.patrono || "").trim() && festaOggi(D.SITE.patrono_festa);
  const invito = useNatale() && D.NATALE.length > 0 ? <InvitoNatale /> : null;   /* dal 6 dicembre al 6 gennaio */
  const prove = Object.keys(lezioniDiProva()).map((k) => D.LEZ.find((l) => normT(`${l.anno}|${l.uda}|${l.titolo}`) === k)).filter(Boolean);
  /* i testi in prova sono quelli che ci sono: se cambia il fascicolo, il suo testo si toglie da solo (seo/immagini.py) e qui il conto torna sempre */
  const una = prove.length === 1, quanti = ["", "Un fascicolo diventato pagina", "Due fascicoli diventati pagine", "Tre fascicoli diventati pagine"][prove.length] || "Fascicoli diventati pagine";
  return (
    <>
      {verticale
        ? <CasaTelefono D={D} P={P} orme={orme} riprendi={riprendi} festa={festa} invito={invito} />
        : <Nave key={cappella() ? "luce" : "ferma"} site={D.SITE} anni={anni} P={P} scegli={vaiAgliAnni} riprendi={riprendi} festa={festa} invito={invito} />}
      <div className={"lab-pagina lab-casa" + (MUSEO ? "" : " lab-casa--seguita")} style={{ maxWidth: 1140, margin: "0 auto", padding: "0 21px 89px" }}>
        {!verticale && <Programma D={D} P={P} />}
        <SpecialeNatale lista={D.NATALE} />
        <DomandaDiOggi D={D} />
        {prove.length > 0 && (
          <section aria-label="Approfondimenti da leggere qui">
            <SectionHead eyebrow="In prova" title={una ? "Un approfondimento, da leggere qui" : "Gli approfondimenti, da leggere qui"} sub={quanti + ": immagini, note, domande e una scena in 3D da provare."} />
            <div className="prove" data-n={Math.min(prove.length, 3)}>{prove.map((l, i) => { const c = copertinaLezione(l.anno, l.uda, l.titolo), sc = scheda(l.anno, l.uda, l.titolo), intera = c.opera && (una || (approfondimento(l.anno, l.uda, l.titolo) || {}).intera); return (
              <Accesa as="a" key={l.titolo} href={hrefLeggi(l.anno, l.uda, l.titolo)} className="prova lab-fig" ritardo={i * 89} data-vt={"l|" + l.anno + "|" + l.titolo}>
                <img src={intera ? urlOpera(c.opera.id) : c.src} alt="" loading="lazy" decoding="async" ref={inquadra(intera ? c.p : c.q || [50, 38])} /><span><i>Anno {annoMeta(l.anno).rom}{sc ? ` · ${sc.m} minuti` : ""}</i><b>{pulito(l.titolo)}</b></span></Accesa>); })}</div>
          </section>
        )}
      </div>
      {MUSEO && <InvitoMuseo key={opere().length} />}
      <div className="lab-pagina" style={{ maxWidth: 1140, margin: "0 auto", padding: "0 21px 89px" }}>
        {nS + nV > 0 && (
          <>
            <SectionHead eyebrow="Per fare lezione" title={nS && nV ? "Strumenti & Video" : nS ? "Strumenti" : "Video"} sub="Risorse interattive e clip per animare le lezioni." />
            <Tools nS={nS} nV={nV} />
          </>
        )}
        <About site={D.SITE} />
        <Quote testo={D.SITE.pensiero} />
      </div>
    </>
  );
}

/* ---------- pagine interne ---------- */
/* briciole: il filo da sinistra a destra; sul telefono un solo "‹ su" grande */
function Briciole({ voci, su, sopra }) {
  const home = (e) => { e.preventDefault(); window.dispatchEvent(new Event("lab:home")); };
  /* sul telefono un titolo lungo non si tronca: si mostra il livello («‹ Unità», «‹ Anno IV») */
  const testoSu = su && (su.testo.length > 28 && su.livello ? su.livello : su.testo);
  return (
    <nav aria-label="Percorso" className={"lab-briciole" + (sopra ? " lab-briciole--sopra" : "")} style={{ fontSize: 14, color: "var(--lab-muted)", margin: "34px 0 0" }}>
      <div className="lab-briciole-full" style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
        <a href="#" style={{ fontWeight: 600 }} onClick={home}>← Home</a>
        {voci.map((v, i) => (
          <React.Fragment key={i}>
            <span aria-hidden="true" style={{ opacity: 0.4 }}>›</span>
            {v.href ? <a href={v.href} style={{ fontWeight: 600 }}>{pulito(v.testo)}</a> : <span aria-current="page">{pulito(v.testo)}</span>}
          </React.Fragment>
        ))}
      </div>
      {su && (
        <a className="lab-su" href={su.href || "#"} onClick={su.href ? undefined : home} aria-label={sopra ? "Torna a: " + pulito(su.testo) : undefined}>
          <span aria-hidden="true">‹</span> <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{pulito(testoSu)}</span>
        </a>
      )}
    </nav>
  );
}

/* schermo stretto (telefono): alcune misure cambiano davvero, non solo in scala */
const STRETTO = "(max-width: 720px)";
const iscriviStretto = (f) => { const m = matchMedia(STRETTO); m.addEventListener ? m.addEventListener("change", f) : m.addListener(f); return () => (m.removeEventListener ? m.removeEventListener("change", f) : m.removeListener(f)); };
let strettoVideo = matchMedia(STRETTO).matches;
const strettoOra = () => (matchMedia("print").matches ? strettoVideo : (strettoVideo = matchMedia(STRETTO).matches));   /* il foglio di carta è stretto, ma la pagina non si rifà per la stampa */
const useStretto = () => useSyncExternalStore(iscriviStretto, strettoOra);

/* la mascotte della testata parla al massimo una volta per pagina e per sessione */
function giaSalutato(chiave) {
  try {
    const l = JSON.parse(sessionStorage.getItem("saluti_lab") || "[]");
    if (l.includes(chiave)) return true;
    sessionStorage.setItem("saluti_lab", JSON.stringify([...l, chiave].slice(-55)));
    return false;
  } catch (e) { return false; }
}
/* la voce della mascotte: sul telefono un nastro sotto la fascia (il fumetto
   coprirebbe il titolo), altrove il fumetto del componente */
const durataVoce = (t) => Math.min(4181, 2618 + Math.max(0, String(t || "").length - 30) * 55);
function faiParlare(ref, testo) {
  if (!testo) return;
  const el = ref && ref.current;
  if (!el) return;
  if (matchMedia(STRETTO).matches) { el.dispatchEvent(new CustomEvent("lab:voce", { detail: testo, bubbles: true })); return; }
  const m = el.querySelector("lab-mascotte");
  if (m && typeof m.bubble === "function") m.bubble(testo);
}

/* testata colorata della pagina: il "picco" visivo (una sola figura: la mascotte).
   I colori stanno in app.css (.lab-pagina-hero--anno / --neutra, tema chiaro, LIM). */
function PaginaHero({ color, glifo, eyebrow, titolo, desc, mascotte, compatto, neutro, saluto, mascotteRef, luce, arte, lezione, children }) {
  const conM = !!mascotte;
  const stretto = useStretto();
  const prima = usePrimaVista();
  const [p, setP] = useState({ x: 0, y: 0 });
  const segui = conMouse() && !movimentoRidotto();
  const lim = useLim();
  const proprio = useRef(null);
  const mRef = mascotteRef || proprio;
  const radice = useRef(null);
  const [voce, setVoce] = useState(null);
  const clic = useRef(0);
  useEffect(() => {
    if (!mascotte || !saluto || lim) return;
    const chiave = location.hash;
    const t = setTimeout(() => {
      if (document.body.classList.contains("viewing") || location.hash !== chiave) return;
      if (giaSalutato(chiave)) return;
      faiParlare(mRef, saluto);
    }, 1597);
    return () => clearTimeout(t);
  }, []); // solo all'arrivo
  /* il nastro: ascolta "lab:voce" e lo mostra per una durata proporzionale al testo */
  useEffect(() => {
    const el = radice.current; if (!el) return;
    const h = (e) => setVoce({ testo: String(e.detail || ""), id: Date.now(), via: false });
    el.addEventListener("lab:voce", h);
    return () => el.removeEventListener("lab:voce", h);
  }, []);
  useEffect(() => {
    if (!voce || voce.via) return;
    const t1 = setTimeout(() => setVoce((v) => (v && v.id === voce.id ? { ...v, via: true } : v)), durataVoce(voce.testo));
    return () => clearTimeout(t1);
  }, [voce]);
  useEffect(() => {
    if (!voce || !voce.via) return;
    const t2 = setTimeout(() => setVoce((v) => (v && v.id === voce.id ? null : v)), 377);
    return () => clearTimeout(t2);
  }, [voce]);
  /* sul telefono il tocco sulla mascotte parla nel nastro (il componente tace) */
  const tocca = () => {
    if (!stretto) return;
    const I = window.LabMascotte && LabMascotte.INFO && LabMascotte.INFO[mascotte];
    if (!I) return;
    clic.current += 1;
    faiParlare(mRef, clic.current === 1 ? `Ciao, sono ${I.nome}!` : I.frasi[(clic.current - 2) % I.frasi.length]);
  };
  return (
    <div ref={radice} className={"lab-pagina-hero " + (arte ? "lab-pagina-hero--arte " : "") + (lezione ? "lab-pagina-hero--lezione " : "") + (voce ? "lab-pagina-hero--voce " : "") + (neutro ? "lab-pagina-hero--neutra" : "lab-pagina-hero--anno")}
      onMouseMove={segui ? (e) => { const r = e.currentTarget.getBoundingClientRect(); setP({ x: (e.clientX - r.left) / r.width - 0.5, y: (e.clientY - r.top) / r.height - 0.5 }); } : undefined}
      onMouseLeave={segui ? () => setP({ x: 0, y: 0 }) : undefined}
      style={{ "--c": color || "var(--lab-oro)", "--luce": luce || "61.8%", position: "relative", padding: "55px 34px", borderRadius: 34, margin: "21px 0 55px", animation: `labSu 610ms ${EASE} backwards` }}>
      {/* solo il grande numero romano resta ritagliato: il fumetto della mascotte deve poter uscire */}
      <div className="lab-pagina-fondo" style={{ position: "absolute", ...TUTTO, borderRadius: "inherit", overflow: "hidden", pointerEvents: "none" }}>
        {arte}
        <div className="lab-glifo" style={{ position: "absolute", right: conM ? 199 : 21, bottom: -34, fontSize: 199, fontFamily: "var(--lab-font-inscription)", fontWeight: 600, lineHeight: 1, transform: `translate(${p.x * 34}px, ${p.y * 21}px)`, transition: `transform 610ms ${EASE}` }}>{glifo}</div>
      </div>
      {/* onClickCapture: il componente ferma la propagazione del clic, la cattura arriva prima */}
      {conM && (
        <div ref={mRef} className="lab-pagina-mascotte" onClickCapture={tocca} style={{ position: "absolute", right: 34, top: 21, zIndex: 2 }}>
          <YearMascot year={mascotte} size={arte ? (stretto ? 55 : 89) : stretto || lim ? 89 : 144} fumetto={arte ? "sinistra" : "sotto"} speak={!stretto} />
        </div>
      )}
      <div className="lab-pagina-testo" style={{ position: "relative", paddingRight: conM && !arte ? 165 : undefined, minWidth: 0 }}>
        <div className="lab-pagina-eyebrow" style={{ display: "flex", alignItems: "flex-start", gap: 13, fontFamily: "var(--lab-font-inscription)", fontSize: 13, letterSpacing: ".18em", textTransform: "uppercase", fontWeight: 600, marginBottom: 13, animation: `labSu 610ms ${EASE} both` }}>
          <span style={{ width: 34, height: 1, marginTop: ".6em", background: "currentColor", opacity: 0.7, flexShrink: 0 }} />
          <span style={{ display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical", overflow: "hidden", minWidth: 0 }}>{eyebrow}</span>
        </div>
        <h1 style={{ fontSize: compatto ? "clamp(26px,4vw,42px)" : "clamp(33px,5vw,55px)", margin: "0 0 8px", textWrap: "balance", overflowWrap: "anywhere", animation: `labSu 610ms ${EASE} 89ms both` }}>{pulito(titolo)}</h1>
        {desc && <p style={{ margin: 0, fontSize: 17, lineHeight: 1.5, maxWidth: "46ch", textWrap: "pretty", animation: `labSu 610ms ${EASE} 178ms both` }}>{desc}</p>}
        {children}
      </div>
      {voce && <span key={voce.id} className={"lab-voce" + (voce.via ? " via" : "")} role="status">{voce.testo}</span>}
    </div>
  );
}

/* icone (stile Lucide, come nel design system) */
const IconaGioco = () => <svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M6 11h4M8 9v4M15 12h.01M18 10h.01" /><path d="M17.32 5H6.68a4 4 0 0 0-3.98 3.59C2.6 9.42 2 14.46 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.41-1.41A2 2 0 0 1 9.83 16h4.34a2 2 0 0 1 1.42.59L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.54-.6-6.58-.68-7.26A4 4 0 0 0 17.32 5z" /></svg>;

/* il tag d'oro del "prossimo passo" (al massimo uno per vista) */
const Tag = ({ children }) => <span className="lab-tag">{children}</span>;

/* griglia che si adatta a 1–2 elementi (una scheda sola non resta "sperduta") */
function Griglia({ n, children }) {
  const cols = n === 1 ? "minmax(0,1fr)" : n === 2 ? "repeat(auto-fit,minmax(min(288px,100%),1fr))" : "repeat(auto-fill,minmax(min(288px,100%),1fr))";
  return <div className="lab-griglia" style={{ display: "grid", gridTemplateColumns: cols, gap: 21, maxWidth: n === 1 ? 610 : undefined }}>{children}</div>;
}

/* la lezione: il testo miniato in mezzo e i materiali di lato (sul telefono: il primo materiale, il testo, gli altri) */
const Miniata = ({ n, children }) => <div className="lab-griglia miniata" style={{ gridTemplateRows: "auto ".repeat(n - 1) + "1fr" }}>{children}</div>;

/* mai una pagina vuota: chi arriva trova un volto amico e una strada */
function Vuoto({ anno, titolo, testo, indietro, children }) {
  return (
    <div className="lab-vuoto" style={{ textAlign: "center", padding: "55px 21px", border: "1.5px dashed var(--lab-line)", borderRadius: 21, background: "var(--lab-surface)", display: "flex", flexDirection: "column", alignItems: "center", gap: 21 }}>
      {anno ? <YearMascot year={anno} size={89} /> : <span aria-hidden="true" style={{ fontSize: 34, lineHeight: 1, color: "var(--lab-oro)" }}>✦</span>}
      <div style={{ display: "flex", flexDirection: "column", gap: 8, alignItems: "center" }}>
        <b style={{ fontFamily: "var(--lab-font-display)", color: "var(--lab-ink)", fontSize: 26, fontWeight: 600, lineHeight: 1.2, textWrap: "balance" }}>{titolo}</b>
        {testo && <p style={{ margin: 0, fontSize: 16, lineHeight: 1.5, color: "var(--lab-ink-soft)", maxWidth: "38ch" }}>{testo}</p>}
      </div>
      {children}
      {indietro && <Button variant="ghost" size="sm" href={indietro.href} onClick={indietro.onClick}>{indietro.testo}</Button>}
    </div>
  );
}

const ETICHETTE_RIAPRI = { "Apri": "Riapri", "Apri ↗": "Riapri ↗", "Scarica": "Scarica di nuovo", "Guarda ▶": "Riguarda ▶" };

/* scheda di un contenuto (come la "MatCard" del modello) */
function MatCard({ item, color, apri, primario, tag, mascotte, contesto, aperto, lezione }) {
  const [video, setVideo] = useState(false);
  const [appena, setAppena] = useState(false);
  const [voce, setVoce] = useState(null);
  const Titolo = lezione ? "h2" : "h3", stretto = useStretto();
  const act = azione(item);
  const anno = annoMeta(item.anno) ? +item.anno : 0;
  const yt = item.kind === "video" ? ytId(item.youtube) : "";
  const cop = !item.immagine && !yt && anno ? (item.lezione ? copertinaLezione(anno, item.uda, item.lezione) : item.uda ? immagineUnita(anno, item.uda) : null) : null;
  const immagine = item.immagine ? resolvePath(item.immagine) : yt ? `https://img.youtube.com/vi/${yt}/hqdefault.jpg` : cop ? cop.src : "", ritratto = !!cop && cop.tipo === "opera";   /* un'opera: il ritaglio tiene in vista il suo punto */
  const sch = lezione && item.lezione ? scheda(anno, item.uda, item.lezione) : null, inClasse = !!(lezione && cop && item.lezione && !(/\.pdf$/i.test(item.file || "")) && act.tipo === "visore"), fascicolo = sch && /\.pdf$/i.test(item.file || ""), daLeggere = fascicolo && approfondimento(anno, item.uda, item.lezione);
  const glifo = item.kind === "video" ? "▶" : anno ? ROMAN[anno] : "✦";
  const attivo = act.tipo !== "nessuna";
  const titolo = titoloMateriale(item.titolo || "Senza titolo", item.lezione);

  const azioneRef = useRef(null);
  const esegui = () => {
    if (!attivo) return;
    const b = azioneRef.current && azioneRef.current.querySelector("button");
    if (b && document.activeElement !== b) { try { b.focus({ preventScroll: true }); } catch (e) { /* niente */ } }
    if (!aperto && !leggiLim()) { segnaAperto(item); setAppena(true); }
    if (act.tipo === "video") setVideo(true);
    else if (act.tipo === "visore") apri(act.href, item, color);
    else if (act.tipo === "esterno") window.open(act.href, "_blank", "noopener");
  };
  const testoBottone = aperto && ETICHETTE_RIAPRI[act.testo] ? ETICHETTE_RIAPRI[act.testo] : act.testo;

  /* la voce sul sigillo: il commento al progresso arriva dove è avvenuta l'azione,
     se la mascotte della fascia non è in vista (vedi useVoceProgresso) */
  useEffect(() => {
    const h = (e) => { if (e.detail && e.detail.chiave === chiaveItem(item)) setVoce({ testo: e.detail.testo, id: Date.now() }); };
    addEventListener("lab:voce-sigillo", h);
    return () => removeEventListener("lab:voce-sigillo", h);
  }, [item]);
  useEffect(() => {
    if (!voce) return;
    const t = setTimeout(() => setVoce((v) => (v && v.id === voce.id ? null : v)), 987 + durataVoce(voce.testo) + 377);
    return () => clearTimeout(t);
  }, [voce]);

  return (
    <Card style={{ "--c": color, padding: 0, height: "100%" }} tint={color} glow={`color-mix(in srgb, ${color} 22%, transparent)`}>
      <div style={{ display: "flex", flexDirection: "column", height: "100%" }}>
      {video ? (
        <div style={{ position: "relative", paddingBottom: "56.25%", height: 0, background: "#000" }}>
          <iframe src={`https://www.youtube-nocookie.com/embed/${yt}?autoplay=1&rel=0&modestbranding=1`} title={titolo || "Video"} allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowFullScreen style={{ position: "absolute", inset: 0, width: "100%", height: "100%", border: 0 }} />
        </div>
      ) : (
        fascicolo ? (
          <div onClick={esegui} aria-hidden="true" className="foglio"><div><small>Classe {ROMAN[anno]} · {pulito(item.uda)}</small><b>{pulito(item.lezione)}</b>{sch.s && <i>{sch.s}</i>}<p>{sch.i}</p></div></div>
        ) : inClasse || (lezione && cop && stretto) ? null : <div onClick={attivo ? esegui : undefined} aria-hidden="true" className={"lab-copertina" + (immagine ? " lab-copertina--img" : "")}
          style={{ position: "relative", height: 144, background: ritratto ? "none" : immagine ? `center 10%/cover no-repeat url("${immagine.replace(/"/g, "%22")}")` : `linear-gradient(135deg, color-mix(in srgb, ${color} 61.8%, var(--lab-surface)), color-mix(in srgb, ${color} 21%, var(--lab-surface)))`, boxShadow: immagine ? "none" : "inset 0 -1px 0 color-mix(in srgb, var(--lab-oro) 35%, transparent)", display: "grid", placeItems: "center", fontFamily: "var(--lab-font-inscription)", fontWeight: 600, fontSize: 55, color: immagine ? "rgba(255,255,255,.85)" : color, opacity: 1, cursor: attivo ? "pointer" : "default" }}>
          {ritratto && <img src={immagine} alt="" decoding="async" ref={inquadra(cop.q || [50, 38])} style={{ position: "absolute", top: 0, left: 0, width: "100%", height: "100%", objectFit: "cover" }} />}
          {!immagine && <span style={{ opacity: 0.9 }}>{glifo}</span>}
          {yt && <span style={{ width: 55, height: 55, borderRadius: "50%", background: "rgba(255,255,255,.92)", boxShadow: "0 8px 21px rgba(0,0,0,.3)", display: "grid", placeItems: "center", color: "#14131F", fontSize: 21, paddingLeft: 4 }}>▶</span>}
        </div>
      )}
      {mascotte && anno && !video && !immagine ? <span className="lab-mini-mascotte" style={{ position: "absolute", right: 13, top: 127, zIndex: 2 }}><YearMascot year={anno} size={34} halo={false} still /></span> : null}
      {item.in_evidenza && <span className="lab-evidenza">In evidenza</span>}
      {aperto && !video && <span className={"lab-sigillo" + (appena ? " lab-sigillo--nuovo" : "")} role="img" aria-label="già aperto"><span aria-hidden="true">✓</span></span>}
      {voce && <span key={voce.id} className="lab-sigillo-voce" role="status" style={{ "--via": `${987 + durataVoce(voce.testo)}ms` }}>{voce.testo}</span>}
      <div className={inClasse ? "in-classe" : undefined} style={{ padding: 21, display: "flex", flexDirection: "column", gap: 13, flex: 1, minWidth: 0 }}>
        {inClasse && <span className="in-classe-smalto"><Smalto id={smaltoLezione(anno, item.uda, item.lezione)} n={anno} /></span>}
        <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
          <Badge variant={contesto ? varianteBadge(item) : "neutro"}>{lezione ? (fascicolo ? "Per approfondire" : act.tipo === "visore" ? "In classe" : item.tipo || "Materiale") : item.tipo || "Materiale"}</Badge>
          {tag && <Tag>{tag}</Tag>}
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 5, minWidth: 0 }}>
          {contesto && <span style={{ fontSize: 12.5, fontWeight: 600, color: "var(--lab-muted)", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{contesto}</span>}
          <Titolo style={{ fontSize: 24, margin: 0, textWrap: "balance", overflowWrap: "anywhere" }}>{titolo}</Titolo>
          {item.descrizione && <p style={{ fontSize: 15, lineHeight: 1.5, color: "var(--lab-ink-soft)", margin: 0, textWrap: "pretty" }}>{item.descrizione}</p>}
          {fascicolo && <div className="dentro"><p>{sch.m} minuti di lettura · {sch.n > 0 ? `${sch.n} fonti` : "con le fonti"}{sch.d > 0 ? ` · ${sch.d === 1 ? "1 domanda" : sch.d + " domande"} per ripassare` : ""}</p></div>}
          {lezione && !fascicolo && act.tipo === "visore" && !item.descrizione && <p className="dentro-int">Da seguire in classe o da soli: si apre qui, a tutto schermo, con attività e giochi.</p>}
        </div>
        <div ref={azioneRef} className="lab-azione" style={{ marginTop: "auto", paddingTop: 8 }}>
          {!attivo
            ? <Button size="sm" variant="ghost" disabled>{act.testo}</Button>
            : <>{daLeggere && <Button size="sm" variant={primario ? "primary" : "ghost"} href={hrefLeggi(anno, item.uda, item.lezione)}>Leggi qui →</Button>}<Button size="sm" variant={primario && !daLeggere ? "primary" : "ghost"} onClick={esegui}>{daLeggere ? "Scarica il PDF" : testoBottone}</Button></>}
        </div>
      </div>
      </div>
    </Card>
  );
}

/* l'attacco del fascicolo: frasi intere, finché stanno in poche righe */
function attacco(t, max = 270) {
  const f = String(t).trim().replace(/([.?!»])\s+(?=[A-ZÈÀ«])/g, "$1\n").split("\n"), o = [f[0]];   /* niente «lookbehind»: Safari lo conosce solo dal 16.4 */
  for (let i = 1; i < f.length && (o.join(" ") + " " + f[i]).length <= max; i++) o.push(f[i]);
  const k = o.length; if (o.join(" ").length < 60 && f[k] && !/:$/.test(f[k])) o.push(f[k]);   /* «Roma, 22 giugno 1633.» da solo è troppo poco */
  if (o.length > 1 && /:$/.test(o[o.length - 1])) o.pop();   /* annuncia una citazione che qui non c'è («… comincia così:») */
  return o.join(" ");
}

/* contesto di un contenuto: "Anno V › Scienza e fede › Lemaitre e Einstein" */
const contestoDi = (m) => [annoMeta(m.anno) ? "Anno " + annoMeta(m.anno).rom : "", pulito(m.uda), pulito(m.lezione)].map((x) => String(x || "").trim()).filter(Boolean).join(" › ");

/* scheda di un gioco di verifica (vedi azioneVerifica in dati.js: nuova scheda, mai il visore).
   Non lascia orme: la verifica non è un materiale da aprire ma una prova da consegnare. */
function VerificaCard({ v, color, primario, tag, mascotte, contesto, contestoHref, senzaImg, smalto }) {
  const act = azioneVerifica(v);
  const anno = annoMeta(v.anno) ? +v.anno : 0;
  const attivo = act.tipo !== "nessuna";
  const immagine = v.immagine ? resolvePath(v.immagine) : v.uda && anno ? immagineUnita(anno, v.uda).src : "";
  const titolo = String(v.titolo || "").replace(/\s+/g, " ").trim() || "Verifica di fine unità";
  const gioca = () => { if (attivo) window.open(act.href, "_blank", "noopener"); };
  /* senza mouse (telefono, tablet) il gioco non si comanda: il pulsante resta, con l'avviso */
  const tocco = useMemo(() => !conMouse(), []);
  return (
    <Card style={{ "--c": color, padding: 0, height: "100%" }} tint={color} glow={`color-mix(in srgb, ${color} 22%, transparent)`}>
      <div style={{ display: "flex", flexDirection: "column", height: "100%" }}>
        {!(senzaImg && !v.immagine) && <div onClick={attivo ? gioca : undefined} aria-hidden="true" className={"lab-copertina" + (immagine ? " lab-copertina--img" : "")}
          style={{ position: "relative", height: 144, background: immagine ? `center/cover no-repeat url("${immagine.replace(/"/g, "%22")}")` : `linear-gradient(135deg, color-mix(in srgb, ${color} 61.8%, var(--lab-surface)), color-mix(in srgb, ${color} 21%, var(--lab-surface)))`, boxShadow: immagine ? "none" : "inset 0 -1px 0 color-mix(in srgb, var(--lab-oro) 35%, transparent)", display: "grid", placeItems: "center", fontFamily: "var(--lab-font-inscription)", fontWeight: 600, fontSize: 55, color: immagine ? "rgba(255,255,255,.85)" : color, cursor: attivo ? "pointer" : "default" }}>
          {!immagine && <span style={{ opacity: 0.9 }}>{anno ? ROMAN[anno] : "✦"}</span>}
        </div>}
        {mascotte && anno ? <span className="lab-mini-mascotte" style={{ position: "absolute", right: 13, top: 127, zIndex: 2 }}><YearMascot year={anno} size={34} halo={false} still /></span> : null}
        <div className={smalto ? "in-classe" : undefined} style={{ padding: 21, display: "flex", flexDirection: "column", gap: 13, flex: 1, minWidth: 0 }}>
          {smalto && <span className="in-classe-smalto"><Smalto id={smalto} n={anno} /></span>}
          <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
            {v.segnaposto ? <Badge variant="neutro">In preparazione</Badge> : <Badge variant="viola">{v.tipo || "Gioco di verifica"}</Badge>}
            {tag && <Tag>{tag}</Tag>}
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 5, minWidth: 0 }}>
            {contesto && (contestoHref
              ? <a href={contestoHref} className="lab-ver-contesto" style={{ fontSize: 12.5, fontWeight: 600, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{contesto}</a>
              : <span style={{ fontSize: 12.5, fontWeight: 600, color: "var(--lab-muted)", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{contesto}</span>)}
            <h3 style={{ fontSize: 24, margin: 0, textWrap: "balance", overflowWrap: "anywhere" }}>{titolo}</h3>
            {v.descrizione && <p style={{ fontSize: 15, lineHeight: 1.5, color: "var(--lab-ink-soft)", margin: 0, textWrap: "pretty" }}>{v.descrizione}</p>}
          </div>
          {/* un'unità senza gioco (archivio): nessun pulsante che non fa nulla */}
          {!v.segnaposto && <div className="lab-azione" style={{ marginTop: "auto", paddingTop: 8 }}>
            {/* un link vero (si può aprire col tasto centrale, copiare): la nuova scheda è detta anche a chi ascolta */}
            {attivo
              ? <Button size="sm" variant={primario ? "primary" : "ghost"} href={act.href} target="_blank" rel="noopener">{act.testo} <span aria-hidden="true">↗</span><span className="lab-sr">(si apre in una nuova scheda)</span></Button>
              : <Button size="sm" variant="ghost" disabled>{act.testo}</Button>}
            {attivo && tocco && <p className="lab-nota-tocco">Da giocare al computer, con tastiera e mouse: sul telefono non si comanda.</p>}
          </div>}
        </div>
      </div>
    </Card>
  );
}

/* contenuti con filtro per tipo.
   percorso: il primo materiale non ancora aperto è il "prossimo passo"
   (l'unico pulsante pieno, con il tag d'oro); altrimenti l'unico pieno è
   il primo "in evidenza". Niente è bloccato: è solo un invito. */
function Contenuti({ items, color, apri, percorso: inPercorso = false, mascotte = false, contesto = false, lezione = false, inserto = null }) {
  const [chip, setChip] = useState("Tutti");
  const orme = usePercorsoVisibile();
  const lista = useMemo(() => (inPercorso ? ordinaPercorso(items) : items), [items, inPercorso]);
  const tipi = useMemo(() => [...new Set(lista.map((m) => m.tipo || "Materiale"))], [lista]);
  const aperto = (m) => orme.set.has(chiaveItem(m));
  let p, tag = null;
  if (inPercorso) {
    p = lista.findIndex((m) => !aperto(m) && azione(m).tipo !== "nessuna");
    if (p >= 0) tag = lista.some(aperto) ? "Prossimo" : "Inizia da qui";
  } else p = lista.findIndex((m) => m.in_evidenza && azione(m).tipo !== "nessuna");
  const conChip = lista.length >= 5 && tipi.length > 1;
  const mostrati = conChip && chip !== "Tutti" ? lista.filter((m) => (m.tipo || "Materiale") === chip) : lista;
  const col = (m) => (typeof color === "function" ? color(m) : color);
  if (!items.length) return null;
  const G = inserto ? Miniata : Griglia;
  return (
    <>
      {conChip && (
        <div role="group" aria-label="Filtra per tipo" style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 21 }}>
          {["Tutti", ...tipi].map((t) => <Chip key={t} active={chip === t} onClick={() => setChip(t)}>{t}</Chip>)}
        </div>
      )}
      <G n={mostrati.length}>
        {mostrati.map((m, i) => {
          const idx = lista.indexOf(m);
          return (
            <React.Fragment key={chiaveItem(m)}>
            <Reveal delay={ritardo(i)} griglia className="ds-calmo" style={{ height: "100%" }}>
              <div className="lab-fig" style={{ height: "100%" }}>
                <MatCard item={m} color={col(m)} apri={apri} aperto={aperto(m)} primario={idx === p} tag={idx === p ? tag : null} mascotte={mascotte} contesto={contesto ? contestoDi(m) : ""} lezione={lezione} />
              </div>
            </Reveal>
            {inserto && i === 0 && <div className="miniata-testo">{inserto}</div>}
            </React.Fragment>
          );
        })}
      </G>
    </>
  );
}

/* "Per continuare": ogni pagina di unità e di lezione finisce con una strada */
function Continua({ tiles, chiama, color, stretto }) {
  if (!tiles.length) return null;
  const due = tiles.length === 2;
  return (
    <nav aria-label="Per continuare" className="lab-continua" style={{ display: "grid", gridTemplateColumns: due ? "minmax(0,1.618fr) minmax(0,1fr)" : "minmax(0,1fr)", maxWidth: due ? undefined : 610, gap: 21, marginTop: stretto ? 13 : 55 }}>
      {tiles.map((t, i) => (
        <a key={i} href={t.href} onClick={t.onClick} className={"lab-avanti" + (t.img ? " lab-avanti--img" : "") + (t.main ? " lab-avanti--main" : "") + (t.main && chiama ? " lab-avanti--chiama" : "")} style={{ "--c": color }}>
          {t.img && <img src={t.img} alt="" loading="lazy" decoding="async" ref={t.punto ? inquadra(t.punto) : undefined} />}
          <span className="lab-avanti-eb">{t.eyebrow}</span>
          <b>{pulito(t.titolo)}</b>
          {t.meta && <span className="lab-avanti-meta">{t.meta}</span>}
          <span aria-hidden="true" className="lab-avanti-freccia">{t.indietro ? "↩" : "→"}</span>
        </a>
      ))}
    </nav>
  );
}

const Fine = ({ children }) => (
  <p className="lab-fine"><span aria-hidden="true" style={{ color: "var(--lab-oro)" }}>✦ </span>{children}</p>
);

/* quando l'ultimo materiale viene aperto in questa visita, la strada avanti
   "chiama" due volte (picco e fine); mai di nuovo al ricaricare */
function useChiama(aperti, tot) {
  const lim = useLim();
  const prima = useRef(aperti), limPrima = useRef(lim);
  const [chiama, setChiama] = useState(false);
  useEffect(() => {
    /* entrare/uscire dalla LIM cambia ciò che si vede, non ciò che si è fatto */
    if (lim || limPrima.current !== lim) { prima.current = aperti; limPrima.current = lim; return; }
    if (tot > 0 && prima.current < tot && aperti >= tot) setChiama(true);
    prima.current = aperti;
  }, [aperti, tot, lim]);
  return chiama && !lim;
}

/* la mascotte commenta un progresso appena fatto (una frase, senza giudizi).
   Se la fascia con la mascotte non è in vista, la voce compare sul sigillo
   della scheda appena aperta: il feedback arriva dove è avvenuta l'azione. */
function useVoceProgresso(mRef, aperti, frase) {
  const lim = useLim();
  const prima = useRef(aperti), limPrima = useRef(lim);
  useEffect(() => {
    if (lim || limPrima.current !== lim) { prima.current = aperti; limPrima.current = lim; return; }
    if (aperti > prima.current) {
      prima.current = aperti;
      const ultimo = percorso().aperti.slice(-1)[0];
      const parla = () => {
        const el = mRef.current;
        const hdr = document.querySelector(".lab-app header");
        const hb = hdr ? hdr.getBoundingClientRect().bottom : 68;
        const inVista = el && el.getBoundingClientRect().bottom > hb && el.getBoundingClientRect().top < innerHeight;
        if (inVista || !ultimo) faiParlare(mRef, frase());
        else window.dispatchEvent(new CustomEvent("lab:voce-sigillo", { detail: { chiave: ultimo, testo: frase() } }));
      };
      let f = null;
      const t = setTimeout(() => {
        if (document.body.classList.contains("viewing")) {
          f = () => { removeEventListener("lab:visore-chiuso", f); f = null; setTimeout(parla, 610); };
          addEventListener("lab:visore-chiuso", f);
        } else parla();
      }, 377);
      return () => { clearTimeout(t); if (f) removeEventListener("lab:visore-chiuso", f); };
    }
    prima.current = aperti;
  }, [aperti, lim]);
}

function AnnoPage({ D, n, apri }) {
  const stretto = useStretto();
  const meta = annoMeta(n);
  const color = colore(n);
  const orme = usePercorsoVisibile();
  const udas = udaForYear(D, n);
  const loose = itemsAnno(D, n).filter((it) => !normT(it.uda));
  const conteggi = udas.map((u) => { const it = itemsInUda(D, n, u.titolo); return { n: it.length, a: contaAperti(it, orme.set) }; });
  const bersaglio = conteggi.findIndex((c) => c.n > 0 && c.a < c.n);
  const nome = (window.LabMascotte && LabMascotte.INFO && LabMascotte.INFO[n] && LabMascotte.INFO[n].nome) || "";
  const vuoto = !udas.length && !loose.length;
  const nVer = verificheAnno(D, n).filter(giocabile).length;
  return (
    <div className="lab-pagina" style={{ maxWidth: 1140, margin: "0 auto", padding: "0 21px 89px" }}>
      <Briciole sopra voci={[{ testo: "Anno " + meta.rom }]} su={{ testo: "Home" }} />
      <PaginaHero color={color} luce={n === "5" ? "50%" : undefined} glifo={meta.rom} eyebrow={udas.length ? `Anno ${meta.rom} · ${quanteUnita(udas)} unità` : "Anno " + meta.rom} titolo={meta.nome} desc={descAnno(D, n)} mascotte={+n} arte={<ArteVetrata n={n} />}
        saluto={nome ? `Sono ${nome}: ti accompagno nel ${meta.nome.toLowerCase()}.` : ""} />
      <FasciaNatale lista={D.NATALE} n={n} />
      {udas.length > 0 && (
        <>
          <SectionHead small eyebrow="Percorso" title="Unità di apprendimento" />
          <div className="unita">
            {udas.map((u, i) => {
              const lez = lezioniForUda(D, n, u.titolo);
              const pos = udas.slice(0, i + 1).filter((x) => !/^accoglienza/i.test(x.titolo)).length;
              return (
                <UnitaCard key={u.titolo} stretto={stretto} i={i} n={n} uda={u.titolo} color={color} titolo={u.titolo} desc={u.descrizione} lezioni={lez.length} pos={/^accoglienza/i.test(u.titolo) ? 0 : pos}
                  anteprima={lez.slice(0, 2).map((l) => pulito(l.titolo)).join(" · ")}
                  tot={conteggi[i].n} aperti={conteggi[i].a} tag={i === bersaglio ? (conteggi[i].a ? "Riprendi da qui" : "Inizia da qui") : null} />
              );
            })}
          </div>
        </>
      )}
      {loose.length > 0 && (
        <>
          {udas.length > 0 && <SectionHead small eyebrow="Fuori dalle unità" title="Altri contenuti" />}
          <Contenuti items={loose} color={color} apri={apri} percorso={udas.length === 0} />
        </>
      )}
      {vuoto && <Vuoto anno={+n} titolo="Quest'anno è in preparazione" testo="I materiali arriveranno presto." indietro={{ testo: "← Torna alla home", onClick: (e) => { e.preventDefault(); window.dispatchEvent(new Event("lab:home")); } }} />}
      {/* l'archivio delle verifiche dell'anno, quando ce n'è almeno una */}
      {nVer > 0 && <Continua tiles={[{ eyebrow: "Archivio delle verifiche", titolo: "Le verifiche del " + meta.nome.toLowerCase(), meta: contaVerifiche(nVer), href: hrefVerificheAnno(n) }]} color={color} />}
    </div>
  );
}

function UdaPage({ D, n, uda, apri }) {
  const stretto = useStretto();
  const meta = annoMeta(n);
  const color = colore(n);
  const orme = usePercorsoVisibile();
  const mRef = useRef(null);
  const u = trovaUda(D, n, uda);
  const lez = lezioniForUda(D, n, uda);
  const loose = itemsInUda(D, n, uda).filter((it) => !normT(it.lezione));
  const ver = verificheUda(D, n, uda);   /* il gioco di fine unità, se c'è già */
  const verAttive = ver.filter((x) => azioneVerifica(x).tipo !== "nessuna");   /* …e con un file da aprire: solo allora è un passo */
  const tutti = itemsInUda(D, n, uda);
  const aperti = contaAperti(tutti, orme.set);
  const conteggi = lez.map((l) => { const it = itemsInLezione(D, n, uda, l.titolo); return { n: it.length, a: contaAperti(it, orme.set) }; });
  const bersaglio = conteggi.findIndex((c) => c.n > 0 && c.a < c.n);
  const completa = tutti.length > 0 && aperti === tutti.length;
  const chiama = useChiama(aperti, tutti.length);

  /* memoria della "ultima tappa" solo per le unità senza lezioni */
  useEffect(() => { if (!lez.length && tutti.length && !completa) segnaUltima({ hash: hrefUda(n, u.titolo), anno: n, uda: u.titolo, titolo: u.titolo }); }, [n, uda]);

  let saluto;
  if (lez.length) {
    const t = bersaglio >= 0 ? lez[bersaglio] : null;
    if (completa) saluto = verAttive.length ? "Hai aperto tutto: ora tocca al gioco di verifica." : "Hai aperto tutti i materiali di questa unità.";
    else if (t && conteggi.some((c) => c.a > 0)) saluto = lez.length > 1 ? `Eccoti! Riprendi dalla lezione ${bersaglio + 1}.` : "Eccoti! Riprendi da dove eri.";
    else saluto = lez.length === 1 ? "Una lezione ti aspetta: entriamo?" : `${lez.length} lezioni ti aspettano: si parte dalla prima.`;
  } else if (tutti.length) saluto = completa ? (verAttive.length ? "Hai aperto tutto: ora tocca al gioco di verifica." : "Hai aperto tutti i materiali di questa unità.") : "Si comincia da qui.";
  useVoceProgresso(mRef, aperti, () => (aperti >= tutti.length ? "Fatto: hai aperto tutto. Se vuoi, si va avanti." : `Ne ${tutti.length - aperti === 1 ? "manca uno: ci siamo quasi." : "mancano " + (tutti.length - aperti) + "."}`));

  const udas = udaForYear(D, n);
  const v = vicini(udas, u.titolo);
  const tornaAnno = { eyebrow: "Torna all'anno", titolo: meta.nome, meta: `${quanteUnita(udas)} unità`, href: "#anno/" + n, indietro: true };
  const tiles = v.succ
    ? [{ main: true, eyebrow: "Unità successiva", titolo: v.succ.titolo, meta: metaConteggio(itemsInUda(D, n, v.succ.titolo).length), href: hrefUda(n, v.succ.titolo), img: immagineUnita(n, v.succ.titolo).src }, tornaAnno]
    : [{ ...tornaAnno, main: true }];

  /* un indirizzo che non corrisponde a nulla nei dati: lo si dice, senza fingere "in preparazione" */
  const esiste = D.UDA.some((x) => String(x.anno) === String(n) && normT(x.titolo) === normT(uda)) || tutti.length > 0 || lez.length > 0;
  if (!esiste) return <NonTrovata n={n} meta={meta} />;

  /* l'Accoglienza apre l'anno ma non è una delle unità numerate */
  const numerate = udas.filter((x) => !/^accoglienza/i.test(x.titolo)), posN = numerate.findIndex((x) => normT(x.titolo) === normT(u.titolo)) + 1;
  const numero = titoloPulito(u.titolo).numero;
  const eyebrow = posN || numero != null ? `Anno ${meta.rom} · Unità ${numero != null ? numero : posN}${numerate.length >= 2 && numero == null ? ` di ${numerate.length}` : ""}` : `Anno ${meta.rom} · Per cominciare`;
  return (
    <div className="lab-pagina" style={{ maxWidth: 1140, margin: "0 auto", padding: "0 21px 89px" }}>
      <Briciole sopra voci={[{ testo: "Anno " + meta.rom, href: "#anno/" + n }, { testo: u.titolo }]} su={{ testo: "Anno " + meta.rom, href: "#anno/" + n }} />
      <PaginaHero color={color} luce={n === "5" ? "50%" : undefined} glifo={meta.rom} eyebrow={eyebrow} titolo={u.titolo} desc={u.descrizione} mascotte={+n} compatto saluto={saluto} mascotteRef={mRef} arte={<ArteOggetto n={n} uda={u.titolo} />} />
      {lez.length > 0 && (
        <>
          <SectionHead small eyebrow="Percorso" title="Lezioni" />
          <ol className="tappe" role="list">
            {lez.map((l, i) => <LezioneRiga key={l.titolo} stretto={stretto} n={n} uda={uda} l={l} i={i} tot={conteggi[i].n} aperti={conteggi[i].a} color={color} tag={i === bersaglio ? (conteggi[i].a ? "Riprendi da qui" : "Inizia da qui") : null} />)}
          </ol>
        </>
      )}
      {loose.length > 0 && (
        <>
          {lez.length > 0 && <SectionHead small eyebrow="Fuori dalle lezioni" title="Altri contenuti" />}
          <Contenuti items={loose} color={color} apri={apri} percorso={lez.length === 0} />
        </>
      )}
      {!lez.length && !loose.length && !ver.length && <Vuoto anno={+n} titolo="Questa unità è in preparazione" testo="Le lezioni arriveranno presto. Intanto puoi tornare all'anno." indietro={{ testo: "← Torna al " + meta.nome.toLowerCase(), href: "#anno/" + n }} />}
      {completa && <Fine>{verAttive.length ? "Qui hai aperto tutta l'unità: ora tocca alla verifica, qui sotto." : v.succ ? "Qui hai aperto tutta l'unità. La strada continua qui sotto." : "Qui hai aperto tutta l'unità. Quando vuoi, torna all'anno per vedere il quadro."}</Fine>}
      {/* fine unità: il gioco di verifica. Quando tutto è stato aperto è lui il prossimo passo
          (l'unico pulsante pieno, e la strada avanti non "chiama"); un gioco senza file ancora non lo è */}
      {ver.length > 0 && (
        <>
          <Tralcio />
          <div className="fine-unita">
          <SectionHead small eyebrow="Fine unità" title={ver.length === 1 ? "Verifica" : "Verifiche"} sub={<>Si gioca al computer, in una nuova scheda, fino alla fine; poi si consegna il rapporto al docente. <a href={hrefVerificheAnno(n)}>Come funziona →</a></>} />
          <Griglia n={ver.length}>
            {ver.map((x, i) => (
              <Reveal key={chiaveItem(x)} delay={ritardo(i)} griglia className="ds-calmo" style={{ height: "100%" }}>
                <div className="lab-fig" style={{ height: "100%" }}>
                  <VerificaCard v={x} senzaImg smalto={x.immagine ? null : smaltoUnita(n, u.titolo)} color={color} primario={completa && x === verAttive[0]} tag={completa && x === verAttive[0] ? "Ora la verifica" : null} />
                </div>
              </Reveal>
            ))}
          </Griglia>
          </div>
        </>
      )}
      <Continua tiles={tiles} chiama={chiama && !verAttive.length} color={color} stretto={completa && !verAttive.length} />
    </div>
  );
}

/* pagina che non esiste (link cambiato o sbagliato): si riparte dall'anno */
function NonTrovata({ n, meta }) {
  return (
    <div className="lab-pagina" style={{ maxWidth: 1140, margin: "0 auto", padding: "0 21px 89px" }}>
      <Briciole voci={[{ testo: "Anno " + meta.rom, href: "#anno/" + n }, { testo: "Pagina non trovata" }]} su={{ testo: "Anno " + meta.rom, href: "#anno/" + n }} />
      <PaginaHero neutro glifo="✦" eyebrow={"Anno " + meta.rom} titolo="Pagina non trovata" compatto />
      <Vuoto titolo="Questa pagina non c'è (o non c'è più)" testo="Forse il link è cambiato. Riparti dall'anno:">
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", justifyContent: "center" }}>
          {ANNI.map((a) => <Chip key={a.n} active={a.n === String(n)} onClick={() => { location.hash = "anno/" + a.n; }}>Anno {a.rom}</Chip>)}
        </div>
      </Vuoto>
      <Continua tiles={[{ main: true, eyebrow: "Torna all'anno", titolo: meta.nome, href: "#anno/" + n, indietro: true }]} color={colore(n)} />
    </div>
  );
}

function LezionePage({ D, n, uda, lezione, apri }) {
  const stretto = useStretto();
  const meta = annoMeta(n);
  const color = colore(n);
  const orme = usePercorsoVisibile();
  const mRef = useRef(null);
  const u = trovaUda(D, n, uda);
  const L = trovaLezione(D, n, uda, lezione);
  const items = itemsInLezione(D, n, uda, lezione);
  const lista = useMemo(() => ordinaPercorso(items), [items]);
  const aperti = contaAperti(items, orme.set);
  const completa = items.length > 0 && aperti === items.length;
  const chiama = useChiama(aperti, items.length);
  const lez = lezioniForUda(D, n, uda);
  const v = vicini(lez, L.titolo);

  useEffect(() => { if (items.length && !completa) segnaUltima({ hash: hrefLezione(n, u.titolo, L.titolo), anno: n, uda: u.titolo, lezione: L.titolo, titolo: L.titolo }); }, [n, uda, lezione]);

  const primo = lista.find((m) => !orme.set.has(chiaveItem(m)));
  const resto = items.length - aperti;
  const inizio = (m) => { if (!m) return "Si comincia da qui."; const r = ruolo(m); return r === 0 ? "Si comincia dalla lezione interattiva." : r === 1 ? (m.kind === "video" ? "Si comincia dal video." : "Si comincia dalle slide.") : "Si comincia dal fascicolo."; };
  const saluto = !items.length ? "" : completa ? "Tutti i materiali aperti. Avanti?" : aperti === 0 ? inizio(primo) : resto === 1 ? "Ne manca uno: ci siamo quasi." : `Ne mancano ${resto}.`;
  useVoceProgresso(mRef, aperti, () => (aperti >= items.length ? "Fatto: hai aperto tutto. Se vuoi, si va avanti." : resto === 1 ? "Ne manca uno: ci siamo quasi." : `Ne mancano ${resto}.`));

  /* strada avanti: prossima lezione → unità successiva → torna all'unità */
  const udas = udaForYear(D, n);
  const vu = vicini(udas, u.titolo);
  const tornaUnita = { eyebrow: "Torna all'unità", titolo: u.titolo, meta: lez.length ? lezioni(lez.length) : "", href: hrefUda(n, u.titolo), indietro: true };
  let tiles;
  if (v.succ) { const c = copertinaLezione(n, u.titolo, v.succ.titolo); tiles = [{ main: true, eyebrow: "Prossima lezione", titolo: v.succ.titolo, meta: metaConteggio(itemsInLezione(D, n, uda, v.succ.titolo).length), href: hrefLezione(n, uda, v.succ.titolo), img: c.src, punto: c.tipo === "opera" ? c.q || [50, 38] : null }, tornaUnita]; }
  else if (vu.succ) tiles = [{ main: true, eyebrow: "Unità successiva", titolo: vu.succ.titolo, meta: metaConteggio(itemsInUda(D, n, vu.succ.titolo).length), href: hrefUda(n, vu.succ.titolo), img: immagineUnita(n, vu.succ.titolo).src }, tornaUnita];
  else tiles = [{ ...tornaUnita, main: true }, { eyebrow: "Torna all'anno", titolo: meta.nome, meta: `${quanteUnita(udas)} unità`, href: "#anno/" + n, indietro: true }];

  /* lezione che non esiste nei dati (né come scheda né come materiali): si dice */
  const esiste = D.LEZ.some((x) => String(x.anno) === String(n) && normT(x.uda) === normT(uda) && normT(x.titolo) === normT(lezione)) || items.length > 0;
  if (!esiste) return <NonTrovata n={n} meta={meta} />;

  const sch = scheda(n, u.titolo, L.titolo);
  const quale = v.tot >= 2 && v.pos > 0 ? `Lezione ${v.pos} di ${v.tot}` : "Lezione";
  /* sul telefono in alto c'è solo la freccia, per non coprire l'immagine: il nome dell'unità sta qui */
  const eyebrow = stretto ? <>{quale} <span className="lab-dove">· {pulito(u.titolo)}</span></> : quale + (items.length ? ` · ${materiali(items.length)}` : "");
  return (
    <div className="lab-pagina" style={{ maxWidth: 1140, margin: "0 auto", padding: "0 21px 89px" }}>
      <Briciole sopra voci={[{ testo: "Anno " + meta.rom, href: "#anno/" + n }, { testo: u.titolo, href: hrefUda(n, u.titolo) }, { testo: L.titolo }]} su={{ testo: u.titolo, livello: "Unità", href: hrefUda(n, u.titolo) }} />
      <PaginaHero color={color} luce={n === "5" ? "50%" : undefined} glifo={meta.rom} eyebrow={eyebrow} titolo={L.titolo} desc={L.descrizione || (sch && sch.s)} mascotte={+n} compatto saluto={saluto} mascotteRef={mRef} lezione arte={<ArteLezione n={n} uda={u.titolo} lezione={L.titolo} />} />
      {items.length
        ? <Contenuti items={items} color={color} apri={apri} percorso lezione inserto={sch && sch.i && <><Apertura testo={attacco(sch.i, stretto ? 270 : 520)} n={n} />{sch.c.length > 1 && <><Tralcio /><h2 className="miniata-h">I capitoli</h2><Capitoli sch={sch} n={n} uda={u.titolo} lezione={L.titolo} stretto={stretto} /></>}</>} />
        : <Vuoto anno={+n} titolo="Questa lezione è in preparazione" testo="I materiali arriveranno presto. Intanto puoi tornare all'unità." indietro={{ testo: "← Torna all'unità", href: hrefUda(n, u.titolo) }} />}
      <Striscia n={n} uda={u.titolo} lezione={L.titolo} />
      {completa && <Fine>{v.succ || vu.succ ? "Qui hai aperto tutto. La strada continua qui sotto." : "Qui hai aperto tutto. Quando vuoi, torna all'unità per vedere il quadro."}</Fine>}
      <Continua tiles={tiles} chiama={chiama} color={color} stretto={completa} />
    </div>
  );
}

/* una lezione dello Speciale Natale (#natale/1 … #natale/5): fuori dalle unità, senza orme. Si apre in ogni mese */
function NatalePage({ D, n, apri }) {
  const meta = annoMeta(n), color = colore(n), l = D.NATALE.find((x) => x.anno === n);
  return (
    <div className="lab-pagina" style={{ maxWidth: 1140, margin: "0 auto", padding: "0 21px 89px" }}>
      <Briciole sopra voci={[{ testo: "Anno " + meta.rom, href: "#anno/" + n }, { testo: "Speciale Natale" }]} su={{ testo: meta.nome, href: "#anno/" + n }} />
      <PaginaHero color={color} luce={n === "5" ? "50%" : undefined} glifo={meta.rom} eyebrow={`Speciale Natale · Anno ${meta.rom}`} titolo={l.titolo} desc={l.descrizione} mascotte={+n} compatto saluto="Si comincia dalla lezione interattiva." lezione arte={<ArteNatale l={l} />}>
        <ApriNatale l={l} apri={apri} />
      </PaginaHero>
      <DopoNatale lista={D.NATALE} l={l} />
      <Continua tiles={[{ main: true, eyebrow: "Torna all'anno", titolo: meta.nome, meta: `${quanteUnita(udaForYear(D, n))} unità`, href: "#anno/" + n, indietro: true }]} color={color} />
    </div>
  );
}

/* l'approfondimento letto qui vale come il fascicolo scaricato: stesse orme, stesso sigillo,
   stesso «Riprendi». In LIM non si segna niente (se ne occupano segnaUltima e segnaAperto). */
function LeggiPage({ D, n, uda, lezione }) {
  useEffect(() => {
    const u = trovaUda(D, n, uda).titolo, l = trovaLezione(D, n, uda, lezione).titolo, items = itemsInLezione(D, n, uda, lezione);
    if (contaAperti(items, new Set(percorso().aperti)) < items.length) segnaUltima({ hash: hrefLezione(n, u, l), anno: n, uda: u, lezione: l, titolo: l });
    const fascicolo = items.find((m) => /\.pdf$/i.test(m.file || "")); if (fascicolo) segnaAperto(fascicolo);
  }, []);
  return <Lettore n={n} uda={uda} lezione={lezione} />;
}

function ListaPage({ D, tipo, apri }) {
  const strumenti = tipo === "strumenti";
  const items = D.ITEMS.filter((it) => it.kind === (strumenti ? "strumento" : "video"));
  const home = { testo: "← Torna alla home", onClick: (e) => { e.preventDefault(); window.dispatchEvent(new Event("lab:home")); } };
  return (
    <div className="lab-pagina" style={{ maxWidth: 1140, margin: "0 auto", padding: "0 21px 89px" }}>
      <Briciole voci={[{ testo: strumenti ? "Strumenti" : "Video" }]} su={{ testo: "Home" }} />
      <PaginaHero neutro glifo={strumenti ? "✦" : "▶"} eyebrow={strumenti ? "Interattivi" : "Guardare insieme"} titolo={strumenti ? "Strumenti" : "Video"}
        desc={strumenti ? "Quiz, bacheche e attività digitali da usare con la classe." : "Clip e documentari selezionati per ogni tema."} />
      {items.length
        ? <Contenuti items={items} color={(m) => colore(m.anno)} apri={apri} mascotte />
        : strumenti
          ? <Vuoto titolo="Gli strumenti sono in preparazione" testo="Presto qui quiz e attività per la classe." indietro={home} />
          : <Vuoto titolo="I video sono in preparazione" testo="Presto qui clip e documentari per ogni tema." indietro={home} />}
    </div>
  );
}

/* ---------- verifiche di fine unità ----------
   Un gioco per ogni unità, per anno. Le istruzioni per lo studente sono qui,
   una volta per tutte. La piattaforma delle verifiche con codice (esami/) esiste
   ancora per i casi eccezionali, ma il sito non la collega più. */
const PASSI_VERIFICA = [
  ["Apri il gioco", "Premi «Gioca ↗»: si apre in una nuova scheda. Serve un computer con tastiera e mouse (sul telefono e sul tablet non si comanda) e la connessione a internet."],
  ["Scrivi nome, cognome e classe", "Quando il gioco lo chiede: servono solo per il rapporto finale."],
  ["Gioca fino alla fine", "Senza chiudere o ricaricare la pagina: la partita ricomincerebbe da capo. Se il tempo finisce prima, premi Esc e scegli «Consegna la prova»: il rapporto esce lo stesso."],
  ["Consegna il rapporto", "Alla fine premi «Scarica il rapporto» (o «Copia») e consegnalo al docente; se il computer è della scuola, poi cancella il file. Il sito non salva nulla: il voto lo dà il docente."],
];
function ComeSiGioca({ nota }) {
  return (
    <Reveal>
      <section className="lab-regione lab-passi" aria-label="Come funziona" style={{ padding: "21px 21px 13px", borderRadius: "var(--lab-radius)", border: "1px solid var(--lab-line)", background: "var(--lab-surface)", marginBottom: 34 }}>
        <Eyebrow>Come funziona</Eyebrow>
        {nota && <p className="lab-nota-ver">{nota}</p>}
        {/* role="list": senza i pallini alcuni lettori di schermo non la leggono più come elenco */}
        <ol role="list">
          {PASSI_VERIFICA.map(([t, d]) => <li key={t}><span><b>{t}</b>{d}</span></li>)}
        </ol>
      </section>
    </Reveal>
  );
}
/* la porta delle verifiche: la password di oggi (la scrive il docente alla lavagna) apre l'archivio
   e, fino a mezzanotte, anche i giochi, che hanno ognuno il suo lucchetto (vedi lucchetto.js) */
function PortaVerifiche({ children }) {
  const [l, setL] = useState({ stato: "controllo" });
  const [pw, setPw] = useState("");
  const [msg, setMsg] = useState("");
  const [occupata, setOccupata] = useState(false);
  const errori = useRef(0);
  useEffect(() => { let vivo = true; statoLucchetto().then((x) => vivo && setL(x)).catch(() => vivo && setL({ stato: "senza-rete" })); return () => { vivo = false; }; }, []);
  if (l.stato === "aperta") return children;
  if (l.stato === "controllo") return <p role="status" style={{ color: "var(--lab-muted)", margin: "0 0 55px" }}>Un momento…</p>;
  const invia = (e) => {
    e.preventDefault();
    const p = pw.replace(/\s+/g, "");
    if (!p || occupata) return;
    setOccupata(true); setMsg("Controllo…");
    provaPassword(l.P, l.oggi, p).then((ok) => {
      if (ok) { setL({ ...l, stato: "aperta" }); return; }
      errori.current++;
      setPw("");
      if (errori.current % 3) { setMsg("Password non corretta."); setOccupata(false); return; }
      let sec = 30;
      const giro = () => { if (sec <= 0) { setMsg("Puoi riprovare."); setOccupata(false); return; } setMsg(`Troppi tentativi: riprova tra ${sec} secondi.`); sec--; setTimeout(giro, 1000); };
      giro();
    });
  };
  return (
    <Reveal>
      <section className="lab-regione lab-porta" aria-label="Verifiche chiuse" style={{ maxWidth: 520, margin: "0 0 55px", padding: "21px 21px 13px", borderRadius: "var(--lab-radius)", border: "1px solid var(--lab-line)", background: "var(--lab-surface)" }}>
        <Eyebrow>Verifiche chiuse</Eyebrow>
        {l.stato === "chiusa" ? (
          <form onSubmit={invia}>
            <p style={{ margin: "8px 0 13px", lineHeight: 1.5, color: "var(--lab-ink-soft)" }}>Le verifiche si aprono con la <b>password di oggi</b>, che il docente scrive alla lavagna. Vale fino a mezzanotte, per tutti i giochi.</p>
            <label htmlFor="lab-pw-oggi" style={{ display: "block", fontWeight: 700, fontSize: 14, marginBottom: 8 }}>Password di oggi</label>
            <div style={{ display: "flex", gap: 8 }}>
              <input id="lab-pw-oggi" className="lab-pw" inputMode="numeric" autoComplete="off" value={pw} onChange={(e) => setPw(e.target.value)} disabled={occupata} aria-describedby="lab-pw-esito" />
              <Button type="submit" disabled={occupata}>Apri</Button>
            </div>
            <p id="lab-pw-esito" role="status" aria-live="polite" style={{ minHeight: "1.5em", margin: "8px 0 0", fontWeight: 600, color: msg && msg !== "Controllo…" ? "var(--lab-anno-1)" : "var(--lab-muted)" }}>{msg}</p>
          </form>
        ) : (
          <p style={{ margin: "8px 0", lineHeight: 1.5, color: "var(--lab-ink-soft)" }}>
            {l.stato === "scaduta" ? "Il lucchetto delle verifiche è scaduto: avvisa il docente." : "Per aprire le verifiche serve la connessione a internet."}
          </p>
        )}
      </section>
    </Reveal>
  );
}

/* l'archivio delle verifiche, come quello delle lezioni: Verifiche → anno di corso → le verifiche delle sue unità */
const contaVerifiche = (n) => (n ? `${n} ${n === 1 ? "verifica" : "verifiche"}` : "In preparazione");
function VerifichePage({ D }) {
  const stretto = useStretto();
  const anni = ANNI.map((a) => { const lista = verificheAnno(D, a.n).filter(giocabile); return { a, lista }; });
  const tot = anni.reduce((n, x) => n + x.lista.length, 0);
  return (
    <div className="lab-pagina" style={{ maxWidth: 1140, margin: "0 auto", padding: "0 21px 89px" }}>
      <Briciole sopra voci={[{ testo: "Verifiche" }]} su={{ testo: "Home" }} />
      <PaginaHero neutro glifo="✓" eyebrow={tot ? `Fine unità · ${contaVerifiche(tot)}` : "Fine unità"} titolo="Verifiche" arte={<ArteRosone />}
        desc="Al termine di ogni unità c'è un gioco: si gioca fino in fondo, si risponde alle domande e alla fine si consegna il rapporto al docente." />
      <PortaVerifiche>
      {D.NOTA_VER && <Reveal><p className="lab-nota-ver">{D.NOTA_VER}</p></Reveal>}
      <SectionHead small eyebrow="Archivio" title="Gli anni di corso" sub="Scegli l'anno: dentro trovi, unità per unità, il suo gioco di verifica." />
      <div className="lab-anni" style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill,minmax(199px,1fr))", gap: stretto ? 13 : 21 }}>
        {anni.map(({ a, lista }, i) => (
          <Reveal key={a.n} delay={ritardo(i)} griglia className="ds-calmo">
            {/* «0 verifiche» e non «In preparazione»: l'etichetta non va a capo e deve stare prima della mascotte */}
            <YearCard year={+a.n} name={a.nome} href={hrefVerificheAnno(a.n)} compatto={stretto} countLabel={lista.length ? contaVerifiche(lista.length) : "0 verifiche"}
              description={lista.length ? lista.map((v) => String(v.titolo || "").trim() || "Verifica di fine unità").join(" · ") : "In preparazione: le verifiche arriveranno al termine di ogni unità."} />
          </Reveal>
        ))}
      </div>
      </PortaVerifiche>
    </div>
  );
}

/* un anno dell'archivio: le sue unità in ordine di corso, ognuna con il suo gioco (o «in preparazione») */
function VerificheAnnoPage({ D, n }) {
  const meta = annoMeta(n);
  const color = colore(n);
  const { gruppi, altre } = archivioVerifiche(D, n);
  const schede = [
    ...gruppi.flatMap((g) => (g.verifiche.length
      ? g.verifiche.map((v) => ({ v, contesto: "Fine unità · " + pulito(g.uda.titolo), href: hrefUda(n, g.uda.titolo) }))
      /* un'unità senza gioco: una scheda «in preparazione» (senza pulsante), così l'archivio mostra tutto il percorso */
      : [{ v: { kind: "verifica", segnaposto: true, anno: String(n), uda: g.uda.titolo, titolo: "Verifica in preparazione", descrizione: "Arriverà al termine dell'unità." }, contesto: "Fine unità · " + pulito(g.uda.titolo), href: hrefUda(n, g.uda.titolo) }])),
    ...altre.map((v) => ({ v, contesto: v.uda ? "Fine unità · " + pulito(v.uda) : "Fine unità", href: "" })),
  ];
  const nGiochi = schede.filter((s) => giocabile(s.v)).length;
  /* i passi si spiegano appena c'è una verifica vera, anche se il suo file non è ancora caricato
     («Come funziona →» della pagina dell'unità porta qui) */
  const nReali = schede.filter((s) => !s.v.segnaposto).length;
  const udas = udaForYear(D, n);
  const tiles = [
    { main: true, eyebrow: "Le lezioni dell'anno", titolo: meta.nome, meta: udas.length ? `${quanteUnita(udas)} unità` : "", href: "#anno/" + n },
    { eyebrow: "Torna alle verifiche", titolo: "Tutti gli anni", href: "#verifiche", indietro: true },
  ];
  return (
    <div className="lab-pagina" style={{ maxWidth: 1140, margin: "0 auto", padding: "0 21px 89px" }}>
      <Briciole voci={[{ testo: "Verifiche", href: "#verifiche" }, { testo: "Anno " + meta.rom }]} su={{ testo: "Verifiche", href: "#verifiche" }} />
      <PaginaHero color={color} luce={n === "5" ? "50%" : undefined} glifo={meta.rom} eyebrow={`Verifiche · Anno ${meta.rom}${nGiochi ? " · " + contaVerifiche(nGiochi) : ""}`} titolo={meta.nome}
        desc="Un gioco al termine di ogni unità, in ordine di corso: si gioca fino alla fine e si consegna il rapporto al docente." mascotte={+n} compatto arte={<ArteVetrata n={n} />} />
      <PortaVerifiche>
      {nReali > 0 && <ComeSiGioca nota={D.NOTA_VER} />}
      {schede.length > 0 && (
        <>
          <SectionHead small eyebrow="Archivio" title="Le verifiche delle unità" />
          <Griglia n={schede.length}>
            {schede.map((s, i) => (
              <Reveal key={chiaveItem(s.v)} delay={ritardo(i)} griglia className="ds-calmo" style={{ height: "100%" }}>
                <div className={"lab-fig" + (giocabile(s.v) ? "" : " lab-ver-attesa")} style={{ height: "100%" }}>
                  <VerificaCard v={s.v} color={color} contesto={s.contesto} contestoHref={s.href} />
                </div>
              </Reveal>
            ))}
          </Griglia>
        </>
      )}
      {!schede.length && <Vuoto anno={+n} titolo="Le verifiche di quest'anno sono in preparazione" testo="Arriveranno al termine di ogni unità." indietro={{ testo: "← Torna alle verifiche", href: "#verifiche" }} />}
      </PortaVerifiche>
      <Continua tiles={tiles} color={color} />
    </div>
  );
}

/* ricerca: mostra anche DOVE stanno le cose (unità, lezioni e verifiche) */
function RicercaPage({ D, q, apri, setQ }) {
  const { cartelle, items } = useMemo(() => cerca(D, q), [D, q]);
  const [tutte, setTutte] = useState(false);
  useEffect(() => setTutte(false), [q]);
  /* testo dei fascicoli e indice dei nomi: si scaricano alla prima ricerca */
  const lunga = q.length >= 3;
  const T = useCaricato(caricaTesti, lunga);
  const I = useCaricato(caricaIndice, lunga);
  const qd = useRitardato(q, 220);
  const testo = useMemo(() => (T && qd.length >= 3 ? cercaNeiTesti(T, qd) : []), [T, qd]);
  const voci = useMemo(() => (I ? cercaNellIndice(I, qd) : []), [I, qd]);
  const caricando = lunga && (T === undefined || qd !== q);
  const natale = useNatale() ? cercaNatale(D.NATALE, q) : [];   /* dal 6 dicembre al 6 gennaio */
  const tot = cartelle.length + items.length + testo.length + voci.length + natale.length;
  const righe = tutte ? cartelle : cartelle.slice(0, 4);
  const conVer = cartelle.some((c) => c.tipo === "verifica");
  const sub = [natale.length && `${natale.length} nello Speciale Natale`, cartelle.length && `${cartelle.length} tra unità${conVer ? ", lezioni e verifiche" : " e lezioni"}`, testo.length && `${testo.length === 1 ? "1 lezione ne parla" : testo.length + " lezioni ne parlano"} nel testo`, items.length && materiali(items.length)].filter(Boolean).join(" · ");
  return (
    <div className="lab-pagina" style={{ maxWidth: 1140, margin: "0 auto", padding: "0 21px 89px" }}>
      <Briciole voci={[{ testo: "Ricerca" }]} su={{ testo: "Home" }} />
      <SectionHead small h1 eyebrow="Ricerca" title={tot ? `Risultati per «${q}»` : caricando ? `Cerco «${q}»…` : `Niente per «${q}»`} sub={sub} />
      {natale.length > 0 && (
        <div className="lab-regione" style={{ padding: 21, borderRadius: "var(--lab-radius)", border: "1px solid color-mix(in srgb, var(--lab-oro) 42%, var(--lab-line))", background: "var(--lab-surface)", marginBottom: 21 }}>
          <Eyebrow>Speciale Natale</Eyebrow>
          {natale.map((l) => (
            <a key={l.anno} href={hrefNatale(l.anno)} className="lab-riga lab-riga--img">
              <img className="riga-img" src={imgNatale(l, true)} alt="" loading="lazy" decoding="async" />
              <span style={{ minWidth: 0, display: "flex", flexDirection: "column", gap: 2 }}>
                <b style={{ fontSize: 16, color: "var(--lab-ink)" }}>{l.titolo}</b>
                <span style={{ fontSize: 13.5, color: "var(--lab-ink-soft)" }}>Anno {annoMeta(l.anno).rom} · Lezione interattiva</span>
              </span>
              <span aria-hidden="true" style={{ color: "var(--lab-oro)" }}>→</span>
            </a>
          ))}
        </div>
      )}
      {voci.length > 0 && <VociTrovate voci={voci} I={I} setQ={setQ} />}
      {cartelle.length > 0 && (
        <div className="lab-regione" style={{ padding: 21, borderRadius: "var(--lab-radius)", border: "1px solid var(--lab-line)", background: "var(--lab-surface)", marginBottom: 21 }}>
          <Eyebrow>{conVer ? "Unità, lezioni e verifiche" : "Unità e lezioni"}</Eyebrow>
          {righe.map((c, i) => {
            const col = colore(c.anno);
            return (
              <a key={c.href + "|" + i} href={c.href} className={"lab-riga" + (c.tipo === "verifica" ? "" : " lab-riga--img")}>
                {c.tipo === "verifica" ? <span aria-hidden="true" style={{ width: 34, height: 34, borderRadius: "50%", display: "grid", placeItems: "center", color: `color-mix(in srgb, ${col} var(--lab-tinta-icona, 100%), var(--lab-ink))`, background: `color-mix(in srgb, ${col} 16%, transparent)` }}><IconaGioco /></span> : <img className="riga-img" src={(c.tipo === "lezione" ? copertinaLezione(c.anno, c.uda, c.titolo) : immagineUnita(c.anno, c.titolo)).src} alt="" loading="lazy" decoding="async" />}
                <span style={{ minWidth: 0, display: "flex", flexDirection: "column", gap: 2 }}>
                  <b style={{ fontSize: 16, color: "var(--lab-ink)", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{pulito(c.titolo)}</b>
                  <span style={{ fontSize: 13.5, color: "var(--lab-ink-soft)", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>Anno {annoMeta(c.anno).rom} · {c.tipo === "lezione" ? "Lezione · " + pulito(c.uda) : c.tipo === "verifica" ? "Verifica di fine unità · " + pulito(c.uda) : "Unità di apprendimento"}</span>
                </span>
                <span aria-hidden="true" style={{ color: "var(--lab-oro)" }}>→</span>
              </a>
            );
          })}
          {!tutte && cartelle.length > 4 && <div style={{ marginTop: 13 }}><Button size="sm" variant="ghost" onClick={() => setTutte(true)}>Mostra tutte ({cartelle.length})</Button></div>}
        </div>
      )}
      {testo.length > 0 && <NelTesto ris={testo} parole={paroleRicerca(qd)} setQ={setQ} />}
      {caricando && !testo.length && <p className="lab-attesa" role="status">Cerco anche nel testo dei fascicoli…</p>}
      {items.length > 0 && (
        <Griglia n={items.length}>
          {items.map((m) => (
            <div key={chiaveItem(m)} className="lab-fig" style={{ height: "100%" }}>
              <MatCardRicerca item={m} apri={apri} primario={items.findIndex((x) => x.in_evidenza && azione(x).tipo !== "nessuna") === items.indexOf(m)} />
            </div>
          ))}
        </Griglia>
      )}
      {!tot && !caricando && (
        <Vuoto titolo={`Niente per «${q}»`} testo="Prova con un tema (es. «Gesù», «Benedetto», «Big Bang») o con il titolo di una lezione, oppure scegli un anno:">
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", justifyContent: "center" }}>
            {ANNI.map((a) => <Chip key={a.n} onClick={() => { if (location.hash === "#anno/" + a.n) setQ(""); else location.hash = "anno/" + a.n; }}>Anno {a.rom}</Chip>)}
          </div>
        </Vuoto>
      )}
    </div>
  );
}
/* dati caricati con una promessa: undefined = in arrivo, null = non disponibili */
const giaCaricati = new Map();   /* tornando ai risultati l'elenco è completo da subito, e si ritrova il punto di prima */
function useCaricato(fn, attivo = true) {
  const [x, setX] = useState(() => (attivo ? giaCaricati.get(fn) : undefined));
  useEffect(() => {
    if (!attivo || x) return;
    let vivo = true;
    fn().then((r) => { if (r) giaCaricati.set(fn, r); if (vivo) setX(r || null); });
    return () => { vivo = false; };
  }, [attivo]);
  return x;
}
function useRitardato(v, ms) {
  const [d, setD] = useState(v);
  useEffect(() => { const t = setTimeout(() => setD(v), ms); return () => clearTimeout(t); }, [v]);
  return d;
}
function Evidenza({ e }) {
  return <>{e.prima && "…"}{e.parti.map((p, i) => (p.m ? <mark key={i} className="lab-segno">{p.t}</mark> : <React.Fragment key={i}>{p.t}</React.Fragment>))}{e.dopo && "…"}</>;
}
const volte = (n) => (n === 1 ? "1 volta" : `${n} volte`);

/* le voci dell'indice del Lab che corrispondono alla ricerca (es. «Galileo Galilei») */
function VociTrovate({ voci, I, setQ }) {
  const [aperta, setAperta] = useState(false);
  return (
    <div className="lab-regione" style={{ padding: 21, borderRadius: "var(--lab-radius)", border: "1px solid var(--lab-line)", background: "var(--lab-surface)", marginBottom: 21 }}>
      <Eyebrow>Nell'indice del Lab</Eyebrow>
      {voci.slice(0, 3).map((v) => {
        const lista = aperta ? v.l : v.l.slice(0, 5);
        return (
          <div key={v.s} style={{ marginTop: 8 }}>
            <p style={{ margin: "0 0 4px", fontSize: 15, color: "var(--lab-ink-soft)" }}>
              <b style={{ fontFamily: "var(--lab-font-display)", fontSize: 22, color: "var(--lab-ink)" }}>{v.n}</b>{" · "}
              {v.l.length === 1 ? "ne parla 1 lezione" : `ne parlano ${v.l.length} lezioni`}{" · "}
              <a href={resolvePath("indice/" + v.s + "/")}>la voce dell'indice</a>
            </p>
            {lista.map(([li, n, pag, f, fr]) => {
              const [a, u, t, soloUda] = I.lezioni[li];
              const col = colore(a);
              return (
                <a key={li} href={soloUda ? hrefUda(a, u) : hrefLezione(a, u, t)} className="lab-riga lab-riga--img">
                  <img className="riga-img" src={(soloUda ? immagineUnita(a, u) : copertinaLezione(a, u, t)).src} alt="" loading="lazy" decoding="async" />
                  <span style={{ minWidth: 0, display: "flex", flexDirection: "column", gap: 2 }}>
                    <b style={{ fontSize: 16, color: "var(--lab-ink)" }}>{pulito(t)}</b>
                    <span style={{ fontSize: 13.5, color: "var(--lab-ink-soft)" }}>Anno {annoMeta(a).rom} · {pulito(u)} · {volte(n)}</span>
                    <span className="lab-estratto">{fr}</span>
                  </span>
                  <span aria-hidden="true" style={{ color: "var(--lab-oro)" }}>→</span>
                </a>
              );
            })}
            {!aperta && v.l.length > 5 && <div style={{ marginTop: 8 }}><Button size="sm" variant="ghost" onClick={() => setAperta(true)}>Mostra tutte ({v.l.length})</Button></div>}
          </div>
        );
      })}
    </div>
  );
}

/* dove compare la parola nel testo dei fascicoli: lezione, frase evidenziata, pagina */
function NelTesto({ ris, parole, setQ }) {
  const [tutti, setTutti] = useState(false);
  useEffect(() => setTutti(false), [ris]);
  const lista = tutti ? ris : ris.slice(0, 8);
  return (
    <div className="lab-regione" style={{ padding: 21, borderRadius: "var(--lab-radius)", border: "1px solid var(--lab-line)", background: "var(--lab-surface)", marginBottom: 21 }}>
      <Eyebrow>Nel testo delle lezioni</Eyebrow>
      {lista.map((g) => {
        const m = g.migliore, col = colore(g.a);
        const altre = [...new Set(g.pagine.filter((x) => x.pdf && x.p !== m.p).map((x) => x.p))].sort((x, y) => x - y).slice(0, 6);
        return (
          <div key={g.a + g.u + g.l + (g.t || "")} className="lab-trovato">
            <a href={g.l ? hrefLezione(g.a, g.u, g.l) : hrefUda(g.a, g.u)} className="lab-riga lab-riga--img">
              <img className="riga-img" src={(g.l ? copertinaLezione(g.a, g.u, g.l) : immagineUnita(g.a, g.u)).src} alt="" loading="lazy" decoding="async" />
              <span style={{ minWidth: 0, display: "flex", flexDirection: "column", gap: 2 }}>
                <b style={{ fontSize: 16, color: "var(--lab-ink)" }}>{pulito(g.l || g.t)}</b>
                <span style={{ fontSize: 13.5, color: "var(--lab-ink-soft)" }}>Anno {annoMeta(g.a).rom} · {pulito(g.u)} · {volte(g.nf || g.n)}</span>
                <span className="lab-estratto"><Evidenza e={estratto(m.testo, m.pos, parole)} /></span>
              </span>
              <span aria-hidden="true" style={{ color: "var(--lab-oro)" }}>→</span>
            </a>
            {m.pdf && (
              <p className="lab-pagine">
                <a href={resolvePath(m.f) + "#page=" + m.p} target="_blank" rel="noopener">Pagina {m.p} del fascicolo ↗</a>
                {altre.length > 0 && <> · anche a pag. {altre.map((p, i) => <React.Fragment key={p}>{i ? <span className="virgola">, </span> : ""}<a className="num" href={resolvePath(m.f) + "#page=" + p} target="_blank" rel="noopener">{p}</a></React.Fragment>)}</>}
              </p>
            )}
          </div>
        );
      })}
      {!tutti && ris.length > 8 && <div style={{ marginTop: 13 }}><Button size="sm" variant="ghost" onClick={() => setTutti(true)}>Mostra tutte ({ris.length})</Button></div>}
    </div>
  );
}

function MatCardRicerca({ item, apri, primario }) {
  const orme = usePercorsoVisibile();
  return <MatCard item={item} color={colore(item.anno)} apri={apri} aperto={orme.set.has(chiaveItem(item))} primario={primario} mascotte contesto={contestoDi(item)} />;
}

/* ---------- visore degli artefatti ---------- */
/* SICUREZZA: niente "allow-same-origin": un artefatto caricato in /uploads non
   può leggere lo storage del sito (es. la sessione del docente in /esami). */
/* La barra è sempre «Notte studio» (colori fissi del tema scuro): l'artefatto
   dentro l'iframe non può leggere il tema del sito e resta scuro, così nel tema
   chiaro non si vede più una barra bianca sopra una testata nera. La barra dice
   DOVE sei (anno · lezione): il titolo del materiale lo porta già l'artefatto. */
function Visore({ href, item, color, onChiudi, uscendo }) {
  const btn = useRef(null);
  const radice = useRef(null);
  const [pronto, setPronto] = useState(false), [arrivata, setArrivata] = useState(false);   /* pronto: si può guardare · arrivata: ha finito di caricare */
  const stretto = useStretto();
  /* schermo intero: la lezione occupa tutto lo schermo (LIM, proiettore). Dove il
     browser non lo permette (iPhone) il pulsante non compare. */
  const puoSchermo = !!(document.fullscreenEnabled || document.webkitFullscreenEnabled);
  const [pieno, setPieno] = useState(false);
  const schermoIntero = () => {
    const el = radice.current; if (!el) return;
    const dentro = document.fullscreenElement || document.webkitFullscreenElement;
    if (dentro) (document.exitFullscreen || document.webkitExitFullscreen).call(document);
    else (el.requestFullscreen || el.webkitRequestFullscreen).call(el);
  };
  useEffect(() => {
    if (btn.current) btn.current.focus();
    const esc = (e) => { if (e.key === "Escape" && !(document.fullscreenElement || document.webkitFullscreenElement)) onChiudi(); };
    const fs = () => setPieno(!!(document.fullscreenElement || document.webkitFullscreenElement));
    addEventListener("keydown", esc);
    document.addEventListener("fullscreenchange", fs);
    document.addEventListener("webkitfullscreenchange", fs);
    const t2 = setTimeout(() => setPronto(true), 4181), t3 = setTimeout(() => setArrivata(true), 60000);
    return () => {
      removeEventListener("keydown", esc); clearTimeout(t2); clearTimeout(t3);
      document.removeEventListener("fullscreenchange", fs); document.removeEventListener("webkitfullscreenchange", fs);
      /* chiudendo il visore si esce anche dallo schermo intero */
      if (document.fullscreenElement || document.webkitFullscreenElement) { try { (document.exitFullscreen || document.webkitExitFullscreen).call(document); } catch (e) { /* niente */ } }
    };
  }, []);
  const meta = item ? annoMeta(item.anno) : null;
  const dove = item ? [meta ? "Anno " + meta.rom : "", pulito(item.lezione || item.uda || item.titolo)].filter(Boolean).join(" · ") : "";
  const titolo = item ? titoloMateriale(item.titolo, item.lezione) : "Contenuto interattivo";
  const indietro = item && normT(item.lezione) ? "Torna alla lezione" : item && normT(item.uda) ? "Torna all'unità" : "Torna al sito";
  return (
    <div ref={radice} className={"lab-visore" + (uscendo ? " lab-visore--via" : "")} role="dialog" aria-modal="true" aria-label={dove ? `${titolo} · ${dove}` : titolo}
      style={{ position: "fixed", ...TUTTO, zIndex: 100, display: "flex", flexDirection: "column", background: "#14131F", animation: `labSu 377ms ${EASE} both` }}>
      <div className="lab-visore-barra" style={{ position: "relative", height: stretto ? 50 : 55, background: "#1E1C2E", color: "#ECEAF5", borderBottom: "1px solid #322E45", display: "flex", alignItems: "center", gap: 13, padding: "0 8px 0 3px", flex: "none" }}>
        {/* bersaglio tattile ≥44px anche sul telefono */}
        <button ref={btn} type="button" onClick={onChiudi} style={{ display: "flex", alignItems: "center", gap: 5, background: "#272438", border: "1px solid #322E45", color: "#ECEAF5", font: "inherit", fontSize: 13.5, fontWeight: 700, cursor: "pointer", padding: "0 13px", borderRadius: 999, whiteSpace: "nowrap", minHeight: 44 }}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" aria-hidden="true"><path d="M19 12H5M5 12l7-7M5 12l7 7" /></svg>
          {indietro}
        </button>
        {dove && <span style={{ font: "600 12.5px/1.6 var(--lab-font-inscription)", letterSpacing: ".14em", textTransform: "uppercase", color: "#E3C27A", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", flex: 1, minWidth: 0, textAlign: stretto ? "right" : "left" }}>{dove}</span>}
        {puoSchermo && (
          <button type="button" className="lab-visore-schermo" onClick={schermoIntero} aria-pressed={pieno} aria-label={pieno ? "Esci dallo schermo intero" : "Schermo intero"} title={pieno ? "Esci dallo schermo intero" : "Schermo intero"}
            style={{ marginLeft: dove ? 0 : "auto", flex: "none", display: "grid", placeItems: "center", width: 44, height: 44, background: "#272438", border: "1px solid #322E45", color: "#ECEAF5", cursor: "pointer", borderRadius: 999 }}>
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              {pieno ? <path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5" /> : <path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" />}
            </svg>
          </button>
        )}
        {/* il filo del colore dell'anno si disegna da sinistra: continuità con la pagina */}
        <span aria-hidden="true" style={{ position: "absolute", left: 0, right: 0, bottom: -1, height: 2, background: color || "#E3C27A", transformOrigin: "left", animation: `labLine 610ms ${EASE} 144ms both` }} />
      </div>
      <div style={{ position: "relative", flex: 1, display: "flex" }}>
        {!pronto && (
          <div className="lab-carico-visore" style={{ position: "absolute", ...TUTTO, display: "grid", placeItems: "center", background: "#14131F", animation: "labFade 377ms ease 233ms both" }}>
            <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 8 }}>
              <span aria-hidden="true" style={{ fontSize: 21, color: "#E3C27A", animation: "labBreath 3.2s ease-in-out infinite" }}>✦</span>
              <span style={{ fontSize: 14, color: "#C7C3DA" }}>Carico il contenuto…</span>
            </div>
          </div>
        )}
        {pronto && !arrivata && <p className="lab-carico-lento" role="status"><span aria-hidden="true">✦</span> Rete lenta: la lezione sta arrivando…</p>}
        <iframe src={href} title={titolo} onLoad={() => { setPronto(true); setArrivata(true); }} sandbox="allow-scripts allow-forms allow-modals allow-popups allow-downloads" allow="fullscreen; clipboard-write"
          style={{ flex: 1, border: "none", background: "#14131F", width: "100%", opacity: pronto ? 1 : 0, transition: "opacity 233ms ease" }} />
      </div>
    </div>
  );
}

/* ---------- cornice ---------- */
const Sole = () => <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4" /><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41" /></svg>;
const Luna = () => <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z" /></svg>;

/* il tema è uno solo per tutta la pagina: lo leggono entrambi i pulsanti (fisso e nel footer) */
const leggiScuro = () => document.documentElement.dataset.tema !== "chiaro";
const iscriviTema = (f) => { addEventListener("lab:tema", f); return () => removeEventListener("lab:tema", f); };
function cambiaTema() {
  const next = leggiScuro() ? "chiaro" : "scuro";
  /* l'avviso parte insieme al cambio, dentro la dissolvenza: prima arrivava in anticipo e la cappella restava di notte */
  conTransizione(() => { document.documentElement.dataset.tema = next; window.dispatchEvent(new Event("lab:tema")); });
  try { localStorage.setItem("tema_lab", next); } catch (e) {}
}
/* sul desktop è fisso in basso a destra; sul telefono sta nel footer
   (fisso copriva la mascotte delle schede e i tag: vedi app.css) */
function ThemeToggle({ inFooter }) {
  const dark = useSyncExternalStore(iscriviTema, leggiScuro);
  const [n, setN] = useState(0);
  const toggle = () => { cambiaTema(); setN(n + 1); };
  const posizione = inFooter ? { width: 44, height: 44 } : { position: "fixed", right: 21, bottom: 21, zIndex: 60, width: 47, height: 47, boxShadow: "var(--lab-shadow)" };
  return (
    <button type="button" onClick={toggle} aria-label="Cambia tema chiaro/scuro" aria-pressed={!dark} className={inFooter ? "lab-tema-footer" : "lab-tema"}
      style={{ ...posizione, borderRadius: "50%", border: "1px solid var(--lab-line)", background: "var(--lab-surface)", color: dark ? "var(--lab-oro)" : "var(--lab-ink)", cursor: "pointer", display: "grid", placeItems: "center", transform: `rotate(${n * 180}deg)`, transition: `transform 610ms ${EASE}` }}>
      {dark ? <Sole /> : <Luna />}
    </button>
  );
}

function LimToggle() {
  const lim = useLim();
  return (
    <button type="button" className="lab-lim" aria-pressed={lim} title="Modalità LIM: caratteri grandi (tasto L)" onClick={() => setLim(!lim)}>LIM</button>
  );
}

/* "Dimentica": le orme restano solo su questo dispositivo e si cancellano con un tocco */
function Dimentica() {
  const orme = usePercorsoVisibile();
  const [fase, setFase] = useState(0); // 0 chiuso · 1 conferma · 2 fatto
  const annulla = useRef(null), fatto = useRef(null);
  useEffect(() => { if (fase === 1 && annulla.current) annulla.current.focus(); if (fase === 2 && fatto.current) fatto.current.focus(); }, [fase]);
  useEffect(() => { if (fase !== 2) return; const t = setTimeout(() => setFase(0), 2618); return () => clearTimeout(t); }, [fase]);
  if (orme.vuoto && fase !== 2) return null;
  const link = { background: "none", border: "none", padding: "0 2px", font: "inherit", color: "inherit", textDecoration: "underline", cursor: "pointer", minHeight: 34, whiteSpace: "nowrap" };
  return (
    <div className="lab-mio" role="status" aria-live="polite" style={{ gridColumn: "1 / -1", fontSize: 13.5, color: "var(--lab-muted)" }}>
      {fase === 2 ? <span ref={fatto} tabIndex={-1}>Fatto: nessuna traccia.</span> : (
        <>
          Il percorso resta su questo dispositivo{" "}
          {fase === 0
            ? <span style={{ whiteSpace: "nowrap" }}>· <button type="button" style={link} onClick={() => setFase(1)}>Dimentica</button></span>
            : <span style={{ whiteSpace: "nowrap" }}>· Sicuro? <button type="button" style={link} onClick={() => { dimenticaPercorso(); setFase(2); }}>Sì, dimentica</button> · <button ref={annulla} type="button" style={link} onClick={() => setFase(0)}>Annulla</button></span>}
        </>
      )}
    </div>
  );
}

/* la lapide di dedicazione, come sul portale di una chiesa: una riga per riga del pannello */
function Lapide({ testo, festa }) {
  const righe = String(testo || "").split(/\r?\n/).map((r) => r.trim()).filter(Boolean);
  if (!righe.length) return null;
  return (
    <div className={"lab-lapide" + (festa ? " lab-lapide--festa" : "")} role="note" aria-label="Lapide di dedicazione" style={{ gridColumn: "1 / -1", justifySelf: "center", textAlign: "center", padding: "13px 21px", borderTop: "1px solid color-mix(in srgb, var(--lab-oro) 35%, transparent)", borderBottom: "1px solid color-mix(in srgb, var(--lab-oro) 35%, transparent)", fontFamily: "var(--lab-font-inscription)", fontSize: 12.5, letterSpacing: ".2em", textTransform: "uppercase", fontWeight: 600, lineHeight: 1.9, color: "var(--lab-oro-text)" }}>
      <span aria-hidden="true" style={{ display: "block", fontSize: 11, letterSpacing: 0, lineHeight: 1.4, opacity: 0.85 }}>✦</span>
      {righe.map((r, i) => <span key={i} style={{ display: "block", textWrap: "balance" }}>{r}</span>)}
      {festa && <span style={{ display: "block", marginTop: 5, fontSize: 11.5, letterSpacing: ".18em", color: "var(--lab-oro)" }}>Oggi, festa del patrono</span>}
    </div>
  );
}

function Footer({ autore, iscrizione, festa }) {
  return (
    <footer className="lab-footer" style={{ maxWidth: 1140, margin: "0 auto", padding: "34px 21px 144px", borderTop: "1px solid var(--lab-line-soft)", color: "var(--lab-muted)", fontSize: 13.5, display: "grid", gridTemplateColumns: "minmax(0,1.618fr) auto minmax(0,1fr)", alignItems: "center", gap: 21 }}>
      {/* sotto i diritti, ben visibile anche sul telefono: l'informativa sulla privacy */}
      <span style={{ display: "flex", flexDirection: "column", gap: 5, minWidth: 0 }}>
        <span>© {new Date().getFullYear()} {autore}<span className="lab-diritti"> · Tutti i diritti riservati</span></span>
        <a href="privacy.html" style={{ color: "var(--lab-ink-soft)", textDecoration: "underline", textUnderlineOffset: 3 }}>Privacy e cookie</a>
      </span>
      <Amdg />
      <span className="lab-footer-link" style={{ justifySelf: "end", display: "flex", alignItems: "center", gap: 13 }}>
        {/* l'indice statico delle lezioni (pagine per Google, generate da seo/genera.py) */}
        <a href="lezioni/" style={{ whiteSpace: "nowrap", color: "var(--lab-muted)" }}>Indice delle lezioni</a>
        <a href="indice/" style={{ whiteSpace: "nowrap", color: "var(--lab-muted)" }}>Indice dei nomi</a>
        <a href="admin/" style={{ whiteSpace: "nowrap", color: "var(--lab-muted)" }}>Accesso docente</a>
        {/* la via breve per caricare le lezioni: discreta, ma c'è */}
        <a href="admin/importa.html" className="lab-importa" title="Importazione rapida delle lezioni" style={{ whiteSpace: "nowrap" }}>Importa</a>
        <ThemeToggle inFooter />
      </span>
      <Lapide testo={iscrizione} festa={festa} />
      <Dimentica />
    </footer>
  );
}

/* ---------- navigazione (indirizzi #anno/1/uda/…, come prima) ----------
   Dove il browser lo sa fare (View Transitions) l'immagine della scheda toccata
   diventa l'immagine in testa alla pagina, e tornando indietro rientra al suo posto. */
let schedaToccata = null;
if (!passo()) segnaPasso();
addEventListener("click", (e) => {
  if (e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;   /* si apre altrove: qui non si va da nessuna parte */
  const a = e.target.closest && e.target.closest("a[href^='#']"); if (!a) return;
  const v = a.closest("[data-vt]") || a; schedaToccata = v.dataset && v.dataset.vt ? v.dataset.vt : null;
}, true);
/* tornando indietro Chrome rimette da sé lo scorrimento, ma la pagina è cambiata e sbaglia punto: per pochi fotogrammi lo si tiene fermo */
const tieni = (y) => { let n = 8; const f = () => { if (Math.abs(scrollY - y) > 1) vaiA(y); if (--n) requestAnimationFrame(f); }; requestAnimationFrame(f); };
/* sul foglio la pagina è fatta in un altro modo, e chiusa la stampa il browser può trovarsi più su o più giù: si torna dove si era */
let primaDellaStampa = 0; addEventListener("beforeprint", () => { primaDellaStampa = scrollY; }); addEventListener("afterprint", () => tieni(primaDellaStampa));
const nomina = (el) => { if (el) el.style.viewTransitionName = "immagine"; return el; };
const imgScheda = (k) => { if (!k) return null; const v = document.querySelector(`[data-vt="${CSS.escape(k)}"]`); const i = v && (v.querySelector("img") || (v.closest(".domanda") && v.closest(".domanda").querySelector("img")) || (v.closest(".prog") && v.closest(".prog").querySelector(".prog-img .su"))); if (!i) return null; const r = i.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight ? i : null; };
const imgTesta = () => { const i = document.querySelector("main [data-hero]"); if (!i) return null; const r = i.getBoundingClientRect(); return r.bottom > 40 ? i.closest(".arte") || i : null; };
/* una ricerca è anche un indirizzo da condividere: www.labirc.it/?q=galileo */
const parolaCercata = () => { try { return new URLSearchParams(location.search).get("q") || ""; } catch (e) { return ""; } };
let ultimaRicerca = location.search;
const scriviRicerca = (v) => {
  try {
    const u = new URL(location.href);
    if (v.length > 1) u.searchParams.set("q", v); else u.searchParams.delete("q");
    if (u.href !== location.href) history.replaceState(history.state, "", u.href);
    ultimaRicerca = location.search;
  } catch (e) { /* niente */ }
};
function useHash(setQ) {
  const leggi = () => location.hash.replace(/^#/, "");
  const [h, setH] = useState(leggi);
  useEffect(() => {
    let ultimaScheda = null; const posizioni = {}; let prima = leggi(), vista = prima, parola = null, ero = passo();
    const f = () => {
      const dopo = leggi(), p = parola; parola = null;
      if (dopo === vista) { if (p !== null) setQ(p); return; }
      const nuova = !passo(); if (nuova) segnaPasso();   /* senza numero: è una pagina nuova, non un ritorno */
      const qui = passo(), prec = ero; vista = dopo; ero = qui;
      if (p === null) scriviRicerca("");   /* chi segue un collegamento esce dalla ricerca */
      const cambia = () => { setH(dopo); setQ(p || ""); };
      const k = nuova ? schedaToccata : null; schedaToccata = null;
      const risale = !k && (!!p || (prima.startsWith(dopo) && dopo.length < prima.length));   /* si torna alla pagina che contiene questa: l'immagine rientra nella sua scheda */
      posizioni[prec] = scrollY; const y = nuova ? 0 : posizioni[qui] || 0;
      if (!document.startViewTransition || movimentoRidotto() || document.hidden) { cambia(); if (y) tieni(y); if (k) ultimaScheda = k; prima = dopo; return; }
      const vecchia = nomina(k ? imgScheda(k) : risale ? imgTesta() : null); let arriva = null;
      const t = document.startViewTransition(() => {
        flushSync(cambia); if (vecchia) vecchia.style.viewTransitionName = "";
        if (y) { vaiA(y); tieni(y); }
        if (vecchia) arriva = nomina(k ? imgTesta() : imgScheda(ultimaScheda));
        if (k) ultimaScheda = k; prima = dopo;
      });
      t.finished.finally(() => { if (arriva) arriva.style.viewTransitionName = ""; });
    };
    /* tornando indietro da un risultato cambiano insieme la pagina e «?q=»: in quel caso il browser non manda «hashchange» */
    const storia = () => {
      if (location.search === ultimaRicerca) return;
      ultimaRicerca = location.search;
      if (leggi() === vista && document.body.classList.contains("viewing")) return;   /* si è solo chiuso il visore */
      parola = parolaCercata(); f();
    };
    /* un collegamento alla pagina che sta già sotto la ricerca non cambia indirizzo: si chiude la ricerca e basta */
    const tocco = (e) => {
      if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      const a = e.target.closest && e.target.closest("a[href^='#']"); if (a && a.hash === location.hash) setQ("");
    };
    addEventListener("hashchange", f); addEventListener("popstate", storia); addEventListener("click", tocco);
    return () => { removeEventListener("hashchange", f); removeEventListener("popstate", storia); removeEventListener("click", tocco); };
  }, []);
  return h;
}

function dec(s) { try { return decodeURIComponent(s); } catch (e) { return s; } }

/* un collegamento con i vecchi titoli (già dato alle classi) porta alla pagina di oggi, senza passare da «Pagina non trovata» */
function viaDiOggi(D, h) {
  const p = h.split("/"); if (!D || p[0] !== "anno" || !annoMeta(p[1]) || p[2] !== "uda" || !p[3]) return h;
  const u = dec(p[3]), l = p[4] === "lezione" && p[5] ? dec(p[5]) : "", [u1, l1] = risolviIndirizzo(D, p[1], u, l);
  return u1 === u && l1 === l ? h : (l1 ? hrefLezione(p[1], u1, l1) + (p[6] === "leggi" ? "/leggi" : "") : hrefUda(p[1], u1)).replace(/^#/, "");
}

/* parametri per l'artefatto: in=visore (una sola testata), lim=1 (caratteri grandi) */
function conParam(href, k, v) {
  const [base, frag] = String(href).split("#");
  return base + (base.includes("?") ? "&" : "?") + k + "=" + v + (frag !== undefined ? "#" + frag : "");
}

function Carico() {
  const [vedi, setVedi] = useState(false);
  useEffect(() => { const t = setTimeout(() => setVedi(true), 233); return () => clearTimeout(t); }, []);
  return (
    <div className="lab-carico" style={{ minHeight: "100vh", display: "grid", placeItems: "center" }}>
      {vedi && (
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 8, animation: "labFade 377ms ease both" }}>
          <span aria-hidden="true" style={{ fontSize: 21, color: "var(--lab-oro)", animation: "labBreath 3.2s ease-in-out infinite" }}>✦</span>
          <span style={{ fontSize: 14, color: "var(--lab-ink-soft)" }}>Carico…</span>
        </div>
      )}
    </div>
  );
}

function App() {
  const [D, setD] = useState(null);
  const [q, setQ] = useState(parolaCercata);
  const [visore, setVisore] = useState(null);
  useEffect(() => {
    const t = setTimeout(() => scriviRicerca(q.trim()), q.trim() ? 400 : 0);   /* casella svuotata: indirizzo pulito subito */
    return () => clearTimeout(t);
  }, [q]);
  const hashScritto = useHash(setQ), hash = useMemo(() => viaDiOggi(D, hashScritto), [D, hashScritto]);
  const lim = useLim();
  const yRef = useRef(null);
  const openerRef = useRef(null);

  useEffect(() => {
    /* le immagini sono un di più: dopo quattro secondi si parte lo stesso, e quando arrivano la pagina si aggiorna */
    const immagini = caricaImmagini(() => setD((d) => (d ? { ...d } : d)));
    Promise.all([caricaDati(), Promise.race([immagini, new Promise((r) => setTimeout(r, 4000))])]).then(([d]) => {
      setD(d);
      const md = document.querySelector('meta[name="description"]');
      if (md && d.SITE.intro) md.setAttribute("content", d.SITE.intro);
    });
  }, []);

  /* tasto L = modalità LIM (non mentre si scrive o col visore aperto) */
  useEffect(() => {
    const f = (e) => {
      if (e.key !== "l" && e.key !== "L") return;
      if (e.ctrlKey || e.metaKey || e.altKey || document.body.classList.contains("viewing")) return;
      const t = e.target, tag = (t && t.tagName ? t.tagName : "").toLowerCase();
      if (tag === "input" || tag === "textarea" || tag === "select" || (t && t.isContentEditable)) return;
      setLim(!leggiLim());
    };
    addEventListener("keydown", f);
    return () => removeEventListener("keydown", f);
  }, []);

  /* cambio pagina: si riparte dall'alto; dalla seconda pagina in poi l'entrata è breve */
  const primo = useRef(true);
  const [primaVista, setPrimaVista] = useState(true);
  useLayoutEffect(() => {
    if (primo.current) { primo.current = false; return; }
    vaiA(0);
    setPrimaVista(false);
  }, [hash]);

  /* entrando nella ricerca si va in cima ai risultati; chi svuota la casella torna al punto in cui si era messo a cercare */
  const partenza = useRef(null), puntoPrima = useRef(0);
  const scriveNellaCasella = (v) => {
    const era = q.trim().length > 1, sara = v.trim().length > 1;
    if (sara && !era) partenza.current = { h: location.hash, y: scrollY };
    if (era && !sara) puntoPrima.current = partenza.current && partenza.current.h === location.hash ? partenza.current.y : 0;
    setQ(v);
  };
  const cercaAttiva = q.trim().length > 1;
  const eraAttiva = useRef(false);
  useLayoutEffect(() => {
    const y = puntoPrima.current; puntoPrima.current = 0;
    if (cercaAttiva && !eraAttiva.current) vaiA(0); else if (!cercaAttiva && y) { vaiA(y); tieni(y); }
    eraAttiva.current = cercaAttiva;
  }, [cercaAttiva]);

  /* visore: una voce nella cronologia, così il tasto "indietro" lo chiude;
     al ritorno si torna nello stesso punto, con il focus sul pulsante usato */
  const apri = (href, item, color) => {
    if (!href || href === "#") return;
    yRef.current = scrollY;
    openerRef.current = document.activeElement;
    let src = conParam(href, "in", "visore");
    if (leggiLim()) src = conParam(src, "lim", "1");
    setVisore({ href: src, item: item || null, color });
    history.pushState({ visore: true }, "");
  };
  const chiudendo = useRef(false);
  const [uscendo, setUscendo] = useState(false);
  const chiudi = () => {
    if (chiudendo.current) return;
    chiudendo.current = true;
    const via = () => { if (history.state && history.state.visore) history.back(); else setVisore(null); };
    if (movimentoRidotto()) via(); else { setUscendo(true); setTimeout(via, 233); }   /* soglia d'uscita */
  };
  useEffect(() => {
    const f = () => setVisore(null);
    addEventListener("popstate", f);
    return () => removeEventListener("popstate", f);
  }, []);
  useEffect(() => {
    document.body.classList.toggle("viewing", !!visore);
    /* la pagina sotto il visore resta nel DOM (nessuna ri-animazione al ritorno) ma è inerte */
    const app = document.querySelector(".lab-app"); if (app) app.inert = !!visore;
    if (!visore) { chiudendo.current = false; setUscendo(false); }
    if (!visore && yRef.current != null) {
      const y = yRef.current, chi = openerRef.current;
      yRef.current = null;
      requestAnimationFrame(() => {
        vaiA(y);
        /* la scheda appena usata deve essere in vista (non sotto la testata): lì arriva il sigillo */
        const fig = chi && chi.closest ? chi.closest(".lab-fig") : null;
        if (fig) {
          const r = fig.getBoundingClientRect();
          const hdr = document.querySelector(".lab-app header");
          const hb = hdr ? hdr.getBoundingClientRect().bottom : 68;
          if (r.top < hb + 21) vaiA(scrollY + r.top - hb - 21);
        }
        if (chi && chi.focus && document.contains(chi)) { try { chi.focus({ preventScroll: true }); } catch (e) { chi.focus(); } }
        window.dispatchEvent(new Event("lab:visore-chiuso"));
      });
    }
  }, [visore]);

  const home = () => { if (location.hash) { location.hash = ""; return; } setQ(""); window.scrollTo({ top: 0, behavior: movimentoRidotto() ? "auto" : "smooth" }); };
  useEffect(() => {
    addEventListener("lab:home", home);
    return () => removeEventListener("lab:home", home);
  });
  const vaiAnno = (y) => { setQ(""); location.hash = "anno/" + y; };

  const cercaQ = q.trim();
  const parti = hash.split("/");
  const annoRotta = parti[0] === "anno" && annoMeta(parti[1]) ? parti[1] : null;
  /* l'archivio delle verifiche: #verifiche e #verifiche/anno/<n> */
  const verificheRotta = parti[0] === "verifiche";
  const annoVerifiche = verificheRotta && parti[1] === "anno" && annoMeta(parti[2]) ? parti[2] : null;
  /* lo Speciale Natale: #natale/<n>. Senza il numero, o se la lezione non è ancora caricata, si va in home */
  const diNatale = D && parti[0] === "natale" ? D.NATALE.find((l) => l.anno === parti[1]) : null;

  /* link con i vecchi titoli (già condivisi): la pagina è già quella di oggi, e anche l'indirizzo passa in silenzio al titolo nuovo */
  useEffect(() => { if (hash !== hashScritto) location.replace("#" + hash); }, [hash, hashScritto]);

  /* titolo della scheda del browser: dove sono */
  useEffect(() => {
    if (!D) return;
    const sito = D.SITE.titolo || "Lab IRC";
    let t = sito + " · Religione Cattolica";
    if (cercaQ.length > 1) t = `Ricerca: ${cercaQ} · ${sito}`;
    else if (annoRotta) {
      const m = annoMeta(annoRotta);
      if (parti[2] === "uda" && parti[3]) {
        const uda = dec(parti[3]), lez = parti[4] === "lezione" && parti[5] ? dec(parti[5]) : "";
        const udaOk = D.UDA.some((x) => String(x.anno) === String(annoRotta) && normT(x.titolo) === normT(uda)) || itemsInUda(D, annoRotta, uda).length > 0 || D.LEZ.some((x) => String(x.anno) === String(annoRotta) && normT(x.uda) === normT(uda));
        const lezOk = !lez || (udaOk && (D.LEZ.some((x) => String(x.anno) === String(annoRotta) && normT(x.uda) === normT(uda) && normT(x.titolo) === normT(lez)) || itemsInLezione(D, annoRotta, uda, lez).length > 0));
        t = udaOk && lezOk ? `${pulito(lez || uda)} · Anno ${m.rom} · ${sito}` : `Pagina non trovata · ${sito}`;
      } else t = `${m.nome} · ${sito}`;
    } else if (diNatale) t = `${diNatale.titolo} · Speciale Natale · ${sito}`;
    else if (MUSEO && parti[0] === "museo") t = "Il museo del Lab · " + sito;
    else if (hash === "strumenti") t = "Strumenti · " + sito;
    else if (hash === "video") t = "Video · " + sito;
    else if (annoVerifiche) t = `Verifiche · Anno ${annoMeta(annoVerifiche).rom} · ${sito}`;
    else if (verificheRotta) t = "Verifiche · " + sito;
    document.title = t;
  }, [D, hash, cercaQ]);

  if (!D) return <Carico />;

  let pagina, rotta = "";
  const leggo = annoRotta && parti[2] === "uda" && parti[3] && parti[4] === "lezione" && parti[5] && parti[6] === "leggi" && approfondimento(parti[1], dec(parti[3]), dec(parti[5]));
  if (cercaQ.length > 1) { pagina = <RicercaPage D={D} q={cercaQ} apri={apri} setQ={setQ} />; rotta = "ricerca"; }
  else if (annoRotta) {
    if (parti[2] === "uda" && parti[3]) {
      pagina = leggo ? <LeggiPage key={hash} D={D} n={parti[1]} uda={dec(parti[3])} lezione={dec(parti[5])} />
        : parti[4] === "lezione" && parti[5]
        ? <LezionePage key={hash} D={D} n={parti[1]} uda={dec(parti[3])} lezione={dec(parti[5])} apri={apri} />
        : <UdaPage key={hash} D={D} n={parti[1]} uda={dec(parti[3])} apri={apri} />;
    } else pagina = <AnnoPage key={hash} D={D} n={parti[1]} apri={apri} />;
    rotta = "anno";
  } else if (diNatale) { pagina = <NatalePage key={hash} D={D} n={diNatale.anno} apri={apri} />; rotta = "natale"; }
  else if (hash === "strumenti" || hash === "video") { pagina = <ListaPage key={hash} D={D} tipo={hash} apri={apri} />; rotta = hash; }
  else if (MUSEO && parti[0] === "museo") { pagina = <MuseoPage key={"museo" + opere().length} />; rotta = "museo"; }
  else if (annoVerifiche) { pagina = <VerificheAnnoPage key={hash} D={D} n={annoVerifiche} />; rotta = "verifiche"; }
  else if (verificheRotta) { pagina = <VerifichePage key={hash} D={D} />; rotta = "verifiche"; }   /* anche un indirizzo sbagliato (#verifiche/anno/9) porta all'archivio */
  else { pagina = <HomePage D={D} onYear={vaiAnno} />; rotta = "home"; }

  const nS = D.ITEMS.some((it) => it.kind === "strumento");
  const nV = D.ITEMS.some((it) => it.kind === "video");

  return (
    <PrimaVista.Provider value={primaVista}>
      <Visione />
      <div className="lab-app" style={{ position: "relative", zIndex: 1, minHeight: "100vh" }}>
        <Header titolo={D.SITE.titolo} onHome={home} q={q} setQ={scriveNellaCasella} anno={rotta === "anno" ? annoRotta : rotta === "natale" ? diNatale.anno : rotta === "verifiche" ? annoVerifiche : null} rotta={rotta} conStrumenti={nS} conVideo={nV} />
        <main>{pagina}</main>
        <Footer autore={D.SITE.autore || ""} iscrizione={D.SITE.iscrizione || D.SITE.dedica} festa={!!String(D.SITE.patrono || "").trim() && festaOggi(D.SITE.patrono_festa)} />
      </div>
      <LimToggle />
      <ThemeToggle />
      <AmdgEgg />
      {visore && <Visore href={visore.href} item={visore.item} color={visore.color} onChiudi={chiudi} uscendo={uscendo} />}
    </PrimaVista.Provider>
  );
}

createRoot(document.getElementById("root")).render(<App />);
