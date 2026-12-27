"use client";

import {
  LayoutGrid, Radio, Activity, ShieldAlert, BrainCircuit,
  BarChart3, MapPin, Bell, FileText, Users, Settings,
} from "lucide-react";

export type Role = "ADMIN" | "SOC_ANALYST" | "NETWORK_ENGINEER" | "DATA_ANALYST";

const NAV_ITEMS: { label: string; href: string; icon: any; roles: Role[] }[] = [
  { label: "Overview", href: "/overview", icon: LayoutGrid, roles: ["ADMIN", "SOC_ANALYST", "NETWORK_ENGINEER", "DATA_ANALYST"] },
  { label: "Telecom Monitoring", href: "/telecom", icon: Radio, roles: ["ADMIN", "NETWORK_ENGINEER"] },
  { label: "Network KPIs", href: "/kpis", icon: Activity, roles: ["ADMIN", "NETWORK_ENGINEER"] },
  { label: "Cybersecurity SOC", href: "/soc", icon: ShieldAlert, roles: ["ADMIN", "SOC_ANALYST"] },
  { label: "AI Intelligence", href: "/ai", icon: BrainCircuit, roles: ["ADMIN", "DATA_ANALYST"] },
  { label: "Analytics", href: "/analytics", icon: BarChart3, roles: ["ADMIN", "DATA_ANALYST"] },
  { label: "Telecom Map", href: "/map", icon: MapPin, roles: ["ADMIN", "NETWORK_ENGINEER", "SOC_ANALYST"] },
  { label: "Alerts", href: "/alerts", icon: Bell, roles: ["ADMIN", "SOC_ANALYST", "NETWORK_ENGINEER"] },
  { label: "Reports", href: "/reports", icon: FileText, roles: ["ADMIN", "DATA_ANALYST"] },
  { label: "Users & Roles", href: "/users", icon: Users, roles: ["ADMIN"] },
  { label: "Settings", href: "/settings", icon: Settings, roles: ["ADMIN", "SOC_ANALYST", "NETWORK_ENGINEER", "DATA_ANALYST"] },
];

export function Sidebar({ role, activeHref }: { role: Role; activeHref: string }) {
  // Frontend filtering is a UX convenience only — the backend re-checks
  // permissions on every request (see backend/app/api/deps.py).
  const items = NAV_ITEMS.filter((item) => item.roles.includes(role));

  return (
    <aside className="w-60 shrink-0 bg-bg-1 border-r border-line-soft h-screen sticky top-0 flex flex-col p-3.5">
      <div className="flex items-center gap-2.5 px-2 pb-5 pt-1.5">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-blue to-brand-cyan flex items-center justify-center text-[13px] font-extrabold text-bg-0">
          TC
        </div>
        <div>
          <div className="font-bold text-[14.5px]">TeleCyber Intel</div>
          <div className="text-[9.5px] text-text-2 uppercase tracking-wide">Network &amp; SOC Platform</div>
        </div>
      </div>

      <nav className="flex flex-col gap-0.5">
        {items.map(({ label, href, icon: Icon }) => {
          const active = href === activeHref;
          return (
            <a
              key={href}
              href={href}
              className={`flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-[13px] font-medium transition-colors ${
                active
                  ? "bg-brand-blue/10 text-white border border-brand-blue/30"
                  : "text-text-1 hover:bg-bg-2 hover:text-text-0 border border-transparent"
              }`}
            >
              <Icon size={16} className={active ? "text-brand-cyan" : "opacity-80"} />
              {label}
            </a>
          );
        })}
      </nav>

      <div className="mt-auto pt-3 border-t border-line-soft">
        <div className="flex items-center gap-1.5 text-[10.5px] font-semibold text-status-amber bg-status-amber/10 border border-status-amber/30 rounded-md px-2.5 py-1.5">
          <span className="w-1.5 h-1.5 rounded-full bg-status-amber" />
          DEMO / SIMULATION MODE
        </div>
      </div>
    </aside>
  );
}
