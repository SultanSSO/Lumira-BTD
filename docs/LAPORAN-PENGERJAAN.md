# Laporan Pengerjaan MVP Lumira

**Proyek:** Lumira — Platform Rekomendasi Program Studi UGM
**Acuan:** `PRD-Pilih-Prodi-UGM.md` v0.1 (9 Desember 2026)
**Lokasi:** `/home/sultannaufal/Sultan Ubuntu/magang/BTD/Proyek/Lumira`
**Tanggal laporan:** 9 Desember 2026
**Status:** MVP berjalan lokal, siap direview internal, **belum siap rilis publik**

---

## 1. Ringkasan eksekutif

Seluruh alur inti PRD sudah diimplementasikan dan diuji end-to-end: login → persetujuan → profil → tiga tes → rekomendasi → detail prodi → bandingkan → riwayat → bagikan → hapus akun.

| Ukuran | Angka |
|---|---|
| Fitur PRD | 11 (8 selesai, 3 sebagian) |
| Endpoint API | 32 |
| Halaman web | 14 rute |
| Baris kode backend | 2.796 (26 file Python) |
| Baris kode frontend | 3.203 (30 file TS/TSX/CSS) |
| Tes API otomatis | 18, semuanya lulus |
| Build produksi frontend | Lulus (14 rute) |
| Dataset seed | 55 prodi, 19 fakultas, 2.090 mata kuliah, 20 klaster, 165 baris penerimaan |

Yang membedakan MVP ini dari sekadar prototipe: rekomendasi bukan angka kosong — setiap hasil membawa alasan yang bisa dibaca, rincian empat komponen skor, penanda kelayakan jurusan, dan catatan kualitas data. Bobot bisa diubah lewat admin tanpa deploy ulang. Tautan berbagi menyaring nilai rapor. Ada 18 tes regresi yang mengunci perilaku tersebut.

Yang belum: data masih seed/ilustratif, butir tes belum divalidasi psikometrik, izin orang tua/wali belum terverifikasi, dan belum ada deployment produksi.

---

## 2. Yang sudah dikerjakan

### 2.1 Backend (FastAPI + SQLAlchemy)

**Struktur:** `backend/app/` — 26 file, 2.796 baris.

| Modul | Isi |
|---|---|
| `main.py` | Aplikasi FastAPI, lifespan, seed otomatis, CORS |
| `models.py` | 11 tabel: User, Profile, TestSession, Program, Cluster, Course, AdmissionStat, RecommendationRun, Feedback, DataReport, AppConfig, Event |
| `content.py` | 76 butir tes (36 RIASEC + 20 Big Five + 20 klaster) dan 20 definisi klaster topik |
| `seed_data.py` | 55 prodi dengan profil RIASEC, Big Five, mapel relevan, bobot klaster, jurusan, prospek karier; generator kurikulum 8 semester; generator data penerimaan |
| `scoring.py` | Skoring tes: normalisasi RIASEC, kode Holland 3 huruf, rata-rata Big Five, minat klaster |
| `recommender.py` | Mesin skor berbobot, kemiripan vektor, kelayakan jurusan, generator alasan berjenis |
| `auth.py` | JWT di cookie HttpOnly, dependency `current_user`/`optional_user`, ringkasan state pengguna |
| `analytics.py` | Pencatatan event server-side |
| `routers/` | 8 router: auth, profile, tests, programs, recommendations, account, feedback, admin |
| `scripts/check_data.py` | Validator dataset: kelengkapan RIASEC/Big Five, bobot klaster, jumlah MK, data penerimaan |
| `tests/test_api.py` | 18 tes integrasi |

**32 endpoint** yang tersedia:

