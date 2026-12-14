# Ringkasan implementasi untuk review atasan

Tanggal: 9 Desember 2026
Acuan: `PRD-Pilih-Prodi-UGM.md` v0.1
Repo: `Proyek/Lumira`

## Apa yang sudah jadi

MVP berjalan lokal dan bisa dicoba sekarang:

- Katalog 55 prodi UGM (S1 + D4) dengan 2.090 mata kuliah, filter fakultas/jenjang/rumpun, dan pencarian.
- Detail prodi: mata kuliah per semester, profil RIASEC, mapel relevan, jalur masuk SNBP/SNBT/MANDIRI, rasio keketatan, prospek karier, tombol laporkan data.
- Login Google (siap dikonfigurasi) + akun demo terisi otomatis.
- Persetujuan privasi + konfirmasi izin orang tua/wali untuk pengguna di bawah 18 tahun.
- Profil adaptif SMA/SMK/MA, nilai rapor per mapel.
- Tiga tes: RIASEC 36 butir, Big Five 20 butir, preferensi 20 klaster mata kuliah, dengan autosave dan resume.
- Rekomendasi Top 5 dengan skor per komponen dan alasan yang bisa dibaca.
- Penanda kelayakan jurusan (ditandai, tidak disembunyikan).
- Riwayat tes dan riwayat rekomendasi, bisa mengulang tes.
- Bandingkan 2–3 prodi berdampingan.
- Tautan berbagi publik yang tidak memuat nama, sekolah, atau nilai rapor.
- Hapus akun dan seluruh data.
- Event analitik sesuai daftar PRD, tersimpan di database.
- Endpoint admin: statistik, ubah bobot rekomendasi, import prodi (JSON), import penerimaan (CSV).
- 18 tes API otomatis lulus, build produksi Next.js lulus, validasi dataset lulus tanpa error.

## Cara mencoba (2 menit)

```bash
cd "Proyek/Lumira"
make setup
lumira
```

Buka http://localhost:3000/masuk, klik **“Masuk sebagai siswa demo”**. Akun demo sudah punya profil, tiga tes, dan satu rekomendasi, jadi halaman hasil langsung muncul. Untuk mencoba alur dari awal, klik “Perbarui profil”.

## Keputusan yang saya ambil (sesuai rekomendasi PRD)

1. Katalog bisa dibaca tanpa login (SEO), tes wajib login.
2. Kelayakan jurusan ditandai, bukan disembunyikan.
3. Skor ditampilkan sebagai persentase + kategori, dengan rincian komponen dan alasan agar bisa diperiksa.
4. Bobot rekomendasi disimpan di konfigurasi, bisa diubah lewat admin tanpa deploy ulang.
5. Komponen yang datanya kosong tidak dihitung; bobot komponen lain dinormalisasi ulang.

## Yang masih perlu diputuskan / dikerjakan

1. **Legal UU PDP**: mekanisme persetujuan orang tua/wali masih checkbox, belum verifikasi. Ini gate rilis.
2. **Merek/afiliasi UGM**: perlu pendapat legal sebelum nama dan domain final.
3. **Validitas instrumen**: butir tes perlu review psikolog/konselor dan uji coba.
4. **Data**: 55 prodi seed masih ilustratif; perlu scraping + kurasi untuk seluruh prodi dan angka penerimaan resmi.
5. **Login Google**: kode siap, butuh kredensial OAuth asli untuk uji end-to-end.
6. **Produksi**: Docker Compose + Caddy + PostgreSQL sudah disiapkan tetapi belum dijalankan di mesin ini (Docker tidak terpasang); belum ada monitoring, backup terjadwal, dan uji beban.
7. **Distribusi**: belum ada rencana kanal akuisisi pengguna.

Detail teknis dan pemetaan fitur per fitur: `docs/STATUS-MVP.md` dan `README.md`.
