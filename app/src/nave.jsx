/* =====================================================================
   La home: la cappella del Lab.
   Cinque vetrate, cinque anni. La luce si muove col puntatore, con l'ora
   del giorno e con la scelta; dove non c'è il mouse respira da sola.
   Questa è la home degli schermi più larghi che alti: quella del telefono e
   del tablet in verticale, con il solo rosone, è in telefono.jsx.
   Senza WebGL (o con «riduci movimento») resta l'immagine ferma: stessi
   collegamenti, stesse parole.
   ===================================================================== */
import React, { useState, useEffect, useRef, useMemo, useLayoutEffect } from "react";
import { Button } from "../../design-system/components/core/Button.jsx";
import { resolvePath, normT, quanteUnita, udaForYear, lezioniForUda, itemsInUda, itemsAnno, contaAperti, hrefUda, hrefLezione, titoloPulito, descAnno, segnaAnno, ANNI, annoMeta, ricorda, ricordato } from "./dati.js";
import { accendiCappella, copri, luceDellOra, cePuoWebgl } from "./luce.js";
import { cappella, immagineUnita, copertinaLezione, scheda, opere, urlOpera, didascalia, licenza, inquadra } from "./immagini.js";

export const pulito = (t) => titoloPulito(t).titolo;
const ROM = { 1: "I", 2: "II", 3: "III", 4: "IV", 5: "V" };
export const fermo = () => !!(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches);
const conMouse = () => !!(window.matchMedia && matchMedia("(hover: hover) and (pointer: fine)").matches);

export function useMedia(q) {
  const [m, setM] = useState(() => matchMedia(q).matches);
  useEffect(() => { const x = matchMedia(q), f = () => { if (!matchMedia("print").matches) setM(x.matches); }; f();   /* il foglio di carta è stretto, ma la pagina non si rifà per la stampa */
    x.addEventListener ? x.addEventListener("change", f) : x.addListener(f); return () => (x.removeEventListener ? x.removeEventListener("change", f) : x.removeListener(f)); }, [q]);
  return m;
}
export function useTema() {
  const leggi = () => document.documentElement.dataset.tema === "chiaro";
  const [c, setC] = useState(leggi);
  useEffect(() => { const f = () => setC(leggi()); addEventListener("lab:tema", f); return () => removeEventListener("lab:tema", f); }, []);
  return c;
}

