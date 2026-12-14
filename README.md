# Lumira — MVP

Implementasi MVP dari [`PRD-Pilih-Prodi-UGM.md`](./PRD-Pilih-Prodi-UGM.md): platform rekomendasi program studi UGM untuk siswa SMA/SMK/MA.

Aplikasi berjalan penuh secara lokal: login, profil, tiga tes, mesin rekomendasi berbobot, katalog prodi, detail mata kuliah, jalur masuk, riwayat, bandingkan, tautan berbagi, dan hapus akun. Dataset berisi **55 prodi (S1 + D4)** dan **2.090 mata kuliah** sebagai seed demo.

> **Status:** MVP/demo, belum siap rilis publik. Data prodi dan angka penerimaan masih ilustratif, butir tes belum divalidasi psikometrik, dan mekanisme persetujuan orang tua/wali masih menunggu review legal. Lihat [`docs/STATUS-MVP.md`](./docs/STATUS-MVP.md).

**Laporan lengkap:** [`docs/LAPORAN-PENGERJAAN.md`](docs/LAPORAN-PENGERJAAN.md)

![Beranda Lumira](docs/screenshots/beranda.png)

| Katalog | Hasil rekomendasi |
|---|---|
| ![Katalog](docs/screenshots/katalog.png) | ![Hasil](docs/screenshots/hasil.png) |

Tampilan mobile (390px): [`docs/screenshots/beranda-mobile.png`](docs/screenshots/beranda-mobile.png).

---

## 1. Menjalankan secara lokal

Prasyarat: Python 3.12+ (diuji 3.14), Node.js 20+ (diuji 22), tanpa Docker.

```bash
make setup     # sekali saja: venv backend + dependensi npm
lumira         # seed + jalankan API :8000 dan web :3000 + buka browser
```

`lumira` adalah launcher utama (symlink di `~/.local/bin/lumira` → `scripts/lumira`):

```bash
lumira            # start
lumira status     # cek status
lumira stop       # hentikan API + web
lumira restart    # mulai ulang
lumira logs       # lihat log API/web
```

Kalau symlink belum ada di mesin lain:

```bash
ln -sfn "/path/ke/Lumira/scripts/lumira" ~/.local/bin/lumira
```

Buka:

- Web: <http://localhost:3000>
- API docs: <http://127.0.0.1:8000/docs>
- Login demo: tombol **“Masuk sebagai siswa demo”** di `/masuk` (aktif selama `PP_DEV_AUTH=true`). Akun demo sudah terisi profil, tiga tes, dan satu rekomendasi, jadi hasil langsung terbuka; gunakan “Perbarui profil” untuk mencoba alur dari awal.

Manual, tanpa Makefile:

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt -r requirements-dev.txt
.venv/bin/python -m app.seed
.venv/bin/uvicorn app.main:app --reload --port 8000

