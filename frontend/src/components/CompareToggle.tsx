"use client";

import { useState } from "react";

import { readCompare, toggleCompare } from "@/lib/compare";

export function CompareToggle({ slug, name }: { slug: string; name: string }) {
  const [active, setActive] = useState(() => readCompare().some((item) => item.slug === slug));
  const [notice, setNotice] = useState("");

  function handleClick() {
    const next = toggleCompare({ slug, name });
    const isActive = next.some((item) => item.slug === slug);
    setActive(isActive);
    setNotice(isActive ? "Ditambahkan ke perbandingan" : "Dihapus dari perbandingan");
  }

  return (
    <div>
      <button type="button" onClick={handleClick} className="btn btn-outline w-full !py-2.5 text-xs">
        {active ? "✓ Sudah dipilih untuk dibandingkan" : "+ Tambahkan ke perbandingan"}
      </button>
      {notice ? <p className="mt-2 text-center text-[11px] text-muted">{notice}</p> : null}
    </div>
  );
}
