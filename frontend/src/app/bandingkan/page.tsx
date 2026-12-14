"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { clientApi } from "@/lib/api";
import { toggleCompare } from "@/lib/compare";
import type { ProgramDetail } from "@/lib/types";

function totalAdmissions(program: ProgramDetail) {
  const capacity = program.admissions.reduce((sum, row) => sum + (row.capacity ?? 0), 0);
  const applicants = program.admissions.reduce((sum, row) => sum + (row.applicants ?? 0), 0);
  return {
    capacity,
    applicants,
    ratio: capacity ? Math.round((applicants / capacity) * 10) / 10 : null,
  };
}

export default function ComparePage() {
  const [programs, setPrograms] = useState<ProgramDetail[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const slugs = (new URLSearchParams(window.location.search).get("p") ?? "")
      .split(",")
      .map((slug) => slug.trim())
      .filter(Boolean)
      .slice(0, 3);
    if (slugs.length === 0) {
      setLoading(false);
      return;
    }
    Promise.all(slugs.map((slug) => clientApi<ProgramDetail>(`/api/programs/${slug}`)))
      .then(setPrograms)
      .catch((err) => setError(err instanceof Error ? err.message : "Gagal memuat prodi"))
      .finally(() => setLoading(false));
  }, []);

  function remove(program: ProgramDetail) {
    toggleCompare({ slug: program.slug, name: program.name });
    setPrograms((current) => current.filter((item) => item.slug !== program.slug));
  }

  if (loading) {
    return <div className="container-page py-24 text-sm text-muted">Memuat perbandingan…</div>;
  }

  if (programs.length === 0) {
    return (
      <div className="container-page max-w-2xl py-24 text-center">
        <p className="eyebrow">Bandingkan</p>
        <h1 className="mt-3 font-display text-4xl font-semibold">Belum ada prodi yang dipilih.</h1>
        <p className="mt-3 text-sm leading-6 text-ink/70">
          Buka detail prodi dari katalog atau hasil rekomendasi, lalu tekan “Tambahkan ke perbandingan”.
        </p>
        <Link href="/katalog" className="btn btn-primary mt-6">Buka katalog</Link>
      </div>
    );
  }

  return (
    <div className="container-page py-12">
      <p className="eyebrow">Bandingkan</p>
      <h1 className="mt-3 font-display text-4xl font-semibold">Prodi pilihanmu, berdampingan.</h1>
      <p className="mt-3 max-w-xl text-sm leading-6 text-ink/70">
        Gunakan tabel ini untuk melihat perbedaan isi kuliah, minat yang dibutuhkan, dan data penerimaan.
      </p>
      {error ? <p className="mt-4 text-sm text-clay">{error}</p> : null}

      <div className="mt-8 overflow-x-auto border border-line bg-card">
        <table className="w-full min-w-[760px] text-sm">
          <thead>
            <tr className="border-b border-line align-top">
              <th className="w-40 p-4 text-left text-[10px] uppercase tracking-[0.14em] text-muted">Aspek</th>
              {programs.map((program) => (
                <th key={program.slug} className="p-4 text-left align-top">
                  <span className="tag">{program.jenjang}</span>
                  <Link href={`/prodi/${program.slug}`} className="mt-2 block font-display text-xl font-semibold leading-tight hover:text-clay">
                    {program.name}
                  </Link>
                  <span className="mt-1 block text-[11px] font-normal text-muted">{program.faculty}</span>
                  <button type="button" onClick={() => remove(program)} className="mt-2 text-[11px] text-clay underline underline-offset-2">
                    Hapus
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            <tr>
              <td className="p-4 text-xs font-semibold uppercase tracking-wider text-muted">Deskripsi</td>
              {programs.map((program) => (
                <td key={program.slug} className="p-4 text-xs leading-6 text-ink/75">{program.description}</td>
              ))}
            </tr>
            <tr>
              <td className="p-4 text-xs font-semibold uppercase tracking-wider text-muted">Mata kuliah</td>
              {programs.map((program) => (
                <td key={program.slug} className="p-4 text-xs">{program.semesters.reduce((sum, group) => sum + group.courses.length, 0)} mata kuliah</td>
              ))}
            </tr>
            <tr>
              <td className="p-4 text-xs font-semibold uppercase tracking-wider text-muted">Minat utama</td>
              {programs.map((program) => (
                <td key={program.slug} className="p-4 text-xs leading-6">
                  {program.riasec_detail.slice(0, 3).map((dimension) => `${dimension.name} (${dimension.value})`).join(", ")}
                </td>
              ))}
            </tr>
            <tr>
              <td className="p-4 text-xs font-semibold uppercase tracking-wider text-muted">Mapel relevan</td>
              {programs.map((program) => (
                <td key={program.slug} className="p-4 text-xs leading-6">
                  {program.relevant_subjects.slice(0, 4).map((subject) => subject.subject).join(", ")}
                </td>
              ))}
            </tr>
            <tr>
              <td className="p-4 text-xs font-semibold uppercase tracking-wider text-muted">Jurusan diterima</td>
              {programs.map((program) => (
                <td key={program.slug} className="p-4 text-xs leading-6">
                  {program.required_tracks.join(", ") || "—"}
                </td>
              ))}
            </tr>
            <tr>
              <td className="p-4 text-xs font-semibold uppercase tracking-wider text-muted">Daya tampung 2025</td>
              {programs.map((program) => {
                const totals = totalAdmissions(program);
                return (
                  <td key={program.slug} className="p-4 text-xs leading-6">
                    <span className="block tabular-nums">{totals.capacity} kursi</span>
                    <span className="block text-muted">{totals.applicants} peminat · rasio {totals.ratio ?? "—"}</span>
                  </td>
                );
              })}
            </tr>
            <tr>
              <td className="p-4 text-xs font-semibold uppercase tracking-wider text-muted">Prospek karier</td>
              {programs.map((program) => (
                <td key={program.slug} className="p-4 text-xs leading-6">{program.career_prospects.slice(0, 3).join(", ")}</td>
              ))}
            </tr>
            <tr>
              <td className="p-4" />
              {programs.map((program) => (
                <td key={program.slug} className="p-4">
                  <Link href={`/prodi/${program.slug}`} className="btn btn-outline !px-3 !py-2 text-xs">Detail prodi</Link>
                </td>
              ))}
            </tr>
          </tbody>
        </table>
      </div>

      <p className="mt-4 text-[11px] leading-5 text-muted">
        Angka penerimaan pada dataset demo bersifat ilustratif. Rasio dihitung dari total peminat ÷ total daya
        tampung tiga jalur dan tidak sama dengan peluang lolos.
      </p>
    </div>
  );
}
