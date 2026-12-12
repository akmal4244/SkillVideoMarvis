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

## Tanggungjawab anda

Guna suara klon hanya untuk suara anda sendiri atau dengan izin pemiliknya. Pastikan anda ada hak ke atas foto dan muzik. Semak fakta sebelum terbit. CapCut, Canva, Gemini, ChatGPT, Claude dan ElevenLabs ialah jenama pemilik masing-masing; projek ini tiada kaitan rasmi dengan mereka.

## Lesen

Kod: [MIT](LICENSE). three.js (MIT), GSAP (lesen Standard GSAP) dan Plus Jakarta Sans (OFL) dipasang melalui npm di bawah lesen masing-masing.
