"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { ScoreBar } from "@/components/ScoreBar";
import { clientApi } from "@/lib/api";
import type { Recommendation } from "@/lib/types";

const BANDS = [
  { min: 80, label: "Sangat cocok", note: "Banyak sinyal sejalan." },
  { min: 70, label: "Cocok", note: "Ada beberapa kesesuaian kuat." },
  { min: 60, label: "Cukup cocok", note: "Ada sinyal yang perlu dipertimbangkan." },
  { min: 0, label: "Perlu ditimbang", note: "Banyak aspek belum sejalan." },
];

function band(percent: number) {
  return BANDS.find((item) => percent >= item.min) ?? BANDS[BANDS.length - 1];
}

export default function ResultPage() {
  const router = useRouter();
  const [result, setResult] = useState<Recommendation | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [rating, setRating] = useState<number | null>(null);
  const [comment, setComment] = useState("");
  const [feedbackSent, setFeedbackSent] = useState(false);
  const [shareUrl, setShareUrl] = useState("");
  const [sharing, setSharing] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    const runId = new URLSearchParams(window.location.search).get("run");
    const target = runId ? `/api/recommendations/${runId}` : "/api/recommendations/latest";
    clientApi<Recommendation>(target)
      .then(setResult)
      .catch(async (err) => {
        if (err instanceof Error && err.message.includes("Belum ada")) {
          try {
            const fresh = await clientApi<Recommendation>("/api/recommendations", { method: "POST" });
            setResult(fresh);
            return;
          } catch (createError) {
            setError(createError instanceof Error ? createError.message : "Gagal menghitung rekomendasi");
            return;
          }
        }
        if (err instanceof Error && "status" in err && (err as { status?: number }).status === 401) {
          router.replace("/masuk");
          return;
        }
        setError(err instanceof Error ? err.message : "Gagal memuat hasil");
      })
      .finally(() => setLoading(false));
  }, [router]);

  async function submitFeedback() {
    if (!rating || !result) return;
    try {
      await clientApi("/api/feedback", {
        method: "POST",
        body: JSON.stringify({ rating, comment, run_id: result.id }),
      });
      setFeedbackSent(true);
    } catch {
      setFeedbackSent(false);
    }
  }

  async function share() {
    if (!result) return;
    setSharing(true);
    try {
      const data = await clientApi<{ url: string }>(`/api/recommendations/${result.id}/share`, { method: "POST" });
      const absolute = `${window.location.origin}${data.url}`;
      setShareUrl(absolute);
      await navigator.clipboard?.writeText(absolute).catch(() => undefined);
      setCopied(true);
    } catch {
      setError("Gagal membuat tautan berbagi");
    } finally {
      setSharing(false);
    }
  }

  if (loading) {
    return <div className="container-page py-24 text-sm text-muted">Menghitung rekomendasi…</div>;
  }

  if (error || !result) {
    return (
      <div className="container-page max-w-2xl py-20">
        <p className="eyebrow">Hasil</p>
        <h1 className="mt-3 font-display text-3xl font-semibold">Hasil belum bisa ditampilkan.</h1>
        <p className="mt-3 text-sm leading-6 text-ink/70">{error || "Selesaikan tes terlebih dahulu."}</p>
        <div className="mt-6 flex gap-3">
          <Link href="/mulai" className="btn btn-primary">Lengkapi profil dan tes</Link>
          <Link href="/katalog" className="btn btn-outline">Baca katalog</Link>
        </div>
      </div>
    );
  }

  const top = result.items[0];

  return (
    <div className="container-page py-10">
      <div className="flex flex-wrap items-end justify-between gap-6 border-b border-line pb-8">
        <div>
          <p className="eyebrow">Hasil rekomendasi</p>
          <h1 className="mt-3 max-w-2xl font-display text-4xl font-semibold leading-tight sm:text-5xl">
            Lima prodi yang paling sejalan denganmu.
          </h1>
          <p className="mt-3 text-xs text-muted">
            Dihitung dari {result.total_programs} prodi · {new Date(result.created_at).toLocaleString("id-ID", { dateStyle: "long", timeStyle: "short" })}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button type="button" onClick={share} disabled={sharing} className="btn btn-outline !py-2.5 text-xs">
            {sharing ? "Menyiapkan…" : copied ? "Tautan disalin ✓" : "Bagikan hasil"}
          </button>
          <Link href="/mulai" className="btn btn-ghost !py-2.5 text-xs">Perbarui profil</Link>
        </div>
      </div>

      {shareUrl ? (
        <p className="mt-4 border border-sage/30 bg-sage/10 px-4 py-2 text-xs text-sage">
          Tautan publik (tanpa nilai rapor): <span className="break-all">{shareUrl}</span>
        </p>
      ) : null}

      {result.missing_tests.length > 0 ? (
        <div className="mt-6 border border-gold/40 bg-gold/10 px-4 py-3 text-xs leading-5 text-ink/75">
          Sebagian tes belum selesai, jadi bobotnya belum dihitung penuh.{" "}
          <Link href="/mulai" className="font-semibold underline underline-offset-2">Lengkapi tes</Link> untuk hasil
          yang lebih akurat.
        </div>
      ) : null}

      <p className="mt-6 border border-line bg-card px-4 py-3 text-[11px] leading-5 text-muted">
        Dataset prodi pada versi demo masih berupa seed dan angka penerimaan bersifat ilustratif. Buka detail
        prodi untuk melihat status data, dan verifikasi ke sumber resmi sebelum memutuskan.
      </p>

      <div className="mt-8 grid gap-5">
        {result.items.map((item, index) => {
          const itemBand = band(item.percent);
          return (
            <article key={item.program.slug} className="card p-6 sm:p-7">
              <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_300px]">
                <div>
                  <div className="flex flex-wrap items-start justify-between gap-4">
                    <div className="flex gap-4">
                      <span className="font-display text-3xl font-semibold text-line">{String(index + 1).padStart(2, "0")}</span>
                      <div>
                        <h2 className="font-display text-2xl font-semibold leading-tight">
                          <Link href={`/prodi/${item.program.slug}`} className="hover:text-clay">
                            {item.program.name}
                          </Link>
                        </h2>
                        <p className="mt-1 text-xs text-muted">
                          {item.program.faculty} · {item.program.jenjang}
                        </p>
                      </div>
                    </div>
                    <div className="text-right">
                      <span className="font-display text-3xl font-semibold text-clay">{item.percent}%</span>
                      <p className="text-[10px] font-semibold uppercase tracking-[0.12em] text-muted">{itemBand.label}</p>
                    </div>
                  </div>

                  <p className="mt-3 text-xs leading-5 text-muted">{itemBand.note}</p>

                  {!item.eligible ? (
                    <p className="mt-4 border-l-2 border-gold bg-gold/10 px-3 py-2 text-xs leading-5 text-ink/75">
                      <span className="font-semibold">Catatan kelayakan: </span>
                      {item.eligibility_note}
                    </p>
                  ) : null}

                  <ul className="mt-5 space-y-2.5 border-t border-line pt-4">
                    {item.reasons.map((reason, reasonIndex) => {
                      const text = typeof reason === "string" ? reason : reason.text;
                      return (
                        <li key={`${reasonIndex}-${text.slice(0, 12)}`} className="flex gap-3 text-sm leading-6 text-ink/80">
                          <span className="mt-2 h-1 w-1 shrink-0 bg-clay" />
                          {text}
                        </li>
                      );
                    })}
                  </ul>

                  {item.data_notes.length > 0 ? (
                    <ul className="mt-4 space-y-1 text-[11px] leading-5 text-muted">
                      {item.data_notes.map((note) => (
                        <li key={note}>· {note}</li>
                      ))}
                    </ul>
                  ) : null}
                </div>

                <div className="border-t border-line pt-5 lg:border-l lg:border-t-0 lg:pl-6 lg:pt-0">
                  <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-muted">Rincian skor</p>
                  <div className="mt-4 space-y-3.5">
                    {Object.entries(item.components).map(([key, component]) => (
                      <ScoreBar key={key} label={component.label} score={component.score} weight={component.weight} />
                    ))}
                  </div>
                  <Link
                    href={`/prodi/${item.program.slug}`}
                    className="btn btn-outline mt-5 w-full !py-2 text-xs"
                  >
                    Lihat mata kuliah & jalur masuk
                  </Link>
                </div>
              </div>
            </article>
          );
        })}
      </div>

      <div className="mt-10 grid gap-5 md:grid-cols-2">
        <div className="card p-6">
          <h2 className="font-display text-xl font-semibold">Apakah rekomendasi ini membantu?</h2>
          <p className="mt-1 text-xs leading-5 text-muted">Masukanmu dipakai untuk menyetel bobot dan memperbaiki pemetaan prodi.</p>
          {feedbackSent ? (
            <p className="mt-4 border border-sage/30 bg-sage/10 px-3 py-2 text-xs text-sage">Terima kasih atas masukannya.</p>
          ) : (
            <div className="mt-4">
              <div className="flex gap-2">
                {[1, 2, 3, 4, 5].map((value) => (
                  <button
                    key={value}
                    type="button"
                    onClick={() => setRating(value)}
                    aria-label={`Beri nilai ${value} dari 5`}
                    className={`h-10 w-10 border font-display text-sm transition-colors ${
                      rating === value ? "border-clay bg-clay text-white" : "border-line hover:border-ink/50"
                    }`}
                  >
                    {value}
                  </button>
                ))}
              </div>
              <textarea
                value={comment}
                onChange={(event) => setComment(event.target.value)}
                placeholder="Apa yang paling membantu, atau yang terasa kurang pas?"
                className="field mt-3 min-h-20 resize-y text-xs"
              />
              <button
                type="button"
                onClick={submitFeedback}
                disabled={!rating}
                className="btn btn-primary mt-3 !py-2 text-xs"
              >
                Kirim masukan
              </button>
            </div>
          )}
        </div>

        <div className="border border-line bg-card p-6">
          <h2 className="font-display text-xl font-semibold">Sebelum memutuskan</h2>
          <ul className="mt-4 space-y-3 text-sm leading-6 text-ink/75">
            <li>1. Buka detail prodi dan baca mata kuliah per semester.</li>
            <li>2. Diskusikan dengan guru BK dan orang tua.</li>
            <li>3. Cek daya tampung dan syarat jurusan di portal resmi SNPMB/UGM.</li>
          </ul>
          <p className="mt-4 border-t border-line pt-3 text-[11px] leading-5 text-muted">
            Skor kecocokan bukan prediksi peluang lolos. Keputusan akhir tetap milikmu. Lihat{" "}
            <Link href="/tentang" className="underline underline-offset-2 hover:text-clay">metode perhitungan</Link>.
          </p>
        </div>
      </div>

    </div>
  );
}