```
POST   /api/auth/dev                       GET  /api/auth/me
GET    /api/auth/config                    POST /api/auth/consent
GET    /api/auth/google/login              GET  /api/auth/google/callback
POST   /api/auth/logout                    DELETE /api/account
GET,PUT /api/profile
GET    /api/tests/status                   GET  /api/tests/history
GET    /api/tests/{kind}                   PUT  /api/tests/{kind}/progress
POST   /api/tests/{kind}/submit
GET    /api/programs                       GET  /api/programs/facets
GET    /api/programs/{slug}
POST   /api/recommendations                GET  /api/recommendations/latest
GET    /api/recommendations/history        GET  /api/recommendations/{run_id}
POST   /api/recommendations/{run_id}/share GET  /api/share/{token}
POST   /api/feedback                       POST /api/reports
GET    /api/admin/stats                    GET,PUT /api/admin/config/weights
POST   /api/admin/import/programs          POST /api/admin/import/admissions
GET    /api/health
```

### 2.2 Mesin rekomendasi

```
Skor = 0,35 × minat + 0,10 × kepribadian + 0,25 × akademik + 0,30 × mata kuliah
```

- **Minat:** kemiripan vektor RIASEC siswa (0–1) dengan profil prodi, dihitung sebagai `1 − rata-rata selisih`.
- **Kepribadian:** kemiripan Big Five dengan profil prodi; bobot sengaja kecil karena bukti pemetaannya lemah.
- **Akademik:** rata-rata nilai mapel relevan berbobot, dinormalisasi 0–1, dengan pelacakan cakupan data.
- **Mata kuliah:** rata-rata ketertarikan klaster yang dominan di kurikulum prodi.
- **Komponen kosong tidak dihitung** dan bobot komponen lain dinormalisasi ulang, supaya siswa tanpa nilai rapor tidak otomatis mendapat skor rendah.
- **Kelayakan jurusan:** prodi tetap ditampilkan dengan `eligible=false` + catatan (sesuai PRD: ditandai, bukan disembunyikan). Aturan berbeda untuk SMA (MIPA/IPS/Bahasa) dan SMK (daftar jurusan spesifik).
- **Alasan:** 4 jenis template (`interest`, `academic`, `coursework`, `personality`) + `caveat` bila minat tidak sejalan. Jenis ini dipakai untuk menyaring data pribadi saat berbagi.
- **Bobot configurable:** disimpan di tabel `app_config`, dapat diubah via `PUT /api/admin/config/weights`.

### 2.3 Frontend (Next.js 15 App Router + Tailwind)

**14 rute:**

| Rute | Isi |
|---|---|
| `/` | Landing: hero, contoh hasil, cara kerja, katalog unggulan, CTA |
| `/katalog` | 55 prodi, pencarian, filter fakultas/jenjang/rumpun, sinkron ke URL |
| `/prodi/[slug]` | Detail: MK per semester (accordion), profil RIASEC, mapel relevan, jalur masuk, kelayakan jurusan, lapor data, tombol bandingkan |
| `/masuk` | Login Google + login demo, deteksi konfigurasi OAuth |
| `/mulai` | Consent (tahun lahir, izin wali) + profil adaptif + nilai rapor, dengan panel progres |
| `/tes/[kind]` | Runner tes: paginasi, autosave 600ms, resume posisi terakhir, skala 1–5 |
| `/hasil` | Top 5, kategori kecocokan, alasan, rincian komponen, feedback, catatan data |
| `/hasil/berbagi/[token]` | Tautan publik tanpa data pribadi |
| `/riwayat` | Riwayat tes + jumlah percobaan + riwayat rekomendasi |
| `/bandingkan` | Tabel perbandingan 2–3 prodi |
| `/akun` | Ringkasan profil, status tes, logout, hapus akun dengan konfirmasi "HAPUS" |
| `/tentang` | Metode, bobot, keterbatasan |
| `/privasi`, `/syarat` | Dokumen hukum draf MVP |
| `not-found` | Halaman 404 |

**Desain:** arah visual editorial (krem–tinta–terracotta, tipografi Fraunces + Plus Jakarta Sans), mobile-first, tanpa dependensi UI eksternal. Semua form punya label, tombol punya `aria-label`/`aria-pressed`, fokus keyboard terlihat.

### 2.4 Data

