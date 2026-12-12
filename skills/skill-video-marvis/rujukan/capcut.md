# CapCut Desktop

CapCut tiada API rasmi untuk menyunting draf. Skill ini menggunakan pelayan MCP komuniti yang membaca dan menulis fail draf pada komputer pengguna: [JmsLdrn/capcut-mcp](https://github.com/JmsLdrn/capcut-mcp) (MIT). Baca kodnya sebelum memasang.

## Pasang

```bash
git clone https://github.com/JmsLdrn/capcut-mcp
cd capcut-mcp && npm install
claude mcp add capcut --scope user -- node "/LALUAN/PENUH/capcut-mcp/src/server.js"
```

Mulakan semula Claude Code. Alat muncul sebagai `mcp__capcut__*`.

Jika pelayan gagal pada zod 4, tukar `z.record(z.any())` kepada `z.record(z.string(), z.any())` dalam `src/server.js`.

## Bina draf daripada lapisan

1. Minta pengguna simpan kerja dan tutup CapCut. Jangan tutup paksa.
2. `capcut_list_drafts`, pilih satu draf asas, kemudian `capcut_clone_draft` dengan `empty: true`. Jangan sekali-kali ubah draf asal.
3. Tetapkan kanvas 1080x1920 melalui `capcut_raw_patch`: `{"canvas_config":{"width":1080,"height":1920,"ratio":"9:16"}}`.
4. `capcut_add_video` untuk `lapisan/gambar.mp4`; `capcut_add_track` jenis audio, kemudian `capcut_add_audio` untuk suara, muzik dan kesan.
5. `capcut_validate`, kemudian `capcut_save`.
6. Buka draf dalam CapCut dan semak sebelum mengaku siap.

Eksport dibuat dalam aplikasi CapCut. Format draf boleh berubah selepas CapCut dikemas kini, jadi simpan salinan.
