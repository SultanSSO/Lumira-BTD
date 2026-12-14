"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

import { pathForStep } from "@/lib/routing";
import type { UserState } from "@/lib/types";

export default function LoginPage() {
  const router = useRouter();
  const [config, setConfig] = useState<{ google_enabled: boolean; dev_auth: boolean } | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("/api/auth/config")
      .then((response) => response.json())
      .then(setConfig)
      .catch(() => setConfig({ google_enabled: false, dev_auth: false }));
    fetch("/api/auth/me", { credentials: "include" })
      .then((response) => (response.ok ? response.json() : null))
      .then((state: UserState | null) => {
        if (state) router.replace(pathForStep(state.next_step));
      })
      .catch(() => undefined);
  }, [router]);

  async function demoLogin() {
    setLoading(true);
    setError("");
    try {
      const response = await fetch("/api/auth/dev?reuse=true", { method: "POST", credentials: "include" });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail ?? "Gagal masuk");
      router.replace(pathForStep(data.next_step));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gagal masuk");
      setLoading(false);
    }
  }

  return (
    <div className="container-page grid min-h-[72vh] items-center gap-14 py-16 lg:grid-cols-2">
      <div>
        <p className="eyebrow">Masuk</p>
        <h1 className="mt-4 font-display text-4xl font-semibold leading-tight sm:text-5xl">
          Simpan hasilnya. Lanjutkan kapan saja.
        </h1>
        <p className="mt-5 max-w-md text-sm leading-7 text-ink/70">
          Tes bisa memakan waktu sekitar 20 menit. Dengan masuk, jawabanmu tersimpan otomatis dan bisa
          dilanjutkan dari HP lain.
        </p>
        <ul className="mt-8 space-y-4 border-t border-line pt-6 text-sm text-ink/75">
          <li className="flex gap-3">
            <span className="font-display text-clay">01</span>
            <span>Hasil tes dan rekomendasi tersimpan di akunmu.</span>
          </li>
          <li className="flex gap-3">
            <span className="font-display text-clay">02</span>
            <span>Bisa mengulang tes kapan pun dan melihat riwayatnya.</span>
          </li>
          <li className="flex gap-3">
            <span className="font-display text-clay">03</span>
            <span>Akun dan seluruh datamu bisa dihapus sendiri, kapan saja.</span>
          </li>
        </ul>
      </div>

      <div className="card p-6 sm:p-8">
        <h2 className="font-display text-2xl font-semibold">Masuk ke Lumira</h2>
        <p className="mt-2 text-sm leading-6 text-muted">
          Kami hanya menggunakan nama, email, dan foto profil Google. Tidak ada akses ke Gmail, Drive, atau
          kontak.
        </p>

        <div className="mt-6 space-y-3">
          {config?.google_enabled ? (
            <a href="/api/auth/google/login" className="btn btn-primary w-full">
              Lanjutkan dengan Google
            </a>
          ) : (
            <div className="border border-line bg-paper px-4 py-3 text-xs leading-5 text-muted">
              Login Google belum dikonfigurasi di server ini. Isi <code>PP_GOOGLE_CLIENT_ID</code> dan{" "}
              <code>PP_GOOGLE_CLIENT_SECRET</code> untuk mengaktifkannya.
            </div>
          )}

          {config?.dev_auth ? (
            <>
              <div className="flex items-center gap-3 text-[10px] uppercase tracking-[0.14em] text-muted">
                <span className="h-px flex-1 bg-line" />
                mode pengembangan
                <span className="h-px flex-1 bg-line" />
              </div>
              <button type="button" onClick={demoLogin} disabled={loading} className="btn btn-outline w-full">
                {loading ? "Menyiapkan akun demo…" : "Masuk sebagai siswa demo"}
              </button>
              <p className="text-center text-[11px] leading-5 text-muted">
                Akun demo dibuat lokal untuk mencoba alur tanpa kredensial Google. Aktif hanya saat{" "}
                <code>PP_DEV_AUTH=true</code>.
              </p>
            </>
          ) : null}
        </div>

        {error ? <p className="mt-4 border border-clay/30 bg-clay/5 px-3 py-2 text-xs text-clay">{error}</p> : null}

        <p className="mt-6 border-t border-line pt-4 text-[11px] leading-5 text-muted">
          Dengan masuk, kamu menyetujui{" "}
          <Link href="/syarat" className="underline underline-offset-2 hover:text-clay">Syarat Penggunaan</Link>{" "}
          dan{" "}
          <Link href="/privasi" className="underline underline-offset-2 hover:text-clay">Kebijakan Privasi</Link>.
          Pengguna di bawah 18 tahun akan diminta konfirmasi izin orang tua/wali pada langkah berikutnya.
        </p>
      </div>
    </div>
  );
}
