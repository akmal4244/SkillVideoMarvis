import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

export const AKAR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const PROJEK = path.join(AKAR, 'projek');
export const BINA = path.join(PROJEK, '.bina');

const envFail = path.join(AKAR, '.env');
if (fs.existsSync(envFail)) {
  for (const b of fs.readFileSync(envFail, 'utf8').split(/\r?\n/)) {
    const m = b.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*?)\s*$/);
    if (m && m[2] && !process.env[m[1]]) process.env[m[1]] = m[2].replace(/^(['"])(.*)\1$/, '$2');
  }
}
export const FFMPEG = process.env.FFMPEG_PATH || 'ffmpeg';
export const FFPROBE = process.env.FFMPEG_PATH ? process.env.FFMPEG_PATH.replace(/ffmpeg(\.exe)?$/i, 'ffprobe$1') : 'ffprobe';

export function berhenti(mesej) { console.error('RALAT: ' + mesej); process.exit(1); }
export function ff(args, opsyen = {}) {
  const r = spawnSync(FFMPEG, ['-hide_banner', '-nostdin', '-y', '-v', 'error', ...args], { maxBuffer: 1 << 30, ...opsyen });
  if (r.error) berhenti('ffmpeg tidak dijumpai. Pasang ffmpeg atau isi FFMPEG_PATH dalam .env.');
  if (r.status !== 0) berhenti('ffmpeg gagal: ' + String(r.stderr).slice(0, 600));
  return r;
}
export function tempohMedia(fail) {
  const r = spawnSync(FFPROBE, ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', fail], { encoding: 'utf8' });
  return parseFloat(r.stdout);
}
export function bacaProjek() {
  const f = path.join(PROJEK, 'projek.json');
  if (!fs.existsSync(f)) berhenti('projek/projek.json tiada. Jalankan "npm run demo" atau salin contoh/projek.json.');
  let p;
  try { p = JSON.parse(fs.readFileSync(f, 'utf8')); } catch (e) { berhenti('projek.json bukan JSON yang sah: ' + e.message); }
  p.tempoh ??= 60;
  p.warna = { latar: '#071426', aksen: '#19c3b2', aksen2: '#2fe0cd', atasAksen: '#05202a', ...p.warna };
  for (const k of ['suara', 'syot', 'tajuk', 'nama', 'tiga_d', 'terowong']) p[k] ??= [];
  return p;
}
/** Fail projek mesti kekal dalam folder projek/. */
export function failProjek(rel) {
  const f = path.resolve(PROJEK, rel);
  if (f !== PROJEK && !f.startsWith(PROJEK + path.sep)) berhenti('Laluan keluar dari folder projek: ' + rel);
  return f;
}
export function cariBrowser() {
  const L = [process.env.BROWSER_PATH,
    'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/microsoft-edge'];
  return L.find(f => f && fs.existsSync(f));
}
