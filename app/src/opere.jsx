/* =====================================================================
   Le opere: la striscia nella lezione, la visione da vicino (zoom), il museo.
   Ogni immagine porta sempre titolo, autore e licenza.
   ===================================================================== */
import React, { useState, useEffect, useLayoutEffect, useRef, useMemo } from "react";
import { createPortal } from "react-dom";
import { resolvePath, hrefLezione, titoloPulito, annoMeta, ANNI, norm } from "./dati.js";
import { opere, opera, opereLezione, urlOpera, licenza } from "./immagini.js";
import { useMedia } from "./nave.jsx";

const pulito = (t) => titoloPulito(t).titolo;
const Sole = { "aria-hidden": "true" };

/* ---------- da vicino: si ingrandisce con la rotella, due dita, doppio tocco o i pulsanti ---------- */
let apriVisione = null;
export const guarda = (id, lista) => apriVisione && apriVisione(id, lista);
const voceNostra = () => !!(history.state && history.state.opera);
/* chi ha aperto l'opera: Safari non dà il fuoco ai pulsanti toccati, quindi si parte dal tocco */
const chiApre = () => { const e = window.event, t = e && e.target; return (t && t.closest && t.closest("button, a, [tabindex]")) || document.activeElement; };
export function Visione() {
  const [st, setSt] = useState(null);
  const chiudendo = useRef(0);
  useEffect(() => {
    /* una voce sola nella cronologia, come il visore delle lezioni: «indietro» chiude l'opera e si resta nella pagina */
    apriVisione = (id, lista) => {
      if (!opera(id)) return; clearTimeout(chiudendo.current); chiudendo.current = 0;
      if (!voceNostra()) try { history.pushState({ opera: true }, ""); } catch (e) { /* troppe voci di fila: si apre lo stesso */ }
      setSt({ id, lista: lista && lista.length ? lista : [id], da: chiApre() });
    };
    const via = () => setSt(null); addEventListener("popstate", via); addEventListener("hashchange", via);
    return () => { apriVisione = null; removeEventListener("popstate", via); removeEventListener("hashchange", via); };
  }, []);
  if (!st) return null;
  /* una volta sola: due Esc di fila non devono cambiare pagina (e se «indietro» non risponde, si chiude lo stesso) */
  const chiudi = () => { if (chiudendo.current) return; if (voceNostra()) { chiudendo.current = setTimeout(() => setSt(null), 610); history.back(); } else setSt(null); };
  return createPortal(<Vicino o={opera(st.id)} lista={st.lista} da={st.da} vai={(id) => setSt((s) => s && { ...s, id })} chiudi={chiudi} />, document.body);
}
function Vicino({ o, lista, da, vai, chiudi }) {
  const [z, setZ] = useState({ s: 1, x: 0, y: 0 });
  const radice = useRef(null), testo = useRef(null), box = useRef(null), dita = useRef(new Map()), prec = useRef(null), esci = useRef(null), mosso = useRef(false);
  const i = lista.indexOf(o.id), succ = lista[(i + 1) % lista.length], pre = lista[(i - 1 + lista.length) % lista.length];
  const limiti = (v) => { const r = box.current.getBoundingClientRect(), m = (v.s - 1) / 2; return { s: v.s, x: Math.max(-r.width * m, Math.min(r.width * m, v.x)), y: Math.max(-r.height * m, Math.min(r.height * m, v.y)) }; };
  const zoom = (f, cx, cy) => setZ((v) => { const r = box.current.getBoundingClientRect(), s = Math.max(1, Math.min(6, v.s * f)), k = s / v.s, px = (cx == null ? 0 : cx - r.left - r.width / 2), py = (cy == null ? 0 : cy - r.top - r.height / 2); return s === 1 ? { s: 1, x: 0, y: 0 } : limiti({ s, x: px - (px - v.x) * k, y: py - (py - v.y) * k }); });
  /* un'altra opera: si riparte intera, e il fuoco resta sul pulsante premuto */
  useLayoutEffect(() => { setZ({ s: 1, x: 0, y: 0 }); testo.current.scrollTop = 0; }, [o.id]);
  /* i tasti sono ascoltati una volta sola: qui trovano sempre l'opera di adesso */
  const tasti = useRef(null);
  tasti.current = (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return; const molte = lista.length > 1;
    if (e.key === "Escape") chiudi(); else if (e.key === "ArrowRight" && molte) vai(succ); else if (e.key === "ArrowLeft" && molte) vai(pre); else if (e.key === "+") zoom(1.5); else if (e.key === "-") zoom(1 / 1.5);
    else if (e.key === "Tab") { /* Tab gira qui dentro, anche dove manca inert */
      const f = [...radice.current.querySelectorAll("a[href], button")], a = document.activeElement, primo = f[0], ultimo = f[f.length - 1];
      if (!radice.current.contains(a) || a === (e.shiftKey ? primo : ultimo)) { e.preventDefault(); (e.shiftKey ? ultimo : primo).focus(); }
    }
  };
  useLayoutEffect(() => {
    /* la pagina sotto è ferma e inerte (LIM e tema compresi); il blocco sta su <html>, perché sul body non arriva alla finestra */
    const h = document.documentElement, dove = location.hash, y = scrollY, sotto = [...document.body.children].filter((x) => x !== radice.current && !x.inert);
    sotto.forEach((x) => { x.inert = true; }); h.style.overflow = "hidden"; esci.current.focus({ preventScroll: true });
    const k = (e) => tasti.current(e); addEventListener("keydown", k);
    const w = (e) => { e.preventDefault(); zoom(Math.exp(-e.deltaY * .0016), e.clientX, e.clientY); }; const b = box.current; b.addEventListener("wheel", w, { passive: false });
    return () => {
      removeEventListener("keydown", k); b.removeEventListener("wheel", w); sotto.forEach((x) => { x.inert = false; }); h.style.overflow = "";
      if (location.hash !== dove) return;   /* si è passati a un'altra pagina */
      if (Math.abs(scrollY - y) > 1) { h.style.scrollBehavior = "auto"; scrollTo(0, y); h.style.scrollBehavior = ""; }
      if (da && document.contains(da)) da.focus({ preventScroll: true });
    };
  }, []);
  /* il collegamento alla lezione prende il posto della voce dell'opera: tornando indietro si è subito nella pagina di prima */
  const segui = (e) => { if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || !voceNostra()) return; e.preventDefault(); const a = e.currentTarget; if (a.hash === location.hash) chiudi(); else location.replace(a.href); };
  const giu = (e) => { e.currentTarget.setPointerCapture(e.pointerId); dita.current.set(e.pointerId, [e.clientX, e.clientY]); mosso.current = false; prec.current = null; };
  const muovi = (e) => {
    if (!dita.current.has(e.pointerId)) return; const a = dita.current.get(e.pointerId); dita.current.set(e.pointerId, [e.clientX, e.clientY]); const p = [...dita.current.values()];
    if (p.length === 1) { const dx = e.clientX - a[0], dy = e.clientY - a[1]; if (Math.abs(dx) + Math.abs(dy) > 1) mosso.current = true; setZ((v) => limiti({ ...v, x: v.x + dx, y: v.y + dy })); }
    else { const d = Math.hypot(p[0][0] - p[1][0], p[0][1] - p[1][1]); if (prec.current) zoom(d / prec.current, (p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2); prec.current = d; }
  };
  const su = (e) => { dita.current.delete(e.pointerId); prec.current = null; };
  return (
    <div className="vicino" ref={radice} role="dialog" aria-modal="true" aria-label={o.t}>
      <div className="vicino-quadro" ref={box} onPointerDown={giu} onPointerMove={muovi} onPointerUp={su} onPointerCancel={su} onDoubleClick={(e) => zoom(z.s > 1.2 ? .01 : 2.6, e.clientX, e.clientY)} style={{ cursor: z.s > 1 ? "grab" : "zoom-in" }}>
        <img key={o.id} src={urlOpera(o.id)} alt={o.alt || o.t} draggable="false" style={{ "--w": o.w, transform: `translate(${z.x}px,${z.y}px) scale(${z.s})`, transition: dita.current.size ? "none" : "transform .23s cubic-bezier(.16,1,.3,1)" }} />
      </div>
      <div className="vicino-carta">
        <div ref={testo}><h2 aria-live="polite">{o.t}</h2><p>{o.a}{" · "}{o.u ? <a href={o.u} target="_blank" rel="noopener">{licenza(o.lic)}, Wikimedia Commons ↗</a> : licenza(o.lic)}</p>
          <p className="vicino-dove">{o.l.map(([a, u, l], j) => <a key={j} href={hrefLezione(a, u, l)} onClick={segui}>Anno {annoMeta(a).rom} · {pulito(l)} →</a>)}</p></div>
        <div className="vicino-tasti">
          {lista.length > 1 && <button type="button" onClick={() => vai(pre)} aria-label="Opera precedente">‹</button>}
          <button type="button" onClick={() => zoom(1 / 1.6)} aria-label="Rimpicciolisci">−</button><button type="button" onClick={() => zoom(1.6)} aria-label="Ingrandisci">+</button>
          {lista.length > 1 && <button type="button" onClick={() => vai(succ)} aria-label="Opera successiva">›</button>}
          <button type="button" ref={esci} onClick={chiudi} aria-label="Chiudi" className="vicino-esci">✕</button>
        </div>
      </div>
    </div>
  );
}

