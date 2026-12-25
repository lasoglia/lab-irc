/* =====================================================================
   La home sugli schermi in verticale (telefono e tablet).
   Una cosa sola: il rosone, intero, con la sua luce che scende sul titolo.
   Sotto, nello stesso punto dello schermo dall'inizio alla fine dell'elenco,
   i cinque anni: si tocca un numero e arrivano le sue unità, ognuna con il
   suo oggetto. Il computer e la LIM usano Nave e Programma (nave.jsx).
   ===================================================================== */
import React, { useState, useEffect, useRef, useLayoutEffect } from "react";
import { Button } from "../../design-system/components/core/Button.jsx";
import { resolvePath, quanteUnita, hrefUda, descAnno, segnaAnno } from "./dati.js";
import { accendiCappella, luceDellOra, cePuoWebgl } from "./luce.js";
import { cappella } from "./immagini.js";
import { useTema, Quante, pulito, fermo } from "./nave.jsx";

/* il vetro nell'immagine «sola», misurato sui pixel (il contorno in cappella.json è quello del foro nel muro):
   centro e raggio in frazioni dell'immagine, il raggio della larghezza. La cornice di pietra è larga 1,36 volte il vetro */
const VETRO = { x: .5, y: .3088, r: .1879 }, CORNICE = 1.36;
/* i dieci petali hanno i colori dei cinque anni, in senso orario dall'alto: I, II, III, IV, V e di nuovo da capo.
   Quando brillano quelli di un anno, la luce che scende sul muro prende il loro colore */
const COLORI = [[1.5, .72, .5], [.51, .88, 1.5], [.95, .72, 1.6], [1.5, .62, 1.05], [1.16, .82, .36]];
/* quale anno c'è nel punto toccato: 0 fuori dai petali. Toccare un petalo sceglie l'anno e accende il suo numero, senza spostare la pagina */
const annoDelPetalo = (dx, dy, raggio) => { const r = Math.hypot(dx, dy) / raggio, a = Math.atan2(dx, -dy) / (Math.PI / 5), k = Math.round(a); return r > .98 || r < .36 || Math.abs(r * Math.sin((a - k) * Math.PI / 5)) > .13 ? 0 : ((k + 10) % 5) + 1; };

/* quanto è grande il rosone e dove sta: riempie il posto che il testo gli lascia, con la cornice che finisce prima del titolo */
function cerchio(p) {
  const w = p.offsetWidth, h = p.offsetHeight, alto = .5 + CORNICE / 2, d = Math.max(120, Math.min(w * .855, 580, h / alto));
  return { d, x: p.offsetLeft + w / 2, y: p.offsetTop + Math.max(0, h - d * alto) * .45 + d / 2 };
}

