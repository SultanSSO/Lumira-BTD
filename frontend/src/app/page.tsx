import Link from "next/link";

import { ProgramCard } from "@/components/ProgramCard";
import { serverGet } from "@/lib/api";
import type { ProgramCard as ProgramCardType } from "@/lib/types";

async function getPopular() {
  try {
    const data = await serverGet<{ items: ProgramCardType[]; total: number }>("/api/programs?limit=200");
    return data;
  } catch {
    return { items: [], total: 0 };
  }
}

const FEATURED = ["farmasi", "ilmu-komputer", "psikologi", "teknologi-pangan", "ilmu-hukum", "teknik-industri"];

const STEPS = [
  {
    number: "01",
    title: "Kenali dirimu",
    body: "Tes minat RIASEC dan kepribadian singkat. Hasilnya bukan label, tapi peta hal yang membuatmu betah belajar.",
  },
  {
    number: "02",
    title: "Baca isi kuliahnya",
    body: "Nilai ketertarikanmu pada 20 klaster topik yang diambil dari mata kuliah nyata di prodi UGM.",
  },
  {
    number: "03",
    title: "Lihat alasan di balik skor",
    body: "Lima prodi teratas, lengkap dengan alasan yang bisa kamu baca dan bawa ke diskusi dengan orang tua.",
  },
];