/* la scena: immagine ferma subito, poi la luce viva; sopra, le zone da toccare */
function Cappella({ anni, hi, acceso, setHi, scegli }) {
  const box = useRef(null), tela = useRef(null), motore = useRef(null);
  const giorno = useTema();
  const C = cappella(), dati = C && C.larga, fuoco = [.56, .42];
  const [viva, setViva] = useState(false);
  const [mis, setMis] = useState(null);

  useLayoutEffect(() => {
    if (!dati) return;
    const f = () => { const r = box.current.getBoundingClientRect(); if (r.width && r.height) setMis(copri(r.width, r.height, dati.img[0], dati.img[1], fuoco[0], fuoco[1])); };
    f(); const ro = "ResizeObserver" in window ? new ResizeObserver(f) : null; ro ? ro.observe(box.current) : addEventListener("resize", f);
    return () => { ro ? ro.disconnect() : removeEventListener("resize", f); };
  }, [!!dati]);

  useEffect(() => {
    setViva(false);
    if (!dati || !dati.scale || !cePuoWebgl() || (navigator.connection && navigator.connection.saveData)) return;
    let m = null;
    const parti = () => {
      if (!tela.current) return;
      m = accendiCappella(tela.current, { base: resolvePath("assets/cappella/larga-"), scale: dati.scale, img: dati.img, fuoco, giorno, fermo: fermo(), onPronta: () => setViva(true) });
      if (!m) return;
      motore.current = m; m.ora(luceDellOra());
    };
    /* prima la pagina, poi la luce: le immagini partono quando il browser è libero */
    const id = window.requestIdleCallback ? requestIdleCallback(parti, { timeout: 1200 }) : setTimeout(parti, 350);
    const ora = setInterval(() => m && m.ora(luceDellOra()), 60000);
    return () => { window.cancelIdleCallback ? cancelIdleCallback(id) : clearTimeout(id); clearInterval(ora); motore.current = null; m && m.spegni(); };
  }, [giorno, !!dati]);

  useEffect(() => { motore.current && motore.current.evidenzia(hi || acceso); }, [hi, acceso, viva]);

  /* col mouse: la vetrata più vicina si ravviva e la scena si sposta appena */
  useEffect(() => {
    if (!conMouse() || fermo()) return;
    const mv = (e) => {
      const m = motore.current, r = box.current && box.current.getBoundingClientRect(); if (!m || !r || r.bottom < 0) return;
      const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      let v = null;
      if (dati && y > .1 && y < 1) { const cx = [1, 2, 3, 4, 5].map((i) => { const a = dati.aree["v" + i]; const c = (Math.min(...a.map((p) => p[0])) + Math.max(...a.map((p) => p[0]))) / 2; const k = copri(r.width, r.height, dati.img[0], dati.img[1], fuoco[0], fuoco[1]); return (c - k.ox) / k.kx; }); const passo = cx[1] - cx[0]; v = 1 + (x - cx[0]) / passo; if (v < -.5 || v > 6.5) v = null; }
      m.puntatore((x - .5) * 2, (y - .5) * 2, v);
    };
    addEventListener("mousemove", mv, { passive: true });
    return () => removeEventListener("mousemove", mv);
  }, [!!dati]);

  /* senza mouse, all'apertura, la luce passa una volta sola da una vetrata all'altra (meno di cinque secondi); un tocco la ferma */
  const passata = useRef(false), scelta = useRef(acceso); scelta.current = acceso;
  useEffect(() => {
    if (conMouse() || fermo() || !viva || passata.current) return;
    let i = 0; const basta = () => { clearInterval(t); removeEventListener("pointerdown", basta); passata.current = true; motore.current && motore.current.evidenzia(scelta.current); };
    const t = setInterval(() => { if (++i > 5 || scrollY > innerHeight * .6) basta(); else motore.current && motore.current.evidenzia(i); }, 800);
    addEventListener("pointerdown", basta, { passive: true });
    return () => { clearInterval(t); removeEventListener("pointerdown", basta); };
  }, [viva]);

  const punti = (a) => a.map((p) => `${(p[0] * 1000).toFixed(1)},${(p[1] * 1000).toFixed(1)}`).join(" ");
  const pc = (v) => v * 100 + "%", st = mis && { left: pc(-mis.ox / mis.kx), top: pc(-mis.oy / mis.ky), width: pc(1 / mis.kx), height: pc(1 / mis.ky) };   /* in percento: così lo zoom della LIM non le sposta */
  const ferma = resolvePath(`assets/cappella/larga-${giorno ? "di-giorno" : "notte"}.webp`);
  return (
    <div ref={box} className={"nave-scena" + (viva ? " nave-scena--viva" : "")}>
      <img className="nave-ferma" src={ferma} alt="" fetchpriority="high" decoding="async" style={{ objectPosition: `${fuoco[0] * 100}% ${fuoco[1] * 100}%` }} />
      <canvas key={"l" + giorno} ref={tela} aria-hidden="true" />
      {dati && st && (
        <svg className="nave-zone" viewBox="0 0 1000 1000" preserveAspectRatio="none" style={st} onMouseLeave={() => setHi(0)}>
          {anni.map((a) => (
            <a key={a.year} href={"#anno/" + a.year} data-anno={a.year} aria-label={`${a.nome}: ${a.desc}`} tabIndex={-1}
              onMouseEnter={() => setHi(a.year)} onClick={(e) => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); scegli(a.year); }}>
              <polygon points={punti(dati.aree["v" + a.year])} />
            </a>
          ))}
          {dati.aree.centro && <g className="nave-croce" onClick={() => window.dispatchEvent(new Event("lab:amdg"))}><circle cx={dati.aree.centro[0] * 1000} cy={dati.aree.centro[1] * 1000} r="14" /></g>}
        </svg>
      )}
    </div>
  );
}

