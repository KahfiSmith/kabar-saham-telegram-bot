import { Header } from "@/components/layout/header";
import { Sidebar } from "@/components/layout/sidebar";

export function AppShell({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen text-ink">
      <Sidebar />
      <div className="min-h-screen bg-linear-to-br from-mint/60 via-surface to-accent/10 lg:pl-64">
        <Header />
        <main className="px-3 py-4 sm:px-4">{children}</main>
      </div>
    </div>
  );
}
