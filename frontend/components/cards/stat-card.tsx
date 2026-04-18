import type { LucideIcon } from "lucide-react";

export function StatCard({
  icon: Icon,
  label,
  value,
  loading,
}: {
  icon: LucideIcon;
  label: string;
  value: number;
  loading?: boolean;
}) {
  return (
    <div className="rounded-lg border border-line bg-gradient-to-br from-white via-mint/40 to-white p-4 shadow-sm">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-muted">{label}</p>
          <p className="mt-1 text-3xl font-semibold tracking-normal">{loading ? "-" : value.toLocaleString("id-ID")}</p>
        </div>
        <div className="rounded-lg bg-accent p-3 text-white shadow-sm">
          <Icon className="h-5 w-5" />
        </div>
      </div>
    </div>
  );
}
