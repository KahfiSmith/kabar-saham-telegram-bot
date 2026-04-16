"use client";

import { PageContainer } from "@/components/layout/page-container";
import { UsersTable } from "@/components/tables/users-table";
import { useUsers } from "@/hooks/use-users";

export default function UsersPage() {
  const { data = [], isLoading } = useUsers();

  return (
    <PageContainer title="Users" description="Daftar user Telegram dan status aktivitas.">
      <UsersTable users={data} loading={isLoading} />
    </PageContainer>
  );
}
