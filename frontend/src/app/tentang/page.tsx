import Link from "next/link";

export const metadata = {
  title: "Tentang metode",
  description: "Bagaimana Lumira menghitung kecocokan prodi, dan apa saja keterbatasannya.",
};

const WEIGHTS = [
  ["Kecocokan minat (RIASEC)", "35%", "Kemiripan pola minatmu dengan profil minat prodi."],
  ["Kecocokan kepribadian (Big Five)", "10%", "Kemiripan pola kerja dengan profil prodi. Faktor pendukung, bukan penentu."],
  ["Kecocokan akademik", "25%", "Rata-rata nilai mapel yang relevan untuk prodi."],
  ["Kecocokan mata kuliah", "30%", "Ketertarikanmu pada klaster topik yang dominan di kurikulum prodi."],
];

export default function AboutPage() {
  return (
    <div className="container-page max-w-3xl py-12">
      <p className="eyebrow">Tentang metode</p>
      <h1 className="mt-3 font-display text-4xl font-semibold leading-tight sm:text-5xl">
        Rekomendasi yang bisa diperiksa.
      </h1>
      <p className="mt-5 text-base leading-7 text-ink/75">
        Lumira tidak memakai model machine learning dan tidak mencoba menebak peluang lolos seleksi.
        Skor kecocokan dihitung dengan aturan berbobot yang bisa dijelaskan, disetel, dan diuji.
      </p>

      <section className="mt-12">
        <h2 className="font-display text-2xl font-semibold">Empat komponen skor</h2>
        <div className="mt-4 overflow-x-auto border border-line bg-card">
          <table className="w-full min-w-[560px] text-sm">
            <thead>
              <tr className="border-b border-line text-left text-[10px] uppercase tracking-[0.14em] text-muted">
                <th className="p-4">Komponen</th>
                <th className="p-4">Bobot awal</th>
                <th className="p-4">Cara membaca</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {WEIGHTS.map(([name, weight, description]) => (
                <tr key={name}>
                  <td className="p-4 font-medium">{name}</td>
                  <td className="p-4 tabular-nums text-clay">{weight}</td>
                  <td className="p-4 text-xs leading-6 text-ink/70">{description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="mt-4 text-sm leading-7 text-ink/75">
          Setiap komponen dinormalisasi ke skala 0–1, lalu dijumlahkan sesuai bobot. Kalau salah satu komponen
          tidak tersedia (misalnya nilai mapel belum diisi), bobot komponen lain dinormalisasi ulang agar skor
          tidak turun hanya karena data kosong. Bobot disimpan sebagai konfigurasi dan dapat diubah tanpa
          mengubah kode.
        </p>
      </section>

      <section className="mt-10">
        <h2 className="font-display text-2xl font-semibold">Kenapa mata kuliah?</h2>
        <p className="mt-3 text-sm leading-7 text-ink/75">
          Nama prodi tidak memberi gambaran tentang apa yang akan kamu pelajari setiap minggu. Karena itu, mata
          kuliah dari kurikulum prodi dikelompokkan menjadi 20 klaster topik (misalnya Kimia Organik, Pemrograman,
          Hukum & Regulasi). Kamu menilai ketertarikan pada klaster itu, lalu dicocokkan dengan bobot klaster di
          kurikulum prodi.
        </p>
      </section>

      <section className="mt-10">
        <h2 className="font-display text-2xl font-semibold">Keterbatasan yang perlu kamu tahu</h2>
        <ul className="mt-3 list-disc space-y-2 pl-5 text-sm leading-7 text-ink/75">
          <li>Butir tes masih draf internal dan belum melalui uji validitas/reliabilitas psikometrik.</li>
          <li>Pemetaan profil RIASEC dan mapel relevan per prodi masih disusun manual dan perlu review kedua.</li>
          <li>Data prodi, mata kuliah, dan angka penerimaan pada versi demo masih seed/ilustratif.</li>
          <li>Nilai rapor diisi sendiri oleh siswa dan tidak diverifikasi ke sekolah.</li>
          <li>Skor kecocokan bukan prediksi peluang lolos dan bukan pengganti konseling karier.</li>
        </ul>
      </section>

      <section className="mt-10">
        <h2 className="font-display text-2xl font-semibold">Kelayakan jurusan</h2>
        <p className="mt-3 text-sm leading-7 text-ink/75">
          Prodi yang umumnya hanya menerima jurusan tertentu tetap ditampilkan, dengan penanda kelayakan.
          Kami tidak menyembunyikannya karena informasinya tetap berguna, tetapi jangan memilih prodi yang
          jelas tidak sesuai persyaratan jurusanmu.
        </p>
      </section>

      <section className="mt-10 border border-line bg-card p-6">
        <h2 className="font-display text-xl font-semibold">Ada metode yang ingin didiskusikan?</h2>
        <p className="mt-2 text-sm leading-6 text-ink/70">
          Tim kurasi menerima laporan data dan masukan metode. Gunakan tombol “Laporkan data yang tidak akurat”
          di halaman prodi, atau kirim masukan setelah melihat hasil.
        </p>
        <Link href="/katalog" className="btn btn-outline mt-4">Buka katalog</Link>
      </section>
    </div>
  );
}
