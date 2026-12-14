# Skema filem.json

Semua masa dalam saat dari awal filem. Semua fail relatif kepada `projek-filem/`.

| Medan | Isi |
|---|---|
| `tempoh`, `fps` | Panjang filem; 25 lalai, 24 jika rakaman 23.976 |
| `gaya` | `gred`, `bijian`, `vignet` (true/false), `nisbah` (2.39; 0 = tiada jalur), `aksen` `#rrggbb` |
| `syot[]` | `a` mula; tamat pada syot seterusnya. `klip` + `mula`, atau `foto` (satu nama atau 2-3 nama), atau kosong = skrin hitam |
| | `x`, `y` titik fokus 0-1; `zum` `[mula, akhir]`; `laju`; `malap` 0-1 untuk latar kredit |
| | `masuk`: `potong` (lalai), `larut`, `naik` |
| | `tegak`: `penuh` paksa penuh skrin dalam 9:16; `kad` papar klip menegak di tengah dalam 16:9 |
| | `bunyi`: aras bunyi asal dalam dB (lalai -26), `null` = senyap |
| `hentak[]` | Masa zum dan kilat kecil |
| `teks[]` | `a`, `b`, `jenis`, `baris` |
| | `pembuka` [kecil, besar]; `tajuk` 1-3 baris; `tempat` [nama, masa], `letak: "kanan"` pilihan; `fakta` [satu baris]; `kredit` [[peranan, nama], ...] |
| `dialog[]` | `a` masa dalam filem; `klip`, `mula`, `tamat` dalam rakaman; `teks`, atau `sarikata` `[{a, b, teks}]` untuk masa tepat |
| `narator[]` | `a`, `teks` |
| `skor[]` | `a`, `b`, `mood`: `prolog`, `bina`, `epik`, `tenang`, `klimaks`, `kredit`, `tamat` |
| `muzik` | `fail`, `mula`. Menggantikan `skor` |
| `muzik_turun` | dB muzik turun semasa suara (13) |
| `muzik_senyap` | `[[a, b]]`: biar bunyi asal sahaja, contoh pulas enjin |

Rakaman HDR telefon ditukar kepada SDR secara automatik. Klip 360 mesti dieksport kepada video biasa dahulu.
