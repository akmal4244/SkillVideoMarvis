// Jana suara latar ElevenLabs + masa setiap perkataan. Perlu kunci API pengguna sendiri.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { BINA, bacaProjek, berhenti, tempohMedia } from './lib.mjs';

const P = bacaProjek();
const kunci = process.env.ELEVENLABS_API_KEY, suara = process.env.ELEVENLABS_VOICE_ID;
if (!kunci || !suara) berhenti('Isi ELEVENLABS_API_KEY dan ELEVENLABS_VOICE_ID dalam .env (kunci dan suara anda sendiri). Tanpa suara, terus "npm run siap" untuk video bersari kata sahaja.');
const D = path.join(BINA, 'suara'); fs.mkdirSync(D, { recursive: true });
const model = process.env.ELEVENLABS_MODEL || 'eleven_multilingual_v2';
const keluar = [];
for (const [i, b] of P.suara.entries()) {
  const id = crypto.createHash('sha1').update([suara, model, b.teks].join('|')).digest('hex').slice(0, 16);
  const mp3 = path.join(D, id + '.mp3'), js = path.join(D, id + '.json');
  if (!fs.existsSync(mp3) || !fs.existsSync(js)) {
    const r = await fetch(`https://api.elevenlabs.io/v1/text-to-speech/${encodeURIComponent(suara)}/with-timestamps?output_format=mp3_44100_128`, {
      method: 'POST', headers: { 'xi-api-key': kunci, 'content-type': 'application/json' },
      body: JSON.stringify({ text: b.teks, model_id: model, voice_settings: { stability: .5, similarity_boost: .8, style: .2, use_speaker_boost: true } }) });
    if (!r.ok) berhenti(`ElevenLabs ${r.status}: ${(await r.text()).slice(0, 300)}`);
    const j = await r.json(), a = j.alignment, kata = [];
    let w = '', s = 0, e = 0;
    a.characters.forEach((c, k) => { if (/\s/.test(c)) { if (w) kata.push([w, s, e]); w = ''; } else { if (!w) s = a.character_start_times_seconds[k]; w += c; e = a.character_end_times_seconds[k]; } });
    if (w) kata.push([w, s, e]);
    fs.writeFileSync(mp3, Buffer.from(j.audio_base64, 'base64')); fs.writeFileSync(js, JSON.stringify(kata));
  }
  const d = tempohMedia(mp3); keluar.push({ mula: b.mula, d, teks: b.teks, fail: id + '.mp3', kata: JSON.parse(fs.readFileSync(js, 'utf8')) });
  console.log(`${i + 1}/${P.suara.length}  ${b.mula.toFixed(2)}s  ${d.toFixed(2)}s  ${b.teks}`);
}
keluar.forEach((r, i) => { const n = keluar[i + 1]; if (n && r.mula + r.d > n.mula) console.warn(`AMARAN: baris ${i + 1} tamat ${(r.mula + r.d).toFixed(2)}s, bertindih dengan baris ${i + 2} (${n.mula}s)`); });
const akhir = keluar.at(-1); if (akhir && akhir.mula + akhir.d > P.tempoh - 1) console.warn('AMARAN: suara tamat kurang 1 saat sebelum video habis.');
fs.writeFileSync(path.join(BINA, 'masa.json'), JSON.stringify(keluar, null, 1));