- 55 prodi: **49 S1 + 6 D4**, tersebar di **19 fakultas/sekolah**.
- 2.090 mata kuliah, rata-rata **38 MK/prodi**, semester 1–8.
- 20 klaster topik dengan contoh mata kuliah nyata.
- 165 baris data penerimaan (3 jalur × 55 prodi), semua ditandai `is_illustrative=true`.
- Setiap prodi punya `data_confidence="seed"` dan UI menampilkan label "Data demo".

### 2.5 Deployment & operasional (disiapkan, belum dijalankan)

- `backend/Dockerfile`, `frontend/Dockerfile` (multi-stage).
- `docker-compose.yml`: PostgreSQL 16 + API + web + Caddy.
- `Caddyfile` untuk TLS otomatis.
- `.github/workflows/ci.yml`: pytest + build frontend pada push/PR.
- `Makefile`: `setup`, `seed`, `test`, `build`, `clean`.
- `scripts/lumira`: launcher terminal (`start|stop|status|restart|logs`), dipasang sebagai `~/.local/bin/lumira`.
- `backend/.env.example` dan `.env.example` root dengan seluruh variabel.
- Header keamanan di Next.js: `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`.

### 2.6 Analitik

Event server-side sesuai daftar PRD, tersimpan di tabel `events`:
`login`, `profile_completed`, `test_started`, `test_completed`, `recommendation_generated`, `recommendation_viewed`, `program_detail_viewed`, `feedback_submitted`.

---

## 3. Verifikasi yang dijalankan

### 3.1 Otomatis

| Pemeriksaan | Hasil |
|---|---|
| `pytest` (18 tes) | **18 passed** |
| `npm run build` | **Lulus**, 14 rute, First Load JS 103–110 kB |
| `scripts/check_data.py` | **55 prodi, 0 error, 0 peringatan** |
| `compileall` backend | Bersih |

Cakupan tes: seed & health, katalog publik + filter, 404 prodi, consent wajib sebelum tes, blokir pengguna <18 tanpa izin wali, submit harus lengkap, alur penuh rekomendasi, urutan skor menurun, kesesuaian profil minat, bobot configurable, proteksi admin key, penyaringan data akademik di tautan berbagi, penanda kelayakan (IPS dan SMK), riwayat percobaan, feedback & laporan data, hapus akun beserta event, import prodi & CSV penerimaan, normalisasi ulang saat komponen kosong.

### 3.2 Manual di browser (Chromium)

Alur yang benar-benar diklik, bukan diasumsikan:

1. Landing → katalog (55 kartu) → detail Farmasi (8 semester, 38 MK, tabel jalur masuk).
2. Login demo → consent → profil (nama, sekolah, provinsi, 6 nilai) → tersimpan.
3. Tes RIASEC 36 butir → submit → tes Big Five 20 butir → submit → 20 klaster → submit.
4. Halaman hasil: 5 prodi, alasan, rincian skor, kategori.
5. Detail prodi → tambah ke perbandingan → tray muncul → tabel perbandingan 2 prodi.
6. Riwayat: 3 tes + rekomendasi dengan tautan detail.
7. Bagikan hasil → tautan publik dibuka di tab lain → **tanpa nama, sekolah, atau nilai rapor**.
8. Hapus akun → sesi berakhir (401).

### 3.3 Mobile & layout

Diuji pada viewport 360px: beranda, katalog, detail prodi, hasil, mulai — **tidak ada overflow horizontal** (`scrollWidth == innerWidth`).

### 3.4 Bug yang ditemukan dan diperbaiki selama verifikasi

