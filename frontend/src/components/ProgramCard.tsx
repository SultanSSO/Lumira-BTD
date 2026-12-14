import Link from "next/link";

import type { ProgramCard as ProgramCardType } from "@/lib/types";

const RUMPUN_LABEL: Record<string, string> = {
  saintek: "Saintek",
  soshum: "Soshum",
  vokasi: "Vokasi",
};

export function ProgramCard({ program }: { program: ProgramCardType }) {
  return (
    <Link
      href={`/prodi/${program.slug}`}
      className="group flex h-full flex-col border border-line bg-card p-5 transition-colors hover:border-ink/60"
    >
      <div className="flex items-center justify-between gap-3">
        <span className="tag">{program.jenjang}</span>
        <span className="text-[10px] font-semibold uppercase tracking-[0.14em] text-muted">
          {RUMPUN_LABEL[program.rumpun] ?? program.rumpun}
        </span>
      </div>
      <h3 className="mt-4 font-display text-xl font-semibold leading-tight transition-colors group-hover:text-clay">
        {program.name}
      </h3>
      <p className="mt-1 text-xs text-muted">{program.faculty}</p>
      <p className="mt-3 line-clamp-2 text-sm leading-6 text-ink/70">{program.description}</p>
      <div className="mt-auto flex items-center justify-between gap-3 pt-5 text-xs text-muted">
        <span>{program.course_count} mata kuliah</span>
        <span className="font-semibold text-ink transition-colors group-hover:text-clay">Lihat prodi →</span>
      </div>
    </Link>
  );
}
