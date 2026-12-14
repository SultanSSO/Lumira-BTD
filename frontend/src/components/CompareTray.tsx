"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { clearCompare, readCompare, type CompareItem } from "@/lib/compare";

export function CompareTray() {
  const [items, setItems] = useState<CompareItem[]>([]);

  useEffect(() => {
    const sync = () => setItems(readCompare());
    sync();
    window.addEventListener("pp-compare", sync);
    window.addEventListener("storage", sync);
    return () => {
      window.removeEventListener("pp-compare", sync);
      window.removeEventListener("storage", sync);
    };
  }, []);

  if (items.length === 0) return null;

  return (
    <div className="fixed inset-x-3 bottom-3 z-50 sm:left-1/2 sm:right-auto sm:w-auto sm:-translate-x-1/2">
      <div className="flex flex-wrap items-center gap-3 border border-ink bg-ink px-4 py-3 text-paper shadow-lift">
        <span className="text-xs font-semibold uppercase tracking-[0.14em] text-paper/60">
          Bandingkan {items.length}/3
        </span>
        <span className="hidden max-w-[22rem] truncate text-sm sm:inline">{items.map((item) => item.name).join(", ")}</span>
        <Link
          href={`/bandingkan?p=${items.map((item) => item.slug).join(",")}`}
          className="btn border border-paper/40 !px-3 !py-1.5 text-xs text-paper hover:bg-paper hover:text-ink"
        >
          Buka perbandingan
        </Link>
        <button type="button" onClick={clearCompare} className="text-xs text-paper/60 hover:text-paper">
          Hapus
        </button>
      </div>
    </div>
  );
}
