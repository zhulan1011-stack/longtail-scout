# Audit Enterprise — LongTail Scout (11 Des 2026)

Pertanyaan sumo: "apakah sudah sempurna dan sudah profesional/enterprise?"
**Jawaban jujur: belum sempurna, belum enterprise.** Ini prototype hackathon
yang kuat di inti (agent grounded, terverifikasi live, jujur soal data
hilang) tapi masih kelas "CLI Python satu file + dashboard HTML statis".
Pemenang top-3 track semacam ini biasanya membawa produk yang bisa dibuka
juri dalam 10 detik (hosted demo), branding, dan packaging rapi. Kita
belum punya itu. Skor keseluruhan: **5,5/10** — fondasi benar, permukaan
belum.

## Scorecard per dimensi

| Dimensi | Skor | Bukti |
|---|---|---|
| 1. Kepatuhan spec | 6/10 | Lihat tabel di bawah: 5 terpenuhi, 3 sebagian, 2 belum (repo publik, video, screenshot) |
| 2. Kualitas produk | 7/10 | Live benar (SOL 10, JUP 22, BONK 29, USDC 32); tapi harga BONK tampil **$0.0000**, mint invalid = traceback mentah, nol test otomatis |
| 3. Kualitas kode | 6/10 | 605 baris satu file, typing bagus (21/23 fungsi beranotasi), stdlib-only; tanpa test, tanpa LICENSE, tanpa CI, tanpa lint config |
| 4. UX/dashboard | 4/10 | HTML statis 8,6 KB, CSS inline ~15 baris, tanpa logo/branding/grafik/interaksi; jauh dari bar Stake/BC.Game |
| 5. Docs/packaging | 7/10 | README kuat (endpoint table, honesty rules, live results); belum ada screenshot/GIF, belum ada badge/demo link |
| 6. Posisi kompetitif | 4/10 | Tanpa hosted demo, landing page, branding, social proof; diferensiasi grounded-memo nyata tapi tidak terlihat dalam 10 detik pertama |

## 1. Kepatuhan spec (listing Long Tail, AI Agents track)

| Syarat | Status | Bukti |
|---|---|---|
| Produk bekerja, bukan mockup | ✅ | demo jalan (exit 0, 127 baris), live 6 endpoint terverifikasi 11 Des |
| CoinGecko API inti | ✅ | satu-satunya sumber data; 6 endpoint, sitasi per angka |
| Integrasi Solana bermakna | ✅ | network=solana, cek mint/freeze authority, SPL holders, pool reserves, wallet |
| Repo GitHub publik | ❌ | git lokal, **0 commit**, belum di-push (jadwal 13 Des, izin sumo) |
| Video demo ≤3 menit | ❌ | skrip siap di docs/SUBMISSION.md, belum direkam (jadwal 14 Des) |
| README + .env.example | ✅ | keduanya ada; .env.example tanpa key asli |
| Bagian "How CoinGecko API is used" + "How Solana is used" | ✅ | ada di README dengan tabel endpoint |
| 2–4 screenshot/GIF | ❌ | belum ada satu pun file gambar di repo |
| Atribusi data CoinGecko | ✅ | memo, dashboard, README |
| Link live app/demo | ⚠️ | hanya HTML statis lokal; spec membolehkan link repo bila tanpa UI, tapi kita PUNYA UI statis yang tidak ter-host |
| Tanpa commit API key | ✅ | `.env` ter-ignore (git check-ignore terverifikasi), grep pola key di tree bersih, salinan fresh tanpa .env |
| Proyek baru sejak 1 Des | ✅ | dibangun 11 Des, kode fresh |
| Submit dari akun sumo | ⏳ | profil + key selesai 11 Des; submit 15 Des oleh sumo |

## 2. Kualitas produk — temuan terukur

Kuat:
- Skor live masuk akal dan ter-itemisasi; bug authority "yes"/"no" sudah
  ditemukan+diperbaiki saat uji live (SOL 70 AVOID → 10 RESEARCH).
