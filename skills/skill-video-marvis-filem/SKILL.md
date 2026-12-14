---
name: skill-video-marvis-filem
description: Jadikan rakaman asal (perjalanan, ride, percutian, hari keluarga, acara) sebuah filem pendek 1-3 minit gaya sinematik dengan jalan cerita, suara asal, narator Melayu, skor epik asal, kad tempat, kredit dan adegan selepas kredit, dalam 16:9 dan 9:16. Guna bila pengguna sebut "filem", "movie", "cinematic", "macam filem", "trailer", "dokumentari ride", "SkillVideoMarvis filem".
---

# SkillVideoMarvis - Filem

Rakaman asal menjadi filem, bukan montaj. Beza utamanya: ada watak, masalah kecil, puncak dan penutup yang orang ingat.

Enjin: `filem/filem.py` dalam repo SkillVideoMarvis, dipandu `projek-filem/filem.json`. Skema penuh: `rujukan/filem-json.md`.

## Mula

```bash
pip install -r filem/requirements.txt
python filem/filem.py demo
python filem/filem.py siap
```

Kunci ElevenLabs hanya perlu untuk suara narator. Pengguna isi sendiri dalam `.env`.

## Aliran kerja

1. **Dengar semua rakaman dahulu.** Transkripkan. Ayat spontan (gelak, usik kawan, laungan) ialah bahan terbaik. Catat fail, saat mula, saat tamat.
2. **Kumpul fakta.** Tarikh, masa, tempat dan nama daripada metadata, papan tanda, kapsyen atau dialog. Jangan teka nama daripada wajah.
3. **Susun lima babak** (jadual di bawah). Setiap orang yang ikut mesti ada sekurang-kurangnya satu detik sendiri.
4. **Tulis narator akhir sekali.** Narator hanya menyambung apa yang dialog belum beritahu. Baca `rujukan/cerita.md`.
5. **Isi `filem.json`**, jalankan `suara`, kemudian `semak`. Enjin menolak suara bertindih, teks bertindih dan klip yang habis awal.
6. **`uji`**: lihat semua helaian bingkai untuk 16:9 dan 9:16 sebelum render penuh.
7. **`siap`**, kemudian transkripkan fail akhir dan bandingkan dengan skrip. Semak -14 LUFS, tempoh, bingkai awal, tengah dan akhir.

## Lima babak (filem 2 minit)

| Masa | Babak | Skor | Isi |
|---|---|---|---|
| 0-12 s | Prolog | `prolog` | Skrin hitam, nama studio, satu syot dekat, narator buka cerita |
| 12-48 s | Watak | `bina` | Suara asal memperkenalkan rancangan dan orang. Kad tajuk masuk tepat pada pukulan muzik |
| 48-66 s | Puncak | `epik` | Syot paling bertenaga, hampir tanpa suara |
| 66-92 s | Nafas | `tenang` | Singgah, makan, pantai, foto. Cerita tempat dan detik lucu |
| 92-116 s | Klimaks | `klimaks` | Semua orang bersama, narator beri makna |
| 116-138 s | Kredit | `kredit`, `tamat` | Kredit, adegan selepas kredit, baris terakhir |

## Rupa

- 16:9 guna jalur hitam 2.39:1 dengan sari kata dalam jalur bawah. 9:16 penuh skrin.
- Gred: bayang sejuk, serlahan hangat, vignet dan bijian halus. Jangan ubah muka, badan atau aksi orang.
- Fon Barlow Condensed. Satu warna aksen. Sari kata putih untuk dialog asal, kuning lembut untuk narator.
- Peralihan ikut muzik: potong terus pada pukulan, larut hanya apabila masa atau tempat berubah.
- `hentak` (zum kecil dan kilat) paling banyak satu setiap 8 saat.

## Bunyi

- Suara asal dibersihkan dan disamakan arasnya. Muzik turun 13 dB semasa orang bercakap.
- Bunyi tempat kejadian sentiasa ada di bawah muzik supaya rakaman terasa hidup.
- Skor dijana oleh `filem/skor.py` tanpa sampel orang lain. Boleh ganti dengan `muzik` jika pengguna ada lesen.

## Had

- Guna muka, suara dan nama orang lain dengan izin mereka. Kanak-kanak: tanya penjaga sebelum terbit.
- Jangan paparkan bacaan laju, alamat rumah atau No. KP dalam versi awam tanpa keputusan pengguna.
- Narator AI dinyatakan dalam kredit dan dilabel di platform.
- Simpan versi lama; versi baharu guna nama fail baharu.
