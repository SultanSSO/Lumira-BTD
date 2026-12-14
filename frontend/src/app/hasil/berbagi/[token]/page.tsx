import Link from "next/link";
import { notFound } from "next/navigation";

import { ApiError, serverGet } from "@/lib/api";
import type { Recommendation } from "@/lib/types";

export const dynamic = "force-dynamic";

export const metadata = { title: "Hasil yang dibagikan" };

export default async function SharedResultPage({ params }: { params: Promise<{ token: string }> }) {
  const { token } = await params;
  let data: { created_at: string; result: Recommendation };
  try {
    data = await serverGet(`/api/share/${token}`);
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) notFound();
    throw error;
  }

  return (
    <div className="container-page max-w-3xl py-12">
      <p className="eyebrow">Hasil yang dibagikan</p>
      <h1 className="mt-3 font-display text-4xl font-semibold leading-tight">Lima prodi yang paling sejalan.</h1>
      <p className="mt-3 text-xs text-muted">
        Dihitung {new Date(data.created_at).toLocaleString("id-ID", { dateStyle: "long", timeStyle: "short" })}.
        Tautan ini tidak memuat nama, sekolah, atau nilai rapor.
      </p>

      <div className="mt-8 divide-y divide-line border-y border-line">
        {data.result.items.map((item, index) => (
          <div key={item.program.slug} className="py-6">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div className="flex gap-4">
                <span className="font-display text-2xl text-line">{String(index + 1).padStart(2, "0")}</span>
                <div>
                  <h2 className="font-display text-xl font-semibold">
                    <Link href={`/prodi/${item.program.slug}`} className="hover:text-clay">{item.program.name}</Link>
                  </h2>
                  <p className="mt-1 text-xs text-muted">{item.program.faculty} · {item.program.jenjang}</p>
                  <p className="mt-2 max-w-xl text-xs leading-6 text-ink/70">
                    {(() => {
                      const first = item.reasons[0];
                      if (!first) return "";
                      return typeof first === "string" ? first : first.text;
                    })()}
                  </p>
                </div>
              </div>
              <span className="font-display text-2xl font-semibold text-clay">{item.percent}%</span>
            </div>
          </div>
        ))}
      </div>

      <p className="mt-6 text-[11px] leading-5 text-muted">
        Kecocokan bukan prediksi peluang lolos seleksi. Lumira adalah proyek independen yang tidak
        berafiliasi resmi dengan UGM.
      </p>

      <div className="mt-8 border border-line bg-card p-6">
        <h2 className="font-display text-xl font-semibold">Ingin tahu hasilmu sendiri?</h2>
        <p className="mt-2 text-sm leading-6 text-ink/70">
          Tes minat, kepribadian, dan preferensi mata kuliah memakan waktu sekitar 20 menit.
        </p>
        <Link href="/mulai" className="btn btn-primary mt-4">Mulai tes</Link>
      </div>
    </div>
  );
}