- Degradasi jujur: info/holders/comparables gagal → UNKNOWN + poin
  ketidakpastian + "Could not verify", bukan angka karangan.
- Deterministik pada fixtures (skor sama dua run); demo 0 vs 100 bersih.
- Retry 429/network dengan backoff; trending di-cache per proses.

Lemah (semua terverifikasi saat audit):
- **Harga mikro tampil $0.0000** — `usd()` membulatkan < $1 ke 4 desimal;
  BONK live contohnya. Angka paling dasar di memo terlihat rusak oleh juri.
- **Mint invalid / API 404 = traceback Python mentah** ke terminal
  (token_market tidak di-catch di build_memo; main tidak menangkap
  RuntimeError). Enterprise = pesan error manusiawi + exit code bersih.
- **Nol test otomatis.** Tidak ada tests/, tidak ada CI. Setiap perubahan
  parser berisiko regresi diam-diam (bug authority kemarin buktinya).
- Skor risiko adalah heuristik buatan sendiri tanpa kalibrasi/backtest —
  jujur di memo, tapi juri teknis akan menanyakannya; belum ada dokumen
  metodologi/batasan selain caveat comparables.
- Scan: pool kosong → output kosong tanpa penjelasan; wallet >20 holding
  dipotong (dinyatakan, ok).
- `authority_live(None)` mengembalikan False (revoked) — bila API
  menghilangkan field, kita menyatakan PASS padahal tidak tahu. Harusnya
  UNKNOWN. Ini celah kejujuran kecil tapi nyata.

## 3. Kualitas kode

- Struktur: satu file 605 baris (client+checks+comparables+render+CLI) +
  dashboard 75 baris. Terbaca, docstring bagus, dataclass rapi — tapi
  enterprise memisah modul (client/checks/render) dan punya test.
- Typing: 21/23 fungsi beranotasi return; `from __future__ import
  annotations`; tidak ada mypy/lint config untuk menegakkannya.
- Dependensi: nol (stdlib) — nilai plus reproduksibilitas: salinan fresh
  → `python3 src/agent.py demo` langsung jalan, 1 langkah, tanpa install.
- Hygiene: .env mode 600 + ter-ignore + tidak ada key di tree ✅.
  Tapi: tidak ada LICENSE (repo publik tanpa lisensi = juri/forker ragu),
  tidak ada .github/CI, __pycache__ ada di tree kerja (ter-ignore).
- Dead code kecil: `latencies` dikumpulkan tapi tidak pernah ditampilkan.

## 4. UX/dashboard

Dinilai dari source (VM ini tidak punya renderer screenshot — keterbatasan
audit, dinyatakan apa adanya): satu halaman HTML statis hasil generate,
CSS inline ±15 baris, font system-ui, kartu grid, skor besar berwarna,
tabel fakta+checks. Fungsional dan bersih, tapi:
- Tanpa branding/logo/identitas visual; judul teks polos.
- Tanpa interaksi: tidak bisa paste mint dan dapat memo (harus CLI dulu,
  lalu generate ulang). Juri tidak akan menjalankan CLI untuk merasakan
  produk — mereka membuka link.
- Tanpa grafik (band comparables, distribusi holder, gauge risiko semua
  teks/tabel), tanpa ikon token, tanpa sparkline harga.
- Mobile: grid auto-fit + viewport meta ada, tapi tabel fakta dengan
  sitasi endpoint panjang akan sempit; belum pernah diuji visual.
- Dibanding bar sumo (Stake/BC.Game/Pragmatic): ini level "laporan
  internal rapi", bukan produk consumer. Untuk track AI Agents ini tidak
  fatal — kriteria juri menekankan usefulness+grounded+execution — tapi
  "design & demo" adalah kriteria resmi dan di situlah kita kalah poin.

## 5. Docs/packaging

README di atas rata-rata hackathon: run instructions judge-first, tabel
endpoint, hasil live bertanggal, honesty rules, layout. SUBMISSION.md
siap pakai (teks, skrip video per segmen, draft post X, checklist).
Kurang: screenshot/GIF (syarat spec!), badge, GIF demo, logo, link demo
ter-host, bagian metodologi skor, FAQ/batasan.

