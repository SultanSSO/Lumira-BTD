import { notFound } from "next/navigation";
import Link from "next/link";

import { CompareToggle } from "@/components/CompareToggle";
import { ReportData } from "@/components/ReportData";
import { RiasecBars } from "@/components/RiasecBars";
import { ApiError, serverGet } from "@/lib/api";
import type { ProgramDetail } from "@/lib/types";

export const dynamic = "force-dynamic";

const RUMPUN_LABEL: Record<string, string> = {
  saintek: "Saintek",
  soshum: "Soshum",
  vokasi: "Vokasi",
};

const CONFIDENCE_LABEL: Record<string, string> = {
  seed: "Data seed, belum diverifikasi",
  manual: "Input manual",
  verified: "Data terverifikasi",
};

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  try {
    const program = await serverGet<ProgramDetail>(`/api/programs/${slug}`);
    return {
      title: `${program.name} (${program.jenjang})`,
      description: program.description,
    };
  } catch {
    return { title: "Prodi tidak ditemukan" };
  }
}

export default async function ProgramPage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  let program: ProgramDetail;
  try {
    program = await serverGet<ProgramDetail>(`/api/programs/${slug}`);
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) notFound();
    throw error;
  }

  const maxSubjectWeight = Math.max(...program.relevant_subjects.map((item) => Number(item.weight)), 1);
  const isSeed = program.data_confidence !== "verified";

  return (
    <div>
      <div className="border-b border-line bg-card">
        <div className="container-page py-10">
          <nav className="flex flex-wrap items-center gap-2 text-xs text-muted">
            <Link href="/katalog" className="hover:text-clay">Katalog</Link>
            <span>/</span>
            <span>{program.faculty}</span>
            <span>/</span>
            <span className="text-ink/70">{program.name}</span>
          </nav>

          <div className="mt-6 flex flex-wrap items-start justify-between gap-8">
            <div className="max-w-3xl">
              <div className="flex flex-wrap items-center gap-2">
                <span className="tag">{program.jenjang}</span>
                <span className="tag">{RUMPUN_LABEL[program.rumpun] ?? program.rumpun}</span>
                {isSeed ? <span className="tag !border-clay/30 !text-clay">Data demo</span> : null}
              </div>
              <h1 className="mt-4 font-display text-4xl font-semibold leading-tight sm:text-5xl">
                {program.name}
              </h1>
              <p className="mt-2 text-sm font-medium text-clay">{program.faculty}</p>
              <p className="mt-4 max-w-2xl text-base leading-7 text-ink/70">{program.description}</p>
            </div>

            <div className="w-full max-w-xs border border-line bg-paper p-4 text-xs leading-6 text-muted">
              <p>
                <span className="font-semibold text-ink">Terakhir diperbarui:</span>{" "}
                {program.data_updated_at || "belum tercatat"}
              </p>
              <p className="mt-1">
                <span className="font-semibold text-ink">Status data:</span>{" "}
                {CONFIDENCE_LABEL[program.data_confidence] ?? program.data_confidence}
              </p>
              <p className="mt-1">
                <span className="font-semibold text-ink">Jenjang:</span> {program.jenjang}
              </p>
              {program.official_url ? (
                <a
                  href={program.official_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="mt-2 inline-block font-semibold text-clay hover:text-clayDark"
                >
                  Situs resmi prodi →
                </a>
              ) : (
                <p className="mt-2 text-[11px]">Tautan resmi belum tersedia di dataset.</p>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="container-page grid gap-12 py-12 lg:grid-cols-[minmax(0,1fr)_340px]">
        <div>
          <section>
            <div className="flex flex-wrap items-end justify-between gap-3">
              <div>
                <p className="eyebrow">Kurikulum</p>
                <h2 className="mt-2 font-display text-3xl font-semibold">Mata kuliah per semester</h2>
              </div>
              <span className="text-xs text-muted">{program.semesters.reduce((sum, group) => sum + group.courses.length, 0)} mata kuliah</span>
            </div>
            <p className="mt-3 max-w-2xl text-sm leading-6 text-ink/70">
              Gambaran susunan mata kuliah dari data kurikulum prodi. Nama dan urutan dapat berubah mengikuti
              kurikulum terbaru fakultas.
            </p>

            <div className="mt-8 border-t border-line">
              {program.semesters.map((group) => (
                <details key={group.semester} open={group.semester === 1} className="group border-b border-line">
                  <summary className="flex cursor-pointer list-none items-center justify-between gap-4 py-4 marker:hidden">
                    <span className="flex items-center gap-3">
                      <span className="flex h-8 w-8 items-center justify-center bg-mist font-display text-sm font-semibold">
                        {group.semester}
                      </span>
                      <span className="font-display text-lg font-semibold">Semester {group.semester}</span>
                    </span>
                    <span className="flex items-center gap-3 text-xs text-muted">
                      {group.courses.length} mata kuliah
                      <span className="transition-transform group-open:rotate-45">+</span>
                    </span>
                  </summary>
                  <ul className="pb-4">
                    {group.courses.map((course) => (
                      <li
                        key={`${group.semester}-${course.name}`}
                        className="flex flex-wrap items-center justify-between gap-2 border-t border-line/70 px-1 py-2.5 text-sm"
                      >
                        <span className="flex flex-wrap items-center gap-2">
                          <span className="text-ink/85">{course.name}</span>
                          <span className="text-[10px] uppercase tracking-wider text-muted">{course.cluster_name}</span>
                        </span>
                        <span className="tabular-nums text-xs text-muted">{course.credits} sks</span>
                      </li>
                    ))}
                  </ul>
                </details>
              ))}
            </div>
          </section>

          <section className="mt-14">
            <p className="eyebrow">Setelah lulus</p>
            <h2 className="mt-2 font-display text-3xl font-semibold">Prospek karier</h2>
            <div className="mt-5 flex flex-wrap gap-2">
              {program.career_prospects.map((career) => (
                <span key={career} className="border border-line bg-card px-3 py-1.5 text-sm text-ink/75">
                  {career}
                </span>
              ))}
            </div>
            <p className="mt-4 max-w-2xl text-xs leading-5 text-muted">
              Daftar ini merupakan gambaran umum, bukan jaminan pekerjaan. Sebagian profesi memerlukan
              pendidikan lanjutan atau uji kompetensi.
            </p>
          </section>

          <section className="mt-14 border border-line bg-card p-6">
            <h2 className="font-display text-2xl font-semibold">Cocok untuk jurusan apa?</h2>
            <div className="mt-4 grid gap-6 sm:grid-cols-2">
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.12em] text-muted">SMA/MA</p>
                <p className="mt-1 text-sm leading-6 text-ink/75">
                  {program.required_tracks.length > 0
                    ? program.required_tracks.join(", ")
                    : "Tidak ada batasan jurusan yang tercatat."}
                </p>
              </div>
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.12em] text-muted">SMK</p>
                <p className="mt-1 text-sm leading-6 text-ink/75">
                  {program.smk_jurusan.length > 0
                    ? program.smk_jurusan.join(", ")
                    : "Belum ada data jurusan SMK yang spesifik. Cek ketentuan resmi."}
                </p>
              </div>
            </div>
            <p className="mt-4 text-xs leading-5 text-muted">
              Persyaratan jurusan dapat berbeda per jalur masuk dan tahun. Selalu cek pengumuman resmi SNPMB
              dan UGM.
            </p>
          </section>
        </div>

        <aside className="space-y-6">
          <div className="border border-line bg-card p-5">
            <h2 className="font-display text-xl font-semibold">Profil minat prodi</h2>
            <p className="mt-1 text-xs leading-5 text-muted">Gambaran kecenderungan minat RIASEC prodi ini.</p>
            <div className="mt-5">
              <RiasecBars values={program.riasec} />
            </div>
          </div>

          <div className="border border-line bg-card p-5">
            <h2 className="font-display text-xl font-semibold">Mapel yang relevan</h2>
            <p className="mt-1 text-xs leading-5 text-muted">Semakin tinggi bobot, semakin penting nilai mapel ini.</p>
            <ul className="mt-4 space-y-3">
              {program.relevant_subjects.map((item) => (
                <li key={item.subject}>
                  <div className="flex justify-between text-xs text-ink/75">
                    <span>{item.subject}</span>
                    <span className="tabular-nums text-muted">×{Number(item.weight).toFixed(1)}</span>
                  </div>
                  <div className="mt-1 h-1 w-full bg-mist">
                    <div className="h-full bg-gold" style={{ width: `${(Number(item.weight) / maxSubjectWeight) * 100}%` }} />
                  </div>
                </li>
              ))}
            </ul>
          </div>

          <div className="border border-line bg-card p-5">
            <h2 className="font-display text-xl font-semibold">Jalur masuk & keketatan</h2>
            <p className="mt-1 text-xs leading-5 text-muted">
              Data {program.admissions[0]?.year ?? 2025}. Rasio = peminat ÷ daya tampung.
            </p>
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b border-line text-left text-[10px] uppercase tracking-wider text-muted">
                    <th className="pb-2">Jalur</th>
                    <th className="pb-2 text-right">Tampung</th>
                    <th className="pb-2 text-right">Peminat</th>
                    <th className="pb-2 text-right">Rasio</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-line/70">
                  {program.admissions.map((row) => (
                    <tr key={`${row.year}-${row.jalur}`}>
                      <td className="py-2 font-medium">{row.jalur}</td>
                      <td className="py-2 text-right tabular-nums">{row.capacity ?? "—"}</td>
                      <td className="py-2 text-right tabular-nums">{row.applicants ?? "—"}</td>
                      <td className="py-2 text-right tabular-nums">{row.ratio ?? "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="mt-3 border-t border-line pt-3 text-[11px] leading-5 text-clay">
              Angka penerimaan pada dataset demo bersifat ilustratif. Verifikasi ke portal SNPMB/UGM.
            </p>
          </div>

          <div className="border border-line bg-card p-5">
            <h2 className="font-display text-xl font-semibold">Bandingkan</h2>
            <p className="mt-1 text-xs leading-5 text-muted">Simpan prodi ini untuk dibandingkan dengan maksimal dua prodi lain.</p>
            <div className="mt-4">
              <CompareToggle slug={program.slug} name={program.name} />
            </div>
          </div>

          <div className="border border-line bg-card p-5">
            <h2 className="font-display text-xl font-semibold">Ada data yang salah?</h2>
            <p className="mt-1 text-xs leading-5 text-muted">
              Bantu kami menjaga kualitas data prodi. Laporan akan masuk ke antrean kurasi.
            </p>
            <div className="mt-3">
              <ReportData slug={program.slug} />
            </div>
          </div>

          <p className="text-[11px] leading-5 text-muted">
            Lumira adalah proyek independen dan tidak berafiliasi resmi dengan Universitas Gadjah Mada.
            Nama prodi dan fakultas digunakan untuk keperluan informasi publik.
          </p>
        </aside>
      </div>
    </div>
  );
}
