# Skema projek.json

Semua masa dalam saat dari awal video. Semua laluan fail relatif kepada folder `projek/`.

| Medan | Isi |
|---|---|
| `namaProjek`, `tempoh` | Teks, saat (lalai 60) |
| `warna` | `latar`, `aksen`, `aksen2`, `atasAksen`, semuanya `#rrggbb` |
| `suara[]` | `mula`, `teks` |
| `muzik` | `fail`, `mula` (saat ke berapa dalam lagu) |
| `kesanBunyi` | `false` untuk matikan bunyi peralihan |
| `syot[]` | `a`, pilihan `b`; `foto` atau `klip` + `mulaKlip`; tanpa kedua-duanya = latar gelap untuk 3D |
| | `x`, `y` titik fokus 0-1 (0,0 = kiri atas); `zum` `[mula, akhir]`; `bingkai: true` untuk foto mendatar |
| | `peralihan`: `kiri`, `zum`, `atas`, `sapu` |
| `tiga_d[]` | `jenis`: `terowong`, `glob`, `bot`; `a`, `b`; pilihan `y`, `skala` |
| `terowong[]` | 8-16 foto untuk terowong 3D |
| `tajuk[]` | `a`, `b`, `baris` (1-2 baris), pilihan `kecil`, `letak`: `atas` (lalai), `tengah`, `bawah`. `*perkataan*` = warna aksen |
| `nama[]` | `a`, `b`, `nama`, `peranan`: papan nama orang |
| `tamat` | `a`, `tajuk`, `subtajuk`, `butang`, `logo` |

`npm run bina` menolak projek jika fail tiada, tajuk bertindih, atau tajuk kurang 1.1 saat.