let sceltoOra = false;   /* in questa visita un anno è già stato scelto: la sua vetrata resta accesa */
export function Nave({ site, anni, P, scegli, riprendi, festa, invito }) {
  const [hi, setHi] = useState(0), [vista, setVista] = useState(false), [scelto, setScelto] = useState(sceltoOra);
  /* la fila sotto le vetrate è l'unica fila di anni: finché le unità non si vedono è un invito, poi si accende il numero scelto */
  useEffect(() => {
    const e = document.querySelector(".prog"); if (!e || !("IntersectionObserver" in window)) { setVista(true); return; }
    const io = new IntersectionObserver((es) => setVista(es[es.length - 1].isIntersecting), { rootMargin: "0px 0px -34% 0px" }); io.observe(e); return () => io.disconnect();
  }, []);
  const vai = (k) => { sceltoOra = true; setScelto(true); scegli(k); }, acceso = scelto || vista || riprendi ? P.n : 0;
  const parole = String(site.sottotitolo || "Il laboratorio di Religione").trim().split(/\s+/), ultima = parole.pop();
  const patrono = String(site.patrono || "").trim();
  const [ora, setOra] = useState(() => luceDellOra());
  useEffect(() => { const t = setInterval(() => setOra(luceDellOra()), 30000); return () => clearInterval(t); }, []);
  const info = hi ? anni.find((a) => a.year === hi) : null, giorno = useTema();
  return (
    <section className="nave" aria-label="La cappella del Lab" data-hi={hi || undefined}>
      <Cappella anni={anni} hi={hi} acceso={scelto ? P.n : 0} setHi={setHi} scegli={vai} />
      <div className="nave-velo" aria-hidden="true" />
      <div className="nave-dentro">
        <div className="nave-testo">
          <p className="nave-eb">Religione Cattolica</p>
          <h1>{parole.join(" ")}<br /><em className="lab-grad-text">{ultima}</em></h1>
          {patrono && <p className={"nave-eb nave-patrono" + (festa ? " lab-patrono--festa" : "")}>{patrono} · {festa ? "oggi è la sua festa" : "patrono"}</p>}
          <p className="nave-intro">{site.intro}<span aria-hidden="true" style={{ color: "transparent" }}> A·M·D·G</span></p>
          <div className="nave-cta">
            {riprendi ? <><Button href={riprendi.href}>{riprendi.etichetta}</Button><Button variant="ghost" onClick={() => scegli(0)}>Scegli l'anno</Button></> : <Button onClick={() => scegli(0)}>Scegli il tuo anno →</Button>}
            {invito}
          </div>
          {riprendi && <p className="nave-nota">{riprendi.didascalia}</p>}
        </div>
        <div className="nave-anni" role="tablist" aria-label="Scegli l'anno" ref={P.linguette} onKeyDown={P.tasti} onMouseLeave={() => setHi(0)}>
          {anni.map((a) => (
            <a key={a.year} role="tab" id={"nave-t" + a.year} data-n={a.year} aria-selected={a.year === P.n} aria-controls="prog-anno" tabIndex={a.year === P.n ? 0 : -1} href={"#anno/" + a.year} style={{ "--c": `var(--lab-anno-${a.year})` }} className={(hi === a.year ? "su" : "") + (acceso === a.year ? " scelto" : "")}
              onMouseEnter={() => setHi(a.year)} onClick={(e) => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); vai(a.year); }}>
              <b>{ROM[a.year]}</b><span>{a.nome}</span>
            </a>
          ))}
        </div>
        <p className="nave-ora" aria-live="off">{info
          ? <><b style={{ "--c": `var(--lab-anno-${info.year})` }}>{info.nome}</b><span>{info.desc}</span></>
          : giorno ? null : <><b>La luce delle {ora.testo}</b><span>Le vetrate seguono l'ora vera: adesso è {ora.nome}.</span></>}</p>
      </div>
    </section>
  );
}

