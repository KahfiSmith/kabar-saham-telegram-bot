import { cn } from "@/lib/utils";

const statusClassNames: Record<string, string> = {
  active: "bg-mint text-accent",
  sent: "bg-mint text-accent",
  pending: "bg-[#fff3d6] text-warning",
  failed: "bg-[#ffe1df] text-danger",
  error: "bg-[#ffe1df] text-danger",
  inactive: "bg-surface text-muted",
  idle: "bg-[#e6eef2] text-muted",
};

export function StatusBadge({ status }: { status: string }) {
  return (
    <span
      className={cn(
        "inline-flex min-w-20 items-center justify-center rounded-lg px-2.5 py-1 text-xs font-semibold capitalize",
        statusClassNames[status] ?? "bg-surface text-muted",
      )}
    >
      {status}
    </span>
  );
}
