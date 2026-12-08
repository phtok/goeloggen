// A4-PDF des Spickzettels ‹Schriften mischen›, aus derselben Seite gedruckt
// (@media print in schriften-mischen.html) – eine Quelle, kein Nachbau.
// Aufruf: node tools/build_spickzettel_schriften_mischen.mjs
import { createRequire } from 'node:module';
import http from 'node:http';
import { readFile } from 'node:fs/promises';
import path from 'node:path';
import { existsSync } from 'node:fs';

// playwright aus tools/node_modules (tools/package.json) oder global vorinstalliert.
const { chromium } = createRequire(import.meta.url)('playwright');

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const OUT = 'assets/typografie/Spickzettel-Schriften-mischen.pdf';
const TYP = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.json': 'application/json',
  '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.woff': 'font/woff', '.otf': 'font/otf', '.ttf': 'font/ttf' };

const server = http.createServer(async (req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  if (!p.startsWith(ROOT)) { res.writeHead(403).end(); return; }
  try { res.writeHead(200, { 'content-type': TYP[path.extname(p)] || 'application/octet-stream' }).end(await readFile(p)); }
  catch { res.writeHead(404).end(); }
}).listen(0);
const port = server.address().port;

const exe = process.env.CHROMIUM_PATH || (existsSync('/opt/pw-browsers/chromium') ? '/opt/pw-browsers/chromium' : undefined);
const browser = await chromium.launch(exe ? { executablePath: exe } : {});
const page = await browser.newPage();
await page.goto(`http://localhost:${port}/schriften-mischen.html`, { waitUntil: 'networkidle' });
await page.evaluate(() => document.fonts.ready);
await page.emulateMedia({ media: 'print', colorScheme: 'light' });
await page.pdf({ path: path.join(ROOT, OUT), format: 'A4', preferCSSPageSize: true, printBackground: false, tagged: true, outline: false });
await browser.close();
server.close();
console.log('geschrieben:', OUT);