/* ---------- le unità, anno per anno ----------
   Le vetrate stanno una volta sola, nella cappella: qui c'è quello che ci sta dentro. Un anno per volta:
   a sinistra le unità, a destra l'oggetto di quella indicata. L'anno si sceglie dalla fila sotto le vetrate (Nave), che è l'unica.
   Dove non c'è il mouse l'oggetto sta anche nella riga. */
let lasciato = null;   /* chi torna indietro da un'unità ritrova l'anno e l'oggetto che aveva lasciato */
/* si parte dall'unità dell'ultima lezione, se no dalla prima da finire dopo l'Accoglienza (la sua porta è uguale in tutti gli anni) */
const daFare = (u, uda) => { const vera = (x) => x.tot > 0 && !/^accoglienza/i.test(x.t), i = uda ? u.findIndex((x) => normT(x.t) === normT(uda)) : -1, j = u.findIndex((x) => vera(x) && x.fatti < x.tot); return i >= 0 ? i : j >= 0 ? j : Math.max(0, u.findIndex(vera)); };
/* l'anno scelto e le sue unità: le stesse regole per il computer (Programma) e per il telefono (telefono.jsx) */
export function useProgramma({ D, aperto0, orme }) {
  const linguette = useRef(null);
  const anni = useMemo(() => ANNI.map((a) => ({ rom: a.rom, nome: a.nome, n: +a.n, u: udaForYear(D, a.n).map((u) => { const it = itemsInUda(D, a.n, u.titolo); return { t: u.titolo, lez: lezioniForUda(D, a.n, u.titolo).length, tot: it.length, fatti: contaAperti(it, orme.set), im: immagineUnita(a.n, u.titolo), grande: immagineUnita(a.n, u.titolo, true) }; }) })), [D, orme]);
  const di = (n) => anni.find((a) => a.n === n) || anni[0];
  const ult = orme.ultima, orma = ult ? ult.hash : "", parti = (a) => daFare(a.u, ult && +ult.anno === a.n ? ult.uda : "");
  const [{ n, su }, setS] = useState(() => { const m = ricordato("anno") || (lasciato && lasciato.orma === orma ? lasciato : null), a = di((m && m.n) || aperto0 || 1); return { n: a.n, su: m ? m.su : parti(a) }; });
  lasciato = { n, su, orma }; useEffect(() => ricorda("anno", { n, su }), [n, su]);   /* tornando indietro la home è com'era, anche dopo una lezione di un altro anno */
  const A = di(n), nl = A.u.reduce((s, x) => s + x.lez, 0), scelta = A.u[su] || A.u[0];
  const anno = (k) => k !== n && setS({ n: k, su: parti(di(k)) }), unita = (i) => i !== su && setS({ n, su: i });
  const tasti = (e) => {
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    const i = anni.indexOf(A), k = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: anni.length - 1 }[e.key]; if (k == null) return;
    e.preventDefault(); const a = anni[(k + anni.length) % anni.length]; anno(a.n); segnaAnno(a.n); linguette.current.querySelector(`[data-n="${a.n}"]`).focus({ preventScroll: true });
  };
  return { anni, A, n, su, nl, scelta, anno, unita, tasti, linguette };
}
/* sotto il titolo di ogni unità: quante lezioni, e a che punto è chi le sta aprendo */
export const Quante = ({ x }) => <i>{x.lez ? `${x.lez} ${x.lez === 1 ? "lezione" : "lezioni"}` : x.tot ? "Per cominciare" : "In preparazione"}{x.fatti > 0 && <em className="lab-mio">{x.fatti >= x.tot ? "tutto aperto ✓" : `${x.fatti} di ${x.tot} aperti`}</em>}</i>;
export function Programma({ D, P }) {
  const largo = useMedia("(min-width: 861px)"), mini = !largo || !conMouse();
  const [pronta, setPronta] = useState(0);   /* prima l'oggetto indicato, poi gli altri: con la rete lenta si vede subito */
  const { A, n, su, nl, scelta, unita } = P;
  return (
    <section className="prog" style={{ "--c": `var(--lab-anno-${n})` }} aria-label="Le unità, anno per anno">
      <div className="prog-testo">
        <div className="prog-anno" key={n} id="prog-anno" role="tabpanel" aria-labelledby={"nave-t" + n}>
          <h2>{A.nome}</h2>
          <p className="prog-desc">{descAnno(D, String(n))}</p>
          <ul role="list" className={mini ? "prog-mini" : undefined}>
            {A.u.map((x, i) => (
              <li key={x.t}><a href={hrefUda(String(n), x.t)} data-vt={"u|" + n + "|" + x.t} className={i === su ? "su" : ""} onMouseEnter={() => unita(i)} onFocus={() => unita(i)} onPointerDown={() => unita(i)}>
                {mini && <img src={x.im.src} alt="" loading="lazy" decoding="async" style={{ objectPosition: `50% ${x.im.y}%` }} />}
                <b>{pulito(x.t)}</b>
                <Quante x={x} />
              </a></li>
            ))}
          </ul>
          <div className="prog-piede"><Button href={"#anno/" + n} size="sm" variant="ghost">Entra nel {A.nome.toLowerCase()} →</Button>{A.u.length > 0 && <span>{quanteUnita(A.u)} unità · {nl} lezioni</span>}</div>
        </div>
      </div>
      {largo && scelta && (
        <a className="prog-img" key={"i" + n} href={hrefUda(String(n), scelta.t)} data-vt={"u|" + n + "|" + scelta.t} tabIndex={-1} aria-hidden="true">
          {A.u.map((x, i) => (i === su || pronta === n) && <img key={x.t} src={x.grande.src} alt="" loading="lazy" decoding="async" onLoad={() => setPronta(n)} onError={() => setPronta(n)} className={i === su ? "su" : ""} style={{ objectPosition: `50% ${x.grande.y}%` }} />)}
        </a>
      )}
    </section>
  );
}

