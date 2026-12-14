"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { clientApi } from "@/lib/api";

interface HistoryItem {
  id: number;
  created_at: string;
  top: { slug: string; name: string; percent: number }[];
}

interface TestHistory {
  kind: string;
  completed_at: string | null;
  scores: Record<string, unknown> | null;
  attempts: number;
  previous: { completed_at: string | null; scores: Record<string, unknown> }[];
}

const KIND_LABEL: Record<string, string> = {
  riasec: "Tes minat (RIASEC)",
  bigfive: "Tes kepribadian (Big Five)",
  clusters: "Preferensi mata kuliah",
};

export default function RiwayatPage() {
  const router = useRouter();
  const [runs, setRuns] = useState<HistoryItem[]>([]);
  const [tests, setTests] = useState<TestHistory[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([
      clientApi<{ items: HistoryItem[] }>("/api/recommendations/history"),
      clientApi<{ tests: TestHistory[] }>("/api/tests/history"),
    ])
      .then(([runsData, testsData]) => {
        setRuns(runsData.items);
        setTests(testsData.tests);
      })
      .catch((err) => {
        if (err instanceof Error && "status" in err && (err as { status?: number }).status === 401) {
          router.replace("/masuk");
          return;
        }
        setError(err instanceof Error ? err.message : "Gagal memuat riwayat");
      })
      .finally(() => setLoading(false));
  }, [router]);

  if (loading) {
    return <div className="container-page py-24 text-sm text-muted">Memuat riwayat…</div>;
  }

  return (
    <div className="container-page py-12">
      <p className="eyebrow">Riwayat</p>
      <h1 className="mt-3 font-display text-4xl font-semibold leading-tight sm:text-5xl">Jejak tes dan rekomendasimu.</h1>
      <p className="mt-3 max-w-xl text-sm leading-6 text-ink/70">
        Setiap kali kamu mengulang tes atau menghitung ulang rekomendasi, hasil sebelumnya tetap tersimpan di sini.
      </p>

      {error ? <p className="mt-6 border border-clay/30 bg-clay/5 px-4 py-3 text-sm text-clay">{error}</p> : null}

      <section className="mt-10">
        <h2 className="font-display text-2xl font-semibold">Hasil tes</h2>
        {tests.length === 0 ? (
          <p className="mt-3 text-sm text-muted">Belum ada tes yang diselesaikan. <Link href="/mulai" className="text-clay underline underline-offset-4">Mulai sekarang</Link>.</p>
        ) : (
          <div className="mt-4 grid gap-4 md:grid-cols-3">
            {tests.map((test) => (
              <div key={test.kind} className="card p-5">
                <div className="flex items-start justify-between gap-3">
                  <h3 className="font-display text-lg font-semibold leading-tight">{KIND_LABEL[test.kind] ?? test.kind}</h3>
                  <span className="tag">{test.attempts}×</span>
                </div>
                <p className="mt-2 text-xs text-muted">
                  {test.completed_at
                    ? `Terakhir: ${new Date(test.completed_at).toLocaleDateString("id-ID", { dateStyle: "medium" })}`
                    : "Belum selesai"}
                </p>
                {test.scores && test.kind === "riasec" && typeof test.scores.code === "string" ? (
                  <p className="mt-3 border-t border-line pt-3 text-sm">
                    Kode Holland: <span className="font-display text-lg font-semibold text-clay">{test.scores.code}</span>
                  </p>
                ) : null}
                {test.scores && test.kind === "clusters" && Array.isArray(test.scores.top_clusters) ? (
                  <p className="mt-3 border-t border-line pt-3 text-xs leading-5 text-ink/70">
                    Klaster tertinggi: {(test.scores.top_clusters as string[]).slice(0, 3).join(", ")}
                  </p>
                ) : null}
                <Link href={`/tes/${test.kind}`} className="mt-4 inline-block text-xs font-semibold text-clay hover:text-clayDark">
                  Ulangi tes →
                </Link>
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="mt-14">
        <h2 className="font-display text-2xl font-semibold">Rekomendasi</h2>
        {runs.length === 0 ? (
          <p className="mt-3 text-sm text-muted">Belum ada rekomendasi yang dihitung.</p>
        ) : (
          <div className="mt-4 divide-y divide-line border-y border-line">
            {runs.map((run) => (
              <div key={run.id} className="flex flex-wrap items-center justify-between gap-4 py-4">
                <div>
                  <p className="text-sm font-medium">
                    {new Date(run.created_at).toLocaleString("id-ID", { dateStyle: "long", timeStyle: "short" })}
                  </p>
                  <p className="mt-1 text-xs text-muted">
                    {run.top.map((item) => `${item.name} ${item.percent}%`).join(" · ")}
                  </p>
                </div>
                <Link href={`/hasil?run=${run.id}`} className="text-xs font-semibold text-clay hover:text-clayDark">
                  Lihat detail →
                </Link>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