# terminal lain
cd frontend
npm install
npm run dev
```

Frontend memakai rewrite `/api/*` ke `http://127.0.0.1:8000` (lihat `frontend/next.config.ts`), sehingga cookie sesi tetap same-origin.

---

## 2. Yang sudah berjalan

| Fitur PRD | Status | Catatan |
|---|---|---|
| F1 Login Google + persetujuan | Sebagian | Kode OAuth lengkap; butuh kredensial Google. Login demo untuk pengembangan. |
| F2 Profil & nilai akademik | Ya | Form adaptif SMA/SMK/MA, 10 mapel + kompetensi SMK. |
| F3 Tes minat RIASEC | Ya | 36 butir, 6 dimensi, kode Holland 3 huruf, autosave. |
| F4 Tes kepribadian | Ya | Big Five 20 butir, bobot pendukung 10%. |
| F5 Preferensi mata kuliah | Ya | 20 klaster topik dari kurikulum, 20 butir. |
| F6 Mesin rekomendasi + alasan | Ya | Weighted scoring, bobot configurable, penjelasan per prodi. |
| F7 Katalog prodi | Ya | 55 prodi, filter fakultas/jenjang/rumpun/pencarian, MK per semester. |
| F8 Jalur masuk & keketatan | Ya (ilustratif) | SNBP/SNBT/MANDIRI, rasio otomatis, label data demo. |
| F9 Riwayat & hapus akun | Ya | Riwayat tes + percobaan, riwayat rekomendasi, hapus akun permanen. |
| F10 Bandingkan 2–3 prodi | Ya | Tray perbandingan + tabel berdampingan. |
| F11 Bagikan hasil | Sebagian | Tautan publik; bukan gambar. Nilai rapor tidak ikut dibagikan. |
| Metrik/event PRD | Ya | Event server-side: login, profile_completed, test_started/completed, recommendation_viewed/generated, program_detail_viewed, feedback_submitted. |

Detail dan gap: [`docs/STATUS-MVP.md`](./docs/STATUS-MVP.md).

---

## 3. Arsitektur

```
Browser
  │
  ├── Next.js 15 (App Router, Tailwind)  :3000
  │     ├── halaman publik: /, /katalog, /prodi/[slug], /privasi, /syarat, /tentang
  │     ├── halaman client: /masuk, /mulai, /tes/[kind], /hasil, /riwayat, /akun, /bandingkan
  │     └── rewrite /api/*  ─────────────┐
  │                                      ▼
  └── FastAPI :8000  ── SQLAlchemy ── SQLite (dev) / PostgreSQL (prod)
        ├── auth (Google OAuth / dev), cookie HttpOnly + JWT
        ├── profil, tes, rekomendasi, katalog, feedback, admin
        ├── recommender: cosine-like similarity + weighted sum
        └── event analitik
```

Struktur repo:

```
backend/
  app/
    main.py            # FastAPI app, lifespan, CORS
    models.py          # User, Profile, TestSession, Program, Course, AdmissionStat, ...
    content.py         # butir tes + 20 klaster topik
    seed_data.py       # 55 prodi seed + generator MK/ads
    recommender.py     # skoring, kelayakan, penjelasan
    routers/           # auth, profile, tests, programs, recommendations, account, feedback, admin
    seed.py            # idempotent seeding
  tests/test_api.py    # 18 tes end-to-end API
  scripts/check_data.py
  data/admissions_template.csv
frontend/
  src/app/             # 14 rute
  src/components/      # TestRunner, ProgramCard, CompareTray, dll.
  src/lib/             # API client, types, compare storage
docker-compose.yml     # db + api + web + caddy
Caddyfile
.github/workflows/ci.yml
```

### Mesin rekomendasi

```
Skor = w1·minat + w2·kepribadian + w3·akademik + w4·mata kuliah
Bobot awal: 35% / 10% / 25% / 30%
```

- Minat: kemiripan vektor RIASEC siswa dengan profil prodi (0–1).
- Kepribadian: kemiripan Big Five dengan profil prodi (faktor pendukung).
- Akademik: rata-rata nilai mapel relevan, dinormalisasi 0–1.
- Mata kuliah: rata-rata ketertarikan pada klaster yang dominan di kurikulum prodi.
- Komponen yang datanya kosong tidak dihitung; bobot komponen lain dinormalisasi ulang.
- Prodi yang tidak sesuai jurusan tetap ditampilkan dengan penanda `eligible=false` (sesuai PRD: ditandai, bukan disembunyikan).
- Bobot disimpan di `app_config` dan bisa diubah lewat `PUT /api/admin/config/weights` tanpa deploy ulang.
- Alasan hasil memakai template yang dapat dibaca manusia; komponen akademik ditandai `kind="academic"` dan **dibuang dari tautan berbagi** agar nilai rapor tidak bocor.

---

## 4. Konfigurasi

Backend membaca variabel `PP_*` dari `backend/.env` (lihat `backend/.env.example`).

| Variabel | Default | Keterangan |
|---|---|---|
| `PP_DATABASE_URL` | `sqlite:///backend/data/lumira.db` | Ganti ke `postgresql+psycopg://…` untuk produksi. |
| `PP_SECRET_KEY` | string dev | **Wajib diganti** di produksi (≥32 karakter). |
| `PP_DEV_AUTH` | `true` | Tombol login demo. Set `false` di produksi. |
| `PP_GOOGLE_CLIENT_ID` / `_SECRET` | kosong | Aktifkan login Google. |
| `PP_GOOGLE_REDIRECT_URI` | `http://localhost:8000/api/auth/google/callback` | Harus sama dengan authorized redirect URI di Google Cloud. |
| `PP_FRONTEND_URL` | `http://localhost:3000` | Tujuan redirect setelah OAuth. |
| `PP_COOKIE_SECURE` | `false` | Set `true` jika HTTPS. |
| `PP_ADMIN_KEY` | `admin-dev` | Header `X-Admin-Key` untuk endpoint admin. |
| `PP_SEED_ON_START` | `true` | Seed otomatis jika tabel prodi kosong. |

### Login Google

1. Buat OAuth Client (Web application) di Google Cloud Console.
2. Authorized redirect URI: `http://localhost:8000/api/auth/google/callback` (dev) atau `https://domainmu/api/auth/google/callback` (produksi).
3. Isi `PP_GOOGLE_CLIENT_ID` dan `PP_GOOGLE_CLIENT_SECRET`.
4. Restart API. Tombol Google muncul otomatis di `/masuk`.

Login demo tidak butuh kredensial dan hanya membuat user lokal `@lumira.local`.

---

## 5. Data

Dataset seed berada di `backend/app/seed_data.py` dan **bukan hasil scraping**. Nama fakultas/prodi mengacu pada struktur UGM, tetapi deskripsi, daftar mata kuliah, bobot klaster, profil RIASEC, dan angka penerimaan adalah ilustratif. Setiap record ditandai `data_confidence="seed"` / `is_illustrative=true`, dan UI menampilkan label “Data demo”.

Validasi struktur:

```bash
cd backend
.venv/bin/python scripts/check_data.py
```

Import data manual (fallback PRD):

```bash
# Program (JSON) — upsert berdasarkan slug
curl -X POST http://127.0.0.1:8000/api/admin/import/programs \
  -H 'Content-Type: application/json' -H 'X-Admin-Key: admin-dev' \
  -d @programs.json

# Penerimaan (CSV)
curl -X POST http://127.0.0.1:8000/api/admin/import/admissions \
  -H 'X-Admin-Key: admin-dev' \
  -F 'file=@backend/data/admissions_template.csv'
```

CSV kolom: `program_slug,year,jalur,capacity,applicants,notes`. Import penerimaan menandai `is_illustrative=false`.

Langkah menuju data produksi (belum dikerjakan): scraper per fakultas dengan `robots.txt`, rate limit 1 req/detik, simpan URL + tanggal ambil, lalu normalisasi → validasi (`check_data.py`) → review manual → import.

---

## 6. Tes dan build

```bash
cd backend && .venv/bin/pytest        # 18 passed
cd frontend && npm run build          # produksi build
```

CI GitHub Actions menjalankan keduanya (`.github/workflows/ci.yml`).

---

## 7. Deploy (Docker Compose)

> Catatan: Docker tidak terpasang di mesin pengembangan ini, jadi compose **belum dieksekusi** di sini. File disediakan agar sesuai target PRD (1 VPS, Caddy, PostgreSQL).

```bash
cp .env.example .env    # isi DOMAIN, password, secret, kredensial Google
docker compose up -d --build
```

Layanan: `db` (PostgreSQL 16), `api` (FastAPI), `web` (Next.js), `caddy` (TLS + reverse proxy). Backend melakukan seed otomatis saat database kosong. Untuk produksi: `PP_DEV_AUTH=false`, `PP_COOKIE_SECURE=true`, `PP_FRONTEND_URL=https://domainmu`, redirect URI Google memakai domain yang sama.

Backup yang disarankan: `pg_dump` harian + uji restore (belum diotomasi di repo ini).

---

## 8. Keamanan dan privasi

- Sesi: JWT di cookie `HttpOnly`, `SameSite=Lax`; `Secure` mengikuti `PP_COOKIE_SECURE`.
- Tidak ada kata sandi yang disimpan; OAuth Google.
- Data minimal: tanpa NISN, alamat, nomor HP.
- Pengguna <18 tahun diminta konfirmasi izin orang tua/wali (mekanisme sementara, perlu review legal).
- Hapus akun menghapus profil, tes, rekomendasi, feedback, dan laporan data.
- Tautan berbagi menyaring alasan akademik dan komponen nilai rapor.
- Endpoint admin memakai header `X-Admin-Key`.
- Belum ada rate limiting/WAF, verifikasi wali, DPIA formal, atau audit keamanan — lihat batasan di status.

---

## 9. Batasan yang diketahui

1. Dataset 55 prodi adalah subset, bukan seluruh prodi UGM; angka penerimaan ilustratif.
2. Butir RIASEC/Big Five disusun internal dan belum diuji validitas/reliabilitas.
3. Pemetaan RIASEC dan mapel relevan per prodi masih manual, belum direview konselor.
4. Login Google belum diuji end-to-end tanpa kredensial asli; alur demo teruji.
5. Persetujuan orang tua/wali masih berupa checkbox, bukan verifikasi.
6. Analitik tersimpan di database, belum ada dashboard/funnel.
7. Berbagi hasil berupa tautan, bukan gambar.
8. Belum ada uji beban, rate limiting, dan monitoring produksi.
9. UI diuji manual di desktop; layout sudah mobile-first tetapi belum diuji di perangkat nyata 360px.