/* le prime n frasi di un testo (niente «lookbehind» nelle espressioni regolari: Safari lo conosce solo dalla 16.4) */
const frasi = (t, n) => { const f = String(t).trim().replace(/([.?!])\s+/g, "$1\n").split("\n").slice(0, n); if (f.length > 1 && /:$/.test(f[f.length - 1])) f.pop(); return f.join(" "); };

/* ---------- la domanda di oggi: una lezione che comincia con una domanda, la stessa per tutti per un giorno ---------- */
export function DomandaDiOggi({ D }) {
  const lista = useMemo(() => D.LEZ.filter((l) => /\?\s*$/.test(l.titolo) && l.titolo.length < 74 && scheda(l.anno, l.uda, l.titolo) && copertinaLezione(l.anno, l.uda, l.titolo).src), [D]);
  const oggi = useMemo(() => { const d = new Date(); return Math.floor(new Date(d.getFullYear(), d.getMonth(), d.getDate(), 12).getTime() / 864e5) * 37; }, []);
  const [k, setK] = useState(() => ricordato("domanda") || 0), piccolo = useMedia("(max-width: 860px)");
  useEffect(() => ricorda("domanda", k), [k]);
  if (!lista.length) return null;
  const L = lista[(oggi + k * 53) % lista.length], c = copertinaLezione(L.anno, L.uda, L.titolo), s = scheda(L.anno, L.uda, L.titolo), m = annoMeta(L.anno);
  const attacco = s && s.i ? frasi(s.i, 2) : "", grande = c.opera && !piccolo, lic = c.opera && c.opera.lic ? licenza(c.opera.lic) : "";
  return (
    <section className="domanda" aria-label="La domanda di oggi" style={{ "--c": `var(--lab-anno-${L.anno})` }}>
      <div className="domanda-img" key={L.titolo}><img src={grande ? urlOpera(c.opera.id) : c.src} alt="" loading="lazy" decoding="async" ref={inquadra(grande ? c.p : c.q || [50, 38])} /></div>
      <div className="domanda-testo" key={"t" + L.titolo}>
        <p className="nave-eb">{k === 0 ? "La domanda di oggi" : "Un'altra domanda"}</p>
        <h2><a href={hrefLezione(L.anno, L.uda, L.titolo)} data-vt={"l|" + L.anno + "|" + L.titolo}>{pulito(L.titolo)}</a></h2>
        {attacco && <p className="domanda-attacco">{attacco}</p>}
        <p className="domanda-dove">Anno {m.rom} · {pulito(L.uda)}</p>
        <div className="nave-cta"><Button href={hrefLezione(L.anno, L.uda, L.titolo)} variant="ghost">Entra nella lezione →</Button><button type="button" className="domanda-altra" onClick={() => setK(k + 1)}><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M20 11a8 8 0 1 0-2.3 6.3M20 5v6h-6" /></svg>Un'altra</button></div>
      </div>
      {c.opera && <p className="domanda-credito">{didascalia(c.opera)}{lic && lic !== "pubblico dominio" && <> · {c.opera.u ? <a href={c.opera.u} target="_blank" rel="noopener">{lic}</a> : lic}</>}</p>}
    </section>
  );
}

