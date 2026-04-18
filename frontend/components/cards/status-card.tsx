import { Activity, type LucideIcon } from "lucide-react";

export function StatusCard({
  label,
  value,
  icon: Icon = Activity,
}: {
  label: string;
  value: number;
  icon?: LucideIcon;
}) {
  return (
    <div className="rounded-lg border border-line bg-gradient-to-br from-white via-surface to-mint/40 p-4 shadow-sm">
      <div className="flex items-center gap-3">
        <div className="rounded-lg bg-white p-2 text-accent shadow-sm">
          <Icon className="h-5 w-5" />
        </div>
        <div>
          <p className="text-sm font-medium text-muted">{label}</p>
          <p className="text-2xl font-semibold">{value.toLocaleString("id-ID")}</p>
        </div>
      </div>
    </div>
  );
}