export default async function HomePage() {
  const { items, total } = await getPopular();
  const featured = FEATURED.map((slug) => items.find((item) => item.slug === slug)).filter(
    (item): item is ProgramCardType => Boolean(item),
  );
  const fallback = featured.length > 0 ? featured : items.slice(0, 6);
  const totalCourses = items.reduce((sum, item) => sum + item.course_count, 0);

  return (
    <div>
      <section className="border-b border-line">
        <div className="container-page grid gap-12 py-16 lg:grid-cols-[1.15fr_0.85fr] lg:items-center lg:py-24">
          <div>
            <p className="eyebrow">Untuk siswa kelas 12 · Gratis</p>
            <h1 className="mt-5 font-display text-[2.75rem] font-semibold leading-[1.05] tracking-tight sm:text-6xl">
              Pilih prodi dari <em className="font-normal italic text-clay">isi kuliahnya</em>, bukan dari gengsinya.
            </h1>
            <p className="mt-6 max-w-xl text-base leading-7 text-ink/70">
              Lumira membantumu mengenali minat dan kepribadian, lalu mencocokkannya dengan mata kuliah
              yang benar-benar akan kamu pelajari di {total || 55} program studi UGM. Setiap rekomendasi
              datang dengan alasannya.
            </p>
            <div className="mt-8 flex flex-wrap items-center gap-3">
              <Link href="/mulai" className="btn btn-primary">
                Mulai tes · ±20 menit
              </Link>
              <Link href="/katalog" className="btn btn-outline">
                Jelajahi katalog
              </Link>
            </div>
            <dl className="mt-12 grid max-w-lg grid-cols-3 gap-6 border-t border-line pt-6">
              <div>
                <dt className="text-[10px] font-semibold uppercase tracking-[0.14em] text-muted">Program studi</dt>
                <dd className="mt-1 font-display text-3xl font-semibold">{total || 55}</dd>
              </div>
              <div>
                <dt className="text-[10px] font-semibold uppercase tracking-[0.14em] text-muted">Mata kuliah</dt>
                <dd className="mt-1 font-display text-3xl font-semibold">{totalCourses ? totalCourses.toLocaleString("id-ID") : "2.090"}</dd>
              </div>
              <div>
                <dt className="text-[10px] font-semibold uppercase tracking-[0.14em] text-muted">Waktu tes</dt>
                <dd className="mt-1 font-display text-3xl font-semibold">20<span className="text-lg"> mnt</span></dd>
              </div>
            </dl>
          </div>

          <div className="relative">
            <div className="border border-ink bg-card p-6 shadow-lift">
              <p className="text-[10px] font-semibold uppercase tracking-[0.16em] text-muted">Contoh hasil</p>
              <div className="mt-4 flex items-baseline justify-between">
                <div>
                  <h2 className="font-display text-2xl font-semibold">Farmasi</h2>
                  <p className="text-xs text-muted">Fakultas Farmasi · S1</p>
                </div>
                <span className="font-display text-3xl font-semibold text-clay">87%</span>
              </div>
              <p className="mt-4 border-t border-line pt-4 text-sm leading-6 text-ink/75">
                “Minat Investigatif-mu kuat, nilai Kimia dan Biologi mendukung, dan kamu tertarik pada
                topik Kimia Organik dan Farmakologi.”
              </p>
              <div className="mt-5 grid grid-cols-2 gap-x-6 gap-y-3 text-xs">
                {[
                  ["Minat", 85],
                  ["Kepribadian", 86],
                  ["Akademik", 88],
                  ["Mata kuliah", 90],
                ].map(([label, value]) => (
                  <div key={String(label)}>
                    <div className="flex justify-between text-[10px] text-muted">
                      <span>{label}</span>
                      <span>{value}%</span>
                    </div>
                    <div className="mt-1 h-1 bg-mist">
                      <div className="h-full bg-sage" style={{ width: `${value}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <p className="mt-3 text-right text-[10px] uppercase tracking-[0.14em] text-muted">Ilustrasi tampilan hasil</p>
          </div>
        </div>
      </section>

      <section id="cara-kerja" className="border-b border-line bg-card">
        <div className="container-page py-16">
          <div className="max-w-2xl">
            <p className="eyebrow">Cara kerja</p>
            <h2 className="mt-4 font-display text-3xl font-semibold leading-tight sm:text-4xl">
              Tiga langkah, tanpa jargon psikologi.
            </h2>
          </div>
          <div className="mt-10 grid gap-8 md:grid-cols-3">
            {STEPS.map((step) => (
              <div key={step.number} className="border-t border-ink/20 pt-5">
                <span className="font-display text-sm text-clay">{step.number}</span>
                <h3 className="mt-3 font-display text-xl font-semibold">{step.title}</h3>
                <p className="mt-2 text-sm leading-6 text-ink/70">{step.body}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="border-b border-line">
        <div className="container-page py-16">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div className="max-w-2xl">
              <p className="eyebrow">Katalog</p>
              <h2 className="mt-4 font-display text-3xl font-semibold leading-tight sm:text-4xl">
                Baca dulu, baru memutuskan.
              </h2>
              <p className="mt-3 text-sm leading-6 text-ink/70">
                Setiap prodi memuat daftar mata kuliah per semester, profil minat, dan info jalur masuk.
                Tidak perlu login untuk membaca.
              </p>
            </div>
            <Link href="/katalog" className="text-sm font-semibold text-clay hover:text-clayDark">
              Lihat semua {total || 55} prodi →
            </Link>
          </div>
          <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {fallback.map((program) => (
              <ProgramCard key={program.slug} program={program} />
            ))}
          </div>
        </div>
      </section>

      <section className="bg-ink text-paper">
        <div className="container-page grid gap-10 py-16 lg:grid-cols-[1.2fr_0.8fr] lg:items-center">
          <div>
            <p className="text-[11px] font-semibold uppercase tracking-[0.18em] text-gold">Sebelum mulai</p>
            <h2 className="mt-4 font-display text-3xl font-semibold leading-tight sm:text-4xl">
              Rekomendasi ini panduan, bukan keputusan final.
            </h2>
            <p className="mt-4 max-w-xl text-sm leading-7 text-paper/70">
              Skor kecocokan membantu kamu mempersempit pilihan. Keputusan tetap milikmu, dengan masukan
              guru BK, orang tua, dan informasi resmi dari UGM. Kami tidak memprediksi peluang lolos seleksi.
            </p>
          </div>
          <div className="flex flex-col gap-3 sm:flex-row lg:justify-end">
            <Link href="/mulai" className="btn bg-paper text-ink hover:bg-mist">
              Mulai tes sekarang
            </Link>
            <Link href="/tentang" className="btn border border-paper/30 text-paper hover:bg-paper/10">
              Tentang metode
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