/* ---------- invito al museo: due file di opere che scorrono con la pagina ---------- */
export function InvitoMuseo() {
  const museo = useMemo(() => opere().filter((o) => !o.solo), []);   /* «solo»: si vede nella sua lezione, non nel museo */
  const tutte = museo.filter((o) => o.w > 700 && o.w / o.h > .55 && o.w / o.h < 2.4);
  const rif = useRef(null);
  useEffect(() => {
    if (fermo()) return;
    let raf = 0; const f = () => { raf = 0; const e = rif.current; if (!e) return; const r = e.getBoundingClientRect(); if (r.bottom < -80 || r.top > innerHeight + 80) return; e.style.setProperty("--s", ((innerHeight - r.top) / (innerHeight + r.height) - .5).toFixed(4)); };
    const g = () => { if (!raf) raf = requestAnimationFrame(f); };
    f(); addEventListener("scroll", g, { passive: true }); return () => { removeEventListener("scroll", g); cancelAnimationFrame(raf); };
  }, []);
  if (tutte.length < 12) return null;
  const A = tutte.filter((_, i) => i % 5 === 0).slice(0, 10), B = tutte.filter((_, i) => i % 5 === 2).slice(0, 10);
  return (
    <section ref={rif} className="invito" aria-label="Il museo del Lab">
      <div className="invito-muro" aria-hidden="true">
        {[A, B].map((f, j) => <div key={j} className="invito-fila">{f.map((o) => <img key={o.id} src={urlOpera(o.id, true)} alt="" loading="lazy" decoding="async" style={{ aspectRatio: `${o.w}/${o.h}` }} />)}</div>)}
      </div>
      <div className="invito-testo">
        <p className="nave-eb">Il museo del Lab</p>
        <h2>{museo.length} opere, una per volta, <em>da vicino</em></h2>
        <p>Mosaici, codici, fotografie, affreschi: tutte le immagini delle lezioni in una galleria da percorrere.</p>
        <div className="nave-cta"><Button href="#museo" variant="ghost">Entra nel museo →</Button></div>
      </div>
    </section>
  );
}