## 6. Posisi kompetitif

Top-3 tipikal track AI Agents membawa: (a) hosted demo yang bisa diklik
juri tanpa setup, (b) landing/branding sederhana tapi niat, (c) video
polished dengan narasi, (d) repo rapi berlisensi + screenshot, (e) post X
progres dengan engagement, (f) kadang multi-modal (Telegram bot / MCP
server / Agent Skill — listing secara eksplisit menganjurkan MCP/Skill).
Kita unggul di: grounded-by-construction (sitasi per angka), comparables
terkalibrasi, kejujuran UNKNOWN, jalan tanpa key. Kita kalah di semua
permukaan presentasi. Peluang top-3 tetap jujur 3–8%; perbaikan di bawah
menggeser ke ujung atas rentang itu, bukan menjamin.

## Gap terurut dampak ke penjurian

1. **Tidak ada demo yang bisa diklik** (hosted/interaktif) — dampak terbesar.
2. **Repo belum publik + tanpa screenshot** — syarat spec, risiko diskualifikasi administratif bila terlambat.
3. **Video belum ada** — kriteria resmi "design & demo 3 menit".
4. **Bug tampilan $0.0000 + traceback mentah** — kesan pertama juri teknis.
5. **Nol test otomatis** — execution criterion; regresi parser tak terdeteksi.
6. **Branding nol** (logo, nama visual, landing) — design criterion.
7. **Metodologi skor tidak terdokumentasi** — pertanyaan juri yang pasti datang.
8. LICENSE/CI/lint absen — sinyal profesionalisme repo.

## Rencana perbaikan 12–14 Des

Muse bisa sendiri (tanpa sumo):
- 12 Des (±2–3 jam): fix `usd()` harga mikro (significant digits),
  error handling manusiawi (mint invalid/API down → pesan + exit 1),
  `authority_live(None)` → UNKNOWN, output scan kosong yang menjelaskan.
- 12 Des (±2 jam): test suite stdlib `unittest` dari fixtures (parser
  authority, usd, skor demo 0/100, degradasi UNKNOWN, comparables) +
  GitHub Actions CI menjalankan test+demo. LICENSE MIT.
- 12–13 Des (±3–4 jam): dashboard interaktif statis — halaman tunggal
  dengan input mint yang memanggil CoinGecko dari browser memakai key
  milik pengunjung sendiri (input key lokal, tidak disimpan/dikirim ke
  server kita), gauge risiko, band comparables visual, branding
  LongTail Scout (logo SVG sederhana, tipografi, warna konsisten),
  responsif mobile. Host gratis (GitHub Pages dari repo yang sama).
- 13 Des (±1 jam): screenshot/GIF dari dashboard + terminal untuk README
  (2–4 sesuai spec), badge CI, bagian metodologi+batasan skor di README.
- 13 Des: siapkan repo publik (commit rapi, verifikasi .env absen) —
  push menunggu izin sumo.

Butuh sumo:
- 13 Des: izin push repo publik ke GitHub-nya (zhulan1011-stack).
- 14 Des: rekam video ≤3 menit sesuai skrip (Muse pandu; atau
  screen-record + caption tanpa wajah).
- 14–15 Des: posting X progres + submission; wallet payout Solana;
  submit final dari akunnya (target 15 Des 18:00 WIB).

Estimasi total kerja Muse: ±8–10 jam tersebar 12–13 Des. Sesudah itu
skor realistis: spec 9, produk 8,5, kode 8, UX 7, docs 9, kompetitif 6,5
→ keseluruhan ±7,5–8/10. "Sempurna/enterprise" penuh (produk hosted
dengan backend, akun user, monitoring) tidak tercapai dalam jendela ini
dan tidak dituntut spec — yang dituntut adalah demo meyakinkan yang jalan
dari README, dan itu bisa kita capai.
