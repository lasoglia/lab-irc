/* =====================================================================
   La luce della cappella (hero della home).

   La cappella è un modello 3D calcolato una volta sola, con la luce di ogni
   vetrata in un'immagine a parte. Qui le immagini si sommano dal vivo: la luce
   vera è additiva, quindi alzare o abbassare una vetrata dà ESATTAMENTE quello
   che darebbe il calcolo intero (riflessi sul pavimento compresi), a costo zero.
   Niente librerie: un solo rettangolo e uno shader.
   ===================================================================== */
const VERT = `attribute vec2 p; varying vec2 v; void main(){ v = p*.5+.5; gl_Position = vec4(p,0.,1.); }`;
/* SOLA: il telefono, dove c'è solo il rosone. Niente vetrate e niente profondità (non c'è il mouse a spostare la scena): meno della metà dei conti per ogni punto, stessa immagine */
const FRAG = `
precision highp float;
varying vec2 v;
uniform sampler2D t0,t1,t6;                  /* 0 pietra · 1 prima vetrata, o il vetro fitto del rosone · 6 rosone */
#ifndef SOLA
uniform sampler2D t2,t3,t4,t5,t7;            /* 2–5 le altre vetrate · 7 profondità */
#endif
uniform float s[7], w[7], tempo, polvere;
uniform vec2 k, o, par, ris;
uniform vec3 sole;
uniform vec4 vetro; uniform float forma;     /* solo per SOLA. Il disco del rosone disegnato fitto: centro, raggio (in larghezza), guadagno */
uniform float petali[5]; uniform vec3 tinta; /* i dieci petali hanno i colori dei cinque anni, due per anno: quanto brilla ogni coppia, e di che colore è allora la luce sul muro */
vec3 L(sampler2D t, vec2 u, float q){ vec3 c = texture2D(t,u).rgb; return pow(c, vec3(2.2))*q; }
float h(vec2 p){ p = fract(p*vec2(123.34,456.21)); p += dot(p,p+45.32); return fract(p.x*p.y); }
float granelli(vec2 u, float n, float vel, float seme){
  vec2 g = u*vec2(n*ris.x/ris.y, n) + vec2(sin(tempo*.07+seme)*.6, -tempo*vel); vec2 c = floor(g), f = fract(g)-.5;
  float r = h(c+seme); vec2 q = vec2(h(c+seme+3.1), h(c+seme+7.7))-.5;
  q += .22*vec2(sin(tempo*.5+r*40.), cos(tempo*.38+r*31.));
  return smoothstep(.055,.0,length(f-q*.72)) * step(.62,r) * (.45+.55*sin(tempo*(.6+r)+r*50.));
}
void main(){
  vec2 a = vec2(v.x, 1.-v.y);
  vec2 u = a*k+o;
#ifndef SOLA
  float d = texture2D(t7, u).r;
  u -= par*(d-.24);                              /* il muro di fondo resta fermo, il pavimento scorre */
#endif
  u = clamp(u, .001, .999);
  vec3 c6 = L(t6,u,s[6]);
#ifdef SOLA
  vec2 g = vec2(u.x-vetro.x, (u.y-vetro.y)/forma)/vetro.z; float r = length(g), tutti = max(max(max(petali[0],petali[1]),max(petali[2],petali[3])),petali[4]);
  vec3 muro = c6*mix(vec3(1.), tinta, tutti)*(1.+(.9-.5*tutti)*smoothstep(1.15,2.1,r));
  if (r < .995) {                                                                                 /* il vetro si calcola solo dov'è: tre punti su dieci */
    float giro = atan(g.x,-g.y)/.6283185, n = floor(giro+.5), a = (giro-n)*.6283185, su = 0.;
    n = mod(n+10., 5.); for (int i=0; i<5; i++) { if (abs(n-float(i)) < .5) su = petali[i]; }     /* in senso orario dall'alto: I, II, III, IV, V e di nuovo da capo */
    su *= 1.-smoothstep(.335,.36,length(vec2(r*cos(a)-.665, abs(r*sin(a))+.226)));                /* la mandorla del petalo */
    vec3 fitto = mix(L(t1,g*.5+.5,vetro.w), c6*(vetro.w/s[6]), .28);                              /* un po' del vetro calcolato resta: è la luce che sborda sui piombi */
    c6 = mix(fitto*(1.-.42*tutti+1.5*su), muro, smoothstep(.975,.995,r));
  } else c6 = muro;
  vec3 c1 = c6*w[6];
#else
  vec3 c1 = L(t1,u,s[1])*w[1]+L(t2,u,s[2])*w[2]+L(t3,u,s[3])*w[3]+L(t4,u,s[4])*w[4]+L(t5,u,s[5])*w[5]+c6*w[6];
#endif
  vec3 x = L(t0,u,s[0])*w[0] + c1*sole;
  if (polvere > 0.) {
    float lum = clamp(dot(c1,vec3(.33))*3.2, 0., 1.);
    float g = granelli(a,17.,.013,1.)+.8*granelli(a,29.,.019,5.)+.6*granelli(a,46.,.024,9.);
    x += (c1*1.6+vec3(.02,.018,.014))*g*lum*polvere;
  }
  x = (x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);
  x = pow(clamp(x,0.,1.), vec3(1./2.2));
  x += (h(a*ris+fract(tempo))-.5)/255.*1.6;      /* contro le bande nei toni scuri */
  gl_FragColor = vec4(x,1.);
}`;

