import Link from "next/link";

export function SiteFooter() {
  return (
    <footer className="mt-24 border-t border-line bg-card">
      <div className="container-page py-12">
        <div className="grid gap-10 md:grid-cols-[1.4fr_1fr_1fr]">
          <div>
            <div className="flex items-center gap-3">
              <span className="flex h-8 w-8 items-center justify-center bg-ink font-display text-base text-paper">L</span>
              <span className="font-display text-lg font-semibold">Lumira</span>
            </div>
            <p className="mt-4 max-w-sm text-sm leading-6 text-muted">
              Panduan independen untuk mengenali isi perkuliahan dan menemukan program studi UGM yang paling
              sesuai dengan minat, kepribadian, nilai, dan ketertarikanmu pada mata kuliah.
            </p>
            <p className="mt-4 max-w-sm text-xs leading-5 text-muted">
              Lumira bukan situs resmi Universitas Gadjah Mada dan tidak berafiliasi dengan UGM. Selalu
              verifikasi informasi ke sumber resmi sebelum mengambil keputusan.
            </p>
          </div>

          <div>
            <p className="eyebrow">Jelajahi</p>
            <ul className="mt-4 space-y-2 text-sm text-ink/75">
              <li><Link className="hover:text-clay" href="/katalog">Katalog prodi</Link></li>
              <li><Link className="hover:text-clay" href="/mulai">Mulai tes</Link></li>
              <li><Link className="hover:text-clay" href="/hasil">Hasil rekomendasi</Link></li>
              <li><Link className="hover:text-clay" href="/riwayat">Riwayat</Link></li>
            </ul>
          </div>

          <div>
            <p className="eyebrow">Informasi</p>
            <ul className="mt-4 space-y-2 text-sm text-ink/75">
              <li><Link className="hover:text-clay" href="/privasi">Kebijakan privasi</Link></li>
              <li><Link className="hover:text-clay" href="/syarat">Syarat penggunaan</Link></li>
              <li><Link className="hover:text-clay" href="/akun">Kelola akun</Link></li>
            </ul>
            <p className="mt-6 text-xs leading-5 text-muted">
              Sumber data: situs resmi UGM, fakultas, dan portal SNPMB. Dataset demo perlu diverifikasi
              sebelum rilis publik.
            </p>
          </div>
        </div>

        <div className="mt-10 flex flex-col justify-between gap-3 border-t border-line pt-6 text-xs text-muted sm:flex-row">
          <span>© 2026 Lumira. Proyek MVP, gratis, dan tanpa iklan.</span>
          <span>Dibuat di Yogyakarta. Bahasa Indonesia.</span>
        </div>
      </div>
    </footer>
  );
}
