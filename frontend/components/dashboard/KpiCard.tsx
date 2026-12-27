export function KpiCard({
  label,
  value,
  unit,
  delta,
  trend = "flat",
  accent = "#2E6BFF",
}: {
  label: string;
  value: string | number;
  unit?: string;
  delta?: string;
  trend?: "up" | "down" | "flat";
  accent?: string;
}) {
  const trendColor =
    trend === "up" ? "text-status-green" : trend === "down" ? "text-status-red" : "text-text-2";
  const arrow = trend === "up" ? "▲" : trend === "down" ? "▼" : "•";

  return (
    <div
      className="relative overflow-hidden rounded-xl2 border border-line-soft bg-gradient-to-b from-bg-2 to-bg-1 p-4"
    >
      <div className="absolute top-0 left-0 right-0 h-0.5" style={{ background: accent, opacity: 0.8 }} />
      <div className="text-[11px] font-semibold uppercase tracking-wide text-text-2">{label}</div>
      <div className="mt-2 font-mono text-2xl font-semibold tracking-tight">
        {value}
        {unit && <span className="ml-1 text-[13px] text-text-2">{unit}</span>}
      </div>
      {delta && <div className={`mt-1.5 text-[11px] font-semibold ${trendColor}`}>{arrow} {delta}</div>}
    </div>
  );
}