/* una prova sola per tutta la visita, e il contesto si libera subito: i browser ne tengono pochi aperti
   e spengono il più vecchio. Le scene 3D usano webgl2, alla cappella basta webgl */
let _webgl;
export const cePuoWebgl = () => {
  if (_webgl === undefined) {
    try { const c = document.createElement("canvas"), g = c.getContext("webgl2") || c.getContext("webgl"); _webgl = !!g; const e = g && g.getExtension("WEBGL_lose_context"); e && e.loseContext(); } catch (e) { _webgl = false; }
  }
  return _webgl;
};

/* come «object-fit: cover» con un punto da tenere in vista: serve allo shader e alle zone da toccare */
export function copri(w, h, iw, ih, fx, fy) {
  const rs = w / h, ri = iw / ih;
  const kx = rs > ri ? 1 : rs / ri, ky = rs > ri ? ri / rs : 1;
  return { kx, ky, ox: (1 - kx) * fx, oy: (1 - ky) * fy };
}

/* la luce del sole segue l'ora vera: alba rosata, giorno neutro, tramonto d'oro, notte di luna.
   Alba e tramonto sono quelli di Roma nel giorno di oggi (bastano latitudine e data): d'inverno il sole cala prima delle cinque, d'estate dopo le otto e mezza */
export function luceDellOra(data = new Date()) {
  const o = data.getHours() + data.getMinutes() / 60, gr = Math.PI / 180;
  const N = (data - new Date(data.getFullYear(), 0, 0)) / 864e5, decl = -23.44 * gr * Math.cos(2 * Math.PI * (N + 10) / 365);
  const mezzo = 12 - data.getTimezoneOffset() / 60 - 12.5 / 15, arco = Math.acos(-Math.tan(41.9 * gr) * Math.tan(decl)) / gr / 15 + .1, alba = mezzo - arco, tram = mezzo + arco;
  const sera = Math.min(tram + 2, 23), buio = Math.min(tram + 4, 23.9), N1 = [.84, .90, 1.10];
  const P = [[0, N1, 1.12], [alba - 1.5, [.88, .90, 1.06], 1.12], [alba, [1.18, .92, .86], 1.18], [alba + 2.3, [1.04, 1.0, .95], 1.32], [mezzo, [1, 1, 1], 1.42], [tram - 1.8, [1.08, .98, .86], 1.32], [tram, [1.26, .92, .68], 1.24], [sera, [.98, .88, 1.02], 1.16], [buio, N1, 1.12], [24, N1, 1.12]];
  let i = 0; while (i < P.length - 2 && o >= P[i + 1][0]) i++;
  const t = Math.min(1, Math.max(0, (o - P[i][0]) / (P[i + 1][0] - P[i][0])));
  const m = (a, b) => a + (b - a) * t;
  const nome = o < alba - 1 ? "notte" : o < alba + .75 ? "l'alba" : o < 12 ? "mattina" : o < 13 ? "mezzogiorno" : o < tram - .75 ? "pomeriggio" : o < tram + .6 ? "il tramonto" : o < 22.5 ? "sera" : "notte";
  return { colore: P[i][1].map((c, j) => m(c, P[i + 1][1][j])), forza: m(P[i][2], P[i + 1][2]), nome, testo: data.toLocaleTimeString("it-IT", { hour: "2-digit", minute: "2-digit" }) };
}

