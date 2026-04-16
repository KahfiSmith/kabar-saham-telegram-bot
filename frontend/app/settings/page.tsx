"use client";

import { PageContainer } from "@/components/layout/page-container";
import { StatusBadge } from "@/components/ui/status-badge";
import { useSources } from "@/hooks/use-sources";

export default function SettingsPage() {
  const { data = [], isLoading } = useSources();

  return (
    <PageContainer title="Settings" description="Source berita dan status collector.">
      <div className="overflow-hidden rounded-lg border border-line bg-white shadow-sm">
        <table className="w-full min-w-[720px] text-left text-sm">
          <thead className="bg-surface text-xs uppercase tracking-wide text-muted">
            <tr>
              <th className="px-4 py-3">Name</th>
              <th className="px-4 py-3">Type</th>
              <th className="px-4 py-3">URL</th>
              <th className="px-4 py-3">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            {isLoading ? (
              <tr>
                <td className="px-4 py-4 text-muted" colSpan={4}>
                  Loading sources...
                </td>
              </tr>
            ) : data.length === 0 ? (
              <tr>
                <td className="px-4 py-4 text-muted" colSpan={4}>
                  Belum ada source.
                </td>
              </tr>
            ) : (
              data.map((source) => (
                <tr className="transition hover:bg-surface/70" key={source.id}>
                  <td className="px-4 py-3 font-medium">{source.name}</td>
                  <td className="px-4 py-3">{source.type}</td>
                  <td className="px-4 py-3 text-muted">{source.url}</td>
                  <td className="px-4 py-3">
                    <StatusBadge status={source.is_active ? source.status : "inactive"} />
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </PageContainer>
  );
}
