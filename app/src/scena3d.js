/* =====================================================================
   Le scene in tre dimensioni del Lab (three.js). Questo file si scarica
   SOLO quando serve: l'oggetto di un'unità, il museo, le tre scene delle
   lezioni di prova. Ogni funzione restituisce { spegni() }.
   ===================================================================== */
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";

const ANNO = { 1: 0xff7a59, 2: 0x4fb0ff, 3: 0xa78bfa, 4: 0xfb7bb5, 5: 0xfbbf24 };
const fermo = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const mix = (a, b, t) => a + (b - a) * t;
const rampa = (a, b, x) => Math.max(0, Math.min(1, (x - a) / (b - a)));

/* ---------- il palco: tela, misura, giro di disegno (solo quando serve), fine ----------
   onPerso: il sistema si è ripreso la memoria grafica (sul telefono capita tornando da un'altra app):
   chi usa la scena può rimettere l'immagine ferma. Se la memoria torna, la scena si ridisegna da sola:
   ciò che era stato calcolato sulla scheda grafica (i riflessi) lo rifanno le funzioni in «rifai». */
function palco(el, { alpha = true, fov = 30, dprMax = 2, toni = THREE.AgXToneMapping, esposizione = 1, onPerso } = {}) {
  let r;
  try { r = new THREE.WebGLRenderer({ antialias: true, alpha, powerPreference: "low-power" }); } catch (e) { return null; }
  r.toneMapping = toni; r.toneMappingExposure = esposizione;
  const c = r.domElement; c.className = "scena-tela"; c.setAttribute("aria-hidden", "true"); el.prepend(c);
  const s = new THREE.Scene(), cam = new THREE.PerspectiveCamera(fov, 1, .05, 400);
  let vivo = true, raf = 0, vista = true, perso = false, rinata = false, prec = 0; const passi = [], misure = [], rifai = [];
  /* z: sulla LIM la pagina è ingrandita, e la tela va disegnata altrettanto più fitta */
  const misura = () => { const w = el.clientWidth || 2, h = el.clientHeight || 2, z = el.getBoundingClientRect().width / (el.offsetWidth || 1), d = Math.min((window.devicePixelRatio || 1) * (z > 1.05 ? z : 1), dprMax); if (r.getPixelRatio() !== d) r.setPixelRatio(d); r.setSize(w, h, false); cam.aspect = w / h; misure.forEach((f) => f(w, h)); cam.updateProjectionMatrix(); chiedi(); };
  const giro = (t) => {
    raf = 0; if (!vivo || !vista || perso || document.hidden) return;
    const dt = Math.min(.05, (t - (prec || t)) / 1000); prec = t; let ancora = false;
    passi.forEach((f) => { if (f(dt, t / 1000)) ancora = true; });
    r.render(s, cam); if (ancora) raf = requestAnimationFrame(giro); else prec = 0;
  };
  const chiedi = () => { if (vivo && !raf) raf = requestAnimationFrame(giro); };
  const io = new IntersectionObserver((es) => { vista = es[es.length - 1].isIntersecting; prec = 0; if (vista) chiedi(); }); io.observe(el);   /* se arrivano più avvisi insieme vale l'ultimo */
  const ro = new ResizeObserver(misura); ro.observe(el);
  const vis = () => { prec = 0; chiedi(); }; document.addEventListener("visibilitychange", vis);
  c.addEventListener("webglcontextlost", () => { if (!vivo) return; perso = true; onPerso && onPerso(); });
  c.addEventListener("webglcontextrestored", () => { if (!vivo) return; perso = false; rinata = true; prec = 0; rifai.forEach((f) => f()); misura(); });
  return {
    r, s, cam, c, passi, misure, rifai, chiedi, misura, vivo: () => vivo,
    spegni() {
      vivo = false; cancelAnimationFrame(raf); io.disconnect(); ro.disconnect(); document.removeEventListener("visibilitychange", vis);
      /* dopo un ripristino i pezzi della memoria vecchia non si possono più cancellare uno a uno: ci pensa la chiusura del contesto */
      if (!rinata) s.traverse((o) => { if (o.geometry) o.geometry.dispose(); (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => { if (!m) return; ["map", "alphaMap", "envMap"].forEach((k) => m[k] && m[k].dispose()); m.dispose(); }); });
      r.dispose(); r.forceContextLoss(); c.remove();
    },
  };
}
/* trascinare per girare: funziona con mouse, dito e frecce; in verticale la pagina continua a scorrere */
function gira(el, P, { yaw = 0, pitch = 0, su = [-.2, .5], suCambio, soloY = false, tasti = true }) {
  const v = { yaw, pitch, vy: 0, vp: 0, preso: false, toccato: false }; let x = 0, y = 0;
  const giu = (e) => { v.preso = true; v.toccato = true; x = e.clientX; y = e.clientY; el.setPointerCapture && el.setPointerCapture(e.pointerId); el.classList.add("scena--presa"); };
  const mv = (e) => { if (!v.preso) return; const dx = e.clientX - x, dy = e.clientY - y; x = e.clientX; y = e.clientY; v.vy = dx * .0085; v.yaw += v.vy; if (!soloY) { v.pitch = Math.max(su[0], Math.min(su[1], v.pitch + dy * .005)); } suCambio && suCambio(); P.chiedi(); };
  const via = () => { v.preso = false; el.classList.remove("scena--presa"); P.chiedi(); };
  const k = (e) => { const d = { ArrowLeft: -.18, ArrowRight: .18 }[e.key]; if (d) { v.toccato = true; v.vy = d * .5; P.chiedi(); e.preventDefault(); } };
  el.addEventListener("pointerdown", giu); el.addEventListener("pointermove", mv); el.addEventListener("pointerup", via); el.addEventListener("pointercancel", via); tasti && el.addEventListener("keydown", k);
  v.passo = (dt) => { if (!v.preso) { v.yaw += v.vy; v.vy *= Math.exp(-dt * 3.2); } return v.preso || Math.abs(v.vy) > .0004; };
  v.togli = () => { el.removeEventListener("pointerdown", giu); el.removeEventListener("pointermove", mv); el.removeEventListener("pointerup", via); el.removeEventListener("pointercancel", via); el.removeEventListener("keydown", k); };
  return v;
}
/* da che distanza, e mirando quanto più in basso, un modello sta tutto nel riquadro mentre gira su se stesso.
   punti: [distanza dall'asse, altezza]; inc: quanto si guarda dall'alto. Restituisce [distanza, mira] */
