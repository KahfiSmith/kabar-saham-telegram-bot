import type { ErrorLog } from "@/types/error";
import { StatusBadge } from "@/components/ui/status-badge";
import { formatDateTime } from "@/lib/date";

export function ErrorsTable({ errors, loading }: { errors: ErrorLog[]; loading: boolean }) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-white shadow-sm">
      <table className="w-full min-w-[720px] text-left text-sm">
        <thead className="bg-surface text-xs uppercase tracking-wide text-muted">
          <tr>
            <th className="px-4 py-3">Module</th>
            <th className="px-4 py-3">Message</th>
            <th className="px-4 py-3">Created</th>
            <th className="px-4 py-3">Resolved</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line">
          {loading || errors.length === 0 ? (
            <tr>
              <td className="px-4 py-4 text-muted" colSpan={4}>
                {loading ? "Loading errors..." : "Belum ada error."}
              </td>
            </tr>
          ) : (
            errors.map((error) => (
              <tr className="transition hover:bg-surface/70" key={error.id}>
                <td className="px-4 py-3 font-medium">{error.module}</td>
                <td className="px-4 py-3">{error.error_message}</td>
                <td className="px-4 py-3 text-muted">{formatDateTime(error.created_at)}</td>
                <td className="px-4 py-3">
                  <StatusBadge status={error.resolved ? "active" : "error"} />
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
