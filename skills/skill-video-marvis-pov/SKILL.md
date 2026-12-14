---
name: skill-video-marvis-pov
description: Hasilkan video POV menegak yang licin (motosikal, kereta, kerja, memasak, berjalan) dengan bunyi asal, cangkuk "POV:", teks ringkas dan tanpa suara latar. Guna bila pengguna sebut "POV", "first person", "Osmo 360", "Insta360", "GoPro", "bunyi ekzos", "onboard", "SkillVideoMarvis POV".
---

# SkillVideoMarvis - POV

Penonton duduk di tempat pengguna. Tiada narator. Bunyi sebenar ialah bintangnya.

Enjin: `filem/filem.py` dengan tetapan POV di bawah, kemudian `python filem/filem.py siap T`. Contoh penuh: `contoh/pov.json`. Skema: `skill-video-marvis-filem/rujukan/filem-json.md`.

```json
"fps": 24,
"gaya": { "gred": true, "bijian": false, "vignet": false, "nisbah": 0 }
```

## Susunan 15-35 saat

1. **0-2 s: detik terbaik dahulu.** Bunyi enjin, pintu tertutup, minyak panas. Muzik senyap (`muzik_senyap`).
2. **0-3 s: satu cangkuk.** "POV: pagi Ahad, jalan kosong." Guna teks jenis `pembuka` atau `fakta`.
3. **Tengah: 4-7 syot,** setiap satu 2.5-5 saat, bergerak ke hadapan. Label pendek hanya apabila ia menambah maklumat.
4. **Akhir: kembali ke syot pertama** supaya video boleh diulang, atau kad nama ringkas.

## Licin

- Kekalkan kadar bingkai asal. Rakaman 23.976 atau 24 fps dirender pada 24, bukan 30. 30 fps menduplikasi satu daripada lima bingkai dan nampak tersangkut.
- Semak dengan `ffmpeg -i siap_9x16.mp4 -vf mpdecimate -f null -`: bilangan bingkai dibuang sepatutnya hampir sifar.
- Gunakan `zum` paling tinggi 1.04. Jangan tambah goncangan.

## Kamera 360

- Eksport kepada video biasa 9:16 dahulu. Ufuk rata, medan pandang 75-95 darjah.
- Tangan, stereng atau meter di satu pertiga bawah; jalan atau kerja di tengah.
- Semak setiap lensa untuk kotoran, tiang kamera dan wajah yang tidak sepatutnya ada.

## Dedahan

Langit mesti ada butiran. Turunkan serlahan dahulu, jangan naikkan kecerahan. Ukur YAVG dengan `signalstats`; siang biasanya 108-135.

## Had

- Jangan galakkan pemanduan bahaya. Bacaan laju tinggi dan lokasi rumah tidak masuk versi awam tanpa keputusan pengguna.
- Wajah orang lain, kanak-kanak dan plat kenderaan orang awam disemak satu demi satu.
- Muzik: sumber berlesen sahaja, atau `skor` enjin.