function Rosone({ posto, acceso, preme, tocca, onViva }) {
  const box = useRef(null), tela = useRef(null), motore = useRef(null), cer = useRef(null);
  const giorno = useTema(), C = cappella(), dati = C && C.sola;
  const [viva, setViva] = useState(false), [c, setC] = useState(null), [volta, setVolta] = useState(0);   /* volta: se la memoria grafica si perde si ricomincia da capo, fino a tre volte */

  useLayoutEffect(() => {
    const f = () => { const q = cerchio(posto.current), v = cer.current; if (v && Math.abs(v.d - q.d) + Math.abs(v.x - q.x) + Math.abs(v.y - q.y) < .5) return; cer.current = q; setC(q); motore.current && motore.current.rimisura(); };
    f(); const ro = "ResizeObserver" in window ? new ResizeObserver(f) : null; if (ro) { ro.observe(posto.current); ro.observe(box.current); } else addEventListener("resize", f);
    return () => { ro ? ro.disconnect() : removeEventListener("resize", f); };
  }, []);

  useEffect(() => {
    setViva(false);
    if (volta > 3 || !dati || !dati.scale || !cePuoWebgl() || (navigator.connection && navigator.connection.saveData)) return;
    let m = null;
    const taglio = () => { const q = cer.current, b = box.current, L = q.d / 2 / VETRO.r, H = L * dati.img[1] / dati.img[0]; return { kx: b.offsetWidth / L, ky: b.offsetHeight / H, ox: VETRO.x - q.x / L, oy: VETRO.y - q.y / H }; };
    const parti = () => {
      if (!tela.current) return;
      m = accendiCappella(tela.current, { base: resolvePath("assets/cappella/sola-"), scale: dati.scale, img: dati.img, fuoco: [VETRO.x, VETRO.y], giorno, fermo: fermo(), nitida: true, taglio,
        vetro: { src: resolvePath("assets/vetrate/rosone.webp"), ...VETRO, q: .88, colori: COLORI }, forza: giorno ? [1, 1.12] : [.56, 1.5], onPronta: () => { setViva(true); onViva && onViva(); }, onPerso: () => setVolta((x) => x + 1) });
      if (!m) return;
      motore.current = m; m.ora(luceDellOra());
    };
    const id = window.requestIdleCallback ? requestIdleCallback(parti, { timeout: 1200 }) : setTimeout(parti, 350);   /* prima la pagina, poi la luce */
    const ora = setInterval(() => m && m.ora(luceDellOra()), 60000);
    return () => { window.cancelIdleCallback ? cancelIdleCallback(id) : clearTimeout(id); clearInterval(ora); motore.current = null; m && m.spegni(); };
  }, [giorno, !!dati, volta]);

  useEffect(() => { motore.current && motore.current.petalo(acceso); }, [acceso, viva]);

  const dove = (e) => { const b = box.current.getBoundingClientRect(), z = b.width / box.current.offsetWidth, q = cer.current; return annoDelPetalo((e.clientX - b.left) / z - q.x, (e.clientY - b.top) / z - q.y, q.d / 2); };
  const L = c && c.d / 2 / VETRO.r, H = L && L * (dati ? dati.img[1] / dati.img[0] : 1.3117);
  return (
    <div ref={box} className={"tel-scena" + (viva ? " tel-scena--viva" : "")} aria-hidden="true" onPointerDown={(e) => preme(dove(e))} onPointerUp={() => preme(0)} onPointerCancel={() => preme(0)} onClick={(e) => { const k = dove(e); k && tocca(k); }}>
      {c && <img src={resolvePath(`assets/cappella/sola-${giorno ? "di-giorno" : "notte"}.webp`)} alt="" fetchpriority="high" decoding="async" onLoad={(e) => { e.currentTarget.className = "arrivata"; }} style={{ left: c.x - VETRO.x * L, top: c.y - VETRO.y * H, width: L, height: H }} />}
      <canvas key={`${giorno}${volta}`} ref={tela} />
      {c && <span className="tel-croce" style={{ left: c.x - 24, top: c.y - 24 }} onClick={(e) => { e.stopPropagation(); window.dispatchEvent(new Event("lab:amdg")); }} />}
    </div>
  );
}