| Bug | Dampak | Perbaikan |
|---|---|---|
| **Kebocoran nilai rapor di tautan berbagi** | Alasan rekomendasi memuat "Nilai Kimia 90" padahal halaman mengklaim tanpa nilai rapor | Alasan diberi `kind`; endpoint `/api/share` membuang alasan `academic` dan komponen akademik |
| **Route `/recommendations/history` tertutup `/{run_id}`** | Riwayat rekomendasi error 422 | Urutan route dibalik; ditambah tes regresi |
| **Generator kurikulum mengulang MK** | Mata kuliah manajemen muncul di prodi Farmasi | Distribusi klaster per semester dengan kuota dan batas bobot |
| **Timestamp tanpa zona waktu** | Waktu tampil bergeser 7 jam | Serializer `iso_utc` di semua respons |
| **Event tidak terhapus saat hapus akun** | Sisa data pribadi setelah "hapus seluruh data" | `DELETE /api/account` menghapus `events`; ditambah tes |
| **Akun demo tidak bisa dipakai ulang** | Setiap login membuat akun kosong baru | `POST /api/auth/dev?reuse=true` memakai akun demo terisi |

---

## 4. Yang belum dikerjakan

### 4.1 Pemblokir rilis (harus selesai sebelum publik)

| # | Item | Kenapa blocking | Status |
|---|---|---|---|
| 1 | **Mekanisme persetujuan orang tua/wali sesuai UU PDP** | Mayoritas pengguna di bawah umur; saat ini hanya checkbox self-declare, tanpa verifikasi | Belum; butuh keputusan legal |
| 2 | **Kajian merek & afiliasi UGM** | Nama produk dan domain memuat "UGM"; disclaimer saja belum tentu cukup | Belum; butuh pendapat legal |
| 3 | **Validasi instrumen tes** | Butir RIASEC/Big Five disusun internal, belum diuji validitas & reliabilitas | Belum; butuh psikolog/konselor |
| 4 | **Data prodi resmi** | 55 prodi seed, angka penerimaan ilustratif; PRD menargetkan seluruh S1 + D4 | Belum; butuh pipeline scraping + kurasi |
| 5 | **Uji coba dengan siswa nyata** | PRD menjadwalkan 5–10 siswa; belum ada | Belum |

### 4.2 Fitur yang baru sebagian

| Fitur | Yang sudah ada | Yang belum |
|---|---|---|
| F1 Login Google | Alur OAuth lengkap (state cookie, tukar code, upsert user) | Belum diuji dengan kredensial Google asli; belum ada penanganan error/retry yang diuji |
| F8 Jalur masuk | Struktur 3 jalur + rasio otomatis + label ilustratif | Angka resmi SNPMB belum diimpor; definisi "peminat" per jalur belum final |
| F11 Bagikan hasil | Tautan publik yang tersanitasi | Belum menghasilkan gambar untuk diunggah ke media sosial |

### 4.3 Kesenjangan teknis & operasional

| Area | Kesenjangan |
|---|---|
| Scraping | Belum ada scraper; PRD minta robots.txt, rate limit 1 req/detik, simpan URL + tanggal ambil, pipeline normalisasi → validasi → review → import |
| Rate limiting | Belum ada di API maupun login |
| Monitoring | Belum ada Sentry, uptime monitor, atau log terpusat |
| Backup | Postgres volume disiapkan, tetapi `pg_dump` terjadwal + uji restore belum |
| Uji beban | Belum; target PRD "siap lonjakan musim pendaftaran" |
| Aksesibilitas | Kontras & keyboard dasar ada, audit WCAG belum |
| Analitik | Event tercatat, tetapi belum ada dashboard funnel/completion rate/rating agregat |
| Admin UI | Hanya endpoint API + header admin key; belum ada antarmuka kurasi data |
| Migrasi DB | Belum ada Alembic; skema dibuat via `create_all` |
| i18n | Bahasa Indonesia hardcoded (sesuai PRD, tetapi belum ada lapisan terjemahan) |
| Docker | Compose belum pernah dijalankan karena Docker tidak terpasang di mesin ini |
| Skala data | 55 prodi vs target seluruh prodi UGM (sekitar 100+ termasuk D4) |

### 4.4 Kesenjangan proses & dokumen

- Belum ada acceptance criteria formal per fitur (PRD memang tidak memilikinya).
- Belum ada wireframe/design system tertulis; desain lahir langsung di kode.
- Belum ada rencana distribusi/akuisisi pengguna; metrik bulan pertama berisiko gagal bukan karena produk.
- Belum ada komposisi tim, owner per area, dan estimasi biaya operasional.
- PRD masih punya 7 pertanyaan terbuka; 3 sudah dijawab lewat implementasi, 4 menunggu keputusan atasan/legal.

