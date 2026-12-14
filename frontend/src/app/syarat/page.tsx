import Link from "next/link";

export const metadata = { title: "Syarat penggunaan" };

export default function TermsPage() {
  return (
    <div className="container-page max-w-3xl py-12">
      <p className="eyebrow">Syarat</p>
      <h1 className="mt-3 font-display text-4xl font-semibold">Syarat penggunaan</h1>
      <p className="mt-2 text-xs text-muted">Versi 0.1 · 9 Desember 2026 · Draf MVP</p>

      <div className="mt-6 border border-clay/30 bg-clay/5 p-4 text-xs leading-5 text-clay">
        Dokumen ini adalah draf untuk MVP dan belum melalui review legal.
      </div>

      <div className="legal mt-4">
        <h2>1. Layanan</h2>
        <p>
          Lumira menyediakan alat bantu eksplorasi program studi berupa tes minat, tes kepribadian,
          preferensi mata kuliah, katalog prodi, dan rekomendasi berbasis aturan. Layanan gratis dan dapat
          berubah selama tahap pengembangan.
        </p>

        <h2>2. Bukan layanan resmi UGM</h2>
        <p>
          Lumira adalah proyek independen. Kami tidak berafiliasi resmi dengan Universitas Gadjah Mada,
          SNPMB, atau institusi mana pun. Nama prodi dan fakultas digunakan untuk keperluan informasi publik.
          Selalu verifikasi informasi ke sumber resmi.
        </p>

        <h2>3. Bukan jaminan</h2>
        <p>
          Rekomendasi adalah panduan, bukan keputusan final dan bukan prediksi peluang lolos seleksi. Kami
          tidak menjamin akurasi data, kelengkapan kurikulum, atau hasil seleksi. Keputusan pendidikan tetap
          menjadi tanggung jawab pengguna dan keluarga.
        </p>

        <h2>4. Akun</h2>
        <p>
          Kamu bertanggung jawab menjaga akses ke akun Google yang digunakan. Data yang kamu isi harus benar
          dan tidak melanggar hak orang lain. Pengguna di bawah 18 tahun memerlukan izin orang tua/wali.
        </p>

        <h2>5. Penggunaan yang dilarang</h2>
        <ul>
          <li>Mengakses sistem secara tidak sah, termasuk mencoba melewati pembatasan laju atau autentikasi.</li>
          <li>Mengambil data secara massal untuk kepentingan komersial tanpa izin.</li>
          <li>Menyalahgunakan layanan untuk menyebarkan konten ilegal atau menyesatkan.</li>
          <li>Mengklaim hasil tes orang lain sebagai milikmu.</li>
        </ul>

        <h2>6. Kekayaan intelektual</h2>
        <p>
          Kode, desain, dan konten orisinal Lumira dilindungi. Instrumen tes disusun sebagai draf internal
          dengan mengacu pada kerangka RIASEC dan Big Five yang bersifat domain publik. Nama dan informasi prodi
          tetap milik institusi masing-masing.
        </p>

        <h2>7. Data dan masukan</h2>
        <p>
          Laporan kesalahan data dan masukan yang kamu kirim dapat digunakan untuk memperbaiki dataset.
          Jangan mengirim data pribadi orang lain dalam laporan.
        </p>

        <h2>8. Perubahan dan penghentian</h2>
        <p>
          Kami dapat mengubah atau menghentikan layanan selama tahap MVP. Perubahan material akan diumumkan
          melalui situs. Kamu dapat berhenti menggunakan layanan dan menghapus akun kapan saja.
        </p>

        <h2>9. Hukum yang berlaku</h2>
        <p>
          Syarat ini mengikuti hukum Republik Indonesia, termasuk UU No. 27/2022 tentang Pelindungan Data
          Pribadi sejauh relevan.
        </p>
      </div>

      <div className="mt-10 border-t border-line pt-6">
        <Link href="/privasi" className="text-sm font-semibold text-clay hover:text-clayDark">Baca kebijakan privasi →</Link>
      </div>
    </div>
  );
}
