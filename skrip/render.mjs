// Render berketentuan: setiap bingkai dilukis pada masa tepat, jadi tiada bingkai tercicir.
//   node skrip/render.mjs uji [1.2,5,9]   -> projek/uji/*.jpg
//   node skrip/render.mjs semua           -> projek/.bina/senyap.mp4
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { AKAR, BINA, FFMPEG, PROJEK, bacaProjek, berhenti, cariBrowser } from './lib.mjs';

const [mod = 'uji', masa] = process.argv.slice(2), P = bacaProjek(), tunggu = ms => new Promise(r => setTimeout(r, ms));
if (!fs.existsSync(path.join(BINA, 'data.json'))) berhenti('Jalankan "npm run bina" dahulu.');
const JENIS = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml' };
const pelayan = http.createServer((q, s) => {
  let u; try { u = decodeURIComponent(new URL(q.url, 'http://x').pathname); } catch { s.writeHead(400).end(); return; }
  const f = path.resolve(AKAR, '.' + (u === '/' ? '/enjin/index.html' : u));
  const boleh = ['enjin', 'projek', 'node_modules'].some(d => f.startsWith(path.join(AKAR, d) + path.sep));
  if (!boleh || !fs.existsSync(f) || !fs.statSync(f).isFile()) { s.writeHead(404).end(); return; }
  s.writeHead(200, { 'content-type': JENIS[path.extname(f).toLowerCase()] || 'application/octet-stream' }); fs.createReadStream(f).pipe(s);
});
await new Promise(r => pelayan.listen(0, '127.0.0.1', r));
const br = cariBrowser(); if (!br) berhenti('Chrome atau Edge tidak dijumpai. Isi BROWSER_PATH dalam .env.');
// Tutup pelayar render yang tertinggal apabila larian terdahulu dihentikan secara paksa.
// Hanya pelayar dalam folder svm- yang proses induknya sudah mati, dan GUID DevTools mesti sepadan.
async function kemasYatim() {
  const hidup = pid => { try { process.kill(pid, 0); return true; } catch (e) { return e.code === 'EPERM'; } };
  for (const n of fs.readdirSync(os.tmpdir()).filter(n => n.startsWith('svm-'))) try {
    const d = path.join(os.tmpdir(), n), pid = +fs.readFileSync(path.join(d, 'induk.pid'), 'utf8'); if (!pid || hidup(pid)) continue;
    const [port, laluan] = fs.readFileSync(path.join(d, 'DevToolsActivePort'), 'utf8').trim().split(/\r?\n/);
    const v = await (await fetch(`http://127.0.0.1:${port}/json/version`, { signal: AbortSignal.timeout(1500) })).json(); if (!v.webSocketDebuggerUrl.endsWith(laluan)) continue;
    const ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise((r, x) => { ws.onopen = r; ws.onerror = x; }); ws.send(JSON.stringify({ id: 1, method: 'Browser.close' })); await new Promise(r => { ws.onclose = r; setTimeout(r, 1500); });
  } catch { }
}
await kemasYatim();
const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'svm-'));
fs.writeFileSync(path.join(prof, 'induk.pid'), String(process.pid));
const px = spawn(br, ['--headless=new', '--remote-debugging-port=0', '--user-data-dir=' + prof, '--enable-gpu', '--ignore-gpu-blocklist', '--no-first-run', '--force-device-scale-factor=1', '--window-size=1080,1920', 'about:blank'], { stdio: 'ignore' });
let cdp; const tutup = async k => { try { if (cdp) await Promise.race([cdp('Browser.close'), tunggu(1500)]); } catch { } try { px.kill(); } catch { } pelayan.close(); process.exit(k); };
let port; for (let i = 0; i < 60 && !port; i++) { await tunggu(250); try { port = fs.readFileSync(path.join(prof, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch { } }
if (!port) { console.error('RALAT: Browser tidak dapat dimulakan.'); await tutup(1); }
const tab = await (await fetch(`http://127.0.0.1:${port}/json/new?about:blank`, { method: 'PUT' })).json();
const ws = new WebSocket(tab.webSocketDebuggerUrl), P_ = new Map(); let id = 0;
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.method === 'Runtime.exceptionThrown') console.error('HALAMAN:', m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); P_.get(m.id)?.(m); P_.delete(m.id); };
await new Promise(r => ws.onopen = r);
cdp = (method, params = {}) => new Promise(r => { P_.set(++id, r); ws.send(JSON.stringify({ id, method, params })); });
const ev = async x => (await cdp('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true })).result?.result?.value;
await cdp('Runtime.enable'); await cdp('Page.enable');
await cdp('Emulation.setDeviceMetricsOverride', { width: 1080, height: 1920, deviceScaleFactor: 1, mobile: false });
await cdp('Page.navigate', { url: `http://127.0.0.1:${pelayan.address().port}/` });
let sedia; for (let i = 0; i < 120 && sedia !== 'ok'; i++) { await tunggu(500); sedia = await ev('typeof siap==="undefined"?"":siap'); }
if (sedia !== 'ok') { console.error('RALAT: Halaman video gagal dimuat.'); await tutup(1); }
const ambil = async (t, q) => { await ev(`seek(${t})`); return Buffer.from((await cdp('Page.captureScreenshot', { format: 'jpeg', quality: q, optimizeForSpeed: true })).result.data, 'base64'); };
if (mod === 'uji') {
  const D = path.join(PROJEK, 'uji'); fs.mkdirSync(D, { recursive: true });
  const T = masa ? masa.split(',').map(Number) : Array.from({ length: 16 }, (_, i) => +((i + .5) * P.tempoh / 16).toFixed(2));
  for (const t of T) fs.writeFileSync(path.join(D, `bingkai-${String(t).padStart(5, '0')}.jpg`), await ambil(t, 85));
  console.log(`${T.length} bingkai ujian dalam projek/uji. Semak teks, muka dan sari kata sebelum render penuh.`);
} else {
  const N = Math.round(P.tempoh * 30);
  const f = spawn(FFMPEG, ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', path.join(BINA, 'senyap.mp4')], { stdio: ['pipe', 'inherit', 'inherit'] });
  const habis = new Promise(r => f.on('close', r));
  for (let i = 0; i < N; i++) { if (!f.stdin.write(await ambil(i / 30, 93))) await new Promise(r => f.stdin.once('drain', r)); if (i % 150 === 0) console.log(`${Math.round(i / N * 100)}%`); }
  f.stdin.end(); if (await habis) { console.error('RALAT: ffmpeg gagal semasa render.'); await tutup(1); } console.log('100%  projek/.bina/senyap.mp4');
}
await tutup(0);
