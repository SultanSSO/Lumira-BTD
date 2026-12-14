import Link from "next/link";

export const metadata = { title: "Kebijakan privasi" };

export default function PrivacyPage() {
  return (
    <div className="container-page max-w-3xl py-12">
      <p className="eyebrow">Privasi</p>
      <h1 className="mt-3 font-display text-4xl font-semibold">Kebijakan privasi</h1>
      <p className="mt-2 text-xs text-muted">Versi 0.1 · 9 Desember 2026 · Draf MVP</p>

      <div className="mt-6 border border-clay/30 bg-clay/5 p-4 text-xs leading-5 text-clay">
        Dokumen ini adalah draf untuk MVP dan belum melalui review legal. Mekanisme persetujuan orang tua/wali
        masih dalam pembahasan dan akan diperbarui sebelum rilis publik.
      </div>

      <div className="legal mt-4">
        <h2>1. Siapa yang mengelola data</h2>
        <p>
          Lumira adalah proyek independen yang dikembangkan untuk membantu siswa mengenali program studi.
          Lumira tidak berafiliasi resmi dengan Universitas Gadjah Mada.
        </p>

        <h2>2. Data yang kami kumpulkan</h2>
        <ul>
          <li>Identitas akun dari Google: nama, alamat email, dan foto profil (jika tersedia).</li>
          <li>Profil yang kamu isi: nama panggilan, jenis sekolah, jurusan, kelas, provinsi, dan tahun lahir.</li>
          <li>Nilai rapor per mata pelajaran yang kamu isi sendiri.</li>
          <li>Jawaban tes minat, tes kepribadian, dan preferensi mata kuliah.</li>
          <li>Riwayat rekomendasi, masukan rating, dan laporan kesalahan data.</li>
        </ul>
        <p>
          Kami tidak meminta NISN, alamat rumah, nomor HP, nomor identitas, atau data sensitif lain. Kami tidak
          mengakses Gmail, Drive, kontak, atau layanan Google lainnya.
        </p>

        <h2>3. Dasar dan tujuan pemrosesan</h2>
        <p>
          Data diproses atas dasar persetujuanmu, untuk: menghitung rekomendasi prodi, menyimpan progres tes,
          menampilkan riwayat, memproses masukan, dan memperbaiki kualitas data. Data tidak dijual dan tidak
          dipakai untuk iklan.
        </p>

        <h2>4. Pengguna di bawah umur</h2>
        <p>
          Sebagian besar pengguna adalah siswa di bawah 18 tahun. Sesuai UU No. 27/2022 tentang Pelindungan
          Data Pribadi, pemrosesan data anak memerlukan perhatian khusus, termasuk persetujuan orang tua/wali.
          Pada MVP ini, pengguna di bawah 18 tahun diminta mengonfirmasi bahwa telah memperoleh izin
          orang tua/wali. Mekanisme verifikasi yang lebih kuat sedang dikonsultasikan dengan pihak legal.
        </p>

        <h2>5. Penyimpanan dan keamanan</h2>
        <p>
          Data disimpan di server yang dikelola tim Lumira. Akses dibatasi pada kebutuhan operasional.
          Koneksi menggunakan HTTPS, sesi login menggunakan cookie HttpOnly, dan kata sandi tidak disimpan
          karena autentikasi dilakukan melalui Google OAuth.
        </p>

        <h2>6. Berbagi data</h2>
        <p>
          Data tidak dibagikan kepada pihak ketiga untuk tujuan komersial. Penyedia layanan teknis (misalnya
          hosting dan pemantauan error) hanya memproses data sejauh diperlukan untuk menjalankan layanan.
          Halaman hasil yang kamu bagikan secara eksplisit tidak memuat nama, sekolah, atau nilai rapor.
        </p>

        <h2>7. Hak kamu</h2>
        <ul>
          <li>Melihat data profil dan hasil tes yang tersimpan di akunmu.</li>
          <li>Memperbarui profil kapan saja melalui halaman Profil.</li>
          <li>Menghapus akun dan seluruh data terkait melalui halaman Akun. Penghapusan bersifat permanen.</li>
          <li>Menarik persetujuan dengan menghapus akun.</li>
        </ul>

        <h2>8. Retensi</h2>
        <p>
          Data disimpan selama akun aktif. Saat ini data dihapus ketika kamu menghapus akun. Kebijakan retensi
          otomatis untuk akun tidak aktif akan ditambahkan sebelum rilis publik.
        </p>

        <h2>9. Cookie dan analitik</h2>
        <p>
          MVP ini hanya menggunakan cookie sesi yang diperlukan untuk login. Belum ada alat analitik pihak
          ketiga yang dipasang. Jika analitik ditambahkan, kebijakan ini akan diperbarui dan persetujuan akan
          diminta sesuai ketentuan yang berlaku.
        </p>

        <h2>10. Perubahan kebijakan</h2>
        <p>
          Perubahan material akan diberitahukan melalui situs. Versi terbaru selalu tersedia di halaman ini.
        </p>

        <h2>11. Kontak</h2>
        <p>
          Pertanyaan tentang data pribadi dapat disampaikan melalui kanal resmi tim Lumira yang akan
          dicantumkan sebelum rilis. Untuk pertanyaan produk saat ini, gunakan halaman{" "}
          <Link href="/tentang" className="text-clay underline underline-offset-2">Tentang metode</Link>.
        </p>
      </div>

      <div className="mt-10 border-t border-line pt-6">
        <Link href="/syarat" className="text-sm font-semibold text-clay hover:text-clayDark">Baca syarat penggunaan →</Link>
      </div>
    </div>
  );
}
