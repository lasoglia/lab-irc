/* =====================================================================
   Costruisce il sito React in ../assets/app.js (+ ../assets/app.css).

   Uso (serve Node.js, solo per chi modifica il codice):
       cd app && npm install && npm run build

   Chi aggiorna i contenuti da Decap NON deve fare niente di tutto questo:
   il sito legge i dati (data/*.json) da solo, ogni volta che si apre.

   I componenti vengono presi così come sono dal design system esportato
   da Claude Design (../design-system/components): quando il design
   cambia si sostituisce quella cartella e si rilancia la build.
   ===================================================================== */
import * as esbuild from "esbuild";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";

const qui = path.dirname(fileURLToPath(import.meta.url));
const osserva = process.argv.includes("--watch");

const opzioni = {
  entryPoints: [path.join(qui, "src/main.jsx")],
  bundle: true,
  minify: !osserva,
  sourcemap: false,
  format: "esm",   /* index.html lo carica come modulo; serve per import() */
  target: ["es2020", "chrome80", "firefox78", "safari13.1"],
  outfile: path.join(qui, "../assets/app.js"),
  jsx: "transform",
  loader: { ".js": "jsx", ".jsx": "jsx" },
  /* i componenti del design system importano "react": lo risolviamo da qui */
  nodePaths: [path.join(qui, "node_modules")],
  define: { "process.env.NODE_ENV": osserva ? '"development"' : '"production"', NUMERO_3D: '"prova"' },
  legalComments: "none",
  banner: { js: "/* Lab IRC — sito generato da app/ (non modificare a mano: vedi app/build.mjs) */" },
  logLevel: "info",
};

/* le scene 3D (three.js) stanno in un file a parte: si scaricano solo quando servono */
const scene3d = {
  ...opzioni,
  entryPoints: [path.join(qui, "src/scena3d.js")],
  outfile: path.join(qui, "../assets/scena3d.js"),
  format: "esm",
  target: ["es2020", "chrome87", "firefox78", "safari14"],
};

if (osserva) {
  for (const o of [opzioni, scene3d]) { const ctx = await esbuild.context(o); await ctx.watch(); }
  console.log("In ascolto delle modifiche…");
} else {
  /* ogni file si chiama con un numero che cambia solo quando cambia lui: GitHub Pages li lascia in memoria per dieci minuti e,
     subito dopo una pubblicazione, un browser potrebbe mescolare il codice nuovo con lo stile vecchio */
  const numero = (f) => createHash("sha256").update(readFileSync(f)).digest("hex").slice(0, 8);
  await esbuild.build(scene3d);
  await esbuild.build({ ...opzioni, define: { ...opzioni.define, NUMERO_3D: JSON.stringify(numero(scene3d.outfile)) } });
  const pagina = path.join(qui, "../index.html"), h = readFileSync(pagina, "utf8");
  writeFileSync(pagina, h.replace(/"assets\/(app\.(?:js|css))(?:\?v=[0-9a-f]+)?"/g, (_, f) => `"assets/${f}?v=${numero(path.join(qui, "../assets", f))}"`));
  /* Safari prima della 16.4 non conosce il «lookbehind» delle espressioni regolari: la pagina resterebbe bianca */
  for (const f of [opzioni.outfile, scene3d.outfile]) if (/\(\?<[=!]/.test(readFileSync(f, "utf8"))) throw new Error(path.basename(f) + ": c'è un lookbehind, su Safari vecchi il sito non parte");
}