function dentro(punti, inc, cam) {
  if (!punti.length) return [12, 0]; const n = Math.sin(inc), c = Math.cos(inc), m = cam.fov * Math.PI / 360 * .95, l = Math.tan(m) * cam.aspect;
  for (let d = Math.max(...punti.map(([r, y]) => r + Math.abs(y))) * 1.1; ; d *= 1.01) {
    let su = 0, giu = 0, lato = 0;
    punti.forEach(([r, y]) => { const D = d - y * n; su = Math.max(su, Math.atan((y * c + r * n) / (D + r * c))); giu = Math.min(giu, Math.atan((y * c - r * n) / (D - r * c))); lato = Math.max(lato, r / Math.sqrt(D * D - r * r * c * c)); });
    if (((su - giu) / 2 < m && lato < l) || d > 200) return [d, (su + giu) / 2];
  }
}
function ambiente(P, forza = .5) { const g = new THREE.PMREMGenerator(P.r); P.s.environment = g.fromScene(new RoomEnvironment(), .04).texture; P.s.environmentIntensity = forza; g.dispose(); }
function alone(colore = "#ffffff", duro = .0) {
  const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"), g = x.createRadialGradient(64, 64, 128 * duro * .5, 64, 64, 64);
  g.addColorStop(0, colore); g.addColorStop(.4, colore + "88"); g.addColorStop(1, colore + "00"); x.fillStyle = g; x.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

/* =====================================================================
   1 · L'oggetto dell'unità: il modello vivo sopra la nicchia già calcolata.
   Camera, lampade e curva dei colori sono quelle del calcolo in Blender
   (grafica/oggetti.py), così il modello prende il posto dell'immagine
   senza che si veda il cambio.
   ===================================================================== */
/* i numeri sono stati cercati confrontando i pixel del modello con quelli dell'immagine calcolata */
export const LUCE = { esp: .7, pot: 1.05, gua: [.95, .94, .93], sat: 1.6, key: 1, lato: 1, fronte: 1, retro: 1, env: .12, envMet: .85, muro: .10, piano: .35, ombra: .2, contatto: .45, grana: 1, emis: 1.7 };
const LAMPADE = [   /* posto (x, z, -y di Blender), watt, lati, tinta: quanto prende il colore dell'anno */
  { k: "key", p: [-2.6, 3.4, 3.3], v: [0, .8, 0], w: 260, l: [1.5, 1.5], c: [1, .90, .76], ombra: 1024 },
  { k: "lato", p: [3.4, 2.6, -.4], v: [0, .9, 0], w: 240, l: [.7, 2.6], t: .80, ombra: 512 },
  { k: "fronte", p: [0, 1, 6], v: [0, .8, 0], w: 34, l: [5, 2.4], c: [.70, .78, 1] },
  { k: "retro", p: [-2.9, 1.8, -1.7], v: [0, 1, 0], w: 110, l: [.5, 2.2], t: .55 },
];
const TINTA = { 1: [1, .195, .10], 2: [.08, .43, 1], 3: [.39, .26, .96], 4: [.96, .20, .46], 5: [.96, .52, .02] };
const GRANA = { ottone: .12, oro: .06, bronzo: .3, ferro: .35, rame: .2, pietra: .5, pietrascura: .5, marmo: .18, roccia: .9, legno: .55, legnochiaro: .45, legnoscuro: .5, cuoio: .3, nero: .1, carta: .15, papiro: .45, tela: .25, rosso: .15, blu: .15, ceramica: .12, terracotta: .3, pane: .6, foglia: .2, fogliachiara: .15, erba: .5, petalo: .15, petalo2: .1, cera: .05, giove: .35, scheda: .1 };

/* la curva «AgX» di three più il contrasto del look usato in Blender */
let _curva = false;
function curva() {
  if (_curva) return; _curva = true; const K = THREE.ShaderChunk, F = K.tonemapping_pars_fragment, a = /vec3 AgXToneMapping\([\s\S]*?\n\}/.exec(F), vuota = "vec3 CustomToneMapping( vec3 color ) { return color; }";
  if (!a || !F.includes(vuota)) return;
  /* look nello spazio dello schermo: potenza, guadagno per canale e saturazione */
  const n = (x) => x.toFixed(4), look = `color = clamp( color, 0.0, 1.0 ); color = pow( color, vec3( ${n(LUCE.pot)} ) ) * vec3( ${LUCE.gua.map(n).join(", ")} ); color = clamp( mix( vec3( dot( color, vec3( .2126, .7152, .0722 ) ) ), color, ${n(LUCE.sat)} ), 0.0, 1.0 );\n`, m = "color = AgXOutsetMatrix * color;";
  K.tonemapping_pars_fragment = F.replace(vuota, a[0].replace("AgXToneMapping", "CustomToneMapping").replace(m, m + "\n" + look));
}
/* la grana di pietra, legno e metallo: un rumore nello spazio dell'oggetto, come nel materiale di Blender */
function grana(mat, nome) {
  const g = (GRANA[nome] || 0) * LUCE.grana; if (!g) return;
  /* i numeri che cambiano da un materiale all'altro passano da fuori: il programma da compilare è uno solo per tutti */
  const u = { uDentro: mat.userData.dentro, uGr: { value: new THREE.Vector2(+(1 - .62 * g).toFixed(3), +(1 + .35 * g).toFixed(3)) }, uFib: { value: nome.startsWith("legno") ? new THREE.Vector3(19.6, 2.2, 19.6) : new THREE.Vector3(7, 7, 7) } };
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace("#include <common>", "#include <common>\nuniform mat4 uDentro; varying vec3 vGr;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvGr = ( uDentro * vec4( position, 1.0 ) ).xyz;");
    sh.fragmentShader = sh.fragmentShader.replace("#include <common>", `#include <common>
varying vec3 vGr; uniform vec2 uGr; uniform vec3 uFib;
float gH( vec3 p ){ p = fract( p * .3183099 + .1 ); p *= 17.0; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }
float gN( vec3 x ){ vec3 i = floor( x ), f = fract( x ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( mix( gH( i ), gH( i + vec3( 1, 0, 0 ) ), f.x ), mix( gH( i + vec3( 0, 1, 0 ) ), gH( i + vec3( 1, 1, 0 ) ), f.x ), f.y ), mix( mix( gH( i + vec3( 0, 0, 1 ) ), gH( i + vec3( 1, 0, 1 ) ), f.x ), mix( gH( i + vec3( 0, 1, 1 ) ), gH( i + vec3( 1, 1, 1 ) ), f.x ), f.y ), f.z ); }
float gF( vec3 p ){ return gN( p ) * .52 + gN( p * 2.03 ) * .26 + gN( p * 4.1 ) * .14 + gN( p * 8.3 ) * .08; }`)
      .replace("#include <color_fragment>", `#include <color_fragment>
{ float n_ = clamp( ( gF( vGr * uFib ) - .28 ) / .46, 0.0, 1.0 ); diffuseColor.rgb *= mix( uGr.x, uGr.y, n_ ); }`);
  };
  mat.customProgramCacheKey = () => "grana";
}
/* le lampade viste nei riflessi: una stanza buia con quattro pannelli accesi */
function stanza(P, tinta) {
  const s = new THREE.Scene(), via = []; const pan = (w, h, r, g, b, m = 1) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })); q.material.color.setRGB(r * m, g * m, b * m); via.push(q); s.add(q); return q; };
  const M = LUCE.muro, c = new THREE.Mesh(new THREE.BoxGeometry(18, 9.6, 11.5), new THREE.MeshBasicMaterial({ side: THREE.BackSide })); c.material.color.setRGB(M * (.45 + .55 * tinta[0]), M * (.45 + .55 * tinta[1]), M * (.45 + .55 * tinta[2])); c.position.set(0, 3.2, 3.2); s.add(c); via.push(c);
  const f = pan(3.2, 3.2, 1, .95, .88, LUCE.piano); f.rotation.x = -Math.PI / 2; f.position.y = -.9;
  LAMPADE.forEach((L) => { const t = L.c || tinta.map((x) => 1 - L.t + L.t * x), q = pan(L.l[0], L.l[1], ...t, L.w / Math.PI / (L.l[0] * L.l[1])); q.position.set(...L.p); q.lookAt(...L.v); });
  const g = new THREE.PMREMGenerator(P.r); P.s.environment = g.fromScene(s, .02, .1, 40).texture; g.dispose(); via.forEach((q) => { q.geometry.dispose(); q.material.dispose(); });
}
export function oggetto(el, { url, cam, anno, onPronto, onPerso }) {
  curva(); const P = palco(el, { fov: cam.fov, esposizione: LUCE.esp, toni: THREE.CustomToneMapping, onPerso }); if (!P) return null;
  P.r.shadowMap.enabled = true; P.r.shadowMap.type = THREE.PCFShadowMap;
  const da = (v) => new THREE.Vector3(v[0], v[2], -v[1]);      /* Blender: z in su → three: y in su */
  const p = da(cam.p), d = da(cam.d); P.cam.position.copy(p); P.cam.lookAt(p.clone().add(d));
  const tinta = TINTA[anno] || [1, 1, 1]; stanza(P, tinta);
  LAMPADE.forEach((L) => {
    const l = new THREE.SpotLight(0xffffff, L.w / Math.PI * LUCE[L.k], 0, .62, .4, 2); l.color.setRGB(...(L.c || tinta.map((x) => 1 - L.t + L.t * x))); l.position.set(...L.p); l.target.position.set(...L.v); P.s.add(l, l.target);
    if (L.ombra) { l.castShadow = true; l.shadow.mapSize.set(L.ombra, L.ombra); l.shadow.radius = 2.2; l.shadow.normalBias = .025; l.shadow.bias = -.0006; l.shadow.camera.near = 1.5; l.shadow.camera.far = 9; }
  });
  const G = new THREE.Group(); P.s.add(G);
  const v = gira(el, P, { soloY: true });
  let m = null, eta = 0;
  P.rifai.push(() => { stanza(P, tinta); m && m.traverse((o) => { if (o.isMesh && o.material) o.material.envMap = P.s.environment; }); });
  P.passi.push((dt) => {
    const mosso = v.passo(dt); if (!m) return mosso;
    /* un solo invito di cinque secondi, poi l'oggetto sta fermo e comanda chi guarda */
    const invito = !v.toccato && !fermo() && eta < 5; if (invito) eta += dt;
    G.rotation.y = v.yaw + (invito ? Math.sin(eta / 5 * Math.PI * 2) * .24 * Math.sin(eta / 5 * Math.PI) : 0); return mosso || invito;
  });
  new GLTFLoader().load(url, (g) => {
    if (!P.vivo()) return; m = g.scene; G.add(m); m.updateMatrixWorld(true);
    m.traverse((o) => {
      if (!o.isMesh || !o.material) return; const nome = o.material.name.replace(/_s$/, ""), q = o.material = o.material.clone(), luce = q.emissiveIntensity > 1;
      q.side = THREE.DoubleSide; q.envMap = P.s.environment; q.envMapIntensity = q.metalness > .5 ? LUCE.envMet : LUCE.env; if (luce) q.emissiveIntensity *= LUCE.emis; o.castShadow = !luce && !q.transparent; o.receiveShadow = !luce;
      q.userData.dentro = { value: o.matrixWorld.clone() }; grana(q, nome);
    });
    const b = new THREE.Box3().setFromObject(m), w = Math.max(b.max.x - b.min.x, b.max.z - b.min.z);
    const o = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.42, w * 1.42), new THREE.MeshBasicMaterial({ map: alone("#000000"), transparent: true, opacity: LUCE.contatto, depthWrite: false, toneMapped: false })); o.rotation.x = -Math.PI / 2; o.position.y = .004; P.s.add(o);
    const om = new THREE.Mesh(new THREE.CircleGeometry(1.6, 64), new THREE.ShadowMaterial({ opacity: LUCE.ombra, toneMapped: false })); om.rotation.x = -Math.PI / 2; om.position.y = .003; om.receiveShadow = true; P.s.add(om);
    P.misura(); requestAnimationFrame(() => onPronto && onPronto());
  }, undefined, () => P.vivo() && onPronto && onPronto(new Error("modello")));
  P.misura();
  return { spegni() { v.togli(); P.spegni(); }, ruota(d) { v.toccato = true; v.vy = d; P.chiedi(); } };
}

