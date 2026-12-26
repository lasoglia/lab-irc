/* =====================================================================
   Le immagini delle pagine: la vetrata dell'anno, l'oggetto 3D dell'unità
   (si gira col dito), l'opera della lezione. E le schede illustrate.
   ===================================================================== */
import React, { useState, useEffect, useRef } from "react";
import { resolvePath, titoloPulito, hrefUda, hrefLezione } from "./dati.js";
import { immagineUnita, copertinaLezione, oggettoUnita, scheda, urlOpera, licenza, opereLezione, camera, inquadra, smaltoLezione } from "./immagini.js";
import { guarda, scena3d } from "./opere.jsx";
import { cePuoWebgl } from "./luce.js";
import { Smalto, Gemme } from "./miniata.jsx";

const pulito = (t) => titoloPulito(t).titolo;
const fermo = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const conMouse = () => matchMedia("(hover: hover) and (pointer: fine)").matches;

/* la luce si accende quando l'immagine entra nello schermo (una volta sola). Quelle più in basso, dopo due secondi e mezzo, sono già accese: senza animazione, tanto non si vedono */
export function Accesa({ as: T = "span", className = "", ritardo = 0, children, ...r }) {
  const ref = useRef(null); const [on, setOn] = useState(false);
  useEffect(() => {
    if (fermo() || !("IntersectionObserver" in window)) { setOn(true); return; }
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { setOn((x) => x || true); io.disconnect(); } }, { threshold: .18 });
    io.observe(ref.current); const t = setTimeout(() => setOn((x) => x || "ferma"), 2618); return () => { io.disconnect(); clearTimeout(t); };
  }, []);
  return <T ref={ref} className={"accesa " + (on ? "accesa--si " : "") + (on === "ferma" ? "accesa--ferma " : "") + className} style={{ "--rit": ritardo + "ms" }} {...r}>{children}</T>;
}

/* ---------- la vetrata dell'anno: una sola, con un raggio di luce accanto (senza ripetere il disegno) ---------- */
export function ArteVetrata({ n }) {
  const src = resolvePath(`assets/vetrate/anno-${n}.webp`);
  return <div className="arte arte--vetrata" aria-hidden="true"><div className="arte-raggio" /><div className="arte-ogiva"><img data-hero src={src} alt="" /></div></div>;
}

/* le pagine senza anno: il rosone */
export const ArteRosone = () => <div className="arte arte--rosone" aria-hidden="true"><img src={resolvePath("assets/vetrate/rosone.webp")} alt="" /></div>;

