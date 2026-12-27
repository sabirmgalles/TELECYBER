import { Sidebar } from "@/components/layout/Sidebar";

// In production, role comes from the decoded JWT / session (see lib/auth.ts).
// Never trust a role passed from the client without backend verification.
const MOCK_ROLE = "ADMIN" as const;

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen">
      <Sidebar role={MOCK_ROLE} activeHref="/overview" />
      <main className="flex-1 min-w-0">{children}</main>
    </div>
  );
}