/* ---------- nella lezione: le immagini che incontrerai ---------- */
export function Striscia({ n, uda, lezione }) {
  const l = opereLezione(n, uda, lezione);
  if (!l.length) return null;
  const id = l.map((o) => o.id);
  return (
    <section className="striscia" aria-label="Le immagini di questa lezione">
      <h2 className="miniata-h">{l.length === 1 ? "L'immagine di questa lezione" : `Le ${l.length} immagini di questa lezione`}</h2>
      <div className="striscia-fila">
        {l.map((o) => (
          <button type="button" key={o.id} className="tela" onClick={() => guarda(o.id, id)} style={{ "--r": o.w / o.h }}>
            <img src={urlOpera(o.id, l.length > 1)} alt={o.alt || o.t} loading="lazy" decoding="async" style={{ aspectRatio: `${o.w}/${o.h}` }} />
            <span><b>{o.t}</b><i>{o.a}</i></span>
          </button>
        ))}
      </div>
    </section>
  );
}

/* ---------- il museo: la galleria 3D e, sempre, la griglia ---------- */
export function MuseoPage() {
  /* un'opera con solo:1 si vede nella sua lezione, dove c'è la spiegazione, ma non qui */
  const tutte = useMemo(() => { const ord = (o) => +o.l[0][0] * 1000; return opere().filter((o) => !o.solo).sort((a, b) => ord(a) - ord(b)); }, []);
  const [anno, setAnno] = useState("");
  const [q, setQ] = useState(""), [qFerma, setQFerma] = useState("");
  const [modo, setModo] = useState("griglia"), arrivo = useRef(false);   /* arrivo: scelto il 3D, la galleria prende il fuoco e la rotella cammina */
  const stretto = useMedia("(max-width: 720px)");
  /* in 3D la galleria si ricostruisce solo quando si smette di scrivere */
  useEffect(() => { const t = setTimeout(() => setQFerma(q), 610); return () => clearTimeout(t); }, [q]);
  const cerca = modo === "3d" ? qFerma : q;
  const trova = (c) => tutte.filter((o) => (!anno || o.l.some((x) => x[0] === anno)) && (!c.trim() || norm(o.t + " " + o.a + " " + o.l.map((x) => x[2]).join(" ")).includes(norm(c))));
  const lista = useMemo(() => trova(cerca), [tutte, anno, cerca]), nFerme = useMemo(() => trova(qFerma).length, [tutte, anno, qFerma]);   /* nFerme: quante restano, detto a voce solo quando si smette di scrivere */
  const id = lista.map((o) => o.id);
  return (
    <div className="museo">
      <header className="museo-testa">
        <div><p className="nave-eb">{tutte.length} opere dalle lezioni</p><h1>Il museo del Lab</h1><p className="museo-intro">Tutte le immagini che incontri nelle lezioni. Tocca un'opera per guardarla da vicino, con autore, licenza e la lezione in cui la trovi.</p></div>
        <div className="museo-comandi">
          <div role="group" aria-label="Come guardare" className="scelta"><button type="button" aria-pressed={modo === "griglia"} onClick={() => setModo("griglia")}>Parete</button><button type="button" aria-pressed={modo === "3d"} onClick={() => { arrivo.current = modo !== "3d"; setQFerma(q); setModo("3d"); }}>Cammina in 3D</button></div>
          <div role="group" aria-label="Anno" className="scelta"><button type="button" aria-pressed={!anno} onClick={() => setAnno("")}>Tutti</button>{ANNI.map((a) => <button type="button" key={a.n} aria-pressed={anno === a.n} style={{ "--c": `var(--lab-anno-${a.n})` }} onClick={() => setAnno(a.n)}>{a.rom}</button>)}</div>
          <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder="Artista, opera, lezione…" aria-label="Cerca tra le opere" />
          <p className="lab-sr" role="status">{qFerma.trim() || anno ? (nFerme ? (nFerme === 1 ? "1 opera" : `${nFerme} opere`) : "Nessuna opera con questa ricerca") : ""}</p>
        </div>
      </header>
      {modo === "3d" && lista.length ? <Galleria key={id.join()} lista={lista} arrivo={arrivo} annuncia={(o) => guarda(o, id)} /> : (
        <div className="parete">
          {lista.map((o) => (
            <button type="button" key={o.id} className="tela" onClick={() => guarda(o.id, id)} style={{ "--r": (o.w / o.h).toFixed(3), "--c": `var(--lab-anno-${o.l[0][0]})` }}>
              <img src={urlOpera(o.id, true)} alt={o.alt || o.t} loading="lazy" decoding="async" />
              <span><b>{o.t}</b><i>{o.a}</i></span>
            </button>
          ))}
          <i className="parete-fine" aria-hidden="true" />
          {!lista.length && <p>Nessuna opera con questa ricerca.</p>}
        </div>
      )}
    </div>
  );
}

