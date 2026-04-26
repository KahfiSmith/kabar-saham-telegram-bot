import { useState } from "react";

import type { Announcement } from "@/types/announcement";
import { StatusBadge } from "@/components/ui/status-badge";
import { useDeleteAnnouncement, useSendAnnouncement } from "@/hooks/use-announcements";
import { formatDateTime } from "@/lib/date";

export function AnnouncementsTable({
  announcements,
  loading,
}: {
  announcements: Announcement[];
  loading: boolean;
}) {
  const sendAnnouncement = useSendAnnouncement();
  const deleteAnnouncement = useDeleteAnnouncement();
  const busy = sendAnnouncement.isPending || deleteAnnouncement.isPending;
  const [notice, setNotice] = useState<string | null>(null);

  function handleDelete(announcementId: number) {
    const confirmed = window.confirm("Hapus announcement ini?");
    if (!confirmed) {
      return;
    }

    setNotice(null);
    deleteAnnouncement.mutate(announcementId, {
      onError: () => {
        setNotice("Gagal menghapus announcement. Pastikan backend sudah dideploy ulang.");
      },
      onSuccess: () => {
        setNotice("Announcement berhasil dihapus.");
      },
    });
  }

  return (
    <div className="grid gap-3">
      {notice && (
        <p className="rounded-lg border border-line bg-white px-3 py-2 text-sm font-medium text-muted shadow-sm">
          {notice}
        </p>
      )}
      <div className="overflow-hidden rounded-lg border border-line bg-white shadow-sm">
        <table className="w-full min-w-[720px] text-left text-sm">
          <thead className="bg-surface text-xs uppercase tracking-wide text-muted">
            <tr>
              <th className="px-4 py-3">Type</th>
              <th className="px-4 py-3">Description</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Sent At</th>
              <th className="px-4 py-3">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            {loading || announcements.length === 0 ? (
              <tr>
                <td className="px-4 py-4 text-muted" colSpan={5}>
                  {loading ? "Loading announcements..." : "Belum ada announcement."}
                </td>
              </tr>
            ) : (
              announcements.map((announcement) => (
                <tr className="transition hover:bg-surface/70" key={announcement.id}>
                  <td className="px-4 py-3">{announcement.type}</td>
                  <td className="max-w-[420px] px-4 py-3 font-medium">{announcement.message}</td>
                  <td className="px-4 py-3">
                    <StatusBadge status={announcement.status} />
                  </td>
                  <td className="px-4 py-3 text-muted">{formatDateTime(announcement.sent_at)}</td>
                  <td className="px-4 py-3">
                    <div className="flex flex-wrap gap-2">
                      {announcement.status === "sent" ? (
                        <span className="text-sm text-muted">Sent</span>
                      ) : (
                        <button
                          className="rounded-lg bg-accent px-3 py-1.5 text-xs font-semibold text-white disabled:opacity-60"
                          disabled={busy}
                          onClick={() => sendAnnouncement.mutate(announcement.id)}
                          type="button"
                        >
                          Send
                        </button>
                      )}
                      <button
                        className="rounded-lg border border-line bg-white px-3 py-1.5 text-xs font-semibold text-danger disabled:opacity-60"
                        disabled={busy}
                        onClick={() => handleDelete(announcement.id)}
                        type="button"
                      >
                        Delete
                      </button>
                    </div>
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