---

## 5. Rencana selanjutnya

Urutan disusun berdasarkan risiko, bukan berdasarkan kemudahan. Estimasi diberikan sebagai rentang dan mengasumsikan 1 backend + 1 frontend + 1 data/kurasi.

### Fase 0 — Keputusan sebelum menambah fitur (3–5 hari kerja)

| Langkah | Output | Pemilik |
|---|---|---|
| Konsultasi legal UU PDP: mekanisme izin wali | Keputusan: verifikasi email wali, OTP, atau model tanpa akun untuk <18 | Legal + PM |
| Kajian merek/domain | Nama & domain final, atau strategi tanpa "UGM" di merek | Legal + PM |
| Tetapkan target & kanal distribusi | Angka pengguna bulan 1, kanal (sekolah mitra, komunitas, media sosial) | PM |
| Putuskan scope cut | Konfirmasi F11 (gambar) masuk atau keluar dari rilis pertama | PM |

**Gate:** tanpa keputusan legal, jangan lanjut ke Fase 3 (rilis publik).

### Fase 1 — Validasi produk & instrumen (2 minggu)

1. Review butir tes oleh psikolog/konselor; revisi butir yang ambigu atau bias.
2. Uji coba terbatas 10–15 siswa: waktu pengerjaan, butir yang membingungkan, kejelasan hasil.
3. Analisis awal: konsistensi internal (Cronbach's alpha) per dimensi, distribusi skor, apakah urutan Top 5 masuk akal.
4. Kalibrasi bobot berdasarkan masukan; simpan versi bobot agar hasil lama tetap dapat direproduksi.
5. Perbaiki bahasa hasil berdasarkan kutipan siswa.

**Output:** laporan validasi + revisi instrumen + bobot v1.

### Fase 2 — Data produksi (3–4 minggu, paralel dengan Fase 1)

1. Bangun scraper modular per sumber: daftar prodi, kurikulum, prospek karier, SNPMB.
2. Terapkan etika scraping: `robots.txt`, 1 req/detik, user-agent jelas, simpan URL + timestamp.
3. Pipeline: scrape → normalisasi → `check_data.py` → review manual → import (endpoint sudah ada).
4. Lengkapi seluruh prodi S1 + D4; ganti angka penerimaan ilustratif dengan data resmi.
5. Bangun antarmuka kurasi sederhana (daftar prodi, diff perubahan, tombol setujui/tolak).
6. Review silang: setiap profil RIASEC prodi diperiksa minimal satu orang kedua.

**Output:** dataset terverifikasi dengan `data_confidence="verified"`.

### Fase 3 — Pengerasan teknis (2 minggu)

1. Rate limiting (login, tes, rekomendasi) + proteksi abuse.
2. Migrasi ke Alembic; hapus ketergantungan `create_all`.
3. Monitoring: Sentry, uptime check, log terstruktur, alert scrape gagal.
4. Backup harian + prosedur restore yang diuji (bukan hanya ditulis).
5. Uji beban katalog & rekomendasi; target PRD <2 detik dan <1 detik.
6. Audit aksesibilitas (WCAG 2.1 AA) dan perbaikan temuan.
7. Jalankan `docker compose` di staging/VPS; verifikasi TLS, cookie `Secure`, redirect OAuth produksi.
8. Dashboard analitik internal: funnel login → profil → tes → hasil, completion rate, rating.

### Fase 4 — Rilis terbatas (1 minggu)

1. Deploy production (VPS + Caddy + Postgres), `PP_DEV_AUTH=false`.
2. Uji asap end-to-end dengan akun Google asli.
3. Rilis ke 1–2 sekolah mitra; kumpulkan metrik 1 minggu.
4. Perbaiki bug kritis; baru buka lebih luas.

### Fase 5 — Pasca rilis (berkelanjutan)

| Prioritas | Item |
|---|---|
| Tinggi | Dashboard funnel & laporan akurasi data per prodi |
| Tinggi | Antrean laporan data → alur koreksi → notifikasi ke pelapor |
| Sedang | F11 gambar hasil (OG image / canvas export) |
| Sedang | Perbandingan berbasis hasil tes (bukan hanya manual) |
| Sedang | Retensi otomatis akun tidak aktif + notifikasi |
| Rendah | Dukungan kampus lain (di luar non-goal MVP, perlu keputusan produk) |
| Rendah | PWA/offline untuk koneksi lambat |

### Ringkasan jadwal

| Fase | Durasi | Dependensi |
|---|---|---|
| 0. Keputusan legal & scope | 3–5 hari | Legal, PM |
| 1. Validasi instrumen | 2 minggu | Psikolog, sekolah mitra |
| 2. Data produksi | 3–4 minggu | Fase 0 (untuk publikasi data) |
| 3. Pengerasan teknis | 2 minggu | Fase 2 (data untuk uji beban) |
| 4. Rilis terbatas | 1 minggu | Fase 1–3 selesai |
| **Total ke rilis terbatas** | **±8–9 minggu** | Bukan 4 minggu seperti asumsi PRD |

Catatan: target 4 minggu di PRD realistis hanya untuk **demo internal**, bukan rilis publik dengan data lengkap dan kepatuhan hukum. Angka 8–9 minggu di atas adalah estimasi, bukan komitmen, dan bergantung pada kecepatan keputusan legal serta ketersediaan data.

---

## 6. Risiko yang masih terbuka

| Risiko | Dampak | Mitigasi saat ini | Mitigasi yang belum |
|---|---|---|---|
| Izin wali tidak memenuhi UU PDP | Tidak boleh rilis | Checkbox konfirmasi | Verifikasi wali, konsultasi legal |
| Data ilustratif terbaca sebagai fakta | Kepercayaan & reputasi | Label "Data demo" di UI + catatan global | Ganti dengan data terverifikasi |
| Rekomendasi terasa tidak akurat | Pengguna pergi | Alasan transparan, bobot bisa disetel | Uji siswa nyata, validasi instrumen |
| Klaim afiliasi UGM | Takedown | Disclaimer berulang, tanpa logo | Kajian legal, nama final |
| Scraping diblokir/diubah | Data tidak lengkap | Fallback import CSV/JSON | Scraper per sumber + alert |
| Lonjakan trafik | Situs down | Cache katalog (belum) | Uji beban, CDN |
| Ketergantungan satu orang | Proyek macet | Dokumentasi README + status | Pembagian owner, review silang |

---

## 7. Cara menjalankan & memeriksa ulang

```bash
cd "/home/sultannaufal/Sultan Ubuntu/magang/BTD/Proyek/Lumira"
make setup        # sekali saja
lumira            # seed + API :8000 + web :3000 + buka browser
```

Buka `http://localhost:3000/masuk` → **Masuk sebagai siswa demo** (akun terisi: profil, 3 tes, 1 rekomendasi).

Verifikasi ulang:

```bash
cd backend && .venv/bin/pytest            # 18 passed
cd backend && .venv/bin/python scripts/check_data.py
cd frontend && npm run build
```

Bukti visual: `docs/screenshots/` (beranda, katalog, detail prodi, hasil, mobile 390px).

---

## 8. Daftar dokumen terkait

| Dokumen | Isi |
|---|---|
| `README.md` | Cara jalan, arsitektur, konfigurasi, deploy, keamanan, batasan |
| `docs/LAPORAN-PENGERJAAN.md` | Laporan lengkap: yang dikerjakan, yang belum, rencana |
| `docs/STATUS-MVP.md` | Pemetaan F1–F11 + NFR + metrik + gap per fitur |
| `docs/RINGKASAN-REVIEW.md` | Ringkasan 2 halaman untuk atasan |
| `docs/screenshots/` | 5 tangkapan layar |
| `PRD-Pilih-Prodi-UGM.md` | Acuan asli (tidak diubah) |
