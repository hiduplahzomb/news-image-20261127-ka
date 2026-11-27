# The World in One Page — Friday 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/hiduplahzomb/news-image-20261127-ka/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/hiduplahzomb/news-image-20261127-ka/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

**news-image-20261127 · KA account @hiduplahzomb-2 · GitHub hiduplahzomb**

Satu halaman koran 1024×1024 berisi **37 berita** dari **10 wilayah** dan
**8 bidang**, semuanya terjadi atau pertama kali dilaporkan pada
**Jumat 27 November 2026 (UTC)**.

## Isi

- **3 lead:** KTT UE buntu soal anggaran & pinjaman €45 miliar untuk Ukraina;
  badai Thanksgiving AS (900.000+ pelanggan tanpa listrik); ledakan kilang
  Bangchak Bangkok (9 luka-luka).
- **10 kartu sekunder** bernomor 4–13, masing-masing dengan label angka besar,
  sumber, dan badge kepastian.
- **24 brief satu baris** — brief dari sumber tunggal ditandai `[REPORTED]`,
  klaim satu pihak ditandai `[CLAIM]` (lihat legenda HOW SURE).
- **Linimasa UTC** 6 stempel (00:04 → 18:00), **bar distribusi wilayah**,
  **peta dunia** dengan pin bernomor 1–13 yang sinkron dengan nomor kartu,
  kotak **DATE CHECK** (7 berita besar hari lain yang sengaja dibuang), dan
  legenda badge HOW SURE.
- **6 KPI:** 900,000+ · 77,000 · €45 BN · $94.71 · 42,666 · 13 + 13 —
  setiap angka muncul juga di kartu/brief dengan nilai yang sama persis.

## File

- `draw.py` — render `entry.png` dengan PIL/Pillow (deterministik, tanpa
  timestamp/random). Jalankan: `python3 draw.py`
- `main.py` — **stdlib only** (tanpa PIL): menyalin `entry.png` ke
  `$MAKEFUN_OUTPUT_DIR/entry.png` (atau `/output/entry.png`), lalu verifikasi
  byte-identik. Jalankan: `python3 main.py`
- `entry.png` — hasil render 1024×1024, ≤ 1 MiB
- `entry-300.png` — pratinjau downscale 300×300 untuk uji keterbacaan

## Catatan kurasi

- Berita #38 (T20 Australia vs Inggris) **dibuang**: sumber lemah
  (SportsCafe) dan klaimnya campur aduk soal aturan timed-out.
- Berita bersumber tunggal/lemah (#5 Hamas/Archynetys, #8 Gaza/Gaza Unlocked,
  #19 Kep. Solomon/Coffeebrew, #23 Argentina/The Insight International)
  **diturunkan ke brief 1 baris dan ditandai `[REPORTED]`**, tidak dijadikan
  lead/kartu. #24 Shin Bet/The Insight Int'l ditandai `[CLAIM]`. #10
  India–Tiongkok diatribusikan ke The Daily Jagran, #28 Presiden India ke
  PIB · TNIE, #29 kabinet India ke TNIE · Deccan Herald (sumber primer yang
  tercantum di file data).
- KPI Gaza 1.705 (sumber tunggal lemah) **diganti 42.666 pengungsi Tepi Barat
  (PBB, OFFICIAL)** — angka yang sama muncul di kartu 5.
- Stempel linimasa palsu 00:04/00:27 (jam repost agregator) **dihapus**; 3 stempel
  pertama kini peristiwa yang benar-benar dilaporkan 27 Nov (Qantas 00:10 UTC,
  Sandpapergate 00:19 UTC, KTT UE 01:41 UTC), 3 stempel berikutnya diberi label
  `SCHED:` (kabinet India, semifinal Asia Cup, FIBA). Stempel UTC pada ketiga
  lead **dihapus** (jamnya tidak terverifikasi); kartu 3 tetap menulis
  "Thu 26 Nov 15:00 local".
- Peta **digambar ulang**: basemap kini memuat Inggris, Indonesia, Jepang,
  Filipina, dan Selandia Baru; pin 5 pindah ke Tepi Barat, pin 6 ke Laut Utara,
  pin 10/11 ke London/Huntingdon, pin 13 ke Bogor; semua pin di dalam frame
  dengan padding, titik hitam yatim dihapus.
- Kartu 12 **diperbaiki**: $580.000, putusan 25 Nov. Kartu 4: rentang kasus
  2011–2019; Duterte **dihapus dari DATE CHECK** (diganti Guinea-Bissau 26 Nov).
- Badge **diterapkan konsisten**: CONFIRMED hanya untuk 2+ sumber kawat
  (kartu 4/6/7/8/9 turun ke REPORTED, kartu 11 OFFICIAL → CONFIRMED);
  OFFICIAL hanya bila sumbernya lembaga itu sendiri (ONS, pengadilan, PBB).
- **13 dari 24 brief diganti** dengan berita yang terverifikasi dilaporkan
  27 Nov 2026 (CPI Tokyo 2,9%, wawancara BBC Zelensky, hasil akhir pemilu NZ,
  pemilu lokal Taiwan, kabinet India, sidang Tata Trusts, dst.); brief yang
  peristiwanya 25–26 Nov (Hamas, tol Gaza, Solomon, Shin Bet, Kim, Argentina,
  Guinea-Bissau, Tamil Nadu, Nvidia, Microsoft, MiniMax, India–Tiongkok)
  dibuang. Bar wilayah dihitung ulang dari isi baru (total tetap 37/10).
- KPI 6 kini cocok dengan kartu 13: kartu 13 menyebut tambang Pongkor, Bogor.
- Berita #32 (paket kehutanan Kanada) hanya ditulis sebagai pengumuman
  terjadwal — isinya diembargo, tidak ditulis.
- Berita #3/#20/#21/#22/#25/#26/#27 peristiwanya 26 Nov (atau 23 Nov untuk
  #27) — tanggal peristiwa ditulis eksplisit di kartu/brief, bukan diklaim
  terjadi 27 Nov.

## Lisensi

MIT — lihat `LICENSE`.
