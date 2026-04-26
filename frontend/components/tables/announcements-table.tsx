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
  const [selectedAnnouncement, setSelectedAnnouncement] = useState<Announcement | null>(null);

  function handleDelete() {
    if (selectedAnnouncement === null) {
      return;
    }

    setNotice(null);
    deleteAnnouncement.mutate(selectedAnnouncement.id, {
      onError: () => {
        setNotice("Gagal menghapus announcement. Pastikan backend sudah dideploy ulang.");
      },
      onSuccess: () => {
        setNotice("Announcement berhasil dihapus.");
        setSelectedAnnouncement(null);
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
                      onClick={() => setSelectedAnnouncement(announcement)}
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
      {selectedAnnouncement && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-ink/30 px-4">
          <div className="w-full max-w-md rounded-lg border border-line bg-white p-5 shadow-xl">
            <div className="grid gap-2">
              <p className="text-lg font-semibold text-ink">Delete announcement?</p>
              <p className="text-sm text-muted">
                Announcement ini akan dihapus dari history dashboard. Aksi ini tidak menghapus pesan yang sudah terkirim ke Telegram.
              </p>
              <div className="rounded-lg bg-surface px-3 py-2 text-sm text-muted">
                <span className="font-semibold text-ink">{selectedAnnouncement.type}</span>
                <p className="mt-1 max-h-20 overflow-hidden">{selectedAnnouncement.message}</p>
              </div>
            </div>
            <div className="mt-5 flex flex-wrap justify-end gap-2">
              <button
                className="rounded-lg border border-line bg-white px-4 py-2 text-sm font-semibold text-ink disabled:opacity-60"
                disabled={deleteAnnouncement.isPending}
                onClick={() => setSelectedAnnouncement(null)}
                type="button"
              >
                Cancel
              </button>
              <button
                className="rounded-lg bg-danger px-4 py-2 text-sm font-semibold text-white disabled:opacity-60"
                disabled={deleteAnnouncement.isPending}
                onClick={handleDelete}
                type="button"
              >
                {deleteAnnouncement.isPending ? "Deleting..." : "Delete"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
