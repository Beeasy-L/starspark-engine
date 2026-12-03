#!/usr/bin/env node
// Print an HTML page to PDF through Edge CDP (port 9227).
// Usage: node tools/print_pdf.mjs <url> <out.pdf> [--width 8.27] [--height 11.69] [--margin 0]
import fs from 'node:fs';

const args = process.argv.slice(2);
const url = args[0];
const out = args[1];
function flag(name, def) {
  const i = args.indexOf('--' + name);
  return i >= 0 ? args[i + 1] : def;
}
const width = Number(flag('width', 8.27));
const height = Number(flag('height', 11.69));
const margin = Number(flag('margin', 0));

const base = 'http://127.0.0.1:9227';
const created = await fetch(base + '/json/new?about:blank', {method: 'PUT'}).then(r => r.json());
const ws = new WebSocket(created.webSocketDebuggerUrl);
let seq = 0;
const pending = new Map();
ws.addEventListener('message', ev => {
  const msg = JSON.parse(ev.data);
  if (msg.id && pending.has(msg.id)) {
    const {resolve, reject} = pending.get(msg.id);
    pending.delete(msg.id);
    if (msg.error) reject(new Error(JSON.stringify(msg.error)));
    else resolve(msg.result);
  }
});
await new Promise((resolve, reject) => {
  ws.addEventListener('open', resolve, {once: true});
  ws.addEventListener('error', reject, {once: true});
});
function send(method, params = {}) {
  const id = ++seq;
  ws.send(JSON.stringify({id, method, params}));
  return new Promise((resolve, reject) => pending.set(id, {resolve, reject}));
}
await send('Page.enable');
await send('Page.navigate', {url});
await new Promise(r => setTimeout(r, 900));
await send('Runtime.evaluate', {expression: 'document.fonts.ready.then(()=>Promise.all(Array.from(document.images).map(i=>i.complete?1:new Promise(r=>{i.onload=i.onerror=r}))))', awaitPromise: true});
await new Promise(r => setTimeout(r, 500));
const res = await send('Page.printToPDF', {
  printBackground: true,
  paperWidth: width,
  paperHeight: height,
  marginTop: margin,
  marginBottom: margin,
  marginLeft: margin,
  marginRight: margin,
  preferCSSPageSize: true,
});
fs.writeFileSync(out, Buffer.from(res.data, 'base64'));
console.log('PDF ' + out + ' ' + fs.statSync(out).size);
await send('Page.close').catch(() => {});
ws.close();
