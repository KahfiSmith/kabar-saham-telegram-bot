"use client";

import { useEffect, useState } from "react";

import { PageContainer } from "@/components/layout/page-container";
import { NewsTable } from "@/components/tables/news-table";
import { useNews } from "@/hooks/use-news";

const NEWS_PAGE_SIZE = 15;

export default function NewsPage() {
  const [page, setPage] = useState(1);
  const offset = (page - 1) * NEWS_PAGE_SIZE;
  const { data, isFetching, isLoading, refetch } = useNews({
    limit: NEWS_PAGE_SIZE,
    offset,
  });
  const articles = data?.items ?? [];
  const total = data?.total ?? 0;
  const totalPages = Math.max(1, Math.ceil(total / NEWS_PAGE_SIZE));
  const firstRow = total === 0 ? 0 : offset + 1;
  const lastRow = Math.min(offset + NEWS_PAGE_SIZE, total);

  useEffect(() => {
    if (page > totalPages) {
      setPage(totalPages);
    }
  }, [page, totalPages]);

  return (
    <PageContainer title="News" description="Berita saham yang sudah tersimpan di database.">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm text-muted">
          {total === 0 ? "Belum ada berita." : `Menampilkan ${firstRow}-${lastRow} dari ${total} berita.`}
        </p>
        <button
          className="rounded-lg border border-line bg-white px-4 py-2 text-sm font-medium text-ink"
          disabled={isFetching}
          onClick={() => void refetch()}
          type="button"
        >
          {isFetching ? "Refreshing..." : "Refresh"}
        </button>
      </div>
      <NewsTable articles={articles} loading={isLoading} />
      <div className="flex flex-col gap-3 rounded-lg border border-line bg-white px-4 py-3 text-sm text-muted shadow-sm sm:flex-row sm:items-center sm:justify-between">
        <span>
          Page {page} dari {totalPages}
        </span>
        <div className="flex gap-2">
          <button
            className="rounded-lg border border-line px-3 py-2 font-medium text-ink disabled:cursor-not-allowed disabled:opacity-50"
            disabled={page <= 1 || isFetching}
            onClick={() => setPage((currentPage) => Math.max(1, currentPage - 1))}
            type="button"
          >
            Previous
          </button>
          <button
            className="rounded-lg border border-line px-3 py-2 font-medium text-ink disabled:cursor-not-allowed disabled:opacity-50"
            disabled={page >= totalPages || isFetching}
            onClick={() => setPage((currentPage) => Math.min(totalPages, currentPage + 1))}
            type="button"
          >
            Next
          </button>
        </div>
      </div>
    </PageContainer>
  );
}
