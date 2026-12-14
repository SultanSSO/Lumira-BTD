"use client";

import { useRouter, useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";

import { ProgramCard } from "@/components/ProgramCard";
import type { ProgramCard as ProgramCardType } from "@/lib/types";

interface Facets {
  faculties: string[];
  jenjang: string[];
  rumpun: string[];
  total: number;
}

export function KatalogClient() {
  const params = useSearchParams();
  const router = useRouter();

  const [items, setItems] = useState<ProgramCardType[]>([]);
  const [facets, setFacets] = useState<Facets | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const q = params.get("q") ?? "";
  const faculty = params.get("faculty") ?? "";
  const jenjang = params.get("jenjang") ?? "";
  const rumpun = params.get("rumpun") ?? "";

  const [query, setQuery] = useState(q);

  useEffect(() => {
    setQuery(q);
  }, [q]);

  useEffect(() => {
    fetch("/api/programs/facets")
      .then((response) => response.json())
      .then(setFacets)
      .catch(() => setFacets(null));
  }, []);

  useEffect(() => {
    const search = new URLSearchParams();
    if (q) search.set("q", q);
    if (faculty) search.set("faculty", faculty);
    if (jenjang) search.set("jenjang", jenjang);
    if (rumpun) search.set("rumpun", rumpun);
    search.set("limit", "200");
    setLoading(true);
    setError("");
    fetch(`/api/programs?${search.toString()}`)
      .then(async (response) => {
        if (!response.ok) throw new Error("Gagal memuat katalog");
        return response.json();
      })
      .then((data) => setItems(data.items))
      .catch(() => setError("Katalog sedang tidak dapat dimuat. Coba muat ulang halaman."))
      .finally(() => setLoading(false));
  }, [q, faculty, jenjang, rumpun]);

  function update(next: Record<string, string>) {
    const search = new URLSearchParams(params.toString());
    Object.entries(next).forEach(([key, value]) => {
      if (value) search.set(key, value);
      else search.delete(key);
    });
    router.replace(`/katalog?${search.toString()}`, { scroll: false });
  }

  const activeFilters = useMemo(
    () => [q, faculty, jenjang, rumpun].filter(Boolean).length,
    [q, faculty, jenjang, rumpun],
  );

  return (
    <div className="container-page py-12">
      <div className="max-w-2xl">
        <p className="eyebrow">Katalog</p>
        <h1 className="mt-4 font-display text-4xl font-semibold leading-tight sm:text-5xl">
          Semua prodi UGM, dengan isi kuliahnya.
        </h1>
        <p className="mt-4 text-sm leading-7 text-ink/70">
          {facets?.total ?? 55} program sarjana dan sarjana terapan. Katalog dapat dibaca tanpa login.
          Data bertanda ilustratif masih dalam proses verifikasi.
        </p>
      </div>

      <div className="mt-10 border border-line bg-card">
        <form
          onSubmit={(event) => {
            event.preventDefault();
            update({ q: query.trim() });
          }}
          className="flex flex-col gap-3 border-b border-line p-4 sm:flex-row sm:items-center"
        >
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Cari prodi, fakultas, atau kata kunci…"
            className="field flex-1"
            aria-label="Cari program studi"
          />
          <button type="submit" className="btn btn-primary !py-2.5">
            Cari
          </button>
          {activeFilters > 0 ? (
            <button
              type="button"
              onClick={() => router.replace("/katalog")}
              className="text-xs font-medium text-clay hover:text-clayDark"
            >
              Reset filter
            </button>
          ) : null}
        </form>

        <div className="grid gap-4 p-4 md:grid-cols-3">
          <div>
            <label className="label" htmlFor="filter-faculty">Fakultas</label>
            <select
              id="filter-faculty"
              className="field"
              value={faculty}
              onChange={(event) => update({ faculty: event.target.value })}
            >
              <option value="">Semua fakultas</option>
              {facets?.faculties.map((item) => (
                <option key={item} value={item}>{item}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="label" htmlFor="filter-jenjang">Jenjang</label>
            <select
              id="filter-jenjang"
              className="field"
              value={jenjang}
              onChange={(event) => update({ jenjang: event.target.value })}
            >
              <option value="">Semua jenjang</option>
              <option value="S1">S1 (Sarjana)</option>
              <option value="D4">D4 (Sarjana Terapan)</option>
            </select>
          </div>
          <div>
            <label className="label" htmlFor="filter-rumpun">Rumpun</label>
            <select
              id="filter-rumpun"
              className="field"
              value={rumpun}
              onChange={(event) => update({ rumpun: event.target.value })}
            >
              <option value="">Semua rumpun</option>
              <option value="saintek">Saintek</option>
              <option value="soshum">Soshum</option>
              <option value="vokasi">Vokasi</option>
            </select>
          </div>
        </div>
      </div>

      <div className="mt-6 flex items-center justify-between text-xs text-muted">
        <span>{loading ? "Memuat…" : `${items.length} prodi ditemukan`}</span>
        <span>Klik prodi untuk detail mata kuliah</span>
      </div>

      {error ? (
        <p className="mt-6 border border-clay/30 bg-clay/5 px-4 py-3 text-sm text-clay">{error}</p>
      ) : null}

      <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {items.map((program) => (
          <ProgramCard key={program.slug} program={program} />
        ))}
      </div>

      {!loading && items.length === 0 && !error ? (
        <div className="mt-10 border border-line bg-card p-10 text-center">
          <p className="font-display text-xl font-semibold">Tidak ada prodi yang cocok.</p>
          <p className="mt-2 text-sm text-muted">Coba kata kunci lain atau hapus beberapa filter.</p>
        </div>
      ) : null}

    </div>
  );
}
