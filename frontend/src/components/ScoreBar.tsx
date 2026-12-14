export function ScoreBar({
  label,
  score,
  weight,
}: {
  label: string;
  score: number | null;
  weight: number;
}) {
  const available = score !== null;
  const percent = available ? Math.round((score as number) * 100) : 0;
  return (
    <div>
      <div className="flex items-baseline justify-between gap-3 text-xs">
        <span className="text-ink/75">
          {label}
          <span className="ml-1.5 text-[10px] text-muted">bobot {Math.round(weight * 100)}%</span>
        </span>
        <span className="tabular-nums font-semibold text-ink/80">{available ? `${percent}%` : "—"}</span>
      </div>
      <div className="mt-1.5 h-1 w-full bg-mist">
        <div className="h-full bg-clay/75" style={{ width: `${percent}%` }} />
      </div>
    </div>
  );
}