/* =====================================================================
   2 · Il museo: cinque sale in fila, una per anno. Si cammina trascinando,
   con i due pulsanti, le frecce o la rotella; le opere si accendono quando
   arrivi. La rotella cammina solo quando la galleria ha il fuoco (la si è
   toccata) e c'è ancora strada: altrimenti scorre la pagina. Col dito, in
   verticale scorre sempre la pagina (touch-action in luce.css).
   ===================================================================== */
export function museo(el, { opere, onScegli, onVicina, onPronto, onPerso }) {
  if (!opere.length) return null;
  const P = palco(el, { alpha: false, fov: 62, dprMax: 1.75, toni: THREE.NoToneMapping, onPerso }); if (!P) return null;
  const { s, cam } = P; const FONDO = new THREE.Color(0x0e0d16); s.background = FONDO; s.fog = new THREE.Fog(FONDO, 9, 34);
  const LARG = 3.3, ALT = 4.6; cam.position.set(0, 1.62, 0);
  const base = document.baseURI.replace(/[#?].*$/, "").replace(/[^/]*$/, "");
  const carica = new THREE.TextureLoader(); const luce = alone("#ffe9c4"), ombra = alone("#000000");
  /* disposizione: a destra e a sinistra, ogni sala finisce con un arco e la sua vetrata */
  const quadri = [], sale = []; let z = -3.2, lato = 1, prima = null; const pos = { 1: 0, [-1]: 0 };
  opere.forEach((o) => {
    if (o.anno !== prima) { if (prima != null) z = Math.min(pos[1], pos[-1]) - 3.4; sale.push({ anno: o.anno, z }); pos[1] = pos[-1] = z - 1.6; prima = o.anno; }
    lato = pos[1] >= pos[-1] ? 1 : -1; const r = o.w / o.h, h = Math.min(2.15, 2.75 / r), w = h * r; const c = pos[lato] - w / 2; pos[lato] = c - w / 2 - .95; quadri.push({ o, lato, z: c, w, h, y: 1.78, mesh: null, tex: null });
  });
  const fine = Math.min(pos[1], pos[-1]) - 4; sale.forEach((x, i) => { x.fine = i + 1 < sale.length ? sale[i + 1].z : fine; });
  const M = (c, o = {}) => new THREE.MeshBasicMaterial({ color: c, ...o });
  /* muri e pavimento per sala, con la tinta dell'anno */
  sale.forEach((x) => {
    const L = x.z - x.fine, col = new THREE.Color(ANNO[x.anno] || 0xe3c27a), m = new THREE.Color(0x2a2638).lerp(col, .030);
    [1, -1].forEach((q) => { const g = new THREE.PlaneGeometry(L, ALT, 1, 3); const a = []; for (let i = 0; i < g.attributes.position.count; i++) { const y = g.attributes.position.getY(i) / ALT + .5, k = mix(.62, 1.05, Math.sin(Math.min(1, y * 1.15) * Math.PI)); a.push(m.r * k, m.g * k, m.b * k); } g.setAttribute("color", new THREE.Float32BufferAttribute(a, 3)); const w = new THREE.Mesh(g, M(0xffffff, { vertexColors: true })); w.position.set(q * LARG, ALT / 2, (x.z + x.fine) / 2); w.rotation.y = -q * Math.PI / 2; s.add(w); });
    const p = new THREE.Mesh(new THREE.PlaneGeometry(LARG * 2, L), M(new THREE.Color(0x14121b).lerp(col, .012), { transparent: true, opacity: .84 })); p.rotation.x = -Math.PI / 2; p.position.set(0, 0, (x.z + x.fine) / 2); p.renderOrder = 2; s.add(p);
    const t = new THREE.Mesh(new THREE.PlaneGeometry(LARG * 2, L), M(0x0c0b12)); t.rotation.x = Math.PI / 2; t.position.set(0, ALT, (x.z + x.fine) / 2); s.add(t);
    /* il filo d'oro alla base e la passatoia del colore dell'anno */
    [1, -1].forEach((q) => { const f = new THREE.Mesh(new THREE.BoxGeometry(.03, .09, L), M(0x7d6a43)); f.position.set(q * (LARG - .02), .05, (x.z + x.fine) / 2); s.add(f); });
    const c = new THREE.Mesh(new THREE.PlaneGeometry(1.5, L), M(new THREE.Color(0x15131d).lerp(col, .085), { transparent: true, opacity: .5 })); c.rotation.x = -Math.PI / 2; c.position.set(0, .006, (x.z + x.fine) / 2); c.renderOrder = 3; s.add(c);
  });
  /* gli archi tra le sale */
  const arco = (zz, anno) => {
    const f = new THREE.Shape(); f.moveTo(-LARG, 0); f.lineTo(-LARG, ALT); f.lineTo(LARG, ALT); f.lineTo(LARG, 0); f.lineTo(1.5, 0); f.lineTo(1.5, 2.3); f.absarc(-1.5, 2.3, 3, 0, Math.PI / 3, false); f.absarc(1.5, 2.3, 3, Math.PI * 2 / 3, Math.PI, false); f.lineTo(-1.5, 0);
    const g = new THREE.ExtrudeGeometry(f, { depth: .42, bevelEnabled: false, curveSegments: 18 }), col = new THREE.Color(ANNO[anno] || 0xe3c27a); const a = new THREE.Mesh(g, [M(new THREE.Color(0x232030).lerp(col, .022)), M(new THREE.Color(0x4a4358).lerp(col, .10))]); a.position.z = zz; s.add(a);
    const c = document.createElement("canvas"); c.width = 512; c.height = 128; const x = c.getContext("2d"); x.font = "600 84px Cinzel, Georgia, serif"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillStyle = "#" + col.getHexString(); x.fillText({ 1: "I", 2: "II", 3: "III", 4: "IV", 5: "V" }[anno] || "✦", 256, 68);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const n = new THREE.Mesh(new THREE.PlaneGeometry(1.0, .25), M(0xffffff, { map: t, transparent: true, depthWrite: false })); n.position.set(0, 4.60 - .28, zz + .425); n.position.y = 4.32; s.add(n); 
  };
  sale.forEach((x, i) => { if (i) arco(x.z, x.anno); });
  /* in fondo, il rosone */
  const muro = new THREE.Mesh(new THREE.PlaneGeometry(LARG * 2, ALT), M(0x14121c)); muro.position.set(0, ALT / 2, fine); s.add(muro);
  carica.load(base + "assets/vetrate/rosone.webp", (t) => { t.colorSpace = THREE.SRGBColorSpace; const r = new THREE.Mesh(new THREE.CircleGeometry(1.55, 64), M(0xffffff, { map: t, fog: false })); r.position.set(0, 2.45, fine + .02); s.add(r); const h = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 6.4), M(0xffd9a0, { map: luce, transparent: true, opacity: .32, blending: THREE.AdditiveBlending, depthWrite: false, fog: false })); h.position.set(0, 2.45, fine + .03); s.add(h); P.chiedi(); });
  const cornice = M(0x8a6f3c), passe = M(0x0b0a10), tocca = [];
  function accendi(q) {
    if (q.mesh) return; const g = new THREE.Group(); g.position.set(q.lato * (LARG - .03), 0, q.z); g.rotation.y = -q.lato * Math.PI / 2; s.add(g); q.mesh = g;
    const B = (w, h, m, d, zz) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(0, q.y, zz); g.add(b); return b; };
    B(q.w + .17, q.h + .17, cornice, .05, .0); B(q.w + .07, q.h + .07, passe, .055, .005);
    const m = M(0x26222f), f = new THREE.Mesh(new THREE.PlaneGeometry(q.w, q.h), m); f.position.set(0, q.y, .036); f.userData.q = q; g.add(f); tocca.push(f); q.foto = f;
    const a = new THREE.Mesh(new THREE.PlaneGeometry(q.w + 2.6, q.h + 2.7), M(0xffe2b0, { map: luce, transparent: true, opacity: .0, fog: false, blending: THREE.AdditiveBlending, depthWrite: false })); a.position.set(0, q.y + .35, -.022); g.add(a); q.alone = a;
    /* il riflesso sul pavimento lucido */
    const r = new THREE.Mesh(new THREE.PlaneGeometry(q.w, q.h), M(0x000000)); r.position.set(0, -q.y, .036); r.scale.y = -1; r.material.side = THREE.DoubleSide; g.add(r); q.rifl = r;
    carica.load(q.o.src, (t) => { if (!q.mesh || !P.vivo()) { t.dispose(); return; } t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; q.tex = t; m.map = t; m.color.set(0xffffff); m.needsUpdate = true; r.material.map = t; r.material.color.set(0x8a8a8a); r.material.needsUpdate = true; q.su = 0; P.chiedi(); });
  }
  function spegniQ(q) { if (!q.mesh) return; s.remove(q.mesh); q.mesh.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material && o.material !== cornice && o.material !== passe) o.material.dispose(); }); q.tex && q.tex.dispose(); tocca.splice(tocca.indexOf(q.foto), 1); q.mesh = q.tex = null; }
  const INIZIO = sale[0].z + .1; let meta = INIZIO, zc = INIZIO, px = 0, py = 0, vicina = null, t0 = 0;
  const lim = (v) => Math.max(fine + 3.2, Math.min(INIZIO, v));
  const vai = (v) => { const n = lim(v); if (Math.abs(n - meta) < 1e-3) return false; meta = n; P.chiedi(); return true; };
  const w = (e) => { if (e.ctrlKey || !e.cancelable || !el.contains(document.activeElement)) return;   /* non annullabile = la pagina sta già scorrendo */
    if (vai(meta - (Math.abs(e.deltaY) > Math.abs(e.deltaX) ? e.deltaY : e.deltaX) * .0062)) e.preventDefault(); };
  /* trascinare: verso sinistra si va avanti, col mouse e col dito; col mouse anche verso l'alto. La cattura fa arrivare il rilascio anche fuori dal riquadro */
  let giu = null, toccata = false; const pd = (e) => { toccata = false; if (e.button || !e.isPrimary || e.target.closest("button")) return; giu = { x: e.clientX, y: e.clientY, m: meta, d: 0 }; el.setPointerCapture(e.pointerId); };
  const pm = (e) => {
    const b = el.getBoundingClientRect(), topo = e.pointerType === "mouse"; if (giu && topo && !e.buttons) giu = null;
    if (giu) { const dx = giu.x - e.clientX, dy = giu.y - e.clientY; giu.d = Math.max(giu.d, Math.hypot(dx, dy)); if (giu.d >= 7) vai(giu.m - (dx + (topo ? dy : 0)) * .018); }
    else if (topo) { px = (e.clientX - b.left) / b.width - .5; py = (e.clientY - b.top) / b.height - .5; P.chiedi(); }
  };
  const ray = new THREE.Raycaster(); const pu = () => { toccata = !!giu && giu.d < 7; giu = null; };
  /* l'opera si apre al «click», non al rilascio: se no il click dello stesso tocco cade su ciò che è appena comparso sotto il dito */
  const cl = (e) => { if (!toccata || e.target.closest("button")) return; toccata = false; const b = el.getBoundingClientRect(); ray.setFromCamera(new THREE.Vector2((e.clientX - b.left) / b.width * 2 - 1, -(e.clientY - b.top) / b.height * 2 + 1), cam); const h = ray.intersectObjects(tocca, false)[0]; if (h) onScegli(h.object.userData.q.o.id); };
  const pc = () => { giu = null; };
  const k = (e) => { if (e.altKey || e.ctrlKey || e.metaKey || (e.key === " " && e.target !== el)) return; const d = { ArrowUp: -2.4, ArrowRight: -2.4, " ": -2.4, ArrowDown: 2.4, ArrowLeft: 2.4, Home: 999, End: -999 }[e.key]; if (d) { e.preventDefault(); vai(meta + d); } if (e.key === "Enter" && vicina && e.target === el) { e.preventDefault(); onScegli(vicina.o.id); } };
  el.addEventListener("wheel", w, { passive: false }); el.addEventListener("pointerdown", pd); el.addEventListener("pointermove", pm); el.addEventListener("pointerup", pu); el.addEventListener("click", cl); el.addEventListener("pointercancel", pc); el.addEventListener("keydown", k);
  /* i due pulsanti: portano davanti all'opera di prima o a quella dopo */
  const tappe = quadri.map((q) => q.z + 2.7).sort((a, b) => b - a), passi = document.createElement("div"); passi.className = "galleria-passi";
  const passo = (v) => { const ora = tappe.reduce((a, t) => (Math.abs(t - meta) < Math.abs(a - meta) ? t : a)), t = v > 0 ? tappe.find((t) => t < ora - .02) : tappe.filter((t) => t > ora + .02).pop(); vai(t == null ? meta - v * 999 : t); };
  [["‹", "Torna indietro", -1], ["›", "Vai avanti", 1]].forEach(([x, nome, v]) => { const b = document.createElement("button"); b.type = "button"; b.textContent = x; b.setAttribute("aria-label", nome); b.addEventListener("click", () => passo(v)); passi.append(b); }); el.append(passi);
  let sx = 0, sy = 0, volta = .3, scosta = .45, china = 0;
  P.passi.push((dt, t) => {
    if (!t0) t0 = t; const f = fermo(); zc += (meta - zc) * (f ? 1 : 1 - Math.exp(-dt * 4.2)); sx += (px - sx) * (f ? 1 : 1 - Math.exp(-dt * 4)); sy += (py - sy) * (f ? 1 : 1 - Math.exp(-dt * 4));
    let v = null, best = 9; quadri.forEach((q) => { const d = zc - q.z; if (d > -5 && d < 24) accendi(q); else if (d < -9 || d > 30) spegniQ(q); const k = Math.abs(d - 2.7); if (k < best) { best = k; v = q; }
      if (q.mesh && q.alone) { const m = Math.max(0, 1 - Math.abs(d - 2.6) / 9) * .34; q.alone.material.opacity += (m - q.alone.material.opacity) * (1 - Math.exp(-dt * 3)); } });
    const lat = v && best < 2.6 ? v.lato : 0; const y = -lat * volta - sx * .55; cam.position.set(lat * -scosta + sx * .3, 1.62 + (f ? 0 : Math.sin(zc * 2.1) * .012), zc); cam.rotation.set(-sy * .10 - china, cam.rotation.y + (y - cam.rotation.y) * (f ? 1 : 1 - Math.exp(-dt * 2.6)), 0, "YXZ");
    if (v !== vicina) { vicina = v; onVicina(v ? v.o : null); }
    return Math.abs(meta - zc) > .002 || Math.abs(px - sx) > .002 || Math.abs(y - cam.rotation.y) > .002 || t - t0 < 3;
  });
  /* riquadro alto e stretto (telefono): ci si gira di più verso la parete e si guarda un po' in basso, così si vedono le opere e non il soffitto */
  P.misure.push((W, H) => { const q = rampa(1.5, 1.05, W / H); cam.fov = mix(58, 62, q); volta = mix(.30, .80, q); scosta = mix(.45, 1.1, q); china = .1 * q; });
  P.misura(); onPronto && onPronto();
  return { spegni() { el.removeEventListener("wheel", w); el.removeEventListener("pointerdown", pd); el.removeEventListener("pointermove", pm); el.removeEventListener("pointerup", pu); el.removeEventListener("click", cl); el.removeEventListener("pointercancel", pc); el.removeEventListener("keydown", k); passi.remove(); P.spegni(); } };
}

