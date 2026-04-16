"use client";

import { PageContainer } from "@/components/layout/page-container";
import { NewsTable } from "@/components/tables/news-table";
import { useNews } from "@/hooks/use-news";

export default function NewsPage() {
  const { data = [], isFetching, isLoading, refetch } = useNews();

  return (
    <PageContainer title="News" description="Berita saham yang sudah tersimpan di database.">
      <div className="flex justify-end">
        <button
          className="rounded-lg border border-line bg-white px-4 py-2 text-sm font-medium text-ink"
          disabled={isFetching}
          onClick={() => void refetch()}
          type="button"
        >
          {isFetching ? "Refreshing..." : "Refresh"}
        </button>
      </div>
      <NewsTable articles={data} loading={isLoading} />
    </PageContainer>
  );
}
