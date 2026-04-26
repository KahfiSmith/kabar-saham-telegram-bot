import { apiEnvironmentLabel } from "@/lib/api";

export function Header() {
  return (
    <header className="sticky top-0 z-20 border-b border-line bg-white/90 px-3 py-3 backdrop-blur sm:px-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-sm font-medium text-accent">Kabar Saham Bot</p>
          <h1 className="text-lg font-semibold">Market Operations</h1>
        </div>
        <div className="flex items-center gap-2 rounded-lg border border-line bg-surface px-3 py-2 text-sm text-muted">
          <span className="h-2 w-2 rounded-full bg-accent" />
          {apiEnvironmentLabel}
        </div>
      </div>
    </header>
  );
}