/* ---------- l'oggetto dell'unità ---------- */
export function ArteOggetto({ n, uda }) {
  const id = oggettoUnita(n, uda), im = immagineUnita(n, uda, true); const el = useRef(null), m = useRef(null), partito = useRef(false);
  const [st, setSt] = useState("ferma"), [nic, setNic] = useState(false);
  const accendi = () => {
    if (partito.current || !id || !el.current) return; partito.current = true; setSt("carico");   /* una scena sola, anche se il clic arriva prima del timer */
    const cam = camera(id); if (!cam) { setSt("no"); return; }
    /* si torna all'immagine ferma: «no» se il 3D non va, «ferma» se il dispositivo si è ripreso la memoria grafica (si può riaccendere) */
    let mia = true; const torna = (s) => { if (!mia) return; mia = false; partito.current = false; const x = m.current; m.current = null; x && x.spegni(); setSt(s); };
    scena3d().then((S) => {
      if (!el.current) return; m.current = S.oggetto(el.current, { url: resolvePath(`assets/oggetti/${id}.glb`), stanza: resolvePath(`assets/oggetti/riflessi-${n}.webp`), cam, anno: +n, onPronto: (e) => (e ? torna("no") : setSt("viva")), onPerso: () => torna("ferma") }); if (!m.current) torna("no");
    }).catch(() => torna("no"));
  };
  useEffect(() => {
    /* col mouse parte da solo quando la pagina è ferma; sul telefono si accende al tocco (dati e batteria) */
    if (!id || !conMouse() || fermo() || !cePuoWebgl() || (navigator.connection && navigator.connection.saveData)) return;
    const t = setTimeout(accendi, 987); return () => clearTimeout(t);
  }, [id]);
  useEffect(() => {
    /* senza container query (Safari prima del 16) la misura del riquadro, che nel CSS è max(100cqw,150cqh), la fa lo script */
    const e = el.current; if (!e || (window.CSS && CSS.supports && CSS.supports("width", "1cqw"))) return;
    const f = () => { const p = e.parentElement, w = Math.max(p.clientWidth, p.clientHeight * 1.5); e.style.width = w + "px"; e.style.height = w / 1.5 + "px"; };
    f(); addEventListener("resize", f); return () => removeEventListener("resize", f);
  }, [id]);
  useEffect(() => () => { m.current && m.current.spegni(); m.current = null; }, []);
  if (!id) return <ArteVetrata n={n} />;
  return (
    <div className={"arte arte--oggetto arte--" + st}>
      <div className="arte-riquadro" ref={el} tabIndex={st === "viva" ? 0 : undefined} role={st === "viva" ? "application" : undefined} aria-roledescription={st === "viva" ? "oggetto in 3D" : undefined} aria-label={st === "viva" ? `${pulito(uda)}: gira l'oggetto con le frecce sinistra e destra` : undefined}>
        <img className="arte-nicchia" src={st === "ferma" ? undefined : resolvePath(`assets/oggetti/${id}-n.webp`)} alt="" aria-hidden="true" onLoad={() => setNic(true)} />
        <img data-hero className={"arte-posa" + (st === "viva" && nic ? " arte-posa--via" : "")} src={im.src} alt="" />
      </div>
      <span className="arte-fuoco" aria-hidden="true" />
      {st !== "no" && cePuoWebgl() && <button type="button" className="arte-gira" onClick={st === "ferma" ? accendi : () => m.current && m.current.ruota(.16)}><svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M3 12c0-2.2 4-4 9-4s9 1.8 9 4-4 4-9 4M9 13l3 3-3 3" /></svg><span className="arte-gira-t">{st === "carico" ? "Un momento…" : st === "viva" ? "Trascina per girarlo" : "Gira l'oggetto in 3D"}</span></button>}
    </div>
  );
}

/* ---------- l'opera (o l'oggetto) della lezione ---------- */
export function ArteLezione({ n, uda, lezione }) {
  const c = copertinaLezione(n, uda, lezione); const id = opereLezione(n, uda, lezione).map((o) => o.id);
  if (!c.opera) return <div className="arte arte--opera"><div className="arte-riquadro"><img data-hero src={c.src} alt="" /></div></div>;
  return (
    <div className="arte arte--opera">
      <div className="arte-riquadro"><img data-hero src={urlOpera(c.opera.id)} alt={c.opera.alt || c.opera.t} ref={inquadra(c.p)} /></div>
      <button type="button" className="arte-gira" onClick={() => guarda(c.opera.id, id)} title={`${c.opera.t} · ${c.opera.a} · ${licenza(c.opera.lic)}`}><svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5" /><path d="M20 20l-4.2-4.2M11 8.4v5.2M8.4 11h5.2" /></svg><span className="arte-cred">{c.opera.t}</span></button>
    </div>
  );
}

const Tag = ({ children }) => <span className="lab-tag">{children}</span>;
const Filo = ({ a, t }) => <span className="filo" aria-hidden="true" style={{ "--f": t ? a / t : 0 }} />;
const conto = (a, t) => (a >= t ? (t === 1 ? "aperto ✓" : "tutti aperti ✓") : `${a} di ${t} aperti`);

/* scheda di un'unità: l'oggetto, il numero, le prime lezioni */
export function UnitaCard({ n, uda, titolo, desc, lezioni, tot, aperti, tag, i, pos, color, anteprima, stretto }) {
  const im = immagineUnita(n, uda), vuota = !tot, sagoma = stretto && im.sagoma;   /* sul telefono l'oggetto sta da solo, senza la nicchia: come nell'elenco della home */
  return (
    <Accesa as="a" href={hrefUda(n, uda)} ritardo={Math.min(i, 5) * 89} className={"u-card lab-fig" + (vuota ? " u-card--vuota" : "")} data-vt={"u|" + n + "|" + uda}>
      <span className={"u-img" + (sagoma ? " u-img--s" : "")} style={{ "--c": color }}><img src={sagoma || im.src} alt="" loading={i < 3 ? "eager" : "lazy"} decoding="async" onError={sagoma ? (e) => { const x = e.currentTarget; if (x.src.indexOf(im.src) < 0) { x.parentElement.className = "u-img"; x.src = im.src; } } : undefined} style={{ objectPosition: `50% ${im.y}%` }} /><Filo a={aperti} t={tot} /></span>
      <span className="u-testo" style={{ "--c": color }}>
        {tag && <Tag>{tag}</Tag>}
        <span className="u-eb">{pos ? `Unità ${pos}` : "Per cominciare"}{lezioni ? ` · ${lezioni} ${lezioni === 1 ? "lezione" : "lezioni"}` : ""}</span>
        <h3>{pulito(titolo)}</h3>
        {(desc || anteprima) && <span className={"u-desc" + (desc ? " u-desc--intera" : "")}>{desc || anteprima}</span>}
        <span className="u-piede">{vuota ? "In preparazione" : <span>Entra <span aria-hidden="true">→</span></span>}{aperti > 0 && <em className="lab-mio">{conto(aperti, tot)}</em>}</span>
      </span>
    </Accesa>
  );
}

/* riga di una lezione nel percorso dell'unità: la linea d'oro unisce le tappe */
export function LezioneRiga({ n, uda, l, i, tot, aperti, tag, color, stretto }) {
  const c = copertinaLezione(n, uda, l.titolo), tessera = stretto && c.tipo === "oggetto",   /* una lezione senza la sua copertina: sul telefono l'oggetto dell'unità sta già in testa, qui c'è lo smalto della lezione */
     s = scheda(n, uda, l.titolo), fatta = tot > 0 && aperti >= tot;
  return (
    <li className={"tappa" + (fatta ? " tappa--fatta" : aperti ? " tappa--corso" : "")} style={{ "--c": color }}>
      <span className={"tappa-n" + (stretto ? "" : " tappa-n--smalto")} aria-hidden="true">{!stretto && <Smalto id={smaltoLezione(n, uda, l.titolo)} n={n} />}<i>{fatta ? "✓" : i + 1}</i></span>
      <Accesa as="a" href={hrefLezione(n, uda, l.titolo)} ritardo={Math.min(i, 3) * 55} className="tappa-card lab-fig" data-vt={"l|" + n + "|" + l.titolo}>
        {tessera ? <span className="tappa-img tappa-img--smalto" aria-hidden="true"><Smalto id={smaltoLezione(n, uda, l.titolo)} n={n} /></span> : <span className="tappa-img"><img src={c.src} alt="" loading={i < 2 ? "eager" : "lazy"} decoding="async" ref={c.tipo === "opera" ? inquadra(c.q || [50, 38]) : undefined} /></span>}
        {stretto && !tessera && <Smalto id={smaltoLezione(n, uda, l.titolo)} n={n} className="tappa-gemma" />}
        <span className="tappa-testo">
          {tag && <Tag>{tag}</Tag>}
          <h3><span className="lab-sr">Lezione {i + 1}. </span>{pulito(l.titolo)}</h3>
          {(l.descrizione || (s && s.s)) && <span className={"u-desc" + (l.descrizione ? " u-desc--intera" : "")}>{l.descrizione || s.s}</span>}
          <span className="u-piede">{tot ? <span>{s ? <><span className="u-cosa">Lezione interattiva e fascicolo · </span>{s.m} min di lettura</> : "Lezione interattiva"}</span> : "In preparazione"}{aperti > 0 && <em className="lab-mio">{conto(aperti, tot)}</em>}</span>
          {!stretto && s && s.c.length > 1 && <Gemme sch={s} n={n} uda={uda} lezione={l.titolo} />}
        </span>
      </Accesa>
    </li>
  );
}
