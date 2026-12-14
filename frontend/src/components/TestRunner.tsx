"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";

import { clientApi } from "@/lib/api";
import { pathForStep } from "@/lib/routing";
import type { TestKind, TestPayload, UserState } from "@/lib/types";

const PER_PAGE: Record<TestKind, number> = { riasec: 6, bigfive: 5, clusters: 4 };

export function TestRunner({ kind }: { kind: TestKind }) {
  const router = useRouter();
  const [payload, setPayload] = useState<TestPayload | null>(null);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [page, setPage] = useState(0);
  const [saving, setSaving] = useState(false);
  const [savedAt, setSavedAt] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const loaded = useRef(false);
  const dirty = useRef(false);

  useEffect(() => {
    let cancelled = false;
    fetch(`/api/tests/${kind}`, { credentials: "include" })
      .then(async (response) => {
        if (response.status === 401) {
          router.replace("/masuk");
          return null;
        }
        if (response.status === 403) {
          router.replace("/mulai");
          return null;
        }
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail ?? "Gagal memuat tes");
        return data as TestPayload;
      })
      .then((data) => {
        if (!data || cancelled) return;
        setPayload(data);
        setAnswers(data.answers ?? {});
        const firstUnanswered = data.items.findIndex((item) => !(item.id in (data.answers ?? {})));
        const perPage = PER_PAGE[kind];
        setPage(firstUnanswered === -1 ? 0 : Math.floor(firstUnanswered / perPage));
        loaded.current = true;
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Gagal memuat tes"));
    return () => {
      cancelled = true;
    };
  }, [kind, router]);

  useEffect(() => {
    if (!payload || !loaded.current || !dirty.current) return;
    const timer = window.setTimeout(async () => {
      setSaving(true);
      try {
        await fetch(`/api/tests/${kind}/progress`, {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          credentials: "include",
          body: JSON.stringify({ answers }),
        });
        dirty.current = false;
        setSavedAt(new Date().toLocaleTimeString("id-ID", { hour: "2-digit", minute: "2-digit" }));
      } catch {
        // autosave is best-effort; submit will surface real errors
      } finally {
        setSaving(false);
      }
    }, 600);
    return () => window.clearTimeout(timer);
  }, [answers, kind, payload]);

  const perPage = PER_PAGE[kind];
  const items = payload?.items ?? [];
  const pages = Math.max(1, Math.ceil(items.length / perPage));
  const visible = useMemo(() => items.slice(page * perPage, (page + 1) * perPage), [items, page, perPage]);
  const answeredCount = items.filter((item) => answers[item.id]).length;
  const allAnswered = items.length > 0 && answeredCount === items.length;
  const progress = items.length ? Math.round((answeredCount / items.length) * 100) : 0;

  function choose(id: string, value: number) {
    dirty.current = true;
    setAnswers((previous) => ({ ...previous, [id]: value }));
  }

  async function submit() {
    setSubmitting(true);
    setError("");
    try {
      const data = await clientApi<{ state: UserState }>(`/api/tests/${kind}/submit`, {
        method: "POST",
        body: JSON.stringify({ answers }),
      });
      if (data.state.next_step.startsWith("test:")) {
        router.push(pathForStep(data.state.next_step));
        return;
      }
      await clientApi("/api/recommendations", { method: "POST" });
      router.push("/hasil");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menyimpan hasil tes");
      setSubmitting(false);
    }
  }

  if (error && !payload) {
    return (
      <div className="container-page max-w-3xl py-20">
        <p className="border border-clay/30 bg-clay/5 px-4 py-3 text-sm text-clay">{error}</p>
        <Link href="/mulai" className="btn btn-outline mt-4">Kembali ke profil</Link>
      </div>
    );
  }

  if (!payload) {
    return <div className="container-page max-w-3xl py-24 text-sm text-muted">Menyiapkan tes…</div>;
  }

  const isLastPage = page >= pages - 1;

  return (
    <div className="container-page max-w-3xl py-10">
      <Link href="/mulai" className="text-xs font-medium text-muted hover:text-clay">← Profil</Link>

      <div className="mt-5 flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="eyebrow">{payload.subtitle}</p>
          <h1 className="mt-2 font-display text-4xl font-semibold">{payload.title}</h1>
        </div>
        <p className="text-xs text-muted" aria-live="polite">
          {saving ? "Menyimpan…" : savedAt ? `Tersimpan ${savedAt}` : "Progres tersimpan otomatis"}
        </p>
      </div>

      <p className="mt-3 max-w-xl text-sm leading-6 text-ink/70">{payload.description}</p>

      {payload.completed ? (
        <p className="mt-4 border border-gold/40 bg-gold/10 px-4 py-3 text-xs leading-5 text-ink/75">
          Kamu sudah menyelesaikan tes ini. Mengulang tes akan memperbarui hasil dan menyimpan percobaan
          sebelumnya di riwayat.
        </p>
      ) : null}

      <div className="mt-6">
        <div className="flex items-center justify-between text-[11px] text-muted">
          <span>{answeredCount} dari {items.length} terjawab</span>
          <span>{progress}%</span>
        </div>
        <div className="mt-1.5 h-1.5 w-full bg-mist">
          <div className="h-full bg-clay transition-all" style={{ width: `${progress}%` }} />
        </div>
      </div>

      <div className="mt-8 space-y-3">
        {visible.map((item, index) => {
          const number = page * perPage + index + 1;
          return (
            <div key={item.id} className="card p-5">
              <div className="flex gap-4">
                <span className="font-display text-sm text-muted">{String(number).padStart(2, "0")}</span>
                <div className="flex-1">
                  <p className="text-sm font-medium leading-6 text-ink">{item.text}</p>
                  {item.description ? (
                    <p className="mt-1 text-xs leading-5 text-muted">{item.description}</p>
                  ) : null}
                  {item.examples && item.examples.length > 0 ? (
                    <p className="mt-2 text-[11px] text-muted">
                      Contoh mata kuliah: {item.examples.join(" · ")}
                    </p>
                  ) : null}

                  <div className="mt-4 grid grid-cols-5 gap-1.5 sm:gap-2">
                    {payload.scale.map((scale) => {
                      const selected = answers[item.id] === scale.value;
                      return (
                        <button
                          key={scale.value}
                          type="button"
                          onClick={() => choose(item.id, scale.value)}
                          aria-pressed={selected}
                          aria-label={`${scale.value} — ${scale.label}`}
                          className={`flex h-11 items-center justify-center border text-sm font-display transition-colors ${
                            selected
                              ? "border-clay bg-clay text-white"
                              : "border-line bg-white text-ink/70 hover:border-ink/50"
                          }`}
                        >
                          {scale.value}
                        </button>
                      );
                    })}
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {error ? <p className="mt-4 border border-clay/30 bg-clay/5 px-4 py-3 text-xs text-clay">{error}</p> : null}

      <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t border-line pt-5">
        <button
          type="button"
          onClick={() => setPage((value) => Math.max(0, value - 1))}
          disabled={page === 0}
          className="btn btn-ghost !px-3"
        >
          ← Sebelumnya
        </button>
        <span className="text-xs text-muted">Halaman {page + 1} dari {pages}</span>
        {isLastPage ? (
          <button
            type="button"
            onClick={submit}
            disabled={!allAnswered || submitting}
            className="btn btn-primary"
          >
            {submitting ? "Memproses…" : "Selesai dan lihat hasil"}
          </button>
        ) : (
          <button type="button" onClick={() => setPage((value) => Math.min(pages - 1, value + 1))} className="btn btn-outline">
            Selanjutnya →
          </button>
        )}
      </div>
      {isLastPage && !allAnswered ? (
        <p className="mt-3 text-right text-[11px] text-muted">Masih ada {items.length - answeredCount} pernyataan yang belum dijawab.</p>
      ) : null}
    </div>
  );
}
