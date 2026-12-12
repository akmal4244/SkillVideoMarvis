// projek.json -> data.json (sari kata, babak, bingkai klip) + semakan logik
import fs from 'node:fs';
import path from 'node:path';
import { BINA, PROJEK, bacaProjek, berhenti, failProjek, ff } from './lib.mjs';

const P = bacaProjek(), masalah = []; fs.mkdirSync(BINA, { recursive: true });
const fm = path.join(BINA, 'masa.json');
let masa = fs.existsSync(fm) ? JSON.parse(fs.readFileSync(fm, 'utf8')) : null;
if (masa && masa.map(m => m.teks).join('|') !== P.suara.map(s => s.teks).join('|')) { console.warn('Skrip berubah selepas suara dijana. Jalankan "npm run suara" semula; sari kata kini dianggar.'); masa = null; }
if (masa) masa.forEach((m, i) => m.mula = P.suara[i].mula);
else masa = P.suara.map(s => { let t = 0; const kata = s.teks.split(/\s+/).map(k => { const d = .16 + k.length * .055; const r = [k, t, t + d]; t += d + .05; return r; }); return { mula: s.mula, d: t, teks: s.teks, kata }; });

// ---- sari kata: pecah ikut ayat, kemudian seimbangkan (maks 38 aksara)
const pjg = a => a.map(k => k[0]).join(' ').length, sari = [];
function pecah(c) {
  if (pjg(c) <= 36) return [c];
  let n = Math.ceil(pjg(c) / 36), g;
  for (; n <= c.length; n++) { g = []; let i = 0; for (let k = 0; k < n; k++) { const sasar = pjg(c.slice(i)) / (n - k); let j = i + 1; while (j < c.length - (n - k - 1) && pjg(c.slice(i, j + 1)) <= Math.max(sasar, 1) + 3 && !(/,$/.test(c[j - 1][0]) && pjg(c.slice(i, j)) > 13)) j++; if (k === n - 1) j = c.length; g.push(c.slice(i, j)); i = j; } if (g.every(x => x.length && pjg(x) <= 38)) break; }
  return g;
}
for (const m of masa) { let c = []; for (const k of m.kata) { c.push([k[0], +(m.mula + k[1]).toFixed(2), +(m.mula + k[2]).toFixed(2)]); if (/[.?!:]$/.test(k[0])) { sari.push(...pecah(c)); c = []; } } if (c.length) sari.push(...pecah(c)); }
const S = sari.map((k, i) => ({ a: k[0][1] - .05, b: Math.min(k.at(-1)[2] + .45, sari[i + 1] ? sari[i + 1][0][1] - .06 : P.tempoh), k }));

// ---- babak
const J = { kiri: 1, zum: 2, atas: 3, sapu: 4 }, syot = [];
P.syot.sort((a, b) => a.a - b.a).forEach((s, i) => {
  const o = { a: s.a, b: s.b ?? P.syot[i + 1]?.a ?? P.tempoh, x: s.x, y: s.y, z: s.zum, m: s.bingkai ? 1 : 0, arah: i % 2 ? -1 : 1, t: J[s.peralihan] || 1 };
  if (s.foto) { if (!fs.existsSync(failProjek(s.foto))) masalah.push('Foto tiada: ' + s.foto); o.f = s.foto; }
  if (s.klip) { const f = failProjek(s.klip); if (!fs.existsSync(f)) masalah.push('Klip tiada: ' + s.klip); else {
    const n = 'k' + i, d = path.join(BINA, 'klip', n); fs.rmSync(d, { recursive: true, force: true }); fs.mkdirSync(d, { recursive: true });
    ff(['-ss', String(s.mulaKlip || 0), '-t', String(o.b - o.a + .8), '-i', f, '-vf', 'fps=30,scale=1080:1536:force_original_aspect_ratio=increase:flags=lanczos', '-q:v', '3', path.join(d, '%04d.jpg')]);
    o.klip = n; o.n = fs.readdirSync(d).length; if (!o.n) masalah.push('Klip kosong pada masa itu: ' + s.klip); } }
  syot.push(o);
});
if (!syot.length) masalah.push('Tiada syot.');
for (const f of P.terowong) if (!fs.existsSync(failProjek(f))) masalah.push('Foto terowong tiada: ' + f);
const T = [...P.tajuk].sort((a, b) => a.a - b.a);
T.forEach((t, i) => { if (T[i + 1] && t.b > T[i + 1].a + .05) masalah.push(`Tajuk bertindih: "${t.baris.join(' ')}" dan "${T[i + 1].baris.join(' ')}"`); if (t.b - t.a < 1.1) masalah.push(`Tajuk terlalu pantas (<1.1 s): "${t.baris.join(' ')}"`); });
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const tebal = s => esc(s).replace(/\*(.+?)\*/g, '<em>$1</em>');               // *perkataan* = warna aksen
const E = P.tamat || { a: P.tempoh - 3, tajuk: P.namaProjek || '' };
const data = { tempoh: P.tempoh, warna: P.warna, syot, sari: S, terowong: P.terowong.length ? P.terowong : null,
  d3: P.tiga_d.map(q => ({ q: { glob: 'otak', terowong: 'terowong', bot: 'bot' }[q.jenis], a: q.a, b: q.b, y: q.y ?? (q.jenis === 'bot' ? -.75 : q.jenis === 'glob' ? -.45 : 0), s: q.skala ?? .86 })),
  tajuk: T.map(t => ({ a: t.a, b: t.b, k: t.letak === 'tengah' ? 'tengah' : t.letak === 'bawah' ? 'bawah' : '', s: t.kecil ? esc(t.kecil) : '', l: t.baris.map(tebal) })),
  nama: P.nama.map(n => ({ a: n.a, b: n.b, n: esc(n.nama), g: esc(n.peranan) })),
  tamat: { a: E.a, h: (E.logo ? `<img src="/projek/${esc(E.logo)}">` : '') + `<b>${esc(E.tajuk || '')}</b>` + (E.subtajuk ? `<span>${esc(E.subtajuk)}</span>` : '') + (E.butang ? `<u>${esc(E.butang)}</u>` : '') } };
if (masalah.length) berhenti('\n - ' + masalah.join('\n - '));
fs.writeFileSync(path.join(BINA, 'data.json'), JSON.stringify(data));
console.log(`Sedia: ${syot.length} babak, ${T.length} tajuk, ${S.length} sari kata, ${P.tempoh} s.`);
