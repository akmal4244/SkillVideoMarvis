---
name: skill-video-marvis-acara
description: Hasilkan video acara, kursus, majlis, program pejabat atau rumusan projek daripada foto dan klip, dengan nama dan jawatan yang tepat, sari kata dan motion 3D. Guna bila pengguna sebut "video acara", "video kursus", "video program", "rumusan majlis", "recap", "highlight", "video projek", "SkillVideoMarvis acara".
---

# SkillVideoMarvis - Acara dan kursus

Enjin: `projek/projek.json` dan `npm run siap`. Ikut aliran kerja penuh dalam `skill-video-marvis/SKILL.md`; fail ini hanya menambah perkara khusus acara.

## Susunan 60 saat

| Masa | Isi |
|---|---|
| 0-3 s | Angka atau soalan sebenar: "Enam hari. Satu soalan." |
| 3-15 s | Siapa, di mana, bila |
| 15-38 s | Tiga detik utama, satu gambar setiap satu |
| 38-50 s | Apa yang berubah selepas acara |
| 50-60 s | Terima kasih atau satu ajakan |

## Ketepatan

- Nama, gelaran dan jawatan daripada senarai rasmi atau tanda nama. Pengguna sahkan ejaan sebelum render.
- Sebut Kumpulan A, tunjuk Kumpulan A. Semak setiap ayat dengan gambarnya.
- Foto kumpulan guna `"bingkai": true` supaya tiada orang terpotong.
- Logo asal tanpa diubah warna atau nisbah.
- Skrin, dokumen dan slaid sulit tidak masuk, walaupun kabur di latar.

## Dua versi

Serah versi suara dengan sari kata, dan versi muzik sahaja tanpa sari kata tetapi dengan tajuk besar. Versi kedua sesuai untuk skrin dewan.
