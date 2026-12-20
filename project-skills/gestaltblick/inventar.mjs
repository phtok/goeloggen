// Gestaltblick: Inventar der Schriftgrade, Schnitte und Textfarben einer Seite.
// Aufruf: node project-skills/gestaltblick/inventar.mjs <pfad> [breite] [selektor]
// selektor: nur diesen Bereich messen, z. B. '.stage' (ohne Werkzeug-Rahmen).
// Liefert das Repo selbst aus (Port 8898) und misst am gerenderten Blatt.
import { createRequire } from 'node:module';
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, resolve } from 'node:path';

const require = createRequire(import.meta.url);
const { chromium } = require('/opt/node22/lib/node_modules/playwright');

const pfad = process.argv[2];
const breite = Number(process.argv[3] || 1280);
const selektor = process.argv[4] || 'body';
if (!pfad) { console.error('Pfad fehlt: node inventar.mjs <pfad> [breite]'); process.exit(1); }

const wurzel = resolve('.');
const typen = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript',
  '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2', '.woff': 'font/woff' };
const server = createServer(async (req, res) => {
  try {
    let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (p.endsWith('/')) p += 'index.html';
    const datei = join(wurzel, p);
    if (!datei.startsWith(wurzel)) { res.writeHead(403).end(); return; }
    res.writeHead(200, { 'content-type': typen[extname(datei)] || 'application/octet-stream' });
    res.end(await readFile(datei));
  } catch { res.writeHead(404).end(); }
}).listen(8898);

const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: breite, height: 900 } });
await p.goto(`http://127.0.0.1:8898/${pfad.replace(/^\//, '')}`);
await p.waitForTimeout(1500);

const daten = await p.evaluate((selektor) => {
  const grade = new Map(), schnitte = new Map(), farben = new Map();
  const zaehle = (m, k, t) => { const e = m.get(k) || { n: 0, bsp: t }; e.n++; m.set(k, e); };
  for (const el of document.querySelectorAll(`${selektor} *`)) {
    const text = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(' ').trim();
    if (!text || el.closest('script,style,noscript')) continue;
    const s = getComputedStyle(el);
    if (s.display === 'none' || s.visibility === 'hidden') continue;
    const kurz = text.slice(0, 40);
    zaehle(grade, s.fontSize, kurz);
    zaehle(schnitte, `${s.fontFamily.split(',')[0].replace(/"/g, '')} ${s.fontWeight}`, kurz);
    zaehle(farben, s.color, kurz);
  }
  const liste = m => [...m].map(([k, v]) => ({ wert: k, n: v.n, beispiel: v.bsp }));
  return { grade: liste(grade), schnitte: liste(schnitte), farben: liste(farben) };
}, selektor);
await b.close(); server.close();

daten.grade.sort((a, c) => parseFloat(a.wert) - parseFloat(c.wert));
console.log(`\nGrade (${daten.grade.length}) bei ${breite} px in ${selektor}`);
daten.grade.forEach((g, i) => {
  const vor = daten.grade[i - 1];
  const fast = vor && parseFloat(g.wert) / parseFloat(vor.wert) < 1.04 ? '  ← Fast-Paar' : '';
  const klein = parseFloat(g.wert) < 14 ? '  ← unter 14 px (B03)' : '';
  console.log(`  ${g.wert.padEnd(9)} ${String(g.n).padStart(4)}×  ‹${g.beispiel}›${fast}${klein}`);
});
console.log(`\nSchnitte (${daten.schnitte.length})`);
daten.schnitte.sort((a, c) => c.n - a.n).forEach(s => console.log(`  ${s.wert.padEnd(28)} ${String(s.n).padStart(4)}×  ‹${s.beispiel}›`));
console.log(`\nTextfarben (${daten.farben.length})`);
daten.farben.sort((a, c) => c.n - a.n).forEach(f => console.log(`  ${f.wert.padEnd(22)} ${String(f.n).padStart(4)}×  ‹${f.beispiel}›`));
