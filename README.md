# SkillVideoMarvis

Skill dan enjin sumber terbuka untuk membina video menegak 9:16 bersama agen AI: skrip, suara ElevenLabs, sari kata ikut perkataan, motion 3D, muzik dan draf CapCut.

**Ini rangka.** Repo ini tidak membawa kunci, akaun, suara, muzik atau foto sesiapa. Anda log masuk dan guna kunci anda sendiri.

*English: an open-source skill and render engine for 9:16 videos built with an AI agent. It ships without any keys, accounts, voices, music or photos. Bring your own.*

## Pasang

Perlu: Node 22+, ffmpeg, dan Chrome atau Edge.

```bash
git clone https://github.com/akmal4244/SkillVideoMarvis
cd SkillVideoMarvis
npm install
npm run semak
```

Cuba tanpa sebarang kunci:

```bash
npm run demo
npm run siap      # hasil: projek/siap.mp4
```

### Pasang sebagai skill Claude Code

Buka folder repo ini dalam Claude Code dan taip "guna skills/skill-video-marvis/SKILL.md". Untuk kegunaan di mana-mana folder, salin folder skill:

```bash
# macOS / Linux
cp -r skills/skill-video-marvis ~/.claude/skills/
```

```powershell
# Windows
Copy-Item -Recurse skills\skill-video-marvis "$HOME\.claude\skills\"
```

Skill ini teks Markdown biasa, jadi Codex, Gemini CLI dan agen lain boleh membacanya juga. Enjin kekal dalam folder repo; beritahu agen lokasinya.

## Kunci anda

```bash
cp .env.example .env
```

| Pemboleh ubah | Untuk | Wajib? |
|---|---|---|
| `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID` | Suara latar | Hanya jika mahu suara |
| `GEMINI_API_KEY` | Imej/video melalui API Gemini | Pilihan |
| `OPENAI_API_KEY` | Imej melalui API OpenAI | Pilihan |

Canva, CapCut, Google Flow dan ChatGPT di pelayar guna log masuk anda sendiri, bukan `.env`. Fail `.env` sudah diabaikan oleh Git.

## Guna

Beritahu agen apa yang anda mahu, contohnya:

> Buat video 60 saat tentang kursus saya. Foto ada dalam folder ini. Guna suara saya, tajuk besar, sari kata, dan akhiri dengan ajakan follow.

Atau jalankan sendiri:

| Arahan | Hasil |
|---|---|
| `npm run suara` | Suara dan masa setiap perkataan |
| `npm run bina` | Semak projek dan sediakan data |
| `npm run uji` | 16 bingkai ujian dalam `projek/uji/` |
| `npm run siap` | `projek/siap.mp4` dan `projek/lapisan/` |

Panduan: [skrip](skills/skill-video-marvis/rujukan/skrip.md), [skema projek.json](skills/skill-video-marvis/rujukan/projek-json.md), [pilihan alat](skills/skill-video-marvis/rujukan/alat.md), [CapCut](skills/skill-video-marvis/rujukan/capcut.md).

## Filem sinematik daripada rakaman asal

Enjin kedua dalam `filem/` (Python) menjadikan rakaman asal sebuah filem pendek 16:9 dan 9:16 sekali gus. Ciri:

- Jalur hitam 2.39:1 untuk 16:9, sari kata dalam jalur bawah
- Gred warna filem, vignet dan bijian halus; rakaman HDR telefon ditukar ke SDR secara automatik
- Kad pembuka, tajuk, kad tempat dan masa, kredit, adegan selepas kredit
- Suara asal dibersihkan dan disamakan aras; narator ElevenLabs dengan sari kata ikut perkataan
- Skor orkestra asal yang dijana dalam kod (tiada sampel orang lain), dengan mood ikut babak
- Muzik turun automatik semasa orang bercakap; bunyi tempat kejadian kekal di bawah
- Semakan sebelum render: fail ada, klip cukup panjang, suara tidak bertindih, teks tidak bertindih atau terkeluar

```bash
pip install -r filem/requirements.txt
python filem/filem.py demo      # projek contoh tanpa kunci dalam projek-filem/
python filem/filem.py semak
python filem/filem.py uji       # helaian bingkai dalam projek-filem/uji/
python filem/filem.py siap      # projek-filem/siap_16x9.mp4 dan siap_9x16.mp4
```

Skema: [filem.json](skills/skill-video-marvis-filem/rujukan/filem-json.md). Contoh: `contoh/filem.json`, `contoh/pov.json`.

## Skill mengikut jenis video

| Skill | Untuk |
|---|---|
| [skill-video-marvis](skills/skill-video-marvis/SKILL.md) | Asas: video menegak bersuara, sari kata, motion 3D, CapCut |
| [skill-video-marvis-filem](skills/skill-video-marvis-filem/SKILL.md) | Filem pendek sinematik daripada rakaman perjalanan atau acara |
| [skill-video-marvis-affiliate](skills/skill-video-marvis-affiliate/SKILL.md) | Review produk dan video affiliate yang jujur |
| [skill-video-marvis-pov](skills/skill-video-marvis-pov/SKILL.md) | POV motosikal, kereta, kerja; bunyi asal, licin |
| [skill-video-marvis-episod](skills/skill-video-marvis-episod/SKILL.md) | Episod bersiri, vlog, sesi soal jawab |
| [skill-video-marvis-acara](skills/skill-video-marvis-acara/SKILL.md) | Video acara, kursus dan majlis |

Pasang semua sekali gus:

```bash
cp -r skills/skill-video-marvis* ~/.claude/skills/
```

## Tanggungjawab anda

Guna suara klon hanya untuk suara anda sendiri atau dengan izin pemiliknya. Pastikan anda ada hak ke atas foto dan muzik. Semak fakta sebelum terbit. CapCut, Canva, Gemini, ChatGPT, Claude dan ElevenLabs ialah jenama pemilik masing-masing; projek ini tiada kaitan rasmi dengan mereka.

## Lesen

Kod: [MIT](LICENSE). three.js (MIT), GSAP (lesen Standard GSAP), Plus Jakarta Sans (OFL) dan Barlow Condensed (OFL, `filem/fon/OFL.txt`) dipasang melalui npm di bawah lesen masing-masing.