/* =====================================================================
   3 · Le notti di Giove (lezione su Galileo).
   Periodi veri delle quattro lune e il loro posto vero la sera del 7
   gennaio 1610 (ore 17 UT, dalle effemeridi). f è l'angolo di partenza:
   a zero la luna sta davanti a Giove. A destra c'è l'occidente. Girano nel
   verso del pianeta: davanti al disco vanno da oriente a occidente.
   ===================================================================== */
export const LUNE = [
  { n: "Io", a: 5.9, T: 1.769, f: 4.842, c: 0xf3dc8a }, { n: "Europa", a: 9.4, T: 3.551, f: 5.608, c: 0xe9e2d2 },
  { n: "Ganimede", a: 15.0, T: 7.155, f: 1.253, c: 0xcbb79d }, { n: "Callisto", a: 26.3, T: 16.689, f: 4.284, c: 0xa99a8c },
];
/* Che cosa può mostrare un cannocchiale del 1610, in raggi di Giove: una luna accanto al disco si perde
   nel suo bagliore, una troppo lontana resta fuori dal campo, due vicinissime sembrano una stellina sola.
   Con queste tre regole escono, per numero e per lato, le stelline che Galileo annotò il 7, 8, 10, 11, 13
   e 15 gennaio (t = giorni dal 7). Restituisce quanto si vede ogni luna: 0 niente, 1 tutta. */
