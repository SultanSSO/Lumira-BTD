"use client";

import { useState } from "react";

export function ReportData({ slug }: { slug: string }) {
  const [open, setOpen] = useState(false);
  const [message, setMessage] = useState("");
  const [status, setStatus] = useState<"idle" | "sending" | "done" | "error">("idle");
  const [error, setError] = useState("");

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    setStatus("sending");
    setError("");
    try {
      const response = await fetch("/api/reports", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ program_slug: slug, message }),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.detail ?? "Gagal mengirim laporan");
      setStatus("done");
      setMessage("");
    } catch (err) {
      setStatus("error");
      setError(err instanceof Error ? err.message : "Gagal mengirim laporan");
    }
  }

  if (status === "done") {
    return (
      <p className="border border-sage/30 bg-sage/10 px-3 py-2 text-xs text-sage">
        Terima kasih. Laporanmu akan dicek tim kurasi data.
      </p>
    );
  }

  if (!open) {
    return (
      <button type="button" onClick={() => setOpen(true)} className="text-xs font-medium text-clay underline underline-offset-4 hover:text-clayDark">
        Laporkan data yang tidak akurat
      </button>
    );
  }

  return (
    <form onSubmit={submit} className="mt-2 space-y-2">
      <textarea
        required
        minLength={5}
        value={message}
        onChange={(event) => setMessage(event.target.value)}
        placeholder="Contoh: mata kuliah semester 3 tidak sesuai dengan kurikulum terbaru."
        className="field min-h-24 resize-y text-xs"
      />
      {error ? <p className="text-xs text-clay">{error}</p> : null}
      <div className="flex gap-2">
        <button type="submit" disabled={status === "sending"} className="btn btn-primary !px-3 !py-1.5 text-xs">
          {status === "sending" ? "Mengirim…" : "Kirim laporan"}
        </button>
        <button type="button" onClick={() => setOpen(false)} className="btn btn-ghost !px-3 !py-1.5 text-xs">
          Batal
        </button>
      </div>
    </form>
  );
}