/* «nitida»: sul telefono il riquadro è piccolo e lo schermo molto fitto, quindi si disegna con più punti
   «taglio»: chi vuole mettere una parte precisa dell'immagine in un punto preciso del riquadro (il rosone del telefono) dà lui il ritaglio
   «vetro»: { src, x, y, r, q } il rosone disegnato fitto, al posto di quello dell'immagine: grande quasi quanto lo schermo, quello sarebbe sgranato
   «forza»: quanto pesano la pietra e il rosone
     Con il «vetro» la scena è quella del telefono, e lì la scheda grafica serve prima di tutto a scorrere: la luce si ferma mentre la pagina si muove,
     un tocco qualunque non la risveglia, si disegna al massimo quaranta volte al secondo e, se il telefono non ce la fa, con meno punti finché si muove
   «onPerso»: il sistema si è ripreso la memoria grafica (sul telefono capita tornando da un'altra app): chi usa la scena rimette l'immagine ferma */
export function accendiCappella(canvas, { base, scale, img, fuoco, giorno, fermo, nitida, taglio, vetro, forza, onPronta, onPerso }) {
  const sola = !!vetro;
  const gl = canvas.getContext("webgl", { alpha: false, antialias: false, depth: false, powerPreference: "low-power" });
  if (!gl) return null;
  const sh = (t, src) => { const x = gl.createShader(t); gl.shaderSource(x, src); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; };
  let P;
  try {
    P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, VERT)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, (sola ? "#define SOLA\n" : "") + FRAG)); gl.linkProgram(P);
    if (!gl.getProgramParameter(P, gl.LINK_STATUS)) return null;
  } catch (e) { return null; }
  gl.useProgram(P);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const a = gl.getAttribLocation(P, "p"); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
  const U = {}; ["k", "o", "par", "ris", "sole", "tempo", "polvere", "vetro", "forma", "tinta", "petali[0]", "s[0]", "w[0]"].forEach((n) => { U[n] = gl.getUniformLocation(P, n); });

  const nomi = [giorno ? "giorno" : "ambiente", "v1", "v2", "v3", "v4", "v5", "rosa", "prof"];
  const S = nomi.slice(0, 7).map((n) => scale[n] || 0);   /* una luce che in questa inquadratura non c'è vale zero */
  let vivo = true, pronta = false, raf = 0, visibile = true, ultimo = 0, t0 = performance.now();
  const peso = [1, 0, 0, 0, 0, 0, 0], meta = [1, .9, .9, .9, .9, .9, .9];
  const petali = [0, 0, 0, 0, 0], tinta = [1, 1, 1]; let petalo = 0;
  let hi = 0, dolce = false, mx = 0, my = 0, px = 0, py = 0, sole = [1, 1, 1], vicino = null;
  /* niente si muove da solo per più di cinque secondi: poi respiro e polvere si spengono piano (vita va a 0),
     il giro di disegno si ferma e riparte quando qualcuno muove il mouse o tocca */
  let vita = 0, veglia = 0;
  const FITTA = nitida ? 2.5 : 1.75; let fitta = FITTA, lenti = 0, ripresa = 0;   /* quanti punti per pixel; quanti fotogrammi in ritardo; l'attesa che lo scorrimento finisca */
  const sveglia = () => { veglia = performance.now() + 3700; avvia(); };

  const nero = new Uint8Array([0, 0, 0]);
  /* le immagini si aprono fuori dal filo della pagina (createImageBitmap): aprirle qui la bloccava proprio mentre si comincia a scorrere */
  const immagine = (src) => new Promise((ok, no) => { const im = new Image(); im.decoding = "async"; im.onload = () => ok(im); im.onerror = no; im.src = src; });
  const apri = (src) => (window.createImageBitmap && window.fetch ? fetch(src).then((r) => (r.ok ? r.blob() : Promise.reject())).then((b) => createImageBitmap(b, { premultiplyAlpha: "none", colorSpaceConversion: "none" })).catch(() => immagine(src)) : immagine(src));
  const carica = (n, i) => new Promise((ok, no) => {
    const metti = (im) => {
      if (!vivo) return ok();
      const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t);
      if (im) { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); im.close && im.close(); } else { gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, nero); }
      [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(([p, q]) => gl.texParameteri(gl.TEXTURE_2D, p, q));
      gl.uniform1i(gl.getUniformLocation(P, "t" + i), i); ok();
    };
    const conVetro = vetro && i === 1;   /* il posto della prima vetrata, che col rosone da solo non c'è */
    if (sola && i !== 0 && i !== 1 && i !== 6) return ok();
    if (i < 7 && !scale[n] && !conVetro) return metti(null);
    apri(conVetro ? vetro.src : base + n + ".webp").then(metti, no);
  });

  function misura() {
    const r = canvas.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, fitta);
    const w = Math.max(2, Math.min(2200, Math.round(r.width * d))), h = Math.max(2, Math.round(r.height * d * (w / Math.max(1, Math.round(r.width * d)))));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; gl.viewport(0, 0, w, h); }
    const c = (taglio && taglio()) || copri(w, h, img[0], img[1], fuoco[0], fuoco[1]);
    if (vetro) { gl.uniform4f(U.vetro, vetro.x, vetro.y, vetro.r, vetro.q * scale.rosa); gl.uniform1f(U.forma, img[0] / img[1]); }
    gl.uniform2f(U.k, c.kx, c.ky); gl.uniform2f(U.o, c.ox, c.oy); gl.uniform2f(U.ris, w, h);
  }
  function mete(t) {
    const respiro = (i) => (fermo ? 0 : vita * (.13 * Math.sin(t * .00042 + i * 1.7) + .07 * Math.sin(t * .00097 + i * 2.9)));   /* le nuvole passano */
    for (let i = 1; i <= 6; i++) {
      let m = (forza ? forza[1] : 1.12) + respiro(i);
      if (hi) m = i === hi ? (dolce ? 1.8 : 2.15) : i === 6 ? (dolce ? 1 : .46) : dolce ? .42 : .22;
      else if (vicino != null && i < 6) m += .5 * Math.max(0, 1 - Math.abs(vicino - i) * .9);
      meta[i] = m * (giorno ? .92 : 1);
    }
    meta[0] = giorno ? (hi && !dolce ? .74 : 1) : hi && !dolce ? .40 : forza ? forza[0] : .60;
  }
  function disegna(t) {
    if (!vivo || !pronta) return;
    const dt = Math.max(1, Math.min(200, t - ultimo)); ultimo = t;
    vita += ((t < veglia ? 1 : 0) - vita) * (1 - Math.exp(-dt / 420));
    mete(t);
    const q = fermo ? 1 : 1 - Math.exp(-dt / 210);
    for (let i = 0; i < 7; i++) peso[i] += (meta[i] - peso[i]) * q;
    px += (mx - px) * (fermo ? 1 : 1 - Math.exp(-dt / 260)); py += (my - py) * (fermo ? 1 : 1 - Math.exp(-dt / 260));
    if (vetro) {
      const p = fermo ? 1 : 1 - Math.exp(-dt / 150), c = vetro.colori[petalo - 1];
      for (let i = 0; i < 5; i++) petali[i] += ((i === petalo - 1 ? 1 : 0) - petali[i]) * p; if (c) for (let i = 0; i < 3; i++) tinta[i] += (c[i] - tinta[i]) * p;
      gl.uniform1fv(U["petali[0]"], petali); gl.uniform3f(U.tinta, tinta[0], tinta[1], tinta[2]);
    }
    gl.uniform1fv(U["s[0]"], S); gl.uniform1fv(U["w[0]"], peso);
    gl.uniform2f(U.par, fermo ? 0 : px * .034, fermo ? 0 : py * .020);
    gl.uniform3f(U.sole, sole[0], sole[1], sole[2]);
    gl.uniform1f(U.tempo, fermo ? 0 : (t - t0) / 1000); gl.uniform1f(U.polvere, fermo || giorno ? 0 : vita);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  const quieto = (t) => t >= veglia && vita < .004 && Math.abs(mx - px) < .002 && Math.abs(my - py) < .002 && peso.every((p, i) => Math.abs(meta[i] - p) < .002) && petali.every((p, i) => Math.abs((i === petalo - 1 ? 1 : 0) - p) < .004);
  const giro = (t) => {
    raf = 0; if (!vivo || !visibile || document.hidden) return;
    if (sola) {
      const dt = t - ultimo; if (dt < 22) { raf = requestAnimationFrame(giro); return; }
      if (dt > 58 && ++lenti > 5 && fitta > 1.3) { lenti = 0; fitta = Math.max(1.25, fitta * .7); misura(); }   /* un telefono in affanno: meno punti finché la luce si muove */
    }
    disegna(t); if (!quieto(t)) { raf = requestAnimationFrame(giro); return; }
    if (fitta < FITTA) { const f = fitta; fitta = FITTA; misura(); disegna(t); fitta = f; ridotta = true; }   /* da ferma è di nuovo nitida */
  };
  let ridotta = false;
  const avvia = () => { if (!vivo || !pronta || ripresa) return; if (fermo) disegna(performance.now()); else if (!raf) { if (ridotta) { ridotta = false; misura(); } ultimo = performance.now(); raf = requestAnimationFrame(giro); } };
  const scorre = () => { if (raf) { cancelAnimationFrame(raf); raf = 0; } else if (!ripresa) return; clearTimeout(ripresa); ripresa = setTimeout(() => { ripresa = 0; avvia(); }, 160); };   /* mentre la pagina scorre la luce aspetta */
  const io = "IntersectionObserver" in window ? new IntersectionObserver((es) => { visibile = es[es.length - 1].isIntersecting; avvia(); }) : null;
  const ro = "ResizeObserver" in window ? new ResizeObserver(() => { if (pronta) { misura(); disegna(performance.now()); } }) : null;
  const vis = () => avvia();
  if (onPerso) canvas.addEventListener("webglcontextlost", () => vivo && onPerso());
  document.addEventListener("visibilitychange", vis); sola ? addEventListener("scroll", scorre, { passive: true }) : addEventListener("pointerdown", sveglia, { passive: true });

  Promise.all(nomi.map(carica)).then(() => {
    if (!vivo) return;
    pronta = true; misura(); mete(performance.now()); io && io.observe(canvas); ro && ro.observe(canvas);
    if (fermo) for (let i = 0; i < 7; i++) peso[i] = meta[i];
    sveglia(); onPronta && onPronta();
  }).catch(() => { /* senza una luce resta l'immagine ferma, che c'è già */ });

  return {
    evidenzia(n, piano) { hi = n || 0; dolce = !!piano; avvia(); },   /* «piano»: una scelta che resta accesa, le altre vetrate si abbassano senza spegnersi */
    puntatore(x, y, v) { mx = x; my = y; vicino = v; sveglia(); },
    petalo(n) { petalo = n || 0; avvia(); },   /* i due petali del colore di un anno si accendono, gli altri si abbassano un poco */
    rimisura() { if (pronta) { misura(); avvia(); } },
    ora(l) { sole = l.colore.map((c) => c * l.forza); avvia(); },
    spegni() {
      vivo = false; cancelAnimationFrame(raf); io && io.disconnect(); ro && ro.disconnect(); document.removeEventListener("visibilitychange", vis); removeEventListener("pointerdown", sveglia); removeEventListener("scroll", scorre); clearTimeout(ripresa);
      const e = gl.getExtension("WEBGL_lose_context"); e && e.loseContext();
    },
  };
}