const TUBO = { bagliore: 1.5, campo: 25, stacco: 1 };
export function dalTubo(t) {
  const x = LUNE.map((l) => l.a * Math.sin(l.f + 2 * Math.PI * t / l.T)), v = x.map((p) => rampa(TUBO.bagliore - .15, TUBO.bagliore + .15, Math.abs(p)) * rampa(TUBO.campo + .4, TUBO.campo - .4, Math.abs(p)));
  return v.map((q, i) => x.reduce((r, p, j) => (j > i ? r * (1 - v[j] * rampa(TUBO.stacco + .15, TUBO.stacco - .15, Math.abs(p - x[i]))) : r), q));
}
export function giove(el, { onPronto, onPerso }) {
  const P = palco(el, { fov: 24, alpha: false, onPerso }); if (!P) return null; const { s, cam } = P; s.background = new THREE.Color(0x07070f);
  const U = .16; s.add(new THREE.AmbientLight(0xffffff, .25)); const sole = new THREE.DirectionalLight(0xfff2da, 3.0); sole.position.set(2, 3, 10); s.add(sole);
  /* Giove: le fasce disegnate su una tela */
  const c = document.createElement("canvas"); c.width = 512; c.height = 256; const x = c.getContext("2d");
  [["#cdb08a", 0, 256], ["#e8d6b6", 24, 34], ["#a9764f", 70, 24], ["#efe0c4", 96, 30], ["#b9835a", 132, 26], ["#e3cfae", 160, 26], ["#b08d6c", 190, 16], ["#d6c0a0", 208, 48]].forEach(([k, y, h]) => { x.fillStyle = k; x.fillRect(0, y, 512, h); });
  for (let i = 0; i < 900; i++) { x.fillStyle = `rgba(${i % 2 ? "255,240,215" : "110,70,45"},.05)`; x.fillRect((i * 97) % 512, (i * 53) % 256, 30 + (i % 7) * 12, 1 + (i % 3)); } x.fillStyle = "#b5593a"; x.beginPath(); x.ellipse(330, 166, 24, 11, 0, 0, 7); x.fill();
  const T = new THREE.CanvasTexture(c); T.colorSpace = THREE.SRGBColorSpace; const G = new THREE.Mesh(new THREE.SphereGeometry(U, 48, 32), new THREE.MeshStandardMaterial({ map: T, roughness: 1 })); s.add(G);
  const al = new THREE.Sprite(new THREE.SpriteMaterial({ map: alone("#ffe2b0"), transparent: true, opacity: .34, blending: THREE.AdditiveBlending, depthWrite: false })); al.scale.setScalar(U * 7); s.add(al);
  const stelle = new THREE.BufferGeometry(), v = []; let r = 7; const R = () => (r = (r * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 700; i++) { const a = R() * 6.283, b = Math.acos(2 * R() - 1); v.push(80 * Math.sin(b) * Math.cos(a), 80 * Math.cos(b), 80 * Math.sin(b) * Math.sin(a)); } stelle.setAttribute("position", new THREE.Float32BufferAttribute(v, 3)); s.add(new THREE.Points(stelle, new THREE.PointsMaterial({ color: 0xbfc6e6, size: 1.4, sizeAttenuation: false, transparent: true, opacity: .55 })));
  const orb = new THREE.Group(); s.add(orb); const L = LUNE.map((l) => {
    const pt = []; for (let i = 0; i <= 128; i++) pt.push(new THREE.Vector3(Math.sin(i / 64 * Math.PI) * l.a * U, 0, Math.cos(i / 64 * Math.PI) * l.a * U)); const o = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pt), new THREE.LineBasicMaterial({ color: l.c, transparent: true, opacity: 0, depthWrite: false })); orb.add(o);
    const m = new THREE.Mesh(new THREE.SphereGeometry(U * .20, 20, 14), new THREE.MeshBasicMaterial({ color: l.c, transparent: true })); const h = new THREE.Sprite(new THREE.SpriteMaterial({ map: alone("#fff3d6"), transparent: true, opacity: .85, blending: THREE.AdditiveBlending, depthWrite: false })); h.scale.setScalar(U * 1.7); m.add(h); s.add(m); return { ...l, m, o, h };
  });
  let t = 0, mt = 0, al_ = 0, mal = 0, dist = 14; const v3 = new THREE.Vector3();
  const giroV = gira(el, P, { su: [0, 1.2] });
  P.misure.push((W, H) => { const w = 29 * U * 2; dist = w / 2 / Math.tan(cam.fov * Math.PI / 360) / Math.min(W / H, 3.2) * 1.02; });
  P.passi.push((dt) => {
    const f = fermo(), k = f ? 1 : 1 - Math.exp(-dt * 3.4); t += (mt - t) * k; al_ += (mal - al_) * k; const mos = giroV.passo(dt); if (!mal) { giroV.yaw *= 1 - k; giroV.pitch *= 1 - k; }
    G.rotation.y = t * 2 * Math.PI / .4135; const vis = dalTubo(t), piatto = mix(.02, 1, al_); orb.scale.z = piatto;   /* dal cannocchiale si è lontanissimi: niente prospettiva, contano solo le distanze di lato */
    L.forEach((l, i) => { const a = l.f + 2 * Math.PI * t / l.T, q = mix(vis[i], 1, al_); l.m.position.set(l.a * U * Math.sin(a), 0, l.a * U * Math.cos(a) * piatto); l.m.visible = q > .01; l.m.material.opacity = q; l.h.material.opacity = .85 * q; l.o.material.opacity = al_ * .55; });
    const inc = al_ * (.62 + giroV.pitch * .5), y = al_ * giroV.yaw, p = dentro([[27.5 * U, 0]], .62 + giroV.pitch * .5, cam), d = mix(dist, p[0], al_); cam.position.set(d * Math.sin(y) * Math.cos(inc), d * Math.sin(inc), d * Math.cos(y) * Math.cos(inc)); cam.lookAt(0, 0, 0); cam.rotateX(p[1] * al_);
    return Math.abs(mt - t) > .0008 || Math.abs(mal - al_) > .001 || mos;
  });
  P.misura(); onPronto && onPronto();
  return { notte(g) { mt = g; P.chiedi(); }, dallAlto(b) { mal = b ? 1 : 0; P.chiedi(); }, spegni() { giroV.togli(); P.spegni(); } };
}

