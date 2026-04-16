import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { Announcement } from "@/types/announcement";

export function useAnnouncements() {
  return useQuery({
    queryKey: ["announcements"],
    queryFn: async () => {
      const { data } = await api.get<Announcement[]>("/announcements");
      return data;
    },
  });
}
