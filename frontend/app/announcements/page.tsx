"use client";

import { AnnouncementForm } from "@/components/forms/announcement-form";
import { PageContainer } from "@/components/layout/page-container";
import { AnnouncementsTable } from "@/components/tables/announcements-table";
import { useAnnouncements } from "@/hooks/use-announcements";

export default function AnnouncementsPage() {
  const { data = [], isLoading } = useAnnouncements();

  return (
    <PageContainer title="Announcements" description="Kirim dan pantau pengumuman global.">
      <AnnouncementForm />
      <AnnouncementsTable announcements={data} loading={isLoading} />
    </PageContainer>
  );
}
