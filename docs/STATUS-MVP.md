# Status MVP vs PRD v0.1

Dokumen ini memetakan implementasi terhadap `PRD-Pilih-Prodi-UGM.md` dan mencatat gap yang perlu diputuskan sebelum rilis.

## Ringkasan

- 11 fitur PRD: 8 selesai, 3 sebagian.
- Must (F1–F8): semua memiliki implementasi; F1 butuh kredensial Google, F8 datanya masih ilustratif.
- Should (F9): selesai (riwayat tes + percobaan, riwayat rekomendasi, hapus akun).
- Could (F10–F11): F10 selesai; F11 tautan, belum gambar.
- Non-fungsional: mobile-first, aksesibilitas dasar, error handling, autosave, CI. Uptime/backup/load test belum.
- 18 tes API lulus; build Next.js lulus.

## Fitur

| ID | Fitur | Status | Bukti / catatan |
|---|---|---|---|
| F1 | Registrasi & login Google | Sebagian | `routers/auth.py` (OAuth code flow, state cookie, upsert user), login demo teruji. Belum diuji dengan client Google asli. |
| F2 | Profil & nilai akademik | Selesai | `PUT /api/profile`, form adaptif MIPA/IPS/Bahasa/SMK, validasi 0–100. |
| F3 | Tes minat RIASEC | Selesai | 36 butir, skor 6 dimensi, kode Holland, autosave, resume. |
| F4 | Tes kepribadian | Selesai | 20 butir Big Five, bobot 10%, bahasa positif. |
| F5 | Preferensi mata kuliah | Selesai | 20 klaster dari kurikulum, skala 1–5, contoh MK nyata. |
| F6 | Mesin rekomendasi + alasan | Selesai | `recommender.py`; bobot configurable; penjelasan per komponen; penanda kelayakan; data note. |
| F7 | Katalog prodi | Selesai | 55 prodi, filter fakultas/jenjang/rumpun/cari; MK per semester; tanpa login. |
| F8 | Jalur masuk & keketatan | Sebagian | Struktur SNBP/SNBT/MANDIRI + rasio otomatis; angka ilustratif (`is_illustrative=true`). |
| F9 | Riwayat hasil + hapus akun | Selesai | `GET /api/tests/history`, `GET /api/recommendations/history`, `DELETE /api/account`. |
| F10 | Bandingkan 2–3 prodi | Selesai | `/bandingkan`, localStorage, maksimal 3. |
| F11 | Bagikan hasil | Sebagian | Tautan publik `/hasil/berbagi/[token]`; nilai rapor disaring; belum generate gambar. |

## Kebutuhan non-fungsional

| Aspek | Target PRD | Status |
|---|---|---|
| Performa | katalog <2 dtk, rekomendasi <1 dtk | Katalog + rekomendasi lokal cepat; belum ada benchmark formal. |
| Ketersediaan ≥99% | — | Belum ada deployment produksi/monitoring. |
| Skala lonjakan | uji beban | Belum. |
| Mobile-first 360px | — | Layout responsif; uji perangkat nyata belum. |
| Aksesibilitas | kontras + keyboard | Fokus terlihat, label form, tombol bernama; belum audit WCAG. |
| Bahasa Indonesia | — | Ya. |
| Keamanan | HTTPS, OAuth, OWASP, rate limit, secrets | OAuth + cookie HttpOnly + admin key; rate limit/WAF belum. |
| Backup | harian + restore teruji | Belum; Postgres volume disediakan. |
| Observability | uptime, error tracking, log | Belum ada Sentry/uptime; log uvicorn standar. |

## Metrik

Event yang sudah tercatat server-side: `login`, `profile_completed`, `test_started`, `test_completed`, `recommendation_generated`, `recommendation_viewed`, `program_detail_viewed`, `feedback_submitted`.

Belum: dashboard funnel, retention, rating agregat, laporan akurasi data per prodi. Tabel `events` dan `data_reports` sudah tersedia sebagai sumber.

## Keputusan PRD yang sudah diambil di implementasi

1. **Katalog publik tanpa login** — ya, sesuai rekomendasi PRD (alasan SEO).
2. **Tes wajib login** — ya; consent + profil + tes berada dalam alur berlogin.
3. **Kelayakan ditandai, bukan disembunyikan** — ya, `eligible` + catatan di hasil.
4. **Persetujuan pengguna <18** — checkbox izin orang tua/wali; verifikasi formal belum.
5. **F10/F11** — F10 diimplementasikan; F11 versi tautan untuk menjaga scope.

## Gap yang masih terbuka (perlu keputusan atasan/legal)

1. **UU PDP & pengguna anak** — mekanisme izin wali belum tervalidasi legal; ini gate rilis.
2. **Merek/afiliasi UGM** — produk memakai nama “UGM” di judul PRD; perlu pendapat legal dan strategi nama/domain.
3. **Validitas instrumen** — butir tes perlu review psikolog/konselor dan uji coba.
4. **Data prodi** — 55 prodi seed vs seluruh S1 + D4; scraping dan kurasi belum dikerjakan.
5. **Distribusi** — belum ada rencana kanal akuisisi; SEO baru berdampak jangka menengah.
6. **Tim & kapasitas** — PRD belum mencantumkan komposisi tim; jadwal 4 minggu perlu dinilai ulang.

## Cara memverifikasi

```bash
cd backend && .venv/bin/pytest
cd backend && .venv/bin/python scripts/check_data.py
cd frontend && npm run build
```

Alur manual yang sudah diuji di browser: login demo → consent → profil → 3 tes → rekomendasi → detail prodi → bandingkan → riwayat → bagikan tautan → hapus akun.
