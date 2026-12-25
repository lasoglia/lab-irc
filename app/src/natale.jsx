/* =====================================================================
   Speciale Natale: cinque lezioni, una per anno, fuori dalle unità.

   Stanno in un elenco a parte, data/natale.json: per questo non entrano mai
   nel conto delle lezioni, nell'avanzamento, in «Prossima lezione», in
   «Riprendi da qui», nella domanda di oggi, nella raccolta delle opere e
   nelle pagine fisse (indici, sitemap), che leggono gli altri elenchi.

   QUANDO: si vedono da sole dal 1° dicembre alle 00:00 al 31 dicembre alle
   23:59, ora italiana, ogni anno. La data si guarda nel browser di chi apre
   il sito, e la pagina lasciata aperta a mezzanotte si aggiorna da sola.
   Per rivederle negli altri mesi: www.labirc.it/?natale=1 (con ?natale=0 si
   vede a dicembre il sito com'è nel resto dell'anno).
   La pagina di una lezione, #natale/1 … #natale/5, si apre sempre.

   Una lezione compare solo quando il suo file è stato caricato: il campo
   «file» lo scrive la pagina Importa.
   ===================================================================== */
import React, { useEffect, useSyncExternalStore } from "react";
import { Button } from "../../design-system/components/core/Button.jsx";
import { annoMeta, colore, norm, resolvePath, azione } from "./dati.js";
import { inquadra, licenza, operaDiStagione } from "./immagini.js";
import { fermo } from "./nave.jsx";
import { guarda } from "./opere.jsx";
import { Accesa } from "./arte.jsx";