let _scena = null;
export const scena3d = () => _scena || (_scena = import(/* webpackIgnore: true */ resolvePath("assets/scena3d.js") + "?v=" + NUMERO_3D).catch((e) => { _scena = null; throw e; }));
function Galleria({ lista, annuncia, arrivo }) {
  const el = useRef(null), m = useRef(null);
  const [stato, setStato] = useState("carico");
  const [vicina, setVicina] = useState(null);
  const f = useRef(annuncia); f.current = annuncia;
  useEffect(() => {
    let vivo = true;
    /* tutta la galleria dentro lo schermo, targhetta compresa (ma non mentre si scrive nella ricerca) */
    if (document.activeElement.tagName !== "INPUT") el.current.scrollIntoView({ block: "nearest" });
    scena3d().then((S) => { if (!vivo) return; m.current = S.museo(el.current, { opere: lista.map((o) => ({ id: o.id, t: o.t, a: o.a, w: o.w, h: o.h, anno: +o.l[0][0], src: urlOpera(o.id, true) })), onScegli: (id) => f.current(id), onVicina: (o) => setVicina(o), onPronto: () => { setStato("ok"); const a = arrivo.current; arrivo.current = false; if (a && el.current && document.activeElement.tagName !== "INPUT") el.current.focus({ preventScroll: true }); } }); if (!m.current) setStato("no"); }).catch(() => vivo && setStato("no"));
    return () => { vivo = false; m.current && m.current.spegni(); };
  }, []);
  return (
    <div className="galleria" ref={el} tabIndex={0} role="application" aria-label="Galleria in 3D: trascina, usa le frecce o i pulsanti per camminare, tocca un'opera per vederla da vicino">
      {stato === "carico" && <p className="galleria-nota">Accendo le luci del museo…</p>}
      {stato === "no" && <p className="galleria-nota">Questo dispositivo non riesce a mostrare il 3D: usa la parete.</p>}
      {stato === "ok" && <div className="galleria-carta" aria-live="polite">{vicina ? <><b>{vicina.t}</b><span>{vicina.a}</span><button type="button" onClick={() => f.current(vicina.id)}>Guarda da vicino</button></> : <span>Trascina, usa le frecce o i pulsanti per camminare</span>}</div>}
    </div>
  );
}
