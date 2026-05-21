"use client";

import type { FormEvent } from "react";

import type { TelegramUser } from "@/types/user";
import { StatusBadge } from "@/components/ui/status-badge";
import { useUpdateUserPreferences } from "@/hooks/use-users";
import { formatDateTime } from "@/lib/date";

export function UsersTable({ users, loading }: { users: TelegramUser[]; loading: boolean }) {
  const updatePreferences = useUpdateUserPreferences();

  function handleSubmit(event: FormEvent<HTMLFormElement>, userId: number) {
    event.preventDefault();
    const formData = new FormData(event.currentTarget);
    updatePreferences.mutate({
      userId,
      payload: {
        quiet_start_hour: Number(formData.get("quiet_start_hour")),
        quiet_end_hour: Number(formData.get("quiet_end_hour")),
        max_news_per_day: Number(formData.get("max_news_per_day")),
      },
    });
  }

  return (
    <div className="grid gap-3">
      {updatePreferences.isError && (
        <p className="rounded-lg border border-line bg-white px-3 py-2 text-sm font-medium text-danger shadow-sm">
          Gagal update preference user. Pastikan backend sudah dideploy.
        </p>
      )}
      <div className="overflow-hidden rounded-lg border border-line bg-white shadow-sm">
        <table className="w-full min-w-240 text-left text-sm">
          <thead className="bg-surface text-xs uppercase tracking-wide text-muted">
            <tr>
              <th className="px-4 py-3">Username</th>
              <th className="px-4 py-3">Telegram ID</th>
              <th className="px-4 py-3">Name</th>
              <th className="px-4 py-3">Joined</th>
              <th className="px-4 py-3">Quiet Start</th>
              <th className="px-4 py-3">Quiet End</th>
              <th className="px-4 py-3">Daily Limit</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            {loading || users.length === 0 ? (
              <tr>
                <td className="px-4 py-4 text-muted" colSpan={9}>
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
                  <td className="px-4 py-3">
                    <form className="contents" id={`user-pref-${user.id}`} onSubmit={(event) => handleSubmit(event, user.id)}>
                      <input
                        className="w-18 rounded-lg border border-line bg-surface px-2 py-1 outline-none focus:border-accent"
                        defaultValue={user.quiet_start_hour}
                        max={23}
                        min={0}
                        name="quiet_start_hour"
                        type="number"
                      />
                    </form>
                  </td>
                  <td className="px-4 py-3">
                    <input
                      className="w-18 rounded-lg border border-line bg-surface px-2 py-1 outline-none focus:border-accent"
                      defaultValue={user.quiet_end_hour}
                      form={`user-pref-${user.id}`}
                      max={23}
                      min={0}
                      name="quiet_end_hour"
                      type="number"
                    />
                  </td>
                  <td className="px-4 py-3">
                    <input
                      className="w-24 rounded-lg border border-line bg-surface px-2 py-1 outline-none focus:border-accent"
                      defaultValue={user.max_news_per_day}
                      form={`user-pref-${user.id}`}
                      max={720}
                      min={1}
                      name="max_news_per_day"
                      type="number"
                    />
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge status={user.status} />
                  </td>
                  <td className="px-4 py-3">
                    <button
                      className="rounded-lg bg-accent px-3 py-1.5 text-xs font-semibold text-white disabled:opacity-60"
                      disabled={updatePreferences.isPending}
                      form={`user-pref-${user.id}`}
                      type="submit"
                    >
                      Save
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
