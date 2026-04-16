"use client";

import { PageContainer } from "@/components/layout/page-container";
import { ErrorsTable } from "@/components/tables/errors-table";
import { useErrors } from "@/hooks/use-errors";

export default function ErrorsPage() {
  const { data = [], isLoading } = useErrors();

  return (
    <PageContainer title="Error Logs" description="Error sistem yang perlu dipantau.">
      <ErrorsTable errors={data} loading={isLoading} />
    </PageContainer>
  );
}
