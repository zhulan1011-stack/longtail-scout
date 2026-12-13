# Long Tail (CoinGecko × Superteam) — spec, desain, timeline

Sumber resmi (dibaca 11 Des 2026):
- Listing AI Agents: https://superteam.fun/earn/listing/long-tail-ai-agents-with-coingecko-data/
- Halaman hackathon: https://superteam.fun/earn/hackathon/long-tail
- Form klaim API key Analyst: https://tally.so/r/4arjxO
- Negara excluded CoinGecko: https://support.coingecko.com/hc/en-us/articles/51759637961881-Excluded-Countries-List
- Builder Kit: https://faint-thicket-5vqq.here.now/KIT.md

## Spec ringkas
- 5 track, 5 pemenang/track, 25 pemenang: AI Agents, Analytics/Data/Media,
  Consumer Apps, Trading & Financial Markets, Seeker Mobile Apps (Android native).
- Hadiah per track (4 track non-Seeker): 1st $3.000 USDC + Lite plan 1 thn
  ($5.988), 2nd $2.000 + Lite, 3rd $1.250 + Lite, 4th/5th Analyst plan 1 thn
  ($1.548, BUKAN uang). Total $31.250 USDC + plan $90.432 + 8 Seeker phone.
- Build window 1–15 Des; submit tutup 15 Des 23:59 UTC (= 16 Des 06:59 WIB);
  hasil 22 Des. Klaim key Analyst gratis (500k calls, 500 RPM, s.d. 31 Des)
  lewat form Tally SEBELUM 12 Des 23:59 UTC (= 13 Des 06:59 WIB).
- Wajib: produk bekerja (bukan slide/mockup), CoinGecko API inti, integrasi
  Solana bermakna, repo GitHub publik, video demo ≤3 menit (YouTube/Loom/X),
  README + .env.example + bagian "How CoinGecko API is used" + "How Solana
  is used" + 2–4 screenshot/GIF, atribusi data CoinGecko, link live app/demo
  (tanpa UI: link repo). Satu proyek satu track.
- Proyek lama hanya boleh bila ada fitur baru terpisah dibangun sejak 1 Des
  dan dijelaskan di README → entry kita proyek BARU (mulai 11 Des), aman.
- Dilarang: commit API key, hasil fabrikasi, reskin template/Builder Kit.
- Eligible: individu/tim worldwide; Indonesia TIDAK ada di daftar excluded
  CoinGecko. AI coding tools justru dianjurkan listing (MCP server, Agent
  Skill, SDK) — tapi submit dari akun Superteam sumo sendiri (human-only
  secara praktik; jangan submit pakai akun agent).
- Kriteria juri: usefulness, CoinGecko data at work, execution (jalan dari
  README), Solana integration, design & demo 3 menit. Lensa track AI Agents:
  bertindak andal sendiri + jawaban grounded in data.

## Desain entry: LongTail Scout (track AI Agents)
Kenapa track ini: ide resmi #1 listing = token due-diligence agent dan #4 =
new-pool scout; keduanya persis kekuatan Token Launch Radar kita
(calibrated comparables, confidence/risk grading transparan, memo grounded).
Track Analytics akan menabrak dashboard generik; Trading menuntut eksekusi/
backtest; Consumer/Seeker butuh app mobile. AI Agents = fit tertinggi +
diferensiasi terkuat.

Produk: agent due-diligence token Solana. Input mint → memo verdict
(AVOID/WATCH/RESEARCH) + skor risiko ter-itemisasi (mint/freeze authority,
likuiditas vs FDV, volume/liquidity churn, GT Score, konsentrasi top-10
holder) + band FDV implied dari comparables trending peers (median, p25–p75)
+ setiap angka sitasi endpoint+field + daftar "could not verify".
Mode otonom `scan` menyaring new pools; mode `wallet` cek eksposur read-only.
Diferensiasi vs DD agent generik: (1) grounded-by-construction — tidak ada
angka tanpa sumber, data hilang = UNKNOWN + poin ketidakpastian; (2)
comparables terkalibrasi dari pasar sendiri, bukan multiple karangan;
(3) skor bisa dijumlah ulang manual; (4) jalan tanpa key (demo sample
berlabel) dan dengan Demo key gratis maupun Analyst key.

Catatan reuse Radar: konsep/metode dipakai ulang, kode ditulis fresh hari ini
(proyek baru sejak 1 Des, sesuai aturan). Aset Radar lama tidak dicopy.

## Timeline ke 15 Des
- 11 Des (hari ini): sumo buat akun Superteam + klaim key (lihat ACTION-SUMO.md).
  Prototype v1 selesai + demo output terukur.
- 12 Des: key tiba via email → uji live 5–10 mint nyata, perbaiki field
  mapping bila respons asli beda; tambah watch/brief harian + screenshot.
- 13 Des: repo publik GitHub (akun sumo), dashboard dipoles, draft video.
- 14 Des: rekam video ≤3 menit, README final + screenshot, dry-run submit.
- 15 Des: submit sebelum 23:59 UTC (target internal 15 Des 18:00 WIB).
- 22 Des: hasil. Bila menang 1–3: USDC via Superteam Earn ke wallet Solana
  sumo; plan prize diaktivasi via email akun CoinGecko ≤14 hari.
