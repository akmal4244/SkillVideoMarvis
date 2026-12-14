---
name: skill-video-marvis
description: Hasilkan video menegak 9:16 (TikTok, Reels, Shorts) dari skrip hingga fail siap, dengan suara ElevenLabs, sari kata ikut perkataan, motion 3D three.js, muzik dan draf CapCut. Guna bila pengguna minta buat, sunting atau baiki video pendek, video acara, video kursus, video produk, iklan, POV, atau sebut CapCut, Canva, Gemini, Google Flow, ChatGPT, Sora, ElevenLabs, "buat video", "edit video", "make a short video".
---

# SkillVideoMarvis

Satu aliran kerja untuk video pendek. Enjin dalam repo ini melukis setiap bingkai daripada `projek/projek.json`. Alat lain (CapCut, Canva, Gemini, ChatGPT, ElevenLabs) masuk pada peringkat yang sesuai sahaja.

Semua kunci dan log masuk milik pengguna. Jika satu kunci tiada, beritahu nama pemboleh ubah yang perlu diisi dalam `.env`, kemudian teruskan bahagian yang boleh dibuat tanpanya. Jangan minta kunci ditampal dalam sembang, jangan cetak kunci, jangan commit `.env`.

## Skill khusus

Pilih skill khusus jika video itu jenis berikut, kemudian kembali ke fail ini untuk standard asas:
- Filem sinematik daripada rakaman asal: `skill-video-marvis-filem`
- Review produk atau affiliate: `skill-video-marvis-affiliate`
- POV tanpa suara latar: `skill-video-marvis-pov`
- Episod, vlog, Q&A: `skill-video-marvis-episod`
- Acara, kursus, majlis: `skill-video-marvis-acara`

## Mula

1. Jalankan `npm run semak`. Baiki perkara bertanda TIADA.
2. Jika `projek/` kosong, `npm run demo` menyediakan projek contoh 15 saat yang boleh dirender tanpa kunci.

## Aliran kerja

Buat ikut turutan. Jangan render penuh sebelum langkah 6 lulus.

### 1. Kumpul fakta
Tulis nama, tarikh, tempat, jawatan dan angka yang sah, bersama sumbernya. Fakta tanpa sumber tidak masuk skrip. Nama orang diambil daripada pengguna, kapsyen atau tanda nama, bukan tekaan daripada wajah.

### 2. Pilih cerita
Satu video, satu idea. Susunan: cangkuk (0-3 s), cerita, bukti, pengajaran, ajakan. Cangkuk ialah soalan atau angka yang benar, bukan janji kosong.

### 3. Tulis skrip
Had 130 patah perkataan bagi 60 saat bahasa Melayu. Ayat pendek, satu fakta satu ayat. Suara tamat sekurang-kurangnya 2 saat sebelum video habis. Butiran: `rujukan/skrip.md`.

### 4. Sediakan bahan
Letak foto, klip dan muzik dalam `projek/`. Potret menegak untuk `foto` penuh skrin; foto mendatar guna `"bingkai": true` supaya tiada orang terpotong. Jika bahan tidak cukup, jana latar atau objek dengan Gemini/Flow atau ChatGPT. Butiran: `rujukan/alat.md`.

### 5. Suara dan susunan
`npm run suara` menjana suara dan masa setiap perkataan. Ambil masa mula babak daripada output itu, kemudian isi `syot`, `tajuk`, `nama`, `tiga_d`. Skema: `rujukan/projek-json.md`.

### 6. Uji bingkai
`npm run bina` lalu `npm run uji`. Lihat setiap gambar dalam `projek/uji/`. Baiki jika:
- tajuk menutup muka
- teks terkeluar atau bertindih
- sari kata tidak sama dengan suara
- gambar tidak sepadan dengan ayat (contoh: sebut Kumpulan A, tunjuk Kumpulan B)

### 7. Render dan adun
`npm run siap`. Hasil: `projek/siap.mp4` dan lapisan berasingan dalam `projek/lapisan/`.

### 8. Semak fail akhir
Sahkan tempoh, 1080x1920, 30 fps, ada audio, dan kira-kira -14 LUFS. Tonton awal, tengah dan akhir. Laporkan apa yang diuji dan apa yang belum.

### 9. Draf CapCut (pilihan)
Jika pengguna mahu menyunting lagi, bina draf CapCut daripada `projek/lapisan/`. Butiran: `rujukan/capcut.md`.

## Standard rupa

- 1080x1920, 30 fps. Teks penting dalam kawasan x 72-950, y 170-1580, supaya butang aplikasi tidak menutupnya.
- Satu warna aksen di atas latar gelap. Tajuk dua baris paling banyak, 112 px, dan kekal sekurang-kurangnya 1.2 saat.
- Tukar babak setiap 2-4 saat pada permulaan ayat atau rentak muzik.
- Motion 3D menerangkan sesuatu: terowong foto untuk "banyak peristiwa", glob untuk "rangkaian/AI", bot untuk imbasan objek.
- Muzik rendah semasa suara, naik semasa jeda.

## Had yang mesti dipatuhi

- Guna suara klon hanya jika pengguna pemilik suara atau ada izin bertulis.
- Jangan cipta muka, aksi atau kata-kata orang sebenar dengan AI. Foto orang sebenar hanya disusun, dipotong dan diwarnakan.
- Muzik: hanya daripada sumber yang membenarkan kegunaan itu. Simpan nama lagu, artis dan jenis lesen.
- Jangan paparkan No. KP, telefon, alamat, plat kenderaan atau skrin berisi data peribadi.
- Jangan muat naik atau terbitkan video kecuali pengguna minta dengan jelas.
