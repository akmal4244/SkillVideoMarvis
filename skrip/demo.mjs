// Sediakan projek contoh dengan gambar jana sendiri (tiada hak cipta, tiada kunci diperlukan).
import fs from 'node:fs';
import path from 'node:path';
import { AKAR, PROJEK, berhenti, ff } from './lib.mjs';
if (fs.existsSync(path.join(PROJEK, 'projek.json'))) berhenti('projek/projek.json sudah ada. Pindahkan projek itu dahulu supaya tidak ditimpa.');
fs.mkdirSync(path.join(PROJEK, 'foto'), { recursive: true });
const W = [['0x0f3d4c', '0x19c3b2'], ['0x13233f', '0x3f7cac'], ['0x0b3b36', '0x7fe3c4'], ['0x1c2a4a', '0x9fb8d9']];
W.forEach(([a, b], i) => ff(['-f', 'lavfi', '-i', `gradients=s=1600x1067:c0=${a}:c1=${b}:n=2:x0=${i * 300}:y0=0:x1=1600:y1=1067:d=1`, '-frames:v', '1', '-q:v', '3', path.join(PROJEK, 'foto', `contoh-${i + 1}.jpg`)]));
fs.copyFileSync(path.join(AKAR, 'contoh/projek.json'), path.join(PROJEK, 'projek.json'));
console.log('Projek contoh sedia dalam projek/. Seterusnya: npm run siap');
