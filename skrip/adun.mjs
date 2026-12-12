// Suara + muzik (merendah bila ada suara) + bunyi peralihan -> projek/siap.mp4 (-14 LUFS)
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { BINA, FFMPEG, PROJEK, bacaProjek, berhenti, failProjek, ff, tempohMedia } from './lib.mjs';

const P = bacaProjek(), SR = 48000, N = Math.round(P.tempoh * SR), senyap = path.join(BINA, 'senyap.mp4');
if (!fs.existsSync(senyap)) berhenti('Jalankan "npm run render" dahulu.');
const D = JSON.parse(fs.readFileSync(path.join(BINA, 'data.json'), 'utf8'));
const baca = (f, ss = 0) => { const b = ff(['-ss', String(ss), '-i', f, '-f', 'f32le', '-ac', '2', '-ar', String(SR), '-']).stdout; return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + (b.length & ~7))); };
const rms = (x, min = 0) => { let s = 0, n = 0; for (const v of x) if (Math.abs(v) >= min) { s += v * v; n++; } return n ? Math.sqrt(s / n) : 0; };
const gain = (x, sasar, min) => { const r = rms(x, min); if (r) for (let i = 0; i < x.length; i++) x[i] *= sasar / r; return x; };
const vo = new Float32Array(N * 2), mu = new Float32Array(N * 2), fx = new Float32Array(N * 2);
const letak = (ke, x, s) => { const o = Math.round(s * SR) * 2; for (let i = Math.max(0, -o); i < x.length && i + o < ke.length; i++) ke[i + o] += x[i]; };
const fm = path.join(BINA, 'masa.json'); let adaVo = false;
if (fs.existsSync(fm)) { const M = JSON.parse(fs.readFileSync(fm, 'utf8')); if (M.map(m => m.teks).join('|') === P.suara.map(s => s.teks).join('|')) { M.forEach((m, i) => letak(vo, baca(path.join(BINA, 'suara', m.fail)), P.suara[i].mula)); adaVo = M.length > 0; } }
if (adaVo) gain(vo, .11, .01);
if (P.muzik?.fail) { const m = gain(baca(failProjek(P.muzik.fail), P.muzik.mula || 0), .11); if (m.length) for (let i = 0; i < mu.length; i++) mu[i] = m[i % m.length]; }
let g = .7; for (let i = 0; i < N; i++) { // sampul muzik: perlahan bila suara ada dalam 0.25 s
  if (i % 480 === 0) { let ada = 0; for (let k = -12000; k < 12000; k += 48) ada = Math.max(ada, Math.abs(vo[(i + k) * 2] || 0)); var sasar = ada > .02 ? .27 : .7; }
  g += (sasar - g) * .00012; const t = i / SR, f = Math.min(1, t / .4) * Math.max(0, Math.min(1, (P.tempoh - t) / 1.6)); mu[i * 2] *= g * f; mu[i * 2 + 1] *= g * f;
}
const deru = () => { const n = Math.round(.62 * SR), x = new Float32Array(n * 2); let a = [0, 0], b = [0, 0]; for (let i = 0; i < n; i++) { const u = i / n, e = Math.sin(Math.PI * u ** .8) ** 3; for (const c of [0, 1]) { const w = Math.random() * 2 - 1; a[c] += (w - a[c]) * .28; b[c] += (a[c] - b[c]) * .03; x[i * 2 + c] = (a[c] - b[c]) * e * (c ? .3 + u * .7 : 1 - u * .7) * .12; } } return x; };
const hentak = () => { const n = Math.round(1.1 * SR), x = new Float32Array(n * 2); for (let i = 0; i < n; i++) { const u = i / SR, v = Math.sin(2 * Math.PI * (46 * u + 26 * (1 - Math.exp(-u * 22)) / 22)) * Math.exp(-u * 5) * Math.min(1, u / .004) * .22; x[i * 2] = x[i * 2 + 1] = v; } return x; };
if (P.kesanBunyi !== false) { for (const s of D.syot.slice(1)) letak(fx, deru(), s.a - .34); for (const t of [.05, D.tamat.a]) letak(fx, hentak(), t); }
const campur = new Float32Array(N * 2); let puncak = 0; for (let i = 0; i < campur.length; i++) { campur[i] = vo[i] + mu[i] + fx[i]; puncak = Math.max(puncak, Math.abs(campur[i])); } if (puncak > .95) for (let i = 0; i < campur.length; i++) campur[i] *= .95 / puncak;
const tulis = (x, f, c) => ff(['-f', 'f32le', '-ar', String(SR), '-ac', '2', '-i', '-', ...c, f], { input: Buffer.from(x.buffer) });
const wav = path.join(BINA, 'campur.wav'); tulis(campur, wav, ['-c:a', 'pcm_s16le']);
const L = path.join(PROJEK, 'lapisan'); fs.mkdirSync(L, { recursive: true });       // untuk disunting lagi dalam CapCut
fs.copyFileSync(senyap, path.join(L, 'gambar.mp4')); tulis(vo, path.join(L, 'suara.m4a'), ['-c:a', 'aac', '-b:a', '256k']); tulis(mu, path.join(L, 'muzik.m4a'), ['-c:a', 'aac', '-b:a', '256k']); tulis(fx, path.join(L, 'kesan.m4a'), ['-c:a', 'aac', '-b:a', '256k']);
let af = 'anull'; if (puncak > .001) { const r = spawnSync(FFMPEG, ['-hide_banner', '-nostdin', '-i', wav, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], { encoding: 'utf8' }).stderr, j = JSON.parse(r.slice(r.lastIndexOf('{'), r.lastIndexOf('}') + 1)); if (Number.isFinite(+j.input_i)) af = `loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true`; }
const siap = path.join(PROJEK, 'siap.mp4');
ff(['-i', senyap, '-i', wav, '-af', af, '-ar', '48000', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-t', String(P.tempoh), '-movflags', '+faststart', siap]);
console.log(`Siap: ${siap} (${tempohMedia(siap).toFixed(2)} s, suara: ${adaVo ? 'ada' : 'tiada'}, muzik: ${P.muzik?.fail ? 'ada' : 'tiada'})`);
