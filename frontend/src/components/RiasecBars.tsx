const DIMENSIONS: { key: string; short: string; label: string }[] = [
  { key: "R", short: "R", label: "Realistis" },
  { key: "I", short: "I", label: "Investigatif" },
  { key: "A", short: "A", label: "Artistik" },
  { key: "S", short: "S", label: "Sosial" },
  { key: "E", short: "E", label: "Enterprise" },
  { key: "C", short: "C", label: "Konvensional" },
];

export function RiasecBars({ values }: { values: Record<string, number> }) {
  return (
    <div className="space-y-3">
      {DIMENSIONS.map((dimension) => {
        const value = Math.max(0, Math.min(100, Number(values[dimension.key] ?? 0)));
        return (
          <div key={dimension.key}>
            <div className="flex items-baseline justify-between gap-3 text-xs">
              <span className="font-medium text-ink/80">
                {dimension.label}
                <span className="ml-1.5 text-[10px] uppercase tracking-wider text-muted">{dimension.short}</span>
              </span>
              <span className="tabular-nums text-muted">{value}</span>
            </div>
            <div className="mt-1.5 h-1.5 w-full bg-mist">
              <div className="h-full bg-sage" style={{ width: `${value}%` }} />
            </div>
          </div>
        );
      })}
    </div>
  );
}
