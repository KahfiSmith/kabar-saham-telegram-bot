import type { Article } from "@/types/article";
import { StatusBadge } from "@/components/ui/status-badge";
import { formatDateTime } from "@/lib/date";

export function NewsTable({ articles, loading }: { articles: Article[]; loading: boolean }) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-white shadow-sm">
      <table className="w-full min-w-215 text-left text-sm">
        <thead className="bg-surface text-xs uppercase tracking-wide text-muted">
          <tr>
            <th className="px-4 py-3">Title</th>
            <th className="px-4 py-3">Source</th>
            <th className="px-4 py-3">Published</th>
            <th className="px-4 py-3">Collected</th>
            <th className="px-4 py-3">Status</th>
            <th className="px-4 py-3">URL</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-line">
          {loading || articles.length === 0 ? (
            <tr>
              <td className="px-4 py-4 text-muted" colSpan={6}>
                {loading ? "Loading news..." : "Belum ada berita tersimpan."}
              </td>
            </tr>
          ) : (
            articles.map((article) => (
              <tr className="transition hover:bg-surface/70" key={article.id}>
                <td className="max-w-[320px] px-4 py-3 font-medium">{article.title}</td>
                <td className="px-4 py-3">{article.source}</td>
                <td className="px-4 py-3 text-muted">{formatDateTime(article.published_at)}</td>
                <td className="px-4 py-3 text-muted">{formatDateTime(article.collected_at)}</td>
                <td className="px-4 py-3">
                  <StatusBadge status={article.status} />
                </td>
                <td className="max-w-55 truncate px-4 py-3 text-muted">
                  <a className="font-medium text-accent" href={article.url} rel="noreferrer" target="_blank">
                    Open
                  </a>
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