/* ---------- è dicembre? ---------- */
const chiesto = () => { const m = /[?&]natale(?:=([^&#]*))?(?=&|$)/i.exec(location.search); return m ? !/^(0|no)$/i.test(m[1] || "") : null; };
let calendario = null;
const meseInItalia = () => {
  try { calendario = calendario || new Intl.DateTimeFormat("en-US", { timeZone: "Europe/Rome", month: "numeric" }); return +calendario.format(new Date()); }
  catch (e) { return new Date().getMonth() + 1; }   /* un browser senza fusi orari: vale la sua data */
};
export const eNatale = () => { const c = chiesto(); return c === null ? meseInItalia() === 12 : c; };
const iscrivi = (f) => {
  const t = setInterval(f, 20000); document.addEventListener("visibilitychange", f); addEventListener("pageshow", f);
  return () => { clearInterval(t); document.removeEventListener("visibilitychange", f); removeEventListener("pageshow", f); };
};
export const useNatale = () => useSyncExternalStore(iscrivi, eNatale);

export const hrefNatale = (n) => "#natale/" + n;
/* si trovano anche con l'opera, l'autore e le parole del nome del file (i-natale-nicola-… → «nicola») */
export const cercaNatale = (lista, q) => {
  const k = norm(q);
  return lista.filter((l) => ["speciale natale", l.titolo, l.descrizione, l.opera.t, l.opera.a, String(l.nome || "").replace(/-artefatto\.html?$/i, "").replace(/-/g, " ")].some((x) => norm(x).includes(k)));
};
/* l'opera intera, o il ritaglio piccolo per schede e righe */
export const imgNatale = (l, piccola) => resolvePath(`assets/natale/${l.anno}${piccola ? "-m" : ""}.webp`);

/* ---------- le schede: opera, anno, domanda ---------- */
function Fila({ lista }) {
  return (
    <ul role="list" className="natale-fila" style={{ "--n": lista.length }}>
      {lista.map((l, i) => (
        <li key={l.anno} style={{ "--c": colore(l.anno) }}>
          <Accesa as="a" href={hrefNatale(l.anno)} className="natale-p lab-fig" ritardo={i * 89} data-vt={"n|" + l.anno}>
            <span className="u-img natale-img"><img src={imgNatale(l, true)} alt="" loading="lazy" decoding="async" /></span>
            <span className="natale-testo"><i>Anno {annoMeta(l.anno).rom}</i><b>{l.titolo}</b><span className="natale-riga">{l.descrizione}</span></span>
          </Accesa>
        </li>
      ))}
    </ul>
  );
}
/* le foto con licenza Creative Commons chiedono sempre autore e licenza */
const Crediti = ({ lista }) => {
  const cc = lista.filter((l) => !/^public domain|^pd/i.test(l.opera.lic));
  return cc.length > 0 && <p className="natale-crediti">Foto: {cc.map((l, i) => <React.Fragment key={l.anno}>{i > 0 && " · "}{l.opera.foto || l.opera.a}, <a href={l.opera.u} target="_blank" rel="noopener">{licenza(l.opera.lic)}</a></React.Fragment>)}</p>;
};

/* in home: il riquadro con tutte e cinque */
export function SpecialeNatale({ lista }) {
  const vivo = useNatale() && lista.length > 0;
  /* www.labirc.it/#natale porta qui (a dicembre) */
  useEffect(() => { if (!vivo || location.hash !== "#natale") return; const t = setTimeout(vaiAlNatale, 377); return () => clearTimeout(t); }, [vivo]);
  if (!vivo) return null;
  return (
    <section className="natale" id="speciale-natale" aria-labelledby="natale-t">
      <div className="natale-capo">
        <div><p className="nave-eb">Solo a dicembre</p><h2 id="natale-t">Speciale Natale</h2></div>
        <p>{lista.length === 5 ? "Cinque domande sul Natale, una per ogni anno di corso." : "Domande sul Natale, anno per anno."}</p>
      </div>
      <Fila lista={lista} />
      <Crediti lista={lista} />
    </section>
  );
}
/* l'invito nella prima schermata della home: scende fino al riquadro */
export function vaiAlNatale() {
  const e = document.getElementById("speciale-natale"), h = document.querySelector(".lab-app header"); if (!e) return;
  window.scrollTo({ top: e.getBoundingClientRect().top + scrollY - (h ? h.getBoundingClientRect().height : 68) - 13, behavior: fermo() ? "auto" : "smooth" });
}
export const InvitoNatale = () => <button type="button" className="natale-invito" onClick={vaiAlNatale}><span aria-hidden="true">✦</span> Speciale Natale</button>;

/* nella pagina dell'anno, prima delle unità: la lezione di quell'anno */
export function FasciaNatale({ lista, n }) {
  const vivo = useNatale(), l = lista.find((x) => String(x.anno) === String(n));
  if (!vivo || !l) return null;
  return (
    <Accesa as="a" href={hrefNatale(l.anno)} className="natale-fascia lab-fig" data-vt={"n|" + l.anno}>
      <span className="u-img natale-fascia-img"><picture><source media="(max-width: 720px)" srcSet={imgNatale(l, true)} /><img src={imgNatale(l)} alt="" decoding="async" ref={inquadra(l.opera.p)} /></picture></span>
      <span className="natale-fascia-testo"><i>Speciale Natale</i><b role="heading" aria-level="2">{l.titolo}</b><span className="natale-riga">{l.descrizione}</span><span className="natale-entra">Entra <span aria-hidden="true">→</span></span></span>
    </Accesa>
  );
}

/* ---------- la pagina di una lezione: si apre in ogni mese ---------- */
export function ArteNatale({ l }) {
  const id = "natale-" + l.anno;
  const vicino = () => { operaDiStagione(id, { ...l.opera, l: [], src: imgNatale(l) }); guarda(id, [id]); };
  return (
    <div className="arte arte--opera">
      <div className="arte-riquadro"><img data-hero src={imgNatale(l)} alt={l.opera.alt || l.opera.t} ref={inquadra(l.opera.p)} /></div>
      <button type="button" className="arte-gira" onClick={vicino} title={`${l.opera.t} · ${l.opera.a} · ${licenza(l.opera.lic)}`}><svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5" /><path d="M20 20l-4.2-4.2M11 8.4v5.2M8.4 11h5.2" /></svg><span className="arte-cred">{l.opera.t}</span></button>
    </div>
  );
}
/* il pulsante che apre la lezione: non lascia orme (niente avanzamento, niente «Riprendi da qui») */
export function ApriNatale({ l, apri }) {
  const act = azione(l);
  return (
    <div className="natale-apri">
      <Button onClick={() => (act.tipo === "visore" ? apri(act.href, { anno: l.anno, lezione: l.titolo, titolo: "Lezione interattiva" }, colore(l.anno)) : window.open(act.href, "_blank", "noopener"))}>Apri la lezione</Button>
      <span>Lezione interattiva · 45 minuti</span>
    </div>
  );
}
/* in fondo: il credito dell'opera e, solo a dicembre, le altre domande */
export function DopoNatale({ lista, l }) {
  const vivo = useNatale(), altre = lista.filter((x) => x !== l), o = l.opera;
  return (
    <>
      <p className="natale-crediti natale-crediti--pagina">Nell'immagine: {o.t} · {o.a} · {o.u ? <a href={o.u} target="_blank" rel="noopener">{licenza(o.lic)}, Wikimedia Commons</a> : licenza(o.lic)}</p>
      {vivo && altre.length > 0 && <section className="natale natale--altre" aria-labelledby="natale-t"><div className="natale-capo"><h2 id="natale-t">Le altre domande sul Natale</h2></div><Fila lista={altre} /><Crediti lista={altre} /></section>}
    </>
  );
}
