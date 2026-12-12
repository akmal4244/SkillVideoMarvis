// Semak keperluan. Kunci tidak sekali-kali dipaparkan.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { AKAR, FFMPEG, FFPROBE, cariBrowser } from './lib.mjs';
const ada = (n, ok, nota = '', wajib = true) => { console.log(`${ok ? 'OK     ' : wajib ? 'TIADA  ' : 'pilihan'} ${n}${ok ? '' : '  ' + nota}`); return ok || !wajib; };
const jalan = c => spawnSync(c, ['-version']).status === 0; let ok = true;
ok &= ada('Node 22+', +process.versions.node.split('.')[0] >= 22, 'muat turun di nodejs.org');
ok &= ada('ffmpeg', jalan(FFMPEG), 'winget install Gyan.FFmpeg | brew install ffmpeg | apt install ffmpeg');
ok &= ada('ffprobe', jalan(FFPROBE), 'dipasang bersama ffmpeg');
ok &= ada('Chrome atau Edge', !!cariBrowser(), 'isi BROWSER_PATH dalam .env');
ok &= ada('Pakej npm', fs.existsSync(path.join(AKAR, 'node_modules/three')), 'jalankan npm install');
ada('ELEVENLABS_API_KEY', !!process.env.ELEVENLABS_API_KEY, 'perlu untuk suara latar', false);
ada('ELEVENLABS_VOICE_ID', !!process.env.ELEVENLABS_VOICE_ID, 'perlu untuk suara latar', false);
ada('GEMINI_API_KEY', !!process.env.GEMINI_API_KEY, 'hanya jika guna API Gemini', false);
ada('OPENAI_API_KEY', !!process.env.OPENAI_API_KEY, 'hanya jika guna API OpenAI', false);
console.log(ok ? '\nEnjin sedia. Cuba: npm run demo && npm run siap' : '\nLengkapkan perkara bertanda TIADA dahulu.'); process.exit(ok ? 0 : 1);
