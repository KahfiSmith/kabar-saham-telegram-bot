import type { TelegramUser } from "@/types/user";
import { StatusBadge } from "@/components/ui/status-badge";
import { formatDateTime } from "@/lib/date";

export function UsersTable({ users, loading }: { users: TelegramUser[]; loading: boolean }) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-white shadow-sm">
      <table className="w-full min-w-180 text-left text-sm">
        <thead className="bg-surface text-xs uppercase tracking-wide text-muted">
          <tr>
            <th className="px-4 py-3">Username</th>
            <th className="px-4 py-3">Telegram ID</th>
            <th className="px-4 py-3">Name</th>
            <th className="px-4 py-3">Joined</th>
            <th className="px-4 py-3">Quiet Hours</th>
            <th className="px-4 py-3">Daily Limit</th>
            <th className="px-4 py-3">Status</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line">
          {loading || users.length === 0 ? (
            <tr>
              <td className="px-4 py-4 text-muted" colSpan={7}>
                {loading ? "Loading users..." : "Belum ada user."}
              </td>
            </tr>
          ) : (
            users.map((user) => (
              <tr className="transition hover:bg-surface/70" key={user.id}>
                <td className="px-4 py-3 font-medium">{user.username ?? "-"}</td>
                <td className="px-4 py-3">{user.telegram_user_id}</td>
                <td className="px-4 py-3">{user.first_name ?? "-"}</td>
                <td className="px-4 py-3 text-muted">{formatDateTime(user.joined_at)}</td>
                <td className="px-4 py-3 text-muted">
                  {String(user.quiet_start_hour).padStart(2, "0")}:00-{String(user.quiet_end_hour).padStart(2, "0")}:00
                </td>
                <td className="px-4 py-3 text-muted">{user.max_news_per_day}</td>
                <td className="px-4 py-3">
                  <StatusBadge status={user.status} />
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
