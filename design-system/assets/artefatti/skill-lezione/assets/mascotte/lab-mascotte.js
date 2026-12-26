/* Lab IRC — Mascotte 2D. Web component senza dipendenze.
   Uso: <script src="lab-mascotte.js"></script>  <lab-mascotte anno="1" size="89"></lab-mascotte>
   Attributi: anno 1–5 · size px (default 89) · aureola="false" · parla="false" · statica (niente occhi che seguono)
   · fumetto="sinistra" (il fumetto si apre verso sinistra: per le mascotte vicino al bordo destro)
   · fumetto="sotto" (si apre sotto la mascotte, allineato a destra: per le mascotte in cima alla pagina)
   Al clic saluta e dice una frase (niente A·M·D·G al 7° clic, per scelta del sito).
   Da JS: elemento.bubble('testo') mostra un fumetto (lo usa il kit degli artefatti): dura in proporzione al testo (2618–4181 ms) e si dissolve in 377 ms. */
(() => {
  const C = { 1: '#FF7A59', 2: '#4FB0FF', 3: '#A78BFA', 4: '#FB7BB5', 5: '#FBBF24' };
  const K = '#14131F';

  /* Smalto e filo d'oro (26/12/2026), come gli smalti delle lezioni: la luce viene dall'alto a sinistra, lo smalto è più fondo
     contro il filo, il filo ha un'ombra sotto e un riflesso sopra. Forme, visi e proporzioni sono quelli di sempre.
     Solo sfumature, niente filtri: leggere sul telefono, nitide in stampa. [data-fine] = dettagli che sotto i 45 px spariscono. */
  const SMALTI = {   /* luce, chiaro, pieno, fondo */
    1: ['#FFC29E', '#FF865C', '#EE5530', '#A92C13'], 2: ['#D2EEFF', '#7CC8FF', '#2E90EE', '#0F54B0'], 3: ['#DACEFF', '#A78BFA', '#7347DD', '#40219A'],
    4: ['#FFC6DF', '#FB7BB5', '#DD4287', '#901852'], 5: ['#FFEBA8', '#FBC02D', '#E6960F', '#95580A'], terre: ['#9BEBBE', '#31C487', '#0E8A58', '#07522F'] };
  const tappe = l => l.map(([o, c, a]) => `<stop offset="${o}" stop-color="${c}"${a === undefined ? '' : ` stop-opacity="${a}"`}/>`).join('');
  const lin = (id, x1, y1, x2, y2, l) => `<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}">${tappe(l)}</linearGradient>`;
  const rad = (id, x, y, r, l) => `<radialGradient id="${id}" gradientUnits="userSpaceOnUse" cx="${x}" cy="${y}" r="${r}">${tappe(l)}</radialGradient>`;
  const smalto = (id, k, x, y, r) => rad(id, x, y, r, SMALTI[k].map((c, i) => [[0, .36, .76, 1][i], c]));
  const ritaglio = (id, d) => `<clipPath id="${id}"><path d="${d}"/></clipPath>`;
  const comuni = u => lin(u + 'o', 22, 14, 118, 138, [[0, '#FFE9AE'], [.2, '#EEC466'], [.4, '#C98C2C'], [.55, '#F6D98E'], [.73, '#D59E3B'], [.89, '#96621B'], [1, '#DFB154']])
    + lin(u + 'l', 50, 52, 80, 104, [[0, '#fff', .7], [.5, '#fff', .15], [1, '#fff', 0]]);
  const tratto = (d, c, w, a) => `<path d="${d}" fill="none" stroke="${c}"${a ? ` stroke-opacity="${a}"` : ''} stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
  const filo = (u, d, w = 3) => tratto(d, '#2B1503', +(w + 1.5).toFixed(1), .62) + tratto(d, `url(#${u}o)`, w) + `<g transform="translate(-.45 -.5)">${tratto(d, '#FFF6D8', +(w * .28).toFixed(2), .6)}</g>`;
  const orlo = d => [13, 9.5, 6.5, 4].map(w => tratto(d, '#1A0710', w, .08)).join('');
  const orloTondo = (u, r) => rad(u + 'r', 72, 89, r, [[.72, '#1A0710', 0], [1, '#1A0710', .36]]);
  const tondo = (x, y, r) => `M${x - r} ${y} A${r} ${r} 0 1 1 ${x + r} ${y} A${r} ${r} 0 1 1 ${x - r} ${y} Z`;
  const palla = (x, y, r) => `<circle cx="${x}" cy="${y}" r="${r + .8}" fill="#2B1503" fill-opacity=".62"/><circle cx="${x}" cy="${y}" r="${r}" fill="#E2AF4C"/><circle cx="${x - 1}" cy="${y - 1.1}" r="1.2" fill="#FFF6D8"/>`;
  const lustro = (u, r) => { const a = r - 4, q = +(a * .72 + 9).toFixed(1); return `<path d="M${72 - a} 91 A${a} ${a} 0 0 1 ${(72 + a * .35).toFixed(1)} ${(89 - a * .937).toFixed(1)} A${q} ${q} 0 0 0 ${72 - a} 91 Z" fill="url(#${u}l)"/>`; };
  const eyes = pts => `<g data-occhi="">${pts.map(([x, y]) => `<ellipse cx="${x}" cy="${y}" rx="3.4" ry="5.5" fill="${K}"/><circle data-luce="" cx="${x - 1}" cy="${y - 2}" r="1.35" fill="#fff"/>`).join('')}</g>`;
  const smile = d => tratto(d, K, 2.5);
  const HALO = u => `<circle cx="72" cy="72" r="68" fill="none" stroke="url(#${u}o)" stroke-width="1" stroke-opacity=".6"/>`;

  /* le due foglie di Semino, girate a −34° e −146°: contorno, metà in luce, nervo, vene */
  const FOGLIE = [-34, -146].map(g => {
    const c = Math.cos(g * Math.PI / 180), s = Math.sin(g * Math.PI / 180), p = (x, y) => `${(72 + x * c - y * s).toFixed(1)} ${(37 + x * s + y * c).toFixed(1)}`, k = g === -34 ? -1 : 1;
    return [`M${p(0, 0)} Q${p(17, -14)} ${p(35, 0)} Q${p(17, 14)} ${p(0, 0)} Z`, `M${p(0, 0)} Q${p(17, 14 * k)} ${p(35, 0)} Z`, `M${p(3, 0)} L${p(29, 0)}`,
      `M${p(15, -5.5)} L${p(10, 0)} L${p(15, 5.5)} M${p(23.5, -4.5)} L${p(18, 0)} L${p(23.5, 4.5)}`];
  });
  /* le squame di Ichthy: quattro file sfalsate, sempre più piccole verso la coda */
  let SQUAME = '';
  for (let i = 0; i < 4; i++) for (let j = -3; j <= 3; j++) { const r = +(5.4 - i * .5).toFixed(1); SQUAME += `M${(74.5 + i * 6.6).toFixed(1)} ${(89 + j * r * 2 + (i % 2 ? r : 0) - r).toFixed(1)}a${(r * .95).toFixed(1)} ${r} 0 0 1 0 ${(2 * r).toFixed(1)}`; }

  const BODY = {
    1: u => { const g = tondo(72, 89, 34), arancio = [[0, '#B5330F'], [.5, '#F2682E'], [1, '#FFB24A']];
      return `<defs>${comuni(u)}${smalto(u + 's', 1, 60, 74, 54)}${orloTondo(u, 34)}${lin(u + 'a', 72, 37, 101, 17, arancio)}${lin(u + 'b', 72, 37, 43, 17, arancio)}</defs>
      ${filo(u, 'M72 58 V39', 6.6)}${tratto('M72 58 V39', '#EE5530', 3.6)}
      ${FOGLIE.map(([giro, luce, nervo, vene], i) => `<path d="${giro}" fill="url(#${u}${'ab'[i]})"/><path d="${luce}" fill="#fff" fill-opacity=".17"/>${filo(u, giro, 2.5)}${filo(u, nervo, 1.1)}<g data-fine="">${tratto(vene, '#F3D283', .9, .8)}</g>`).join('')}
      <path d="${g}" fill="url(#${u}s)"/><path d="${g}" fill="url(#${u}r)"/>${lustro(u, 34)}${filo(u, g)}${eyes([[61.5, 85], [82.5, 85]])}${smile('M66 99 Q72 104 78 99')}`; },
    2: u => { const coda = 'M95 89 L123 67 Q114 89 123 111 Z', g = 'M21 89 A47 47 0 0 1 102 89 A47 47 0 0 1 21 89 Z';
      return `<defs>${comuni(u)}${smalto(u + 's', 2, 46, 74, 46)}${lin(u + 't', 70, 66, 100, 108, [[0, '#4FB0FF'], [.45, '#1E72DA'], [1, '#0B3F98']])}${lin(u + 'c', 95, 89, 124, 80, [[0, '#0D47A8'], [1, '#6CC0FF']])}${ritaglio(u + 'q', g)}</defs>
      <path d="${coda}" fill="url(#${u}c)"/>${filo(u, 'M103 87 L114.5 78.5 M104 89 H112.5 M103 91 L114.5 99.5', 1.1)}${filo(u, coda, 2.8)}
      <path d="${g}" fill="url(#${u}s)"/><g clip-path="url(#${u}q)"><path d="M67 60 Q78 89 67 118 H110 V60 Z" fill="url(#${u}t)"/><path data-fine="" d="${SQUAME}" fill="#fff" fill-opacity=".07" stroke="#F3D283" stroke-opacity=".78" stroke-width=".95" stroke-linecap="round"/>${orlo(g)}
      <path d="M27 86 A47 47 0 0 1 92 78 A60 60 0 0 0 27 86 Z" fill="url(#${u}l)"/></g>${filo(u, 'M67.6 70.5 Q77 89 67.6 107.5', 2)}${filo(u, g)}${eyes([[43, 84]])}${smile('M32 94 Q36.5 97.8 41 94.4')}`; },
    3: u => { const randa = 'M78 25 Q101 50 112 81 H78 Z', fiocco = 'M66 46 Q52 62 45 81 H66 Z', g = 'M18 89 H126 Q120 112 102 120 H42 Q24 112 18 89 Z';
      return `<defs>${comuni(u)}${smalto(u + 's', 3, 56, 88, 64)}${lin(u + 'a', 78, 30, 112, 84, [[0, '#F0EAFF'], [.5, '#C3AEFF'], [1, '#8257E6']])}${lin(u + 'b', 66, 46, 46, 84, [[0, '#C9B6FF'], [1, '#6B3FD6']])}${lin(u + 'g', 72, 90, 72, 104, [[0, '#fff', .34], [1, '#fff', 0]])}${ritaglio(u + 'q', g)}</defs>
      ${filo(u, 'M72 89 V21', 4)}${filo(u, 'M72 5 V18 M66 10 H78')}
      <path d="${randa}" fill="url(#${u}a)" fill-opacity=".94"/><path d="M78 25 Q90 52 90 81 H78 Z" fill="#fff" fill-opacity=".24"/><g data-fine="">${filo(u, 'M78 45 H92.5 M78 63 H104', 1.1)}</g>${filo(u, randa, 2.6)}
      <path d="${fiocco}" fill="url(#${u}b)" fill-opacity=".94"/><g data-fine="">${filo(u, 'M66 63 H53.5', 1.1)}</g>${filo(u, fiocco, 2.6)}
      <path d="${g}" fill="url(#${u}s)"/><g clip-path="url(#${u}q)">${orlo(g)}<path d="M18 89 H126 L121 104 H23 Z" fill="url(#${u}g)"/></g>${filo(u, g)}${filo(u, 'M17 89 H127', 5)}${eyes([[61.5, 102], [82.5, 102]])}${smile('M67 111 Q72 115 77 111')}`; },
    4: u => `<defs>${comuni(u)}${smalto(u + 's', 4, 58, 72, 58)}${orloTondo(u, 42)}${lin(u + 'a', 66, 89, 78, 89, [[.5, '#FFFDF6'], [.5, '#E4D3C4']])}${lin(u + 'b', 66, 89, 78, 89, [[.5, '#8A1A50'], [.5, '#4E0A2C']])}</defs>
      ${filo(u, tondo(72, 29, 6))}${filo(u, 'M68.5 38.5 H75.5', 7)}
      <circle cx="72" cy="89" r="44" fill="url(#${u}s)"/><circle cx="72" cy="89" r="42" fill="url(#${u}r)"/>${lustro(u, 43)}
      ${filo(u, tondo(72, 89, 44), 6.6)}<circle cx="72" cy="89" r="41.6" fill="none" stroke="#6B3D0A" stroke-opacity=".55" stroke-width=".8"/>
      ${filo(u, tondo(72, 89, 28), 1.2)}${tratto('M72 53.5 V58 M72 120 V124.5 M36.5 89 H41 M103 89 H107.5', '#FFFDF6', 2.6)}
      <g data-ago="" stroke="#C98C2C" stroke-width=".9" stroke-linejoin="round"><path d="M72 62 L77.4 89 L66.6 89 Z" fill="url(#${u}a)"/><path d="M72 116 L77.4 89 L66.6 89 Z" fill="url(#${u}b)"/></g>${palla(72, 89, 3.7)}`,
    5: u => { const g = tondo(72, 89, 42), terre = 'M26 64 C38 58 50 64 48 75 C46 84 38 86 41 96 C44 105 37 112 28 108 L20 100 V70 Z M76 49 C90 45 106 52 114 64 C106 70 97 65 93 72 C86 71 79 63 76 56 Z M96 106 C104 101 114 106 112 115 C105 122 95 117 96 106 Z M48 124 C60 117 78 119 88 128 C78 136 58 136 48 124 Z';
      return `<defs>${comuni(u)}${smalto(u + 's', 5, 58, 72, 60)}${smalto(u + 'v', 'terre', 56, 66, 74)}${orloTondo(u, 42)}${ritaglio(u + 'q', g)}</defs>
      ${filo(u, 'M92.3 42.2 A51 51 0 0 1 51.7 135.8', 3.2)}
      <path d="${g}" fill="url(#${u}s)"/><g clip-path="url(#${u}q)"><path d="${terre}" fill="url(#${u}v)"/>${filo(u, terre, 1.5)}</g><path d="${g}" fill="url(#${u}r)"/>${lustro(u, 42)}${filo(u, g)}
      ${palla(92.3, 42.2, 3.8)}${palla(51.7, 135.8, 3.8)}${eyes([[61.5, 87], [82.5, 87]])}${smile('M66 100 Q72 105 78 100')}`; },
  };

  const INFO = {
    1: { nome: 'Semino', frasi: ['Ogni grande albero è stato un seme.', 'Da dove vengo? Bella domanda!', 'In principio… c’era una domanda.'] },
    2: { nome: 'Ichthy', frasi: ['ΙΧΘΥΣ: Gesù Cristo, Figlio di Dio, Salvatore.', 'I primi cristiani mi disegnavano in segreto.', 'Venite dietro a me! (Mc 1,17)'] },
    3: { nome: 'Navicella', frasi: ['Duc in altum! Prendi il largo. (Lc 5,4)', 'Duemila anni di mare… e ancora a galla.', 'Tempesta? Non temete!'] },
    4: { nome: 'Bussolina', frasi: ['La coscienza è la mia bussola.', 'E la tua, dove punta?', 'Libertà non è andare ovunque: è sapere dove.'] },
    5: { nome: 'Terra', frasi: ['Laudato si’! Custodisci la casa comune.', 'Tutto è connesso.', 'Il futuro comincia adesso.'] },
  };

  let uidN = 0;
  function svg(n, { aureola = true, uid = 'lab-m' + (++uidN) } = {}) {
    n = C[n] ? +n : 1;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 144 144" role="img" aria-label="${INFO[n].nome}" style="overflow:visible">${aureola ? HALO(uid) : ''}${BODY[n](uid)}</svg>`;
  }
  window.LabMascotte = { svg, INFO, COLORI: C };

  if (typeof customElements === 'undefined' || customElements.get('lab-mascotte')) return;
  const reduce = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

  class El extends HTMLElement {
    static get observedAttributes() { return ['anno', 'size', 'aureola']; }
    connectedCallback() {
      if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
      this.render();
      this.clicks = 0;
      this.onMove = e => this.look(e);
      if (!this.hasAttribute('statica')) { addEventListener('mousemove', this.onMove); this.blinkLoop(); }
    }
    disconnectedCallback() { removeEventListener('mousemove', this.onMove); clearTimeout(this.bt); clearTimeout(this.bt2); clearTimeout(this.mt); clearTimeout(this.mt2); }
    attributeChangedCallback() { if (this.shadowRoot) this.render(); }
    render() {
      const n = +this.getAttribute('anno') || 1, s = +this.getAttribute('size') || 89;
      this.n = C[n] ? n : 1;
      this.shadowRoot.innerHTML = `<style>
        :host{display:inline-block;position:relative;width:${s}px;height:${s}px;line-height:0;cursor:pointer;vertical-align:middle}
        .m{display:block;width:100%;height:100%;transition:transform 610ms cubic-bezier(.16,1,.3,1)}
        :host(:hover) .m{transform:translateY(-5px) rotate(-5deg);transition-duration:233ms}
        :host(:active) .m{transform:scale(.94)}
        svg{width:100%;height:100%}${s < 45 ? '[data-fine]{display:none}' : ''}
        [data-occhi]{transition:transform 144ms linear}
        .b{position:absolute;left:50%;bottom:calc(100% + 8px);transform:translateX(-50%);width:max-content;max-width:189px;z-index:20;pointer-events:none;
          background:var(--lab-surface,#1E1C2E);color:var(--lab-ink,#ECEAF5);border:1px solid var(--lab-oro,#E3C27A);border-radius:13px;padding:8px 13px;
          font:500 13px/1.4 var(--lab-font-body,'Figtree',system-ui,sans-serif);text-align:left;box-shadow:var(--lab-shadow,0 8px 21px rgba(0,0,0,.3));animation:r 377ms cubic-bezier(.16,1,.3,1) both}
        @keyframes r{from{opacity:0;transform:translate(-50%,8px)}}
        :host([fumetto="sinistra"]) .b{left:auto;right:0;transform:none;animation-name:r2}
        @keyframes r2{from{opacity:0;transform:translateY(8px)}}
        :host([fumetto="sotto"]) .b{left:auto;right:0;bottom:auto;top:calc(100% + 8px);transform:none;animation-name:r3}
        @keyframes r3{from{opacity:0;transform:translateY(-8px)}}
        .b.via{animation:via 377ms cubic-bezier(.16,1,.3,1) forwards}
        @keyframes via{to{opacity:0;transform:translate(-50%,5px)}}
        :host([fumetto="sinistra"]) .b.via{animation-name:via2}
        @keyframes via2{to{opacity:0;transform:translateY(5px)}}
        :host([fumetto="sotto"]) .b.via{animation-name:via3}
        @keyframes via3{to{opacity:0;transform:translateY(-5px)}}
        @media (prefers-reduced-motion:reduce){.m,.b,[data-occhi]{transition:none;animation:none}.b.via{animation:none;opacity:0}}
      </style><span class="m">${svg(this.n, { aureola: this.getAttribute('aureola') !== 'false' })}</span>`;
      this.shadowRoot.querySelector('.m').onclick = e => this.click(e);
      this.occhi = [...this.shadowRoot.querySelectorAll('[data-occhi]')];
      this.ago = this.shadowRoot.querySelector('[data-ago]');
    }
    look(e) {
      if (this.raf) return;
      this.raf = requestAnimationFrame(() => {
        this.raf = null;
        const r = this.getBoundingClientRect();
        const x = e.clientX - (r.left + r.width / 2), y = e.clientY - (r.top + r.height * .6);
        const d = Math.hypot(x, y) || 1, k = Math.min(1, d / 144);
        this.occhi.forEach(g => g.setAttribute('transform', `translate(${(x / d * 1.6 * k).toFixed(2)} ${(y / d * 1.6 * k).toFixed(2)})`));
        if (this.ago) this.ago.setAttribute('transform', `rotate(${(Math.atan2(y, x) * 180 / Math.PI + 90).toFixed(1)} 72 89)`);
      });
    }
    blinkLoop() {
      if (reduce()) return;
      this.bt = setTimeout(() => {
        const set = (ry, v) => this.shadowRoot.querySelectorAll('[data-occhi] ellipse').forEach(el => el.setAttribute('ry', ry)) ||
          this.shadowRoot.querySelectorAll('[data-luce]').forEach(el => el.style.visibility = v);
        set(.8, 'hidden');
        this.bt2 = setTimeout(() => { set(5.5, 'visible'); this.blinkLoop(); }, 144);
      }, 2584 + Math.random() * 2584);
    }
    click(e) {
      e.preventDefault(); e.stopPropagation();
      this.clicks++;
      if (this.getAttribute('parla') === 'false') return;
      const i = INFO[this.n];
      this.bubble(this.clicks === 1 ? `Ciao, sono ${i.nome}!` : i.frasi[(this.clicks - 2) % i.frasi.length]);
    }
    bubble(t) {
      this.shadowRoot.querySelectorAll('.b').forEach(b => b.remove()); clearTimeout(this.mt); clearTimeout(this.mt2);
      if (!t) return;
      const b = document.createElement('span'); b.className = 'b'; b.textContent = t;
      this.shadowRoot.appendChild(b);
      /* resta in proporzione al testo (2618 ms fino a 30 caratteri, +55 ms a carattere, massimo 4181), poi si dissolve in 377 ms */
      const durata = Math.min(4181, 2618 + Math.max(0, t.length - 30) * 55);
      this.mt = setTimeout(() => { b.classList.add('via'); this.mt2 = setTimeout(() => b.remove(), 377); }, durata);
    }
  }
  customElements.define('lab-mascotte', El);
})();
