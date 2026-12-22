/* =====================================================================
   La pagina miniata: l'iniziale in oro, uno smalto per ogni capitolo,
   il tralcio che separa. Ogni livello del sito ha il suo materiale: la
   cappella (home), la vetrata (anno), l'oggetto (unità), l'oro e lo
   smalto (lezione). Sono solo figure: i testi restano quelli del docente
   e chi ascolta la pagina non sente niente in più.
   Le figure le disegna grafica/smalti.py; quale va a quale capitolo sta
   in data/smalti.json (vedi immagini.js).
   ===================================================================== */
import React, { useState, useEffect, useRef } from "react";
import { urlSmalto, smaltiCapitoli, iniziale } from "./immagini.js";

const fermo = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

/* un tondo di smalto: il fondo ha il colore dell'anno, la figura sta sopra */
export function Smalto({ id, n, lato, piccolo, rit = 0, className = "" }) {
  const [no, setNo] = useState(0);   /* se manca la figura piccola si prova la grande; se manca anche quella resta il tondo */
  if (!id) return null;
  return (
    <span className={"smalto " + className} aria-hidden="true" style={{ "--l": lato ? lato + "px" : undefined, "--rit": rit + "ms", backgroundImage: `url("${urlSmalto("tondo-" + (n || 1))}")` }}>
      {no < 2 && <img src={urlSmalto(id, piccolo && !no)} alt="" loading="lazy" decoding="async" onError={() => setNo(piccolo && !no ? 1 : 2)} />}
    </span>
  );
}

/* la luce passa sull'oro una volta sola, quando il gruppo entra nello schermo */
export function useLuccica() {
  const ref = useRef(null), [vista, setVista] = useState(false);
  useEffect(() => {
    if (!ref.current || fermo() || !("IntersectionObserver" in window)) return;
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { setVista(true); io.disconnect(); } }, { threshold: .3 });
    io.observe(ref.current); return () => io.disconnect();
  }, []);
  return [ref, vista];
}

export const Tralcio = () => <img className="tralcio" src={urlSmalto("tralcio")} alt="" aria-hidden="true" width="1280" height="120" loading="lazy" decoding="async" />;

/* la prima lettera nel suo quadro di smalto. Finché la figura non arriva, e se non arriva, al suo posto si legge la lettera scritta */
export function Iniziale({ file, lettera, n }) {
  const [c, setC] = useState(false);
  return <span className={"iniziale" + (c ? "" : " iniziale--attesa")} style={{ backgroundImage: `url("${urlSmalto("quadro-" + n)}")` }}><b>{lettera}</b><img src={urlSmalto("iniziale-" + file)} alt="" decoding="async" onLoad={() => setC(true)} /></span>;
}

/* l'apertura del fascicolo, con la prima lettera miniata. Chi ascolta la sente intera */
export function Apertura({ testo, n }) {
  const i = iniziale(testo);
  if (!i) return <p className="apertura">{testo}</p>;
  return (
    <p className="apertura">
      <span className="lab-sr">{testo}</span>
      <span aria-hidden="true"><Iniziale key={i.file} file={i.file} lettera={testo.slice(0, testo.length - i.resto.length).trim()} n={n} />{i.resto}</span>
    </p>
  );
}

/* i capitoli del fascicolo: su un filo d'oro, ognuno con il suo smalto */
export function Capitoli({ sch, n, uda, lezione, stretto }) {
  const [ref, vista] = useLuccica();
  const id = smaltiCapitoli(n, uda, lezione, sch.c);
  return (
    <ol ref={ref} className={"capitoli" + (vista ? " capitoli--vista" : "")} role="list" tabIndex={stretto && sch.c.length > 2 ? 0 : undefined} aria-label="I capitoli del fascicolo">
      {sch.c.map((c, i) => (
        <li key={i}>
          <Smalto id={id[i]} n={n} rit={i * 144} />
          <span className="cap-t"><i aria-hidden="true">{i + 1}</i><b>{c}</b></span>
        </li>
      ))}
    </ol>
  );
}

/* la fila di gemme accanto a una lezione, nell'elenco dell'unità: che cosa c'è dentro, a colpo d'occhio */
export function Gemme({ sch, n, uda, lezione }) {
  const id = smaltiCapitoli(n, uda, lezione, sch.c);
  return <span className="gemme" aria-hidden="true">{id.slice(0, 9).map((x, i) => <Smalto key={i} id={x} n={n} piccolo lato={34} />)}</span>;
}