/* =====================================================================
   4 · L'universo che si allarga (lezione su Lemaître): scegli una galassia
   qualsiasi, da lì tutte le altre si allontanano. Nessuna è al centro.
   E non c'è un bordo da vedere: le galassie riempiono un cubo che si ripete
   intorno a quella scelta e svaniscono prima che la ripetizione si noti.
   Così da ognuna se ne vedono altrettante, in ogni direzione.
   ===================================================================== */
export function espansione(el, { onCasa, onPronto, onPerso }) {
  const P = palco(el, { fov: 38, alpha: false, toni: THREE.NoToneMapping, onPerso }); if (!P) return null; const { s, cam } = P; s.background = new THREE.Color(0x07070f);
  /* una galassia per cella (spostata a caso): fitte quanto basta, mai una sull'altra */
  let r = 11; const R = () => (r = (r * 16807) % 2147483647) / 2147483647; const LATO = 15, CELLA = .58, S = LATO * CELLA, N = LATO ** 3, VIA = [1.9, 3.1];
  const g = [], pp = [], cc = [], dd = [], C = new THREE.Color(); for (let i = 0; i < N; i++) { const p = new THREE.Vector3(i % LATO + R() * .8, Math.floor(i / LATO) % LATO + R() * .8, Math.floor(i / LATO / LATO) + R() * .8).multiplyScalar(CELLA); g.push(p); pp.push(p.x, p.y, p.z); C.set([0xffe2b0, 0xbcd4ff, 0xffc7a0, 0xfff4e0][Math.floor(R() * 4)]); cc.push(C.r, C.g, C.b); dd.push(.15 * (.6 + R() * .8), R() * 6); }
  const spir = (() => { const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"); x.translate(64, 64); const q = x.createRadialGradient(0, 0, 0, 0, 0, 60); q.addColorStop(0, "rgba(255,255,255,1)"); q.addColorStop(.14, "rgba(255,255,255,.75)"); q.addColorStop(.4, "rgba(255,255,255,.14)"); q.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = q; x.fillRect(-64, -64, 128, 128); for (let b = 0; b < 2; b++) for (let i = 0; i < 90; i++) { const a = i / 16 + b * Math.PI, d = 5 + i * .56; x.fillStyle = `rgba(255,255,255,${.34 * (1 - i / 90)})`; x.beginPath(); x.arc(Math.cos(a) * d, Math.sin(a) * d, 3.4 * (1 - i / 130), 0, 7); x.fill(); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
  const G = new THREE.Group(); s.add(G);
  /* posto di una galassia vista da quella scelta (cen), con lo spazio dilatato di a; svanisce lontano e a ridosso dell'occhio */
  const U = { cen: { value: new THREE.Vector3() }, a: { value: 1 }, map: { value: spir } };
  const POSTO = `uniform vec3 cen; uniform float a; attribute vec3 p; varying vec4 vC;
vec3 posto(){ return ( mod( p - cen + ${(S / 2).toFixed(4)}, ${S.toFixed(4)} ) - ${(S / 2).toFixed(4)} ) * a; }
float luce( float l, float z ){ return ( 1.0 - smoothstep( ${VIA[0].toFixed(2)}, ${VIA[1].toFixed(2)}, l ) ) * smoothstep( .5, 1.7, z ); }`;
  const stoffa = (vertexShader, fragmentShader) => new THREE.ShaderMaterial({ uniforms: U, vertexShader, fragmentShader: fragmentShader + "\n#include <colorspace_fragment>\n}", transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const at = (geo, nome, v, n, C = THREE.Float32BufferAttribute) => { geo.setAttribute(nome, new C(new Float32Array(v), n)); return geo; };
  const pi = new THREE.PlaneGeometry(1, 1), gal = new THREE.InstancedBufferGeometry(); gal.index = pi.index; gal.attributes.position = pi.attributes.position; gal.attributes.uv = pi.attributes.uv; gal.instanceCount = N;
  at(gal, "p", pp, 3, THREE.InstancedBufferAttribute); at(gal, "c", cc, 3, THREE.InstancedBufferAttribute); at(gal, "d", dd, 2, THREE.InstancedBufferAttribute);
  const GG = new THREE.Mesh(gal, stoffa(POSTO + `attribute vec3 c; attribute vec2 d; varying vec2 vU;
void main(){ vec3 q = posto(); vec4 m = modelViewMatrix * vec4( q, 1.0 ); float n = sin( d.y ), k = cos( d.y ); vec2 v = position.xy * d.x; m.xy += vec2( v.x * k - v.y * n, v.x * n + v.y * k ); vU = uv; vC = vec4( c, luce( length( q ), -m.z ) ); gl_Position = vC.a > .004 ? projectionMatrix * m : vec4( 2.0, 2.0, 2.0, 1.0 ); }`,
    "uniform sampler2D map; varying vec4 vC; varying vec2 vU;\nvoid main(){ gl_FragColor = vC * texture2D( map, vU );"));
  /* la scia: accesa sulla galassia, si spegne all'indietro, verso quella scelta. Più la galassia è lontana, più è lunga */
  const lin = new THREE.BufferGeometry(); at(lin, "position", g.flatMap(() => [0, 0, 0, 1, 0, 0]), 3); at(lin, "p", g.flatMap((p) => [p.x, p.y, p.z, p.x, p.y, p.z]), 3);
  const LL = new THREE.LineSegments(lin, stoffa(POSTO + `
void main(){ vec3 q = posto(); float l = length( q ), v = min( 1.0, l / 1.7 ); vec4 m = modelViewMatrix * vec4( q * ( 1.0 - .24 * position.x ), 1.0 ); vC = vec4( mix( vec3( .30 + .5 * v, .22 + .06 * v, .20 ), vec3( .02, 0.0, 0.0 ), position.x ), .8 * luce( l, -m.z ) ); gl_Position = vC.a > .004 ? projectionMatrix * m : vec4( 2.0, 2.0, 2.0, 1.0 ); }`,
    "varying vec4 vC;\nvoid main(){ gl_FragColor = vC;"));
  GG.frustumCulled = LL.frustumCulled = false; G.add(GG, LL);
  const segno = new THREE.Mesh(new THREE.RingGeometry(.075, .088, 40), new THREE.MeshBasicMaterial({ color: 0xe3c27a, side: THREE.DoubleSide, transparent: true })); G.add(segno);
  let casa = 0, a = 1, ma = 1, eta = 0; const cen = g[0].clone(), mc = g[0].clone(); const giroV = gira(el, P, { yaw: .4, pitch: .2, su: [-1.1, 1.1], suCambio: null });
  /* dal punto c alla galassia i, per la strada più corta nel cubo che si ripete */
  const avvolgi = (x) => x - S * Math.round(x / S), verso = (i, c) => { const v = g[i].clone().sub(c); return v.set(avvolgi(v.x), avvolgi(v.y), avvolgi(v.z)); };
  const vaiA = (i) => { mc.copy(cen).add(verso(i, cen)); casa = i; P.chiedi(); onCasa && onCasa(i); };
  const ray = new THREE.Raycaster(); let giu = null; const pd = (e) => { giu = [e.clientX, e.clientY]; }, pu = (e) => { if (!giu || Math.hypot(e.clientX - giu[0], e.clientY - giu[1]) > 7) return; const b = el.getBoundingClientRect(); ray.setFromCamera(new THREE.Vector2((e.clientX - b.left) / b.width * 2 - 1, -(e.clientY - b.top) / b.height * 2 + 1), cam); let best = null, bd = .15; g.forEach((q, i) => { const v = verso(i, cen).multiplyScalar(U.a.value); if (v.length() > 2.6) return; const d = ray.ray.distanceToPoint(v.applyMatrix4(G.matrixWorld)); if (d < bd) { bd = d; best = i; } }); if (best != null) vaiA(best); };
  el.addEventListener("pointerdown", pd); el.addEventListener("pointerup", pu);
  cam.position.set(0, 0, 4);
  P.passi.push((dt) => {
    const f = fermo(), k = f ? 1 : 1 - Math.exp(-dt * 3); a += (ma - a) * k; cen.lerp(mc, k); const mos = giroV.passo(dt), invito = !giroV.toccato && !f && eta < 5; if (invito) { eta += dt; giroV.yaw += dt * .05; } G.rotation.set(giroV.pitch, giroV.yaw, 0);
    U.cen.value.copy(cen); U.a.value = a * 1.15;
    segno.quaternion.copy(G.quaternion).invert(); return Math.abs(ma - a) > .0005 || cen.distanceTo(mc) > .001 || mos || invito;
  });
  P.misura(); onPronto && onPronto();
  return {
    /* il cursore va da .22 a 1.5: qui diventa una dilatazione da .65 a 1.25, così anche «ieri» lo spazio resta pieno oltre il riquadro */
    scala(v) { ma = v < 1 ? mix(.65, 1, (v - .22) / .78) : mix(1, 1.25, (v - 1) / .5); P.chiedi(); },
    /* una galassia né attaccata né lontanissima: lo spostamento si vede e si segue */
    altra() { let i = casa, d; do { i = (i * 31 + 1237) % N; d = verso(i, mc).length(); } while (d < .8 || d > 1.5); vaiA(i); },
    spegni() { el.removeEventListener("pointerdown", pd); el.removeEventListener("pointerup", pu); giroV.togli(); spir.dispose(); P.spegni(); },
  };
}

/* =====================================================================
   5 · Il monastero (lezione sulla pianta di San Gallo): un modello
   semplificato, un luogo alla volta.
   ===================================================================== */
export function monastero(el, { url, onLuogo, onPronto, onPerso }) {
  const P = palco(el, { fov: 30, esposizione: 1.15, onPerso }); if (!P) return null; const { s, cam } = P; ambiente(P, .55); P.rifai.push(() => ambiente(P, .55));
  const sole = new THREE.DirectionalLight(0xffe3b8, 2.8); sole.position.set(-5, 7, 4); s.add(sole); const cielo = new THREE.HemisphereLight(0xbfd0ff, 0x6b5a48, .7); s.add(cielo);
  const G = new THREE.Group(); s.add(G); const parti = {}; let scelto = null, vicino = 7.5; const v = gira(el, P, { yaw: -.6, pitch: .15, su: [-.25, .75] }); const mira = new THREE.Vector3(0, .2, 0), mm = mira.clone(); let zoom = 0, mz = 0, eta = 0;
  const punti = []; let posa = null, visto = null;
  P.misure.push((W, H) => { posa = null; vicino = 7.5 / Math.min(1, W / H); });
  new GLTFLoader().load(url, (g) => { if (!P.vivo()) return; G.add(g.scene); g.scene.updateMatrixWorld(true); g.scene.children.slice().forEach((o) => { const n = o.name.split(".")[0]; const ms = []; o.traverse((q) => { if (q.isMesh) { q.material = q.material.clone(); q.material.userData.c = q.material.color.clone(); q.userData.luogo = n; ms.push(q); } }); const b = new THREE.Box3().setFromObject(o); parti[n] = { ms, c: b.getCenter(new THREE.Vector3()), r: b.getSize(new THREE.Vector3()).length() }; [b.min.x, b.max.x].forEach((x) => [b.min.z, b.max.z].forEach((z) => [b.min.y, b.max.y].forEach((y) => punti.push([Math.hypot(x, z), y - .2])))); }); P.misura(); onPronto && onPronto(); }, undefined, () => P.vivo() && onPronto && onPronto(new Error("modello")));
  const ray = new THREE.Raycaster(); let giu = null; const pd = (e) => { giu = [e.clientX, e.clientY]; }, pu = (e) => { if (!giu || Math.hypot(e.clientX - giu[0], e.clientY - giu[1]) > 7) return; const b = el.getBoundingClientRect(); ray.setFromCamera(new THREE.Vector2((e.clientX - b.left) / b.width * 2 - 1, -(e.clientY - b.top) / b.height * 2 + 1), cam); const h = ray.intersectObject(G, true).find((x) => x.object.userData.luogo); if (h) onLuogo(h.object.userData.luogo); };
  el.addEventListener("pointerdown", pd); el.addEventListener("pointerup", pu);
  P.passi.push((dt) => {
    const f = fermo(), k = f ? 1 : 1 - Math.exp(-dt * 3.2), mos = v.passo(dt), invito = !v.toccato && !f && eta < 5; if (invito) { eta += dt; v.yaw += dt * .06; } mira.lerp(mm, k); zoom += (mz - zoom) * k; let cambia = false;
    Object.entries(parti).forEach(([n, p]) => { const on = !scelto || n === scelto; p.ms.forEach((q) => { const m = q.material, t = on ? 1 : .34; const c = m.userData.c; const y = m.color.r - c.r * t; if (Math.abs(y) > .003) cambia = true; m.color.r += (c.r * t - m.color.r) * k; m.color.g += (c.g * t - m.color.g) * k; m.color.b += (c.b * t - m.color.b) * k; if (m.emissive) { const e = scelto === n ? .16 : 0; m.emissive.copy(c); m.emissiveIntensity += (e - m.emissiveIntensity) * k; } }); });
    const inc = .62 + v.pitch; if (!posa || visto !== inc) { posa = dentro(punti, inc, cam); visto = inc; } const d = mix(posa[0], vicino, zoom); cam.position.set(mira.x + d * Math.sin(v.yaw) * Math.cos(inc), mira.y + d * Math.sin(inc), mira.z + d * Math.cos(v.yaw) * Math.cos(inc)); cam.lookAt(mira); cam.rotateX(posa[1] * (1 - zoom));
    return mos || cambia || mira.distanceTo(mm) > .002 || Math.abs(mz - zoom) > .001 || invito;
  });
  P.misura();
  return { vai(n) { scelto = n && parti[n] ? n : null; if (scelto) { mm.copy(parti[n].c).multiplyScalar(.72); mz = 1; v.toccato = true; } else { mm.set(0, .2, 0); mz = 0; } P.chiedi(); }, spegni() { el.removeEventListener("pointerdown", pd); el.removeEventListener("pointerup", pu); v.togli(); P.spegni(); } };
}
