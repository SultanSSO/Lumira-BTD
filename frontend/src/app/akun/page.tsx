"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { clientApi } from "@/lib/api";
import type { UserState } from "@/lib/types";

export default function AccountPage() {
  const router = useRouter();
  const [state, setState] = useState<UserState | null>(null);
  const [loading, setLoading] = useState(true);
  const [confirmText, setConfirmText] = useState("");
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    clientApi<UserState>("/api/auth/me")
      .then(setState)
      .catch(() => router.replace("/masuk"))
      .finally(() => setLoading(false));
  }, [router]);

  async function logout() {
    await fetch("/api/auth/logout", { method: "POST", credentials: "include" });
    router.push("/");
    router.refresh();
  }

  async function deleteAccount() {
    setDeleting(true);
    setError("");
    try {
      await clientApi("/api/account", { method: "DELETE" });
      router.push("/");
      router.refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal menghapus akun");
      setDeleting(false);
    }
  }

  if (loading) {
    return <div className="container-page py-24 text-sm text-muted">Memuat akun…</div>;
  }

  if (!state) return null;

  return (
    <div className="container-page max-w-3xl py-12">
      <p className="eyebrow">Akun</p>
      <h1 className="mt-3 font-display text-4xl font-semibold">Pengaturan akun</h1>
      <p className="mt-3 text-sm leading-6 text-ink/70">
        Masuk sebagai <span className="font-medium text-ink">{state.user.email}</span>
        {state.user.is_demo ? " (akun demo)" : ""}.
      </p>

      <section className="mt-10 card p-6">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h2 className="font-display text-xl font-semibold">Profil</h2>
            <p className="mt-1 text-xs text-muted">Dipakai untuk menghitung rekomendasi.</p>
          </div>
          <Link href="/mulai" className="btn btn-outline !px-4 !py-2 text-xs">Ubah profil</Link>
        </div>
        <dl className="mt-5 grid gap-4 border-t border-line pt-5 text-sm sm:grid-cols-2">
          <div><dt className="text-xs text-muted">Nama panggilan</dt><dd className="mt-1">{state.profile.nickname || "—"}</dd></div>
          <div><dt className="text-xs text-muted">Sekolah</dt><dd className="mt-1">{state.profile.school_name || "—"}</dd></div>
          <div><dt className="text-xs text-muted">Jenis & jurusan</dt><dd className="mt-1">{state.profile.school_type} · {state.profile.track}</dd></div>
          <div><dt className="text-xs text-muted">Kelas</dt><dd className="mt-1">{state.profile.kelas}</dd></div>
          <div><dt className="text-xs text-muted">Provinsi</dt><dd className="mt-1">{state.profile.province || "—"}</dd></div>
          <div><dt className="text-xs text-muted">Mapel terisi</dt><dd className="mt-1">{Object.keys(state.profile.grades).length} mapel</dd></div>
        </dl>
      </section>

      <section className="mt-5 card p-6">
        <h2 className="font-display text-xl font-semibold">Status tes</h2>
        <ul className="mt-4 divide-y divide-line text-sm">
          {Object.entries(state.tests).map(([kind, test]) => (
            <li key={kind} className="flex items-center justify-between gap-3 py-3">
              <span>{test.label}</span>
              <span className={test.completed ? "text-sage" : "text-muted"}>
                {test.completed ? "Selesai" : test.status === "draft" ? "Sedang dikerjakan" : "Belum dimulai"}
              </span>
            </li>
          ))}
        </ul>
      </section>

      <div className="mt-8 flex flex-wrap gap-3">
        <button type="button" onClick={logout} className="btn btn-outline">Keluar</button>
        <Link href="/privasi" className="btn btn-ghost">Baca kebijakan privasi</Link>
      </div>

      <section className="mt-12 border border-clay/30 bg-clay/5 p-6">
        <h2 className="font-display text-xl font-semibold text-clay">Hapus akun dan seluruh data</h2>
        <p className="mt-2 text-sm leading-6 text-ink/75">
          Tindakan ini permanen. Profil, jawaban tes, riwayat rekomendasi, dan tautan berbagi akan dihapus.
          Kamu bisa membuat akun baru kapan saja.
        </p>
        <div className="mt-4 flex flex-wrap items-end gap-3">
          <div>
            <label className="label" htmlFor="confirm-delete">Ketik HAPUS untuk konfirmasi</label>
            <input
              id="confirm-delete"
              value={confirmText}
              onChange={(event) => setConfirmText(event.target.value)}
              className="field w-48"
              placeholder="HAPUS"
            />
          </div>
          <button
            type="button"
            onClick={deleteAccount}
            disabled={confirmText !== "HAPUS" || deleting}
            className="btn bg-clay text-white hover:bg-clayDark disabled:opacity-40"
          >
            {deleting ? "Menghapus…" : "Hapus akun permanen"}
          </button>
        </div>
        {error ? <p className="mt-3 text-xs text-clay">{error}</p> : null}
      </section>
    </div>
  );
}