let passata = false, giaScelto = false;   /* in questa visita: la luce ha già fatto il suo giro; un anno è già stato scelto (allora resta acceso anche tornando in cima) */
export function CasaTelefono({ D, P, orme, riprendi, festa, invito }) {
  const { anni, A, n, nl, anno, tasti, linguette } = P;
  const posto = useRef(null), elenco = useRef(null), [barra, setBarra] = useState(false), [dentro, setDentro] = useState(false), [scelto, setScelto] = useState(giaScelto || !!orme.anno), [giro, setGiro] = useState(0), [premuto, setPremuto] = useState(0);
  const parole = String(D.SITE.sottotitolo || "Il laboratorio di Religione").trim().split(/\s+/), ultima = parole.pop(), patrono = String(D.SITE.patrono || "").trim();

  /* prima dell'elenco i cinque numeri sono un invito, tutti uguali; con l'elenco sullo schermo si accende il suo.
     Il filo sopra i numeri c'è solo mentre le righe passano dietro */
  useEffect(() => {
    let raf = 0; const f = () => { raf = 0; const r = elenco.current && elenco.current.getBoundingClientRect(); if (!r) return; setDentro(r.top < innerHeight * .62); setBarra(r.top < innerHeight - 90 && r.bottom > innerHeight - 70); };
    const g = () => { if (!raf) raf = requestAnimationFrame(f); }; f(); addEventListener("scroll", g, { passive: true }); addEventListener("resize", g);
    return () => { removeEventListener("scroll", g); removeEventListener("resize", g); cancelAnimationFrame(raf); };
  }, [n]);

  /* all'apertura, appena il rosone è acceso, la luce passa una volta dai petali di ogni anno, e con loro si accende il numero: tre secondi in tutto; un tocco la ferma */
  const basta = useRef(null); useEffect(() => () => basta.current && basta.current(), []);
  const passa = () => {
    if (passata || giaScelto || riprendi || fermo() || scrollY > 40) return; passata = true;
    let i = -2; const via = basta.current = () => { clearInterval(t); removeEventListener("pointerdown", via); basta.current = null; setGiro(0); };
    const t = setInterval(() => { if (++i > 5 || scrollY > innerHeight * .4) via(); else if (i > 0) setGiro(i); }, 380); addEventListener("pointerdown", via, { passive: true });
  };

  const scegli = (k) => { giaScelto = true; setScelto(true); anno(k); segnaAnno(k); };
  /* un tocco porta sempre all'inizio dell'elenco: piano dal rosone, di colpo se si era già dentro e l'elenco è un altro */
  const vai = (k) => {
    scegli(k);
    const h = document.querySelector(".lab-testata"), y = elenco.current.getBoundingClientRect().top + scrollY - (h ? h.offsetHeight : 69), qui = scrollY;
    if (Math.abs(y - qui) < 2) return;
    if ((qui < y || k === n) && !fermo()) return window.scrollTo({ top: y, behavior: "smooth" });
    const r = document.documentElement; r.style.scrollBehavior = "auto"; void getComputedStyle(r).scrollBehavior; window.scrollTo(0, y); requestAnimationFrame(() => { r.style.scrollBehavior = ""; });
  };

  /* l'anno acceso, nel rosone e nella fila: quello sotto il dito, quello della prima passata di luce, quello scelto o in lettura */
  const acceso = premuto || giro || (dentro || scelto || riprendi ? n : 0);
  return (
    <div className="tel">
      <section className="tel-nave" aria-label="La cappella del Lab">
        <div className="tel-posto" ref={posto} aria-hidden="true" />{/* prima del rosone, che appena montato lo misura */}
        <Rosone posto={posto} acceso={acceso} preme={setPremuto} tocca={scegli} onViva={passa} />
        <div className="tel-velo" aria-hidden="true" />
        <div className={"tel-testo" + (riprendi ? "" : " tel-testo--invito")}>
          <h1>{parole.join(" ")} <em className="lab-grad-text">{ultima}</em></h1>
          {patrono && <p className={"nave-eb tel-patrono" + (festa ? " lab-patrono--festa" : "")}>{patrono} · {festa ? "oggi è la sua festa" : "patrono"}</p>}
          {riprendi && <div className="tel-riprendi"><Button href={riprendi.href}>{riprendi.etichetta}</Button><p>{riprendi.didascalia}</p></div>}
          {invito && <div className="tel-natale">{invito}</div>}
        </div>
      </section>
      <div className={"tel-anni" + (barra ? " tel-anni--barra" : "") + (dentro ? " tel-anni--via" : "")} role="tablist" {...(riprendi ? { "aria-label": "Scegli l'anno" } : { "aria-labelledby": "tel-invito" })} ref={linguette} onKeyDown={tasti}>
        {!riprendi && <span className="tel-invito" id="tel-invito" role="presentation">Scegli il tuo anno</span>}
        {anni.map((a) => <button key={a.n} type="button" role="tab" id={"tel-t" + a.n} data-n={a.n} aria-selected={a.n === n} aria-controls="tel-elenco" aria-label={a.nome} tabIndex={a.n === n ? 0 : -1} className={acceso !== a.n ? "" : giro && !premuto ? "passa" : "su"} style={{ "--c": `var(--lab-anno-${a.n})` }} onPointerDown={() => setPremuto(a.n)} onPointerUp={() => setPremuto(0)} onPointerCancel={() => setPremuto(0)} onPointerLeave={() => setPremuto(0)} onClick={() => vai(a.n)}>{a.rom}</button>)}
      </div>
      <section className="tel-elenco" id="tel-elenco" role="tabpanel" aria-labelledby={"tel-t" + n} ref={elenco} style={{ "--c": `var(--lab-anno-${n})` }}>
        <div className="tel-anno" key={n}>
          <div className="tel-capo"><h2>{A.nome}</h2>{A.u.length > 0 && <span>{quanteUnita(A.u)} unità · {nl} lezioni</span>}</div>
          <p className="tel-desc">{descAnno(D, String(n))}</p>
          <ul role="list">
            {A.u.map((x) => (
              <li key={x.t}><a href={hrefUda(String(n), x.t)} data-vt={"u|" + n + "|" + x.t}>
                <img src={x.im.sagoma || x.im.src} className={x.im.sagoma ? undefined : "piena"} alt="" width="320" height="288" loading="lazy" decoding="async" style={{ objectPosition: `50% ${x.im.y}%` }} onError={(e) => { const i = e.currentTarget; if (i.className) return; i.className = "piena"; i.src = x.im.src; }} />
                <span><b>{pulito(x.t)}</b><Quante x={x} /></span>
              </a></li>
            ))}
          </ul>
          <div className="tel-piede"><a href={"#anno/" + n}>Entra nel {A.nome.toLowerCase()} →</a></div>
        </div>
      </section>
    </div>
  );
}
