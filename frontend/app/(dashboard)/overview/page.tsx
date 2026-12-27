import { KpiCard } from "@/components/dashboard/KpiCard";

// Server component: fetch on the server so the dashboard is fast and the
// API URL/secrets never reach the browser bundle.
async function getOverviewData() {
  const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  try {
    const res = await fetch(`${base}/api/security/summary`, { cache: "no-store" });
    if (!res.ok) throw new Error("Backend error");
    return await res.json();
  } catch {
    // Backend offline — degrade gracefully instead of crashing the dashboard.
    return null;
  }
}

export default async function OverviewPage() {
  const security = await getOverviewData();

  return (
    <div className="p-6">
      <div className="flex items-end justify-between mb-5 flex-wrap gap-3">
        <div>
          <h1 className="text-xl font-extrabold tracking-tight">Network &amp; Security Overview</h1>
          <p className="text-[12.5px] text-text-2 mt-0.5">
            Real-time telecom performance and threat posture — all sites
          </p>
        </div>
        <div className="text-[10.5px] font-bold text-status-amber bg-status-amber/10 border border-status-amber/30 rounded-md px-2.5 py-1">
          DEMO / SIMULATION MODE
        </div>
      </div>

      {!security && (
        <div className="mb-5 text-sm text-status-red bg-status-red/10 border border-status-red/30 rounded-lg px-4 py-3">
          Backend connection unavailable. Showing cached layout — start the API
          with <code className="font-mono">docker compose up backend</code>.
        </div>
      )}

      <div className="grid grid-cols-5 gap-3.5">
        <KpiCard label="Network Availability" value="99.42" unit="%" delta="0.06% vs 24h" trend="up" accent="#2E6BFF" />
        <KpiCard label="Avg. Latency" value="24" unit="ms" delta="3ms vs 24h" trend="down" accent="#28D9E8" />
        <KpiCard label="Network Traffic" value="8.42" unit="TB" delta="12.4% vs 24h" trend="up" accent="#2E6BFF" />
        <KpiCard
          label="Active Security Alerts"
          value={security?.active_incidents ?? "—"}
          delta={`${security?.critical_incidents ?? 0} critical`}
          trend="flat"
          accent="#F5A623"
        />
        <KpiCard label="AI Risk Score" value="68" unit="/100" delta="Elevated" trend="down" accent="#FF2E63" />
      </div>

      {/* Charts, SOC incident table, telecom map, and AI assistant panels follow
          the same pattern — see /mnt/user-data/outputs preview and README for
          the full visual reference. Build each as its own component under
          components/dashboard/ using Recharts + react-leaflet. */}
    </div>
  );
}
