import Link from "next/link";

export default function NotFound() {
  return (
    <div className="container-page flex min-h-[60vh] max-w-2xl flex-col justify-center py-20">
      <p className="eyebrow">404</p>
      <h1 className="mt-3 font-display text-4xl font-semibold">Halaman tidak ditemukan.</h1>
      <p className="mt-3 text-sm leading-6 text-ink/70">
        Mungkin tautannya salah, atau prodi yang kamu cari belum ada di katalog demo.
      </p>
      <div className="mt-6 flex flex-wrap gap-3">
        <Link href="/" className="btn btn-primary">Kembali ke beranda</Link>
        <Link href="/katalog" className="btn btn-outline">Buka katalog</Link>
      </div>
    </div>
  );
}
